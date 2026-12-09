#!/usr/bin/env python3
"""Join generated clips into one film: trim each clip, scale to one size, keep native sound, lay one music track under all.

Usage: python3 assemble.py film.json out.mp4
film.json:
{
  "size": [1080, 1920],                      # output width, height (9:16 default; [1920, 1080] for 16:9)
  "fps": 24,
  "clips": [                                 # in story order
    {"file": "clips/01.mp4", "in": 0.0, "out": 7.6},   # in/out in seconds, optional (whole clip)
    {"file": "clips/02.mp4", "in": 0.2}               # skip the repeated start frame of a chained clip
  ],
  "music": "music.mp3",                      # optional, one continuous track
  "music_volume": 0.55,                      # optional
  "native_volume": 0.9,                      # optional, the clips' own ambience and effects
  "fade": 1.0                                # optional fade out at the end, seconds
}
Needs ffmpeg and ffprobe.
"""
import json, os, subprocess, sys


def has_audio(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return bool(out)


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout.strip())


def main():
    spec_path, out = sys.argv[1], sys.argv[2]
    spec = json.load(open(spec_path)); base = os.path.dirname(os.path.abspath(spec_path))
    w, h = spec.get("size", [1080, 1920]); fps = spec.get("fps", 24)
    args, parts, total = [], [], 0.0
    for i, c in enumerate(spec["clips"]):
        f = os.path.join(base, c["file"]); a = float(c.get("in", 0)); b = float(c.get("out", duration(f)))
        args += ["-ss", str(a), "-t", str(b - a), "-i", f]
        v = f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={fps},setsar=1,format=yuv420p[v{i}]"
        au = (f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{b - a}[a{i}]" if has_audio(f)
              else f"anullsrc=r=48000:cl=stereo,atrim=0:{b - a}[a{i}]")
        parts += [v, au]; total += b - a
    n = len(spec["clips"])
    graph = parts + ["".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]"]
    fade = float(spec.get("fade", 1.0))
    graph.append(f"[vc]fade=t=out:st={max(total - fade, 0)}:d={fade}[vo]")
    graph.append(f"[ac]volume={spec.get('native_volume', 0.9)}[an]")
    if spec.get("music"):
        args += ["-stream_loop", "-1", "-i", os.path.join(base, spec["music"])]
        graph.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total},volume={spec.get('music_volume', 0.55)}[am]")
        graph.append("[an][am]amix=inputs=2:normalize=0[amx]")
        last = "amx"
    else:
        last = "an"
    graph.append(f"[{last}]afade=t=out:st={max(total - fade, 0)}:d={fade}[ao]")
    cmd = ["ffmpeg", "-y", "-v", "error", *args, "-filter_complex", ";".join(graph), "-map", "[vo]", "-map", "[ao]",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(f"{out}: {n} clips, {total:.1f} s")


if __name__ == "__main__":
    main()

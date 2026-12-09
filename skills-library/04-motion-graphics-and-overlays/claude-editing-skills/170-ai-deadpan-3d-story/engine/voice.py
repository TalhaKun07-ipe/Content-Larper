#!/usr/bin/env python3
"""Narration and word timings for one reel.  Usage: voice.py reels/<slug> <work-dir>
Writes voice.wav, timeline.json ({duration, lines:{id:{start,end}}, words}) and captions.json in the work dir."""
import asyncio, json, re, subprocess, sys
from pathlib import Path
import edge_tts, numpy as np

SR = 48000


async def say(text, voice, rate):
    audio, words = b"", []
    async for m in edge_tts.Communicate(text, voice=voice, rate=rate, boundary="WordBoundary").stream():
        if m["type"] == "audio": audio += m["data"]
        elif m["type"] == "WordBoundary": words.append([m["offset"] / 1e7, (m["offset"] + m["duration"]) / 1e7])
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], input=audio, capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32), words


async def main():
    reel, work = Path(sys.argv[1]), Path(sys.argv[2]); work.mkdir(parents=True, exist_ok=True)
    s = json.load(open(reel / "script.json")); t = s.get("lead", 0.2)
    chunks, lines, words = [np.zeros(int(t * SR), np.float32)], {}, []
    for ln in s["lines"]:
        a, w = await say(ln["text"], s["voice"], s.get("rate", "+0%"))
        tok = ln["text"].split(); assert len(tok) == len(w), (tok, len(w))
        loud = np.where(np.abs(a) > 0.012)[0]; i0 = max(0, loud[0] - int(.02 * SR)); i1 = min(len(a), loud[-1] + int(.06 * SR))
        a = a[i0:i1]; off = i0 / SR
        lines[ln["id"]] = {"start": round(t, 3), "end": round(t + len(a) / SR, 3)}
        words += [{"w": x, "s": round(t + b - off, 3), "e": round(t + e - off, 3), "line": ln["id"]} for x, (b, e) in zip(tok, w)]
        chunks += [a, np.zeros(int(ln["gap"] * SR), np.float32)]; t += len(a) / SR + int(ln["gap"] * SR) / SR
    v = np.concatenate(chunks)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", str(work / "voice.wav")], input=v.tobytes(), check=True)
    # captions: 1 to 3 words, never across a line or a sentence
    caps, cur = [], []
    for k, w in enumerate(words):
        cur.append(w); nxt = words[k + 1] if k + 1 < len(words) else None
        if len(cur) == 3 or len(" ".join(x["w"] for x in cur)) > 13 or re.search(r"[.,]$", w["w"]) or not nxt or nxt["line"] != w["line"]:
            caps.append({"t": re.sub(r"[.,]$", "", " ".join(x["w"] for x in cur)), "s": cur[0]["s"], "e": cur[-1]["e"]}); cur = []
    for a, b in zip(caps, caps[1:]): a["e"] = b["s"] if b["s"] - a["e"] < .75 else a["e"] + .4
    caps[-1]["e"] += .9
    json.dump(caps, open(work / "captions.json", "w")); json.dump({"duration": round(t, 3), "lines": lines, "words": words}, open(work / "timeline.json", "w"), indent=1)
    print(round(t, 2), "s", {k: x["start"] for k, x in lines.items()}); print(" | ".join(c["t"] for c in caps))


asyncio.run(main())

#!/usr/bin/env python3
"""Download Microsoft Rocketbox avatars, animations and animals (MIT licence) into assets/rocketbox/.

Usage: python3 fetch_assets.py avatar Male_Adult_13 ... [--small]   |   anim m_wave_01 m_walk_neutral ...   |   animal Bird_Sparrow_01   |   list wave
Textures become 2048 px JPG (opacity: PNG), about 3 MB per avatar instead of 90 MB. --small: 1024 px, for background extras.
"""
import gzip, io, json, os, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

OUT = Path(__file__).resolve().parent / "assets" / "rocketbox"
REPO = "microsoft/Microsoft-Rocketbox"
RAW = f"https://raw.githubusercontent.com/{REPO}/master/"
SMALL = False


def tree():
    f = OUT / "tree.json"
    if not f.exists():
        OUT.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(f"https://api.github.com/repos/{REPO}/git/trees/master?recursive=1", f)
    return [x["path"] for x in json.load(open(f))["tree"] if x["type"] == "blob" and x["path"].startswith("Assets/")]


def get(path):
    # gzip halves the download (the textures are uncompressed TGA)
    r = urllib.request.urlopen(urllib.request.Request(RAW + urllib.parse.quote(path), headers={"Accept-Encoding": "gzip"}), timeout=600)
    data = r.read()
    return gzip.decompress(data) if r.headers.get("Content-Encoding") == "gzip" else data


def save(path, dst):
    if path.endswith(".tga"):
        dst = dst.with_suffix(".png" if "opacity" in path else ".jpg")
    if dst.exists(): return
    dst.parent.mkdir(parents=True, exist_ok=True); data = get(path)
    if path.endswith(".tga"):
        im = Image.open(io.BytesIO(data))
        if "opacity" in path: im.convert("RGBA").resize((1024, 1024), Image.LANCZOS).save(dst)
        else:
            im = im.convert("RGB")
            if SMALL: im = im.resize((1024, 1024), Image.LANCZOS)
            im.save(dst, quality=93)
    else: dst.write_bytes(data)
    print("got", dst.relative_to(OUT))


def main():
    global SMALL
    kind, names = sys.argv[1], [a for a in sys.argv[2:] if a != "--small"]; SMALL = "--small" in sys.argv; files = tree(); jobs = []
    if kind == "list":
        print("\n".join(p for p in files if names[0].lower() in p.lower() and p.endswith(".fbx"))); return
    for n in names:
        if kind == "anim":
            hit = sorted(p for p in files if p.endswith(f"/{n}.max.fbx"))
            if not hit: print("no animation", n); continue
            jobs.append((hit[0], OUT / "anims" / f"{n}.fbx"))
        else:
            hit = [p for p in files if f"/{n}/" in p]
            fb = [p for p in hit if p.endswith("_facial.fbx")] or [p for p in hit if p.endswith(".fbx")]
            jobs += [(fb[0], OUT / n / "model.fbx")]
            jobs += [(p, OUT / n / p.split("/")[-1]) for p in hit if p.endswith(".tga") and not any(k in p for k in ("wrinkle", "specular"))]
    with ThreadPoolExecutor(6) as e: list(e.map(lambda j: save(*j), jobs))


if __name__ == "__main__": main()

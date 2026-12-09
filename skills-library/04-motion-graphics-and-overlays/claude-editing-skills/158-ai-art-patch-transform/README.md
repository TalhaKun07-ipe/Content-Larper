# 158 · Art Patch Transform

## Results

**Turn pieces of your video into living illustrations.** Give Claude a normal short video; it finds where things move, cuts 1 to 3 hand-drawn windows into the scene and redraws the live footage inside each one in a different art style, while the rest stays real. A train or a bus crossing a window turns from photo into art and back without a seam.

![Art Patch Transform demo](https://raw.githubusercontent.com/pihu26112005/motion-graphics-skills-media/main/gifs/158-ai-art-patch-transform.gif)

**Format:** 9:16 · 720×1280 · 10 s

## The reel

The video plays as it is, except inside a few paper-like windows laid on the scene: one painted as a flat gouache poster with a turquoise sky and cream stone, one printed as an acid-green halftone comic inside a red marker border, one gradient-mapped into a violet-to-gold sunset inside a black border. The windows brush in one after another, their edges wobble slightly like hand-drawn animation, and every moving thing keeps moving straight through them.

Perfect for city and travel shorts, music visuals, brand reels and "reality meets illustration" edits.

**Give it:**
- your video (vertical works best, 3 to 30 s);
- optional: how many patches, preferred styles or colours, areas to avoid, a watermark to paint out.

**What you get back:** a finished MP4 rendered locally by the bundled engine, with the patch plan explained.

**What's inside:**
- [SKILL.md](SKILL.md): how Claude analyses the video, places the patches, picks the styles and renders.
- [description.md](description.md): the inputs and how it is built.
- [engine/analyze.py](engine/analyze.py): motion heat map, contact sheet, camera and cut check.
- [engine/render.py](engine/render.py): the patch renderer and the five art styles (Python, NumPy, OpenCV, ffmpeg).
- [examples/spec.example.json](examples/spec.example.json): the demo's patch spec.

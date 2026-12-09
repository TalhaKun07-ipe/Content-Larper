---
name: "158-ai-art-patch-transform"
description: "Turns a normal short video into an \"art patch\" reel: Claude picks 1 to 3 hand-cut windows on the frame (where things move or the scene is most interesting) and redraws the live footage inside each window as a different illustrated art style (gouache poster, halftone print, sunset gradient, risograph, ink wash), while everything outside stays real and moving objects cross from photo into art and back with no seam. Use when the user wants an art window, illustrated patch, \"part of the video turns into a painting\", mixed-media or reality-to-illustration reel."
---

# 158 · Art Patch Transform

## 1. YOUR JOB
You take ONE normal short video and make it look as if pieces of the scene were cut out and repainted by an illustrator. You choose the patches (where, what shape, which art style each), write a small spec, and render with the bundled engine (`engine/analyze.py`, `engine/render.py` in this skill's folder). Never write a new renderer. Two rules make this look right:
- **Every patch has its own art form.** Never apply one filter to all patches or to the whole frame. Each patch uses a different style from section 4 (and a different border or edge), so the reel reads as a collage of illustrations.
- **The boundary is invisible to motion.** Inside a patch the SAME live footage is redrawn every frame, so a train, bus or person crossing the edge continues smoothly from photo into art and back. The edge itself is a hand-cut shape (brushy or clean, optional marker border), slightly "boiling" like hand-drawn animation, never a hard digital rectangle.

## 2. INPUTS (blocking)
- **P1 The video** (any aspect; vertical shorts work best; 3 to 30 s). Ask until you have it.
- Optional: P2 number of patches (default 2 or 3), P3 preferred styles, P4 colours or mood, P5 parts of the frame to avoid (faces, logos, text), P6 a small logo or watermark to paint out (its position).

## 3. ANALYSE THE VIDEO
1. Run `python3 <this skill>/engine/analyze.py <video> analysis/`. Look at `analysis/motion.jpg` (heat of where things move, on a 10 x 10 grid in fractions) and `analysis/sheet.jpg` (one frame per second).
2. If `camera_moves` is true or `cuts` is not empty: the patches are fixed to the frame, not to the scene. Tell the user, keep patches over areas that stay similar across the shot, or split the video at the cuts and render each part with its own spec.
3. Find the moments that sell the effect: a vehicle, train, person or animal crossing a patch edge. List them with times.

## 4. CHOOSE THE PATCHES AND STYLES
Patches (1 to 3):
- Place each patch over a **busy crossing path** (heat map) or over a strong structure (bridge, building, tree, skyline). At least one patch must have something moving through it.
- Never cover a speaking face; keep patches inside the frame with about 4 % margin; patches may touch but should not overlap.
- Shape: four corners, a tall or wide rectangle that is slightly skewed (each corner moved 1 to 3 % of the frame), like a piece of paper laid on the scene. Size: 25 to 50 % of the frame width; mix one large and one or two smaller ones.
- Edge: `brush` (dry-brush, ragged, no border) or `clean` with a marker `border` (colour + width 5 to 8 px at 720 wide). Use a different edge or border on each patch (for example: brush, red marker, black marker).
- Reveal: patches appear one after another with a brush wipe (`reveal` start seconds, staggered 0.2 to 0.4 s apart; `reveal_dur` 0.4 to 0.6 s), unless the user wants them from the first frame (`reveal` 0).

Styles (each patch a different one):
| Style | Look | Best over |
|---|---|---|
| `gouache` | flat poster gouache: navy shadows, slate blue, cream stone, turquoise sky, lush greens, ink outlines, dry-brush texture | skies, bridges, buildings, trains |
| `halftone` | comic print: deep teal, acid green, mint, saturated objects, halftone dots in the shadows | roads and traffic, crowds |
| `dusk` | gradient-mapped sunset poster: violet, magenta, orange, gold, vertical brush streaks | trees, poles, silhouettes, skyline |
| `riso` | two-ink risograph (fluorescent pink and blue) on cream paper, grain, misregistration | simple bold shapes |
| `ink` | ink sketch with a light watercolour wash on cream paper | architecture, people, detail |

## 5. WRITE THE SPEC
Save `spec.json` next to the video. Example: `examples/spec.example.json`.
```json
{
  "video": "my-video.mp4",
  "remove_marks": [[0.833, 0.906, 0.035]],
  "patches": [
    {"corners": [[0.36, 0.315], [0.90, 0.30], [0.92, 0.555], [0.38, 0.57]], "style": "gouache", "edge": "brush", "border": null, "reveal": 0.15, "reveal_dur": 0.5},
    {"corners": [[0.48, 0.615], [0.95, 0.60], [0.93, 0.85], [0.50, 0.865]], "style": "halftone", "edge": "clean", "border": {"color": "#E2382C", "width": 7}, "reveal": 0.45},
    {"corners": [[0.05, 0.445], [0.30, 0.44], [0.285, 0.70], [0.07, 0.705]], "style": "dusk", "edge": "clean", "border": {"color": "#1A1A1A", "width": 6}, "reveal": 0.75}
  ]
}
```
Corners are fractions of width and height, clockwise from top-left. `remove_marks` (optional): [x, y, radius] circles to paint out (a small watermark). `seed` (optional per patch) changes the hand-drawn wobble.

## 6. RENDER AND CHECK
```
python3 <this skill>/engine/render.py spec.json preview.mp4 --preview   # half size, fast
python3 <this skill>/engine/render.py spec.json art.mp4                 # full size, same fps and audio as the source
```
Needs Python 3 with NumPy and OpenCV (`pip install opencv-python numpy`) and ffmpeg. Check the preview: a contact sheet (`ffmpeg -i preview.mp4 -vf "fps=1.5,scale=180:-1,tile=8x2" -frames:v 1 sheet.jpg`) and one zoomed strip across a patch edge while something crosses it (`ffmpeg -ss T -t 1 -i preview.mp4 -vf "fps=6,crop=W:H:X:Y,tile=6x1" -frames:v 1 edge.jpg`). Look for: each patch clearly a different art form; moving objects continuous across the edge; no flicker inside flat areas; borders inside the frame; no face covered. Move patches or swap styles and re-render (max 3 renders).
If Python is unavailable (plain chat), deliver the spec and the Google Flow prompt in this repo's `google_flow_prompts/158-ai-art-patch-transform/prompt.md` filled with your patch plan, and say nothing was rendered.

## 7. DELIVER
The MP4 path and length, the patch list (where, style, edge) with one line on why each spot was chosen, and a ready-to-post caption. Mention that an AI video model (via the Flow prompt) can repaint the patches with even richer hand-made detail; the local engine gives a clean, consistent illustrated look.

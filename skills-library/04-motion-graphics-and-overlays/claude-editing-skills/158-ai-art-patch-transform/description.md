# 158 · Art Patch Transform: parameters

## Parameters
| ID | Parameter | Required | Default | Type | Where |
|---|---|---|---|---|---|
| P1 | Video | yes | none, must ask | video file (3 to 30 s) | the whole reel |
| P2 | Number of patches | no | 2 or 3, chosen from the motion map | 1 to 3 | frame |
| P3 | Styles | no | a different one per patch: gouache, halftone, dusk, riso, ink | list | inside each patch |
| P4 | Colours or mood | no | the style presets | text | patch art |
| P5 | Areas to avoid | no | speaking faces, readable text | text | patch placement |
| P6 | Watermark to paint out | no | none | position | whole frame |
| P7 | Edges and borders | no | one brush edge, others with red or black marker borders | per patch | patch outline |
| P8 | Reveal | no | brush wipe, patches staggered 0.3 s | seconds | start of the reel |

## What you get
A rendered MP4 at the source size, fps and audio: the real video with 1 to 3 hand-cut windows, each redrawn live as a different illustration, objects crossing from photo into art and back without a seam.

## How it is built
1. `analyze.py` maps where things move and writes a contact sheet.
2. Claude places the patches over crossing paths or strong structures and gives each its own art style and edge.
3. `render.py` redraws the footage inside each patch every frame (edge-preserving smoothing, colour map, soft cel bands, ink lines, print or paint texture) and blends it in with a boiling hand-cut edge.

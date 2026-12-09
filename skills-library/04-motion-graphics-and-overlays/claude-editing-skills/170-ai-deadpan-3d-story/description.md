# 170 · Deadpan 3D Story

| P-ID | Name | Required | Default | Type | Where |
|---|---|---|---|---|---|
| P0 | Output | no | render | render or script | render = finished MP4; script = script, shot list and sound plan |
| P1 | Topic or situation | no | Claude picks a small social awkwardness | text | script.json lines |
| P2 | Length | no | about 30 s (10-14 lines) | duration | script.json |
| P3 | Narrator voice | no | en-US-ChristopherNeural, rate -2% | edge-tts voice | script.json voice |
| P4 | Setting and cast | no | chosen to fit the story | text | scene.js set and cast |

## What you get

**render:** a 1080×1920 MP4 with 3D actors, neural narration, burned-in captions, ambience and hits, mixed to -14 LUFS, plus the script.
**script:** the script, a shot list (one row per line) and a sound plan, without rendering.

## How it works

1. Claude writes the deadpan script (hook, steps that escalate, twist) and confirms it with you.
2. It directs every shot in `scene.js` (three.js, Microsoft Rocketbox mocap actors, facial morphs, eyes and head control).
3. `voice.py` voices it with word timings, `seg.sh` renders shot by shot in headless Chrome, `post.py` adds sound and captions.
Needs node, python, ffmpeg and Chrome with a GPU; no video model or credits.

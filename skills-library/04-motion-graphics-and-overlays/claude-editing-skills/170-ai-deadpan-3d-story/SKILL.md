---
name: "170-ai-deadpan-3d-story"
description: "Writes and renders a finished vertical 3D comedy short: a calm, deadpan narrator gives step-by-step 'how-to' advice and realistic 3D actors act out every line literally, with escalating steps and a twist ending that recasts the opening. Claude writes the script, directs every shot in code (three.js with free Microsoft Rocketbox motion-capture actors and facial expressions), voices it with a neural voice, adds synthesised ambience and hits and burned-in captions, and delivers an MP4. Use when the user wants a 3D story reel, a deadpan narrated comedy short, an absurd how-to video, or a 3D animated reel made without any video model."
---

# 170 · Deadpan 3D Story

Job: turn a topic (or nothing) into a 20-45 s vertical reel where a deadpan narrator explains how to handle an everyday situation and
3D actors act each line out literally, ending on a twist. Everything is code: no video model and no credits. `system.md` holds the comedy
rules, the shot language and the engine API; `engine/reels/wrong-wave/` is a complete finished reel to copy from.

## Collect the inputs

Ask once, in one short message; if the user says to decide, decide everything.

1. Topic or situation (default: Claude picks a small social awkwardness).
2. Length: default about 30 s (10-14 lines).
3. Voice: default `en-US-ChristopherNeural` (any edge-tts voice works).
4. Output: `render` (default, the finished MP4) or `script` (script, shot list and sound plan only, no render).

## 1. Write the script first

Follow system.md section 1. Read the lines aloud in your head: if it is not funny as audio alone, rewrite it before building anything.
Show the user the script (and the twist) and get a yes or edits before rendering; a render takes 20-60 minutes.

## 2. Set up (once)

`cd <this skill>/engine && ./setup.sh` (node 18+, python 3.10+, ffmpeg, Google Chrome; set `CHROME=` if Chrome is elsewhere).
It installs three.js and playwright-core, a Python venv with edge-tts, and downloads the example's Rocketbox avatars (MIT, about
3 MB each). Fetch more cast or motions with `python fetch_assets.py list <word>` then `avatar <Name>` / `anim <clip>`.

## 3. Build the reel

In `engine/`, make `reels/<slug>/` with three files (copy the wrong-wave ones and change them):

- `script.json`: title, voice, rate and the lines with their gaps.
- `scene.js`: the set, the cast and one `shot()` per line (system.md sections 2-4).
- `sound.json`: an ambience bed per stretch and 3-6 hits on the beats (system.md section 5).

Then:

```
.venv/bin/python voice.py reels/<slug> work/<slug>          # voice.wav + word timings + captions
./sheet.sh <slug> work/<slug> 1.2,4.0,7.5 3x1 0.4           # check stills (2-3 times per call)
./seg.sh <slug> work/<slug> 1                               # full render, one browser per shot -> picture.mp4
.venv/bin/python post.py reels/<slug> work/<slug>           # sound + captions -> final.mp4
```

Check every shot in contact sheets before the full render: is each actor in frame, is the face lit, does the shot show its line
literally? Fix and re-check; never render blind.

## 4. Deliver

The MP4 path and length, the script, and a ready-to-post caption. If the user chose `script`, deliver the script, the shot list
(one row per line: what we see, camera, expression) and the sound plan instead.

## Rules

- Original stories only; no real people, brands or existing characters.
- One line, one shot, hard cuts; stillness plus a face beats big motion.
- No music under the voice. Captions 1-3 words at a time.
- Never claim a render finished unless `final.mp4` exists and you looked at a contact sheet of it.

# 168 · Ghibli Stickman Story

| P-ID | Name | Required | Default | Type | Where |
|---|---|---|---|---|---|
| P0 | Output | no | prompts | prompts or generate | Mode A (prompt pack) or Mode B (Claude generates and assembles) |
| P1 | Story idea, topic or moral | no | Claude invents an original story | text | story, every SCENE AND ACTION block |
| P2 | Length | no | 60 s (8 clips of 8 s) | duration | clip plan |
| P3 | Aspect ratio | no | 9:16 | choice | frame line of every clip, output size |
| P4 | Sound | no | wordless: native ambience and effects, music in the edit | choice | audio line |
| P5 | Hero role and costume | no | chosen to fit the story | text | CHARACTER costume sentence |
| P6 | Time of day / weather per scene | no | sunny day, sunset for the ending | choice | ART DIRECTION colour sentence |
| P7 | Music file (generate mode) | no | none | audio | assemble.py music track |

## What you get

**prompts:** an original story with a synopsis, Flow settings, the cast's costume markers, one complete ready-to-paste prompt per clip (fixed character, continuity and art-direction text repeated word for word, plus a timed scene-and-action block and an audio line), which clips chain from the previous clip's last frame, an edit and sound plan, and a take-acceptance check list. Text only; you generate the clips.

**generate:** Claude generates the clips in your own Google Flow (through the browser, you stay signed in; it asks once before using credits) or a connected video tool, checks every take, and joins the accepted clips with `engine/assemble.py` into one MP4 with native sound and your music. You also get the prompts used.

## How it works

1. Claude writes the story and fills `system.md` for every clip.
2. prompts: you paste each clip prompt into Flow. generate: Claude runs them, test clips first, up to 3 takes per clip.
3. `engine/assemble.py film.json film.mp4` trims, joins and mixes the clips (needs ffmpeg).

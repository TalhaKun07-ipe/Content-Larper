---
name: "168-ai-ghibli-stickman-story"
description: "Turns a story idea (or just a topic, or nothing) into a short Studio-Ghibli-style stick-figure film: hand-painted gouache scenery, flat cel colour, a simple ink stick-figure hero, told wordlessly through action in 8-second clips with locked character and style text. The user picks the output: the complete Google Flow / Veo prompt pack to paste themselves, or Claude generates the clips in the user's own Flow (or a connected video tool) and assembles the finished film. Use when the user wants a Ghibli-style animated short, a stickman story video, a painted adventure reel, or Flow/Veo prompts for a consistent cartoon character across clips."
---

# 168 · Ghibli Stickman Story

Job: write an original short story and the full set of clip prompts that make an AI video model produce it as one consistent hand-painted stick-figure film; then either hand over the prompts or generate and assemble the film. The prompt system lives in `system.md`; a finished example is `examples/the-cloud-fisher.md`; `engine/assemble.py` joins clips into the film.

## Collect the inputs

Ask once, in one short message. Everything except the output mode has a default; if the user says to decide, decide everything yourself and do not ask again.

1. **Output (P0):** `prompts` (default) = the ready-to-paste prompt pack, the user generates; `generate` = Claude generates the clips and delivers the finished MP4.
2. Story: an idea, a topic, a moral, or nothing (then invent one).
3. Length: default 60 s (8 clips of 8 s); 30 s = 4 clips.
4. Ratio: default 9:16 (Shorts, Reels); 16:9 on request.
5. Sound: default wordless (native ambience and effects, music added in the edit); or native dialogue lines. For `generate`, optionally a music file to lay under the film.
6. Hero: optional role or costume wishes.

## Write the story

- Original story and characters only; no existing film characters, places or names.
- One clear hero with a simple goal, a problem shown in clip 1, a comic or surprising escalation, a payoff and a warm closing image (system.md section 4).
- Wordless by default: every beat must read from action and the dot-eye / mouth-stroke expressions.
- Pick 2-3 costume markers for the hero (headwear colour, small garment colour, signature prop) and 2 for each supporting character. Use whimsical, everyday, travel or work settings: seaside towns, mountain workshops, rooftops, markets, trains, forests.

## Fill the system

For every clip:

1. Paste CHARACTER (1a) with the story's costume sentence, CONTINUITY (1b) and ART DIRECTION (1c, colour sentence picked for the clip's time and weather) word for word.
2. Write SCENE AND ACTION in the four parts of section 2, with timed beats that add up to the clip length.
3. End with the audio line (section 3).
4. Mark each clip as text to video (new scene) or frames to video (continues the previous clip; start the action with "Continue from the start frame:").

## Mode A · prompts (default)

Deliver:

1. **The story:** title and a 4-6 sentence synopsis.
2. **Flow settings:** model, ratio, clip length, which clips are text to video and which are frames to video, takes per clip, a cheap test of clips 1-2 first.
3. **Cast:** the costume markers of every character.
4. **Clip prompts:** one fenced code block per clip, complete and standalone, ready to paste.
5. **Edit and sound plan:** trim to the target length on action, remove repeated start frames at joins, keep native effects, one continuous music track, optional hook title in the edit. Mention `engine/assemble.py` for joining the clips.
6. **Check list:** the acceptance table from section 6 in short form.

Write the pack to a markdown file when files are available; otherwise give it in the chat.

## Mode B · generate

Claude cannot draw video frames itself; it drives a video model the user already has.

1. **Find a generator.** In order: a connected video-generation tool in this session (Veo or similar); otherwise Google Flow (labs.google/flow) in the user's own browser through a browser tool (Claude in Chrome), where the user is already signed in. If neither is available, say so and fall back to Mode A.
2. **Confirm once before spending credits:** show the story, the clip count, takes per clip and the expected credit use, and ask for a clear yes. The user signs in themselves; never type passwords and never buy credits or change plans.
3. **Test first:** generate clips 1-2 at the cheapest setting (fast model, low resolution), check them against the acceptance table (system.md section 6) and adjust the shared blocks if the character or look drifts.
4. **Generate the rest in order.** Text to video for new scenes. For chained clips, pick a clean frame near the end of the previous accepted clip as the start frame (frames to video). Up to 3 takes per clip; keep the best that passes every check. If none passes after 3 takes, rewrite that clip's SCENE AND ACTION more simply (fewer props, smaller action) and try once more, otherwise keep the best and note it.
5. **Download** each accepted clip (the user's yes in step 2 covers downloading the clips of this film) into `clips/01.mp4`, `clips/02.mp4`, ...
6. **Assemble:** write `film.json` (clip order, in/out trims cut on action, a small `in` on chained clips to drop the repeated start frame, size from the ratio, the user's music file if given) and run:
   ```
   python3 <this skill>/engine/assemble.py film.json film.mp4
   ```
   Needs ffmpeg. Check one contact sheet (`ffmpeg -i film.mp4 -vf "fps=1,scale=120:-1,tile=10x7" -frames:v 1 sheet.jpg`) and watch each join.
7. **Deliver:** the MP4 path and length, the story and synopsis, the clip prompts used (so the user can regenerate any clip), any clip that was kept below the bar, and a ready-to-post caption.

## Rules

- Never claim a video was generated unless it was; in Mode A the output is text only.
- Fixed blocks are never edited except the costume sentence (once per story) and the colour sentence (per clip).
- No text, signs, logos or captions inside the clips.
- Plain English, no emoji.

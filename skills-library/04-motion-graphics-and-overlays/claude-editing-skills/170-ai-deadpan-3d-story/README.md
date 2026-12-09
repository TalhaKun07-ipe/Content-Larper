# 170 · Deadpan 3D Story

## Results

**A 3D comedy short from one idea, rendered by Claude.** A calm narrator gives straight-faced "how-to" advice about an everyday
situation, and realistic 3D actors act out every line literally, step by escalating step, until a twist ending flips the opening.
No video model and no credits: Claude writes the script, directs each shot in code, voices it, adds the sound and captions, and
hands back the MP4.

![Deadpan 3D Story demo](https://raw.githubusercontent.com/pihu26112005/motion-graphics-skills-media/main/gifs/170-ai-deadpan-3d-story.gif)

**Format:** 9:16, 1080×1920, 30 fps · 25-45 s · demo: "Waved at the wrong person" (34 s)

## The reel

Motion-capture actors with real facial expressions (Microsoft Rocketbox, MIT) stand in a sunlit 3D set; the comedy lives in their eyes
and held poses. Hard cuts every couple of seconds, one shot per line, weather and time of day changing as the steps escalate. A neural
narrator voice with word-timed captions, synthesised ambience (plaza, rain, applause, ticking clock) and a few hits on the beats.

**Give it:** a topic or situation (optional), length, narrator voice, or just say "decide".

**What you get back:** the finished MP4 and its script, or (script mode) the script, shot list and sound plan.

**What's inside:**
- [SKILL.md](SKILL.md): how Claude writes, builds, checks and delivers the reel.
- [system.md](system.md): the comedy rules, shot language, engine API and sound plan.
- [description.md](description.md): the parameter table.
- [engine/](engine/): the renderer (three.js in headless Chrome), voice, sound and caption scripts, and `setup.sh`.
- [engine/reels/wrong-wave/](engine/reels/wrong-wave/): the demo reel's script, scenes and sound, ready to copy.

Needs node 18+, python 3.10+, ffmpeg and Google Chrome on a machine with a GPU. A 30 s reel renders in about 20-60 minutes.

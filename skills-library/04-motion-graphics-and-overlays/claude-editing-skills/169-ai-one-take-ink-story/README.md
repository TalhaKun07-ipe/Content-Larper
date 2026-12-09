# 169 · One-Take Ink Story

## Results

**Your story as one unbroken camera flight.** Give Claude a storyline and a few style screenshots, and it writes the detailed Google Flow prompts for a hand-inked cartoon short with no cuts: the camera dives into an eye and comes out over the sea, or flies into a glint of steel that becomes the sun.

![One-Take Ink Story demo](https://raw.githubusercontent.com/pihu26112005/motion-graphics-skills-media/main/gifs/169-ai-one-take-ink-story.gif)

**Format:** 9:16 · 720×1280 · 15 s per prompt, longer films in parts

## The film

Thin wobbly ink lines, flat colour, bold pink skin covered in ticks and stubble, and big grotesque caricatures in front of painted backgrounds with hard diagonal light. A dry narrator tells the story over small yellow captions.

The camera never stops. Every scene change passes through something real: an eye, an object, a grin, a diving bird, a flame. Claude picks from 18 passages and matches the shape, colour and position on both sides, so the scenes feel like one world.

**Use Google Flow.** A video model draws this far better than code can. Claude makes the film itself only as a last resort, and that version looks much simpler.

**Give it:**
- your storyline (required);
- 2 to 5 screenshots of the drawing style (Claude asks, and has fallback images if you have none);
- optional: length, sound mode, character wishes, ratio.

**What you get back:** title options, the beat sheet, Flow settings, one complete prompt per 15 seconds and fixes for common problems. Send a take back and Claude checks every passage and corrects the prompt.

**What's inside:**
- [SKILL.md](SKILL.md): how Claude collects the story and style, and what it delivers.
- [system.md](system.md): the full prompt system (story breakdown, 18 passages, fixed blocks, master prompt, checks).
- [description.md](description.md): the parameter table.
- [examples/swordsman-on-the-beach.md](examples/swordsman-on-the-beach.md): the prompt behind the demo.
- [engine/assemble.py](engine/assemble.py): joins the parts into one film. [engine/ink.py](engine/ink.py): ink drawing kit for the last-resort version.

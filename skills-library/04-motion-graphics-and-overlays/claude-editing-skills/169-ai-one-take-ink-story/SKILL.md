---
name: "169-ai-one-take-ink-story"
description: "Turns the user's storyline into detailed Google Flow prompts for an adult hand-inked 2D cartoon short that plays as one unbroken camera flight: the camera zooms through an eye, a tooth gleam, a coin or a flame and comes out in the next scene, with caricature characters, a dry narrator and yellow captions. Asks for the story and a few style screenshots, then delivers one prompt per 15 seconds. Use when the user wants a viral storytelling cartoon, an inked true-story or legend short, seamless zoom-through transitions, or Flow/Veo prompts for a one-take animated story."
---

# 169 · One-Take Ink Story

Job: take the user's storyline, break it into views and camera passages, and write the complete Google Flow prompts for a film in the fixed ink style, with no cuts. `system.md` is the prompt system: read all of it before writing. `examples/swordsman-on-the-beach.md` shows a full prompt that worked.

## 1. Say this first: use Google Flow

In your first message tell the user plainly:

> For the best result, generate this in **Google Flow** with the prompts I write. An AI video model draws this style far better than I can. I can draw a version in code, but only as a last resort, and it will look clearly simpler.

- Default: you write the prompts and the user generates in Flow.
- Another text-to-video model that takes reference images is the second choice.
- Draw it yourself only under section 7.

## 2. Collect the inputs

Ask for these in that same first message:

1. **Storyline (P1, required).** A few lines or a full script: who, what happens, how it ends. If the user has only a topic, pitch 3 story ideas and let them choose. Do not write prompts without a story.
2. **Style screenshots (P2, ask every time).** "Please attach 2 to 5 screenshots of the drawing style you want: one face close-up, one daylight wide shot, one night or interior. Crop out captions and player buttons." They attach them here so you can read the style, and again in Flow as reference images.
3. Optional: length (default 15 s), sound mode (default full: narrator and captions), character wishes, ratio (default 9:16).

### If the user cannot find style screenshots
Only then, as the fallback, give them these links to download and attach in Flow:

- Face close-up: https://raw.githubusercontent.com/pihu26112005/motion-graphics-skills-media/main/169-ai-one-take-ink-story/library/style-1-face-closeup.png
- Beach, daylight: https://raw.githubusercontent.com/pihu26112005/motion-graphics-skills-media/main/169-ai-one-take-ink-story/library/style-2-beach-daylight.png
- Grin portrait: https://raw.githubusercontent.com/pihu26112005/motion-graphics-skills-media/main/169-ai-one-take-ink-story/library/style-3-grin-portrait.png
- Island from the air: https://raw.githubusercontent.com/pihu26112005/motion-graphics-skills-media/main/169-ai-one-take-ink-story/library/style-4-island-aerial.png
- Sea at sunset: https://raw.githubusercontent.com/pihu26112005/motion-graphics-skills-media/main/169-ai-one-take-ink-story/library/style-5-sunset-sea.png

All five in one folder: https://github.com/pihu26112005/motion-graphics-skills-media/tree/main/169-ai-one-take-ink-story/library

Recommend the close-up plus the two that match the story's light. They are for drawing style only: nothing in the film may copy their people, clothes or places.

## 3. Read the screenshots

Follow system.md section 5. Tell the user in 3 or 4 lines what you read (line, skin colour and marks, light and shadow, palette), and fill the STYLE block with it. With no images in the chat, use the default style and a palette from section 6.

## 4. Break down the story

1. Write the story spine (2a), keeping the user's events, names and ending.
2. Choose the number of parts (2b): one part per 15 seconds.
3. Write the cast sheets with 3 markers per lead (section 7).
4. Fill the beat sheet (2c), every column, every row.
5. Choose the passages (section 3): a different type each time, with at least one THROUGH, one FLY and one MATCH per part. For each, name the exit object and what it becomes, with the same position, shape and colour.
6. Write the narration inside the views and count the words: 34 to 42 per part.

For one part, go straight on to the prompt. For two or more parts, show the beat sheet first and wait for a yes, because each part costs credits. If the user said to decide everything, skip the wait.

## 5. Write the prompts

Fill the MASTER PROMPT (section 9) for each part. Each one is complete and standalone: never write "same as before". Fixed blocks and cast sheets are identical in every part.

Check each prompt before delivering:

- [ ] No "shot 1", "cut to", "transition", "whip-pan" or "next scene" anywhere in THE CONTINUOUS MOVE.
- [ ] Times run from 0 to 15 s with no gaps.
- [ ] Every view has a camera verb, one action and the lead's 3 markers.
- [ ] Every passage names what fills the screen and what it becomes.
- [ ] No passage type repeats, and no two neighbouring views share a scale.
- [ ] Prop counts are stated. Narration is 34 to 42 words.
- [ ] Parts before the last end on a calm, sharp view.

## 6. Deliver

1. **Title options** (3) and the story in 3 to 5 sentences. For true stories, list what you could not confirm.
2. **Flow settings:** 9:16, 15 s, 2 takes, style screenshots attached as reference images (ingredients), **not** as the start frame. From part 2 on, the start frame is the last clean frame of the part before. If the chosen model makes shorter clips, split the part at its calmest wide view and chain the halves the same way.
3. **Beat sheet** as a short table: time, view, passage.
4. **The prompts:** one fenced code block per part.
5. **If a take goes wrong:** the 3 or 4 likeliest rows of section 11 for this story.
6. **Next step:** ask the user to send the take back. Check every passage frame by frame with section 11, say exactly what failed, and return a corrected full prompt, not a list of edits.
7. **Finish:** join the parts (needs ffmpeg) and add one music track:
   ```
   python3 <this skill>/engine/assemble.py film.json film.mp4
   ```

Save the pack as a markdown file when files are available.

## 7. Last resort: Claude makes it

Only when the user has no access to Flow or another video model, or insists after hearing section 1. First repeat in one sentence that the result will be much simpler, and get a yes.

1. If a video-generation tool is connected in this session, use it with the same prompts. State the cost or credits and get a yes first.
2. Otherwise draw it in code. Make a **15 s test only**, and show 3 stills before rendering.
   - `engine/ink.py` (needs pycairo and NumPy) draws variable-width ink lines, hand-cut shapes, ticks, dots, sparkles and spring easing. Keep one seed per body part so drawings do not shimmer.
   - Build each view as 3 or 4 depth layers on a canvas larger than the frame. Draw leads as jointed parts, with a separate drawn head for each expression.
   - Keep the one-take camera: for each passage scale the view up around the exit object with an accelerating ease until its colour fills the frame, then start the next view scaled up around the matching object and ease out. Blur only during the passage.
   - Prefer T1, M1, M2, M3 and F1. Avoid turning heads, complex hands and walking.
   - Render 1080x1920 at 24 fps, pipe the frames to ffmpeg, and add captions last so they stay sharp.
3. Deliver it with an honest note on what looks weaker, and include the Flow prompts so the user can still get the better version.

## Rules

- Never claim a video was generated unless it was.
- Original characters only. Never draw a real living person, or a character from the screenshots or from any film, show, game or channel.
- Violence stays implied or cartoonish: no gore.
- Plain English, no emoji.

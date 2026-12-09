---
name: "171-ai-90s-slapstick-cartoon"
description: "Turns a story idea (or nothing) into Google Flow prompts for a wordless 1990s TV-cartoon chase short: a lanky scheming hunter, a small smug target, an escalating chain of slapstick gags (smear-frame chases, ramp jumps, swaps, water blasts, dizzy stars) and an iris-out ending, in bold ink outlines, flat cel colour and watercolour backgrounds. Writes one ready-to-paste prompt per 8-second clip with locked cast and style text; can also drive the user's own Google Flow to generate and join the clips. Use when the user wants a retro cartoon, a Saturday-morning style chase, a slapstick animal short, or Flow/Veo prompts for a classic 2D cartoon."
---

# 171 · 90s Slapstick Cartoon

Job: write an original slapstick chase and the full set of Google Flow clip prompts that make it as one consistent 1990s
TV cartoon; then hand over the prompts or generate the film. `system.md` is the prompt system (read it all first);
`examples/the-pie-heist.md` is a finished 60 s pack.

## 1. Collect the inputs

Ask once, in one short message; if the user says to decide, decide everything.

1. **Output (P0):** `prompts` (default) or `generate` (Claude runs the clips in the user's Google Flow).
2. Story idea: a hunter, a target and a prize, or nothing (then invent one).
3. Length: 60 s (default: 4 parts of 15 s, or 8 Veo clips of 8 s) or 30 s.
4. Ratio: 9:16 (default, for Reels and Shorts) or 16:9.

## 2. Write the film

1. **Cast** (system.md section 3): an original hunter and target, 3 markers each.
2. **Place:** one sunny location with props that can become gags (barrel, clothesline, ladder, hose, cart, well).
3. **Beat sheet:** one row per 8 s clip, gags from section 4, each different, escalating, ending on the payoff and iris-out.
4. **Prompts:** fill the MASTER PROMPT (section 6) for every clip. Each is complete and standalone; fixed blocks and cast
   sentences are identical in every clip.

## 3. Deliver (prompts mode)

1. Title and a 3-sentence synopsis.
2. Flow settings: Video, Ingredients, the ratio, the longest clip length (15 s parts on Omni, or 8 s Veo clips); parts that continue an
   action = Frames to video from the last clean frame of the clip before. Tip: first make one character image of both
   characters with the STYLE and CAST text and add it as an ingredient to every clip.
3. The beat sheet as a short table.
4. One fenced code block per clip.
5. How to join: in any editor, or with ffmpeg:
   `printf "file '%s'\n" clip*.mp4 > list.txt && ffmpeg -f concat -safe 0 -i list.txt -c copy film.mp4`

## 4. Generate mode

Claude cannot draw the frames itself; it drives a video model the user already has.

1. Use a connected video tool, or Google Flow (labs.google/flow) in the user's own browser through a browser tool, where
   the user is already signed in. Otherwise fall back to prompts mode.
2. Before spending credits, show the beat sheet, the clip count and takes, and get a clear yes. Never type passwords,
   buy credits or change plans.
3. Make the character image first, then clips in order, checking each against system.md section 7 (up to 3 takes).
4. Download the accepted clips, join them (command above), and deliver the MP4 with the prompts used.

## Rules

- Original characters, places and gags; never existing cartoon characters or their names.
- Wordless: no dialogue, captions or text in the clips.
- Never claim a clip was generated unless it was.

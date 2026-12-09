# 90s Slapstick Cartoon · prompt system

Google Flow / Veo prompts for a wordless 1990s TV-cartoon chase short: a scheming hunter and a small smug target,
an escalating chain of gags, and an iris-out ending. The look and the cast stay locked by repeating the same text blocks
word for word in every clip prompt; only the GAG block changes.

## 1. Why it works (measured from a reference short, 30 s, 24 fps)

- **Three kinds of camera only.** A static wide shot sets the stage (0-6 s, characters small, the hunter sneaks in from
  the left). Then one long tracking medium shot follows the chase (6-23 s) with no cuts: the camera pans with the runner,
  the background slides past with speed lines. A last locked shot holds the payoff (23-30 s) and ends on an iris-out.
- **One gag every 2-3 seconds**, each with a clear setup, anticipation (a wind-up pose held for a few frames), action and
  reaction: swing and miss, the target curls into a ball and rolls, a ramp jump, a stubbed foot, dizzy stars, a hose blast.
- **The target never runs fast.** It is smug and calm, half-lidded eyes, still eating its snack. The hunter does all the
  effort and gets all the pain. The target wins without trying.
- **Cartoon physics on screen:** smear frames (legs become a blurred wheel), squash and stretch, dust puffs, speed lines,
  impact stars, sweat drops, a held "realisation" face before the pain.
- **Ending:** the hunter soaked, flattened or covered in the prize; the target content; a black iris closes on the
  hunter's angry little gesture.
- No dialogue and no text. Sound is music and effects only.

## 2. Fixed blocks (word for word in every clip)

### 2a. STYLE
```text
STYLE. Original hand-drawn 2D cartoon in a retro 1990s TV animation style, cel animation. Bold, slightly uneven black ink outlines on every character and prop, flat cel colours with one hard-edged shadow tone, no gradients on characters. Backgrounds are hand-painted watercolour and gouache on paper with visible grain and loose brush texture, warm sunny palette, soft blue sky with round white clouds. Characters are rubbery and expressive: big white eyes with small black pupils, thick expressive brows, wide mouths. Classic cartoon physics: squash and stretch, smear frames, speed lines, dust puffs, impact stars. 24 frames per second, animated on twos. No text, no captions, no logos, no speech.
```

### 2b. CAMERA
```text
CAMERA. Flat 2D staging like a TV cartoon: the camera stays level and side-on to the action, pans and trucks sideways with the chase, and never rotates in 3D. Hard cuts only between the wide, the tracking medium shot and the close-up. Keep both characters fully drawn and on model in every frame.
```

### 2c. SOUND
```text
SOUND. No dialogue and no voices. A bouncy orchestral cartoon chase score with plucked strings, xylophone runs and brass stabs, hitting every gag. Classic cartoon sound effects exactly on the actions: tiptoe plinks, slide whistle for jumps and falls, boing, whoosh for fast runs, a cartoon crash, a bonk with twittering birds for dizziness, a splash.
```

## 3. Cast sheets (original characters only)

Two characters, each with 3 fixed markers repeated word for word in every clip. End the CAST block with: "Only these two characters appear in the whole film: no other animals or people. Close-ups keep the same face design and fur colours." (without it the model adds extra animals to do the gags).

- **The hunter:** lanky, long limbs, scheming, a big tool for catching or stealing. Example: "HUNTER: a lanky grey raccoon with a black eye-mask stripe, a too-small green bowler hat and a red neckerchief, carrying a burlap sack."
- **The target:** small, round, calm and smug, always holding its snack or prize. Example: "TARGET: a small round green tortoise with a tan patterned shell, a tiny straw sun hat with a red band, stubby legs, half-lidded smug eyes."

Never copy existing cartoon characters (no famous coyote, cat-and-mouse or rabbit designs, names or catchphrases).

## 4. Gag library (pick a different one per beat, escalate)

| Gag | Setup → action → reaction |
|---|---|
| Sneak | hunter tiptoes in on exaggerated tiptoes, freezing in silly poses when the target glances |
| Swing and miss | wind-up held for a beat, swing, target steps aside or ducks, tool hits the ground |
| Swap | target swaps the prize for something painful in a blur (cactus, mousetrap, hot pepper) |
| Smear chase | hunter's legs become a blurred wheel, dust cloud at the start, background pans with speed lines |
| Ramp jump | hunter launches off a plank or slope, hangs in the air, realises, falls with a slide whistle |
| Stubbed foot | hunter kicks the target (curled into a hard ball), holds the pose, then the pain arrives: hopping, foot red |
| Clothesline | hunter runs neck-first into a washing line, neck stretches like rubber, snaps back |
| Barrel / squash | hunter dives, target sidesteps, hunter squashes accordion-style into a barrel or wall |
| Water blast | target turns a tap, a hose or bucket soaks the hunter, he drips with a puddle and droopy fur |
| Dizzy | stars or little birds circle the hunter's head, eyes spinning |
| Pie / prize payoff | target gives the hunter the prize in the worst way (in the face), hunter accepts it |
| Iris out | black circle closes on one last gesture (fist shake, wink, sigh) |

## 5. Clip plan

Use the longest clip the model offers: 15 s parts (Flow's Omni model; a 60 s film is 4 parts) or 8 s clips (Veo; 8 clips).
For 15 s parts:

1. 0-15 s: wide establishing (place, prize, target relaxed, hunter sneaks in), then the first attempt.
2. 15-30 s: the trick or swap that backfires, then the chase starts (smear-wheel run, tracking camera).
3. 30-45 s: two escalating chase gags (clothesline, ramp, barrel, stubbed foot).
4. 45-60 s: aftermath (soaked, dizzy) and the payoff, ending on the iris-out.

Each part holds 4-5 gags; one gag every 3 s. Name the hard cuts inside a part ("hard cut to a close-up") and keep them to 2-3.

Clips that continue the same action start from the last clean frame of the previous clip (Frames to video).

## 6. MASTER PROMPT (one per clip)

```text
[STYLE block]

[CAMERA block]

CAST. [HUNTER sentence] [TARGET sentence]

SETTING. [aspect ratio] composition. [place, time of day, 3-4 props that take part in gags, foreground / background layers].

GAG. 0-3 s: [setup + anticipation, camera]. 3-6 s: [action]. 6-8 s: [reaction / hold]. ... up to 15 s, one beat per 2-4 s. Expressions: [hunter face], [target face].

[SOUND block]
```

## 7. Checking a take

- Same character designs and colours as the cast sheet; hat and prop never vanish.
- Outlines bold and black, colours flat; background painted, not 3D or photo-real.
- Every gag reads: wind-up, action, reaction. The target stays calm.
- No speech, subtitles or on-screen text. Retry with "no text" moved to the start of STYLE if text appears.

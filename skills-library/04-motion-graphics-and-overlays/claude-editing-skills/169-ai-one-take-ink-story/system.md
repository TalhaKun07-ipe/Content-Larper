# One-Take Ink Story · prompt system

How to turn any storyline into Google Flow prompts for an adult, hand-inked 2D cartoon short that plays as ONE camera
flight. The camera never cuts: it zooms into something until that thing fills the screen, and comes out of the same
thing in the next place.

The unit of work is a PART: one 15-second generation, one prompt. Longer films are several parts joined on a shared frame.

---

## 1. Why it works (read before writing)

- Asking for "6 shots joined by whip transitions" fails. The model makes separate, nearly still pictures and slides one over the next, sometimes showing both side by side or mirrored at the edges.
- Asking for one continuous move, with a named physical thing to pass through each time, works.
- So never write "shot 1, shot 2", "cut to", "transition to", "whip-pan to", "next scene" or "montage" in a prompt. Write where the camera flies and what it passes through.
- A passage is believable when the object on the way in and the object on the way out share **position, shape and colour** (pupil to dark sea, tooth gleam to steel gleam, blade glint to sun).

## 2. From storyline to parts

### 2a. Story spine
Reduce the user's storyline to these lines, keeping their events, names and ending:

| Line | Question |
|---|---|
| Hook | What is the strangest, worst or tensest moment? The film opens inside it, in present tense. |
| Who | Who is this, shown by one exaggerated trait? |
| Want | What do they want, shown as an action? |
| Trouble | What gets worse? One to three steps. |
| Turn | What nobody expected. |
| End | One closing image and one closing line. |

Never add events that change the user's meaning. Small visual business (a fly on a nose, a sleeping guard) is welcome.
For true stories, list every fact you could not confirm and mark legend as legend in the narration.

### 2b. Length

| Film | Parts | Views | Passages | Narration words |
|---|---|---|---|---|
| 15 s | 1 | 5-6 | 4-5 | 34-42 |
| 30 s | 2 | 10-12 | 8-10 | 70-84 |
| 45 s | 3 | 15-18 | 12-15 | 105-126 |
| 60 s | 4 | 20-24 | 16-20 | 140-168 |

More than 42 narration words in a part makes the model skip or rush lines. Count them.

### 2c. Beat sheet
Make one row per view, and fill every column before writing a prompt:

| Column | Rule |
|---|---|
| Time | Views last 1.6-2.2 s, passages 0.6-0.8 s. The part adds up to exactly 15 s. |
| Story point | One. If it needs two, make two views. |
| On screen | Who and what, with the character's 3 markers. |
| Action | One readable physical action. Feelings become actions: impatience is a tapping foot, pride is a chin snapping up. |
| Camera | How it moves during the view. Never still. |
| Scale | Extreme close, close, medium, wide or aerial. Never the same scale twice in a row. |
| Exit object | What the camera leaves through, and where it sits in the frame. |
| Entry match | What that becomes in the next place. Same position, shape and colour. |
| Narration | The words spoken in this view, at most 9. |
| Sound | One effect for the action and one for the passage. |

If a view has no natural exit object, plant one: give the character a coin, a lantern, a button, a cup.

## 3. Passage library

Pick a different type each time. Never use the same type twice in one part, and use at least one THROUGH, one FLY and one MATCH in every part.

### THROUGH: into a thing, out of the same thing

| ID | Passage | Wording to adapt |
|---|---|---|
| T1 | Through the eye | The camera accelerates into [NAME]'s eye. The black pupil fills the screen, and [NEXT PLACE] is reflected inside it. The reflection grows until it IS the real [NEXT PLACE]. |
| T2 | Through the object | The camera rushes at the [OBJECT] in [NAME]'s hand until its [COLOUR AND TEXTURE] fills the screen. Without stopping it pulls back from the same [OBJECT], now [ON A TABLE / IN ANOTHER HAND] in [NEXT PLACE]. |
| T3 | Through the face | The camera pushes into [NAME]'s [GRIN / GLARE] until the face fills the screen, then pulls back from the same face with the same expression, now in [NEXT PLACE] under [NEW LIGHT]. |
| T4 | Through the mouth | [NAME] opens their mouth to [SHOUT / YAWN / LAUGH]. The camera flies into the dark of the mouth until black fills the screen. The darkness becomes [A TUNNEL / NIGHT SKY / CAVE], and the camera flies out into [NEXT PLACE]. |
| T5 | Through the opening | The camera flies through the [KEYHOLE / WINDOW / GATE / BARREL], its edges sweeping past the lens on all sides, and comes out in [NEXT PLACE]. |
| T6 | Through the picture | The camera pushes into the [MAP / LETTER / PAINTING / COIN] until the drawn [SUBJECT] fills the screen. The drawing gains depth and starts to move, and it IS the real [NEXT PLACE]. |

### FLY: real travel through one connected space

| ID | Passage | Wording to adapt |
|---|---|---|
| F1 | Rocket up | Without stopping, the camera shoots backward and up into the sky. [NAME] and the [PLACE] shrink below in one unbroken pull-out until the whole [ISLAND / TOWN / SHIP] is visible. |
| F2 | Dive with a carrier | The camera locks behind the [GULL / CROW / FALLING LEAF] and dives with it. The ground rushes up, [NAME] grows from a dot to full size, the [CARRIER] peels away, and the camera swoops low and looks up at them. |
| F3 | Chase the projectile | The [ARROW / BALL / HAT / THROWN LETTER] leaves [NAME]'s hand. The camera flies right beside it, the background streaking past, until it arrives at [NEXT PERSON], who comes into focus behind it. |
| F4 | Race along | The camera races along the [BLADE / ROPE / ROAD / RAIL / RIVER] from one end to the other and arrives at [NEXT SUBJECT] at the far end. |
| F5 | Swing across | The camera swings sideways across the real landscape, with [2 THINGS ON THE WAY] streaking past in motion blur, and brakes on [NEXT SUBJECT], who stands in the same world. |
| F6 | Sink below | The camera drops through the [WATER SURFACE / FLOORBOARDS / CLOUDS], which sweep up past the lens, and settles in [PLACE BELOW]. |

### MATCH: light, shape or colour becomes something else

| ID | Passage | Wording to adapt |
|---|---|---|
| M1 | Gleam to gleam | The camera rushes to the white gleam on the [TOOTH / COIN / BUTTON]. The gleam fills the screen and becomes the white gleam on [STEEL / GLASS / ICE]. The camera pulls back from it, revealing [NEXT VIEW]. |
| M2 | Glint to sun or moon | A star-shaped glint flares on the [OBJECT]. The camera flies into it until warm light fills the screen. That glow becomes the [SUN / MOON / LANTERN] over [NEXT PLACE]. |
| M3 | Round to round | The camera pushes into the round [PLATE / WHEEL / DRUM / HAT SEEN FROM ABOVE] until it fills the screen. The circle becomes the round [MOON / WELL / ARENA], same size and position, in [NEXT PLACE]. |
| M4 | Cloth to surface | The [COLOUR] cloth of [NAME]'s [GARMENT] fills the screen, its folds rippling. The folds become [WAVES / DUNES / HILLS] of the same colour, seen from above. |
| M5 | Flame to light | The camera flies into the [CANDLE / MATCH / TORCH] flame until orange fills the screen. The orange becomes [SUNSET / BURNING TOWN / FURNACE]. |
| M6 | Dark to dark | [NAME]'s shadow slides over the lens until it fills the screen with black-blue. The dark becomes the night sky, and the camera tilts down to [NEXT PLACE]. |

Choosing:
- Same place, new distance: F1, F2, F5. Same place, same subject: F4.
- New place, same person: T3. New place, linked by a thing: T2, T6.
- New time of day: M2, M5, M6. Into a thought, memory or what they are looking at: T1, T4.
- Cause and effect between two people: F3.
- Easiest for the model: T1, T3, F1, F2, M1, M2. Use at most two from the rest in one part.

## 4. Fixed blocks (same words in every part of the film)

### 4a. CAMERA

```text
Vertical 9:16, 15 seconds. ONE CONTINUOUS CAMERA MOVE through a 2D animated world. The camera is like a flying drone that never stops and never cuts. Every scene change happens by flying INTO or WITH something until it fills or crosses the screen, then coming OUT of that same thing into the next place.

CAMERA RULES (most important):
- No cuts, slides, wipes, split screens, crossfades or mirrored edges. Never show two scenes side by side.
- Each passage starts slowly, accelerates hard, passes through with motion blur, then brakes smoothly into the next view. Each takes about 0.6 seconds.
- The matching object keeps the same position, shape and colour on both sides of the passage.
- Between passages the camera keeps drifting, pushing or orbiting. It is never locked still.
- Foreground, middle and background move at different speeds for strong depth.
```

### 4b. REFERENCES

```text
REFERENCE IMAGES: use only for drawing style: ink line, flat colour, skin marks, light and background painting. Do not copy their people, clothes, objects, buildings, writing or location.
```

### 4c. STYLE (the film's palette goes in the bracket once, then never changes)

```text
STYLE: Adult hand-inked 2D cartoon, old animation cel look. Thin, wobbly dip-pen outlines in warm sepia-black that swell and taper. Flat colour with one hard-edged shadow tone, no gradients on characters. Bold [SKIN COLOUR] skin with short ink ticks, pores, freckles or stubble dots. Grotesque caricature: big simple head shapes, small features crowded in the middle, strong silhouettes. Painted backgrounds with hard diagonal light, [LIT COLOUR] sunlit areas and [SHADOW COLOUR] shadows. Soft background behind close-ups, subtle film grain. Palette: [5 COLOURS]. Not 3D, not anime, not photorealistic, not glossy vector art.
```

### 4d. ACTING

```text
ACTING: expressive hand-drawn motion. Poses snap, overshoot and settle. Hair, sleeves and cloth follow through. Something moves in every frame. Normal hands with five fingers.
```

## 5. Reading the style screenshots

Look at every image the user attached and fill the STYLE slots from it. Write one line per item:

| Look for | Goes into |
|---|---|
| Outline thickness against head size, even or swelling, its colour | the outline sentence |
| Skin colours (often unnatural: pink, salmon, lilac) | [SKIN COLOUR] |
| Marks on skin: ticks, dots, freckles, stubble, wrinkles | the skin sentence |
| Head shapes, eye size, nose and mouth treatment | the caricature sentence and the CAST sheets |
| Sunlit colour against shadow colour, and the light angle | [LIT COLOUR], [SHADOW COLOUR] |
| The five strongest colours | the palette |
| Blur behind close-ups, grain, glow | the background sentence |

- The images set how things are drawn. They never supply characters, costumes, places or story.
- If the images show a clearly different style (3D, anime, photo), say so and ask which one to follow: theirs or this ink style.
- Good set: 2 to 5 images, with one face close-up, one daylight wide, and one night or interior. Crop out captions, logos and player buttons, because the model copies them.

## 6. Palette by story world

| World | Skin | Lit | Shadow | Palette |
|---|---|---|---|---|
| Coast, island, ship | salmon pink | peach | cobalt-violet | cobalt, salmon pink, cream, gold, red |
| Small town, road, diner | hot pink-salmon | brick pink | cobalt | cobalt, brick pink, mustard, cream, bottle green |
| Night, farm, forest | dusty rose | moonlit lilac | deep navy | navy, dusty rose, moon cream, moss green, ember orange |
| Court, office, palace | lilac-pink | amber | plum brown | plum, amber, lilac, acid yellow, oxblood |
| Desert, battlefield | orange-red | pale sand | blue-violet | sand, orange-red, dusty blue, bone, black-green |
| Snow, mountain | raspberry pink | ice cream-white | periwinkle | periwinkle, raspberry, ice white, pine green, gold |

## 7. Cast sheets

One paragraph per character, pasted word for word into every part:

```text
[NAME], identical throughout: [BUILD], [AGE AND ATTITUDE]. [HEAD SHAPE], [NOSE], [EYES], [HAIR AND COLOUR], [FACIAL HAIR OR clean-shaven]. [TOP, colour], [OUTER LAYER, colour and pattern], [LOWER GARMENT, colour], [SHOES]. Carries exactly ONE [PROP], [WHERE IT IS WORN]. No second [PROP].
```

- Original designs only. Historical figures may be caricatured; never draw a real living person or a character from an existing film, show, game or channel.
- At most 2 leads and 2 extras per part. Give each a different silhouette: one tall and thin, one huge, one short and round.
- Pick **3 markers** per lead (for example tall topknot, red wave vest, blue trousers) and repeat them in every view where the lead returns. Faces and clothes drift most after a passage, so the first words after it are the markers: "Kojiro, same long narrow face, tall topknot, red wave vest and cobalt trousers, ...".
- State the number of every prop ("exactly one sword"), or the model adds spares.

## 8. Narration, captions and sound

**Narration.** Present tense, short sentences, dry storyteller. Put each line inside its own view, so the model cannot drift it to another picture.

**Captions.** The narrator's exact words, 2 to 4 at a time, one line, small bold rounded yellow letters with a thin dark outline, lower middle of the screen.

**Three sound modes:**

| Mode | Use when | Block |
|---|---|---|
| Full (default) | fastest, one generation | NARRATOR and CAPTIONS blocks from the template |
| Clean | the user records a voice or wants perfect captions | "No voice, no captions, no text anywhere." Voice and captions are added in the edit. |
| Voice only | native voice, captions in the edit | NARRATOR block, then "No captions, no text anywhere." |

For films of two or more parts recommend Clean: the narrator's voice can change between generations.

**Sound.** A deep whoosh on every passage, one effect per action, quiet ambience. No music inside the clips; one track goes under the whole film in the edit.

## 9. MASTER PROMPT (one per part)

```text
[4a CAMERA]

[4b REFERENCES]

[4c STYLE, filled]

[7 CAST SHEETS of everyone in this part]

PLACE: [location, period, 3 to 5 set details, weather, time of day, extras and what they are doing].

THE CONTINUOUS MOVE:

0-2 s, [LABEL]: Start [scale] on [NAME + 3 markers], the camera already [moving]. [One action with a trigger and a result.] Narrator: "[line]"

2-2.6 s, [PASSAGE LABEL]: [passage wording from section 3]

2.6-4.6 s, [LABEL]: Still moving, the camera [move], revealing [NAME + 3 markers] [action]. [Background life.] Narrator: "[line]"

4.6-5.4 s, [PASSAGE LABEL]: [passage wording]

5.4-7 s, [LABEL]: [view] Narrator: "[line]"

7-7.8 s, [PASSAGE LABEL]: [passage wording]

7.8-9.6 s, [LABEL]: [view] Narrator: "[line]"

9.6-10.2 s, [PASSAGE LABEL]: [passage wording]

10.2-12.2 s, [LABEL]: [view] Narrator: "[line]"

12.2-12.8 s, [PASSAGE LABEL]: [passage wording]

12.8-15 s, [LABEL]: The camera eases back, revealing [closing view]. Slow drift until the end. Narrator: "[line]"

[4d ACTING]

NARRATOR: [voice description], voice only, no character moves their lips to it. Speaks only the lines written above, in order, each during its own view.

CAPTIONS: the narrator's exact words, 2 to 4 words at a time on one line, small bold rounded yellow letters with a thin dark outline, lower middle of the screen. Captions stay fixed while the camera moves. Every spoken line is captioned. No other text.

SOUND: [ambience], a deep whoosh on every passage, [one effect per action, in order]. No music.
```

Keep the finished prompt around 5,000 to 6,500 characters. If it is longer, shorten PLACE and the views, never CAMERA RULES or the passages.

## 10. Films longer than 15 seconds

1. End every part (except the last) on a calm, sharp, wide or medium view with the camera drifting slowly. Never end inside a passage.
2. Save a clean frame from the last half second of the accepted take. It is the **start frame** of the next part.
3. Begin the next part's move with: "Start exactly on the start frame and keep drifting the same way, then ..." and restate who is where and what they hold.
4. If the app does not accept a start frame and style images together, use the start frame alone. It already carries the style.
5. Save one clear front view of each lead from part 1 and attach it as a character reference where the app allows it.
6. Do parts in order. Do not write the final prompt of a later part until the earlier one is accepted, because its last frame decides the next opening.
7. Join with `engine/assemble.py`, skipping the first 1 or 2 frames of each later part (`"in": 0.08`).

## 11. Checking a take

Watch at normal speed, then step through each passage frame by frame.

| Problem | Fix |
|---|---|
| A cut, slide, or two scenes side by side | Replace that passage with an easier type (T1, T3, F1, F2, M1, M2) and describe the matching shape and colour on both sides. |
| Still cutting after 2 tries | Split the part at its calmest wide view into two shorter generations, the second starting from the first one's last frame. |
| Pictures stand still between passages | Add a camera verb to every view: drifting, rising, orbiting, pushing. |
| Face or clothes change after a passage | Put the 3 markers first in that view. Attach a front view of the character. |
| A person from the reference images appears | Remove the face image and keep the wide ones. |
| Extra or doubled prop | State "exactly one" in the cast sheet and in the view. |
| A prop bends while being drawn or opened | Start the view with the action already done. |
| A narration line or caption is missing or misplaced | Cut to 34 words, or switch to Clean mode. |
| Misspelled captions | Clean mode, captions in the edit. |
| Looks like smooth vector or anime | Move STYLE directly under CAMERA RULES and attach a face close-up with visible ink ticks. |
| A view is skipped | Remove one view and one passage, and give the time to the rest. |

Accept a take when there are no cuts, every lead is recognisable in every view, the story reads with the sound off, and nothing important is misspelled.

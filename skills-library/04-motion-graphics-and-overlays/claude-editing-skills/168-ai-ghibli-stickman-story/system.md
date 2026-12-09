# Ghibli Stickman Story · prompt system

A system for writing AI-video prompts (Google Flow / Veo first, any text-to-video model works) that produce a short
hand-painted adventure: gouache Ghibli-like scenery with flat cel colour, and a hero who is a simple hand-inked stick
figure. The story is told through visible action, clip by clip; the character and the look stay locked by repeating
the same text blocks word for word in every prompt.

Method adapted from the A8 style of the open-source stickman-video-director skill
(github.com/kaomei/stickman-video-director, MIT licence).

---

## 1. Fixed blocks (repeat word for word in every clip prompt)

### 1a. CHARACTER (base, then one costume sentence per story)

```text
CHARACTER. One original hand-inked stick figure animated within the painted 2D scene. The head is a simple pale ivory circle, finely outlined in near-black ink. The only marks inside are two tiny solid black dot eyes and one short expressive black mouth stroke. Both cheeks are plain ivory, the same color as the forehead. No blush, cheek circles, freckles, nose, ears, or face shadows. Keep the round head design through turns and expressions. A slender connected ink-line neck, torso, arms and legs, tiny simple hands and narrow shoes. Compact workwear specific to the role leaves the limbs visible as the character shifts weight, acts and settles. [COSTUME SENTENCE: "The hero wears ... and carries ..." with 2-3 markers: a hat or headwear in one colour, one small garment in another colour, one signature prop.]
```

The costume sentence is written once per story and then also repeated word for word.

### 1b. CONTINUITY

```text
CONTINUITY. Animate the hero as a hand-inked stick figure within the painted 2D cel scene. Use a plain ivory circle head with two tiny black dot eyes, one short mouth stroke and blank cheeks. Preserve that design through turns, changes in gaze and expression. The entire torso is one thin ink stroke, the same weight as the arms and legs. The top of the stroke touches the underside of the head. Both arms branch from the shoulder point. The two legs branch from a visible Y-shaped hip. Keep those connections continuous through the whole movement. Show the painted background between the limbs and keep the neck and hips readable against it.
```

### 1c. ART DIRECTION (fixed drawing method; only the colour sentence changes with weather or time)

```text
ART DIRECTION. Original full-bleed hand-inked 2D adventure animation, sunny painted summer colors. Deep cobalt sky, turquoise distance, sunlit buttercream surfaces, leafy greens, tiny vermilion accents, cool blue-violet cast shadows. Hand-painted gouache scenery with delicate dry-brush grain, legible silhouettes, hard-edged cel shadows on objects, flat unshaded face. Stage action on distinct foreground and distant planes with wind and gentle parallax. Edge-to-edge picture in every shot, no white margins, borders, panels, captions or text.
```

Colour variants (swap only the words between "animation," and "Hand-painted"):

| Time / weather | Colour sentence |
|---|---|
| Sunny day (default) | sunny painted summer colors. Deep cobalt sky, turquoise distance, sunlit buttercream surfaces, leafy greens, tiny vermilion accents, cool blue-violet cast shadows. |
| Sunset | warm painted summer sunset colors. Peach and rose sky fading to deep cobalt at the top, golden sea, sunlit apricot walls, leafy greens, tiny vermilion accents, cool blue-violet cast shadows. |
| Rain | soft painted rainy-day colors. Slate-blue sky, silver rain streaks, wet buttercream walls with dark reflections, deep greens, tiny vermilion accents, cool grey-violet shadows. |
| Night | painted moonlit night colors. Deep indigo sky with a pale moon, lamplit amber windows, teal shadows, silvery highlights, tiny vermilion accents. |
| Interior | warm painted interior colors. Honey wood, cream plaster walls, one warm window light falling in a hard-edged patch, cool blue-violet shade, tiny vermilion accents. |

## 2. The changing block: SCENE AND ACTION

Write it in four parts, in this order:

1. **Frame and place.** "Vertical 9:16 composition." (or 16:9) Then the location, main colour blocks, light direction, and
   foreground / middle / distance layers. Add one or two environment details that take part in the action (wind lifting
   an awning, laundry flapping, water starting to flow).
2. **Staging and contact.** Where the hero starts, where the props are, the walkable path, and the exact moment a hand
   touches a prop. A held prop stays in the hand until it is visibly let go.
3. **Timed action and camera.** Split the clip into beats with seconds: "0–3 s: ... 3–6 s: ... 6–8 s: ...". Each beat has
   one main action written as trigger, effort, contact, result and settle, plus the camera move (crane, tracking shot,
   low angle, push-in, pull-back) and one follow-through (hat, scarf, rod tip, cloth) with when and which way it moves.
4. **Face and feeling.** Expression only through the dot eyes and the mouth stroke ("eyes wide, mouth an open little
   circle", "a tiny satisfied smile"). Keep the face visible through turns.

Supporting characters: "A second stick figure in the same drawing style, the [role], wears [2 markers]". Use the
same markers every time that character appears. Never more than 3 named characters.

## 3. Audio line (end of every prompt)

For a wordless story with music added in the edit:

```text
Audio: natural ambience and sound effects only: [3-4 sounds that match this clip's actions]. No dialogue, no voices, no music.
```

For native dialogue, write the exact line, the speaker and the moment, and keep the speaking mouth visible.

## 4. Story and clip plan

- Length: default 60 s = 8 clips of 8 s (about 64 s raw, trimmed on action to 60 s). 30 s = 4 clips.
- Shape: hook and problem in clip 1; the hero's choice by clip 2; escalation and comedy in the middle (3-5); payoff
  (6); warm resolution (7); one wide closing image (8).
- Every clip moves the story with a visible action or reaction. Never two scenery-only clips in a row.
- Vary shot sizes: wide, medium, close-up insert, wide again. Each clip has one main action.
- No text, logos or signs in the picture; titles are added in the edit.

## 5. Generation settings and chaining

- Text to video for every new scene.
- When the next clip continues the same action in the same place, use frames to video with the start frame = a clean
  frame near the end of the previous clip (face, neck, hips, hands and prop all clearly drawn). If the last frame is
  smeared, step back to the nearest clean frame and trim the previous clip there. Start that prompt with
  "Continue from the start frame:" and restate where everyone is and what they hold.
- Generate 2-4 takes per clip; test the first two clips cheaply (fast model, lowest resolution) before the rest.

## 6. Source-clip acceptance (reject a take if any fails)

| Check | Pass |
|---|---|
| Face | Plain ivory circle, two dot eyes, one mouth stroke, clean cheeks, through blinks and turns. Reject blush, nose, eyebrows, cheek circles. |
| Body | Head to neck to one thin torso stroke; arms from the shoulder point; legs from a Y-shaped hip. Reject breaks, extra or missing limbs, a thick solid body. |
| Contact | Feet land on walkable ground; hands visibly touch props; held props move with the hand. Reject sliding, floating props, passing through objects. |
| Acting | Gaze, posture and weight change are readable at normal speed; follow-through on cloth and props. Reject stiff sliding, long standing still. |
| Cast | Costume markers stay the same; supporting characters keep theirs. |
| Look | Full-bleed hand-painted background, flat cel characters, ink lines, dry-brush grain, clear light and shadow. Reject white borders, 3D plastic look, realistic human bodies, grey haze over everything, any text. |

## 7. Edit and sound

- Cut on action; remove repeated start frames at chained joins; check every join at normal speed.
- Keep useful native ambience and effects; lay one continuous music track under the whole film (not cut per clip),
  from a library whose licence covers the intended use.
- Optional hook title over the first 2 s, added in the edit.

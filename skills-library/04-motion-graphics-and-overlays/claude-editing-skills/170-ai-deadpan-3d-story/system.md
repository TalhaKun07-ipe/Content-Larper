# Deadpan 3D Story: the system

## 1. The script (the script is the joke)

- **Voice:** one calm narrator giving instructions, as if this were sensible advice. Never jokes, never laughs, never explains the joke.
- **Shape:** hook (an everyday situation in one line), the usual reaction ("most people just..."), the verdict ("That's a mistake."),
  why it matters, then numbered steps that escalate from reasonable to absurd ("First... Second... Third, wait sixty years"),
  then a short **twist** that recasts the opening ("Not at you."). End on the twist; no outro.
- **Size:** 10-14 lines, 3-10 words each, 25-40 s. Gaps after lines: 0.1-0.3 s mid-thought, 0.5-0.8 s after a punch, 1-2 s before and after the twist.
- **Callback:** the last shots reuse a frame from the first ones, changed by time, weather or age.
- Test: read it aloud. If it is not funny as audio alone, rewrite it; no render can save a weak script.

`script.json`: `{"title", "voice", "rate": "-2%", "lead": 0.25, "lines": [{"id", "text", "gap"}]}`. Line ids are used for timing everywhere.

## 2. Shots (act every line literally)

- One shot per line (two for long lines); hard cuts, about every 2 s. No camera tours, no repeated generic loops.
- **Still bodies, live faces.** Actors mostly stand or hold one pose; the comedy is a look, a blink, a held stare. A held pose plus one
  eye move beats a big animation.
- Show the line literally: "keep your arm up" = the arm stays up for decades; "nobody questions a plaque" = people read it and nod.
- Shot types: over-the-shoulder, medium two-shot, face close-up (eyes and mouth visible), wide establishing, slow push-in for the twist.
- 9:16 is narrow: about ±0.55 m wide at 3 m from the camera. Check every actor is in frame on a contact sheet.

## 3. Look

Hard sun with crisp shadows, AgX tone mapping, light vignette and grain, slightly dark and contrasty (mean luma about 90-110).
Change time of day, weather (rain, snow) or era to mark the steps. Night or rain for the "problem" beat; warm dusk for the ending.

## 4. Engine API (`engine/lib/engine.js`, `engine/lib/city.js`)

`scene.js` exports `default async ({ w, h, files, timeline }) => ({ duration, draw(t), shots })`. `timeline.lines[id].start/end` and
`timeline.words[i] = {line, s, e}` give the voice timing; start each shot from them so cuts land on words.

```js
const { scene, camera, comp, film, ao, r } = makeRenderer(w, h);   // GTAO, bloom, AgX, film pass (film.uniforms: vig, grain, sat, con, tint)
const a = await (await Actor.load('Male_Adult_13', files['Male_Adult_13'])).anims('m_wave_01', 'm_idle_neutral_01'); scene.add(a.root);
a.at(x, 0, z, yaw)                         // place (y up, metres)
 .pose({ m_wave_01: [seconds, weight] })   // sample clips directly (blend by weight); never use AnimationMixer for held poses
 .face({ AK_44: 0.7, AK_45: 0.7 })         // ARKit morphs AK_01..52 (smile 44/45, blink 09/10, brows 01-05, jaw 25, squint 19/20)
 .head(yaw, pitch).eyes(yaw, pitch);       // radians, relative to body / head; call after pose()
a.reach('L', targetV3, poleV3, k);         // two-bone arm IK; a.wpos('Head') gives a bone's world position
```
Helpers: `V(x,y,z)`, `clamp`, `ease`, `ramp(t,a,b)`, `lerp`, `rng(seed)`. Props in city.js: `paving`, `building`, `tower`, `tree`,
`lamp`, `bench`, `plinth`, `plaque(lines)`, `box`, `cyl`, `canvas` (2D canvas texture). Build anything else from three.js primitives.

A shot is `shot(startSeconds, (t, T, len) => {...})` with `t` = time in the shot, `T` = reel time; set visibility, poses, faces, lights
and the camera inside it, so every frame is a pure function of time (see the example's `shot`, `cam`, `era` helpers).

**Cast:** Rocketbox has about 115 adults (Male_Adult_01..., Female_Adult_01..., Business_, Police_, Construction_, Medic_, Nurse_...) and
over 2000 motion clips: idle, talk, wave, clap, walk, run (`m_run_*`, `f_run_*`), jump, sit, fall, point, phone. Find with
`python fetch_assets.py list <word>`. To make someone run or walk across the frame, play the clip in `pose()` and move `at()` along a path.
**GPU memory:** each face has about 150 morph targets. Strip morphs from extras who never emote (the example's `EXTRA` set), fetch them with
`--small`, keep 7 or fewer actors per reel, and always render per shot with `seg.sh`.

## 5. Sound (`sound.json`)

No music under the voice. One ambience **bed** per stretch: `plaza` (murmur and birds), `rain`, `crowd` (applause), `time` (clock
ticks for time passing), `dusk` (quiet evening). 3-6 **hits** on the beats: `synth` = `thud` (a step lands), `whoosh` (a reveal),
`riser` (before a time jump), `pop` (small surprise), `sting` (the twist), or `file` = a WAV next to sound.json.
Times: seconds, `"end"`, `"<line>.start|end±x"` or `"<line>.<word index>±x"`. Output is normalised to -14 LUFS.

## 6. Captions

Made automatically from the word timings: white rounded bold (Fredoka), 1-3 words, soft dark outline, about 83 % down the frame.

## 7. Checks before delivering

- Every line has its literal shot; every actor in frame; faces lit; no T-poses or floating feet.
- Cuts land on words; the twist has its pause before and after.
- Contact sheet of `final.mp4`: `ffmpeg -i final.mp4 -vf "fps=1,scale=180:-1,tile=8x5" -frames:v 1 sheet.jpg`.

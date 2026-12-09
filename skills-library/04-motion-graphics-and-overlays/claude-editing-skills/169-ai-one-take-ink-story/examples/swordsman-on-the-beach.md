# Example: the swordsman on the beach (15 s, one part)

**Storyline given:** the legend of the 1612 duel between Sasaki Kojiro and Miyamoto Musashi; this part is the opening, up to the first sight of the rival.

**Beat sheet**

| Time | View | Exit, then entry match |
|---|---|---|
| 0-2 s | Furious face, a fly on the nose | T1: pupil with the sea reflected, then the real sea |
| 2.6-4.6 s | Beach from behind, foot tapping, officials asleep | F1: rocket up, one unbroken pull-out |
| 5.4-7 s | Tiny island from the air, a gull passes | F2: dive with the gull |
| 7.8-9.6 s | Low hero angle, smug grin | M1: tooth gleam, then steel gleam |
| 10.2-12.2 s | Along the endless blade | M2: glint at the tip, then the sun |
| 12.8-15 s | The rival's boat under the sun | end, slow drift |

**The prompt that made the demo video**

```text
Vertical 9:16, 15 seconds. ONE CONTINUOUS CAMERA MOVE through a 2D animated world. The camera is like a flying drone that never stops and never cuts. Every scene change happens by zooming INTO something until it fills the whole screen, then zooming OUT of that same thing into the next place.

CAMERA RULES (most important):
- No cuts, slides, wipes, split screens, crossfades or mirrored edges. Never show two scenes side by side.
- Each zoom starts slowly, accelerates hard, passes through the object with motion blur, then brakes smoothly into the next view. Each passage takes about 0.6 seconds.
- The matching object keeps the same position, shape and colour on both sides of the passage.
- Between passages the camera keeps drifting, pushing or orbiting. It is never locked still.
- Foreground, middle and background move at different speeds for strong depth.

REFERENCE IMAGES: use only for drawing style. Do not copy their people, clothes, objects or location.

STYLE: Adult hand-inked 2D cartoon, old animation cel look. Thin, wobbly dip-pen outlines in warm sepia-black that swell and taper. Flat colour with one hard-edged shadow tone. Bold salmon-pink skin with short ink ticks, pores and stubble dots. Grotesque caricature with strong silhouettes. Painted backgrounds, hard diagonal light, warm sunlit areas, cobalt-violet shadows. Soft background behind close-ups, subtle film grain. Palette: cobalt, salmon pink, cream, gold, red. Not 3D, not anime, not photorealistic.

KOJIRO, identical throughout: very tall, thin, vain swordsman, about 30. Extremely long narrow face, huge pointed chin, long hooked nose, tiny hooded eyes, blue-black hair in a tall stiff topknot. Cream kimono, sleeveless red vest with gold wave pattern, cobalt hakama trousers, straw sandals. He owns exactly ONE sword, an extremely long katana with a gold handle, worn across his back. No second sword, no dagger, nothing in his belt.

PLACE: tiny Japanese island beach, 1612. Peach sand, twisted black pines, cobalt sea, pale morning sky. Two short, round officials in grey robes sit on stools by a cream cloth screen.

THE CONTINUOUS MOVE:

0-2 s, FACE: Start tight on Kojiro's furious, sweating face, already pushing in. A fly lands on his nose. His eye twitches and his jaw grinds.

2-2.6 s, THROUGH THE EYE: The camera accelerates into his eye. The black pupil fills the screen, and the empty blue sea is reflected inside it. The reflection grows until it IS the real sea.

2.6-4.6 s, BEACH: Still moving, the camera flies backward away from that sea, past Kojiro's shoulder, revealing him from behind at the water's edge, one foot tapping impatiently. One official yawns, the other sleeps.

4.6-5.4 s, ROCKET UP: Without stopping, the camera shoots backward and up into the sky. Kojiro, the pines and the beach shrink below in one unbroken pull-out until the whole island is visible.

5.4-7 s, ISLAND: The tiny island alone in a huge cobalt sea, the camera orbiting. A white gull flies close past the lens.

7-7.8 s, DIVE WITH THE GULL: The camera locks behind the gull and dives with it, straight down at the island. The beach rushes up, Kojiro grows from a dot to full size, the gull peels away, and the camera swoops low to the sand and looks up at him.

7.8-9.6 s, HERO: Low angle, Kojiro towering against the sky, the camera rising toward his face. He snaps his chin up and breaks into a huge smug grin. The officials tremble behind him.

9.6-10.2 s, THROUGH THE TOOTH: The camera rushes into his grin, to one big shiny tooth. Its white gleam fills the screen. That gleam becomes the white gleam on polished steel.

10.2-12.2 s, BLADE: The camera pulls back from the steel, revealing that it is Kojiro's drawn sword, held out in front of him with both hands. The camera then races along the absurdly long blade from handle to tip. A drifting pine needle touches the edge and splits in two.

12.2-12.8 s, THROUGH THE GLINT: A star-shaped glint flares at the tip of the blade. The camera flies into it until warm golden light fills the screen. That glow becomes the sun low over the sea.

12.8-15 s, RIVAL: The camera eases back from the sun, revealing a tiny rowing boat beneath it with one dark, wild-haired silhouette. Kojiro's long profile slides into the near foreground, out of focus, his eye narrowing. Slow drift toward the boat until the end.

ACTING: expressive hand-drawn motion. Poses snap, overshoot and settle. Hair, sleeves and cloth follow through.

NARRATOR, deep, dry, fast male storyteller, voice only, no character moves their lips to it: "Kojiro has stood on this beach for hours, and his enemy still has not come. It is 1612, on a tiny island in Japan. Sasaki Kojiro is the most feared swordsman alive. He carries a blade three feet long. Nobody has ever got close to him. Across the water, a rival is coming."

CAPTIONS: the narrator's exact words, 2 to 4 words at a time on one line, small bold rounded yellow letters with a thin dark outline, lower middle of the screen. Captions stay fixed while the camera moves. No other text.

SOUND: surf, wind, fly buzz, a deep whoosh on every zoom passage, gull cry on the dive, bright ting on the tooth, long metallic ring along the blade, distant oar creak at the end. No music.
```

**What that take taught us** (already built into `system.md`)

- All five passages worked without a cut.
- The narration had 53 words in one block. One caption line was skipped and others landed on the wrong view. Now: 42 words at most, each line written inside its own view.
- The lead's face and trousers changed in later views. Now: 3 markers are repeated at the start of every view.

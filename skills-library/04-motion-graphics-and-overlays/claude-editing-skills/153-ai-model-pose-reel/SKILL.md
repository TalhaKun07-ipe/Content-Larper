---
name: "153-ai-model-pose-reel"
description: "Turns one photo of a model wearing an outfit into a ready-to-paste AI-video prompt set for a 10 s vertical single-take pose reel (static camera, face cropped, calm to turn to energy beat to confident close). Input is the on-body photo, output is text prompts only. Use when the user wants an on-body apparel reel, try-on video, multi-pose fashion reel, model pose video prompt, or a Veo/Flow/Kling prompt for a garment."
---

# 153 · Model Pose Reel

Job: read the user's photo of a model wearing an outfit and write the complete prompt pack (master prompt, negative prompt, short version, workflow) that makes an AI video model produce one unbroken, locked-off, face-cropped pose reel of that same model in that same outfit. The master prompt lives in `system.md`.

## Collect the inputs

Ask once, in one short message, and keep asking until the required image is attached:

1. **Required (P1):** a photo of the model wearing the outfit. Ideally front-facing, evenly lit, outfit visible from shoulders to mid-thigh.
2. Optional: extra close-ups of garment details (print, neckline, cuffs); product name; key benefit or vibe (for example "flowy movement"); which energy beat they want (hair toss, sway, shrug, twirl); duration (9-10 s default).

Never invent, generate or substitute the image. If no image is attached, ask again.

## Analyse the image(s)

| Read from the image | Use it for |
|---|---|
| Garment type and category (top, dress, kurti, jacket, skirt set) | PRODUCT CATEGORY, choice of energy beat |
| Colours and print, in hex-like names (e.g. "deep teal #1F6F6B base, cream #F2E8D5 floral") | PRODUCT COLORS |
| Fabric look (stretch knit, cotton, chiffon, satin) and fit (fitted, relaxed, flared) | PRODUCT FEATURES |
| Neckline, sleeve style, hem length, waist details | PRODUCT FEATURES, identity lock |
| Model look: build, skin tone, hair length and style, visible accessories | TALENT DIRECTION (match the person, do not replace them) |
| Framing: is the face visible, how far down the photo goes | whether the reel crop (chin-down to mid-thigh) works |
| Background and lighting | ENVIRONMENT and LIGHTING (keep the locked daylight and plain backdrop unless the photo's is already plain and light) |

When unclear: ask if it changes the garment (hidden print, unknown length). Otherwise choose the safest default and say so in the assumptions line (e.g. unknown fabric: "soft woven fabric"; cluttered background: plain light backdrop; no hair visible: skip the hair toss and use a sway or shrug).

## Fill the system

Open `system.md` and use Section 12 (MASTER PROMPT) as the template, Section 13 (swap instructions), Section 14 (negative prompt).

- `[PRODUCT IMAGE]` in PRODUCT IDENTITY LOCK: name the attached photo ("the attached photo of the model wearing the outfit"); the garment and the model must match it.
- `[PRODUCT NAME]`, `[PRODUCT CATEGORY]`, `[PRODUCT FEATURES]`, `[PRODUCT COLORS]`, `[KEY BENEFIT]` in PRODUCT CONTEXT: fill from the analysis (or the user's words).
- TALENT DIRECTION: the source describes a casting brief. Because the model is given by the photo, rewrite this one paragraph to describe the photographed person (build, skin tone, hair) and add "match the person in the attached photo exactly". Keep the rest of the paragraph: confident posture, fluid graceful movement, fully clothed, tasteful, face cropped by framing, no face-covering gestures.
- POSE CHOREOGRAPHY step (4): keep the hair toss if hair is visible and loose; for outerwear or structured pieces use a shrug or shoulder roll, for flowy skirts or dresses a small sway or twirl-free hem swing, for interesting cuffs a sleeve push (Section 13). Keep the calm, turn, peak, calm, close shape.
- Locked and untouched: HARD ROTATION LIMIT (30-40 degrees), CAMERA, LENS/LOOK, LIGHTING, MOTION, COMPOSITION, EDITING, AUDIO, COLOR GRADING, TECHNICAL / CONSISTENCY, NEGATIVE CONSTRAINTS, and the whole Section 14 negative prompt.

## Deliver

1. **Final prompt:** the full Section 12 master prompt with every placeholder filled, in one code block, ready to paste.
2. **Negative prompt:** Section 14 verbatim in a second code block.
3. **Short version:** one paragraph under 600 characters (single take, locked camera, face cropped at chin, garment and model match the photo, five-beat pose flow, 30-40 degree turns only, daylight, plain backdrop, music) for tools with short limits.
4. **Workflow** (adapted to this image): attach the user's on-body photo as the image/reference input and generate ONE clip, no start/end-frame stitching; if the camera drifts, restate "locked-off, zero camera movement" and generate 6-8 s then extend or loop; check print and fit consistency during the energy beat and regenerate on drift; add one continuous upbeat track in post if the tool's audio is unreliable; optional "shop now" text in the last 1-2 s in post.
5. **Three lines:** Assumed (list defaults chosen); Check (garment colour/print stable, face never above crop line, turns stay under about 40 degrees and reverse smoothly, one unbroken take); Fix (turn stalls or snaps: lower the rotation cap and regenerate; face appears: restate the chin-height top edge; print warps: shorter duration and a closer detail photo).

## Rules

- Output text only; no tools needed, works in a plain chat. Never claim a video was generated.
- Keep the user's model and outfit exactly as photographed: no redesign, recolour or restyling.
- Fashion-appropriate, fully clothed, non-suggestive posing only.
- Plain English, no emoji.

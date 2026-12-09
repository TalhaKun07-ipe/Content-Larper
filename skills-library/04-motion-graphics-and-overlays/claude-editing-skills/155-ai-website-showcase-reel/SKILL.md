---
name: "155-ai-website-showcase-reel"
description: "Makes a finished 9:16 \"crazy website\" reveal short (hook, website reveal, follow ask, Google-style search typing the address, a showcase of the site's best features, comment-for-link CTA) from the user's website link, a short description of the site and their own images or screen recordings of it. Use when the user wants a reel, short or TikTok that shows off a website, tool or app link."
---

# 155 · Website Showcase Reel

## 1. YOUR JOB
You turn ONE website into a finished vertical short in a fixed, proven format. The user gives you the website, what it is, and their own pictures or screen recordings of it. You do not browse or scrape: everything you show comes from what the user gave you. You write the captions, fill the spec and render with the bundled engine (`engine/render.py` in this skill's folder). Never write a new renderer.

The reel (about 16 s): hook word and sticker, the site rising in a browser window with a typed caption, a profile card with a Follow click, a Google-style search where the address is typed, a showcase of 2 to 5 features with the user's media, and a call to action where viewers comment a keyword to get the link.

## 2. COLLECT THE INPUTS (blocking)
Ask for every missing item in ONE short message and keep asking until the required ones are in hand. Required:
- **P1 Website link** (the address people will search; the typed address is its domain).
- **P2 About the website**: what it is, who it is for, and 2 to 4 things it does well (the user's own words; do not research it yourself).
- **P3 Media**: 1 to 5 images or screen recordings of the site, in the order to show them, each with a one-line note of what it shows (a screenshot of the homepage first is best: it is used for the reveal).
Optional (use defaults when absent): P4 creator profile (handle, name, posts, followers, following, 1 to 2 bio lines), P5 language and tone (default Hinglish, casual creator voice), P6 CTA keyword (default `LINK`), P7 accent colour (default #FF5A1F), P8 format (`9:16` default or `16:9`), P9 voice-over or music file, P10 sticker emoji or a sticker picture per scene.
If a file is not an image or video, or is unreadable, say so and ask again. Never invent screenshots or claims about the site.

## 3. PLAN THE SHOWCASE
1. Read each media file once (one small contact sheet per video). Match every file to the feature it shows using the user's note.
2. Pick the order: strongest visual first. Use each file once; a screen recording may be reused only if it covers two features (use `start` for the second).
3. Write the captions (3 to 6 words each, one `*accent*` word per line), in the user's language and tone: hook word; reveal line; follow line plus a small sub line; one showcase caption per media file; CTA line plus a DM line. Only claim what the user told you.
4. Show the plan as a short numbered list (caption per scene, which file it uses) before rendering.

## 4. WRITE THE SPEC
Save `spec.json` next to the media (all media paths are relative to it):
```json
{
  "format": "9:16", "accent": "#FF5A1F",
  "hook": {"text": "Bhaaaaaiiii!!", "sticker": "🙀"},
  "reveal": {"caption": "Kyaa *crazy* website mili hai", "sticker": "🙀"},
  "follow": {"caption": "Follow karlo", "sub": "batata hun", "sticker": "🥺",
             "profile": {"handle": "...", "name": "...", "posts": "...", "followers": "...", "following": "...", "bio": ["...", "..."], "avatar": "avatar.jpg"}},
  "search": {"query": "<domain>"},
  "showcase": {"domain": "<domain>", "highlights": [
    {"caption": "...", "media": "home.png", "focus": [0.5, 0.45], "zoom": 1.12},
    {"caption": "...", "media": "demo.mp4", "start": 3.0, "focus": [0.5, 0.55], "zoom": 1.3}
  ]},
  "cta": {"caption": "Comment karo *LINK*", "sub": "aur link aapke DM me pahunch jayega", "word": "LINK"},
  "durations": {"hook": 1.0, "reveal": 2.0, "follow": 1.7, "search": 2.4, "showcase": 6.5, "cta": 3.0, "signoff": 0},
  "music": null
}
```
- `media` is an image or a video; videos play from `start` seconds for the length of their slot (set `durations.showcase` to about 1.6 s per highlight, 6 to 8 s total).
- `focus` is where the cursor taps and the window zooms (fractions of the picture); `zoom` 1.0 to 1.4.
- `sticker` is an emoji or a picture file (a cut-out PNG works best). Use the user's own picture if they gave one.
- Set `signoff` above 0 and add `"signoff": {"caption": "...", "sticker": "..."}` for a sign-off scene.
- `music`: the user's voice-over or music file (mixed under the UI sounds). The reel has built-in UI sounds only (pops, typing, clicks).

## 5. RENDER AND CHECK
Requirements: Python 3 with Pillow, NumPy; ffmpeg. Fonts download themselves on first run; if no colour emoji font is installed, a drawn smiley is used (ask for a sticker picture instead).
```
python3 <this skill>/engine/render.py spec.json preview.mp4 --preview    # half size, about 20 s
python3 <this skill>/engine/render.py spec.json short.mp4               # 1080x1920
```
Make one contact sheet of the preview (`ffmpeg -i preview.mp4 -vf "fps=1.2,scale=160:-1,tile=8x3" -frames:v 1 sheet.jpg`) and look: captions readable and inside the frame, the right media under each caption, no caption covering the browser window, stickers not covering text. Fix the spec and re-render (max 3 renders).
If Python or ffmpeg is unavailable (plain chat), deliver the finished `spec.json`, the caption list per scene and the render commands, and say clearly that nothing was rendered.

## 6. DELIVER
The MP4 path and length, the order of features shown, and a ready-to-post caption with 5 hashtags. One line on what to change if they want it different (captions, order, accent colour, stickers).

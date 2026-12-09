# 155 · Website Showcase Reel: parameters

## Parameters
| ID | Parameter | Required | Default | Type | Where |
|---|---|---|---|---|---|
| P1 | Website link | yes | none, must ask | URL | search scene (typed address), browser window address |
| P2 | About the website | yes | none, must ask | text: what it is, who for, 2 to 4 strengths | every caption |
| P3 | Media (images or screen recordings, in order, each with a note) | yes | none, must ask | 1 to 5 files | reveal picture, showcase scene |
| P4 | Creator profile | no | placeholder handle | handle, name, posts, followers, following, 1 to 2 bio lines, avatar | follow scene |
| P5 | Language and tone | no | Hinglish, casual creator voice | text | all captions |
| P6 | Call-to-action keyword | no | LINK | one word | CTA scene |
| P7 | Accent colour | no | #FF5A1F | colour | accent words, chips |
| P8 | Format | no | 9:16 | 9:16 or 16:9 | whole reel |
| P9 | Voice-over or music file | no | none (UI sounds only) | audio | whole reel |
| P10 | Stickers | no | emoji per scene | emoji or picture file | hook, reveal, follow scenes |

## What you get
A rendered 1080x1920 MP4 of about 16 s (silent apart from UI sounds, or with your audio mixed in), plus a ready-to-post caption. The engine runs locally (Python, Pillow, NumPy, ffmpeg); nothing is uploaded.

## The scenes
1. Hook: one stretched exclamation in huge condensed type on a cream page, sticker pops up.
2. Reveal: the first image of the site rises in a rounded browser window, caption types above it.
3. Follow: a profile card opens, a cursor clicks Follow.
4. Search: dark Google-style page, the address is typed with suggestions, Enter.
5. Showcase: your media in a browser window with numbered feature captions, cursor taps and zooms.
6. Call to action: giant keyword behind the caption, a comment box types the keyword.

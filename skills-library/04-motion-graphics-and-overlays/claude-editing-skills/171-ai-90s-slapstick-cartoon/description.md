# 171 · 90s Slapstick Cartoon

| P-ID | Name | Required | Default | Type | Where |
|---|---|---|---|---|---|
| P0 | Output | no | prompts | prompts or generate | prompt pack, or Claude generates in your Flow |
| P1 | Story idea (hunter, target, prize) | no | Claude invents an original chase | text | CAST, SETTING, every GAG block |
| P2 | Length | no | 60 s (4 parts of 15 s) | 30 or 60 s | clip plan |
| P3 | Aspect ratio | no | 9:16 | 9:16 or 16:9 | SETTING line, Flow settings |

## What you get

**prompts:** title, synopsis, Flow settings, a beat sheet and one complete ready-to-paste prompt per 15-second part (fixed
style, camera, cast and sound text plus a timed gag), and the command to join the clips.
**generate:** the finished MP4, generated clip by clip in your own Google Flow, plus the prompts used.

## How it works

1. Claude invents (or takes) the hunter, the target and the prize, and plans one escalating gag per beat.
2. Each clip prompt repeats the same style, camera, cast and sound blocks word for word, so the characters stay on model.
3. You paste the prompts into Google Flow (or Claude does it for you) and join the clips.

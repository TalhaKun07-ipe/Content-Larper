---
name: youtube-router
description: >-
  Zero-bloat skill router for this YouTube Creative Director, Video Editing, Marketing & Channel Ops workspace.
  Consults skills-library/CATALOG.md and loads ONLY the 1-3 relevant skill files for the user's request.
---

# YouTube Skill Router

Do **not** load all skills in `skills-library/`. Follow this exact procedure on every task:

1. **Read Brand & Pipeline Context First**:
   - Check `brand/BRAND_SYSTEM.md`, `brand/ABOUT_ME.md`, and `brand/STYLE_LOG.md`.
   - If working on a specific video or handoff, check `projects/<slug>/BRIEF.md` and `channel/AGENT_WORKFLOW.md`.
   - If the user is using `ytb-edit-kit` workflows, also check `brand/design.md` / `brand/design.json` if present.
2. **Classify the Request (Pick Your Agent Hat)** and open ONLY the matching folder in `skills-library/`:
   - **Creative Direction / Brand / Concept Grilling** -> `skills-library/06-creative-direction-and-grilling/` (and `.agents/skills/grill-me/`)
   - **Topic ideas, niche validation, outlier research, script breakdowns** -> `skills-library/01-research-and-strategy/`
   - **Full YouTube edit, cutting pauses, screen demo, audio mix, HyperFrames edit, 16:9 export** -> `skills-library/02-long-form-editing/`
   - **YouTube Shorts, Reels, TikTok, auto-clipping moments from a long video** -> `skills-library/03-short-form-and-clipping/`
   - **Animated captions, motion graphics, kinetic text, Remotion + FFmpeg overlays** -> `skills-library/04-motion-graphics-and-overlays/` (read `claude-editing-skills/INDEX.md` first and open only 1–2 matching presets)
   - **Faceless AI video generation** -> `skills-library/05-faceless-and-ai-video/`
   - **Marketing & Growth (packaging, SEO, titles, thumbnails, retention script fixes, calendar, repurposing)** -> `skills-library/07-marketing-and-growth/` + `01-research-and-strategy/`
   - **Channel Handler / Ops (draft upload, schedule metadata, playlists, comments, analytics/retention pull)** -> `skills-library/08-channel-ops-and-uploading/` + `channel/` + `mcps/`
3. **Read Only What You Need**:
   - Consult `skills-library/CATALOG.md` if unsure, then read ONLY the 1–3 specific `SKILL.md` / sub-skill files needed.
4. **Grill Before Guessing & Protect Draft Safety**:
   - Whenever creative direction, titles, thumbnails, or pacing are ambiguous, use `ask_question` (clickable choices).
   - **Never set a YouTube upload to `public` automatically** — always stage uploads as `private` or `unlisted` drafts.
5. **Close the Feedback Loop**:
   - Log user style feedback or analytics/retention takeaways as dated rules in `brand/STYLE_LOG.md` (and performance metrics in `channel/ANALYTICS_LOG.md`).

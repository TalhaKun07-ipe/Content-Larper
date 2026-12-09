# 3-Agent YouTube Operating Pipeline

All three specialist roles run inside this single workspace so they share `brand/BRAND_SYSTEM.md`, `brand/ABOUT_ME.md`, `brand/STYLE_LOG.md`, and each project's `BRIEF.md` — **while loading only their own skills on demand**.

---

## Role 1: Video Editor Agent
- **Skill Folders:** `02-long-form-editing/`, `03-short-form-and-clipping/`, `04-motion-graphics-and-overlays/`, `05-faceless-and-ai-video/`
- **Reads First:** `brand/BRAND_SYSTEM.md`, `brand/STYLE_LOG.md`, `projects/<slug>/BRIEF.md`
- **Owns:**
  - Raw cuts, silence tightening (`tools/tighten.py`), audio loudness leveling (`-14 LUFS`), motion graphics/captions, and final renders.
  - Shorts extraction (`03-short-form-and-clipping/`) when clips are requested.
- **Outputs & Handoff:**
  - Final video(s) in `projects/<slug>/05-exports/`
  - Clean transcript / `words_tight.json` in `projects/<slug>/02-audio/`
  - Marks `[x] Edited & Exported` in `projects/<slug>/BRIEF.md` and updates `channel/CONTENT_CALENDAR.md` to `Packaging`.

---

## Role 2: Marketing & Growth Agent
- **Skill Folders:** `01-research-and-strategy/`, `07-marketing-and-growth/`, `06-creative-direction-and-grilling/`
- **Reads First:** `brand/ABOUT_ME.md`, `brand/BRAND_SYSTEM.md`, `projects/<slug>/BRIEF.md`, and the transcript in `02-audio/`
- **Owns:**
  - Pre-shoot trend/outlier research, hook sharpening, and format testing (BUET stories, study help, vents, how-tos).
  - Post-edit packaging: grills title/thumbnail options with `ask_question`, writes SEO description, chapters (timestamps), tags, pinned comment idea, and Shorts clip timestamps.
- **Outputs & Handoff:**
  - Fills the **Marketing Packaging** section in `projects/<slug>/BRIEF.md`.
  - Updates `channel/CONTENT_CALENDAR.md` to `Ready for Draft Upload`.

---

## Role 3: Channel Handler / Ops Agent
- **Skill Folders:** `08-channel-ops-and-uploading/` + MCPs in `mcps/youtube-uploader-mcp/` and `mcps/yt-studio-mcp/`
- **Reads First:** `projects/<slug>/BRIEF.md` (Marketing Packaging), `projects/<slug>/05-exports/`
- **Owns:**
  - **Uploading & Metadata Staging (`youtube-uploader-mcp`):** Uploads the export MP4, thumbnail (`< 2 MB`), `.srt` captions, title, description, chapters, and tags.
  - **Channel Management & Analytics (`yt-studio-mcp`):** Organizes playlists, summarizes viewer comments, and pulls CTR / AVD / retention drop-off data after launch.
- **STRICT PUBLISHING SAFETY RULE:**
  - **ALWAYS upload with `privacy_status: "private"` (or `"unlisted"` if asked for a review link).**
  - **NEVER set `privacy_status: "public"` automatically.** The creator reviews the draft in YouTube Studio and clicks Publish manually.
- **Closed Feedback Loop (Self-Improving Channel):**
  - Logs 48-hour / 7-day CTR, retention drop-offs, and audience questions in `channel/ANALYTICS_LOG.md`.
  - Appends concrete editing/hook lessons (e.g., *"viewers dropped at 0:25 long intro — open straight on the punchline"*) to `brand/STYLE_LOG.md` so the Editor and Marketing agents automatically adapt on the next video.

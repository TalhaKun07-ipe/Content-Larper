# Content Larper

**An AI-native YouTube Creative Director, Video Editing, Marketing & Channel Ops workspace** built for **Google Antigravity**, **Claude Code**, **OpenAI Codex**, **Cursor**, and any other skill-capable coding agent.

Turn raw talking-head rants, screen recordings, or study/how-to footage into tightly paced, loudness-mastered (`-14 LUFS`) YouTube videos, custom thumbnails, SEO packaging, Shorts spin-offs, and draft uploads — **in your own evolving visual brand**, without loading 150+ skills into context at once.

---

## Why This Repo Exists

Most AI video/creator setups either:
1. Stuff 100+ skills into `.agents/skills/` or `.claude/skills/`, bloating your agent's context window and slowing every turn, **or**
2. Guess your editing taste, hooks, and titles instead of interviewing you first and remembering your feedback.

**Content Larper** solves both with three design principles:
- **Zero-Bloat On-Demand Skill Routing:** Only **2 lightweight skills** (`youtube-router` + `grill-me`) auto-load. Everything else lives in `skills-library/01`–`08` and is read strictly on demand via [`skills-library/CATALOG.md`](./skills-library/CATALOG.md).
- **Grill First, Never Guess:** Your agent interrogates you with sharp multiple-choice questions (`grill-me`) before locking brand colors, pacing, hooks, titles, or thumbnails.
- **Long-Term Taste Memory:** Every edit note (*"use bold yellow marker pops for stats"*, *"cut dead air tighter"*) and post-publish analytics pattern is logged with a date in [`brand/STYLE_LOG.md`](./brand/STYLE_LOG.md) so future videos automatically inherit your taste.

---

## How the 3-Agent Pipeline Works

All three specialist roles operate inside this single workspace, sharing `brand/` context and passing work cleanly through each video's `BRIEF.md` and `channel/` files:

```mermaid
flowchart LR
    Creator["Creator (Raw Video / Idea)"] --> Grill["grill-me<br/>Lock Hook & Angle"]
    Grill --> Editor["1. Video Editor Agent<br/>(skills 02, 03, 04, 05)"]
    Editor -->|"05-exports/*.mp4 + transcript.txt"| Marketing["2. Marketing & Growth Agent<br/>(skills 01, 06, 07)"]
    Marketing -->|"Titles, Thumbnails, SEO, Chapters, Shorts in BRIEF.md"| Handler["3. Channel Handler / Ops<br/>(skill 08 + mcps/)"]
    Handler -->|"STRICT: private/unlisted draft only"| Studio["YouTube Studio<br/>(Creator clicks Publish)"]
    Studio -->|"CTR, AVD, Retention, Comments"| Analytics["channel/ANALYTICS_LOG.md"]
    Analytics -->|"Dated pacing & hook rules"| StyleLog["brand/STYLE_LOG.md"]
    StyleLog -.->|"Shapes next video"| Editor
    StyleLog -.->|"Shapes next hook/title"| Marketing
```

See [`channel/AGENT_WORKFLOW.md`](./channel/AGENT_WORKFLOW.md) for the exact handoff checklist.

---

## Zero-Bloat Skills Architecture

Only `.agents/skills/youtube-router/` and `.agents/skills/grill-me/` are mounted for auto-discovery. When you ask for a task, the router checks [`skills-library/CATALOG.md`](./skills-library/CATALOG.md) and reads **only the 1–3 relevant files**:

| Folder | Role | Included Capabilities |
| :--- | :--- | :--- |
| `01-research-and-strategy/` | Marketing / Pre-Shoot | 18 YouTube research skills (`TubeLabHQ/youtube-research-skills`): outlier research, niche validation, title formulas, thumbnail concepts, comment mining, script breakdowns |
| `02-long-form-editing/` | Video Editor | `ytb-edit-kit`, `hyperframes` (9 skills), FFmpeg essentials, audio mixing, captions, screen demos, QA, MoviePy, 16:9 export |
| `03-short-form-and-clipping/` | Video Editor | `autoclip`, `product-board`, `template-cloner` (`zhouxiaoka/autoclip`), `vertical-shorts` |
| `04-motion-graphics-and-overlays/` | Video Editor | `remotion-ffmpeg-skill`, `remotion/` (14 skills), `motion-design-craft`, + 87 visual/caption presets indexed in `claude-editing-skills/INDEX.md` (never bulk-loaded) |
| `05-faceless-and-ai-video/` | Video Editor | `ai-antigravity-video-skill` (faceless AI story/explainer workflows) |
| `06-creative-direction-and-grilling/` | Creative Director | `grill-me` (`mattpocock/skills`) |
| `07-marketing-and-growth/` | Marketing & Growth | `claude-youtube` (`SKILL.md` + 14 sub-skills: SEO, hooks, thumbnails, retention scripting, calendar, repurposing) + `youtube-automation-agent` workflow patterns |
| `08-channel-ops-and-uploading/` | Channel Handler | Docs & safety runbooks for `youtube-uploader-mcp` and `yt-studio-mcp` (servers staged in `mcps/`) |

---

## Quick Start (Antigravity, Claude Code, Codex, Cursor)

### 1. Prerequisites
- **FFmpeg** (`ffmpeg` & `ffprobe` on `PATH` — Windows: `winget install Gyan.FFmpeg` · macOS: `brew install ffmpeg`)
- **Python 3.10+** and **`uv`** (for fast isolated script runs)
- **Node.js** (if using HyperFrames or Remotion motion graphics)
- **OBS Studio** (recommended free recorder: `1920x1080`, `30 fps`, `.mkv` with auto-remux to `.mp4`, RNNoise + Gain + Compressor + Limiter filters)

### 2. Clone & Install Python Tools
```bash
git clone https://github.com/TalhaKun07-ipe/Content-Larper.git
cd Content-Larper
pip install -r requirements.txt
```

### 3. Open in Your AI Coding Agent
The repo ships with entry-point instructions for all major agents:
- **Antigravity:** reads [`GEMINI.md`](./GEMINI.md) + [`AGENTS.md`](./AGENTS.md) + `.agents/skills/`
- **Claude Code:** reads [`CLAUDE.md`](./CLAUDE.md) + [`AGENTS.md`](./AGENTS.md)
- **OpenAI Codex / Cursor / Others:** reads [`AGENTS.md`](./AGENTS.md) + `.agents/skills/`

### 4. Make the Brand Yours First
The `brand/` folder includes a real working example (`BRAND_SYSTEM.md`, `ABOUT_ME.md`, `STYLE_LOG.md`) so you can see how the taste memory looks in practice. To replace it with your own channel identity, start your first session with:

```text
Read AGENTS.md and grill me using grill-me to overwrite brand/ABOUT_ME.md, brand/BRAND_SYSTEM.md, and brand/STYLE_LOG.md with my own channel personality, colors, typography, and editing style.
```

---

## End-to-End Video Workflow

1. **Create a New Project Folder:** Copy `projects/_template/` to `projects/YYYY-MM-DD-<slug>/` (or tell your agent *"start a new video project for `<topic>`"*).
2. **Grill the Hook (Optional Pre-Shoot):** Ask the agent to grill your angle and first 15 seconds before hitting record.
3. **Drop Raw Footage in `01-raw/`:** Record in OBS Studio (`1080p 30fps`) and move the `.mp4` into `projects/YYYY-MM-DD-<slug>/01-raw/`.
4. **Edit & QA:** Tell your agent:
   ```text
   See the raw video in projects/YYYY-MM-DD-<slug>/01-raw/, grill me on target length and visual polish, then edit it and verify loudness (-14 LUFS) and QA frames.
   ```
   - Cuts dead air along exact FFmpeg `silencedetect` speech boundaries (`±0.08s` padding + `12ms` audio fades).
   - Generates branded chapter cards, bold emphasis strips, and stat flashes in your `brand/` palette.
   - Masters final audio to `-14 LUFS` / `<= -1.0 dBFS` true peak and verifies frames visually before handing over `05-exports/`.
5. **Marketing Packaging & Thumbnails:** Ask the agent to fill `BRIEF.md` with researched Title options, custom `1920x1080` thumbnails (`03-assets/`), SEO description, chapters, tags, pinned comment, and Top 3 Shorts timestamps.
6. **Upload Safely as a Draft (Manual or MCP):**
   - **Manual:** Copy-paste Title, Description, Tags, and upload `05-exports/*.mp4` + `03-assets/*.jpg` in YouTube Studio.
   - **Automated Drafts (Optional):** Follow [`mcps/SETUP_OAUTH.md`](./mcps/SETUP_OAUTH.md) to connect `youtube-uploader-mcp` and `yt-studio-mcp`. **Safety rule:** automated uploads are strictly restricted to `private` or `unlisted` drafts — you always click final Publish yourself.
7. **Give Feedback & Compound:** Tell the agent what to change (*"cut faster"*, *"move overlays lower"*). It logs the rule in `brand/STYLE_LOG.md` so every future video gets sharper automatically.

---

## Workspace Layout

```text
Content-Larper/
├── AGENTS.md                   # Core operating rules (all agents)
├── CLAUDE.md                   # Claude Code entrypoint
├── GEMINI.md                   # Antigravity / Gemini entrypoint
├── .agents/skills/             # ONLY youtube-router & grill-me (zero bloat)
├── skills-library/             # 8 categorized on-demand skill folders + CATALOG.md
├── brand/                      # ABOUT_ME.md, BRAND_SYSTEM.md, STYLE_LOG.md, design.md
├── channel/                    # AGENT_WORKFLOW.md, CONTENT_CALENDAR.md, ANALYTICS_LOG.md
├── mcps/                       # Staged youtube-uploader-mcp & yt-studio-mcp + SETUP_OAUTH.md
├── projects/_template/         # Clean template copied for each new video (raw projects gitignored)
├── sfx/                        # Sound effects (includes pop_soft.wav)
├── tools/                      # ytb-edit-kit Python helpers (transcribe, tighten, captions, edit_kit)
└── requirements.txt
```

---

## Upstream Open-Source Credits

This workspace curates, integrates, and routes skills and tools from:
- [TubeLabHQ/youtube-research-skills](https://github.com/TubeLabHQ/youtube-research-skills)
- [iamaanahmad/agents-video-editing-skills](https://github.com/iamaanahmad/agents-video-editing-skills)
- [Mohcen56/ytb-edit-kit](https://github.com/Mohcen56/ytb-edit-kit)
- [zhouxiaoka/autoclip](https://github.com/zhouxiaoka/autoclip)
- [kajisho5/remotion-ffmpeg-skill](https://github.com/kajisho5/remotion-ffmpeg-skill)
- [remotion-dev/skills](https://github.com/remotion-dev/skills)
- [pihu26112005/claude-editing-skills](https://github.com/pihu26112005/claude-editing-skills)
- [monu564100/ai-antigravity-video-skill](https://github.com/monu564100/ai-antigravity-video-skill)
- [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes)
- [agricidaniel/claude-youtube](https://github.com/agricidaniel/claude-youtube)
- [aaronckj/yt-studio-mcp](https://github.com/aaronckj/yt-studio-mcp)
- [anwerj/youtube-uploader-mcp](https://github.com/anwerj/youtube-uploader-mcp)
- [darkzOGx/youtube-automation-agent](https://github.com/darkzOGx/youtube-automation-agent)
- [mattpocock/skills (`grill-me`)](https://github.com/mattpocock/skills)

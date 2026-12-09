# YouTube MCP OAuth Setup Guide (Stage Now, Connect When Ready)

Both MCP servers are staged locally in `mcps/`. Neither can touch your YouTube channel until you create your own Google Cloud OAuth `client_secret.json` and authorize it.

> **Draft-Only Safety Rule:** Even after connecting OAuth, the Channel Handler agent is configured to **ONLY upload as `private` or `unlisted`**. You always click the final **Publish** button yourself in YouTube Studio.

---

## Step 1: Create One Google Cloud Project & `client_secret.json` (~5 min)
Both MCPs can share the same Google Cloud project:
1. Go to [Google Cloud Console](https://console.cloud.google.com/) → **New Project** (e.g. `MyYouTubeStudio`).
2. **APIs & Services → Library**: enable:
   - **YouTube Data API v3** (used by both MCPs)
   - **YouTube Analytics API** (used by `yt-studio-mcp` for retention/CTR reports)
3. **APIs & Services → OAuth consent screen**: choose **External** → fill app name/email → under **Audience / Test Users**, add your YouTube Google email.
4. **APIs & Services → Credentials → Create Credentials → OAuth client ID → Desktop app** → download the JSON and save it safely outside git (e.g., `C:\Users\USER\.secrets\youtube_client_secret.json`).
5. When authorizing, Google shows *"Google hasn't verified this app"* because of upload/caption scopes (`youtube.upload`, `youtube.force-ssl`). Click **Advanced → Go to <AppName> (unsafe)** — normal for personal OAuth apps.

---

## Step 2: `yt-studio-mcp` (Analytics, Comments, Playlists, Captions)
Runs in Python via `uv` (already installed at `C:\Users\USER\.local\bin\uv.exe`):
```powershell
cd c:\Users\USER\Desktop\youtube\mcps\yt-studio-mcp
uv run yt-studio-mcp auth --client-secret "C:\Users\USER\.secrets\youtube_client_secret.json"
```
To add to Antigravity / Claude MCP config later:
- **Command:** `uv`
- **Args:** `["run", "--directory", "c:\\Users\\USER\\Desktop\\youtube\\mcps\\yt-studio-mcp", "yt-studio-mcp"]`

*(See [yt-studio-mcp README](file:///c:/Users/USER/Desktop/youtube/mcps/yt-studio-mcp/README.md) for all tools and `dry_run=true` support.)*

---

## Step 3: `youtube-uploader-mcp` (Draft Uploads, Thumbnails, Scheduling)
`youtube-uploader-mcp` is a Go project, and `go` is **not** currently installed on your PATH. You have two easy options when you're ready to upload:
- **Option A (Fastest — Prebuilt Binary):** Download `youtube-uploader-mcp-windows-amd64.exe` from [GitHub Releases](https://github.com/anwerj/youtube-uploader-mcp/releases) and place it in `c:\Users\USER\Desktop\youtube\mcps\youtube-uploader-mcp\`.
- **Option B (Build from Source):** Install Go (`winget install GoLang.Go`), open a new terminal, and run:
  ```powershell
  cd c:\Users\USER\Desktop\youtube\mcps\youtube-uploader-mcp
  go build -o youtube-uploader-mcp.exe .
  ```

MCP config entry when ready:
- **Command:** `c:\Users\USER\Desktop\youtube\mcps\youtube-uploader-mcp\youtube-uploader-mcp.exe`
- **Args:** `["-client_secret_file", "C:\\Users\\USER\\.secrets\\youtube_client_secret.json"]`

*(See [youtube_oauth2_setup.md](file:///c:/Users/USER/Desktop/youtube/mcps/youtube-uploader-mcp/youtube_oauth2_setup.md) for full scope details.)*

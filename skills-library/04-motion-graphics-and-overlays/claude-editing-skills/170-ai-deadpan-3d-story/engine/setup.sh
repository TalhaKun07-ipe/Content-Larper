#!/bin/bash
# setup.sh: one-time install for the 3D story engine (run from this folder). Needs node 18+, python 3.10+, ffmpeg and Google Chrome.
set -e; cd "$(dirname "$0")"
command -v ffmpeg >/dev/null || { echo "install ffmpeg first"; exit 1; }
[ -x "${CHROME:-/usr/bin/google-chrome}" ] || echo "warn: Chrome not found at ${CHROME:-/usr/bin/google-chrome}; set CHROME=/path/to/chrome"
npm install --silent
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q edge-tts numpy scipy pillow
# the example reel's cast (Microsoft Rocketbox, MIT); extras get small textures
.venv/bin/python fetch_assets.py avatar Male_Adult_13 Female_Adult_01 Male_Adult_10 Police_Male_03
.venv/bin/python fetch_assets.py avatar Business_Male_07 Female_Adult_15 Construction_Male_07 --small
.venv/bin/python fetch_assets.py anim m_wave_01 m_idle_touch_hair_01 m_idle_neutral_01 m_walk_neutral f_wave_01 f_walk_neutral f_idle_neutral_01 m_claphands_01 f_claphands_01
.venv/bin/python fetch_assets.py animal Bird_Sparrow_01
echo "ready: .venv/bin/python voice.py reels/wrong-wave work && ./seg.sh wrong-wave work && .venv/bin/python post.py reels/wrong-wave work"

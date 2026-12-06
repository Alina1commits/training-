#!/usr/bin/env bash
# Free, offline setup. Voice: Kokoro-82M (Apache 2.0, commercial use OK) in a Python 3.12 venv.
set -e
cd "$(dirname "$0")"
pip install -q numpy pillow uv
command -v ffmpeg >/dev/null || sudo apt-get install -y ffmpeg
command -v espeak-ng >/dev/null || sudo apt-get install -y espeak-ng
[ -x /home/user/kokoro-venv/bin/python ] || uv venv -p 3.12 /home/user/kokoro-venv
uv pip install --python /home/user/kokoro-venv kokoro soundfile
echo "ready (set HF_HUB_DISABLE_XET=1 if model download fails)"

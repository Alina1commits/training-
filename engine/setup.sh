#!/usr/bin/env bash
# Free, offline setup: Python packages, Hindi fonts, and the Pratham voice (Piper).
set -e
cd "$(dirname "$0")"
pip install -q piper-tts numpy pillow
command -v ffmpeg >/dev/null || sudo apt-get install -y ffmpeg
mkdir -p voices
B=https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/pratham/medium
[ -f voices/hi_IN-pratham-medium.onnx ] || curl -sL -o voices/hi_IN-pratham-medium.onnx $B/hi_IN-pratham-medium.onnx
[ -f voices/hi_IN-pratham-medium.onnx.json ] || curl -sL -o voices/hi_IN-pratham-medium.onnx.json $B/hi_IN-pratham-medium.onnx.json
echo "ready"

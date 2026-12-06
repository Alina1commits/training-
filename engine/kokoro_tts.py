"""Batch Hindi TTS with Kokoro-82M (Apache 2.0, commercial use OK).
Run with the Kokoro venv python:  kokoro_tts.py JOBS.json
JOBS.json = {"voice": "hm_psi", "speed": 0.9, "lang": "h", "items": [[text, out_wav], ...]}"""
import json, os, sys
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
import numpy as np, soundfile as sf
from kokoro import KPipeline

job = json.load(open(sys.argv[1]))
p = KPipeline(lang_code=job.get("lang", "h"), repo_id="hexgrad/Kokoro-82M")
for text, out in job["items"]:
    a = np.concatenate([r.audio.numpy() for r in p(text, voice=job["voice"], speed=job.get("speed", 0.9))])
    sf.write(out, a, 24000, subtype="PCM_16")

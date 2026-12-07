#!/usr/bin/env python3
"""The user's own narration → clean, breath-free, studio-sounding lines in three tone versions.
audio_user/raw/ashok.m4a (iPhone Voice Memos) → audio_user/<V>/line_XX.wav + lines.json (same format as audio_guide).
Versions:  A = studio warm   B = sweet (soft pitch lift + air)   C = temple glow (A + light hall reverb)
          E = user's 2nd pick: +2 st higher, breaths ducked, no speechnorm, more presence
          D = polished (user's pick: own pitch + modulation, very clean and even, like a clean AI voiceover)
usage: voice_user.py [A B C]"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from breath_gate import breath_duck, gate_gain
from voice_guide import LINES

TAKE = os.environ.get('ST_TAKE', '2')
RAW = os.path.join(HERE, {'1': 'audio_user/raw/ashok.m4a', '2': 'audio_user/raw/take2.m4a'}[TAKE])
SR = 48000
# line spans in the recording (s): split in the long pauses between lines (from the pause map + word timings)
CUTS = {'1': [3.0, 6.42, 9.30, 15.85, 20.60, 25.65, 30.67, 36.95, 43.0, 48.4, 54.2, 57.6, 61.5],
        '2': [1.9, 5.59, 8.35, 13.88, 17.89, 22.86, 28.2, 33.79, 38.94, 43.56, 48.87, 51.57, 55.4]}[TAKE]
# words the user actually said where they differ from the script (captions follow the voice)
SAID = {'2': {0: 'अयोध्या के एक राम मंदिर में… श्रीलंका का पत्थर?'}}.get(TAKE, {})
MAX_INNER = 0.22          # pauses inside a line (comma, …) are shortened to this
EQ = ('highpass=f=85,'
      'equalizer=f=200:t=q:w=1.0:g=1.5,'          # warmth
      'equalizer=f=380:t=q:w=1.2:g=-2.5,'         # less boxy phone sound
      'equalizer=f=3200:t=q:w=1.0:g=2.0,'         # presence / clarity
      'treble=g=2.5:f=9000,'                      # air
      'deesser=i=0.45:m=0.5:f=0.5,'
      'acompressor=threshold=-24dB:ratio=3:attack=6:release=90:makeup=3:knee=4')
VERSIONS = {
    'A': EQ,
    'B': 'rubberband=pitch=1.045:formant=preserved:pitchq=quality,' + EQ + ',aexciter=amount=1.5:drive=4:freq=6000:blend=0',
    'D': EQ + ',acompressor=threshold=-20dB:ratio=4:attack=3:release=60:makeup=2:knee=6,'
          'speechnorm=e=6:r=0.0005:l=1,equalizer=f=5000:t=q:w=1.5:g=1.0,alimiter=limit=0.9:attack=2:release=40',
    'E': 'rubberband=pitch=1.1225:formant=preserved:pitchq=quality:transients=smooth,'      # +2 semitones (user)
          'highpass=f=110,equalizer=f=250:t=q:w=1.0:g=-2,equalizer=f=420:t=q:w=1.2:g=-2,'
          'equalizer=f=3000:t=q:w=1.0:g=3.5,treble=g=3:f=8500,deesser=i=0.5:m=0.5:f=0.5,'
          'acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=2:knee=6,alimiter=limit=0.9:attack=3:release=50',
    # gentle versions (user: E sounded distorted) — natural voice, no pitch shift unless named
    'F': 'highpass=f=80,equalizer=f=350:t=q:w=1.2:g=-1.5,acompressor=threshold=-20dB:ratio=2:attack=10:release=150:makeup=1.5',
    'G': 'highpass=f=80,equalizer=f=350:t=q:w=1.2:g=-1.5,equalizer=f=3000:t=q:w=1.0:g=2,treble=g=1.5:f=9000,'
         'deesser=i=0.3,acompressor=threshold=-20dB:ratio=2:attack=10:release=150:makeup=1.5',
    'H': 'rubberband=pitch=1.0595:formant=preserved:pitchq=consistency:transients=mixed:detector=soft,'
         'highpass=f=80,equalizer=f=350:t=q:w=1.2:g=-1.5,equalizer=f=3000:t=q:w=1.0:g=1.5,'
         'acompressor=threshold=-20dB:ratio=2:attack=10:release=150:makeup=1.5',
    'C': EQ + ',aecho=0.8:0.85:38|71|113:0.22|0.14|0.08',
}


def ff(args):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + args, check=True)


def clean_full(gentle=False):
    out = os.path.join(HERE, 'build/user_dn.wav')
    ff(['-i', RAW, '-ac', '1', '-ar', str(SR), '-af', 'highpass=f=70,afftdn=nr=10:nf=-55:tn=1' if gentle else 'highpass=f=80,afftdn=nr=20:nf=-55:tn=1,afftdn=nr=8:nf=-60', out])
    a, sr = sf.read(out)
    a = a * gate_gain(a, sr)                      # breaths and mouth noise in the pauses → silence
    return a * breath_duck(a, sr, -14.0 if gentle else -28.0)   # breaths inside lines pushed down


def tighten(x):
    """trim silence at both ends; shorten long silent runs inside the line"""
    nz = np.flatnonzero(np.abs(x) > 1e-4)
    x = x[nz[0]:nz[-1] + 1]
    quiet = np.abs(x) < 1e-4
    out, i, n = [], 0, len(x)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            out.append(x[i:i + min(j - i, int(MAX_INNER * SR))])
            i = j
        else:
            j = i
            while j < n and not quiet[j]:
                j += 1
            out.append(x[i:j])
            i = j
    return np.concatenate(out)


def lufs(path):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return float(o.rsplit('I:', 1)[1].split('LUFS')[0])


def main(versions):
    a = clean_full(gentle=all(v in 'FGH' for v in versions))
    lines = []
    for i in range(len(LINES)):
        x = tighten(a[int(CUTS[i] * SR):int(CUTS[i + 1] * SR)])
        lines.append(np.concatenate([np.zeros(int(0.05 * SR)), x, np.zeros(int(0.4 * SR))]))   # room for reverb tail
    for v in versions:
        d = os.path.join(HERE, 'audio_user', v)
        os.makedirs(d, exist_ok=True)
        meta = []
        for i, x in enumerate(lines):
            tmp = os.path.join(d, f'_raw_{i:02d}.wav')
            fn = os.path.join(d, f'line_{i:02d}.wav')
            sf.write(tmp, x, SR)
            ff(['-i', tmp, '-af', VERSIONS[v], fn])
            g = 10 ** ((-18.0 - lufs(fn)) / 20)                    # every line at the same loudness
            y, _ = sf.read(fn)
            y = y * g
            nz = np.flatnonzero(np.abs(y) > 2e-4)
            y = y[max(0, nz[0] - int(0.01 * SR)):nz[-1] + int((0.25 if v == 'C' else 0.06) * SR)]
            y = y / max(1.0, np.abs(y).max() / 0.95)
            f = int(0.02 * SR)
            y[-f:] *= np.linspace(1, 0, f)
            sf.write(fn, y, SR)
            os.remove(tmp)
            meta.append({'file': f'audio_user/{v}/line_{i:02d}.wav', 'text': SAID.get(i, LINES[i][0]), 'mood': LINES[i][1],
                         'dur': round(len(y) / SR, 3)})
        json.dump(meta, open(os.path.join(d, 'lines.json'), 'w'), ensure_ascii=False, indent=1)
        print(v, 'total', round(sum(m['dur'] for m in meta), 2), [m['dur'] for m in meta])


if __name__ == '__main__':
    main(sys.argv[1:] or list(VERSIONS))

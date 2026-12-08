"""Shared timeline for the Kamakhya reel: when each voice line plays, caption chunks, scene bounds.
Voice dir: $ST_AUDIO (default audio_guide = temporary Kokoro guide; audio_user = the user's own recording).
Both dirs hold lines.json: [{file, text, mood, dur}, ...] in script order."""
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.environ.get('KK_AUDIO', 'audio')
L = json.load(open(os.path.join(HERE, AUDIO, 'lines.json'), encoding='utf-8'))
# user: the reel must END on the question -> comment/follow line first, the question last
L = L[:12] + [L[13], L[12]]

# gap before each line (tight: 0.2–0.4 s)
GAPS = [0.05, 0.3, 0.25, 0.3, 0.25, 0.25, 0.3, 0.3, 0.3, 0.25, 0.35, 0.3, 0.45, 0.3]

CAP_FIX = [('तीन दिन', '3 दिन'), ('जून', 'जून')]


def fix(c):
    for a_, b_ in CAP_FIX:
        c = c.replace(a_, b_)
    return c


PLACED = []
t = 0.0
for i, d in enumerate(L):
    t += GAPS[i]
    PLACED.append({'idx': i, 'start': round(t, 3), 'dur': d['dur'], 'text': d['text'], 'file': os.path.join(HERE, d['file'])})
    t += d['dur']
DUR = round(t + 1.2, 2)


def line(i):
    return PLACED[i]


def _silences(path):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'silencedetect=n=-38dB:d=0.1', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    s = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', out)]
    e = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', out)]
    return [((a + b) / 2) for a, b in zip(s, e)]


def _chunks(text, maxc=34, minc=12):
    segs = re.split(r'(?<=[,—…।?!])\s+', text)
    out = []
    for s in segs:
        if out and (len(out[-1]) + len(s) + 1 <= maxc or len(out[-1]) < minc):
            out[-1] = out[-1] + ' ' + s
        else:
            out.append(s)
    if len(out) > 1 and len(out[-1]) < minc:     # a very short tail joins the chunk before it
        out[-2:] = [out[-2] + ' ' + out[-1]]
    return out


def captions():
    cache_f = os.path.join(HERE, AUDIO, 'caps_cache.json')
    if os.path.exists(cache_f) and os.path.getmtime(cache_f) > os.path.getmtime(os.path.join(HERE, AUDIO, 'lines.json')) \
            and os.path.getmtime(cache_f) > os.path.getmtime(__file__):
        return json.load(open(cache_f, encoding='utf-8'))
    caps = []
    for p in PLACED:
        ch = _chunks(p['text'])
        bounds = [0.0]
        if len(ch) > 1:
            sil = _silences(p['file'])
            total = sum(len(c) for c in ch)
            acc = 0
            for c in ch[:-1]:
                acc += len(c)
                est = p['dur'] * acc / total
                near = min(sil, key=lambda x: abs(x - est)) if sil else est
                bounds.append(near if abs(near - est) < 0.6 else est)
        bounds.append(p['dur'])
        for k in range(1, len(bounds) - 1):          # keep every chunk on screen at least 0.5 s
            bounds[k] = min(max(bounds[k], bounds[k - 1] + 0.5), p['dur'] - 0.5)
        for k, c in enumerate(ch):
            caps.append([round(p['start'] + bounds[k], 3), round(p['start'] + bounds[k + 1], 3), fix(c)])
    for k in range(len(caps) - 1):
        if caps[k + 1][0] - caps[k][1] < 1.2:
            caps[k][1] = caps[k + 1][0] - 0.02
    json.dump(caps, open(cache_f, 'w'), ensure_ascii=False, indent=0)
    return caps


def scene_bounds():
    """one scene per story line (0–11), then the CTA (lines 12–13)"""
    b = [0.0] + [line(i)['start'] - 0.2 for i in range(1, 13)] + [DUR]
    return [round(x, 2) for x in b]


if __name__ == '__main__':
    for p in PLACED:
        print(f"{p['start']:6.2f} {p['dur']:5.2f} {p['text']}")
    print('DUR', DUR)
    print('BOUNDS', scene_bounds())
    for c in captions():
        print(c)

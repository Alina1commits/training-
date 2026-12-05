"""Shared timeline: when each voice line plays, caption chunks, scene bounds."""
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, 'audio/lines.json'), encoding='utf-8'))

# (part, index, gap before this line)
ORDER = [('hook', 0, 0.12), ('hook', 1, 0.2),
         ('main', 0, 0.5), ('main', 1, 0.4), ('main', 2, 0.25), ('main', 3, 0.45), ('main', 4, 0.3),
         ('main', 5, 0.3), ('main', 6, 0.25), ('main', 7, 0.5), ('main', 8, 0.45), ('main', 9, 0.3),
         ('main', 10, 0.45), ('main', 11, 0.2), ('main', 12, 0.5),
         ('cta', 0, 0.6), ('cta', 1, 0.2), ('cta', 2, 0.15), ('cta', 3, 0.3), ('cta', 4, 0.12), ('cta', 5, 0.12)]

# caption text only (the voice says the words)
CAP_FIX = [('उन्नीस सौ पैंसठ', '1965'), ('उन्नीस सौ इकहत्तर', '1971'), ('एक सौ बीस किलोमीटर', '120 किलोमीटर'),
           ('बी एस एफ', 'बीएसएफ'), ('बारह सौ साल', '1200 साल')]


def fix(c):
    for a_, b_ in CAP_FIX:
        c = c.replace(a_, b_)
    return c

PLACED = []  # dicts: part, idx, start, dur, text, file
t = 0.0
for part, i, gap in ORDER:
    t += gap
    d = L[part][i]
    PLACED.append({'part': part, 'idx': i, 'start': round(t, 3), 'dur': d['dur'], 'text': d['text'],
                   'file': os.path.join(HERE, d['file'])})
    t += d['dur']
DUR = round(t + 1.6, 2)


def line(part, i):
    return next(p for p in PLACED if p['part'] == part and p['idx'] == i)


def _silences(path):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'silencedetect=n=-38dB:d=0.1', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    s = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', out)]
    e = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', out)]
    return [((a + b) / 2) for a, b in zip(s, e)]


def _chunks(text, maxc=30):
    segs = re.split(r'(?<=[,—…।?!])\s+', text)
    out = []
    for s in segs:
        if out and len(out[-1]) + len(s) + 1 <= maxc:
            out[-1] = out[-1] + ' ' + s
        else:
            out.append(s)
    return out


def captions():
    caps = []
    cache_f = os.path.join(HERE, 'audio/caps_cache.json')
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
        for k, c in enumerate(ch):
            caps.append([round(p['start'] + bounds[k], 3), round(p['start'] + bounds[k + 1], 3), fix(c)])
    # hold each caption until the next one starts (short gaps only)
    for k in range(len(caps) - 1):
        if caps[k + 1][0] - caps[k][1] < 1.2:
            caps[k][1] = caps[k + 1][0] - 0.02
    json.dump(caps, open(cache_f, 'w'), ensure_ascii=False, indent=0)
    return caps


def scene_bounds():
    s = lambda part, i: line(part, i)['start'] - 0.3
    b = [0.0, s('main', 0), s('main', 1), s('main', 3), s('main', 7), s('main', 8), s('main', 10), s('main', 12),
         s('cta', 0), DUR]
    return [round(x, 2) for x in b]


if __name__ == '__main__':
    for p in PLACED:
        print(f"{p['start']:6.2f} {p['dur']:5.2f} {p['text']}")
    print('DUR', DUR)
    print('BOUNDS', scene_bounds())
    for c in captions():
        print(c)

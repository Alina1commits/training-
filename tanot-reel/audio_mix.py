#!/usr/bin/env python3
"""Free score + sound design for Tanot Mata, mixed under the Piper Hindi narration.

usage: audio_mix.py build/mix_raw.wav
"""
import subprocess
import sys

import numpy as np

import tn_timeline as TL

SR = 48000
DUR = TL.DUR
N = int(SR * DUR)
B = TL.scene_bounds()
rng = np.random.default_rng(33)


def ti(sec):
    return int(sec * SR)


def place(buf, x, start):
    i = ti(start)
    j = min(len(buf), i + len(x))
    if j > i >= 0:
        buf[i:j] += x[: j - i]


def env(n, a, r):
    e = np.ones(n)
    ia, ir = int(a * SR), int(r * SR)
    if ia:
        e[:ia] = np.linspace(0, 1, ia)
    if ir:
        e[-ir:] *= np.linspace(1, 0, ir)
    return e


def noise(n, lo, hi, tilt=0.0):
    X = np.fft.rfft(rng.normal(0, 1, n))
    f = np.fft.rfftfreq(n, 1 / SR)
    g = ((f > lo) & (f < hi)) * (np.maximum(f, 1.0) / 1000.0) ** tilt
    y = np.fft.irfft(X * g, n)
    return y / (np.abs(y).max() + 1e-9)


def pluck(freq, dur=4.5, decay=0.9993, bright=0.35):
    p = int(round(SR / freq))
    n = int(dur * SR)
    y = np.zeros(n + p + 1)
    y[:p] = rng.uniform(-1, 1, p)
    for k in range(1, n // p + 1):
        s, e = k * p, min((k + 1) * p, n + p)
        prev = y[s - p:e - p]
        prev1 = np.concatenate([[0], y[s - p:e - p - 1]]) if s - p - 1 < 0 else y[s - p - 1:e - p - 1]
        y[s:e] = decay * ((1 - bright) * 0.5 * (prev + prev1) + bright * prev)
    return y[:n] * env(n, 0.005, 0.8)


def bell(f0=520, dur=4.0, amp=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f0 * r * t + rng.uniform(0, 6)) * np.exp(-t / d)
            for r, a, d in [(0.56, 0.5, 1.6), (0.92, 0.6, 1.2), (1.19, 0.9, 1.0), (1.71, 0.5, 0.7), (2.0, 0.4, 0.6),
                            (2.74, 0.3, 0.45), (3.0, 0.25, 0.4)])
    return amp * y * env(n, 0.002, 0.3) / np.abs(y).max()


def tok(f=320, amp=1.0, dec=0.05):
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / dec) + 0.5 * noise(n, 800, 6000) * np.exp(-t / 0.008)
    return amp * y / np.abs(y).max()


def whoosh(dur=0.45, amp=1.0):
    n = int(dur * SR)
    return amp * noise(n, 600, 9000, -0.3) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2


def cap(sub):
    return [c for c in TL.captions() if sub in c[2]][0][0]


import math


def cap(sub):
    return [c for c in TL.captions() if sub in c[2]][0][0]


# ---- tanpura drone (Sa-Pa)
SA = 138.6
drone = np.zeros(N)
pat = [SA * 0.75, SA, SA, SA * 0.5]
k, tt = 0, 0.1
while tt < DUR - 1:
    place(drone, pluck(pat[k % 4]) * (0.9 if k % 4 == 3 else 0.7), tt)
    k += 1
    tt += 0.8
drone /= np.abs(drone).max()
de = np.ones(N)
de[: ti(2)] = np.linspace(0.3, 1, ti(2))
de[ti(DUR - 3):] = np.linspace(1, 0, N - ti(DUR - 3))
drone *= de * 0.2

# war drum (low, steady) under 1965 and 1971; dhol-like pulse at the aarti
drum = np.zeros(N)
for s0, s1, f in ((B[3], B[4], 70), (B[6], B[7], 80), (cap('आज भी यहाँ'), B[6], 120)):
    tt = s0
    while tt < s1:
        n = ti(0.3)
        t = np.arange(n) / SR
        place(drum, np.sin(2 * np.pi * (f - 30 * t) * t) * np.exp(-t / 0.1) * 0.55, tt)
        place(drum, np.sin(2 * np.pi * (f * 1.6 - 30 * t) * t) * np.exp(-t / 0.05) * 0.3, tt + 0.4)
        tt += 0.8

fx = np.zeros(N)
amb = np.zeros(N)


def bed(start, end, x, gain, fade=0.5):
    n = min(ti(end) - ti(start), len(x))
    place(amb, x[:n] * env(n, fade, fade) * gain, start)


def loop(x, n):
    return np.tile(x, n // len(x) + 1)[:n]


wind = noise(ti(12), 80, 1500, -0.6)            # desert wind
gust = 0.6 + 0.4 * np.sin(2 * np.pi * 0.15 * np.arange(ti(12)) / SR)
wind = wind * gust
bed(0, B[-1], loop(wind, ti(B[-1])), 0.09, 1.0)
ct = np.arange(ti(12)) / SR
cr = sum(np.sin(2 * np.pi * f * ct) * np.convolve((np.sin(2 * np.pi * r_ * ct + p) > 0.6).astype(float), np.ones(200) / 200, 'same')
         for f, r_, p in ((4300, 14, 0), (4800, 17, 1.3)))
cr /= np.abs(cr).max()
for s0, s1 in ((0, B[1]), (B[3], B[4])):
    bed(s0, s1 + 0.2, loop(cr, ti(s1 + 0.2 - s0)), 0.04, 0.2)
rumble = noise(ti(13), 25, 160, -1.2)            # distant war rumble
bed(B[3], B[4], rumble, 0.25, 0.6)


def whistle(dur=0.85):
    n = ti(dur)
    t = np.arange(n) / SR
    f = 1800 - 1100 * t / dur
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dur) ** 0.5 * 0.6


def thud():
    n = ti(0.5)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * (60 - 25 * t) * t) * np.exp(-t / 0.08) + 0.4 * noise(n, 100, 1500, -0.5) * np.exp(-t / 0.03)
    return y / np.abs(y).max()


# shells as drawn in tanot.py: start = t0 + st/rate, land 0.85 s later (a dull thud, no blast)
SH = [0.35 + 0.31 * k + 0.07 * math.sin(k * 3.1) for k in range(40)]
for t0, rate, n_ in ((-0.6, 2.2, 14), (cap('दुश्मन ने') - 0.4, 2.4, 40)):
    for k in range(n_):
        st = t0 + SH[k] / rate
        if st < 0:
            continue
        g = 0.6 if k % 3 else 1.0
        place(fx, whistle() * 0.1 * g, st)
        place(fx, thud() * 0.22 * g, st + 0.85)

# ---- one-shots
for b in B[1:-1]:
    place(fx, whoosh(amp=0.16), b - 0.25)
place(fx, np.sin(2 * np.pi * 55 * np.arange(ti(2.2)) / SR) * np.exp(-np.arange(ti(2.2)) / SR / 0.5) * 0.45, 0.0)  # hook hit
place(fx, bell(440, 4.0, 0.2), cap('पर मंदिर'))
place(fx, bell(520, 4.5, 0.3), cap('तनोट माता का'))
place(fx, tok(240, 0.25), cap('भाटी राजा') if any('भाटी राजा' in c[2] for c in TL.captions()) else B[2] + 1)
place(fx, bell(660, 3.5, 0.28), cap('हिंगलाज'))
place(fx, tok(150, 0.35), B[3] + 0.1)                                    # 1965
place(fx, bell(392, 5.0, 0.32), cap('एक भी गोला'))                        # none exploded
place(fx, tok(900, 0.08, 0.02), B[4] + 0.2)
for k in range(5):
    place(fx, tok(300 + 20 * k, 0.1, 0.04), B[4] + 0.2 + 0.15 * k)    # shells set on the shelf
place(fx, tok(1200, 0.2, 0.03), cap('सीमा सुरक्षा') + 0.6)              # BSF stamp
ta = cap('आज भी यहाँ')
for k in range(int((B[6] - ta) / 0.5)):                                   # aarti hand-bell
    place(fx, bell(1500, 0.8, 0.06), ta + 0.2 + 0.5 * k)
n = ti(3.0); t = np.arange(n) / SR                                       # tank engine
eng = noise(n, 40, 400, -1) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t)) * np.minimum(1, t / 0.5) * np.minimum(1, (3 - t) / 0.8)
place(fx, eng * 0.25, B[6] + 0.1)
place(fx, bell(520, 5.0, 0.3), cap('विजय स्तंभ'))
place(fx, bell(440, 5.5, 0.3), TL.line('main', 12)['start'])            # closing
place(fx, tok(700, 0.18), TL.line('cta', 1)['start'])
place(fx, bell(880, 2.5, 0.16), TL.line('cta', 2)['start'])
for sub, f in (('लाइक', 1046), ('शेयर कीजिए', 1175), ('फ़ॉलो', 1318)):    # button pops
    place(fx, tok(f, 0.2, 0.03), cap(sub) + (1.4 if sub == 'लाइक' else 0))
place(fx, bell(1320, 1.5, 0.14), cap('फ़ॉलो') + 0.1)


def load(path):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).astype(np.float64)


voice = np.zeros(N)
for p in TL.PLACED:
    v = load(p['file'])
    place(voice, v / (np.abs(v).max() + 1e-9) * 0.7, p['start'])
win = int(0.25 * SR)
ev = np.convolve(np.abs(voice), np.ones(win) / win, 'same')
ev = np.clip(ev / (ev.max() + 1e-9) * 4, 0, 1)
music = (drone + drum * 0.5 + amb) * (1 - 0.55 * ev) + fx * (1 - 0.3 * ev)
d = int(0.012 * SR)
L = voice + music
R = voice.copy()
R[d:] += music[:-d]
out = np.stack([L, R], 1)
out /= np.abs(out).max() / 0.89
out.astype(np.float32).tofile(sys.argv[1] + '.f32')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', sys.argv[1] + '.f32',
                '-c:a', 'pcm_s24le', sys.argv[1]], check=True)
print('ok', N / SR)

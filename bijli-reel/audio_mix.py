#!/usr/bin/env python3
"""Free score + sound design for Bijli Mahadev, mixed under the Piper Hindi narration.

usage: audio_mix.py build/mix_raw.wav
"""
import subprocess
import sys

import numpy as np

import bj_timeline as TL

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


import math


def cap(sub):
    return [c for c in TL.captions() if sub in c[2]][0][0]


# ---- tanpura drone (Sa-Pa)
SA = 130.8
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

# damru-like pulse under the Kulant story and the closing
drum = np.zeros(N)
for s0, s1 in ((B[2], B[3]), (B[7], B[8])):
    tt = s0
    while tt < s1:
        n = ti(0.25)
        t = np.arange(n) / SR
        place(drum, np.sin(2 * np.pi * (90 - 40 * t) * t) * np.exp(-t / 0.08) * 0.5, tt)
        place(drum, np.sin(2 * np.pi * (120 - 40 * t) * t) * np.exp(-t / 0.06) * 0.35, tt + 0.2)
        tt += 0.8

fx = np.zeros(N)
amb = np.zeros(N)


def bed(start, end, x, gain, fade=0.5):
    n = min(ti(end) - ti(start), len(x))
    place(amb, x[:n] * env(n, fade, fade) * gain, start)


def loop(x, n):
    return np.tile(x, n // len(x) + 1)[:n]


rainn = noise(ti(12), 1500, 12000, -0.2)
windn = noise(ti(12), 80, 900, -0.8)
birds = np.zeros(ti(12))
for _ in range(20):
    i = rng.integers(0, len(birds) - ti(0.3))
    n = ti(rng.uniform(0.06, 0.14))
    t = np.arange(n) / SR
    f0 = rng.uniform(2500, 4200)
    birds[i:i + n] += np.sin(2 * np.pi * (f0 + 1800 * t / t[-1]) * t) * np.sin(np.pi * t / t[-1]) ** 2
birds /= np.abs(birds).max()
for s0, s1 in ((0, B[1]), (B[4], cap('और शिवलिंग टूटकर')), (B[6], B[7])):          # storm
    bed(s0, s1 + 0.2, loop(rainn * 0.6 + windn * 0.5, ti(s1 + 0.2 - s0)), 0.10, 0.3)
for s0, s1 in ((B[1], B[2]), (B[3], B[4]), (B[7], B[8])):                         # mountain day
    bed(s0 - 0.2, s1 + 0.2, loop(windn * 0.5 + birds * 0.5, ti(s1 + 0.4 - s0)), 0.08)
bed(B[2], cap('उसका शरीर'), loop(windn, ti(cap('उसका शरीर') - B[2])), 0.10)
bed(cap('और ब्यास नदी'), cap('उसका शरीर'), noise(ti(9), 100, 3000, -0.6), 0.10)   # rising water


def thunder(amp=0.5):
    n = ti(3.5)
    t = np.arange(n) / SR
    y = noise(n, 300, 10000, -0.2) * np.exp(-t / 0.09) + noise(n, 25, 220, -1.2) * np.exp(-t / 1.1) * 0.9
    return amp * y / np.abs(y).max()


def hiss(dur=1.6):
    n = ti(dur)
    return noise(n, 3000, 9000, 0.0) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2


def crack():
    n = ti(0.9)
    t = np.arange(n) / SR
    y = noise(n, 400, 6000, -0.4) * np.exp(-t / 0.05)
    for k in range(5):
        y += np.sin(2 * np.pi * (180 + 40 * k) * t) * np.exp(-(t - 0.05 * k).clip(0) / 0.05) * (t > 0.05 * k) * 0.4
    return y / np.abs(y).max()


# lightning, at the times the bolts are drawn in bijli.py
place(fx, thunder(0.55), 0.88)
place(fx, crack() * 0.3, 0.92)
place(fx, thunder(0.45), cap('तब भगवान शिव'))
place(fx, hiss() * 0.10, cap('कुलांत') + 0.6)
place(fx, hiss() * 0.08, cap('विशाल अजगर'))
tb = cap('यहाँ आसमान से') + 0.5
place(fx, thunder(0.5), tb - 0.02)
tsh = cap('और शिवलिंग टूटकर')
place(fx, thunder(0.5), tsh - 0.02)
place(fx, crack() * 0.35, tsh + 0.03)
tt = B[6]
while tt < B[7] - 0.3:
    place(fx, thunder(0.35), tt - 0.02)
    tt += 1.6
# rejoining: soft stone taps, then a warm bell
for k in range(4):
    place(fx, tok(260 + 30 * k, 0.12, 0.04), B[5] + 0.9 + 0.5 * k)

# ---- one-shots
for b in B[1:-1]:
    place(fx, whoosh(amp=0.14), b - 0.25)
place(fx, np.sin(2 * np.pi * 55 * np.arange(ti(2.2)) / SR) * np.exp(-np.arange(ti(2.2)) / SR / 0.5) * 0.35, 0.0)  # hook hit
place(fx, bell(520, 4.5, 0.3), cap('बिजली महादेव का'))
place(fx, tok(300, 0.2), cap('पहाड़ बन'))
place(fx, bell(440, 4.0, 0.22), B[3] + 0.9)                              # the staff
place(fx, bell(660, 4.0, 0.3), cap('और शिवलिंग फिर'))                     # whole again
place(fx, bell(392, 5.0, 0.25), cap('घाटी को'))
place(fx, bell(520, 5.5, 0.3), TL.line('main', 11)['start'])             # closing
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

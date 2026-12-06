#!/usr/bin/env python3
"""Free score + sound design for Manakamana, mixed under the Piper Hindi narration.

usage: audio_mix.py build/mix_raw.wav
"""
import subprocess
import sys

import numpy as np

import mk_timeline as TL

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


import math


def cap(sub):
    return [c for c in TL.captions() if sub in c[2]][0][0]


# ---- Nepali-folk-style plucked melody (pentatonic) instead of a drone
NOTES = [293.7, 329.6, 392.0, 440.0, 493.9, 587.3]
pat = [0, 2, 3, 2, 4, 3, 2, 1, 0, 2, 3, 5, 4, 3, 2, 0]
mel = np.zeros(N)
k, tt = 0, 0.2
while tt < DUR - 0.8:
    place(mel, pluck(NOTES[pat[k % len(pat)]], dur=1.6, decay=0.9990, bright=0.5) * 0.6, tt)
    if k % 4 == 0:
        place(mel, pluck(NOTES[0] / 2, dur=2.5) * 0.7, tt)
    k += 1
    tt += 0.3
mel /= np.abs(mel).max()
de = np.ones(N)
de[ti(DUR - 1.5):] = np.linspace(1, 0, N - ti(DUR - 1.5))
drone = mel * de * 0.16

# madal through the whole piece (faster in the hook)
drum = np.zeros(N)
tt = 0.0
while tt < DUR - 1:
    n = ti(0.25)
    t = np.arange(n) / SR
    step = 0.3 if tt < B[1] else 0.6
    place(drum, np.sin(2 * np.pi * (110 - 40 * t) * t) * np.exp(-t / 0.07) * 0.45, tt)
    place(drum, np.sin(2 * np.pi * (190 - 40 * t) * t) * np.exp(-t / 0.035) * 0.3, tt + step / 2)
    tt += step

fx = np.zeros(N)
amb = np.zeros(N)


def bed(start, end, x, gain, fade=0.3):
    n = min(ti(end) - ti(start), len(x))
    place(amb, x[:n] * env(n, fade, fade) * gain, start)


def loop(x, n):
    return np.tile(x, n // len(x) + 1)[:n]


windn = noise(ti(12), 80, 1000, -0.8)
birds = np.zeros(ti(12))
for _ in range(24):
    i = rng.integers(0, len(birds) - ti(0.3))
    n = ti(rng.uniform(0.06, 0.14))
    t = np.arange(n) / SR
    f0 = rng.uniform(2500, 4200)
    birds[i:i + n] += np.sin(2 * np.pi * (f0 + 1800 * t / t[-1]) * t) * np.sin(np.pi * t / t[-1]) ** 2
birds /= np.abs(birds).max()
bed(0, B[4], loop(windn * 0.5 + birds * 0.5, ti(B[4])), 0.08)
bed(B[6], B[8], loop(windn * 0.5 + birds * 0.5, ti(B[8] - B[6])), 0.07)

def cable_fx(s0, s1, gain=0.1):
    n = ti(s1 - s0)
    t = np.arange(n) / SR
    hum = (np.sin(2 * np.pi * 90 * t) * 0.5 + noise(n, 100, 600, -0.6) * 0.5) * env(n, 0.3, 0.3)
    place(fx, hum * gain, s0)
    tt = s0 + 0.4
    while tt < s1 - 0.3:
        place(fx, tok(900, 0.1, 0.02), tt)
        place(fx, tok(700, 0.08, 0.02), tt + 0.06)
        tt += 1.2

# hook: quick footsteps, then a whoosh into the cable car
tt = 0.1
while tt < TL.line('hook', 1)['start'] - 0.1:
    place(fx, tok(150 + rng.uniform(-10, 10), 0.07, 0.03), tt)
    tt += 0.18
place(fx, whoosh(0.4, 0.2), TL.line('hook', 1)['start'] - 0.2)
cable_fx(TL.line('hook', 1)['start'], B[1], 0.14)
for k, f in enumerate((660, 880, 740, 990)):                               # temple bells
    place(fx, bell(f, 3.0, 0.14), B[1] + 0.1 + 0.5 * k)
tt = B[2] + 0.1                                                            # footsteps on the trail
while tt < B[3] - 0.2:
    place(fx, tok(140 + rng.uniform(-10, 10), 0.05, 0.03), tt)
    tt += 0.36
cable_fx(B[3], B[4])
place(fx, tok(150, 0.3), cap('1998'))
# twist: a deep gong
n = ti(4)
t = np.arange(n) / SR
place(fx, (np.sin(2 * np.pi * 73 * t) + 0.5 * np.sin(2 * np.pi * 146 * t)) * np.exp(-t / 1.2) * 0.35, B[4] + 0.05)
place(fx, bell(660, 3.5, 0.2), cap('रानी सती'))
# plough: ox steps, the strike, the trickle
tm = cap('और बहने लगा')
tt = B[6] + 0.2
while tt < tm - 0.6:
    place(fx, tok(160, 0.08, 0.05), tt)
    tt += 0.5
place(fx, tok(300, 0.4, 0.03), tm - 0.6)
place(fx, noise(ti(2.0), 800, 6000, -0.3) * env(ti(2.0), 0.3, 0.8) * 0.08, tm)
for k in range(5):                                                         # temple rising
    place(fx, tok(220 + 25 * k, 0.1, 0.04), B[7] + 0.2 * k)
place(fx, bell(520, 4.0, 0.25), B[7] + 1.0)

# ---- one-shots
for b in B[1:-1]:
    place(fx, whoosh(amp=0.12), b - 0.2)
place(fx, np.sin(2 * np.pi * 55 * np.arange(ti(1.5)) / SR) * np.exp(-np.arange(ti(1.5)) / SR / 0.4) * 0.3, 0.0)  # hook hit
for k, f in enumerate((1046, 1175, 1318)):                                 # button pops
    place(fx, tok(f, 0.2, 0.03), TL.line('cta', 1)['start'] + 0.25 * k)
place(fx, bell(1320, 1.5, 0.14), TL.line('cta', 1)['start'] + 0.6)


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
music = (drone + drum * 0.45 + amb) * (1 - 0.55 * ev) + fx * (1 - 0.3 * ev)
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

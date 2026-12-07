#!/usr/bin/env python3
"""Free score + sound design for Bijli Mahadev, mixed under the Kokoro Hindi narration (Om drone, icy wind, water, bells).

usage: audio_mix.py build/mix_raw.wav
"""
import subprocess
import sys

import numpy as np

import gk_timeline as TL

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


fx = np.zeros(N)
amb = np.zeros(N)
drum = np.zeros(N)
drone = np.zeros(N)


def bed(start, end, x, gain, fade=0.5):
    n = min(ti(end) - ti(start), len(x))
    place(amb, x[:n] * env(n, fade, fade) * gain, start)


def loop(x, n):
    return np.tile(x, n // len(x) + 1)[:n]


def thunder(amp=0.5):
    n = ti(3.5)
    t = np.arange(n) / SR
    y = noise(n, 300, 10000, -0.2) * np.exp(-t / 0.09) + noise(n, 25, 220, -1.2) * np.exp(-t / 1.1) * 0.9
    return amp * y / np.abs(y).max()


def gulp(amp=0.3):
    n = ti(0.35)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * (180 + 300 * t) * t) * np.exp(-t / 0.08)
    return amp * y / np.abs(y).max()


def bubble(f, amp=0.08):
    n = ti(0.12)
    t = np.arange(n) / SR
    return amp * np.sin(2 * np.pi * f * (1 + 2.5 * t) * t) * np.exp(-t / 0.04)


# "Om" drone: a low choir-like hum on Sa with a slow vowel sweep (no tanpura pluck)
tt = np.arange(N) / SR
om = sum((0.7 ** h) * np.sin(2 * np.pi * 110 * h * tt + h) for h in range(1, 9))
om *= 0.65 + 0.35 * np.sin(2 * np.pi * 0.11 * tt)
om += 0.5 * np.sin(2 * np.pi * 55 * tt)
de = np.ones(N)
de[:ti(1.5)] = np.linspace(0, 1, ti(1.5))
de[ti(B[1]):ti(B[4])] = 0.45                      # thinner under the story
de[ti(DUR - 2):] = np.linspace(de[ti(DUR - 2)], 0, N - ti(DUR - 2))
drone = om / np.abs(om).max() * de * 0.07

# icy Himalayan wind (higher, thinner than the desert), water when the lake appears
windn = noise(ti(12), 300, 4000, -0.4) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * np.arange(ti(12)) / SR))
water = noise(ti(12), 400, 9000, -0.2)
lap = water * (0.5 + 0.5 * np.sin(2 * np.pi * 0.6 * np.arange(ti(12)) / SR))
bed(0, B[1] + 0.2, loop(windn, ti(B[1] + 0.2)), 0.08, 0.3)
bed(B[3], B[8] + 0.2, loop(windn, ti(B[8] + 0.2 - B[3])), 0.07, 0.4)
bed(B[1], B[2] - 0.6, loop(noise(ti(6), 60, 700, -0.8), ti(B[2] - 0.6 - B[1])), 0.16, 0.3)   # churning sea
bed(B[4], B[6], loop(lap, ti(B[6] - B[4])), 0.06, 0.5)
bed(cap('डुबकी') - 0.5, B[8], loop(lap, ti(B[8] - cap('डुबकी') + 0.5)), 0.07, 0.3)

# hook: bell on the name, trishul drops into the lake
place(fx, bell(392, 5.0, 0.3), TL.line('hook', 1)['start'])
td = cap('शिव ने अपने') + 0.3
place(fx, whoosh(0.7, 0.18), td)
place(fx, np.sin(2 * np.pi * 70 * np.arange(ti(1.2)) / SR) * np.exp(-np.arange(ti(1.2)) / SR / 0.3) * 0.3, td + 0.65)
place(fx, noise(ti(0.8), 500, 6000, -0.3) * np.exp(-np.arange(ti(0.8)) / SR / 0.15) * 0.15, td + 0.65)
# poison bubbling, then the gulp
for k in range(24):
    place(fx, bubble(300 + 400 * rng.random()), B[1] + 0.3 + 0.12 * k)
place(fx, gulp(0.3), cap('शिव ने पी लिया'))
# throat turns blue: a low eerie swell; pain: a heartbeat
n = ti(2.2); t_ = np.arange(n) / SR
place(fx, np.sin(2 * np.pi * (80 + 40 * t_) * t_) * np.sin(np.pi * t_ / 2.2) * 0.18, B[2] + 0.1)
for k in range(4):
    for dt, a in ((0, 0.35), (0.18, 0.22)):
        nn = ti(0.2); tt2 = np.arange(nn) / SR
        place(drum, np.sin(2 * np.pi * 55 * tt2) * np.exp(-tt2 / 0.06) * a, cap('और जलन') + 0.6 * k + dt)
# the strike: big thunder + crack, then the water bursting
tb = cap('और पानी की धार') - 0.25
place(fx, whoosh(0.5, 0.2), B[3] + 0.2)
place(fx, thunder(0.6), tb - 0.02)
place(fx, loop(noise(ti(3), 200, 9000, -0.3), ti(2.5)) * env(ti(2.5), 0.1, 0.8) * 0.22, tb + 0.05)
# lake reveal: temple bells; trek: footsteps; dip: splashes
place(fx, bell(523, 5.0, 0.28), B[5] + 0.15)
place(fx, bell(392, 4.0, 0.2), cap('4,380'))
tt3 = B[7] + 0.2
while tt3 < cap('डुबकी') - 0.4:
    place(fx, tok(160 + 20 * rng.random(), 0.05, 0.03), tt3)
    tt3 += 0.42
for k in range(3):
    place(fx, noise(ti(0.5), 500, 7000, -0.3) * np.exp(-np.arange(ti(0.5)) / SR / 0.1) * 0.12, cap('डुबकी') + 0.25 * k)
for k, dt in enumerate((0.0, 0.25, 0.5)):
    place(fx, tok(900 + 120 * k, 0.12, 0.02), cap('नेपाल और भारत') + dt)
# the water's journey to Patan: a trickle of drops, then a bell at Kumbheshwar
for k in range(14):
    place(fx, bubble(700 + 50 * k, 0.07), B[8] + 0.8 + 2.4 * k / 14)
place(fx, bell(660, 4.5, 0.28), B[8] + 3.3)

# icy lake: steam hiss fading as Shiva calms, a soft shimmer
n = ti(3.0); t_ = np.arange(n) / SR
place(fx, noise(n, 2000, 9000, 0.0) * np.exp(-t_ / 1.0) * 0.07, B[4] + 0.2)
for k, f in enumerate((1318, 1568, 1760, 2093)):
    place(fx, bell(f, 2.5, 0.07), B[4] + 1.4 + 0.18 * k)
# frozen lake: ice creaks, then the river starts flowing
for k in range(3):
    place(fx, tok(120 + 40 * k, 0.12, 0.06), B[6] + 0.5 + 0.7 * k)
tr = cap('त्रिशूली') - 0.6
place(fx, noise(ti(0.6), 800, 5000, -0.2) * np.exp(-np.arange(ti(0.6)) / SR / 0.12) * 0.12, tr - 0.3)
bed(tr, B[7] + 0.3, loop(water, ti(B[7] + 0.3 - tr)), 0.08, 0.4)

# ---- one-shots
for b in B[1:-1]:
    place(fx, whoosh(amp=0.14), b - 0.25)
tq = B[9]
place(fx, bell(784, 3.0, 0.18), tq + 0.1)
tc = TL.line('cta', 1)['start']
for k in range(12):   # a quick damru flourish on "Har Har Mahadev"
    nn = ti(0.1); tt2 = np.arange(nn) / SR
    place(drum, (np.sin(2 * np.pi * (330 if k % 2 else 410) * tt2) * np.exp(-tt2 / 0.03)) * 0.2, tc + 0.09 * k)
for dt, f in ((0.4, 1046), (0.65, 1175), (0.9, 1318)):
    place(fx, tok(f, 0.2, 0.03), tc + dt)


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

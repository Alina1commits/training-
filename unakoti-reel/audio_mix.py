#!/usr/bin/env python3
"""Free score + sound design for Unakoti, mixed under the Piper Hindi narration.

usage: audio_mix.py build/mix_raw.wav
"""
import subprocess
import sys

import numpy as np

import timeline as TL

SR = 48000
DUR = TL.DUR
N = int(SR * DUR)
B = TL.scene_bounds()
rng = np.random.default_rng(21)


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


# ---- tanpura drone (Shiva: Sa-Pa in a lower key)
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

# ---- damru-like pulse under the story (soft low drum on beats) during the night scenes
drum = np.zeros(N)
for s0, s1 in ((B[3], B[5]), (B[7], B[7] + 8.0)):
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


# night ambience: crickets (pulsed high sine bursts) + soft wind
def crickets(dur):
    n = ti(dur)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for f, rate, ph in ((4300, 14, 0), (4700, 17, 1.3), (5100, 12, 2.1)):
        gate = (np.sin(2 * np.pi * rate * t + ph) > 0.6).astype(float) * (np.sin(2 * np.pi * 0.7 * t + ph) > -0.2)
        y += np.sin(2 * np.pi * f * t) * np.convolve(gate, np.ones(200) / 200, 'same')
    return y / np.abs(y).max()


wind = noise(ti(20), 80, 900, -0.8)
cr = crickets(20)
bed(0, B[1] + 0.3, cr * 0.6 + wind * 0.4, 0.09, 0.2)
bed(B[3] - 0.2, B[5] + 1.0, np.concatenate([cr, cr])[:ti(B[5] + 1.2 - B[3])] * 0.6 + np.concatenate([wind, wind])[:ti(B[5] + 1.2 - B[3])] * 0.4, 0.08)
bed(B[7] - 0.2, B[7] + 8.5, cr * 0.6 + wind * 0.4, 0.07)
bed(B[10] - 0.2, B[11] + 0.2, cr * 0.6 + wind * 0.4, 0.08)
# jungle day: birds (chirps) + leaves
birds = np.zeros(ti(12))
for _ in range(26):
    i = rng.integers(0, len(birds) - ti(0.3))
    n = ti(rng.uniform(0.06, 0.14))
    t = np.arange(n) / SR
    f0 = rng.uniform(2500, 4200)
    birds[i:i + n] += np.sin(2 * np.pi * (f0 + 1800 * t / t[-1]) * t) * np.sin(np.pi * t / t[-1]) ** 2
birds /= np.abs(birds).max()
leaves = noise(ti(12), 300, 4000, -0.4)
bed(B[1] - 0.2, B[2] + 0.2, birds * 0.6 + leaves * 0.3, 0.08)
bed(B[8] - 0.2, B[10] + 0.2, np.concatenate([birds, birds])[:ti(B[10] + 0.4 - B[8])] * 0.6 + noise(ti(B[10] + 0.4 - B[8]), 500, 7000, -0.2) * 0.5, 0.08)
# waterfall at the faces and at dusk
bed(B[8], B[9] + 0.3, noise(ti(7), 400, 8000, -0.2), 0.07)
bed(B[10], B[11], noise(ti(9), 400, 8000, -0.2), 0.05)

# ---- one-shots
for b in B[1:-1]:
    place(fx, whoosh(amp=0.16), b - 0.25)
place(fx, np.sin(2 * np.pi * 55 * np.arange(ti(2.2)) / SR) * np.exp(-np.arange(ti(2.2)) / SR / 0.5) * 0.45, 0.0)  # hook hit
place(fx, bell(440, 4.0, 0.2), 0.02)
place(fx, tok(220, 0.3), TL.captions()[1][0] + 0.9)                     # "पत्थर?"
place(fx, bell(520, 4.5, 0.3), TL.line('main', 1)['start'])             # title
for k in range(0, 80, 4):                                               # tokens filling the grid
    place(fx, tok(900 + (k % 8) * 40, 0.05, 0.02), B[2] + 2.3 * (1 - (1 - k / 80) ** (1 / 3)))
place(fx, tok(180, 0.35), [c for c in TL.captions() if 'एक कम।' in c[2]][0][0])  # -1 stamp
# curse: thunder crack + rumble
t_curse = B[6] + 0.25
n = ti(3.0)
t = np.arange(n) / SR
crack = noise(n, 200, 9000, -0.3) * np.exp(-t / 0.12) + noise(n, 30, 200, -1) * np.exp(-t / 1.0) * 0.8
place(fx, crack / np.abs(crack).max() * 0.5, t_curse)
t_turn = [c for c in TL.captions() if 'और सभी देवता' in c[2]][0][0]
for k in range(8):
    place(fx, tok(140 + 15 * k, 0.12, 0.03), t_turn + 0.15 * k)         # stone settling
# Kallu: chisel clinks while carving
t_dawn = [c for c in TL.captions() if 'पर सुबह होते' in c[2]][0][0]
tt = B[7] + 0.2
while tt < t_dawn:
    place(fx, tok(2400 + rng.uniform(-200, 200), 0.07, 0.015), tt)
    tt += 1 / 2.2
place(fx, bell(660, 3.0, 0.22), t_dawn)                                 # sunrise
place(fx, tok(200, 0.3), [c for c in TL.captions() if 'बस एक मूर्ति' in c[2]][0][0])
place(fx, bell(392, 5.0, 0.25), B[9] + 0.1)                             # the giant face
place(fx, bell(520, 5.5, 0.3), TL.line('main', 13)['start'])            # final title
place(fx, tok(700, 0.18), TL.line('cta', 1)['start'])
place(fx, bell(880, 2.5, 0.16), TL.line('cta', 2)['start'])
place(fx, bell(1320, 1.5, 0.14), TL.line('cta', 3)['start'])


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

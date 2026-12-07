#!/usr/bin/env python3
"""Free score + sound design for Tanot Mata, mixed under the Kokoro Hindi narration (desert wind, nagara war drums, shell whistles, bugle).

usage: audio_mix.py build/mix_raw.wav
"""
import subprocess
import sys

import numpy as np

import tn2_timeline as TL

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


wind = noise(ti(12), 80, 1500, -0.6)            # desert wind throughout
gust = 0.6 + 0.4 * np.sin(2 * np.pi * 0.15 * np.arange(ti(12)) / SR)
bed(0, B[-1], loop(wind * gust, ti(B[-1])), 0.10, 1.0)
rumble = noise(ti(10), 25, 160, -1.2)            # war rumble under the hook
bed(0, B[2], rumble, 0.22, 0.4)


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


def nagara(start, end, beat, amp, roll_every=4):
    """big kettle drum: boom on the beat, a short roll before every 4th"""
    tt, k = start, 0
    while tt < end:
        n = ti(0.6)
        t = np.arange(n) / SR
        place(drum, np.sin(2 * np.pi * (70 - 20 * t) * t) * np.exp(-t / 0.18) * amp, tt)
        if k % roll_every == roll_every - 1:
            for j in range(4):
                place(drum, np.sin(2 * np.pi * 140 * t[:ti(0.1)]) * np.exp(-t[:ti(0.1)] / 0.03) * amp * 0.4, tt + beat - 0.25 + 0.06 * j)
        tt += beat
        k += 1


def bugle(notes, start, amp=0.2, step=0.32):
    """brass call (bugle): odd-heavy harmonics, soft attack"""
    for j, f in enumerate(notes):
        dur = step * (2.2 if j == len(notes) - 1 else 0.95)
        n = ti(dur)
        t = np.arange(n) / SR
        y = sum((0.8 ** h) * np.sin(2 * np.pi * f * h * t) for h in range(1, 8))
        y *= np.minimum(t / 0.04, 1) * np.minimum((dur - t) / 0.08, 1).clip(0) * (1 + 0.01 * np.sin(2 * np.pi * 5 * t))
        place(fx, amp * y / np.abs(y).max(), start + step * j)


# shells falling in the hook (as drawn: start = t0 + st/rate, land 0.85 s later, a dull thud, no blast)
SH = [0.35 + 0.31 * k + 0.07 * math.sin(k * 3.1) for k in range(40)]
t0 = cap('3000 गोले') - 0.4
for k in range(40):
    st = t0 + SH[k] / 2.4
    if st + 0.85 > B[1]:
        break
    g = 0.6 if k % 3 else 1.0
    place(fx, whistle() * 0.1 * g, st)
    place(fx, thud() * 0.22 * g, st + 0.85)

# war drums under 1965, quieter under the place, again (victory) at 1971
nagara(TL.line('hook', 1)['start'], B[1], 0.5, 0.45)
nagara(B[4], B[5], 0.8, 0.22)
nagara(B[9], B[10] - 0.1, 0.45, 0.42)

# ---- one-shots
for b in B[1:-1]:
    place(fx, whoosh(amp=0.16), b - 0.25)
place(fx, np.sin(2 * np.pi * 55 * np.arange(ti(2.2)) / SR) * np.exp(-np.arange(ti(2.2)) / SR / 0.5) * 0.45, 0.0)  # hook hit
place(fx, bell(440, 4.5, 0.3), B[2] + 0.2)                                  # 'Tanot Mata!' title
place(fx, bell(392, 5.0, 0.32), cap('मंदिर के पास गिरा') + 0.6)          # none exploded
for k in range(5):
    place(fx, tok(300 + 20 * k, 0.1, 0.04), B[3] + 0.2 + 0.3 * k)      # shells set on the shelf
tb = cap('बीएसएफ के जवान')
bugle([392, 523, 659, 784], tb - 0.1, 0.18)                             # the BSF reveal
for k in range(int((B[6] - tb) / 0.5)):                                 # aarti hand-bell
    place(fx, bell(1500, 0.8, 0.06), tb + 0.3 + 0.5 * k)
place(fx, tok(1200, 0.2, 0.03), cap('सीमा सुरक्षा बल') + 0.2)
place(fx, tok(240, 0.25), cap('भाटी राजा'))
place(fx, bell(520, 4.5, 0.26), B[7] + 0.3)
place(fx, bell(660, 4.0, 0.3), cap('हिंगलाज'))
n = ti(3.0); t = np.arange(n) / SR                                      # tank engine
eng = noise(n, 40, 400, -1) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t)) * np.minimum(1, t / 0.5) * np.minimum(1, (3 - t) / 0.8)
place(fx, eng * 0.25, B[9] + 0.1)
bugle([523, 659, 784, 1046], cap('विजय स्तंभ'), 0.2)                     # victory call
tc = TL.line('cta', 1)['start']
place(fx, bell(1320, 1.5, 0.12), B[10] + 0.5)
for dt, f in ((0.6, 1046), (0.85, 1175), (1.1, 1318)):                  # button pops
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

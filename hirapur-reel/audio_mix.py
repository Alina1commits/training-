#!/usr/bin/env python3
"""Free score + sound design for Chausath Yogini, Hirapur, mixed under the Kokoro Hindi narration (shankh, dhol, ghanta, crickets).

usage: audio_mix.py build/mix_raw.wav
"""
import subprocess
import sys

import numpy as np

import hp_timeline as TL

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


def shankh(dur=2.6, f0=233.0, amp=1.0):
    """conch: buzzy horn tone, slow swell, slight rise and vibrato"""
    n = ti(dur)
    t = np.arange(n) / SR
    f = f0 * (1 + 0.03 * np.minimum(t / 0.6, 1)) * (1 + 0.006 * np.sin(2 * np.pi * 5.2 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum((0.9 ** h) * np.sin(h * ph) for h in range(1, 14))
    y += 0.08 * noise(n, 300, 3000) * np.sin(np.pi * np.linspace(0, 1, n))
    e = np.minimum(t / 0.5, 1) * np.minimum((dur - t) / 0.6, 1)
    return amp * y * np.clip(e, 0, 1) / np.abs(y).max()


def dhol_hit(low=True, amp=1.0):
    n = ti(0.35)
    t = np.arange(n) / SR
    if low:
        y = np.sin(2 * np.pi * (110 - 55 * np.minimum(t / 0.1, 1)) * t) * np.exp(-t / 0.12)
    else:
        y = 0.6 * np.sin(2 * np.pi * 420 * t) * np.exp(-t / 0.03) + 0.5 * noise(n, 1500, 7000) * np.exp(-t / 0.01)
    return amp * y / np.abs(y).max()


fx = np.zeros(N)
amb = np.zeros(N)
drum = np.zeros(N)
music_bed = np.zeros(N)


def bed(start, end, x, gain, fade=0.5):
    n = min(ti(end) - ti(start), len(x))
    place(amb, x[:n] * env(n, fade, fade) * gain, start)


def loop(x, n):
    return np.tile(x, n // len(x) + 1)[:n]


def dhol_run(start, end, bpm, amp):
    beat = 60.0 / bpm
    tt, k = start, 0
    while tt < end:
        pat = k % 8
        if pat in (0, 3, 6):
            place(drum, dhol_hit(True, amp), tt)
        if pat in (2, 4, 5, 7):
            place(drum, dhol_hit(False, amp * 0.6), tt)
        tt += beat / 2
        k += 1


# crickets (night hook + temple scenes)
ct = np.arange(ti(12)) / SR
cr = sum(np.sin(2 * np.pi * f * ct) * np.convolve((np.sin(2 * np.pi * r_ * ct + p) > 0.6).astype(float), np.ones(200) / 200, 'same')
         for f, r_, p in ((4300, 14, 0), (4800, 17, 1.3)))
cr /= np.abs(cr).max()
windn = noise(ti(12), 80, 1000, -0.8)
bed(0, B[1] + 0.2, loop(cr, ti(B[1] + 0.2)), 0.06, 0.2)
bed(B[5], B[9], loop(cr * 0.6 + windn * 0.4, ti(B[9] - B[5])), 0.06, 0.4)
bed(B[1], B[3], loop(noise(ti(6), 50, 300, -1.0), ti(B[3] - B[1])), 0.12)        # demon rumble

# hook: conch blast from frame 0, low hit on "छत ही नहीं"
place(fx, shankh(2.8, 233, 0.32), 0.0)
place(fx, np.sin(2 * np.pi * 50 * np.arange(ti(1.6)) / SR) * np.exp(-np.arange(ti(1.6)) / SR / 0.4) * 0.35, B[0] + TL.line('hook', 1)['start'])

# legend: dhol builds, faster at Durga, peaks at the catch
dhol_run(B[1], B[3], 96, 0.35)
dhol_run(B[3], B[5] - 0.2, 132, 0.45)
for dt in (0.0, 0.6, 1.2, 1.8, 2.4, 3.0):                                          # drops -> clones
    place(fx, tok(220, 0.18, 0.03), B[2] + 0.4 + dt * 0.6 + 0.6)
place(fx, shankh(3.2, 311, 0.3), B[3] + 0.05)                                       # Durga appears
place(fx, bell(392, 5.0, 0.28), B[3] + 0.1)
for k in range(8):
    place(fx, tok(1046 + 60 * k, 0.07, 0.02), B[3] + 0.6 + 0.25 * k)
place(fx, np.sin(2 * np.pi * 45 * np.arange(ti(1.5)) / SR) * np.exp(-np.arange(ti(1.5)) / SR / 0.4) * 0.35, B[5] - 0.1)

# temple half: ghanta bells, calm
for t_, f_ in ((B[5] + 0.3, 520), (B[6] + 0.2, 440), (B[7] + 0.2, 660), (B[8] + 0.2, 587)):
    place(fx, bell(f_, 4.5, 0.24), t_)
for k in range(32):                                                                  # 64 dots appearing
    place(fx, tok(900 + 30 * (k % 5), 0.04, 0.012), B[7] + 1.0 + 2.4 * k / 32)
place(fx, whoosh(0.5, 0.12), B[8] + 0.05)                                            # measuring arrow
place(fx, tok(800, 0.15, 0.02), B[8] + 0.35)
# soft temple drone (two bells' hum) under the temple half
hn = ti(B[9] - B[5])
ht = np.arange(hn) / SR
hum = (np.sin(2 * np.pi * 130.8 * ht) + 0.5 * np.sin(2 * np.pi * 196 * ht)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.25 * ht))
place(music_bed, hum * env(hn, 1.0, 1.0) * 0.05, B[5])

# ---- one-shots
for b in B[1:-1]:
    place(fx, whoosh(amp=0.14), b - 0.25)
tq = B[9]
place(fx, shankh(1.8, 262, 0.2), tq + 0.05)                                          # CTA
dhol_run(tq + 0.2, DUR - 0.3, 120, 0.2)
tb = TL.line('cta', 1)['start']
for dt, f in ((0.0, 1046), (0.25, 1175), (0.5, 1318)):                               # button pops
    place(fx, tok(f, 0.2, 0.03), tb + dt)
place(fx, bell(1320, 1.5, 0.14), tb + 0.6)
drone = music_bed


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

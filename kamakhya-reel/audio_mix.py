#!/usr/bin/env python3
"""Free score + sound design for Kamakhya (Assam): Bihu-style dhol, taal (bell-metal cymbals), pepa (horn pipe),
shankh (conch), monsoon rain + thunder, river, temple bells and ghanta; ducked under the narration (no flute, no tanpura).

usage: audio_mix.py build/mix_raw.wav
"""
import subprocess
import sys

import numpy as np

import math

import kk_timeline as TL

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


fx = np.zeros(N)
amb = np.zeros(N)
drum = np.zeros(N)
drone = np.zeros(N)
lead = np.zeros(N)


def bed(start, end, x, gain, fade=0.5):
    n = min(ti(end) - ti(start), len(x))
    place(amb, x[:n] * env(n, fade, fade) * gain, start)


def loop(x, n):
    return np.tile(x, n // len(x) + 1)[:n]


def dhol(start, end, beat, amp):
    """Bihu-style dhol: deep bass head (D) + bright stick (t), driving 8-step pattern"""
    pat = ['D', 't', '', 't', 'D', 'D', 't', '']
    tt, k = start, 0
    while tt < end:
        p_ = pat[k % 8]
        if p_ == 'D':
            n = ti(0.45); t = np.arange(n) / SR
            place(drum, np.sin(2 * np.pi * (85 - 25 * t) * t) * np.exp(-t / 0.16) * amp, tt)
        elif p_ == 't':
            n = ti(0.12); t = np.arange(n) / SR
            y = np.sin(2 * np.pi * 520 * t) * np.exp(-t / 0.025) + 0.7 * noise(n, 1500, 8000) * np.exp(-t / 0.01)
            place(drum, y * amp * 0.4, tt)
        tt += beat / 2
        k += 1


def taal(start, end, beat, amp):
    """bell-metal cymbals: bright inharmonic clash on every beat, open ring on the first"""
    tt, k = start, 0
    while tt < end:
        n = ti(0.9 if k % 4 == 0 else 0.25); t = np.arange(n) / SR
        y = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in (2120, 3170, 4410, 5630)) / 4
        y = (0.6 * y + 0.5 * noise(n, 3000, 12000)) * np.exp(-t / (0.35 if k % 4 == 0 else 0.06))
        place(drum, y * amp, tt)
        tt += beat
        k += 1


def pepa_note(f, dur, amp):
    """pepa (buffalo-horn pipe): nasal reed = odd-rich wave, quick vibrato"""
    n = ti(dur); t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.01 * np.sin(2 * np.pi * 6.5 * t) * np.minimum(1, t / 0.2))) / SR
    y = np.sin(ph) + 0.5 * np.sin(3 * ph) + 0.3 * np.sin(5 * ph) + 0.15 * np.sin(2 * ph)
    return amp * np.tanh(1.5 * y) * env(n, 0.03, min(0.2, dur * 0.4)) / 1.2


S0 = 293.66
SC = [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2, 9 / 4, 5 / 2]     # major pentatonic (Bihu-like)


def phrase(start, idx, step=0.24, amp=0.08, last=1.0):
    for j, k in enumerate(idx):
        d = last if j == len(idx) - 1 else step * 1.05
        place(lead, pepa_note(S0 * SC[k], d, amp), start + step * j)


def shankh(start, dur=2.2, amp=0.25):
    n = ti(dur); t = np.arange(n) / SR
    f = 233 * (1 + 0.03 * np.minimum(1, t / 0.4))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph) + 0.15 * noise(n, 500, 3000)
    place(fx, amp * y * env(n, 0.25, 0.6) / 2, start)


def thunder(start, amp=0.5):
    n = ti(3.0); t = np.arange(n) / SR
    y = noise(n, 25, 400, -1.3) * (np.exp(-t / 0.9) + 0.6 * np.exp(-((t - 0.25) / 0.1) ** 2))
    place(fx, amp * y, start)


def pad(start, end, f0, amp):
    n = ti(end - start)
    t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f0 * r * t + 0.3 * np.sin(2 * np.pi * 0.2 * t + r)) for r, a in ((1, 1), (1.5, 0.5), (2, 0.35), (1.003, 0.6)))
    place(drone, amp * y / 2.4 * env(n, 1.0, 1.0), start)


def shimmer(start, amp=0.12):
    for j, k in enumerate((0, 2, 3, 5, 7)):
        place(fx, bell(S0 * 4 * SC[k] / 2, 2.0, amp), start + 0.09 * j)


# ---- beds
river = noise(ti(12), 150, 3500, -0.6) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.2 * np.arange(ti(12)) / SR))
for a_, b_ in ((B[1], B[3]), (B[9], B[10])):
    bed(a_, b_, loop(river, ti(b_ - a_)), 0.08, 0.4)
rainb = noise(ti(12), 800, 12000, -0.2)
bed(B[8], B[10], loop(rainb, ti(B[10] - B[8])), 0.09, 0.6)
wind = noise(ti(10), 100, 1800, -0.8)
bed(B[3], B[5], wind * (0.6 + 0.4 * np.sin(2 * np.pi * 0.15 * np.arange(ti(10)) / SR)), 0.07, 0.6)
drip = np.zeros(ti(B[8] - B[7]))
for _ in range(10):
    i = rng.integers(0, len(drip) - ti(0.2)); t = np.arange(ti(0.15)) / SR
    drip[i:i + len(t)] += np.sin(2 * np.pi * (1400 + 900 * t / t[-1]) * t) * np.exp(-t / 0.03)
place(amb, drip * 0.15, B[7])
pad(0, B[1], S0 / 2 * 8 / 9, 0.11)              # dark under the hook
pad(B[1], B[3], S0 / 2, 0.09)
pad(B[3], B[6], S0 / 2 * 5 / 6, 0.09)           # minor-ish under the legend
pad(B[6], B[8], S0 / 2, 0.08)
pad(B[8], B[10], S0 / 2 * 8 / 9, 0.08)
pad(B[10], DUR, S0 / 2, 0.10)

# ---- rhythm: dhol + taal in the hook, title, opening doors, Shakti line and CTA
dhol(0.4, B[2], 0.5, 0.30)
taal(B[1], B[2], 0.5, 0.06)
dhol(B[4] + 0.2, B[5], 0.6, 0.18)
dhol(B[10] + 0.2, B[12], 0.46, 0.28)
taal(B[10] + 0.2, B[12], 0.46, 0.06)
dhol(B[12], DUR - 0.6, 0.46, 0.30)
taal(B[12], DUR - 0.6, 0.46, 0.07)

# ---- pepa phrases
phrase(B[1] + 0.1, [0, 2, 3, 5, 3], 0.22, 0.08, 1.0)
phrase(B[2] + 0.2, [3, 4, 3, 2, 0], 0.28, 0.06, 1.4)
phrase(B[10] + 0.6, [3, 5, 6, 5, 7], 0.2, 0.08, 1.0)
phrase(B[12] + 0.2, [5, 4, 3, 2, 3, 5], 0.22, 0.08, 1.2)

# ---- one-shots
for b in B[1:-1]:
    place(fx, whoosh(amp=0.12), b - 0.25)
place(fx, bell(392, 4.0, 0.25), 0.0)
shankh(0.3, 2.0, 0.18)
place(fx, bell(440, 4.5, 0.3), B[1] + 0.1)
shimmer(B[3] + 0.3, 0.08)
n = ti(1.4)
place(fx, whoosh(1.0, 0.25), cap('सती का शरीर') - 0.3)               # chakra flies
shimmer(cap('सती का शरीर') + 0.4, 0.14)                               # burst into light
for j in range(6):
    place(fx, bell(S0 * 2 * SC[j % 5], 2.0, 0.07), B[5] + 0.12 * j * 2 + 0.6)   # shrines light up
place(fx, bell(660, 3.0, 0.16), B[6] + 1.0)                          # light lands on Nilachal
place(fx, tok(150, 0.25, 0.1), cap('मंदिर 3 दिन') + 0.4)             # doors shut
place(fx, tok(110, 0.3, 0.14), cap('मंदिर 3 दिन') + 0.5)
thunder(B[8] + 0.3, 0.35)
thunder(cap('और ब्रह्मपुत्र') + 0.2, 0.3)
place(fx, whoosh(1.0, 0.2), B[10])                                  # doors open
shankh(B[10] + 0.1, 2.2, 0.22)
place(fx, bell(523, 3.5, 0.25), B[10] + 0.3)
shimmer(cap('और प्रसाद') + 0.6, 0.14)
shimmer(cap('शक्ति माना'), 0.16)
place(fx, bell(587, 3.0, 0.22), cap('शक्ति माना'))
tc = TL.line(13)['start']
for dt, f in ((0.5, 1046), (0.75, 1175), (2.4, 1318)):
    place(fx, tok(f, 0.2, 0.03), tc + dt)


def load(path):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).astype(np.float64)


voice = np.zeros(N)
for p in TL.PLACED:
    v = load(p['file'])
    place(voice, v / (np.abs(v).max() + 1e-9) * 0.8, p['start'])
win = int(0.25 * SR)
ev = np.convolve(np.abs(voice), np.ones(win) / win, 'same')
ev = np.clip(ev / (ev.max() + 1e-9) * 4, 0, 1)
# hold the duck through short gaps (0.7 s) so the music doesn't jump up between words, then smooth it
hop = int(0.01 * SR)
e2 = ev[::hop]
held = np.array([e2[max(0, i - 35):i + 35].max() for i in range(len(e2))])
held = np.convolve(held, np.ones(30) / 30, 'same')
ev = np.interp(np.arange(len(ev)), np.arange(len(held)) * hop, held)
music = ((drone + lead + drum * 0.5 + amb) * (1 - 0.6 * ev) + fx * (1 - 0.35 * ev)) * 0.8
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

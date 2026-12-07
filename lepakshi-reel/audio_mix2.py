#!/usr/bin/env python3
"""Lepakshi remake: South Indian palette (mridangam, veena pluck, nadaswaram reed, temple bells), no tanpura.

usage: audio_mix.py build/mix_raw.wav
"""
import subprocess
import sys

import numpy as np

import lp2_timeline as TL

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
mus = np.zeros(N)


def bed(start, end, x, gain, fade=0.5):
    n = min(ti(end) - ti(start), len(x))
    place(amb, x[:n] * env(n, fade, fade) * gain, start)


def loop(x, n):
    return np.tile(x, n // len(x) + 1)[:n]


def mri(kind, amp=1.0):
    """mridangam-like strokes: 'tha' low thump, 'ki' sharp ring, 'dhi' ringing low."""
    n = ti(0.5)
    t = np.arange(n) / SR
    if kind == 'tha':
        y = np.sin(2 * np.pi * (110 - 50 * t) * t) * np.exp(-t / 0.09) + 0.3 * noise(n, 100, 900) * np.exp(-t / 0.01)
    elif kind == 'ki':
        y = np.sin(2 * np.pi * 420 * t) * np.exp(-t / 0.06) + 0.5 * np.sin(2 * np.pi * 840 * t) * np.exp(-t / 0.03) \
            + 0.4 * noise(n, 1500, 7000) * np.exp(-t / 0.006)
    else:
        y = np.sin(2 * np.pi * 210 * t) * np.exp(-t / 0.25) + 0.5 * np.sin(2 * np.pi * (90 - 30 * t) * t) * np.exp(-t / 0.12)
    return amp * y / np.abs(y).max()


def reed(freq, dur, amp=1.0):
    """nadaswaram-like reed: bright odd/even harmonics, vibrato, soft attack."""
    n = ti(dur)
    t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(freq * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * t))) / SR
    y = sum(a * np.sin(k * ph) for k, a in ((1, 1), (2, 0.7), (3, 0.55), (4, 0.35), (5, 0.25), (6, 0.15)))
    return amp * y / np.abs(y).max() * env(n, 0.06, min(0.25, dur / 3))


SA = 196.0  # G
SC = [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2]   # Mohanam (pentatonic) Sa Ri Ga Pa Dha Sa'

# ---- veena pluck melody (Mohanam) through the story, sparse
mel = [0, 2, 3, 4, 3, 2, 1, 0, 2, 3, 5, 4, 3, 2, 3, 1]
k, tt = 0, 0.6
while tt < DUR - 1.5:
    f = SA * SC[mel[k % len(mel)]]
    place(mus, pluck(f, 2.5, 0.9990, 0.5) * 0.55, tt)
    if k % 4 == 0:
        place(mus, pluck(SA / 2, 3.5, 0.9993, 0.3) * 0.5, tt)
    k += 1
    tt += 0.6 if k % 4 else 0.9
mus /= np.abs(mus).max()
mus *= 0.18

# ---- mridangam pattern: hook, engineer, builders, Nandi, CTA
drum = np.zeros(N)
pat = ['tha', 'ki', 'ki', 'tha', 'dhi', 'ki', 'tha', 'ki']
for s0, s1, step, a in ((0.0, B[1], 0.25, 0.5), (B[4], B[5], 0.3, 0.45), (B[5], B[6], 0.25, 0.5),
                        (B[8], B[9], 0.3, 0.45), (B[9], DUR - 0.8, 0.25, 0.5)):
    tt, k = s0, 0
    while tt < s1:
        place(drum, mri(pat[k % 8], a * (1.0 if k % 4 == 0 else 0.7)), tt)
        k += 1
        tt += step
drum *= 0.55

# ---- nadaswaram phrases at the reveals
for t0, notes in ((B[1] + 0.05, [(3, 0.4), (4, 0.4), (5, 1.4)]),          # title
                  (B[6] + 3.1, [(2, 0.35), (3, 0.35), (5, 1.6)]),           # "le pakshi"
                  (B[7] + 0.2, [(0, 0.5), (2, 0.5), (3, 1.4)]),             # naga
                  (B[9] + 3.5, [(3, 0.3), (4, 0.3), (5, 0.3), (5, 1.0)])):  # jai veerabhadra
    for i, d_ in notes:
        place(fx, reed(SA * SC[i], d_ + 0.05, 0.11), t0)
        t0 += d_

# ---- ambience: stone hall room tone, outdoor wind + birds, dusk for Jatayu
room = noise(ti(12), 60, 500, -1.0)
wind = noise(ti(12), 80, 1200, -0.7)
birds = np.zeros(ti(12))
for _ in range(22):
    i = rng.integers(0, len(birds) - ti(0.3))
    n = ti(rng.uniform(0.06, 0.14))
    t = np.arange(n) / SR
    f0 = rng.uniform(2500, 4200)
    birds[i:i + n] += np.sin(2 * np.pi * (f0 + 1800 * t / t[-1]) * t) * np.sin(np.pi * t / t[-1]) ** 2
birds /= np.abs(birds).max()
for s0, s1 in ((0, B[1]), (B[2], B[5]), (B[9], DUR)):
    bed(s0, s1, loop(room, ti(s1 - s0)), 0.10, 0.2)
for s0, s1 in ((B[1], B[2]), (B[5], B[6]), (B[7], B[9])):
    bed(s0 - 0.2, s1 + 0.2, loop(wind * 0.5 + birds * 0.5, ti(s1 + 0.4 - s0)), 0.08)
bed(B[6], B[7], loop(wind, ti(B[7] - B[6])), 0.12)

# ---- one-shots
for b in B[1:-1]:
    place(fx, whoosh(amp=0.15), b - 0.25)
place(fx, np.sin(2 * np.pi * 55 * np.arange(ti(1.8)) / SR) * np.exp(-np.arange(ti(1.8)) / SR / 0.4) * 0.4, 0.0)
place(fx, whoosh(2.6, 0.13), 0.4)                                 # cloth swish (hook)
place(fx, bell(520, 4.0, 0.25), cap('आर-पार'))
place(fx, bell(440, 4.5, 0.28), B[1] + 0.05)                      # title
for k in range(14):                                               # pillar counter ticks
    place(fx, tok(900 + 30 * k, 0.05, 0.02), B[2] + 2.0 * (1 - (1 - k / 14) ** 0.5))
place(fx, noise(ti(1.0), 40, 300, -1) * np.exp(-np.arange(ti(1.0)) / SR / 0.3) * 0.3, cap('ज़मीन को पूरा'))
place(fx, whoosh(2.6, 0.12), B[3] + 0.3)                          # cloth swish (devotees)
place(fx, bell(880, 2.5, 0.18), cap('इससे सौभाग्य'))
for k in range(5):                                                # sparkle chimes
    place(fx, bell(1320 + 220 * k, 0.8, 0.05), cap('इससे सौभाग्य') + 0.1 + 0.12 * k)
# engineer heaves: grunt-ish low push, stone grinding scrape, then a thud + dust
tsh = cap('और खंभा थोड़ा')
place(fx, noise(ti(1.8), 80, 900, -0.8) * env(ti(1.8), 0.4, 0.4) * 0.22, tsh - 1.6)
n = ti(0.9); t = np.arange(n) / SR
place(fx, noise(n, 200, 2500, -0.4) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t)) * env(n, 0.05, 0.3) * 0.35, tsh + 0.2)
place(fx, np.sin(2 * np.pi * (60 - 20 * t) * t) * np.exp(-t / 0.2) * 0.45, tsh + 1.0)
# builders: hammer on chisel
tt = B[5] + 0.3
while tt < B[6] - 0.5:
    place(fx, tok(2400 + rng.uniform(-200, 200), 0.08, 0.015), tt)
    tt += 0.5
# Jatayu: falling whoosh + thump, wing flaps on rise
place(fx, whoosh(1.4, 0.22), B[6] + 0.6)
n = ti(1.0); t = np.arange(n) / SR
place(fx, np.sin(2 * np.pi * (70 - 20 * t) * t) * np.exp(-t / 0.15) * 0.4, B[6] + 1.9)
place(fx, bell(660, 3.5, 0.28), cap('ले पक्षी'))
for k in range(5):
    place(fx, noise(ti(0.18), 150, 1500, -0.5) * np.sin(np.pi * np.linspace(0, 1, ti(0.18))) * 0.2, cap('यानी') + 0.2 + 0.28 * k)
# naga: hiss + bells; Nandi: deep bell + tok on number
place(fx, noise(ti(1.2), 3000, 9000) * env(ti(1.2), 0.3, 0.6) * 0.06, B[7] + 0.4)
place(fx, bell(392, 4.5, 0.25), cap('सात फनों'))
place(fx, bell(330, 5.0, 0.28), B[8] + 0.1)
place(fx, tok(250, 0.25), cap('लगभग 27'))
# CTA buttons
tb = TL.line('cta', 1)['start']
for dt, f in ((0.4, 1046), (0.65, 1175), (0.9, 1318)):
    place(fx, tok(f, 0.2, 0.03), tb + dt)
place(fx, bell(1320, 1.5, 0.14), tb + 1.0)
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
music = (mus + drum + amb) * (1 - 0.55 * ev) + fx * (1 - 0.3 * ev)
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

#!/usr/bin/env python3
"""Synthesised score + sound design for the Muktinath reel, mixed under the Hindi voiceover.

usage: audio.py audio/voiceover.mp3 build/mix.wav
"""
import subprocess
import sys

import numpy as np

SR = 48000
DUR = 75.4
OFF = 0.6          # narration offset on the ORIGINAL timeline
SHIFT = 4.85       # whole original timeline moved later for the cold-open hook
HOOK_AT, CTA_AT = 0.15, 65.1
N = int(SR * DUR)
rng = np.random.default_rng(12)


def t_idx(sec):
    return int(sec * SR)


def shaped_noise(n, lo, hi, tilt=0.0):
    """Band-limited noise via FFT shaping."""
    X = np.fft.rfft(rng.normal(0, 1, n))
    f = np.fft.rfftfreq(n, 1 / SR)
    g = ((f > lo) & (f < hi)).astype(float)
    g *= (np.maximum(f, 1.0) / 1000.0) ** tilt
    y = np.fft.irfft(X * g, n)
    return y / (np.abs(y).max() + 1e-9)


def env(n, a, r):
    e = np.ones(n)
    ia, ir = int(a * SR), int(r * SR)
    if ia:
        e[:ia] = np.linspace(0, 1, ia)
    if ir:
        e[-ir:] *= np.linspace(1, 0, ir)
    return e


def place(buf, x, start):
    i = t_idx(start)
    j = min(len(buf), i + len(x))
    if j > i:
        buf[i:j] += x[: j - i]


# ------------------------------------------------------------- tanpura drone (Karplus-Strong)
def pluck(freq, dur=4.5, decay=0.9993, bright=0.5):
    p = int(round(SR / freq))
    n = int(dur * SR)
    y = np.zeros(n + p + 1)
    y[:p] = rng.uniform(-1, 1, p) * np.hanning(p) ** 0.3
    for k in range(1, n // p + 1):
        s, e = k * p, min((k + 1) * p, n + p)
        prev = y[s - p:e - p]
        prev1 = y[s - p - 1:e - p - 1] if s - p - 1 >= 0 else np.concatenate([[0], y[s - p:e - p - 1]])
        y[s:e] = decay * ((1 - bright) * 0.5 * (prev + prev1) + bright * prev)
    y = y[:n]
    return y * env(n, 0.005, 0.8)


SA = 138.6
drone = np.zeros(N)
pattern = [SA * 0.75, SA, SA, SA * 0.5]
beat = 0.78
k = 0
tt = 0.15
while tt < DUR - 1:
    place(drone, pluck(pattern[k % 4], bright=0.35 if k % 4 else 0.25) * (0.9 if k % 4 == 3 else 0.7), tt)
    k += 1
    tt += beat
drone /= np.abs(drone).max()
# gentle swell in, long fade out
de = np.ones(N)
de[: t_idx(2.5)] = np.linspace(0.2, 1, t_idx(2.5))
de[t_idx(DUR - 3):] = np.linspace(1, 0, N - t_idx(DUR - 3))
drone *= de * 0.22


# ------------------------------------------------------------- one-shots
def bell(f0=520, dur=4.0, amp=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for ratio, a, d in [(0.56, 0.5, 1.6), (0.92, 0.6, 1.2), (1.19, 0.9, 1.0), (1.71, 0.5, 0.7), (2.0, 0.4, 0.6),
                        (2.74, 0.3, 0.45), (3.0, 0.25, 0.4), (3.76, 0.15, 0.3), (4.07, 0.12, 0.25)]:
        y += a * np.sin(2 * np.pi * f0 * ratio * t + rng.uniform(0, 6)) * np.exp(-t / d)
    y *= env(n, 0.002, 0.3)
    return amp * y / np.abs(y).max()


def whoosh(dur=0.45, amp=1.0):
    n = int(dur * SR)
    x = shaped_noise(n, 600, 9000, tilt=-0.3)
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return amp * x * e


def tok(f=320, amp=1.0):
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.05) + 0.4 * shaped_noise(n, 800, 4000) * np.exp(-t / 0.01)
    return amp * y / np.abs(y).max()


fx = np.zeros(N)
BOUNDS = [8.4, 13.5, 19.45, 24.9, 33.9, 40.0, 43.9, 50.45, 60.1]
for b in BOUNDS:
    place(fx, whoosh(amp=0.18), b - 0.25)
place(fx, bell(520, 4.5, 0.32), 8.55)            # temple reveal
place(fx, bell(780, 3.5, 0.18), 13.6)            # vishnu
for k_ in range(4):                              # small prayer-wheel bells
    place(fx, bell(1400 + 90 * k_, 1.6, 0.07), 19.7 + k_ * 0.9)
for s, f in ((40.0, 300), (40.7, 360), (41.35, 270)):
    place(fx, tok(f, 0.22), s)
place(fx, bell(600, 4.0, 0.25), 43.0)            # elements merge
place(fx, tok(180, 0.3), 48.1)                   # stone splits
place(fx, bell(520, 5.5, 0.32), 56.55)           # title at dusk
place(fx, bell(660, 3.0, 0.16), 60.3)
# title pops: tiny paper taps
for s in (2.25, 8.15, 8.6, 9.75, 13.0, 16.4, 20.35, 22.2, 26.2, 34.2, 46.4):
    place(fx, tok(900, 0.06), s)

# ------------------------------------------------------------- ambiences
amb = np.zeros(N)


def bed(start, end, x, gain, fade=0.5):
    n = min(t_idx(end) - t_idx(start), len(x))
    seg = x[:n] * env(n, fade, fade) * gain
    place(amb, seg, start)


lfo = lambda n, f, d: 1 - d + d * (0.5 + 0.5 * np.sin(2 * np.pi * f * np.arange(n) / SR + rng.uniform(0, 6)))
nw = t_idx(12)
wind = shaped_noise(nw, 80, 900, tilt=-0.8) * lfo(nw, 0.13, 0.6)
bed(0, 9.0, wind, 0.10, 1.0)
bed(8.4, 13.7, wind[::-1].copy(), 0.06)
bed(19.3, 25.1, wind, 0.06)
bed(50.3, 60.4, np.concatenate([wind, wind[::-1]]), 0.07, 1.0)
nwat = t_idx(10)
water = shaped_noise(nwat, 500, 7000, tilt=-0.2) * lfo(nwat, 3.1, 0.25)
bed(24.8, 34.1, water, 0.10)
bed(43.8, 50.6, water[::-1].copy() * 0.8 + 0.2 * shaped_noise(nwat, 100, 500), 0.08)
nf = t_idx(6.4)
fire = shaped_noise(nf, 60, 400) * 0.6
cr = np.zeros(nf)
for _ in range(220):
    i = rng.integers(0, nf - 400)
    cr[i:i + 300] += rng.uniform(0.3, 1) * np.exp(-np.arange(300) / 40) * rng.choice([-1, 1])
cr = np.convolve(cr, np.ones(3) / 3, 'same')
bed(33.8, 40.2, fire + cr * 0.8, 0.10)

# move the original film's sound design later to make room for the hook
s_ = t_idx(SHIFT)
fx = np.concatenate([np.zeros(s_), fx[:-s_]])
amb = np.concatenate([np.zeros(s_), amb[:-s_]])
# hook: impact + bell on frame 0, fire bed, stamp on "ये सच है"
boom_n = t_idx(2.5)
tb = np.arange(boom_n) / SR
boom = np.sin(2 * np.pi * 55 * tb * (1 - 0.3 * tb / 2.5)) * np.exp(-tb / 0.6)
place(fx, boom * 0.45, 0.0)
place(fx, bell(520, 4.0, 0.22), 0.02)
bed(0.0, 5.2, fire + cr * 0.8, 0.09, 0.05)
place(fx, tok(220, 0.35), 4.1)
place(fx, whoosh(amp=0.18), 4.85)
# CTA: bubble pop, 'जय मुक्तिनाथ' bell, follow-button ding
place(fx, tok(700, 0.18), CTA_AT - 0.15 + 2.6)
place(fx, bell(880, 2.5, 0.16), CTA_AT - 0.15 + 3.7)
place(fx, bell(1320, 1.5, 0.14), CTA_AT - 0.15 + 5.2)


def load(path):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).astype(np.float64)


# ------------------------------------------------------------- voice + ducking
voice = np.zeros(N)
place(voice, load(sys.argv[1]), OFF + SHIFT)
place(voice, load('audio/hook_fast.wav'), HOOK_AT)
place(voice, load('audio/cta.mp3'), CTA_AT)
a = np.abs(voice)
win = int(0.25 * SR)
envv = np.convolve(a, np.ones(win) / win, 'same')
envv = envv / (envv.max() + 1e-9)
duck = 1 - 0.55 * np.clip(envv * 4, 0, 1)

music = (drone + amb) * duck + fx * (1 - 0.3 * np.clip(envv * 4, 0, 1))
L = voice + music * 1.0
R = voice + music * 1.0
# slight stereo width on the bed
d = int(0.012 * SR)
R[d:] = voice[d:] + music[:-d]
out = np.stack([L, R], 1)
out /= np.abs(out).max() / 0.89
out.astype(np.float32).tofile(sys.argv[2] + '.f32')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', sys.argv[2] + '.f32',
                '-c:a', 'pcm_s24le', sys.argv[2]], check=True)
print('ok', out.shape[0] / SR)

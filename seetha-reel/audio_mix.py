#!/usr/bin/env python3
"""Free score + sound design for Seetha Amman: hill stream, birds, bansuri in a Durga-like pentatonic, Sri Lankan
geta-bera style drum, temple bells, fire crackle, sea; ducked under the user's narration.

usage: audio_mix.py build/mix_raw.wav
"""
import subprocess
import sys

import numpy as np

import math

import st_timeline as TL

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
flute = np.zeros(N)


def bed(start, end, x, gain, fade=0.5):
    n = min(ti(end) - ti(start), len(x))
    place(amb, x[:n] * env(n, fade, fade) * gain, start)


def loop(x, n):
    return np.tile(x, n // len(x) + 1)[:n]


def stream_bed(n):
    """babbling hill stream: band noise with fast random bubbling"""
    base = noise(n, 300, 5000, -0.4)
    bub = np.zeros(n)
    for _ in range(int(n / SR * 25)):
        i = rng.integers(0, n - ti(0.05))
        m = ti(rng.uniform(0.01, 0.04))
        t = np.arange(m) / SR
        f = rng.uniform(600, 1800)
        bub[i:i + m] += np.sin(2 * np.pi * f * (1 + 2 * t / t[-1]) * t) * np.sin(np.pi * t / t[-1]) * rng.uniform(0.2, 0.6)
    return 0.7 * base * (0.8 + 0.2 * np.sin(2 * np.pi * 0.3 * np.arange(n) / SR)) + 0.5 * bub


def chirp_bird(start, amp=0.08, notes=3):
    for j in range(notes):
        m = ti(0.09)
        t = np.arange(m) / SR
        f = rng.uniform(2800, 4200)
        y = np.sin(2 * np.pi * np.cumsum(f + 1400 * np.sin(np.pi * t / t[-1])) / SR) * np.sin(np.pi * t / t[-1])
        place(fx, y * amp, start + j * 0.13)


def flute_note(f, dur, amp):
    """bansuri: sine + soft 2nd/3rd harmonic, breath noise, delayed vibrato"""
    n = ti(dur)
    t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.35)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    y = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    y += 0.12 * noise(n, 1500, 6000) * np.exp(-t / 0.12)
    return amp * y * env(n, 0.06, min(0.25, dur * 0.4)) / 1.4


# pentatonic (Durga-like: S R M P D) on D, played as short phrases between story beats
S0 = 293.66
SC = [1, 9 / 8, 4 / 3, 3 / 2, 5 / 3, 2, 9 / 4, 8 / 3]


def phrase(start, idx, step=0.32, amp=0.10, last=1.6):
    for j, k in enumerate(idx):
        d = step * (last / step if j == len(idx) - 1 else 1.05)
        place(flute, flute_note(S0 * SC[k], d, amp), start + step * j)


def geta(start, end, beat, amp):
    """Sri Lankan geta-bera style two-headed drum: deep left head + bright slap, 8-step pattern"""
    pat = ['B', '', 's', 'B', 's', '', 's', 's']
    tt, k = start, 0
    while tt < end:
        p = pat[k % 8]
        if p == 'B':
            n = ti(0.4); t = np.arange(n) / SR
            place(drum, np.sin(2 * np.pi * (110 - 30 * t) * t) * np.exp(-t / 0.12) * amp, tt)
        elif p == 's':
            n = ti(0.15); t = np.arange(n) / SR
            y = np.sin(2 * np.pi * 420 * t) * np.exp(-t / 0.03) + 0.6 * noise(n, 1200, 7000) * np.exp(-t / 0.012)
            place(drum, y * amp * 0.45, tt)
        tt += beat / 2
        k += 1


def pad(start, end, f0, amp):
    """soft pad (root + fifth + octave), slow swell — no tanpura"""
    n = ti(end - start)
    t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f0 * r * t + 0.3 * np.sin(2 * np.pi * 0.2 * t + r)) for r, a in ((1, 1), (1.5, 0.5), (2, 0.35), (1.003, 0.6)))
    place(drone, amp * y / 2.4 * env(n, 1.0, 1.0), start)


def crackle(n, amp):
    y = noise(n, 60, 900, -1) * 0.6
    for _ in range(int(n / SR * 40)):
        i = rng.integers(0, n - 300)
        y[i:i + 200] += rng.normal(0, 1, 200) * np.exp(-np.arange(200) / 40) * rng.uniform(0.5, 1.5)
    return amp * y / np.abs(y).max()


def shimmer(start, amp=0.12, up=True):
    for j, k in enumerate((0, 2, 3, 5, 7) if up else (7, 5, 3, 2, 0)):
        place(fx, bell(S0 * 4 * SC[k] / 2, 2.0, amp), start + 0.09 * j)


# ---- beds
st = stream_bed(ti(14))
for a_, b_, g in ((B[1], B[2], 0.10), (B[5], B[7], 0.12), (B[8], B[9], 0.08)):
    bed(a_, b_, loop(st, ti(b_ - a_)), g, 0.4)
wind = noise(ti(10), 120, 2500, -0.6)
bed(B[3], B[4], wind * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * np.arange(ti(10)) / SR)), 0.08, 0.5)
waves = noise(ti(8), 80, 3000, -0.7) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.25 * np.arange(ti(8)) / SR) ** 2)
bed(B[9], B[10], waves, 0.10, 0.4)
pad(0, B[2], S0 / 2, 0.10)
pad(B[2], B[4], S0 / 2 * 8 / 9, 0.08)            # darker under Ashok Vatika
pad(B[4], B[7], S0 / 2, 0.08)
pad(B[8], B[9], S0 / 2 * 3 / 4, 0.08)            # night
pad(B[9], DUR, S0 / 2, 0.10)
fire = crackle(ti(B[8] - cap('हनुमान जी की लगाई') + 0.3), 0.25)
place(amb, fire * env(len(fire), 0.3, 0.4), cap('हनुमान जी की लगाई') - 0.3)

# ---- drum: builds under the hook, light under the story, full at 2021 and the CTA
geta(0.0, B[1], 0.6, 0.30)
geta(B[4], B[5], 0.7, 0.16)
geta(B[6], B[7], 0.6, 0.18)
geta(B[9], DUR - 0.6, 0.55, 0.32)

# ---- flute phrases (between lines and under calm scenes)
phrase(B[1] + 0.2, [0, 2, 3, 4, 3], 0.28, 0.09)
phrase(B[3] + 0.1, [3, 4, 5, 4, 3, 2], 0.34, 0.09, 1.8)
phrase(B[5] + 0.2, [5, 4, 3, 2, 3], 0.36, 0.08, 1.8)
phrase(B[8] + 0.3, [0, 1, 3, 2, 0], 0.40, 0.07, 2.0)
phrase(B[10] + 0.1, [3, 4, 5, 7, 5], 0.26, 0.09, 1.4)

# ---- one-shots
for b in B[1:-1]:
    place(fx, whoosh(amp=0.13), b - 0.25)
place(fx, bell(587, 3.5, 0.2), 0.0)                                   # hook hit
shimmer(cap('श्रीलंका का') + 0.1, 0.10)                                # the stone rises
place(fx, bell(440, 4.5, 0.3), B[1] + 0.1)                            # title: temple bell
place(fx, bell(880, 2.5, 0.12), B[1] + 0.8)
n = ti(2.0); t = np.arange(n) / SR                                    # Ravana enters: low rumble + thump
place(fx, noise(n, 30, 200, -1.2) * env(n, 0.3, 0.8) * 0.35, cap('जहाँ रावण') - 0.4)
place(fx, np.sin(2 * np.pi * (55 - 15 * t) * t) * np.exp(-t / 0.3) * 0.4, cap('जहाँ रावण') - 0.1)
for k in range(3):
    chirp_bird(B[3] + 0.6 + 1.1 * k, 0.06)
place(fx, whoosh(0.7, 0.2), B[4] + 0.0)                               # Hanuman lands
place(fx, tok(180, 0.25, 0.08), B[4] + 0.75)
shimmer(cap('श्रीराम की') + 0.05, 0.14)                               # the ring
chirp_bird(B[5] + 1.2, 0.05)
place(fx, bell(660, 2.5, 0.14), cap('गोल निशान') + 0.3)               # the marks glow
place(fx, whoosh(1.2, 0.22), cap('हनुमान जी के पैरों') - 0.1)          # Hanuman leaps over
place(fx, tok(150, 0.3, 0.12), B[7] + 0.4)                            # 'black soil' thump
place(fx, whoosh(0.9, 0.3), cap('हनुमान जी की लगाई') - 0.3)            # fire whoosh
for k in range(3):                                                    # idols surface
    place(fx, bell(S0 * 2 * SC[(0, 2, 4)[k]], 3.0, 0.14), cap('इसी धारा में तीन') + 0.35 * k + 0.2)
place(fx, whoosh(1.4, 0.2), cap('इसी धारा का'))                       # the stone flies
shimmer(cap('अयोध्या ले') + 0.8, 0.14)
place(fx, bell(392, 4.0, 0.25), cap('अयोध्या ले') + 0.9)
place(fx, bell(1175, 1.5, 0.10), B[10] + 0.4)
tc = TL.line(11)['start']
for dt, f in ((0.5, 1046), (0.75, 1175), (1.0, 1318)):                # button pops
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
music = ((drone + flute + drum * 0.5 + amb) * (1 - 0.6 * ev) + fx * (1 - 0.35 * ev)) * 0.8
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

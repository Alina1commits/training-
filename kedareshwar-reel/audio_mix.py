#!/usr/bin/env python3
"""Free score + sound design for Kedareshwar Cave, mixed under the Kokoro Hindi narration (cave drips + echo, bansuri in Bhairav, pakhawaj, stone cracks, birds, rain).

usage: audio_mix.py build/mix_raw.wav
"""
import subprocess
import sys

import numpy as np

import kd_timeline as TL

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



tt = np.arange(N) / SR


def echo(x, taps=((0.23, 0.45), (0.47, 0.28), (0.71, 0.16), (0.97, 0.09))):
    y = np.concatenate([x, np.zeros(ti(1.2))])
    out = y.copy()
    for d, g in taps:
        k = ti(d)
        out[k:] += y[:-k] * g
    return out


def drip(f, amp=0.1):
    n = ti(0.09)
    t = np.arange(n) / SR
    return echo(amp * np.sin(2 * np.pi * f * (1 + 4 * t) * t) * np.exp(-t / 0.025))


def flute(f, dur, amp=0.12):
    n = ti(dur)
    t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / 0.3, 0, 1)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    y = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph) + 0.1 * noise(n, 1200, 5000) * np.exp(-t / 0.15)
    return amp * y / 1.3 * env(n, 0.08, min(0.25, dur / 3))


def pakhawaj(amp=0.4, f0=72, dec=0.35):
    n = ti(1.0)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * (f0 + 40 * np.exp(-t / 0.04)) * t) * np.exp(-t / dec) + 0.3 * noise(n, 200, 2500) * np.exp(-t / 0.01)
    return amp * y / np.abs(y).max()


def crack(amp=0.45):
    n = ti(1.6)
    t = np.arange(n) / SR
    y = noise(n, 1200, 9000, -0.1) * np.exp(-t / 0.03) + 0.8 * noise(n, 30, 300, -1.0) * np.exp(-t / 0.5)
    return amp * y / np.abs(y).max()


def splash(amp=0.25):
    n = ti(0.9)
    t = np.arange(n) / SR
    return amp * noise(n, 300, 8000, -0.4) * np.exp(-t / 0.18) * np.clip(t / 0.01, 0, 1)


def chirp(f, amp=0.05):
    n = ti(0.14)
    t = np.arange(n) / SR
    return amp * np.sin(2 * np.pi * (f + 1800 * t) * t) * np.sin(np.pi * t / 0.14)


def thunder(amp=0.5):
    n = ti(3.5)
    t = np.arange(n) / SR
    y = noise(n, 300, 10000, -0.2) * np.exp(-t / 0.09) + noise(n, 25, 220, -1.2) * np.exp(-t / 1.1) * 0.9
    return amp * y / np.abs(y).max()


fx = np.zeros(N)
amb = np.zeros(N)
drum = np.zeros(N)
mel = np.zeros(N)


def bed(start, end, x, gain, fade=0.5):
    n = min(ti(end) - ti(start), len(x))
    place(amb, x[:n] * env(n, fade, fade) * gain, start)


def loop(x, n):
    return np.tile(x, n // len(x) + 1)[:n]


CAVE = [(0, B[2]), (B[4], B[7]), (cap('शिवलिंग तक') - 0.15, DUR)]
# cave air: a low hollow rumble + echoing drips
air = noise(ti(10), 35, 260, -1.0)
for a, b in CAVE:
    bed(a, b, loop(air, ti(b - a)), 0.09, 0.4)
    t0 = a + 0.2
    while t0 < b - 0.3:
        place(fx, drip(900 + 900 * rng.random(), 0.05 + 0.04 * rng.random()), t0)
        t0 += 0.6 + 0.9 * rng.random()

# outside: breeze + birds (fort, climb, history); monsoon: rain + rushing stream + thunder
breeze = noise(ti(10), 200, 3000, -0.6) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.15 * np.arange(ti(10)) / SR))
bed(B[2], B[4], loop(breeze, ti(B[4] - B[2])), 0.07, 0.4)
bed(B[7], B[8], loop(breeze, ti(B[8] - B[7])), 0.06, 0.3)
for s0_, s1_ in ((B[2], B[4]), (B[7], B[8])):
    t0 = s0_ + 0.4
    while t0 < s1_ - 0.4:
        for k in range(int(rng.integers(2, 4))):
            place(fx, chirp(2400 + 900 * rng.random()), t0 + 0.11 * k)
        t0 += 0.9 + 1.3 * rng.random()
rainn = noise(ti(8), 800, 12000, -0.2)
stream = noise(ti(8), 120, 3000, -0.5) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.3 * np.arange(ti(8)) / SR))
bed(B[8], B[9], loop(rainn, ti(B[9] - B[8])), 0.1, 0.25)
tcut = cap('शिवलिंग तक') - 0.15
bed(B[8], tcut + 0.2, loop(stream, ti(tcut + 0.2 - B[8])), 0.16, 0.25)
place(fx, thunder(0.45), B[8] + 0.05)
place(fx, noise(ti(2.5), 40, 400, -0.8) * env(ti(2.5), 0.8, 0.8) * 0.2, tcut + 0.1)      # the cave floods

# music: slow bansuri phrase in Bhairav (S r G m P d N), over the reveal, the legend and the ending
S = 293.66
R = {'S': 1, 'r': 16 / 15, 'G': 5 / 4, 'm': 4 / 3, 'P': 3 / 2, 'd': 8 / 5, 'N': 15 / 8, "S'": 2}
def phrase(start, notes, amp=0.1):
    t0 = start
    for nm, d in notes:
        if nm:
            place(mel, echo(flute(S * R[nm], d + 0.1, amp), ((0.3, 0.3), (0.6, 0.15))), t0)
        t0 += d
phrase(B[4] + 0.7, [('S', 0.8), ('r', 0.4), ('G', 0.8), ('m', 0.6), ('P', 1.4), ('d', 0.5), ('P', 1.2)])
phrase(B[5] + 0.2, [('P', 0.6), ('d', 0.6), ('N', 0.6), ("S'", 1.4), ('N', 0.4), ('d', 0.4), ('P', 1.2)])
phrase(B[9] + 0.1, [('G', 0.5), ('m', 0.5), ('P', 0.9), ('d', 0.5), ('P', 0.5), ('m', 0.5), ('G', 0.6), ('r', 0.4), ('S', 1.2)], 0.09)
phrase(0.4, [('S', 1.2), ('r', 0.6), ('S', 1.6)], 0.07)

# hook: bell with a long cave echo on the name; pillars crack and splash
place(drum, pakhawaj(0.5, 58, 0.6), 0.02)
place(fx, noise(ti(1.4), 30, 200, -1) * env(ti(1.4), 0.05, 0.9) * 0.25, 0.0)
place(fx, echo(bell(392, 4.0, 0.3)), TL.line('hook', 1)['start'])
tb = cap('चार खंभे थे') + 1.15
for i in range(3):
    place(fx, crack(0.4), tb + 0.28 * i)
    place(fx, splash(0.22), tb + 0.28 * i + 0.7)
    place(drum, pakhawaj(0.35, 66), tb + 0.28 * i + 0.05)
# the fourth pillar trembles: a quickening pakhawaj pulse, then a hit on "Kali Yuga's end"
tq = cap('जिस दिन चौथा')
t0, gap = tq, 0.5
while t0 < cap('उस दिन कलियुग') - 0.1:
    place(drum, pakhawaj(0.25, 80, 0.2), t0)
    t0 += gap
    gap = max(0.18, gap * 0.82)
place(drum, pakhawaj(0.55, 58, 0.6), cap('उस दिन कलियुग'))
place(fx, noise(ti(1.5), 30, 200, -1) * env(ti(1.5), 0.3, 1.0) * 0.25, tq)            # low quake rumble
# climb: footsteps on stone
t0 = B[3] + 0.15
while t0 < cap('चट्टान में') + 0.4:
    place(fx, tok(150 + 30 * rng.random(), 0.06, 0.025), t0)
    t0 += 0.36
# darshan reveal in the cave: bell + soft splashes of the wading pilgrim
place(fx, echo(bell(523, 4.5, 0.26)), B[4] + 0.55)
for k in range(5):
    place(fx, splash(0.05), B[4] + 1.0 + 1.1 * k)
# legend: four pakhawaj strokes as the yugas are named, then the three breaks again
for k, dt in enumerate((0.05, 0.45, 0.85)):
    place(drum, pakhawaj(0.28, 90 - 8 * k, 0.25), cap('सतयुग') + dt)
place(drum, pakhawaj(0.4, 62, 0.5), cap('और कलियुग'))
t0b = cap('हर युग के अंत') + 0.35
for i in range(3):
    place(fx, crack(0.38), t0b + 0.55 * i)
    place(fx, splash(0.2), t0b + 0.55 * i + 0.7)
place(fx, echo(bell(659, 3.5, 0.2)), cap('एक खंभा टूटा') + 1.1)
# history: chisel strikes on rock, timed with the sculptor's hammer
k = 0
while B[7] + k / 2.2 < B[8] - 0.2:
    place(fx, echo(tok(2200, 0.1, 0.01), ((0.15, 0.25),)), B[7] + k / 2.2)
    k += 1

# ---- one-shots
for b in B[1:-1]:
    place(fx, whoosh(amp=0.12), b - 0.25)
tc = TL.line('cta', 1)['start']
place(fx, echo(bell(784, 3.0, 0.18)), B[9] + 0.1)
for dt, f in ((0.3, 1046), (0.5, 1175), (0.7, 1318)):
    place(fx, tok(f, 0.2, 0.03), tc + dt)
drone = mel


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

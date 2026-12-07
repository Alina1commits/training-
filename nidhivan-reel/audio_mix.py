#!/usr/bin/env python3
"""Free score + sound design for Nidhivan, mixed under the Kokoro Hindi narration:
ghungroo (anklet bells), manjira, dholak, crickets + owl, rustling leaves, gate bell + door thud, a flute phrase in Yaman,
a soft harmonium pad (no tanpura, no pakhawaj, no cave drips).

usage: audio_mix.py build/mix_raw.wav
"""
import subprocess
import sys

import numpy as np

import nv_timeline as TL

SR = 48000
DUR = TL.DUR
N = int(SR * DUR)
B = TL.scene_bounds()
rng = np.random.default_rng(21)
CAPS = TL.captions()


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


def cap(sub):
    return next(c[0] for c in CAPS if sub in c[2])


def bell(f0=520, dur=4.0, amp=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t * d) for r, a, d in
            ((1, 1, 1.2), (2.76, 0.5, 2.0), (5.4, 0.25, 3.5), (8.9, 0.12, 5)))
    return amp * y * env(n, 0.002, 0.3)


def ghungroo(amp=0.12, dur=0.18):
    """a shake of anklet bells: many tiny bright bells"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for k in range(9):
        f = rng.uniform(3800, 6800)
        o = int(rng.uniform(0, 0.04) * SR)
        y[o:] += np.sin(2 * np.pi * f * t[:n - o]) * np.exp(-t[:n - o] * rng.uniform(25, 40))
    y += noise(n, 5000, 12000) * np.exp(-t * 40) * 0.4
    return amp * y / (np.abs(y).max() + 1e-9)


def manjira(amp=0.12, dur=1.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((2630, 2.2), (3510, 2.8), (4890, 3.5), (6230, 4.0)))
    y += noise(n, 3000, 10000) * np.exp(-t * 18) * 0.6
    return amp * y / (np.abs(y).max() + 1e-9)


def dholak(kind='dha', amp=0.4):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    if kind == 'dha':   # low bass head with a pitch bend
        f = 95 + 50 * np.exp(-t * 18)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
        y += noise(n, 300, 2500) * np.exp(-t * 60) * 0.25
    else:               # 'ta': high head slap
        y = np.sin(2 * np.pi * 410 * t) * np.exp(-t * 26) + noise(n, 1200, 6000) * np.exp(-t * 70) * 0.5
    return amp * y / (np.abs(y).max() + 1e-9)


def flute(f, dur, amp=0.12):
    n = int(dur * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / 0.3, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    y = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    y += noise(n, 800, 5000) * 0.06
    return amp * y * env(n, 0.07, min(0.25, dur * 0.4))


def pad(freqs, dur, amp=0.05):
    """harmonium-like reed pad"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for f in freqs:
        for h in range(1, 7):
            y += np.sin(2 * np.pi * f * h * t * (1 + 0.0015 * (h % 2))) / h ** 1.2
    y *= 1 + 0.08 * np.sin(2 * np.pi * 0.9 * t)
    return amp * y / (np.abs(y).max() + 1e-9) * env(n, 1.0, 1.2)


def crickets(n, amp=0.03):
    t = np.arange(n) / SR
    y = np.zeros(n)
    for f, rate, ph in ((4300, 3.1, 0), (4700, 2.6, 1.3), (5100, 3.7, 2.1)):
        chirp = (np.sin(2 * np.pi * rate * t + ph) > 0.6) * (np.sin(2 * np.pi * 30 * t) > 0)
        y += np.sin(2 * np.pi * f * t) * chirp
    return amp * y / 3


def owl(amp=0.12):
    out = np.zeros(int(1.4 * SR))
    for k, (o, d) in enumerate(((0, 0.35), (0.5, 0.2), (0.75, 0.55))):
        n = int(d * SR)
        t = np.arange(n) / SR
        f = 380 - 30 * t / d
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.05, 0.12)
        place(out, y * amp, o) if False else None
        out[int(o * SR):int(o * SR) + n] += y * amp
    return out


def rustle(dur, amp=0.06):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return amp * noise(n, 1500, 9000) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * t) ** 2) * env(n, 0.4, 0.4)


def thud(amp=0.45):
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 9) + noise(n, 80, 900) * np.exp(-t * 20) * 0.5
    return amp * y / (np.abs(y).max() + 1e-9)


def creak(dur=1.5, amp=0.06):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 180 + 60 * np.sin(2 * np.pi * 0.8 * t)
    y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (np.sin(2 * np.pi * 13 * t) > -0.2)
    return amp * y * env(n, 0.2, 0.3)


def whoosh(dur=0.45, amp=0.1):
    n = int(dur * SR)
    x = noise(n, 300, 5000)
    return amp * x * np.sin(np.linspace(0, np.pi, n)) ** 2


def flap(amp=0.06):
    n = int(0.08 * SR)
    return amp * noise(n, 200, 2500) * np.hanning(n)


def chatter(amp=0.07):
    out = np.zeros(int(0.6 * SR))
    for k in range(4):
        n = int(0.08 * SR)
        t = np.arange(n) / SR
        f = rng.uniform(900, 1400) * (1 + 0.5 * t / 0.08)
        out[int(k * 0.13 * SR):int(k * 0.13 * SR) + n] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(n)
    return amp * out


SA = 261.63                                         # Yaman: S R G M# P D N
Y = {'S': 1, 'R': 9 / 8, 'G': 5 / 4, 'm': 45 / 32, 'P': 3 / 2, 'D': 5 / 3, 'N': 15 / 8, "S'": 2, 'n.': 15 / 16, 'D.': 5 / 6}


def phrase(buf, start, notes, amp=0.1, oct_=2):
    t = start
    for nm, d in notes:
        if nm != '-':
            place(buf, flute(SA * oct_ * Y[nm], d * 1.08, amp), t)
        t += d
    return t


drone = np.zeros(N)
drum = np.zeros(N)
amb = np.zeros(N)
fx = np.zeros(N)

# ---- beds: harmonium pad (Yaman chords), crickets at night, leaves
chords = [(SA, SA * 1.5), (SA * 15 / 16, SA * 5 / 4 * 15 / 16 * 1.2), (SA * 5 / 6, SA * 5 / 4), (SA, SA * 1.5)]
t = 0.0
k = 0
while t < DUR:
    place(drone, pad(chords[k % 4], 5.0, 0.05), t)
    t += 4.4
    k += 1
amb += crickets(N, 0.025)
for s in (0.2, 6.0, 24.0, 34.0):
    place(amb, rustle(4.5, 0.04), s)
place(amb, owl(0.1), B[1] + 3.3)
place(amb, owl(0.08), B[7] + 2.5)

# ---- hook: ghungroo shake + flute phrase, title bell
place(fx, ghungroo(0.16), 0.0)
place(fx, manjira(0.1), 0.02)
phrase(fx, 0.15, [('N', 0.3), ('R', 0.3), ('G', 0.5), ('m', 0.25), ('G', 0.25), ('R', 0.7)], 0.09)
place(fx, bell(784, 3.0, 0.16), TL.line('hook', 1)['start'])
place(fx, manjira(0.12), TL.line('hook', 1)['start'] + 0.02)

# ---- gate: temple bell at aarti, door creak + thud, then night
place(fx, bell(523, 4.5, 0.22), B[1] + 0.15)
place(fx, bell(523, 4.0, 0.16), B[1] + 1.1)
place(fx, creak(1.5, 0.05), B[1] + 2.2)
place(fx, thud(0.42), B[1] + 3.8)

# ---- Rang Mahal: soft bell-like taps as each offering appears, gentle pluck of flute
for sub, dt, f in (('पानी', 0, 1318), ('पानी', 0.55, 1175), ('पान और', 0, 1568), ('पान और', 0.6, 1397)):
    place(fx, bell(f, 1.2, 0.06), cap(sub) + dt)
phrase(fx, B[2] + 0.3, [('G', 0.6), ('m', 0.3), ('D', 0.6), ('N', 0.9)], 0.05)
# morning: bird chirps, a playful flute question
for k in range(5):
    place(amb, flute(2600 + 300 * (k % 2), 0.08, 0.03), B[3] + 0.4 + 0.35 * k)
phrase(fx, cap('और पान खाया'), [('P', 0.2), ('m', 0.2), ('G', 0.2), ('R', 0.5)], 0.07)

# ---- raas: dholak keherwa + ghungroo + manjira, flute melody
def keherwa(start, end, amp=0.4):
    pat = ['dha', 'ta', 'ta', 'dha', 'ta', 'dha', 'dha', 'ta']
    t, i = start, 0
    while t < end:
        place(drum, dholak(pat[i % 8], amp * (1.0 if i % 8 == 0 else 0.7)), t)
        if i % 2 == 0:
            place(fx, ghungroo(0.08), t + 0.01)
        if i % 4 == 0:
            place(fx, manjira(0.05, 0.8), t)
        t += 0.24
        i += 1


keherwa(B[4] - 0.1, B[6] - 0.3, 0.38)
phrase(fx, B[4] + 0.2, [('P', 0.3), ('D', 0.3), ('N', 0.3), ("S'", 0.6), ('N', 0.3), ('D', 0.3), ('P', 0.6),
                         ('m', 0.3), ('G', 0.3), ('R', 0.6), ('G', 0.9)], 0.07)
# tulsi -> gopis: shimmer + ghungroo burst
place(fx, manjira(0.14), cap('यही गोपियाँ'))
for k in range(6):
    place(fx, ghungroo(0.1), cap('यही गोपियाँ') + 0.12 * k)
# Haridas: soft tanpura-free pad swell + big bell at the appearance
place(fx, bell(392, 5.0, 0.2), cap('बाँके बिहारी') - 0.05)
place(fx, manjira(0.1), cap('बाँके बिहारी'))
phrase(fx, B[6] + 0.3, [('S', 0.5), ('R', 0.5), ('G', 0.5), ('m', 0.5)], 0.05)
# dusk: monkeys chatter, wing flaps, owl (above), crickets rise
for k in range(3):
    place(fx, chatter(0.06), B[7] + 0.3 + 0.7 * k)
for k in range(14):
    place(fx, flap(0.05), B[7] + 0.2 + 0.18 * k)

# ---- CTA: flute phrase resolving to Sa, ghungroo, button taps
phrase(fx, B[8] + 0.1, [('N', 0.3), ('R', 0.3), ('G', 0.3), ('R', 0.3), ('S', 1.2)], 0.08)
place(fx, ghungroo(0.12), B[8] + 0.05)
tc = TL.line('cta', 1)['start']
for dt, f in ((0.3, 1046), (0.5, 1175), (0.7, 1318)):
    place(fx, bell(f, 0.6, 0.06), tc + dt)
for b in B[1:-1]:
    place(fx, whoosh(amp=0.1), b - 0.25)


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

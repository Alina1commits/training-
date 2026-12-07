"""Remove breaths from the user's narration: every stretch that is not voice (quiet, unvoiced: inhales, exhales,
mouth noise) is faded to silence with short ramps; consonant onsets just before the voice are kept.
usage: breath_gate.py IN.wav OUT.wav"""
import sys

import numpy as np
import soundfile as sf


def gate_gain(a, sr, keep_db=-52.0, voiced_db=-60.0, pre=0.05, post=0.09, ramp=0.015):
    hop, win = int(sr * 0.01), int(sr * 0.04)
    n = max(1, (len(a) - win) // hop)
    keep = np.zeros(n, bool)
    lo, hi = int(sr / 400), int(sr / 70)
    for i in range(n):
        x = a[i * hop:i * hop + win] * np.hanning(win)
        r = 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
        ac = np.fft.irfft(np.abs(np.fft.rfft(x, 2 * win)) ** 2)[:win]
        v = ac[lo:hi].max() / (ac[0] + 1e-12)
        keep[i] = r > keep_db or (v > 0.6 and r > voiced_db)
    # drop isolated blips (< 50 ms) — clicks, lip smacks
    idx = np.flatnonzero(np.diff(np.r_[0, keep.astype(int), 0]))
    for s, e in zip(idx[::2], idx[1::2]):
        if e - s < 5:
            keep[s:e] = False
    # widen: a little before (consonant attack) and after (word tail)
    k2 = keep.copy()
    for i in np.flatnonzero(keep):
        k2[max(0, i - int(pre * 100)):i + int(post * 100) + 1] = True
    g = np.repeat(k2.astype(float), hop)
    g = np.r_[g, np.full(len(a) - len(g), g[-1] if len(g) else 1.0)][:len(a)]
    k = max(1, int(ramp * sr))
    g = np.convolve(g, np.ones(k) / k, mode='same')
    return g


def breath_duck(a, sr, duck_db=-28.0):
    """push airy, unvoiced, low-level sounds (breaths, lip noise) way down; keep sibilants (bright and loud: स श)"""
    hop, win = int(sr * 0.01), int(sr * 0.03)
    n = max(1, (len(a) - win) // hop)
    f = np.fft.rfftfreq(win, 1 / sr)
    lo, hi = int(sr / 400), int(sr / 70)
    br = np.zeros(n, bool)
    for i in range(n):
        x = a[i * hop:i * hop + win] * np.hanning(win)
        r = 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
        X = np.abs(np.fft.rfft(x))
        cen = (f * X).sum() / (X.sum() + 1e-9)
        ac = np.fft.irfft(np.abs(np.fft.rfft(x, 2 * win)) ** 2)[:win]
        v = ac[lo:hi].max() / (ac[0] + 1e-12)
        br[i] = v < 0.5 and r < -38 and cen < 6500 and r > -90
    # only runs of 60 ms or more count as breath
    idx = np.flatnonzero(np.diff(np.r_[0, br.astype(int), 0]))
    for s_, e_ in zip(idx[::2], idx[1::2]):
        if e_ - s_ < 6:
            br[s_:e_] = False
    g = np.where(br, 10 ** (duck_db / 20), 1.0)
    g = np.repeat(g, hop)
    g = np.r_[g, np.ones(len(a) - len(g))][:len(a)]
    k = int(0.012 * sr)
    return np.convolve(g, np.ones(k) / k, mode='same')


if __name__ == '__main__':
    a, sr = sf.read(sys.argv[1])
    g = gate_gain(a, sr)
    sf.write(sys.argv[2], a * g, sr)
    print('kept', round(float((g > 0.5).mean()), 3))

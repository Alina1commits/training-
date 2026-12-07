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


if __name__ == '__main__':
    a, sr = sf.read(sys.argv[1])
    g = gate_gain(a, sr)
    sf.write(sys.argv[2], a * g, sr)
    print('kept', round(float((g > 0.5).mean()), 3))

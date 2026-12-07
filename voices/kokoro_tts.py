"""Free, commercial-use Hindi TTS (Kokoro-82M, Apache 2.0) for the reel series.

The user chose: male -> hm_omega, female -> hf_beta. SPEED 1.2 keeps the pace tight.
Model files live in voices/kokoro/ (gitignored); see voices/.gitignore for where to download them.
"""
import os

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
KDIR = os.path.join(HERE, 'kokoro')
VOICES = {'male': 'hm_omega', 'female': 'hf_beta'}
SPEED = 1.2
_k = None


def _model():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        vb = os.path.join(KDIR, 'voices_hi.bin')
        if not os.path.exists(vb):
            v = {n: np.fromfile(os.path.join(KDIR, f'{n}.bin'), dtype=np.float32).reshape(-1, 1, 256)
                 for n in ('hf_alpha', 'hf_beta', 'hm_omega', 'hm_psi')}
            with open(vb, 'wb') as f:
                np.savez(f, **v)
        _k = Kokoro(os.path.join(KDIR, 'model_quantized.onnx'), vb)
    return _k


def synth(text, out_wav, gender='male', speed=SPEED):
    """Write text as a 24 kHz wav with a short tail of silence; return its duration in seconds."""
    a, sr = _model().create(text, voice=VOICES[gender], speed=speed, lang='hi')
    a = np.concatenate([a, np.zeros(int(0.05 * sr), np.float32)])
    sf.write(out_wav, a, sr)
    return len(a) / sr


# ---------------------------------------------------------------- emotion / intonation (user's rule, Dec 2026)
# Kokoro reads Hindi flat. Every line gets a MOOD that shapes pitch, pace and loudness with ffmpeg's rubberband
# filter (formant-preserved, so the voice keeps its character). Moods:
#   question  : rising pitch over the last word (a real question contour)
#   surprise  : brighter, higher (+2 st), a lift on the first words, slightly faster and louder
#   excite    : upbeat (+1.5 st), a little faster (CTA, big reveal)
#   mystery   : lower (-1.5 st), slower, softer, a slight fall at the end (fear, suspense, "मान्यता है…")
#   fear      : like mystery, plus a gentle pitch wobble
#   devotion  : calm, slightly slower, warm (prayers, the deity's name)
#   neutral   : unchanged
# auto_mood() picks one from the punctuation; scripts can override per line.
import subprocess  # noqa: E402

PAD = 0.6          # seconds of silence added before processing so nothing at the end gets cut
MOODS = {
    #            base_st  tempo  gain   start_lift(st, secs)  end(st, secs)
    'neutral':  (0.0,    1.00,  1.00, (0.0, 0.0),            (0.0, 0.0)),
    'question': (0.5,    1.00,  1.00, (0.0, 0.0),            (9.0, 0.6)),
    'surprise': (2.0,    1.04,  1.12, (2.5, 0.5),            (0.0, 0.0)),
    'excite':   (1.5,    1.05,  1.08, (1.0, 0.4),            (0.0, 0.0)),
    'mystery':  (-1.5,   0.93,  0.85, (0.0, 0.0),            (-1.5, 0.6)),
    'fear':     (-1.0,   0.95,  0.85, (0.0, 0.0),            (-1.0, 0.6)),
    'devotion': (-0.5,   0.95,  0.95, (0.0, 0.0),            (-0.5, 0.5)),
}


def auto_mood(text):
    t = text.strip()
    if t.endswith('?'):
        return 'question'
    if t.endswith('!'):
        return 'surprise'
    if t.endswith('…') or t.endswith('...'):
        return 'mystery'
    return 'neutral'


def _speech_bounds(a, sr, thr=0.02):
    w = max(1, int(0.02 * sr))
    e = np.convolve(np.abs(a), np.ones(w) / w, 'same')
    idx = np.nonzero(e > thr * e.max())[0]
    return (idx[0] / sr, (idx[-1] + 1) / sr) if len(idx) else (0.0, len(a) / sr)


def apply_mood(wav, mood):
    """Rewrite wav in place with the mood's pitch contour, tempo and gain. Never cuts the ending."""
    if mood not in MOODS or mood == 'neutral':
        return
    base, tempo, gain, (ls, lt), (es, et) = MOODS[mood]
    a, sr = sf.read(wav, dtype='float32')
    t0, t1 = _speech_bounds(a, sr)
    a = np.concatenate([a, np.zeros(int(PAD * sr), np.float32)])
    steps = 14
    cmds = []
    # times in the INPUT timeline (asendcmd runs before rubberband)
    grid = sorted(set([0.0] + [t0 + lt * k / steps for k in range(steps + 1)] +
                      [max(t0, t1 - et) + et * k / steps for k in range(steps + 1)]))
    for t in grid:
        st = base
        if lt > 0 and t < t0 + lt:
            u = max(0.0, (t - t0) / lt)
            st += ls * (1 - u)                                              # lift that settles back
        if et > 0 and t >= t1 - et:
            u = min(1.0, (t - (t1 - et)) / et)
            st += es * (u * u * (3 - 2 * u))                                # smooth rise / fall at the end
        cmds.append(f'{t:.3f} rubberband pitch {2 ** (st / 12):.4f}')
    if mood == 'fear':
        for k in range(int((t1 - t0) / 0.12)):
            t = t0 + 0.12 * k + 0.06
            cmds.append(f'{t:.3f} rubberband pitch {2 ** ((base + 0.5 * (1 if k % 2 else -1)) / 12):.4f}')
        cmds.sort(key=lambda c: float(c.split()[0]))
    cmdfile = wav + '.cmd'
    with open(cmdfile, 'w') as f:
        f.write(';\n'.join(cmds) + ';\n')
    src, tmp = wav + '.pad.wav', wav + '.m.wav'
    sf.write(src, a, sr)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-af',
                    f"asendcmd=f={cmdfile},rubberband=tempo={tempo}:pitch={2 ** (base / 12):.4f}:pitchq=quality:"
                    f"formant=preserved:transients=smooth,volume={gain}", '-ar', str(sr), tmp], check=True)
    b, _ = sf.read(tmp, dtype='float32')
    for f_ in (cmdfile, src, tmp):
        os.remove(f_)
    _, e1 = _speech_bounds(b, sr)
    n = min(len(b), int((e1 + 0.12) * sr))                                  # keep all speech + a short tail
    b = b[:n]
    fade = int(0.03 * sr)
    b[-fade:] *= np.linspace(1, 0, fade)
    peak = np.abs(b).max()
    if peak > 0.98:
        b *= 0.98 / peak
    sf.write(wav, b, sr)


def question_rise(wav):
    apply_mood(wav, 'question')


def synth_line(text, out_wav, gender='male', speed=SPEED, mood=None):
    """synth() + emotion: mood=None picks it from the punctuation (? question, ! surprise, … mystery).
    Use this for every line of every new reel. Returns the final duration in seconds."""
    synth(text, out_wav, gender, speed)
    apply_mood(out_wav, mood or auto_mood(text))
    return sf.info(out_wav).duration

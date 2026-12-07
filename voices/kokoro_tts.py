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


# ---------------------------------------------------------------- question intonation
# Kokoro reads Hindi questions flat, like statements (user's feedback, Dec 2026). For a line ending in "?" we lift
# the pitch over the last word with ffmpeg's rubberband filter (formant-preserving, length unchanged):
# flat until TAIL seconds before the end of speech, then a smooth rise of SEMIS semitones.
import subprocess  # noqa: E402

Q_TAIL = 0.6
Q_SEMIS = 9.0


def _speech_end(a, sr, thr=0.02):
    e = np.convolve(np.abs(a), np.ones(int(0.02 * sr)) / int(0.02 * sr), 'same')
    idx = np.nonzero(e > thr * e.max())[0]
    return (idx[-1] + 1) / sr if len(idx) else len(a) / sr


def question_rise(wav, tail=Q_TAIL, semis=Q_SEMIS):
    """Rewrite wav in place with a rising pitch on its last `tail` seconds of speech."""
    a, sr = sf.read(wav, dtype='float32')
    end = _speech_end(a, sr)
    t0 = max(0.0, end - tail)
    steps = 12
    cmds = ['0.0 rubberband pitch 1.0']
    for k in range(1, steps + 1):
        u = k / steps
        r = 2 ** (semis * (u * u * (3 - 2 * u)) / 12)          # smoothstep curve up to +semis
        cmds.append(f'{t0 + tail * (k - 1) / steps:.3f} rubberband pitch {r:.4f}')
    cmdfile = wav + '.cmd'
    open(cmdfile, 'w').write(';\n'.join(cmds) + ';\n')
    tmp = wav + '.q.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', wav, '-af',
                    f"asendcmd=f={cmdfile},rubberband=pitch=1.0:pitchq=quality:formant=preserved:transients=smooth",
                    '-ar', str(sr), tmp], check=True)
    b, _ = sf.read(tmp, dtype='float32')
    os.remove(tmp)
    os.remove(cmdfile)
    n = min(len(a), len(b))
    sf.write(wav, b[:n], sr)


def synth_line(text, out_wav, gender='male', speed=SPEED):
    """synth() plus question intonation when the line ends in '?'. Use this for every new reel."""
    d = synth(text, out_wav, gender, speed)
    if text.rstrip().endswith('?'):
        question_rise(out_wav)
    return d

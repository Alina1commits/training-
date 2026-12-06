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

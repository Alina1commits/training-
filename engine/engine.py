"""Timeline, narration, music and rendering for paper-cut story videos.

Everything runs offline with free tools: Piper (voice), numpy (music), Pillow (frames), FFmpeg (video).
"""
import math
import os
import re
import subprocess
import wave

import numpy as np
from PIL import Image

import paper as P

FPS = 30
SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
# Voice: Kokoro-82M (hexgrad/Kokoro-82M, Apache 2.0, commercial use allowed).
# Hindi voices: hf_alpha, hf_beta (female), hm_omega, hm_psi (male). Runs in its own Python 3.12 venv.
KOKORO_PY = os.environ.get("KOKORO_PY", "/home/user/kokoro-venv/bin/python")
VOICE = os.environ.get("VOICE", "hm_psi")

SHOT_LEN = 2.0  # seconds per camera shot inside a scene (user: new frame every 2 s)

# ---------------------------------------------------------------- animation helpers

def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def kf(t, keys, e=smooth):
    """Interpolate keyframes [(time, value), ...]; values may be numbers or tuples."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = e((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
            if isinstance(v0, tuple):
                return tuple(a + (b - a) * u for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * u
    return keys[-1][1]


class Item:
    def __init__(self, spr, x=0, y=0, scale=1.0, rot=0.0, alpha=1.0, anchor=(0.5, 1.0), track=None,
                 wobble=0.0, bob=0.0, bob_speed=6.0, phase=0.0):
        self.spr, self.anchor, self.track = spr, anchor, track
        self.base = dict(x=x, y=y, scale=scale, rot=rot, alpha=alpha)
        self.wobble, self.bob, self.bob_speed, self.phase = wobble, bob, bob_speed, phase
        self._cache = {}

    def state(self, t):
        s = dict(self.base)
        if self.track:
            s.update(self.track(t))
        if self.wobble:
            s["rot"] += self.wobble * math.sin(t * 1.7 + self.phase)
        if self.bob:
            s["y"] -= abs(math.sin(t * self.bob_speed + self.phase)) * self.bob * s.get("moving", 1)
        return s


def paste(canvas, img, x, y):
    W, H = canvas.size
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + img.width), min(H, y + img.height)
    if x1 <= x0 or y1 <= y0:
        return
    canvas.alpha_composite(img.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))


def draw_item(canvas, it, t):
    s = it.state(t)
    a = s["alpha"]
    if a <= 0.01 or s["scale"] <= 0.01:
        return
    spr = it.spr
    img = spr.img
    ax = spr.pad + spr.w * it.anchor[0]
    ay = spr.pad + spr.h * it.anchor[1]
    sc = s["scale"]
    if abs(sc - 1) > 1e-3:
        key = round(sc, 3)
        if key not in it._cache:
            if len(it._cache) > 400:
                it._cache.clear()
            it._cache[key] = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.BILINEAR)
        img = it._cache[key]
        ax, ay = ax * sc, ay * sc
    rot = s["rot"]
    if abs(rot) > 0.05:
        cx, cy = img.width / 2, img.height / 2
        r = img.rotate(rot, resample=Image.BICUBIC, expand=True)
        th = math.radians(rot)
        dx, dy = ax - cx, ay - cy
        ndx = dx * math.cos(th) + dy * math.sin(th)
        ndy = -dx * math.sin(th) + dy * math.cos(th)
        ax, ay, img = r.width / 2 + ndx, r.height / 2 + ndy, r
    if a < 0.999:
        img = img.copy()
        img.putalpha(img.getchannel("A").point(lambda v: int(v * a)))
    paste(canvas, img, int(round(s["x"] - ax)), int(round(s["y"] - ay)))


class Scene:
    def __init__(self, dur, bg, items, camera=None, captions=True, fade_in=0.4, caption_y=None):
        self.dur, self.bg, self.items, self.camera = dur, bg, items, camera
        self.caption_y = caption_y
        self.sfx = []
        self.captions, self.fade_in = captions, fade_in
        self.start = 0.0
        self.shots = bool(captions)  # cut to a new framing every ~SHOT_LEN s (title and end cards stay full frame)
        self._shot = {}

    # ------------------------------------------------ automatic shot changes (wide / close-up / medium)
    def _boxes(self, t, W, H):
        out = []
        for it in self.items:
            st = it.state(t)
            sc = st["scale"]
            if st["alpha"] < 0.3 or sc < 0.02:
                continue
            w, h = it.spr.w * sc, it.spr.h * sc
            x0, y0 = st["x"] - w * it.anchor[0], st["y"] - h * it.anchor[1]
            x1, y1 = x0 + w, y0 + h
            x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
            area = (x1 - x0) * (y1 - y0)
            is_t = getattr(it.spr, "is_text", False)
            if x1 <= x0 or y1 <= y0 or area > 0.4 * W * H or area < 0.004 * W * H:
                continue  # off screen, background, or tiny decoration
            if is_t and area < 0.06 * W * H:
                continue  # small labels may be cropped for a moment
            if not is_t and (x1 - x0) > 0.7 * W:
                continue  # wide backdrops (city, ground strips)
            if not is_t and y1 < 0.42 * H:
                continue  # sun, moon, clouds: not a subject
            out.append(((x0, y0, x1, y1), is_t))
        return out

    def shot(self, t, W, H):
        n_shots = max(1, round(self.dur / SHOT_LEN))
        L = self.dur / n_shots
        n = min(int(t / L), n_shots - 1)
        if n == 0:
            return None
        if n not in self._shot:
            a, b = n * L, (n + 1) * L
            subj, text = {}, False
            for tt in (a + 0.05, (a + b) / 2, b - 0.05):
                for k, (bx, is_t) in enumerate(self._boxes(tt, W, H)):
                    text |= is_t
                    o = subj.get(k)
                    subj[k] = bx if o is None else (min(o[0], bx[0]), min(o[1], bx[1]), max(o[2], bx[2]), max(o[3], bx[3]))
            boxes = sorted(subj.values(), key=lambda q: -(q[2] - q[0]) * (q[3] - q[1]))
            seed = (n + int(self.dur * 7)) % 3
            if not boxes:
                plan = (1.18, W / 2 + (W * 0.06 if n % 2 else -W * 0.06), H / 2, None)
            else:
                if n % 2 == 1:
                    big = [b for b in boxes if (b[2] - b[0]) * (b[3] - b[1]) >= 0.3 * (boxes[0][2] - boxes[0][0]) * (boxes[0][3] - boxes[0][1])]
                    q = big[(n // 2 + seed) % min(3, len(big))]   # close-up on one main subject
                    lo, hi, m = 1.25, 1.42, 1.6
                else:
                    q = (min(b[0] for b in boxes), min(b[1] for b in boxes),
                         max(b[2] for b in boxes), max(b[3] for b in boxes))  # medium: everything important
                    lo, hi, m = 1.12, 1.3, 1.2
                bw = max((q[2] - q[0]) * m, (q[3] - q[1]) * m * W / H, 1)
                z = min(hi, max(lo, W / bw))
                cw, ch = W / z, H / z
                cx, cy = (q[0] + q[2]) / 2, (q[1] + q[3]) / 2
                if n % 2 == 0:  # medium: off-centre so it reads as a new angle
                    cx += (W * 0.07) * (1 if (n // 2) % 2 else -1)
                # keep the whole subject inside the crop where it fits
                if q[2] - q[0] <= cw:
                    cx = min(max(cx, q[2] - cw / 2), q[0] + cw / 2)
                if q[3] - q[1] <= ch:
                    cy = min(max(cy, q[3] - ch / 2), q[1] + ch / 2)
                plan = (z, cx, cy, q)
            self._shot[n] = (plan, a, b)
        (z, cx, cy, q), a, b = self._shot[n]
        u = (t - a) / max(b - a, 1e-3)
        return z * (1 + 0.03 * u), cx, cy, q

    def subject_union(self, W, H):
        if getattr(self, "_su", 0) != 0:
            return self._su
        box = None
        n = max(2, int(self.dur / 0.5))
        for i in range(n + 1):
            for b, _ in self._boxes(self.dur * i / n, W, H):
                box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
        self._su = box
        return box

    def text_union(self, W, H):
        """Box around every title, name and label that is ever visible in this scene."""
        if getattr(self, "_tu", 0) != 0:
            return self._tu
        box = None
        n = max(2, int(self.dur / 0.25))
        for i in range(n + 1):
            t = self.dur * i / n
            for it in self.items:
                if not getattr(it.spr, "is_text", False):
                    continue
                st = it.state(t)
                if st["alpha"] < 0.3 or st["scale"] < 0.05:
                    continue
                sc = max(st["scale"], 1.0)
                w, h = it.spr.w * sc, it.spr.h * sc
                x0, y0 = st["x"] - w * it.anchor[0], st["y"] - h * it.anchor[1]
                b = (max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h))
                if b[2] <= b[0] or b[3] <= b[1]:
                    continue
                box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
        self._tu = box
        return box

    def keep_text(self, z, cx, cy, W, H, m=16, subject=None):
        """Never crop a title, name or label, or the shot's main subject: zoom out / pan so they stay fully in frame."""
        tu = self.text_union(W, H)
        for b in (subject,):
            if b is not None:
                tu = b if tu is None else (min(tu[0], b[0]), min(tu[1], b[1]), max(tu[2], b[2]), max(tu[3], b[3]))
        if tu is None:
            return z, cx, cy
        x0, y0, x1, y1 = max(0, tu[0] - m), max(0, tu[1] - m), min(W, tu[2] + m), min(H, tu[3] + m)
        z = max(1.0, min(z, W / max(x1 - x0, 1), H / max(y1 - y0, 1)))
        cw, ch = W / z, H / z
        cx = min(max(cx, x1 - cw / 2), x0 + cw / 2)
        cy = min(max(cy, y1 - ch / 2), y0 + ch / 2)
        return z, cx, cy

    def render(self, t, W, H):
        c = self.bg.copy()
        for it in self.items:
            draw_item(c, it, t)
        z, cx, cy = self.camera(t) if self.camera else (1.0, W / 2, H / 2)
        sh = self.shot(t, W, H) if self.shots else None
        if sh:
            z, cx, cy, subj = sh
        else:
            subj = self.subject_union(W, H) if (z != 1.0 and self.shots) else None
        z, cx, cy = self.keep_text(z, cx, cy, W, H, subject=subj)
        if z != 1.0 or cx != W / 2 or cy != H / 2:
            bw, bh = W / z, H / z
            x0 = min(max(0, cx - bw / 2), W - bw)
            y0 = min(max(0, cy - bh / 2), H - bh)
            c = c.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh))
        return c


# ---------------------------------------------------------------- narration

def read_wav(path):
    with wave.open(path) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x, sr


def write_wav(path, x, sr=SR):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = x[:, None]
    with wave.open(path, "w") as w:
        w.setnchannels(x.shape[1])
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def trim_silence(x, thr=0.01):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    return x[max(0, idx[0] - 200): idx[-1] + 2000]


def narrate(lines, workdir, voice=None, speed=1.05, lead=0.4, tail=1.4, gap=0.3, lang="h"):
    """lines: list of strings. '...' inside a line becomes a dramatic pause.
    Returns (audio @SR, segments) where segments[i] = dict(text, start, end, chunks=[(text,start,end)])."""
    import json
    voice = voice or VOICE
    os.makedirs(workdir, exist_ok=True)
    pieces = [[p.strip() for p in line.split("...") if p.strip()] for line in lines]
    items = [[pc, os.path.join(workdir, f"l{i:02d}_{j}.wav")] for i, ps in enumerate(pieces) for j, pc in enumerate(ps)]
    jf = os.path.join(workdir, "tts_jobs.json")
    json.dump(dict(voice=voice, speed=speed, lang=lang, items=items), open(jf, "w"), ensure_ascii=False)
    subprocess.run([KOKORO_PY, os.path.join(HERE, "kokoro_tts.py"), jf], check=True, capture_output=True)
    t = lead
    audio = [np.zeros(int(lead * SR), np.float32)]
    segs = []
    for i, line in enumerate(lines):
        seg = dict(text=line, start=t, chunks=[])
        for j, piece in enumerate(pieces[i]):
            x, sr = read_wav(os.path.join(workdir, f"l{i:02d}_{j}.wav"))
            x = trim_silence(x)
            x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x).astype(np.float32)
            d = len(x) / SR
            # caption chunks: split on commas / sentence marks, timed by character share
            sub = [s.strip() for s in re.split(r"(?<=[,।?!])\s+", piece) if s.strip()]
            total = sum(len(s.replace(" ", "")) for s in sub)
            ct = t
            for s in sub:
                cd = d * len(s.replace(" ", "")) / total
                seg["chunks"].append((s, ct, ct + cd))
                ct += cd
            audio.append(x)
            t += d
            pause = 0.55 if j < len(pieces[i]) - 1 else gap
            audio.append(np.zeros(int(pause * SR), np.float32))
            t += pause
        seg["end"] = t
        segs.append(seg)
    audio.append(np.zeros(int(tail * SR), np.float32))
    return np.concatenate(audio), segs


# ---------------------------------------------------------------- music & sfx (synthesised, copyright-free)

def _env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def pluck(f, dur=6.0, bright=1.0, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n, np.float32)
    for k in range(1, 26):
        fk = f * k * (1 + 0.0004 * k * k)
        if fk > 9000:
            break
        amp = (1 / k ** 0.9) * bright ** (k / 8)
        bloom = 1 - np.exp(-t * (1.2 + 0.25 * k)) if k > 4 else 1
        dec = np.exp(-t / (2.8 / (1 + 0.06 * k)))
        out += (amp * bloom * dec * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28))).astype(np.float32)
    out *= np.minimum(1, t / 0.004)
    return out / 4


def tanpura(dur, sa=138.6, seed=1):
    n = int(dur * SR)
    out = np.zeros(n + SR * 7, np.float32)
    seq = [(0.75, 1.6), (1.0, 1.1), (1.0, 1.1), (0.5, 1.7)]
    t, i = 0.0, 0
    while t < dur:
        ratio, step = seq[i % 4]
        p = pluck(sa * ratio, 6.5, 0.9, seed + i)
        s = int(t * SR)
        out[s:s + len(p)] += p * (0.9 if ratio != 0.5 else 1.1)
        t += step
        i += 1
    tt = np.arange(len(out)) / SR
    pad = 0.05 * np.sin(2 * np.pi * sa / 2 * tt) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.1 * tt))
    return (out + pad)[:n]


def bell(f=560, dur=5.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for r, d, a in [(1, 3.5, 1), (2.0, 2.4, 0.5), (2.76, 2.0, 0.6), (5.4, 1.1, 0.3), (8.93, 0.6, 0.2)]:
        out += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d) * (1 + 0.1 * np.sin(2 * np.pi * 3 * t))
    return (out * np.minimum(1, t / 0.002) / 2.2).astype(np.float32)


def boom(dur=2.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 30 + 60 * np.exp(-t * 3)
    ph = 2 * np.pi * np.cumsum(f) / SR
    noise = np.convolve(np.random.default_rng(3).normal(0, 1, n), np.ones(60) / 60, "same")
    return ((np.sin(ph) + 0.3 * noise) * np.exp(-t / 0.7) * np.minimum(1, t / 0.01) * 0.9).astype(np.float32)


def whoosh(dur=0.9, seed=4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.random.default_rng(seed).normal(0, 1, n)
    k = np.convolve(x, np.ones(24) / 24, "same") - np.convolve(x, np.ones(240) / 240, "same")
    env = np.sin(np.pi * t / dur) ** 2
    return (k * env * 0.6).astype(np.float32)


def shimmer(dur=2.5, seed=5):
    rng = np.random.default_rng(seed)
    out = np.zeros(int(dur * SR) + SR, np.float32)
    for i in range(16):
        f = rng.choice([1046, 1318, 1568, 1760, 2093])
        b = bell(f, 1.2) * 0.25
        s = int(rng.uniform(0, dur * 0.8) * SR)
        out[s:s + len(b)] += b
    return out


SFX = {"bell": lambda: bell(560), "bell_hi": lambda: bell(880, 3.0) * 0.6, "boom": boom, "whoosh": whoosh,
       "shimmer": shimmer}


def build_audio(voice, events, workdir, music_gain=0.06, sfx_scale=1.0):
    """voice: mono float @SR. events: list of (time, sfx_name, gain)."""
    raw = os.path.join(workdir, "voice_raw.wav")
    fx = os.path.join(workdir, "voice_fx.wav")
    write_wav(raw, voice / max(1e-6, np.abs(voice).max()) * 0.9)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
                    "highpass=f=70,aecho=0.8:0.5:40|70:0.15|0.08,bass=g=2.5:f=150,acompressor=threshold=-18dB:ratio=3:attack=5:release=120",
                    "-ar", str(SR), "-ac", "1", fx], check=True)
    v, _ = read_wav(fx)
    n = max(len(voice), len(v))
    v = np.pad(v, (0, n - len(v)))
    dur = n / SR
    music = tanpura(dur)
    music = np.pad(music, (0, max(0, n - len(music))))[:n]
    music /= np.abs(music).max() + 1e-6
    # duck music under the voice
    env = np.convolve(np.abs(v), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    env = np.clip(env / (env.max() + 1e-6) * 3, 0, 1)
    music *= 1 - 0.6 * env
    fade = np.minimum(1, np.arange(n) / (1.5 * SR)) * np.minimum(1, (n - np.arange(n)) / (2.0 * SR))
    mix = v * 0.95 + music * music_gain * fade
    for t, name, g in events:
        s = SFX[name]()
        i = int(t * SR)
        if i >= n:
            continue
        e = min(n, i + len(s))
        mix[i:e] += s[: e - i] * g * sfx_scale * (0.3 if name.startswith('bell') else 1.0)
    mix /= max(1.0, np.abs(mix).max() / 0.95)
    out = os.path.join(workdir, "mix.wav")
    write_wav(out, mix)
    return out, dur


# ---------------------------------------------------------------- render

SATURATION, BRIGHTNESS, CONTRAST = 1.22, 1.06, 1.06  # house look: vibrant, bright, warm (user asked: less dull)


def grade(img):
    """Colour grade for every scene (captions are drawn after it): more saturation, a little brighter."""
    a = np.asarray(img.convert("RGB"), np.float32)
    y = a @ np.array([0.299, 0.587, 0.114], np.float32)
    a = y[..., None] + (a - y[..., None]) * SATURATION
    a = (a - 128) * CONTRAST + 128
    a = a * BRIGHTNESS
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert(img.mode)


class Film:
    def __init__(self, W, H, scenes, captions=None, caption_y=None, caption_size=64):
        self.W, self.H, self.scenes = W, H, scenes
        t = 0.0
        for s in scenes:
            s.start = t
            t += s.dur
        self.dur = t
        self.captions = captions or []
        self.caption_y = caption_y or int(H * 0.64)
        self.caption_size = caption_size
        self._cap = {}
        y = np.linspace(-1, 1, H)[:, None]
        x = np.linspace(-1, 1, W)[None, :]
        self.vig = (1 - 0.32 * np.clip((x ** 2 + y ** 2) / 1.6, 0, 1) ** 1.4).astype(np.float32)[..., None]

    def scene_at(self, t):
        for i, s in enumerate(self.scenes):
            if t < s.start + s.dur or i == len(self.scenes) - 1:
                return i
        return len(self.scenes) - 1

    def caption_spr(self, text):
        if text not in self._cap:
            self._cap[text] = P.text_card(text, size=self.caption_size, kind="sans", ink=(70, 15, 10),
                                          paper=(250, 240, 214), maxw=int(self.W * 0.78), padx=34, pady=18,
                                          border=(214, 130, 40), seed=hash(text) % 1000)
        return self._cap[text]

    def frame(self, i):
        t = i / FPS
        k = self.scene_at(t)
        s = self.scenes[k]
        img = s.render(t - s.start, self.W, self.H)
        if k + 1 < len(self.scenes):
            n = self.scenes[k + 1]
            X = n.fade_in
            if X > 0 and t > n.start - X:
                img2 = n.render(t - n.start, self.W, self.H)
                img = Image.blend(img, img2, smooth((t - (n.start - X)) / X))
        img = grade(img)
        cur = self.scenes[self.scene_at(t)]
        if cur.captions:
            for text, a, b in self.captions:
                if a <= t < b:
                    sp = self.caption_spr(text)
                    pop = smooth((t - a) / 0.12)
                    it = Item(sp, x=self.W / 2, y=cur.caption_y or self.caption_y, anchor=(0.5, 0.5), scale=0.92 + 0.08 * pop,
                              alpha=min(1, pop * 1.5))
                    draw_item(img, it, 0)
                    break
        arr = np.asarray(img.convert("RGB"), np.float32) * self.vig
        return arr.clip(0, 255).astype(np.uint8)

    def _render_range(self, args):
        a, b, path = args
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                              "-s", f"{self.W}x{self.H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                              "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
        for i in range(a, b):
            p.stdin.write(self.frame(i).tobytes())
        p.stdin.close()
        p.wait()
        return path

    def render(self, audio, out, workdir, procs=4, preview=None):
        global _FILM
        _FILM = self
        n = int(math.ceil(self.dur * FPS))
        if preview is not None:
            n = min(n, int(preview * FPS))
        step = int(math.ceil(n / procs))
        jobs = [(i, min(n, i + step), os.path.join(workdir, f"seg{j}.mp4")) for j, i in enumerate(range(0, n, step))]
        import multiprocessing as mp
        with mp.get_context("fork").Pool(procs) as pool:
            paths = pool.map(_render_job, jobs)
        lst = os.path.join(workdir, "segs.txt")
        with open(lst, "w") as f:
            for p in paths:
                f.write(f"file '{os.path.abspath(p)}'\n")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", audio,
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-shortest", "-movflags", "+faststart", out],
                       check=True)
        return out


_FILM = None


def _render_job(args):
    return _FILM._render_range(args)


# ---------------------------------------------------------------- watermark & final mux

def watermark_png(path, W, H, text="सनातन धर्म कथाएँ", opacity=0.6):
    """Small '© channel' mark for the top-left corner, white with a soft shadow."""
    from PIL import ImageDraw, ImageFilter, ImageFont
    size = int(min(W, H) * 0.036)
    f_hi = P.font("sans", size)
    f_c = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(size * 0.95))
    cw = f_c.getlength("© ")
    tw = int(cw + f_hi.getlength(text)) + 40
    th = int(size * 2.0)
    layer = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y_hi = 4
    asc_c = f_c.getbbox("©")[3]
    asc_hi = f_hi.getbbox("स")[3]
    d.text((10, y_hi + asc_hi - asc_c), "©", font=f_c, fill=(255, 255, 255, 255))
    d.text((10 + cw, y_hi), text, font=f_hi, fill=(255, 255, 255, 255))
    shadow = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    shadow.putalpha(layer.getchannel("A").filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * 0.8)))
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.alpha_composite(shadow, (2, 3))
    out.alpha_composite(layer)
    out.putalpha(out.getchannel("A").point(lambda v: int(v * opacity)))
    out.save(path)
    return path


def finish(segs_txt, audio, out, W, H, workdir):
    """Join rendered segments, add the top-left watermark and the final sound."""
    wm = watermark_png(os.path.join(workdir, "watermark.png"), W, H)
    m = int(min(W, H) * 0.035)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", segs_txt, "-i", wm, "-i", audio,
                    "-filter_complex", f"[0:v][1:v]overlay={m}:{m},format=yuv420p[v]", "-map", "[v]", "-map", "2:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-shortest", "-movflags", "+faststart", out], check=True)
    return out

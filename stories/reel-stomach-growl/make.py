"""Reel: पेट गुड़गुड़ क्यों करता है? (9:16, paper-cut + flat 2D mix, Kokoro hm_psi, free and offline)

python3 make.py --stills   # contact sheet of frames, no video
python3 make.py            # out/reel.mp4 (watermark, -14 LUFS)
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
sys.path.insert(0, HERE)

import engine as E  # noqa: E402
import organ as O  # noqa: E402
import paper as P  # noqa: E402
from engine import FPS, SR, Film, Item, Scene, build_audio, finish, kf, narrate, smooth  # noqa: E402
from lines import LINES  # noqa: E402

W, H = 1080, 1920
WORK = os.path.join(HERE, "work")
OUT = os.path.join(HERE, "out")
SFX_SCALE = 0.05  # project rule: effects very quiet under the narration

WATER_S, WATER_O = float(os.environ.get('WS', 0.6)), float(os.environ.get('WO', 0.75))
GROUPS = [[0], [1], [2], [3], [4], [5], [6], [7], [8], [9], [10]]


# ---------------------------------------------------------------- music & sfx, synthesised here (copyright-free)

def playful_music(dur, seed=2):
    """Light plucked loop (pentatonic, 100 bpm) instead of the tanpura: a science reel, not a katha."""
    n = int(dur * SR)
    out = np.zeros(n + SR * 7, np.float32)
    root = 196.0
    scale = [0, 2, 4, 7, 9, 12]
    pat = [0, 2, 4, 2, 5, 4, 2, 1, 0, 2, 3, 2, 4, 3, 1, 0]
    beat = 60 / 100 / 2
    t, i = 0.0, 0
    cache = {}
    while t < dur:
        st = scale[pat[i % 16]]
        f = root * 2 ** (st / 12)
        if st not in cache:
            cache[st] = E.pluck(f, 2.0, 1.4, seed + st)
        p = cache[st] * (1.0 if i % 4 == 0 else 0.7)
        s = int(t * SR)
        out[s:s + len(p)] += p
        if i % 8 == 0:
            b = E.pluck(root / 2, 2.5, 0.8, seed)
            out[s:s + len(b)] += b * 0.9
        t += beat
        i += 1
    return out[:n]


def growl(dur=1.4, seed=9):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for k in range(5):
        f0 = rng.uniform(70, 160)
        fm = f0 * (1 + 0.25 * np.sin(2 * np.pi * rng.uniform(2, 5) * t + k))
        ph = 2 * np.pi * np.cumsum(fm) / SR
        am = 0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(6, 14) * t + rng.uniform(0, 6)) ** 2
        out += np.sin(ph) * am * rng.uniform(0.5, 1)
    noise = np.convolve(rng.normal(0, 1, n), np.ones(30) / 30, "same")
    out = out / 3 + noise * 0.6
    env = np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.4)
    return (out * env * 0.8).astype(np.float32)


def pop(dur=0.18):
    t = np.arange(int(dur * SR)) / SR
    f = 900 * np.exp(-t * 18) + 200
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.05) * 0.6).astype(np.float32)


E.tanpura = lambda dur, **k: playful_music(dur)
E.SFX.update(growl=growl, growl2=lambda: growl(1.1, 13), pop=pop)


# ---------------------------------------------------------------- helpers

class AnimItem(Item):
    """An Item whose paper sprite changes with time (pre-rendered poses)."""

    def __init__(self, frames, pick, **kw):
        self.frames, self.pick, self._t, self._caches = frames, pick, 0.0, {}
        super().__init__(frames[0], **kw)

    @property
    def spr(self):
        return self.frames[self.pick(self._t)]

    @spr.setter
    def spr(self, v):
        pass

    @property
    def _cache(self):
        return self._caches.setdefault(self.pick(self._t), {})

    @_cache.setter
    def _cache(self, v):
        pass

    def state(self, t):
        self._t = t
        return super().state(t)


def place(bg, spr, x, y, anchor=(0, 0)):
    E.paste(bg, spr.img, int(x - spr.pad - spr.w * anchor[0]), int(y - spr.pad - spr.h * anchor[1]))
    return bg


_frames = {}


def poses(key, n, fn):
    if key not in _frames:
        _frames[key] = [fn(k / n) for k in range(n)]
    return _frames[key]


def wave_frames(key, n=14, depth=0.42, width=0.06, face="happy", lo=0.3, hi=0.98, **kw):
    return poses(key, n, lambda u: O.stomach([(lo + (hi - lo) * u, depth, width)], face, **kw))


def looper(n, period, t0=0.0):
    return lambda t: int(((t - t0) % period) / period * n) % n


def to_screen(px, py, X, Y, k):
    return X + (px - O.SW / 2) * k, Y + (py - O.SH / 2) * k


def inside(s, off, X, Y, k, sq=None):
    """Screen point inside the stomach at arc s, sideways offset off (-1..1 of the radius)."""
    x, y = O.point_at(s)
    x2, y2 = O.point_at(min(1, s + 0.005))
    a = math.atan2(y2 - y, x2 - x) + math.pi / 2
    r = O.radius_at(s, sq) * 0.6 * off
    return to_screen(x + math.cos(a) * r, y + math.sin(a) * r, X, Y, k)


def inner_bg(seed=0, top=(120, 30, 50), bottom=(200, 80, 80)):
    bg = P.sky(W, H, top, bottom, seed=seed)
    rng = np.random.default_rng(seed)
    for _ in range(9):  # soft flat blobs: "inside the body"
        r = int(rng.uniform(80, 220))
        place(bg, O.flat(2 * r, 2 * r, lambda d, m, s, r=r: d.ellipse((m(0), m(0), m(2 * r), m(2 * r)), fill=(255, 200, 200, 26))),
              rng.uniform(0, W), rng.uniform(0, H), (0.5, 0.5))
    return bg


def pop_in(t0, dur=0.3, over=1.12):
    return lambda t: dict(scale=kf(t, [(t0, 0.0), (t0 + dur * 0.7, over), (t0 + dur, 1.0)]), alpha=kf(t, [(t0, 0), (t0 + 0.08, 1)]))


def chunk_time(segs, text):
    for s in segs:
        for c, a, b in s["chunks"]:
            if text in c:
                return a
    raise KeyError(text)


# ---------------------------------------------------------------- scenes

def build_scenes(segs, total):
    starts = [segs[g[0]]["start"] for g in GROUPS]
    starts[0] = 0.0
    ends = starts[1:] + [total]
    D = [b - a for a, b in zip(starts, ends)]
    loc = lambda g, abs_t: abs_t - starts[g]  # noqa: E731
    scenes, sfx = [], []
    X, Y, K = 540, 880, 1.25

    # ---- 0 hook: the stomach jiggles and growls, question big on screen at once
    g = 0
    fr = wave_frames("hook", 10, depth=0.5, width=0.07, face="wow", lo=0.35, hi=0.9)
    bg = P.sky(W, H, (255, 196, 120), (250, 236, 206), seed=11)
    q = O.bang("पेट गुड़गुड़\nक्यों करता है?".split("\n")[0], 120, fill=(255, 255, 255), stroke=(150, 40, 40))
    q2 = O.bang("क्यों करता है?", 120, fill=(255, 230, 90), stroke=(150, 40, 40))
    gud = O.bang("गुड़!", 110)
    rg = O.ring(230, (200, 70, 60), 12)
    items = [
        Item(rg, anchor=(0.5, 0.5), track=lambda t: dict(x=X, y=1060, scale=0.7 + ((t * 1.6) % 1) * 0.9, alpha=1 - ((t * 1.6) % 1))),
        AnimItem(fr, looper(10, 0.55), anchor=(0.5, 0.5), x=X, y=1060, scale=1.1,
                 track=lambda t: dict(x=X + 8 * math.sin(t * 40), rot=3 * math.sin(t * 23))),
        Item(q, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=300, **pop_in(-0.3, 0.3)(t))),
        Item(q2, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=470, **pop_in(-0.3, 0.3)(t))),
        Item(gud, anchor=(0.5, 0.5), track=lambda t: dict(x=850, y=760, rot=-12, **pop_in(0.9, 0.25)(t))),
        Item(gud, anchor=(0.5, 0.5), track=lambda t: dict(x=230, y=1460, rot=10, scale=0.8 * pop_in(1.7, 0.25)(t)["scale"], alpha=pop_in(1.7)(t)["alpha"])),
    ]
    s = Scene(D[g], bg, items, captions=False, fade_in=0.0)
    s.camera = lambda t: (1.0, W / 2, H / 2) if t < 1.6 else (1.18, W / 2, H * 0.47)
    scenes.append(s)
    sfx += [(0.05, "growl2", 0.9), (0.9, "pop", 0.6), (1.7, "pop", 0.5)]

    # ---- 1 classroom: silence, then the growl and everyone turns
    g = 1
    tg = loc(g, chunk_time(segs, "गुड़-गुड़!"))
    bg = P.sky(W, H, (214, 222, 196), (236, 226, 196), seed=21)
    board = P.build(860, 400, [P.cut(P.rect(0, 0, 860, 400), (150, 100, 60)), P.cut(P.rect(22, 22, 838, 378), (44, 78, 62))], seed=22)
    place(bg, board, 110, 220)
    f = P.font("sans", 64)
    from PIL import ImageDraw
    ImageDraw.Draw(bg).text((200, 320), "पाठ 5 : पाचन तंत्र", font=f, fill=(236, 240, 230))
    ImageDraw.Draw(bg).text((200, 430), "पेट, आंत, पाचन", font=P.font("sans", 52), fill=(200, 214, 200))
    place(bg, P.build(W + 40, 500, [P.cut(P.rect(0, 0, W + 40, 500), (176, 132, 92))], seed=23), -20, 1520)
    calm_l, look_l = O.student((120, 160, 220), seed=1), O.student((120, 160, 220), look=1, mood="shock", seed=1)
    calm_r, look_r = O.student((236, 200, 120), (70, 40, 30), seed=2), O.student((236, 200, 120), (70, 40, 30), look=-1, mood="shock", seed=2)
    hero_calm = O.student((250, 250, 246), tie=(190, 50, 50), seed=3)
    hero_red = O.student((250, 250, 246), tie=(190, 50, 50), mood="squint", seed=3)
    dk = O.desk(seed=4)
    sw = lambda a, b: (lambda t: 0 if t < tg + 0.35 else 1)  # noqa: E731
    gud2 = O.bang("गुड़-गुड़!", 96)
    rg2 = O.ring(180, (255, 255, 255), 10)
    items = [
        AnimItem([calm_l, look_l], sw(0, 1), x=250, y=1080, scale=0.75),
        Item(dk, x=250, y=1200, scale=0.75),
        AnimItem([calm_r, look_r], sw(0, 1), x=830, y=1080, scale=0.75),
        Item(dk, x=830, y=1200, scale=0.75),
        AnimItem([hero_calm, hero_red], sw(0, 1), x=540, y=1420, scale=1.2,
                 track=lambda t: dict(x=540 + (6 * math.sin(t * 50) if tg < t < tg + 0.8 else 0))),
        Item(dk, x=540, y=1580, scale=1.1),
        Item(rg2, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=1300, scale=0.5 + max(0, (t - tg)) * 1.2 % 1.2,
                                                         alpha=0 if t < tg else max(0, 1 - ((t - tg) * 1.2 % 1.2)))),
        Item(gud2, anchor=(0.5, 0.5), track=lambda t: dict(x=680, y=1060, rot=-8 + 3 * math.sin(t * 30), **pop_in(tg, 0.3)(t))),
    ]
    s = Scene(D[g], bg, items)
    s.shots = False
    s.camera = lambda t: (1.0, W / 2, H / 2) if t < min(2.0, tg - 0.1) else ((1.15, 540, 1100) if t < tg - 0.05 else (1.3, 560, 1200))
    scenes.append(s)
    sfx += [(starts[g] + tg - 0.05, "growl", 1.0)]

    # ---- 2 x-ray: the stomach is a muscle bag inside the body
    g = 2
    bg = P.sky(W, H, (10, 24, 54), (22, 50, 90), seed=31)
    from PIL import ImageDraw as ID
    d = ID.Draw(bg)
    for x in range(0, W, 60):
        d.line((x, 0, x, H), fill=(40, 70, 110), width=1)
    for y in range(0, H, 60):
        d.line((0, y, W, y), fill=(40, 70, 110), width=1)
    xr = O.body_xray()
    place(bg, xr, 540, 160, (0.5, 0))
    st = O.stomach((), "happy", seed=7)
    stg = P.glow(st, (255, 140, 140), radius=40, strength=1.4)
    lab = O.tag("पेट = मांसपेशियों की थैली", 50, bg=(220, 70, 80))
    items = [
        Item(stg, anchor=(0.5, 0.5), track=lambda t: dict(x=560, y=980, scale=0.5 * (1 + 0.03 * math.sin(t * 5)))),
        Item(lab, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=1240, **pop_in(0.8, 0.3)(t))),
    ]
    s = Scene(D[g], bg, items)
    s.shots = False
    s.camera = lambda t: (1.0, W / 2, H / 2) if t < D[2] / 2 else (1.55, 560, 1060)
    scenes.append(s)
    sfx += [(starts[g] - 0.3, "whoosh", 0.4)]

    # ---- 3 peristalsis: waves push the food along
    g = 3
    fr = wave_frames("peri", 16, depth=0.38, width=0.06, face="happy")
    per = 1.6
    bg = inner_bg(41)
    kinds = ["roti", "pea", "carrot", "rice", "pea", "roti", "rice", "carrot", "pea", "rice", "roti", "pea"]
    fs = [O.food(k, seed=i) for i, k in enumerate(kinds)]
    items = [AnimItem(fr, looper(16, per), anchor=(0.5, 0.5), x=X, y=Y, scale=K)]
    for i, spr in enumerate(fs):
        s0 = 0.3 + 0.03 * i
        off = ((i * 37) % 11 - 5) / 6

        def tr(t, s0=s0, off=off):
            sp = min(1.02, s0 + 0.11 * t)
            o = off * min(1, (1.0 - sp) * 2.5) if sp > 0.6 else off
            x, y = inside(sp, o, X, Y, K)
            return dict(x=x, y=y, rot=t * 40, alpha=1 if sp < 1.0 else 0)
        items.append(Item(spr, anchor=(0.5, 0.5), track=tr))
    lab = O.tag("लहरें खाना आगे धकेलती हैं", 48, bg=(40, 60, 120))
    items.append(Item(lab, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=320, **pop_in(0.4, 0.3)(t))))
    scenes.append(Scene(D[g], bg, items))

    # ---- 4 empty: nothing left, a sad stomach, question marks
    g = 4
    bg = inner_bg(51, (90, 24, 44), (170, 70, 76))
    sad = O.stomach((), "sad", seed=7)
    qm = O.bang("?", 150, fill=(255, 255, 255), stroke=(90, 30, 60))
    items = [Item(sad, anchor=(0.5, 0.5), track=lambda t: dict(x=X, y=Y, scale=K * (1 + 0.015 * math.sin(t * 2.4))))]
    for i, (x, y, t0) in enumerate([(220, 420, 0.6), (850, 360, 1.1), (560, 260, 1.7)]):
        items.append(Item(qm, anchor=(0.5, 0.5), track=lambda t, x=x, y=y, t0=t0: dict(
            x=x, y=y - 10 * math.sin(t * 3 + x), rot=10 * math.sin(t * 2 + y), **pop_in(t0, 0.3)(t))))
    items.append(Item(O.tag("खाली पेट", 56, bg=(90, 40, 120)), anchor=(0.5, 0.5),
                      track=lambda t: dict(x=540, y=1300, **pop_in(0.3, 0.3)(t))))
    scenes.append(Scene(D[g], bg, items))

    # ---- 5 ghrelin: messengers run from the stomach up to the brain
    g = 5
    t_gh = loc(g, chunk_time(segs, "घ्रेलिन"))
    t_bh = loc(g, chunk_time(segs, "भूख लगी"))
    bg = inner_bg(61, (60, 30, 80), (170, 70, 90))
    path = [(540, 1000), (470, 860), (610, 720), (520, 600)]
    dp, (dx0, dy0) = O.dotted_path(path)
    place(bg, dp, dx0, dy0)
    br_calm, br_wow = O.brain("calm", 3), O.brain("wow", 3)
    small = poses("small_sad", 1, lambda u: O.stomach((), "sad", seed=7))
    bubble_txt = O.tag("भूख लगी है!", 56, bg=(255, 255, 255), fg=(150, 30, 40))
    dr = O.drop(5)
    items = [
        AnimItem([br_calm, br_wow], lambda t: 0 if t < t_bh else 1, anchor=(0.5, 0.5),
                 track=lambda t: dict(x=540, y=430, scale=1.15 * (1 + (0.06 * math.sin((t - t_bh) * 18) if t_bh < t < t_bh + 0.5 else 0)))),
        AnimItem(small, lambda t: 0, anchor=(0.5, 0.5), x=540, y=1160, scale=0.72),
    ]

    def along(u):
        segl = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path, path[1:])]
        L = u * sum(segl)
        for (a, b), sl in zip(zip(path, path[1:]), segl):
            if L <= sl:
                return a[0] + (b[0] - a[0]) * L / sl, a[1] + (b[1] - a[1]) * L / sl
            L -= sl
        return path[-1]
    for i in range(9):
        t0 = 0.2 + i * 0.5

        def tr(t, t0=t0):
            u = (t - t0) / 1.6
            if u < 0 or u > 1:
                return dict(alpha=0)
            x, y = along(u)
            return dict(x=x + 14 * math.sin(t * 9 + t0), y=y, alpha=min(1, u * 6, (1 - u) * 6))
        items.append(Item(dr, anchor=(0.5, 0.5), track=tr))
    items.append(Item(O.tag("घ्रेलिन = भूख का हार्मोन", 46, bg=(220, 150, 30)), anchor=(0.5, 0.5),
                      track=lambda t: dict(x=540, y=1470, **(pop_in(t_gh, 0.3)(t) if t < t_bh else dict(alpha=0)))))
    items.append(Item(bubble_txt, anchor=(0.5, 0.5), track=lambda t: dict(x=600, y=170, rot=-4, **pop_in(t_bh, 0.3)(t))))
    s = Scene(D[g], bg, items, caption_y=1640)
    s.shots = False
    cam = [(1.0, W / 2, H / 2), (1.3, 540, 820), (1.0, W / 2, H / 2), (1.35, 560, 520)]
    s.camera = lambda t: cam[min(3, int(t / (D[5] / 4)))] if t < t_bh else (1.3, 560, 480)
    scenes.append(s)
    sfx += [(starts[g] + t_bh, "pop", 0.6)]

    # ---- 6 cleaning waves every 1.5-2 h: strong squeeze sweeps the crumbs out
    g = 6
    fr = wave_frames("clean", 16, depth=0.62, width=0.07, face="squint")
    per = 1.3
    bg = inner_bg(71, (100, 30, 50), (196, 86, 80))
    ck = O.clock(90)
    hh, mh = O.hand(60, 12), O.hand(80, 8, (40, 60, 120))
    items = [AnimItem(fr, looper(16, per), anchor=(0.5, 0.5), x=X, y=Y + 40, scale=K)]
    crumbs = [O.food(k, seed=20 + i) for i, k in enumerate(["rice", "pea", "rice", "roti", "rice"])]
    for i, c in enumerate(crumbs):
        def tr(t, i=i):
            u = ((t * 0.75 + i * 0.2) % 1)
            sp = 0.32 + 0.7 * u
            x, y = inside(min(sp, 1.0), 0.2 * math.sin(i), X, Y + 40, K)
            return dict(x=x, y=y, scale=0.7, rot=t * 90, alpha=1 if sp < 1 else 0)
        items.append(Item(c, anchor=(0.5, 0.5), track=tr))
    items += [
        Item(ck, anchor=(0.5, 0.5), x=840, y=300),
        Item(hh, anchor=(0.5, 0.9), track=lambda t: dict(x=840, y=300, rot=-t * 80)),
        Item(mh, anchor=(0.5, 0.92), track=lambda t: dict(x=840, y=300, rot=-t * 600)),
        Item(O.tag("हर 1.5–2 घंटे", 52, bg=(40, 60, 120)), anchor=(0.5, 0.5), track=lambda t: dict(x=360, y=300, **pop_in(0.5, 0.3)(t))),
        Item(O.tag("सफ़ाई की लहर", 52, bg=(30, 140, 110)), anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=1330, **pop_in(1.6, 0.3)(t))),
    ]
    scenes.append(Scene(D[g], bg, items))

    # ---- 7 only air and water inside
    g = 7
    bg = inner_bg(81, (80, 30, 60), (170, 80, 90))
    calm = O.stomach((), "wow", seed=7)
    water = O.flat(220, 60, lambda d, m, s: d.ellipse((m(0), m(0), m(220), m(60)), fill=(90, 170, 240, 200)))
    items = [Item(calm, anchor=(0.5, 0.5), x=X, y=Y, scale=K)]
    wx, wy = inside(WATER_S, WATER_O, X, Y, K)
    items.append(Item(water, anchor=(0.5, 0.5), track=lambda t: dict(x=wx, y=wy + 4 * math.sin(t * 3), rot=4 * math.sin(t * 2))))
    bubs = []
    for i, (s_, o_, r_) in enumerate([(0.2, -0.3, 26), (0.28, 0.4, 34), (0.34, -0.5, 22), (0.4, 0.1, 30), (0.62, 0.2, 24), (0.7, -0.3, 20)]):
        b = O.bubble(r_)
        bx, by = inside(s_, o_, X, Y, K)
        bubs.append((bx, by))
        items.append(Item(b, anchor=(0.5, 0.5), track=lambda t, bx=bx, by=by, i=i: dict(
            x=bx + 6 * math.sin(t * 3 + i), y=by + 8 * math.sin(t * 2.3 + i * 2), **pop_in(0.2 + 0.15 * i, 0.25)(t))))
    items.append(Item(O.tag("हवा", 56, bg=(60, 140, 210)), anchor=(0.5, 0.5), track=lambda t: dict(x=200, y=520, **pop_in(0.6, 0.3)(t))))
    items.append(Item(O.tag("पानी", 56, bg=(40, 90, 180)), anchor=(0.5, 0.5), track=lambda t: dict(x=860, y=1260, **pop_in(1.4, 0.3)(t))))
    scenes.append(Scene(D[g], bg, items))

    # ---- 8 the squeeze hits the air: GROWL
    g = 8
    tgr = loc(g, chunk_time(segs, "गुड़-गुड़-गुड़"))
    tsq = 0.3
    fr = wave_frames("growl", 16, depth=0.6, width=0.07, face="wow", lo=0.15, hi=0.95)
    bg = inner_bg(91, (110, 30, 50), (210, 90, 80))
    pick = lambda t: min(15, max(0, int((t - tsq) / (tgr + 0.6 - tsq) * 16)))  # one sweep that peaks at the growl # noqa: E731
    items = [AnimItem(fr, pick, anchor=(0.5, 0.5), x=X, y=Y, scale=K,
                      track=lambda t: dict(x=X + (10 * math.sin(t * 55) if t > tgr - 0.1 else 0),
                                           y=Y + (6 * math.cos(t * 47) if t > tgr - 0.1 else 0)))]
    for i, (s_, o_, r_) in enumerate([(0.2, -0.3, 26), (0.28, 0.4, 34), (0.34, -0.5, 22), (0.4, 0.1, 30), (0.62, 0.2, 24), (0.7, -0.3, 20)]):
        b = O.bubble(r_)

        def tr(t, s_=s_, o_=o_, i=i):
            wave_s = 0.15 + 0.8 * min(1, max(0, (t - tsq) / (tgr + 0.6 - tsq)))
            push = max(0, min(0.25, (wave_s - s_) * 0.8)) if wave_s > s_ - 0.04 else 0
            sp = s_ + push
            x, y = inside(min(sp, 0.98), o_, X, Y, K)
            near = math.exp(-((wave_s - sp) / 0.05) ** 2)
            gone = t > tgr + 0.1 + i * 0.08
            return dict(x=x, y=y, scale=(1 - 0.45 * near) if not gone else 1.6, alpha=0 if gone else 1)
        items.append(Item(b, anchor=(0.5, 0.5), track=tr))
    big = O.bang("गुड़-गुड़-गुड़!", 128)
    rg3 = O.ring(300, (255, 230, 120), 14)
    for k in range(3):
        items.append(Item(rg3, anchor=(0.5, 0.5), track=lambda t, k=k: dict(
            x=X, y=Y, scale=0.4 + ((t - tgr - k * 0.25) * 1.1 if t > tgr + k * 0.25 else 0),
            alpha=0 if t < tgr + k * 0.25 else max(0, 1 - (t - tgr - k * 0.25) * 1.1))))
    items.append(Item(big, anchor=(0.5, 0.5), track=lambda t: dict(x=540 + 8 * math.sin(t * 40), y=300, rot=-5 + 3 * math.sin(t * 25),
                                                                  **pop_in(tgr, 0.3, 1.25)(t))))
    s = Scene(D[g], bg, items)
    s.shots = False
    s.camera = lambda t: (1.0, W / 2, H / 2) if t < 1.0 else ((1.3, 520, 1000) if t < tgr - 0.1 else (1.0, W / 2, H / 2))
    scenes.append(s)
    sfx += [(starts[g] + tgr - 0.1, "growl", 1.0)]

    # ---- 9 full vs empty, then the name: borborygmi
    g = 9
    t_nm = loc(g, chunk_time(segs, "इसे कहते हैं"))
    bg = inner_bg(101, (40, 40, 90), (120, 70, 120))
    full = O.stomach((), "happy", seed=8)
    empty = O.stomach((), "wow", seed=9)
    fx_, ex_, yy, kk = 280, 800, 900, 0.62
    items = [Item(full, anchor=(0.5, 0.5), track=lambda t: dict(x=fx_, y=yy, scale=kk, alpha=kf(t, [(t_nm - 0.2, 1), (t_nm + 0.2, 0.35)]))),
             Item(empty, anchor=(0.5, 0.5), track=lambda t: dict(x=ex_ + 5 * math.sin(t * 45), y=yy, scale=kk, alpha=kf(t, [(t_nm - 0.2, 1), (t_nm + 0.2, 0.35)])))]
    for i in range(9):
        sp, off = 0.3 + 0.05 * i, ((i * 5) % 7 - 3) / 4
        x, y = to_screen(*O.point_at(sp), fx_, yy, kk)
        items.append(Item(O.food(["roti", "pea", "rice", "carrot"][i % 4], seed=40 + i), anchor=(0.5, 0.5),
                          track=lambda t, x=x, y=y, off=off: dict(x=x + off * 30, y=y + off * 10, scale=0.8,
                                                                  alpha=kf(t, [(t_nm - 0.2, 1), (t_nm + 0.2, 0.35)]))))
    small_g = O.bang("गुड़", 60, fill=(220, 210, 200), stroke=(90, 70, 80))
    big_g = O.bang("गुड़!!", 120)
    rg4 = O.ring(220, (255, 230, 120), 12)
    items += [
        Item(O.tag("भरा पेट", 48, bg=(30, 140, 110)), anchor=(0.5, 0.5), track=lambda t: dict(x=fx_, y=580, **pop_in(0.2, 0.3)(t))),
        Item(O.tag("खाली पेट", 48, bg=(200, 60, 70)), anchor=(0.5, 0.5), track=lambda t: dict(x=ex_, y=580, **pop_in(0.4, 0.3)(t))),
        Item(small_g, anchor=(0.5, 0.5), track=lambda t: dict(x=fx_, y=1200, alpha=0.6 * pop_in(0.7)(t)["alpha"] * (t < t_nm))),
        Item(rg4, anchor=(0.5, 0.5), track=lambda t: dict(x=ex_, y=yy, scale=0.5 + (t * 1.3 % 1) * 0.8, alpha=(1 - t * 1.3 % 1) * (t < t_nm))),
        Item(big_g, anchor=(0.5, 0.5), track=lambda t: dict(x=ex_, y=1200, rot=-6, **(pop_in(0.7, 0.3)(t) if t < t_nm else dict(alpha=0)))),
    ]
    nm = O.bang("बोरबोरिगमी", 130, fill=(255, 230, 90), stroke=(90, 20, 60))
    en = O.tag("Borborygmi", 52, bg=(255, 255, 255), fg=(90, 20, 60), latin=True)
    items += [Item(nm, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=270, rot=-3, **pop_in(t_nm + 0.5, 0.35, 1.2)(t))),
              Item(en, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=420, **pop_in(t_nm + 0.8, 0.3)(t)))]
    scenes.append(Scene(D[g], bg, items))
    sfx += [(starts[g] + 0.7, "growl2", 0.8), (starts[g] + t_nm + 0.5, "pop", 0.6)]

    # ---- 10 payoff: not complaining, cleaning
    g = 10
    t_sf = loc(g, chunk_time(segs, "शिकायत"))
    bg = P.sky(W, H, (255, 200, 130), (250, 236, 206), seed=111)
    happy = O.stomach((), "happy", seed=7)
    bm = O.broom(3)
    card = P.text_card("शिकायत नहीं,\nसफ़ाई!", size=96, kind="sans", seed=5)
    items = [
        Item(bm, anchor=(0.5, 0.15), track=lambda t: dict(x=820, y=820, rot=18 * math.sin(t * 7), scale=1.1)),
        Item(happy, anchor=(0.5, 0.5), track=lambda t: dict(x=480, y=1000, scale=1.05, rot=3 * math.sin(t * 7))),
    ]
    for i in range(6):
        c = O.food(["rice", "pea", "rice"][i % 3], seed=60 + i)
        items.append(Item(c, anchor=(0.5, 0.5), track=lambda t, i=i: dict(
            x=880 + ((t * 0.9 + i / 6) % 1) * 300, y=1250 - math.sin(((t * 0.9 + i / 6) % 1) * math.pi) * 160,
            rot=t * 200, scale=0.8)))
    items.append(Item(card, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=330, rot=-2, **pop_in(max(0.2, t_sf + 0.6), 0.35)(t))))
    s = Scene(D[g], bg, items)
    s.shots = False
    s.camera = lambda t: (1.12, 560, 1000) if t < 2.0 else (1.0, W / 2, H / 2)
    scenes.append(s)
    sfx += [(starts[g] - 0.3, "whoosh", 0.4), (starts[g] + t_sf + 0.6, "bell_hi", 0.5)]

    for a in starts[3:9]:
        sfx.append((a - 0.3, "whoosh", 0.25))
    return scenes, sfx


def assemble():
    os.makedirs(WORK, exist_ok=True)
    voice, segs = narrate(LINES, WORK)
    total = len(voice) / SR
    scenes, sfx = build_scenes(segs, total)
    caps = [c for s in segs for c in s["chunks"]]
    film = Film(W, H, scenes, captions=caps, caption_y=1470, caption_size=60)
    return film, voice, segs, sfx


def stills():
    from PIL import Image
    film, voice, segs, sfx = assemble()
    times = []
    for s in film.scenes:
        times += [s.start + 0.15, s.start + s.dur * 0.5, s.start + s.dur - 0.25]
    if "--at" in sys.argv:
        times = [float(x) for x in sys.argv[sys.argv.index("--at") + 1].split(",")]
    cols = 6
    tw, th = 270, 480
    rows = math.ceil(len(times) / cols)
    sheet = Image.new("RGB", (cols * tw, rows * (th + 30)), (30, 30, 30))
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(times):
        im = Image.fromarray(film.frame(int(t * FPS))).resize((tw, th))
        sheet.paste(im, ((i % cols) * tw, (i // cols) * (th + 30)))
        d.text(((i % cols) * tw + 6, (i // cols) * (th + 30) + th + 6), f"{t:.2f}s", fill=(255, 255, 255))
    out = os.path.join(WORK, "stills.png")
    sheet.save(out)
    print(out, round(film.dur, 2))


def main():
    if "--stills" in sys.argv:
        return stills()
    if "--frame" in sys.argv:
        from PIL import Image
        film, *_ = assemble()
        t = float(sys.argv[sys.argv.index("--frame") + 1])
        p = os.path.join(WORK, f"frame_{t:.2f}.png")
        Image.fromarray(film.frame(int(t * FPS))).save(p)
        return print(p)
    film, voice, segs, sfx = assemble()
    audio, _ = build_audio(voice, sfx, WORK, sfx_scale=SFX_SCALE)
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, "reel.mp4")
    film.render(audio, out, WORK)
    finish(os.path.join(WORK, "segs.txt"), audio, out, W, H, WORK)  # watermark + loudness
    json.dump(dict(duration=round(film.dur, 2)), open(os.path.join(OUT, "reel.json"), "w"))
    print("done", out, round(film.dur, 2))


if __name__ == "__main__":
    main()

"""Shared helpers for Shorts 2 and 3 (sprites built once, falling petals, end card)."""
import math

from short1 import A, C, P, W, H, Item, Scene, kf  # noqa: F401

_cache = {}


def spr(name, fn):
    if name not in _cache:
        _cache[name] = fn()
    return _cache[name]


def rays():
    return spr("rays", lambda: P.rays(1500, 1500, (255, 226, 130), n=16))


def falling(n, t0=0.0, seed=0):
    petals = spr("petals", lambda: [A.petal(c) for c in ((255, 120, 150), (255, 170, 40), (255, 230, 90))])
    out = []
    for k in range(n):
        x0 = (k * 397 + seed * 131) % W
        sp = 160 + (k * 53) % 120
        out.append(Item(petals[k % 3], anchor=(0.5, 0.5), track=lambda t, x0=x0, sp=sp, k=k: dict(
            x=x0 + 40 * math.sin(t * 1.5 + k), y=-60 + ((t - t0) * sp + k * 170) % (H + 120),
            rot=(t * 90 + k * 40) % 360, alpha=1 if t >= t0 else 0)))
    return out


def tag(text, size=70, seed=4):
    return P.text_card(text, size=size, paper=(120, 30, 30), ink=(255, 235, 190), border=(230, 170, 60), seed=seed)


def hook_card(text, y=300):
    card = P.text_card(text, size=84, seed=3)
    return Item(card, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=kf(t, [(0, y - 70), (0.35, y)]),
                                                               scale=kf(t, [(0, 0.6), (0.35, 1.0)])))


def end_card(d, first="अगला भाग देखें"):
    bg = P.sky(W, H, (40, 20, 70), (200, 90, 80), seed=15)
    paste_spr(bg, A.hills7(W + 40, 700), 540, 1940)
    c1 = P.text_card(first, size=88, seed=5)
    c2 = P.text_card("सनातन धर्म कथाएँ", size=70, ink=(250, 230, 190), paper=(120, 30, 30), border=(230, 170, 60), seed=6)
    om = P.text_plain("ॐ नमो वेंकटेशाय", size=104)
    items = [Item(spr("vim", lambda: A.vimana(380)), x=540, y=1500, scale=0.9),
             Item(c1, anchor=(0.5, 0.5), wobble=0.7, track=lambda t: dict(x=540, y=kf(t, [(0, -200), (0.5, 420)]))),
             Item(c2, anchor=(0.5, 0.5), wobble=0.7, phase=2, track=lambda t: dict(x=540, y=kf(t, [(0.3, -200), (0.8, 620)]))),
             Item(om, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=830, alpha=kf(t, [(0.2, 0), (0.5, 1)]),
                                                               scale=kf(t, [(0.2, 0.5), (0.55, 1.06), (0.7, 1.0)])))]
    return Scene(d, bg, items, captions=False)


def paste_spr(bg, s, x, y, anchor=(0.5, 1.0)):
    from engine import paste
    paste(bg, s.img, int(x - s.pad - s.w * anchor[0]), int(y - s.pad - s.h * anchor[1]))
    return bg


def timing(segs, total, n):
    starts = [segs[i]["start"] for i in range(n)]
    starts[0] = 0.0
    ends = starts[1:] + [total]
    return starts, ends


def chunk_mark(segs, starts, i, k=-1, edge=1):
    """Time (relative to scene i) of caption chunk k of line i: edge 1 = its start, 2 = its end."""
    return segs[i]["chunks"][k][edge] - starts[i]

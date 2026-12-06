"""Scene templates for story 02 (Pashupatinath and the deer). Every builder works for 16:9 and 9:16.

Same contract as story 01: builder(W, H, d, S, **options) -> Scene. Helpers and the scenes that are
shared with story 01 (temple, Kedarnath/Pashupatinath split, scroll, ending cards) are imported from
story 01's scenes.py so the look stays the same.
"""
import functools
import importlib.util
import math
import os
import random

import paper as P
from engine import Item, Scene, kf

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("s01", os.path.join(_here, "..", "01-kedarnath-pashupatinath", "scenes.py"))
S01 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S01)

place, card, pop, ctime, st, zoom_cam, V, snow = S01.place, S01.card, S01.pop, S01.ctime, S01.st, S01.zoom_cam, S01.V, S01.snow
pashupati, split, moral_end, end_card = S01.pashupati, S01.split, S01.moral_end, S01.end_card

lin = lambda u: u  # noqa: E731
GOLD = (255, 214, 110)
NEVER = 1e9    # an event that does not happen in this scene
DONE = -1e9    # an event that already happened before this scene

SHIVA = dict(skin=(118, 150, 200), robe=(222, 150, 60), stripes=(60, 40, 20), jata=True, crescent=True, trishul=True, sash=(200, 60, 40))
PARVATI = dict(skin=(226, 172, 130), robe=(196, 30, 44), crown=P.GOLD, saree=True, long_hair=True)
BRAHMA = dict(skin=(214, 160, 110), robe=(196, 50, 40), beard=(244, 240, 232), heads=2, crown=P.GOLD)
VISHNU = dict(skin=(80, 110, 180), robe=(244, 200, 60), crown=P.GOLD, chakra=True, arm_up=True)
INDRA = dict(skin=(206, 154, 110), robe=(240, 236, 226), crown=P.GOLD, vajra=True, sash=(80, 110, 190))
GWALA = dict(robe=(240, 236, 226), turban=(230, 140, 40), staff=True)
GODS = [("ब्रह्मा", BRAHMA), ("विष्णु", VISHNU), ("इंद्र", INDRA)]
DEER_GOLD = dict(body=(214, 160, 70), horn=(250, 226, 150))
DOE = dict(body=(196, 140, 90), antlers=False)


@functools.lru_cache(None)
def spr(name, *a):
    if name == "fig":
        return P.figure(seed=200 + a[1], **dict(a[0]))
    if name == "shiva":
        return spr("fig", tuple(SHIVA.items()), 1)
    if name == "shiva_glow":
        return P.glow(spr("shiva"), GOLD, radius=50, strength=1.8)
    if name == "parvati":
        return spr("fig", tuple(PARVATI.items()), 2)
    if name == "god":
        return spr("fig", tuple(GODS[a[0]][1].items()), 3 + a[0])
    if name == "gwala":
        return spr("fig", tuple(GWALA.items()), 7)
    if name == "deer":           # ordinary deer, a[0] = seed, a[1] = run
        return P.deer2(body=S01.BROWNS[a[0] % 6] if a[0] % 2 else (176, 112, 60), run=a[1], seed=80 + a[0])
    if name == "gdeer":          # Mahadev as the golden deer; a[0] = run, a[1] = antlers
        return P.deer2(body=DEER_GOLD["body"], horn=DEER_GOLD["horn"], run=a[0], antlers=a[1], seed=81)
    if name == "gdeer_glow":
        return P.glow(spr("gdeer", *a), GOLD, radius=40, strength=1.8)
    if name == "doe":            # Mata Parvati as the doe; a[0] = run
        return P.deer2(run=a[0], seed=82, **DOE)
    if name == "cow":
        return P.cow((246, 242, 232), bull=False, seed=51, horn=(230, 200, 120))
    if name == "holy_cow":
        return P.glow(spr("cow"), GOLD, radius=46, strength=2.0)
    if name == "linga":
        return P.lingam_round()
    if name == "linga_glow":
        return P.glow(spr("linga"), GOLD, radius=50, strength=1.6)
    if name == "silhouette":
        return P.tint(a[0], (26, 14, 12))
    return S01.spr(name, *a)


def flip(s):
    return P.flip(s)


def GY(W, H):
    """Ground line where people and animals stand (keeps feet clear of the caption strip)."""
    return H * (0.72 if V(W, H) else 0.82)


def fireflies(W, H, n=24, seed=9):
    rng = random.Random(seed)
    dotg = P.glow(P.dot(4, (255, 250, 200)), (255, 230, 120), 12, 2.0)
    out = []
    for k in range(n):
        x0, y0, ph = rng.uniform(0, W), rng.uniform(H * 0.35, H * 0.9), rng.uniform(0, 6)
        out.append(Item(dotg, anchor=(0.5, 0.5), track=lambda t, x0=x0, y0=y0, ph=ph: dict(
            x=x0 + 40 * math.sin(t * 0.5 + ph), y=y0 + 25 * math.sin(t * 0.7 + ph * 2),
            alpha=0.4 + 0.6 * abs(math.sin(t * 1.3 + ph)))))
    return out


def birds(W, H, n=4, seed=11):
    rng = random.Random(seed)
    out = []
    for k in range(n):
        y = H * rng.uniform(0.1, 0.3)
        sp = rng.uniform(90, 160)
        x0 = rng.uniform(-W * 0.3, W)
        col = rng.choice([(60, 120, 170), (200, 80, 60), (70, 150, 90), (230, 180, 60)])
        out.append(Item(P.bird(col, seed=300 + k), anchor=(0.5, 0.5), scale=rng.uniform(0.8, 1.3), bob=10, bob_speed=9, phase=k,
                        track=lambda t, x0=x0, y=y, sp=sp: dict(x=(x0 + sp * t) % (W + 200) - 100, y=y)))
    return out


def petals(W, H, n=30, seed=12):
    rng = random.Random(seed)
    out = []
    for k in range(n):
        x0, y0, v = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(30, 70)
        col = rng.choice([(246, 160, 180), (250, 200, 80), (240, 120, 60)])
        out.append(Item(P.dot(5, col), anchor=(0.5, 0.5), alpha=0.9, track=lambda t, x0=x0, y0=y0, v=v: dict(
            x=x0 + 30 * math.sin(t + x0), y=(y0 + v * t) % (H + 20) - 10)))
    return out


# ---------------------------------------------------------------- backgrounds

MOODS = {
    "day": ((120, 180, 214), (250, 236, 196), (200, 220, 210), 1.0),
    "dusk": ((50, 36, 90), (250, 170, 110), (190, 90, 110), 0.72),
    "gold": ((250, 196, 120), (250, 238, 206), None, 1.0),
    "night": ((10, 14, 40), (50, 50, 96), None, 0.4),
}


@functools.lru_cache(None)
def bg_forest(W, H, mood="day", seed=0):
    """The Shleshmantaka forest on the Bagmati: hills, sal and palm trees, the river in front."""
    v = V(W, H)
    top, bot, mid, k = MOODS[mood]
    bg = P.sky(W, H, top, bot, mid=mid, seed=301 + seed)
    gy = GY(W, H)
    if mood == "night":
        bg = P.stars(bg, n=int(W * H / 14000))
        place(bg, P.moon(60, sky_col=(14, 16, 46)), W * 0.8, H * 0.14, anchor=(0.5, 0.5))
    elif mood == "dusk":
        place(bg, P.sun(80, (255, 170, 100)), W * 0.25, gy - H * 0.42, anchor=(0.5, 0.5))
    elif mood == "day":
        place(bg, P.sun(60, (255, 236, 170)), W * 0.8, H * 0.14, anchor=(0.5, 0.5))
    place(bg, P.mountains(int(W * 1.3), int(H * 0.35), 5, P.shade((160, 168, 206), k), seed=302 + seed, lo=0.1, hi=0.35,
                          snow_col=P.shade((246, 246, 250), max(k, 0.55))), -W * 0.15, gy - H * 0.55)
    place(bg, P.hill(W + 40, int(H * 0.5), P.shade((96, 136, 80), k), seed=303 + seed, base=0.1, amp=0.05), -20, gy - H * 0.32)
    rng = random.Random(304 + seed)
    x = -40
    while x < W + 40:
        h = H * rng.uniform(0.18, 0.28)
        kind = "tal" if rng.random() < 0.25 else "shal"
        place(bg, P.tree(int(h), kind, leaf=P.shade((52, 96, 52), k * rng.uniform(0.85, 1.1)), trunk=P.shade((90, 64, 42), k),
                         seed=int(x) % 89 + 1), x, gy - H * 0.06, anchor=(0.5, 1.0))
        x += rng.uniform(W * 0.05, W * 0.11)
    place(bg, P.hill(W + 40, int(H - gy + H * 0.12), P.shade((112, 152, 72), k), seed=305 + seed, base=0.04, amp=0.02, waves=1.3), -20, gy - H * 0.1)
    rt = gy + H * (0.06 if v else 0.04)
    rh = int(H * (0.1 if v else 0.14))
    river = P.sky(W, rh, P.shade((96, 150, 196), k), P.shade((70, 112, 172), k), seed=306 + seed)
    bg.alpha_composite(river, (0, int(rt)))
    for j in range(7):
        rx, ry = rng.uniform(0, W), rt + rng.uniform(0.2, 0.8) * rh
        place(bg, P.build(int(W * 0.08), 8, [P.cut(P.rect(0, 2, W * 0.08, 6), P.shade((200, 226, 246), k), rough=0.6)], seed=310 + j, shadow=False), rx, ry)
    for side, xx in ((0, -W * 0.02), (1, W * 1.02)):
        th = H * (0.6 if v else 0.85)
        place(bg, P.tree(int(th), "shal", leaf=P.shade((44, 88, 46), k), trunk=P.shade((80, 56, 38), k), seed=320 + side), xx, gy + H * 0.05, anchor=(0.5, 1.0))
    return bg


@functools.lru_cache(None)
def bg_sky_kailash(W, H, empty=False):
    v = V(W, H)
    gy = GY(W, H)
    bg = P.sky(W, H, (60, 90, 150), (246, 206, 190), mid=(170, 160, 200), seed=331) if not empty else \
        P.sky(W, H, (60, 70, 110), (190, 190, 210), seed=332)
    place(bg, P.mountains(int(W * 1.3), int(H * 0.4), 5, (150, 156, 196), seed=333, lo=0.1, hi=0.3), -W * 0.15, gy - H * 0.38)
    ksc = H * (0.42 if v else 0.62) / 560
    k = P.kailash(int(760 * ksc), int(560 * ksc), rock=(126, 120, 160) if not empty else (110, 108, 140))
    place(bg, k, W / 2, gy + H * 0.02, anchor=(0.5, 1.0))
    place(bg, P.hill(W + 40, int(H - gy + H * 0.1), (236, 238, 246), seed=334, base=0.06, amp=0.03), -20, gy - H * 0.04)
    return bg


# ---------------------------------------------------------------- scenes

def hook_deer(W, H, d, S, hook=None):
    """Night forest: the golden deer walks in, looks at us, then leaps away."""
    v = V(W, H)
    gy = GY(W, H)
    bg = bg_forest(W, H, "night").copy()
    sc = 1.3 if v else 1.1
    t_leap = max(2.0, d - 1.4)
    items = fireflies(W, H)
    items.append(Item(spr("gdeer_glow", False, True), scale=sc, bob=5, bob_speed=8, track=lambda t: dict(
        x=kf(t, [(0, -W * 0.15), (1.6, W * 0.46)], e=lambda u: 1 - (1 - u) ** 2), y=gy,
        moving=1 if t < 1.5 else 0, alpha=1.0 if t < t_leap else 0.0)))
    items.append(Item(spr("gdeer_glow", True, True), scale=sc, track=lambda t: dict(
        x=kf(t, [(t_leap, W * 0.46), (t_leap + 1.3, W * 1.2)], e=lin),
        y=gy - H * 0.18 * math.sin(math.pi * min(1, max(0, (t - t_leap) / 0.65)) % math.pi),
        alpha=1.0 if t >= t_leap else 0.0)))
    if hook:
        items.append(card(hook, 0.0, W / 2, H * 0.17, size=84 if v else 72))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.08, cy=H * 0.6))
    s.sfx = [(0.6, "shimmer", 0.5), (t_leap, "whoosh", 0.4)]
    return s


def title_card(W, H, d, S, title="पशुपतिनाथ की हिरण वाली कथा", sub=None, sub_at=None):
    v = V(W, H)
    gy = GY(W, H)
    bg = bg_forest(W, H, "dusk").copy()
    sc = 1.2 if v else 1.0
    items = [Item(P.rays(color=(255, 220, 150)), anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=H * 0.3, rot=t * 4, alpha=0.6)),
             Item(spr("gdeer_glow", False, True), x=W * (0.36 if v else 0.4), y=gy, scale=sc, wobble=0.8),
             Item(flip(spr("doe", False)), x=W * (0.66 if v else 0.6), y=gy, scale=sc * 0.92, wobble=0.8, phase=2),
             pop(P.text_plain(title.replace(" वाली", " वाली") if not v else "पशुपतिनाथ की", size=110 if v else 96), 0.2, W / 2, H * (0.16 if v else 0.17))]
    if v:
        items.append(pop(P.text_plain("हिरण वाली कथा", size=110), 0.5, W / 2, H * 0.25))
    if sub:
        items.append(card(sub, sub_at if sub_at is not None else d * 0.5, W / 2, H * (0.36 if v else 0.34), size=58 if v else 52))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.05))
    s.sfx = [(0.2, "bell", 0.4), (0.25, "shimmer", 0.4)]
    return s


def scroll2(W, H, d, S, text="नेपाल महात्म्य", sub="स्कंद पुराण"):
    s = S01.scroll(W, H, d, S, text=text, sub=sub)
    s.captions = True  # keep the narration captions; the scroll itself stays full frame
    return s


def kailash(W, H, d, S, leave_at=None, empty=False):
    """Mahadev on Kailash; with leave_at he walks away. empty=True: Kailash without him, days pass."""
    v = V(W, H)
    gy = GY(W, H)
    bg = bg_sky_kailash(W, H, empty).copy()
    items = []
    if empty:
        items.append(Item(P.sun(50, (255, 236, 170)), anchor=(0.5, 0.5), track=lambda t: dict(
            x=kf(t, [(0, -W * 0.1), (d * 0.5, W * 1.1)], e=lin), y=H * 0.16 - H * 0.08 * math.sin(math.pi * min(1, t / (d * 0.5))))))
        items.append(Item(P.moon(40, sky_col=(60, 70, 110)), anchor=(0.5, 0.5), track=lambda t: dict(
            x=kf(t, [(d * 0.5, -W * 0.1), (d, W * 1.1)], e=lin), y=H * 0.16 - H * 0.08 * math.sin(math.pi * min(1, max(0, t - d * 0.5) / (d * 0.5))),
            alpha=1.0 if t > d * 0.5 else 0.0)))
        items += [Item(P.cloud(int(W * 0.25), color=(230, 232, 240), seed=340 + k), alpha=0.8, track=lambda t, k=k: dict(
            x=(k * W * 0.4 + 60 * t) % (W + 400) - 200, y=H * (0.32 + 0.06 * k))) for k in range(3)]
        items += snow(W, H, 90, seed=8)
        empty_seat = P.build(160, 50, [P.cut(P.ell(80, 30, 78, 20), (170, 120, 80)), P.cut(P.ell(80, 24, 60, 12), (200, 150, 100))], seed=341)
        items.append(Item(empty_seat, x=W / 2, y=gy + H * 0.01, scale=1.3 if v else 1.1))
    else:
        sc = 1.15 if v else 0.85
        lv = leave_at if leave_at is not None else NEVER
        items.append(Item(spr("shiva_glow"), scale=sc, bob=5, bob_speed=6, track=lambda t: dict(
            x=kf(t, [(lv, W / 2), (lv + 3.2, W * 1.15)], e=lin), y=gy + H * 0.01, moving=1 if t > lv else 0)))
        items += snow(W, H, 40)
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.08, cy=H * 0.55))
    s.sfx = [(0.3, "bell", 0.3)] if not empty else [(0.2, "whoosh", 0.4)]
    return s


def walk_down(W, H, d, S):
    """Shiva and Parvati walk down the mountain path."""
    v = V(W, H)
    bg = P.sky(W, H, (90, 140, 200), (250, 220, 180), seed=351)
    place(bg, P.mountains(int(W * 1.3), int(H * 0.45), 5, (160, 168, 206), seed=352, lo=0.1, hi=0.35), -W * 0.15, H * 0.22)
    y0, y1 = H * (0.42 if v else 0.5), H * (0.74 if v else 0.82)

    def ground(x):
        return y0 + (y1 - y0) * (x + 40) / (W + 80)
    slope = P.build(W + 80, int(H - y0 + 40), [P.cut([(0, 0), (W + 80, y1 - y0), (W + 80, H - y0 + 40), (0, H - y0 + 40)], (226, 232, 238))], seed=353)
    place(bg, slope, -40, y0)
    rng = random.Random(354)
    for k in range(9):  # rhododendron bushes along the path
        x = rng.uniform(0, W)
        bush = P.build(90, 50, [P.cut(P.ell(45, 30, 44, 22), (70, 110, 60))] +
                       [P.cut(P.ell(rng.uniform(15, 75), rng.uniform(15, 35), 7, 7, 12), (220, 60, 80), rough=0.3) for _ in range(5)], seed=355 + k)
        place(bg, bush, x, ground(x) + H * 0.08, anchor=(0.5, 1.0))
    sc = 1.05 if v else 0.72
    items = []
    for k, name in enumerate(("shiva", "parvati")):
        def tr(t, k=k):
            x = kf(t, [(0, W * (0.12 if v else 0.1)), (d, W * (0.72 if v else 0.75))], e=lin) - k * W * (0.2 if v else 0.1)
            return dict(x=x, y=ground(x) + H * 0.02)
        items.append(Item(spr(name), scale=sc, bob=5, bob_speed=6, phase=k, track=tr))
    items += petals(W, H, 16)
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.05, 1.1, cy=H * 0.6))
    s.caption_y = H * 0.24 if v else H * 0.14
    return s


def map_journey(W, H, d, S, hook=None):
    """Paper map: dotted path from Kailash over the Himalaya to the Kathmandu valley."""
    v = V(W, H)
    bg = P.map_bg(W, H, seed=361)
    rng = random.Random(362)
    icon = P.mountain_icon(70)
    for _ in range(40):
        x = rng.uniform(0.04, 0.96)
        place(bg, icon, x * W, (0.28 + 0.3 * x + rng.uniform(-0.07, 0.07)) * H)
    kx, ky = W * (0.22 if v else 0.18), H * (0.2 if v else 0.24)
    nx, ny = W * (0.72 if v else 0.76), H * (0.66 if v else 0.72)
    river = [(nx + 60, ny - 140), (nx + 30, ny - 70), (nx + 10, ny - 10), (nx - 20, ny + 60), (nx - 40, ny + 120)]
    place(bg, P.build(W, H, [P.cut([(x - 4, y) for x, y in river] + [(x + 6, y) for x, y in river[::-1]], (110, 150, 200), rough=0.6)],
                      seed=363, shadow=False, pad=0), 0, 0)
    lbl = P.text_card("हिमालय", size=64, ink=(120, 60, 30), paper=(238, 224, 190), border=None, shadow=False, seed=364)
    t0, t1 = 0.6, max(2.2, d * 0.7)
    path = [(kx, ky), (W * 0.35, H * 0.36), (W * 0.5, H * 0.46), (W * 0.62, H * 0.56), (nx, ny)]
    items = S01._pin(kx, ky, 0.2, "कैलाश") + S01._map_items(W, H, path, t0, t1) + S01._pin(nx, ny, t1, "काठमांडू घाटी | बागमती")
    items.append(Item(lbl, anchor=(0.5, 0.5), x=W * (0.3 if v else 0.62), y=H * (0.5 if v else 0.36), alpha=0.8))
    items.append(Item(P.glow(P.dot(14, (255, 230, 150)), (255, 200, 90), 30, 1.8), anchor=(0.5, 0.5), track=lambda t: dict(
        x=kf(t, [(t0, kx), (t1, nx)]), y=kf(t, [(t0, ky), (t1, ny)]), alpha=kf(t, [(t0 - 0.2, 0), (t0, 1), (t1 + 0.5, 1), (t1 + 1, 0)]))))
    if hook:
        items.append(card(hook, 0.0, W / 2, H * 0.12, size=80 if v else 66))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.05))
    s.caption_y = H * 0.88 if v else None
    return s


def forest(W, H, d, S, label=None, label_sub=None, n_birds=0, couple=False, grazing=False):
    v = V(W, H)
    gy = GY(W, H)
    bg = bg_forest(W, H, "day").copy()
    items = birds(W, H, n_birds) if n_birds else []
    if grazing:
        for k, (x, f) in enumerate([(0.62, True), (0.78, False), (0.9, True)] if not v else [(0.3, False), (0.68, True)]):
            s = spr("deer", k + 1, False)
            items.append(Item(flip(s) if f else s, x=W * x, y=gy + H * 0.01 * (k % 2), scale=(1.0 if v else 0.8) * (1 - 0.08 * k), wobble=1.0, phase=k))
    if couple:
        sc = 1.15 if v else 0.85
        items.append(Item(spr("shiva_glow"), x=W * (0.38 if v else 0.42), y=gy + H * 0.01, scale=sc, wobble=0.6))
        items.append(Item(spr("parvati"), x=W * (0.64 if v else 0.56), y=gy + H * 0.01, scale=sc * 0.95, wobble=0.6, phase=1.5))
        items += petals(W, H, 26)
    if label:
        items.append(card(label, ctime(S, label_sub, 0.4) if label_sub else 0.4, W / 2, H * (0.12 if v else 0.13), size=64 if v else 58))
    return Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.08, cy=H * 0.6))


def transform(W, H, d, S, deer_at=None, doe_at=None):
    """Glow: Shiva becomes the golden deer, Parvati the doe."""
    v = V(W, H)
    gy = GY(W, H)
    bg = bg_forest(W, H, "day").copy()
    a = deer_at if deer_at is not None else d * 0.4
    b = doe_at if doe_at is not None else a + 1.5
    sx, px = W * (0.34 if v else 0.4), W * (0.66 if v else 0.6)
    sc = 1.15 if v else 0.85
    dsc = 1.2 if v else 1.0
    items = [Item(P.rays(color=(255, 240, 190)), anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=gy - H * 0.2, rot=t * 6, alpha=kf(t, [(a - 1.0, 0), (a, 0.9)])))]
    for x, t0, fig, animal in ((sx, a, spr("shiva_glow"), spr("gdeer_glow", False, True)), (px, b, spr("parvati"), flip(spr("doe", False)))):
        items.append(Item(fig, x=x, y=gy + H * 0.01, scale=sc, track=lambda t, t0=t0: dict(alpha=kf(t, [(t0 - 0.2, 1), (t0 + 0.3, 0)]))))
        items.append(Item(animal, x=x, y=gy, scale=dsc, track=lambda t, t0=t0: dict(alpha=kf(t, [(t0, 0), (t0 + 0.5, 1)]))))
        items.append(Item(P.sun(70, (255, 246, 210)), anchor=(0.5, 0.5), track=lambda t, t0=t0, x=x: dict(
            x=x, y=gy - H * 0.14, scale=kf(t, [(t0 - 0.3, 0.2), (t0, 2.6), (t0 + 0.6, 0.2)]), alpha=kf(t, [(t0 - 0.31, 0), (t0 - 0.3, 1), (t0 + 0.6, 0)]))))
    items += petals(W, H, 16)
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.06, cy=H * 0.6))
    s.sfx = [(a, "shimmer", 0.6), (b, "shimmer", 0.5)]
    return s


def deer_play(W, H, d, S, herd=False, card_text=None, card_sub=None, badge=None):
    """The golden deer and the doe play in the forest (run), or stand among an ordinary herd."""
    v = V(W, H)
    gy = GY(W, H)
    bg = bg_forest(W, H, "gold" if herd else "day").copy()
    sc = 1.15 if v else 0.95
    items = []
    if not herd:
        period = 3.4
        for k, name in enumerate(("gdeer", "doe")):
            sp = spr("gdeer_glow", True, True) if name == "gdeer" else spr("doe", True)

            def tr(t, k=k):
                u = ((t + k * 0.5) % period) / period
                hop = (u * 3) % 1
                return dict(x=-W * 0.15 + (W * 1.3) * u, y=gy - H * 0.12 * math.sin(math.pi * hop) + k * H * 0.02, rot=6 * math.cos(math.pi * hop))
            items.append(Item(sp, scale=sc * (1 - 0.06 * k), track=tr))
        items.append(Item(flip(spr("deer", 3, False)), x=W * 0.82, y=gy, scale=sc * 0.8, wobble=1.0))
        items.append(Item(spr("deer", 4, False), x=W * 0.16, y=gy + H * 0.01, scale=sc * 0.85, wobble=1.0, phase=1))
    else:
        spots = [(0.12, 0), (0.3, 1), (0.48, "g"), (0.62, "d"), (0.8, 2), (0.93, 3)] if not v else [(0.14, 0), (0.42, "g"), (0.7, "d"), (0.9, 1)]
        for k, (x, who) in enumerate(spots):
            y = gy + H * 0.012 * (k % 2)
            if who == "g":
                items.append(Item(spr("gdeer_glow", False, True), x=W * x, y=y, scale=sc, wobble=0.8,
                                  track=lambda t: dict(alpha=0.75 + 0.25 * math.sin(t * 2.2))))
            elif who == "d":
                items.append(Item(flip(spr("doe", False)), x=W * x, y=y, scale=sc * 0.92, wobble=0.8, phase=k))
            else:
                s = spr("deer", who + 1, False)
                items.append(Item(flip(s) if k % 2 else s, x=W * x, y=y, scale=sc * 0.88, wobble=1.0, phase=k))
    if card_text:
        items.append(card(card_text, ctime(S, card_sub, d * 0.5) if card_sub else 0.4, W / 2, H * (0.2 if v else 0.3), size=66 if v else 64))
    if badge:
        b = P.text_card(badge, size=44 if v else 38, ink=(250, 230, 190), paper=(120, 30, 30), border=(230, 170, 60), seed=371)
        items.append(pop(b, 0.3, W * (0.5 if v else 0.82), H * (0.26 if v else 0.3)))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.06, cy=H * 0.6))
    return s


def cloud_bank(W, H, seed=381, color=(252, 248, 240)):
    rng = random.Random(seed)
    h = int(H * 0.22)
    cuts = [P.cut(P.rect(0, h * 0.5, W + 80, h), color)]
    x = 0
    while x < W + 80:
        r = rng.uniform(H * 0.06, H * 0.11)
        cuts.append(P.cut(P.ell(x, h * 0.55, r * 1.3, r, 30), color))
        x += r * 1.6
    return P.build(W + 80, h, cuts, seed=seed, sh_alpha=0.25)


def gods_gather(W, H, d, S, names=True, walk_at=None, worry=False):
    """Brahma, Vishnu and Indra on the clouds, worried; with walk_at they set out."""
    v = V(W, H)
    gy = GY(W, H)
    bg = P.sky(W, H, (240, 170, 120), (252, 236, 210), mid=(246, 200, 170), seed=391)
    place(bg, P.sun(110, (255, 246, 210)), W * 0.5, H * 0.24, anchor=(0.5, 0.5))
    place(bg, cloud_bank(W, H), -40, gy - H * 0.04)
    sc = 1.0 if v else 0.85
    wk = walk_at if walk_at is not None else NEVER
    xs = (0.2, 0.5, 0.8) if v else (0.32, 0.5, 0.68)
    items = [Item(P.cloud(int(W * 0.22), seed=392 + k), alpha=0.9, track=lambda t, k=k: dict(x=(k * W * 0.45 + 25 * t) % (W + 300) - 150, y=H * (0.08 + 0.1 * k)))
             for k in range(2)]
    for k, (name, _) in enumerate(GODS):
        items.append(Item(spr("god", k), scale=sc, bob=5, bob_speed=6, phase=k, track=lambda t, k=k: dict(
            x=kf(t, [(wk, W * xs[k]), (wk + 3.0, W * xs[k] + W * 0.75)], e=lin), y=gy + H * 0.02, moving=1 if t > wk else 0)))
        if names:
            t_in = ctime(S, name, 0.4 + 0.4 * k)
            lc = P.text_card(name, size=46 if v else 40, padx=20, pady=10, seed=393 + k)
            items.append(Item(lc, anchor=(0.5, 0.5), track=lambda t, k=k, t_in=t_in: dict(
                x=kf(t, [(wk, W * xs[k]), (wk + 3.0, W * xs[k] + W * 0.75)], e=lin), y=gy + H * 0.06,
                alpha=kf(t, [(t_in, 0), (t_in + 0.3, 1)]), scale=kf(t, [(t_in, 0.6), (t_in + 0.3, 1)]))))
    if worry:
        q = P.text_plain("?", size=110, fill=(255, 240, 200))
        for k in range(3):
            items.append(pop(q, d * 0.3 + 0.3 * k, W * xs[k], gy - 340 * sc - H * 0.05, scale=0.8))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.06, cy=H * 0.55))
    s.caption_y = H * 0.9 if v else H * 0.95
    return s


def gods_forest(W, H, d, S, arrive=None, glow_at=None, tri_at=None, bow_at=None, turn_at=None):
    """The gods reach the forest and find one radiant deer in the herd."""
    v = V(W, H)
    gy = GY(W, H)
    bg = bg_forest(W, H, "day", seed=1).copy()
    ar = arrive if arrive is not None else DONE
    gl = glow_at if glow_at is not None else NEVER
    tr_ = tri_at if tri_at is not None else NEVER
    bw = bow_at if bow_at is not None else NEVER
    tn = turn_at if turn_at is not None else NEVER
    sc = 0.95 if v else 0.75
    gx = (0.12, 0.24, 0.36) if v else (0.14, 0.23, 0.32)
    items = []
    for k in range(3):
        items.append(Item(spr("god", k), scale=sc, bob=5, bob_speed=6, phase=k, track=lambda t, k=k: dict(
            x=kf(t, [(ar, -W * 0.25 + W * gx[k]), (ar + 3.0, W * gx[k])], e=lambda u: 1 - (1 - u) ** 2), y=gy + H * 0.01,
            moving=1 if ar < t < ar + 3 else 0, rot=kf(t, [(bw, 0), (bw + 0.5, -14)]))))
    dsc = 1.05 if v else 0.85
    herd = [(0.58, 1), (0.88, 2)] + ([(0.73, 3)] if not v else [])
    for k, (x, s) in enumerate(herd):
        items.append(Item(flip(spr("deer", s, False)), x=W * x, y=gy + H * 0.012 * (k % 2), scale=dsc * 0.9, wobble=1.0, phase=k))
    sx = W * (0.72 if v else 0.64)
    g_plain = flip(spr("gdeer", False, True))
    g_glow = flip(spr("gdeer_glow", False, True))
    g_away = spr("gdeer_glow", False, True)

    def dx(t):
        return kf(t, [(tn + 0.3, sx), (tn + 3.0, W * 1.2)], e=lin)
    items.append(Item(g_plain, scale=dsc, track=lambda t: dict(x=dx(t), y=gy + H * 0.02, alpha=1.0 if t < tn else 0.0)))
    items.append(Item(g_glow, scale=dsc, track=lambda t: dict(x=dx(t), y=gy + H * 0.02, alpha=kf(t, [(gl, 0), (gl + 0.6, 1)]) if t < tn else 0.0)))
    items.append(Item(g_away, scale=dsc, bob=5, bob_speed=8, track=lambda t: dict(x=dx(t), y=gy + H * 0.02, alpha=1.0 if t >= tn else 0.0,
                                                                                moving=1 if t > tn + 0.3 else 0)))
    items.append(Item(spr("tri"), anchor=(0.5, 1.0), track=lambda t: dict(
        x=dx(t), y=kf(t, [(tr_, gy - 100), (tr_ + 0.8, gy - 212 * dsc - 20)]), scale=0.5 if v else 0.4,
        alpha=kf(t, [(tr_ + 0.1, 0), (tr_ + 0.7, 1), (tn, 1), (tn + 0.5, 0)]))))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.06, cy=H * 0.6))
    s.sfx = ([(gl, "shimmer", 0.5)] if gl < d else []) + ([(tr_, "bell_hi", 0.4)] if tr_ < d else [])
    return s


def chase(W, H, d, S, run_at=None, grab_at=None, leap_at=None, break_at=None, hook=None):
    """Shadow theatre: the gods grab the deer's horn, the deer leaps across the Bagmati, the horn breaks."""
    v = V(W, H)
    ru = run_at if run_at is not None else DONE
    gr = grab_at if grab_at is not None else (DONE if run_at is None else NEVER)
    lp = leap_at if leap_at is not None else NEVER
    bk = break_at if break_at is not None else NEVER
    bg = P.sky(W, H, (120, 40, 10), (255, 186, 90), mid=(240, 130, 40), seed=401)
    place(bg, P.sun(150, (255, 220, 150)), W * 0.5, H * 0.36, anchor=(0.5, 0.5))
    ink = (26, 14, 12)
    gy = H * (0.66 if v else 0.78)
    r0, r1 = W * (0.12 if v else 0.18), W * (0.34 if v else 0.38)
    place(bg, P.build(int(r0) + 20, int(H - gy) + 20, [P.cut(P.rect(0, 0, r0 + 20, H - gy + 20), ink)], seed=402, shadow=False), -20, gy)
    place(bg, P.build(int(W - r1) + 20, int(H - gy) + 20, [P.cut(P.rect(0, 0, W - r1 + 20, H - gy + 20), ink)], seed=403, shadow=False), r1, gy)
    water = P.build(int(r1 - r0), int(H - gy - 20), [P.cut(P.rect(0, 0, r1 - r0, H - gy - 20), (70, 40, 50))] +
                    [P.cut(P.rect((r1 - r0) * 0.1 + j * 30, 20 + j * 40, (r1 - r0) * 0.6 + j * 30, 26 + j * 40), (150, 80, 60), rough=0.5) for j in range(4)],
                    seed=404, shadow=False)
    place(bg, water, r0, gy + 20)
    tree_s = P.tint(P.tree(int(H * 0.45), "shal", seed=405), ink)
    place(bg, tree_s, W * 0.96, gy + 8, anchor=(0.5, 1.0))
    place(bg, P.tint(P.tree(int(H * 0.38), "tal", seed=406), ink), W * 0.05, gy + 8, anchor=(0.5, 1.0))
    dsc = 1.5 if v else 1.3
    dx0 = W * (0.5 if v else 0.52)
    head = (dx0 + 108 * dsc, gy - 175 * dsc)
    land = W * (0.04 if v else 0.08)
    deer_stand = spr("silhouette", spr("deer", 0, False))
    deer_jump = spr("silhouette", flip(spr("deer", 0, True)))
    deer_jump_nohorn = spr("silhouette", flip(P.deer2(run=True, antlers=False, seed=83)))
    deer_land = spr("silhouette", flip(P.deer2(antlers=False, seed=83)))
    items = [Item(deer_stand, scale=dsc, x=dx0, y=gy + 4, track=lambda t: dict(alpha=1.0 if t < lp else 0.0))]

    def jump(t):
        u = min(1, max(0, (t - lp) / 1.0))
        return dict(x=dx0 + (land - dx0) * u, y=gy + 4 - H * 0.26 * math.sin(math.pi * u), rot=-14 * math.cos(math.pi * u))
    items.append(Item(deer_jump_nohorn, scale=dsc, track=lambda t: dict(jump(t), alpha=1.0 if lp <= t < lp + 1.0 else 0.0)))
    items.append(Item(deer_land, scale=dsc, x=land, y=gy + 4, track=lambda t: dict(alpha=1.0 if t >= lp + 1.0 else 0.0)))
    items.append(Item(deer_jump, scale=0.01, x=-999, y=-999))  # keeps the antlered jump sprite cached (not shown)
    gsc = 1.25 if v else 1.05
    fin = (head[0] + W * 0.08, head[0] + W * 0.2, head[0] + W * 0.31) if not v else (head[0] + W * 0.1, head[0] + W * 0.25, head[0] + W * 0.4)
    for k in range(3):
        sil = spr("silhouette", spr("god", k))
        items.append(Item(sil, scale=gsc, bob=8, bob_speed=9, phase=k, track=lambda t, k=k: dict(
            x=kf(t, [(ru, W + 120 + k * 140), (gr, fin[k])], e=lambda u: 1 - (1 - u) ** 2), y=gy + 6,
            rot=kf(t, [(gr - 0.3, 6), (gr, -8)]) if t < lp else kf(t, [(lp, -8), (lp + 0.4, 10)]),
            moving=1 if ru < t < gr else 0)))
    pieces = [P.horn_piece(k) for k in range(4)]
    for k, pc in enumerate(pieces):
        px, py = head[0] + 8 + k * 18 * dsc, head[1] - 10 + (k % 2) * 16
        items.append(Item(pc, anchor=(0.5, 0.5), track=lambda t, k=k, px=px, py=py: dict(
            x=px + kf(t, [(lp, 0), (lp + 0.8, (k - 1.5) * 34)]), y=py + kf(t, [(lp, 0), (lp + 0.8, 40 + k * 10)]),
            rot=kf(t, [(lp, 0), (lp + 0.8, (k - 1.5) * 30)]), scale=dsc * kf(t, [(bk, 1.0), (bk + 0.4, 1.5), (bk + 0.8, 1.25)]),
            alpha=kf(t, [(lp + 0.05, 0), (lp + 0.25, 1)]))))
    if hook:
        items.append(card(hook, 0.0, W / 2, H * 0.17, size=84 if v else 72))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.08, cy=gy - H * 0.1))
    s.sfx = [(t, n, g) for t, n, g in [(ru, "whoosh", 0.4), (gr, "boom", 0.4), (lp, "whoosh", 0.6), (bk, "shimmer", 0.6), (bk, "boom", 0.5)] if 0 <= t < d]
    s.caption_y = H * 0.3 if v else H * 0.14
    return s


def horn_count(W, H, d, S, four_sub=None, three_sub=None, hook=None):
    v = V(W, H)
    bg = P.sky(W, H, (70, 30, 20), (30, 12, 10), seed=411)
    place(bg, P.text_plain("ॐ", size=int(min(W, H) * 0.7), fill=(100, 46, 28), stroke=0, glow_col=None), W / 2, H / 2, anchor=(0.5, 0.5))
    sc = 2.6 if v else 2.3
    y = H * (0.46 if v else 0.45)
    items = [Item(P.rays(), anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=y, rot=t * 5, alpha=0.7))]
    for k in range(4):
        items.append(pop(P.horn_piece(k), 0.3 + 0.35 * k, W / 2 + (k - 1.5) * W * (0.18 if v else 0.1), y, scale=sc))
    t4 = ctime(S, four_sub, d * 0.3) if four_sub else None
    t3 = ctime(S, three_sub, d * 0.7) if three_sub else None
    if t4 is not None:
        items.append(card("नेपाल महात्म्य | 4 टुकड़े", t4, W / 2, H * (0.2 if v else 0.17), size=60 if v else 54))
    if t3 is not None:
        items.append(card("कुछ परंपराएँ | 3 टुकड़े", t3, W / 2, H * (0.63 if v else 0.7), size=54 if v else 48, rot=2))
    if hook:
        items.append(card(hook, 0.0, W / 2, H * 0.17, size=84 if v else 72))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.06))
    s.sfx = [(0.3, "shimmer", 0.5)]
    s.caption_y = H * 0.82 if v else None
    return s


def shiva_divine(W, H, d, S, appear_at=0.4, gods=False, word=None, word_sub=None):
    """Mahadev appears in his divine form above the river, rays behind him."""
    v = V(W, H)
    gy = GY(W, H)
    bg = bg_forest(W, H, "dusk", seed=2).copy()
    a = appear_at
    sc = 1.4 if v else 1.1
    items = [Item(P.rays(color=(255, 236, 180)), anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=gy - 170 * sc, rot=t * 6, alpha=kf(t, [(a - 0.8, 0), (a, 1)]))),
             Item(P.sun(120, (255, 248, 220)), anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=gy - 170 * sc, scale=kf(t, [(a - 0.8, 0.3), (a, 1.5)]), alpha=0.7)),
             Item(spr("shiva_glow"), x=W / 2, y=gy + H * 0.01, scale=sc, wobble=0.5, track=lambda t: dict(alpha=kf(t, [(a - 0.2, 0), (a + 0.5, 1)])))]
    if gods:
        gsc = 0.8 if v else 0.62
        for k in range(3):
            x = W * ((0.14, 0.86, 0.72)[k] if v else (0.2, 0.3, 0.8)[k])
            items.append(Item(spr("god", k), x=x, y=gy + H * 0.02, scale=gsc, rot=-12 if x < W / 2 else 12))
    if word:
        t_w = ctime(S, word_sub, d * 0.4) if word_sub else d * 0.4
        items.append(pop(P.text_plain(word, size=150 if v else 130), t_w, W / 2, H * (0.12 if v else 0.13)))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.06, cy=H * 0.55))
    s.sfx = [(a, "shimmer", 0.6), (a + 0.2, "bell_hi", 0.4)]
    return s


def animals(W, H, d, S, mood="day", shiva=True, card_text=None, card_sub=None):
    """Pashupati: lord of all beings. Animals gather peacefully."""
    v = V(W, H)
    gy = GY(W, H)
    bg = bg_forest(W, H, mood, seed=3).copy()
    items = birds(W, H, 5, seed=21)
    if shiva:
        items.append(Item(P.rays(color=(255, 236, 180)), anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=gy - H * 0.25, rot=t * 5, alpha=0.8)))
        items.append(Item(spr("shiva_glow"), x=W / 2, y=gy - H * 0.02, scale=1.1 if v else 0.85, wobble=0.5))
    else:
        items.append(Item(P.rays(color=(255, 220, 150)), anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=gy - H * 0.3, rot=t * 4, alpha=0.7)))
        items.append(pop(spr("om", 150), 0.5, W / 2, gy - H * 0.3, alpha_to=0.85))
    if v:
        cast = [("elephant", 0.2, 0.0, 0.75), ("cow", 0.78, 0.0, 0.85), ("gdeer", 0.3, 0.1, 0.95), ("doe", 0.72, 0.1, 0.9)]
    else:
        cast = [("elephant", 0.14, 0.0, 0.75), ("cow", 0.32, 0.01, 0.75), ("gdeer", 0.7, 0.0, 0.8), ("doe", 0.86, 0.01, 0.75)]
    for k, (who, x, dy, s) in enumerate(cast):
        sp = {"elephant": P.elephant(), "cow": spr("cow"), "gdeer": flip(spr("gdeer", False, True)), "doe": flip(spr("doe", False))}[who]
        items.append(Item(sp, x=W * x, y=gy + H * dy, scale=s, wobble=0.8, phase=k))
    if card_text:
        items.append(card(card_text, ctime(S, card_sub, d * 0.4) if card_sub else 0.4, W / 2, H * (0.1 if v else 0.11), size=60 if v else 54))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.06, cy=H * 0.6))
    return s


def pieces_to_linga(W, H, d, S, at=None):
    v = V(W, H)
    gy = GY(W, H)
    bg = bg_forest(W, H, "dusk", seed=4).copy()
    a = at if at is not None else d * 0.45
    items = []
    xs = (0.2, 0.4, 0.6, 0.8)
    for k, x in enumerate(xs):
        tk = a + 0.45 * k
        items.append(Item(P.horn_piece(k), x=W * x, y=gy, anchor=(0.5, 1.0), scale=2.2 if v else 1.8, track=lambda t, tk=tk: dict(alpha=kf(t, [(tk, 1), (tk + 0.3, 0)]))))
        items.append(Item(spr("linga_glow"), x=W * x, y=gy + H * 0.01, scale=0.42 if v else 0.42, track=lambda t, tk=tk: dict(alpha=kf(t, [(tk, 0), (tk + 0.4, 1)]))))
        items.append(Item(P.sun(50, (255, 246, 210)), anchor=(0.5, 0.5), track=lambda t, tk=tk, x=x: dict(
            x=W * x, y=gy - H * 0.06, scale=kf(t, [(tk - 0.2, 0.2), (tk, 2.2), (tk + 0.5, 0.2)]), alpha=kf(t, [(tk - 0.21, 0), (tk - 0.2, 1), (tk + 0.5, 0)]))))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.06, cy=H * 0.6))
    s.sfx = [(a + 0.45 * k, "shimmer", 0.35) for k in range(4)]
    return s


def map_valley(W, H, d, S, many_at=0.4, gok_sub=None, pashu_sub=None, badge="लोक मान्यता", hook=None):
    """Paper map of the Kathmandu valley with the Bagmati, Gokarneshwar and Pashupatinath."""
    v = V(W, H)
    bg = P.map_bg(W, H, seed=421)
    rng = random.Random(422)
    icon = P.mountain_icon(60)
    for _ in range(26):  # hills around the valley rim
        a = rng.uniform(0, 2 * math.pi)
        place(bg, icon, W / 2 + math.cos(a) * W * 0.42 - 30, H / 2 + math.sin(a) * H * 0.4 - 20)
    pts = [(0.62, 0.08), (0.64, 0.22), (0.6, 0.36), (0.57, 0.52), (0.5, 0.66), (0.42, 0.8), (0.38, 0.94)]
    pts = [(W * x, H * y) for x, y in pts]
    place(bg, P.build(W, H, [P.cut([(x - 6, y) for x, y in pts] + [(x + 8, y) for x, y in pts[::-1]], (110, 150, 200), rough=0.6)],
                      seed=423, shadow=False, pad=0), 0, 0)
    rl = P.text_card("बागमती", size=40, ink=(60, 90, 140), paper=(238, 224, 190), border=None, shadow=False, seed=424)
    place(bg, rl, W * 0.36, H * 0.72, anchor=(0.5, 0.5))
    title = P.text_card("काठमांडू घाटी", size=60 if v else 54, ink=(120, 60, 30), paper=(238, 224, 190), border=None, shadow=False, seed=425)
    place(bg, title, W * (0.5 if v else 0.2), H * (0.12 if v else 0.14), anchor=(0.5, 0.5))
    items = []
    lg = P.glow(P.dot(10, (255, 236, 170)), (255, 190, 80), 24, 2.0)
    for k in range(9):
        x, y = W * rng.uniform(0.25, 0.75), H * rng.uniform(0.25, 0.8)
        items.append(pop(lg, many_at + 0.2 * k, x, y))
    gx, gy_ = W * 0.64, H * 0.24
    px, py = W * 0.57, H * 0.52
    if gok_sub is not None:
        items += S01._pin(gx, gy_, ctime(S, gok_sub, d * 0.3), "गोकर्णेश्वर", size=44 if v else 38)
    if pashu_sub is not None:
        items += S01._pin(px, py, ctime(S, pashu_sub, d * 0.7), "पशुपतिनाथ", size=48 if v else 42)
    if badge:
        b = P.text_card(badge, size=42 if v else 36, ink=(250, 230, 190), paper=(120, 30, 30), border=(230, 170, 60), seed=426)
        items.append(pop(b, 0.3, W * (0.5 if v else 0.82), H * (0.2 if v else 0.14)))
    if hook:
        items.append(card(hook, 0.0, W / 2, H * 0.17, size=84 if v else 72))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.05))
    s.caption_y = H * 0.88 if v else None
    return s


def _soil(W, H, gy):
    c = [P.cut(P.rect(0, 0, W + 40, H - gy + 40), (110, 74, 48))]
    rng = random.Random(431)
    for _ in range(40):
        x, y = rng.uniform(0, W), rng.uniform(30, H - gy)
        c.append(P.cut(P.ell(x, y, rng.uniform(6, 16), rng.uniform(4, 10), 14), (140, 100, 70), rough=0.6))
    c.append(P.cut(P.rect(0, 0, W + 40, 22), (110, 150, 70)))
    return P.build(W + 40, int(H - gy + 40), c, seed=432, shadow=False)


def buried(W, H, d, S, sink_at=None):
    """Ages pass: the linga sinks into the earth and grass grows over it."""
    v = V(W, H)
    gy = H * (0.6 if v else 0.66)
    bg = P.sky(W, H, (90, 140, 200), (240, 226, 200), seed=441)
    place(bg, P.mountains(int(W * 1.3), int(H * 0.35), 5, (150, 160, 196), seed=442, lo=0.1, hi=0.35), -W * 0.15, gy - H * 0.33)
    a = sink_at if sink_at is not None else d * 0.2
    lsc = 0.9 if v else 0.75
    items = [Item(P.sun(46, (255, 236, 170)), anchor=(0.5, 0.5), track=lambda t: dict(
        x=-W * 0.1 + ((t * 0.9) % 1.0) * W * 1.2, y=H * 0.2 - H * 0.1 * math.sin(math.pi * ((t * 0.9) % 1.0)))),
        Item(spr("linga_glow"), x=W / 2, scale=lsc, track=lambda t: dict(y=kf(t, [(a, gy + 30), (a + 2.6, gy + 30 + 330 * lsc + 80)]))),
        Item(_soil(W, H, gy), x=-20, y=gy, anchor=(0, 0))]
    mnd = P.mound(int(W * (0.5 if v else 0.3)), int(H * 0.06), (110, 150, 70), seed=443)
    items.append(Item(mnd, x=W / 2, y=gy + 22, anchor=(0.5, 1.0), track=lambda t: dict(alpha=kf(t, [(a + 2.0, 0), (a + 3.0, 1)]))))
    rng = random.Random(444)
    for k in range(10):
        x = W * rng.uniform(0.15, 0.85)
        tuft = P.build(50, 40, [P.cut([(0, 40), (10, 0), (18, 40)], (70, 130, 60)), P.cut([(14, 40), (26, 4), (34, 40)], (90, 150, 70)),
                                P.cut([(30, 40), (44, 8), (50, 40)], (70, 130, 60))], seed=445 + k, shadow=False)
        tk = a + 2.4 + 0.15 * k
        items.append(Item(tuft, x=x, y=gy + 24, track=lambda t, tk=tk: dict(scale=kf(t, [(tk, 0.01), (tk + 0.5, 1.2)]))))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.06, cy=gy))
    s.sfx = [(a, "boom", 0.3)]
    s.caption_y = H * 0.84 if v else None
    return s


def cow_scene(W, H, d, S, walk_at=None, milk_at=None, kama_at=None, herd_at=None, dig_at=None, reveal_at=None, hook=None, label=None):
    """A cow pours milk on a mound; a cowherd digs and the linga appears. Times: None = not in this scene
    (walk_at None means the cow is already standing on the mound)."""
    v = V(W, H)
    gy = GY(W, H)
    bg = bg_forest(W, H, "day", seed=5).copy()
    mx = W * (0.5 if v else 0.55)
    mh = H * 0.07
    place(bg, P.mound(int(W * (0.5 if v else 0.3)), int(mh * 1.6), (126, 160, 80), seed=451), mx, gy + H * 0.03, anchor=(0.5, 1.0))
    top = gy + H * 0.03 - mh * 1.6 * 0.98
    wk = walk_at if walk_at is not None else DONE
    mk = milk_at if milk_at is not None else NEVER
    ka = kama_at if kama_at is not None else NEVER
    hd = herd_at if herd_at is not None else NEVER
    dg = dig_at if dig_at is not None else NEVER
    rv = reveal_at if reveal_at is not None else NEVER
    csc = 1.15 if v else 0.95

    def cow_x(t):
        return kf(t, [(wk, -W * 0.2), (wk + 3.0, mx), (dg, mx), (dg + 1.2, mx - W * (0.3 if v else 0.24))], e=lambda u: u * u * (3 - 2 * u))
    cow_y = lambda t: top + 6 if abs(cow_x(t) - mx) < W * 0.05 else gy + H * 0.01  # noqa: E731
    items = [Item(P.rays(color=(255, 240, 190)), anchor=(0.5, 0.5), track=lambda t: dict(x=mx, y=top - H * 0.05, rot=t * 6, alpha=kf(t, [(rv - 0.3, 0), (rv + 0.3, 1)]))),
             Item(spr("linga_glow"), x=mx, y=top + 10, scale=0.55 if v else 0.45, track=lambda t: dict(
                 alpha=kf(t, [(rv, 0), (rv + 0.4, 1)]), scale=(0.55 if v else 0.45) * kf(t, [(rv, 0.2), (rv + 0.8, 1.0)])))]
    stream = P.milk_stream(int(52 * csc + 10))
    items.append(Item(stream, anchor=(0.5, 0.0), track=lambda t: dict(
        x=cow_x(t) - 5 * csc, y=cow_y(t) - 52 * csc, alpha=(kf(t, [(mk, 0), (mk + 0.4, 1)]) * (0.75 + 0.25 * math.sin(t * 9))) if t < dg else 0.0)))
    items.append(Item(spr("cow"), scale=csc, bob=4, bob_speed=7, track=lambda t: dict(x=cow_x(t), y=cow_y(t), moving=1 if wk < t < wk + 3 or dg < t < dg + 1.2 else 0)))
    items.append(Item(spr("holy_cow"), scale=csc, track=lambda t: dict(x=cow_x(t), y=cow_y(t), alpha=kf(t, [(ka, 0), (ka + 0.6, 1)]))))
    if ka < d:
        items.append(card("कामधेनु", ka + 0.3, mx, H * (0.3 if v else 0.2), size=70 if v else 62))
    gsc = 1.15 if v else 0.85

    def gw(t):
        x = kf(t, [(hd, W * 1.15), (hd + 2.5, mx + W * (0.3 if v else 0.22)), (dg, mx + W * (0.3 if v else 0.22)), (dg + 1.2, mx + W * (0.16 if v else 0.1))])
        dig = dg + 1.2 < t < rv
        rot = 10 * abs(math.sin((t - dg) * 5)) if dig else (kf(t, [(rv + 0.6, 0), (rv + 1.2, -12)]) if t > rv else 0)
        return dict(x=x, y=gy + H * 0.02, rot=rot, moving=1 if hd < t < hd + 2.5 else 0)
    items.append(Item(spr("gwala"), scale=gsc, bob=5, bob_speed=7, track=gw))
    if dg < d:
        rng = random.Random(452)
        for k in range(12):
            t0 = dg + 1.4 + k * 0.25
            dx, up = rng.uniform(-90, 90), rng.uniform(60, 130)
            items.append(Item(P.dot(7, (120, 84, 54)), anchor=(0.5, 0.5), track=lambda t, t0=t0, dx=dx, up=up: dict(
                x=mx + W * 0.04 + dx * min(1, max(0, (t - t0) / 0.6)),
                y=top + 10 - up * math.sin(math.pi * min(1, max(0, (t - t0) / 0.6))),
                alpha=1.0 if t0 < t < min(t0 + 0.6, rv) else 0.0)))
    if label:
        items.append(card(label, 0.4, W / 2, H * (0.12 if v else 0.13), size=60 if v else 54))
    if hook:
        items.append(card(hook, 0.0, W / 2, H * 0.17, size=84 if v else 72))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.06, cx=mx, cy=H * 0.6))
    s.sfx = [(t, n, g) for t, n, g in [(ka, "shimmer", 0.5), (rv, "shimmer", 0.6), (rv, "bell_hi", 0.4)] if 0 <= t < d]
    return s


def linga_puja(W, H, d, S, devotees=False, label=None, label_at=0.5):
    v = V(W, H)
    bg = P.sky(W, H, (46, 26, 22), (120, 66, 40), seed=461)
    place(bg, P.build(W, int(H * 0.3), [P.cut(P.rect(0, 0, W, H * 0.3), (80, 52, 38))], seed=462, shadow=False, pad=0), 0, H * 0.7)
    ly = H * (0.62 if v else 0.8)
    lsc = 1.6 if v else 1.35
    items = [Item(P.rays(color=(255, 210, 140)), anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=ly - 200 * lsc, rot=t * 3, alpha=0.5)),
             Item(spr("linga"), x=W / 2, y=ly, scale=lsc)]
    for k, x in enumerate((0.14, 0.86) if not v else (0.12, 0.88)):
        items.append(Item(spr("diya"), x=W * x, y=ly, anchor=(0.5, 1.0), scale=1.2, wobble=2.5, phase=k))
    items += petals(W, H, 22, seed=13)
    if devotees:
        for k in range(5):
            sil = P.tint(spr("fig", tuple(dict(robe=(200, 100, 40), crown=None).items()), 30 + k), (30, 16, 14))
            x = W * ((0.1 + 0.2 * k) if v else (0.08 + 0.21 * k))
            items.append(Item(sil, x=x, y=H * 1.12, scale=1.4 if v else 1.0, wobble=0.6, phase=k, rot=-6 if k % 2 else 6))
    if label:
        items.append(card(label, label_at, W / 2, H * (0.16 if v else 0.13), size=62 if v else 54))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.08, cy=ly - H * 0.15))
    s.sfx = [(0.2, "bell", 0.35)]
    s.caption_y = H * 0.82 if v else None
    return s


def temple(W, H, d, S, hook=None, **kw):
    """Story 01's Pashupatinath temple scene, with an optional big hook card for Shorts."""
    s = pashupati(W, H, d, S, **kw)
    if hook:
        s.items.append(card(hook, 0.0, W / 2, H * 0.17, size=84 if V(W, H) else 72))
    return s

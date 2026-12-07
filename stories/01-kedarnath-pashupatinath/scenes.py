"""Scene templates for story 01. Every builder works for 16:9 (1920x1080) and 9:16 (1080x1920).

A builder gets (W, H, d, S, **options) where d is the scene length in seconds and S the narration
segments of that scene with times relative to the scene start. It returns a Scene; sound effects
go in scene.sfx as (time, name, gain).
"""
import functools
import math
import random

import paper as P
import cartoon as C
from engine import Item, Scene, kf, paste

lin = lambda u: u  # noqa: E731
GOLD = (255, 214, 110)
PANDAVAS = [dict(robe=(246, 240, 226), crown=P.GOLD), dict(robe=(232, 128, 30), crown=P.GOLD, gada=True),
            dict(robe=(60, 92, 170), crown=P.GOLD), dict(robe=(70, 140, 90), crown=P.GOLD),
            dict(robe=(204, 160, 40), crown=P.GOLD)]
NAMES = ["yudhishthira", "bhima", "arjuna", "nakula", "sahadeva"]
BROWNS = [(150, 95, 60), (120, 80, 55), (175, 130, 85), (95, 70, 55), (160, 110, 70), (135, 100, 80)]


# ---------------------------------------------------------------- cached sprites

@functools.lru_cache(None)
def spr(name, *a):
    """2D cartoon characters (sized like the old paper sprites so the scene layouts still fit) on paper-cut sets."""
    if name == "cow":
        k = a[0]
        c = C.cow(k) if k % 3 else C.bovine(body=BROWNS[k % 6], bull=True, seed=k)
        return C.scaled(c, 270 / c.w)
    if name == "white_bull":
        c = C.bull()
        return C.scaled(c, 270 / c.w)
    if name == "holy_bull":
        return P.glow(spr("white_bull"), GOLD, radius=46, strength=2.0)
    if name == "tri":
        return P.glow(P.trishul(), (255, 220, 140), radius=50, strength=1.6)
    if name in ("pandava", "silhouette", "pandava_pray", "pandava_sad"):
        k = a[0]
        mood = {"silhouette": "sad", "pandava_sad": "sad"}.get(name, "smile")
        c = C.pandava(NAMES[k], mood=mood, **({"prop": "pray"} if name == "pandava_pray" else {}))
        return C.scaled(c, 340 / c.h)
    if name == "mahadev":
        c = C.mahadev(prop=a[0] if a else "trishul")
        return P.glow(C.scaled(c, 340 / c.h), (255, 225, 150), radius=40, strength=1.5)
    if name == "giant_bhima":
        c = C.giant_bhima()
        return C.scaled(c, 710 / 540)  # foot span matches the old giant (feet 710 apart)
    if name == "deer":
        c = C.deer()
        return C.scaled(c, 300 / c.w)
    if name == "om":
        return P.text_plain("ॐ", size=a[0], kind="serif", fill=(255, 236, 170), stroke=4, stroke_fill=(150, 80, 20))
    return getattr(P, name)(*a)


def place(bg, s, x, y, anchor=(0, 0)):
    paste(bg, s.img, int(x - s.pad - s.w * anchor[0]), int(y - s.pad - s.h * anchor[1]))


def ctime(S, sub, default=0.0):
    for seg in S:
        for text, a, b in seg["chunks"]:
            if sub in text:
                return a
    return default


def st(S, i, default=0.0):
    return S[i]["start"] if 0 <= i < len(S) else default


def snow(W, H, n=50, seed=3):
    rng = random.Random(seed)
    items = []
    for _ in range(n):
        x0, y0, v, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(40, 110), rng.choice([2, 3, 3, 4])
        items.append(Item(spr("dot", r), anchor=(0.5, 0.5), alpha=0.85, track=lambda t, x0=x0, y0=y0, v=v: dict(
            x=x0 + 18 * math.sin(t * 0.8 + x0), y=(y0 + v * t) % (H + 20) - 10)))
    return items


def card(text, t_in, x, y, size=80, from_y=-300, rot=-2, **kw):
    c = P.text_card(text, size=size, **kw)
    return Item(c, anchor=(0.5, 0.5), wobble=0.6, phase=t_in, track=lambda t: dict(
        x=x, y=kf(t, [(t_in, from_y), (t_in + 0.6, y + 20), (t_in + 0.75, y)]), rot=kf(t, [(t_in, rot * 4), (t_in + 0.75, rot)]),
        alpha=1.0 if t >= t_in else 0.0))


def pop(s, t_in, x, y, peak=1.08, alpha_to=1.0, scale=1.0):
    return Item(s, anchor=(0.5, 0.5), track=lambda t: dict(
        x=x, y=y, scale=scale * kf(t, [(t_in, 0.4), (t_in + 0.35, peak), (t_in + 0.55, 1.0)]),
        alpha=kf(t, [(t_in, 0), (t_in + 0.2, alpha_to)])))


def zoom_cam(W, H, d, z0=1.0, z1=1.08, cx=None, cy=None, cx1=None, cy1=None):
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    cx1 = cx if cx1 is None else cx1
    cy1 = cy if cy1 is None else cy1
    return lambda t: (kf(t, [(0, z0), (d, z1)]), kf(t, [(0, cx), (d, cx1)]), kf(t, [(0, cy), (d, cy1)]))


def V(W, H):
    return H > W


# ---------------------------------------------------------------- backgrounds

@functools.lru_cache(None)
def bg_snowy(W, H):
    bg = P.sky(W, H, (60, 90, 150), (246, 206, 190), mid=(170, 160, 200), seed=101)
    place(bg, P.sun(60, (255, 230, 170)), W * 0.78, H * 0.22, anchor=(0.5, 0.5))
    place(bg, P.mountains(int(W * 1.3), int(H * 0.55), 4, (176, 182, 214), seed=102, lo=0.05, hi=0.25), -W * 0.15, H * 0.2)
    place(bg, P.mountains(int(W * 1.3), int(H * 0.5), 5, (130, 138, 180), seed=103, lo=0.2, hi=0.4, snow_col=(240, 242, 248)), -W * 0.15, H * 0.36)
    return bg


@functools.lru_cache(None)
def bg_meadow(W, H, seed=0, sun_x=0.75):
    bg = P.sky(W, H, (52, 72, 130), (250, 204, 150), mid=(232, 152, 128), seed=seed + 3)
    place(bg, P.sun(70), W * sun_x, H * 0.33, anchor=(0.5, 0.5))
    place(bg, P.mountains(int(W * 1.3), int(H * 0.37), 4, (150, 150, 190), seed=seed + 1, lo=0.1, hi=0.3), -W * 0.15, H * 0.29)
    place(bg, P.mountains(int(W * 1.3), int(H * 0.38), 5, (100, 108, 152), seed=seed + 2, lo=0.25, hi=0.45, snow_col=(232, 232, 240)), -W * 0.15, H * 0.385)
    place(bg, P.hill(W + 40, int(H * 0.47), (98, 138, 72), seed=seed + 4, base=0.12, amp=0.06), -20, H * 0.615)
    place(bg, P.hill(W + 40, int(H * 0.32), (128, 165, 82), seed=seed + 5, base=0.08, amp=0.04, waves=1.3), -20, H * 0.76)
    return bg


@functools.lru_cache(None)
def bg_dusk_river(W, H):
    bg = P.sky(W, H, (40, 30, 80), (250, 150, 90), mid=(180, 80, 110), seed=111)
    place(bg, P.sun(80, (255, 170, 100)), W * 0.25, H * 0.42, anchor=(0.5, 0.5))
    place(bg, P.mountains(int(W * 1.3), int(H * 0.4), 5, (110, 80, 120), seed=112, lo=0.2, hi=0.5, snow_col=(220, 200, 220)), -W * 0.15, H * 0.3)
    place(bg, P.hill(W + 40, int(H * 0.4), (60, 70, 60), seed=113, base=0.15, amp=0.05), -20, H * 0.5)
    river = P.sky(W, int(H * 0.2), (60, 70, 120), (110, 90, 140), seed=114)
    bg.alpha_composite(river, (0, int(H * 0.8)))
    return bg


@functools.lru_cache(None)
def bg_night(W, H):
    bg = P.stars(P.sky(W, H, (10, 10, 36), (70, 44, 96), seed=14), n=int(W * H / 13000))
    place(bg, P.moon(70, sky_col=(14, 14, 42)), W * 0.78, H * 0.18, anchor=(0.5, 0.5))
    place(bg, P.mountains(int(W * 1.3), int(H * 0.4), 4, (44, 38, 80), seed=41, lo=0.1, hi=0.3, snow_col=(150, 150, 190)), -W * 0.15, H * 0.55)
    place(bg, P.hill(W + 40, int(H * 0.26), (22, 18, 42), seed=42, base=0.1, amp=0.05), -20, H * 0.78)
    return bg


# ---------------------------------------------------------------- places

def kedarnath(W, H, d, S, label=None, label_at=0.6, hook=None):
    v = V(W, H)
    bg = bg_snowy(W, H).copy()
    place(bg, P.hill(W + 40, int(H * 0.4), (236, 238, 246), seed=104, base=0.12, amp=0.03), -20, H * 0.7)
    sc = 1.15 if v else 0.95
    items = [Item(spr("kedar_temple"), x=W / 2, y=H * (0.8 if v else 0.79), scale=sc)]
    items += snow(W, H)
    if label:
        items.append(card(label, label_at, W / 2, H * (0.12 if v else 0.13), size=64 if v else 58))
    if hook:
        items.append(card(hook, 0.0, W / 2, H * 0.17, size=84 if v else 72))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.1, cy=H * 0.62))
    s.caption_y = H * 0.765 if v else None
    return s


def pashupati(W, H, d, S, label="पशुपतिनाथ | काठमांडू", note_sub=None, note=None):
    v = V(W, H)
    bg = bg_dusk_river(W, H).copy()
    items = [Item(spr("pashupati_temple"), x=W / 2, y=H * 0.8, scale=1.2 if v else 0.95)]
    rng = random.Random(7)
    for k in range(9 if v else 14):
        x0 = rng.uniform(0, W)
        y = H * rng.uniform(0.83, 0.97)
        sp = rng.uniform(8, 22)
        items.append(Item(spr("diya"), anchor=(0.5, 0.8), scale=rng.uniform(0.45, 0.75), phase=k, wobble=3,
                          track=lambda t, x0=x0, y=y, sp=sp: dict(x=(x0 + sp * t) % (W + 60) - 30, y=y + 4 * math.sin(t * 1.5 + x0))))
    items.append(Item(spr("boat"), x=W * 0.15, y=H * 0.93, scale=1.0, wobble=2))
    if label:
        items.append(card(label, 0.5, W / 2, H * (0.12 if v else 0.13), size=60 if v else 54))
    if note_sub and note:
        items.append(card(note, ctime(S, note_sub, d * 0.6), W * (0.5 if v else 0.78), H * (0.3 if v else 0.34), size=48 if v else 42, rot=3))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.08, cy=H * 0.6))
    return s


def split(W, H, d, S, title=None, sub=None, sub_at=None, labels=None, labels_at=None, link_at=None, hook=None):
    """Kedarnath left / Pashupatinath right, torn-paper divide, optional golden link."""
    v = V(W, H)
    bg = P.sky(W, H, (30, 30, 70), (220, 150, 120), seed=121)
    left = bg_snowy(W, H).crop((int(W * 0.25), 0, int(W * 0.75), H))
    right = bg_dusk_river(W, H).crop((int(W * 0.25), 0, int(W * 0.75), H))
    bg.alpha_composite(left, (0, 0))
    bg.alpha_composite(right, (W // 2, 0))
    tear = P.build(40, H, [P.cut([(18, 0), (24, H), (16, H), (12, 0)], (250, 244, 228), rough=3)], seed=122)
    place(bg, tear, W / 2, 0, anchor=(0.5, 0))
    sc = 0.62 if v else 0.66
    ty = H * (0.62 if v else 0.86)
    items = [Item(spr("kedar_temple"), x=W * 0.25, y=ty, scale=sc), Item(spr("pashupati_temple"), x=W * 0.75, y=ty, scale=sc)]
    if link_at is not None:
        line = P.build(int(W * 0.44), 24, [P.cut(P.rect(0, 6, W * 0.44, 18), GOLD, rough=0.5)], seed=123, shadow=False)
        line = P.glow(line, (255, 200, 90), radius=20, strength=1.6)
        items.append(Item(line, anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=ty - H * (0.12 if v else 0.2),
                                                                         alpha=kf(t, [(link_at, 0), (link_at + 0.6, 1)]),
                                                                         scale=kf(t, [(link_at, 0.1), (link_at + 0.6, 1.0)]))))
        items.append(pop(spr("om", 110), link_at + 0.4, W / 2, ty - H * (0.12 if v else 0.2)))
    if labels:
        la = labels_at or 0.5
        items.append(card(labels[0], la, W * 0.25, ty + H * (0.06 if v else -0.62), size=56 if v else 50))
        items.append(card(labels[1], la + 0.4, W * 0.75, ty + H * (0.06 if v else -0.62), size=56 if v else 50, rot=2))
    if title:
        items.append(card(title, 0.2, W / 2, H * (0.14 if v else 0.14), size=78 if v else 70))
    if sub:
        items.append(pop(P.text_plain(sub, size=74 if v else 66), sub_at if sub_at is not None else d * 0.5, W / 2, H * (0.3 if v else 0.32)))
    if hook:
        items.append(card(hook, 0.0, W / 2, H * 0.16, size=84 if v else 72))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.05))
    s.caption_y = H * 0.78 if v else None
    return s


def scroll(W, H, d, S, text="द्वापर युग", sub="महाभारत काल"):
    bg = P.sky(W, H, (70, 30, 20), (30, 12, 10), seed=131)
    place(bg, P.text_plain("ॐ", size=int(min(W, H) * 0.7), fill=(110, 50, 30), stroke=0, glow_col=None), W / 2, H / 2, anchor=(0.5, 0.5))
    rw = int(min(W, H) * 0.75)
    paper = P.text_card(text + "\n" + sub, size=110, ink=(110, 20, 20), paper=(246, 232, 200), border=None, maxw=rw - 100,
                        padx=int((rw - 0) * 0.12), pady=60, seed=132)
    rod = P.scroll_rod(paper.w + 60)
    items = [
        Item(paper, anchor=(0.5, 0.5), x=W / 2, y=H / 2, track=lambda t: dict(alpha=kf(t, [(0.2, 0), (0.9, 1)]), scale=kf(t, [(0.2, 0.9), (0.9, 1.0)]))),
        Item(rod, anchor=(0.5, 0.5), x=W / 2, track=lambda t: dict(y=kf(t, [(0.1, H / 2), (0.9, H / 2 - paper.h / 2 - 10)]))),
        Item(rod, anchor=(0.5, 0.5), x=W / 2, track=lambda t: dict(y=kf(t, [(0.1, H / 2), (0.9, H / 2 + paper.h / 2 + 10)]))),
    ]
    s = Scene(d, bg, items, captions=False, camera=zoom_cam(W, H, d, 1.0, 1.06))
    s.sfx = [(0.1, "whoosh", 0.4)]
    return s


def battlefield(W, H, d, S):
    v = V(W, H)
    bg = P.sky(W, H, (40, 10, 22), (240, 122, 52), mid=(150, 42, 32), seed=11)
    place(bg, P.sun(170, (255, 150, 90)), W * 0.5, H * 0.6, anchor=(0.5, 0.5))
    place(bg, P.battlefield(int(W * 1.2), int(H * 0.34)), -W * 0.1, H * 0.67)
    items = [Item(P.cloud(380, color=(60, 30, 30), seed=9 + k), alpha=0.55, track=lambda t, k=k: dict(x=-200 + k * W * 0.4 + 22 * t, y=H * (0.25 + 0.08 * k)))
             for k in range(3)]
    for k in range(5):
        x = W * (0.32 + 0.09 * k) if not v else W * (0.18 + 0.16 * k)
        items.append(Item(spr("silhouette", k, (24, 12, 16)), x=x, y=H * 0.9, scale=1.0 if v else 0.9, rot=-4 if k % 2 else 3,
                          wobble=0.6, phase=k))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.12, cy=H * 0.62))
    return s


def mahadev_glow(W, H, d, S, text="देवों के देव, महादेव", text_sub="देवों"):
    v = V(W, H)
    bg = P.sky(W, H, (14, 14, 46), (120, 70, 120), seed=141)
    bg = P.stars(bg, n=int(W * H / 16000))
    front = P.mountains(int(W * 1.3), int(H * 0.5), 4, (40, 36, 80), seed=142, lo=0.1, hi=0.3, snow_col=(170, 170, 210))
    t_in = ctime(S, text_sub, d * 0.55)
    items = [
        Item(P.rays(), anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=H * 0.5, rot=t * 6, alpha=kf(t, [(t_in - 1.2, 0), (t_in, 0.9)]))),
        Item(spr("mahadev"), anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=kf(t, [(0, H * 0.95), (t_in, H * 0.58)]), scale=2.0 if v else 1.45,
                                                                     alpha=kf(t, [(0, 0), (1.0, 1)]))),
        Item(front, x=W / 2, y=H, anchor=(0.5, 1.0)),
        pop(P.text_plain(text, size=92 if v else 84), t_in, W / 2, H * (0.2 if v else 0.16)),
    ]
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.06))
    s.sfx = [(t_in, "shimmer", 0.6), (t_in, "bell_hi", 0.4)]
    s.caption_y = H * 0.765 if v else None
    return s


def palace_leave(W, H, d, S):
    v = V(W, H)
    bg = P.sky(W, H, (110, 160, 220), (250, 224, 180), seed=151)
    place(bg, P.mountains(int(W * 1.3), int(H * 0.35), 5, (160, 170, 200), seed=152, lo=0.2, hi=0.4), -W * 0.15, H * 0.4)
    place(bg, P.palace(), W * (0.3 if not v else 0.5), H * 0.72, anchor=(0.5, 1.0))
    place(bg, P.hill(W + 40, int(H * 0.35), (190, 150, 100), seed=153, base=0.1, amp=0.02), -20, H * 0.7)
    items = []
    for k in range(5):
        items.append(Item(spr("pandava", k), scale=0.95 if v else 0.85, bob=6, bob_speed=7, phase=k, track=lambda t, k=k: dict(
            x=kf(t, [(0, W * 0.3 - k * 95), (d, W * 1.05 - k * 95)], e=lin), y=H * 0.93)))
    return Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.05, 1.1))


def kashi(W, H, d, S):
    v = V(W, H)
    bg = P.sky(W, H, (40, 30, 80), (250, 160, 100), mid=(190, 90, 110), seed=161)
    place(bg, P.sun(90, (255, 170, 100)), W * 0.7, H * 0.36, anchor=(0.5, 0.5))
    rng = random.Random(162)
    base = H * 0.62
    x = -40
    while x < W + 40:
        w = rng.uniform(90, 170)
        h = rng.uniform(H * 0.1, H * 0.2)
        col = rng.choice([(214, 150, 100), (200, 120, 80), (230, 190, 140), (190, 140, 120)])
        b = P.build(int(w), int(h), [P.cut(P.rect(0, 0, w, h), col)] + [P.cut(P.rect(w * 0.2 + j * w * 0.3, h * 0.25, w * 0.32 + j * w * 0.3, h * 0.6), P.shade(col, 0.6)) for j in range(2)], seed=int(x) % 97 + 1)
        place(bg, b, x, base - h)
        if rng.random() < 0.35:
            place(bg, P.shikhara(int(h * 1.3), col, seed=int(x) % 50 + 3), x + w / 2, base - h + 6, anchor=(0.5, 1.0))
        x += w - 6
    for k in range(9):
        c = (200, 176, 140) if k % 2 else (184, 160, 126)
        y = base + k * H * 0.022
        bg.alpha_composite(P.sky(W, int(H * 0.024), c, P.shade(c, 0.9), seed=170 + k), (0, int(y)))
    bg.alpha_composite(P.sky(W, int(H - base - H * 0.2), (90, 80, 140), (60, 60, 110), seed=180), (0, int(base + H * 0.2)))
    items = []
    for k in range(10):
        x0 = rng.uniform(0, W)
        items.append(Item(spr("diya"), anchor=(0.5, 0.8), scale=0.55, wobble=3, phase=k,
                          track=lambda t, x0=x0, k=k: dict(x=(x0 + 12 * t) % W, y=H * (0.86 + 0.025 * (k % 4)))))
    items.append(Item(spr("boat"), wobble=2, track=lambda t: dict(x=W * 0.2 + 15 * t, y=H * 0.94)))
    for k in range(5):
        items.append(Item(spr("silhouette", k, (40, 24, 30)), x=W * (0.55 + 0.05 * k), y=base + H * 0.14, scale=0.5, wobble=0.6, phase=k))
    items.append(card("काशी", 0.5, W / 2, H * (0.12 if v else 0.13), size=64))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.08, cy=H * 0.6))
    s.caption_y = H * 0.765 if v else None
    return s


def _map_items(W, H, path, t0, t1, n=40):
    items = []
    for i in range(n):
        u = i / (n - 1)
        k = min(len(path) - 2, int(u * (len(path) - 1)))
        f = u * (len(path) - 1) - k
        x = path[k][0] + (path[k + 1][0] - path[k][0]) * f
        y = path[k][1] + (path[k + 1][1] - path[k][1]) * f
        ti = t0 + (t1 - t0) * u
        items.append(Item(spr("dot", 6, (170, 40, 30)), anchor=(0.5, 0.5), x=x, y=y, track=lambda t, ti=ti: dict(alpha=1.0 if t >= ti else 0.0)))
    return items


def _pin(x, y, t_in, label, size=44, below=False):
    out = [Item(spr("pin"), anchor=(0.5, 1.0), x=x, y=y, track=lambda t: dict(
        y=kf(t, [(t_in, y - 120), (t_in + 0.35, y)]), alpha=1.0 if t >= t_in else 0.0))]
    if label:
        lc = P.text_card(label, size=size, padx=20, pady=10, seed=hash(label) % 100)
        out.append(Item(lc, anchor=(0.5, 0.0 if below else 1.0), x=x, y=y + (14 if below else -96), track=lambda t: dict(
            alpha=kf(t, [(t_in + 0.25, 0), (t_in + 0.5, 1)]), scale=kf(t, [(t_in + 0.25, 0.6), (t_in + 0.5, 1)]))))
    return out


@functools.lru_cache(None)
def bg_map(W, H, kind):
    bg = P.map_bg(W, H)
    rng = random.Random(191)
    icon = P.mountain_icon(70)
    if kind == "kashi":
        for _ in range(26):
            place(bg, icon, rng.uniform(0.05, 0.75) * W, rng.uniform(0.06, 0.32) * H)
        return bg
    if kind == "nepal":
        for _ in range(34):
            x = rng.uniform(0.05, 0.95)
            place(bg, icon, x * W, (0.2 + 0.25 * x + rng.uniform(-0.06, 0.06)) * H)
        return bg
    for _ in range(30):
        place(bg, icon, rng.uniform(0.05, 0.9) * W, rng.uniform(0.06, 0.9) * H)
    return bg


def map_kashi(W, H, d, S):
    v = V(W, H)
    bg = bg_map(W, H, "kashi").copy()
    kx, ky = W * 0.78, H * (0.78 if v else 0.75)
    gx, gy = W * 0.25, H * (0.25 if v else 0.3)
    river = P.build(W, H, [P.cut([(W * (0.95 - 0.8 * u), H * (0.86 - 0.62 * u) + 40 * math.sin(u * 9)) for u in [i / 30 for i in range(31)]] +
                                 [(W * (0.95 - 0.8 * u) + 10, H * (0.86 - 0.62 * u) + 40 * math.sin(u * 9) + 10) for u in [i / 30 for i in range(30, -1, -1)]],
                                 (110, 150, 200), rough=0.6)], seed=192, shadow=False, pad=0)
    place(bg, river, 0, 0)
    t_go = st(S, 2, d * 0.4)
    t_hide = ctime(S, "गुप्तकाशी", d * 0.75)
    path = [(kx, ky), (W * 0.62, H * 0.6), (W * 0.48, H * 0.52), (W * 0.36, H * 0.4), (gx, gy)]
    items = _pin(kx, ky, 0.3, "काशी")
    items += _map_items(W, H, path, t_go, t_hide - 0.3)
    items.append(Item(P.glow(P.dot(14, (255, 230, 150)), (255, 200, 90), 30, 1.8), anchor=(0.5, 0.5), track=lambda t: dict(
        x=kf(t, [(t_go, kx), (t_hide - 0.3, gx)]), y=kf(t, [(t_go, ky), (t_hide - 0.3, gy)]), alpha=kf(t, [(t_go - 0.3, 0), (t_go, 1), (t_hide, 1), (t_hide + 0.8, 0)]))))
    items += _pin(gx, gy, t_hide, "गुप्तकाशी")
    t_mean = ctime(S, "छिपी", d * 0.9)
    items.append(card("गुप्तकाशी = छिपी हुई काशी", t_mean, W / 2, H * (0.55 if v else 0.6), size=60 if v else 56))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.05))
    s.caption_y = H * 0.9 if v else None
    return s


def pandavas_climb(W, H, d, S):
    v = V(W, H)
    bg = bg_snowy(W, H).copy()
    slope = P.build(W + 80, int(H * 0.5), [P.cut([(0, H * 0.5), (0, H * 0.4), (W + 80, H * 0.05), (W + 80, H * 0.5)], (230, 234, 244))], seed=201)
    place(bg, slope, -40, H * 0.5)
    items = []
    for k in range(5):
        def tr(t, k=k):
            u = min(1, max(0, t / d))
            x = W * (0.02 + 0.75 * u) - k * W * (0.07 if not v else 0.12)
            y = H * 0.5 + H * (0.4 - 0.35 * (x + 40) / (W + 80)) + H * 0.03
            return dict(x=x, y=y)
        items.append(Item(spr("pandava", k), scale=0.8 if v else 0.62, bob=5, bob_speed=6, phase=k, track=tr))
    items += snow(W, H, 70)
    return Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.05, 1.12, cy=H * 0.6))


def bull_join(W, H, d, S, orb_at=0.0, become_at=None, hook=None):
    v = V(W, H)
    bg = bg_meadow(W, H, 30, sun_x=0.25).copy()
    b0 = become_at if become_at is not None else d * 0.4
    f0, f1 = b0 - 0.3, b0 + 0.6
    gy = H * (0.885 if v else 0.86)
    items = []
    for k, (x, s) in enumerate([(0.72, 0.9), (0.86, 0.95), (0.8, 1.1), (0.94, 1.05)]):
        items.append(Item(P.flip(spr("cow", k)), x=W * x, y=gy - H * 0.04 + (k % 2) * H * 0.07, scale=s * (1 if v else 0.85), wobble=1.1, phase=k))
    bx0, bx1 = W * 0.3, W * 0.6
    bull_tr = lambda t: dict(x=kf(t, [(f1, bx0), (min(d, f1 + 3.5), bx1)]), y=gy, moving=1 if f1 < t < f1 + 3.4 else 0)  # noqa: E731
    sc = 1.0 if v else 0.9
    items.append(Item(spr("holy_bull"), scale=sc, bob=6, bob_speed=7, track=lambda t: dict(bull_tr(t), alpha=kf(t, [(f0, 0), (f1, 1), (f1 + 1.5, 1), (f1 + 3, 0)]))))
    items.append(Item(spr("white_bull"), scale=sc, bob=6, bob_speed=7, track=lambda t: dict(bull_tr(t), alpha=kf(t, [(f1 + 1.0, 0), (f1 + 2.5, 1)]))))
    orb = P.sun(46, (255, 236, 170))
    items.append(Item(orb, anchor=(0.5, 0.5), track=lambda t: dict(
        x=kf(t, [(orb_at, W * 0.55), (f0, bx0)]), y=kf(t, [(orb_at, H * 0.12), (f0, gy - 90)]),
        scale=kf(t, [(orb_at, 0.8), (f0, 1.0), (f1, 4.0)]), alpha=kf(t, [(orb_at, 0), (orb_at + 0.3, 1), (f0, 1), (f1, 0)]))))
    if hook:
        items.append(card(hook, 0.0, W / 2, H * 0.17, size=84 if v else 72))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.1, cx=W * 0.5, cx1=W * 0.55, cy=H * 0.65))
    s.sfx = [(b0, "shimmer", 0.6)]
    s.caption_y = H * 0.56 if v else None
    return s


def bhima(W, H, d, S, grow_i=0, pass_i=1, bull_i=2, reveal_i=3):
    v = V(W, H)
    bg = P.sky(W, H, (88, 140, 204), (246, 216, 172), seed=13)
    place(bg, P.mountains(int(W * 1.3), int(H * 0.4), 4, (150, 155, 196), seed=31, lo=0.08, hi=0.3), -W * 0.15, H * 0.29)
    place(bg, P.hill(W + 40, int(H * 0.37), (120, 160, 80), seed=32, base=0.05, amp=0.02), -20, H * 0.67)
    sc = 0.8 if v else 0.62
    foot_y = H * (0.615 if v else 0.83)
    half = 355 * sc
    hw = int(620 * sc / 0.8)
    hill_l = P.mound(hw, int(H * 0.45), (88, 128, 64), seed=33, peak=0.5)
    hill_r = P.mound(hw, int(H * 0.45), (98, 138, 70), seed=34, peak=0.5)
    g0 = st(S, grow_i)
    g1 = g0 + 1.6
    p0 = st(S, pass_i)
    b0 = st(S, bull_i)
    stop = ctime([S[bull_i]], S[bull_i]["chunks"][-1][0], b0 + 1.5) if bull_i < len(S) else b0 + 1.5
    r0 = st(S, reveal_i, d - 1.5)
    cow_y = H * (0.94 if v else 0.97)
    csc = 0.8 if v else 0.6
    items = [
        Item(P.sun(120, (255, 240, 200)), anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=foot_y - H * 0.1, scale=kf(t, [(g0, 0.2), (g1, 3.5)]),
                                                                                  alpha=kf(t, [(g0 - 0.01, 0), (g0, 0.9), (g1, 0.0)]))),
        Item(spr("pandava", 1), x=W / 2, y=cow_y - 10, scale=0.7 if v else 0.55, track=lambda t: dict(alpha=kf(t, [(g0, 1), (g0 + 0.3, 0)]))),
        Item(spr("giant_bhima"), anchor=(0.5, 1430 / 1450), wobble=0.4, track=lambda t: dict(
            x=W / 2, y=foot_y, scale=kf(t, [(g0, 0.08), (g1, sc)]), alpha=kf(t, [(g0, 0), (g0 + 0.3, 1)]))),
        Item(hill_l, x=W / 2 - half, y=foot_y - 8, anchor=(0.5, 0)),
        Item(hill_r, x=W / 2 + half, y=foot_y - 8, anchor=(0.5, 0)),
    ]
    for k in range(5):
        t0 = p0 - 0.2 + k * 0.42
        items.append(Item(spr("cow", k), scale=csc, bob=6, bob_speed=8, phase=k, wobble=1.0, track=lambda t, t0=t0, k=k: dict(
            x=kf(t, [(t0, W * 0.04 + k * 40), (t0 + 3.0, W + 200)], e=lambda u: u * u * (3 - 2 * u)), y=cow_y - (k % 2) * 16,
            moving=1 if t0 < t < t0 + 3 else 0)))
    bx = lambda t: kf(t, [(b0 - 0.3, -200), (stop, W / 2)], e=lambda u: 1 - (1 - u) ** 2)  # noqa: E731
    bsc = 0.95 if v else 0.75
    items.append(Item(spr("white_bull"), scale=bsc, bob=6, bob_speed=8, track=lambda t: dict(x=bx(t), y=cow_y + 8, moving=1 if t < stop - 0.1 else 0)))
    items.append(Item(spr("holy_bull"), scale=bsc, track=lambda t: dict(x=bx(t), y=cow_y + 8, alpha=kf(t, [(r0, 0), (r0 + 0.5, 1)]))))
    items.append(Item(spr("tri"), anchor=(0.5, 1.0), track=lambda t: dict(
        x=W / 2, y=kf(t, [(r0, cow_y - 100), (r0 + 0.8, cow_y - 190 * bsc - 30)]), scale=0.55 if v else 0.42, alpha=kf(t, [(r0 + 0.1, 0), (r0 + 0.7, 1)]))))

    zc = 1.3 if v else 1.35

    def cam(t):
        z = kf(t, [(0, 1.0), (stop - 0.6, 1.0), (stop + 0.4, zc), (d, zc + 0.08)])
        cy = kf(t, [(0, H / 2), (stop - 0.6, H / 2), (stop + 0.4, H), (d, H)])
        return z, W / 2, cy
    s = Scene(d, bg, items, camera=cam)
    s.shots = False  # this scene has its own choreographed camera
    s.sfx = [(g0, "boom", 0.35), (g0, "shimmer", 0.5), (r0, "boom", 0.8), (r0 + 0.1, "shimmer", 0.7)]
    s.caption_y = H * 0.52 if v else None
    return s


def hump(W, H, d, S, leap=0.0, sink=None, remain=None):
    """Shadow-puppet theatre: Bhima leaps, the bull sinks, the hump remains."""
    v = V(W, H)
    bg = P.sky(W, H, (120, 40, 10), (255, 186, 90), mid=(240, 130, 40), seed=211)
    sink = sink if sink is not None else d * 0.35
    remain = remain if remain is not None else d * 0.7
    ink = (26, 14, 12)
    gy = H * (0.72 if v else 0.8)
    ground = P.build(W + 40, int(H - gy + 40), [P.cut(P.rect(0, 0, W + 40, H - gy + 40), ink)], seed=212, shadow=False)
    bull = spr("white_bull")
    bsc = 2.0 if v else 1.6
    bx = W * 0.58
    bhima_s = spr("pandava", 1)
    hsc = 1.6 if v else 1.25
    hump_spr = P.glow(P.rock_hump(), (255, 200, 90), radius=30, strength=1.4)
    items = [
        Item(bull, scale=bsc, x=bx, track=lambda t: dict(y=kf(t, [(sink, gy + 10), (remain, gy + 10 + 192 * bsc * 0.95)]), rot=kf(t, [(sink, 0), (remain, -6)]))),
        Item(hump_spr, x=bx - 30 * bsc, scale=0.9 if v else 0.75, track=lambda t: dict(y=gy + 12, alpha=kf(t, [(remain - 0.6, 0), (remain, 1)]))),
        Item(ground, x=-20, y=gy, anchor=(0, 0)),
        Item(bhima_s, scale=hsc, track=lambda t: dict(
            x=kf(t, [(leap, -100), (leap + 1.2, bx - 220 * hsc)]),
            y=gy + 10 - 160 * math.sin(math.pi * min(1, max(0, (t - leap) / 1.2))), rot=kf(t, [(leap, 10), (leap + 1.2, -12)]))),
    ]
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.1, cy=gy))
    s.sfx = [(leap, "whoosh", 0.5), (sink, "boom", 0.7), (remain, "shimmer", 0.6)]
    s.caption_y = H * 0.3 if v else H * 0.14
    return s


def blessing(W, H, d, S, appear_at=None):
    v = V(W, H)
    bg = P.sky(W, H, (250, 200, 120), (250, 240, 210), seed=221)
    place(bg, P.mountains(int(W * 1.3), int(H * 0.45), 4, (210, 190, 200), seed=222, lo=0.1, hi=0.3), -W * 0.15, H * 0.35)
    place(bg, P.hill(W + 40, int(H * 0.35), (150, 170, 100), seed=223, base=0.08, amp=0.03), -20, H * 0.72)
    a = appear_at if appear_at is not None else d * 0.35
    items = [
        Item(P.rays(color=(255, 240, 190)), anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=H * 0.32, rot=t * 5, alpha=kf(t, [(a - 1, 0.2), (a, 1)]))),
        Item(P.sun(130, (255, 248, 220)), anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=H * 0.32, scale=kf(t, [(a - 1, 0.5), (a, 1.2)]))),
        Item(spr("mahadev", "bless"), anchor=(0.5, 1.0), track=lambda t: dict(x=W / 2, y=H * (0.66 if v else 0.7), scale=1.6 if v else 1.15,
                                                                            alpha=kf(t, [(a - 0.5, 0), (a + 0.4, 1)]))),
        pop(spr("om", 120), a + 0.6, W / 2, H * (0.12 if v else 0.1)),
    ]
    for k in range(5):
        x = W * (0.2 + 0.15 * k) if v else W * (0.3 + 0.1 * k)
        items.append(Item(spr("pandava_pray", k), x=x, y=H * 0.95, scale=0.75 if v else 0.6, track=lambda t, k=k: dict(rot=kf(t, [(a - 0.4, 0), (a + 0.4, -10)]))))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.06, cy=H * 0.55))
    s.sfx = [(a, "shimmer", 0.6), (a + 0.2, "bell_hi", 0.4)]
    s.caption_y = H * 0.62 if v else None
    return s


def lingam(W, H, d, S, tri_sub=None, badge_sub=None, hook=None):
    v = V(W, H)
    bg = P.sky(W, H, (40, 26, 20), (110, 64, 40), seed=231)
    place(bg, P.build(W, int(H * 0.3), [P.cut(P.rect(0, 0, W, H * 0.3), (70, 50, 40))], seed=232, shadow=False, pad=0), 0, H * 0.72)
    ly = H * (0.7 if v else 0.86)
    lsc = 1.5 if v else 1.25
    items = [Item(spr("lingam_kedar"), x=W / 2, y=ly, scale=lsc)]
    for k, x in enumerate((0.12, 0.88)):
        items.append(Item(spr("diya"), x=W * x, y=ly, anchor=(0.5, 1.0), scale=1.2, wobble=2.5, phase=k))
    if tri_sub:
        t0 = ctime(S, tri_sub, d * 0.4)
        top = (W / 2 + 20 * lsc, ly - 310 * lsc)
        lft, rgt = (W / 2 - 230 * lsc, ly - 60 * lsc), (W / 2 + 235 * lsc, ly - 60 * lsc)
        path = [lft, top, rgt, lft]
        items += _map_items(W, H, path, t0, t0 + 1.6, n=46)
    if badge_sub:
        b = P.text_card("12 ज्योतिर्लिंगों में से एक", size=56 if v else 50, ink=(250, 230, 190), paper=(120, 30, 30), border=(230, 170, 60), seed=233)
        items.append(pop(b, ctime(S, badge_sub, d * 0.8), W / 2, H * (0.22 if v else 0.14)))
    if hook:
        items.append(card(hook, 0.0, W / 2, H * 0.17, size=84 if v else 72))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.08, cy=ly - H * 0.15))
    s.sfx = [(0.2, "bell", 0.35)]
    s.caption_y = H * 0.8 if v else None
    return s


PANCH = [("केदारनाथ", "कूबड़", 79.07, 30.73), ("मध्यमहेश्वर", "नाभि", 79.22, 30.64), ("तुंगनाथ", "भुजाएँ", 79.22, 30.49),
         ("रुद्रनाथ", "मुख", 79.32, 30.53), ("कल्पेश्वर", "जटाएँ", 79.42, 30.58)]


def panch_map(W, H, d, S, kedar_at=0.4, title_sub=None):
    v = V(W, H)
    bg = bg_map(W, H, "panch").copy()

    def xy(lon, lat):
        fx = (lon - 79.0) / 0.5
        fy = (30.8 - lat) / 0.35
        if v:
            return W * (0.12 + 0.76 * fx), H * (0.3 + 0.45 * fy)
        return W * (0.18 + 0.64 * fx), H * (0.25 + 0.6 * fy)
    items = []
    for name, part, lon, lat in PANCH:
        t_in = kedar_at if name == "केदारनाथ" else ctime(S, name, d * 0.5)
        x, y = xy(lon, lat)
        items += _pin(x, y, t_in, f"{name} | {part}", size=40 if v else 34, below=(name in ("तुंगनाथ",)))
    if title_sub:
        items.append(card("पंच केदार", ctime(S, title_sub, d - 2), W / 2, H * (0.13 if v else 0.12), size=84 if v else 72))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.04))
    s.caption_y = H * 0.88 if v else None
    return s


def map_nepal(W, H, d, S):
    v = V(W, H)
    bg = bg_map(W, H, "nepal").copy()
    kx, ky = W * 0.15, H * (0.36 if v else 0.3)
    nx, ny = W * (0.7 if v else 0.8), H * (0.62 if v else 0.66)
    path = [(kx, ky), (W * 0.35, H * 0.42), (W * 0.55, H * 0.5), (nx, ny)]
    t0 = 0.6
    t1 = max(t0 + 1.5, d * 0.6)
    lbl = P.text_card("नेपाल", size=70, ink=(120, 60, 30), paper=(238, 224, 190), border=None, shadow=False, seed=241)
    items = _pin(kx, ky, 0.2, "केदारनाथ") + _map_items(W, H, path, t0, t1) + _pin(nx, ny, t1, "काठमांडू | पशुपतिनाथ")
    items.append(Item(lbl, anchor=(0.5, 0.5), x=W * 0.7, y=H * (0.78 if v else 0.85), alpha=0.8))
    items.append(Item(P.glow(P.dot(14, (255, 230, 150)), (255, 200, 90), 30, 1.8), anchor=(0.5, 0.5), track=lambda t: dict(
        x=kf(t, [(t0, kx), (t1, nx)]), y=kf(t, [(t0, ky), (t1, ny)]), alpha=kf(t, [(t0 - 0.2, 0), (t0, 1), (t1 + 0.5, 1), (t1 + 1, 0)]))))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.05))
    s.caption_y = H * 0.9 if v else None
    return s


def deer_teaser(W, H, d, S, next_sub=None, next_text="अगली कथा: पशुपतिनाथ और हिरण"):
    v = V(W, H)
    bg = bg_night(W, H).copy()
    rng = random.Random(251)
    for k in range(14):
        x = rng.uniform(0, W)
        h = rng.uniform(H * 0.2, H * 0.35)
        tree = P.build(int(h * 0.45), int(h), [P.cut([(h * 0.225, 0), (h * 0.45, h * 0.85), (0, h * 0.85)], (16, 30, 28)),
                                               P.cut(P.rect(h * 0.2, h * 0.8, h * 0.25, h), (16, 30, 28))], seed=260 + k, shadow=False)
        place(bg, tree, x, H * 0.82, anchor=(0.5, 1.0))
    period = 3.2
    dsc = 1.4 if v else 1.2

    def tr(t):
        u = (t % period) / period
        return dict(x=-200 + (W + 400) * u, y=H * 0.86 - 180 * math.sin(math.pi * ((u * 3) % 1)), rot=8 * math.cos(math.pi * ((u * 3) % 1)))
    items = [Item(spr("deer"), anchor=(0.5, 1.0), scale=dsc, track=tr)]
    t_in = ctime(S, next_sub, d * 0.55) if next_sub else d * 0.55
    items.append(card(next_text, t_in, W / 2, H * (0.3 if v else 0.2), size=60 if v else 56))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.05))
    s.caption_y = H * 0.62 if v else None
    return s


def moral_end(W, H, d, S, har_sub="हर हर", sub_sub="सब्सक्राइब"):
    v = V(W, H)
    bg = bg_meadow(W, H, 60, sun_x=0.5).copy()
    t_h = ctime(S, har_sub, d * 0.6)
    t_s = ctime(S, sub_sub, d * 0.8) if sub_sub else None
    items = [Item(P.rays(color=(255, 220, 150)), anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=H * 0.33, rot=t * 4, alpha=kf(t, [(0, 0.2), (t_h, 0.9)]))),
             pop(P.text_plain("हर हर महादेव", size=130 if v else 120), t_h, W / 2, H * (0.3 if v else 0.3))]
    if t_s is not None:
        items.append(card("सनातन धर्म कथाएँ", t_s, W / 2, H * (0.46 if v else 0.5), size=72, ink=(250, 230, 190), paper=(120, 30, 30), border=(230, 170, 60)))
        btn = P.text_card("सब्सक्राइब करें  🔔".replace("  🔔", ""), size=56, ink=(255, 255, 255), paper=(200, 30, 30), border=(255, 255, 255), seed=271)
        items.append(pop(btn, t_s + 0.6, W / 2, H * (0.58 if v else 0.68)))
    s = Scene(d, bg, items, camera=zoom_cam(W, H, d, 1.0, 1.06))
    s.sfx = [(t_h, "bell", 0.6)]
    s.caption_y = H * 0.765 if v else None
    return s


def end_card(W, H, d, S, top="पूरी कथा देखें", top_sub=None, har_sub="हर हर"):
    bg = bg_night(W, H).copy()
    t1 = ctime(S, top_sub, 0.2) if top_sub else 0.2
    t_h = ctime(S, har_sub, d * 0.6)
    items = []
    if top:
        items.append(card(top, t1, W / 2, H * 0.37, size=88))
        items.append(card("सनातन धर्म कथाएँ", t1 + 0.4, W / 2, H * 0.48, size=66, ink=(250, 230, 190), paper=(120, 30, 30), border=(230, 170, 60), rot=2))
    items.append(Item(spr("tri"), anchor=(0.5, 0.5), track=lambda t: dict(x=W / 2, y=H * 0.69, scale=0.75, alpha=kf(t, [(t_h - 0.3, 0), (t_h + 0.4, 0.55)]))))
    items.append(pop(P.text_plain("हर हर महादेव", size=124), t_h, W / 2, H * 0.69))
    s = Scene(d, bg, items, captions=False)
    s.sfx = [(t_h, "bell", 0.6)]
    return s

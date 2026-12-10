"""Bold-outline 2D props for story 02 (temple, door, hills, trees, moon, lamp, cards)."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))

import paper as P  # noqa: E402
from cartoon import GOLD, GOLD_D, INK, RED, GREEN, WHITE, Pen, chakra, shankh  # noqa: E402

STONE = (226, 214, 190)
STONE_D = (190, 172, 145)
WOOD = (150, 70, 40)
WOOD_D = (110, 48, 28)
BRASS = (250, 200, 70)


def door(u=0.0, light=0.0):
    """Temple door in a carved frame. u: 0 shut .. 1 wide open. light: 0..1 golden light inside."""
    W, H = 560, 860
    c = Pen(W, H, pad=40)
    # frame
    c.poly([(0, 120), (60, 40), (W - 60, 40), (W, 120), (W, H), (0, H)], STONE)
    c.poly([(30, 140), (80, 80), (W - 80, 80), (W - 30, 140), (W - 30, H), (30, H)], STONE_D, ow=4)
    for k in range(7):  # carved bells on the lintel
        x = 95 + k * 62
        c.ell(x, 112, 13, 15, BRASS, ow=3.5)
    # opening
    x0, x1, y0, y1 = 70, W - 70, 150, H
    inner = (40, 26, 30) if light < 0.05 else (255, int(214 + 30 * light), int(110 + 120 * light))
    c.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], inner, ow=5)
    if light > 0.05:  # glowing sanctum inside: soft rings
        cx, cy = W / 2, 420
        for r, col in ((200, (255, 236, 170)), (130, (255, 246, 210)), (70, (255, 255, 240))):
            c.ell(cx, cy, r * (0.6 + 0.4 * light), r * (0.6 + 0.4 * light), col, ol=False)
    # door leaves (swing inwards: shrink width, inner edge leans)
    half = (x1 - x0) / 2
    lw = half * max(0.0, math.cos(u * math.pi * 0.47))
    lean = 40 * u
    for s in (-1, 1):
        hinge = x0 if s < 0 else x1
        edge = hinge - s * lw
        if lw < 4:
            continue
        pts = [(hinge, y0), (edge, y0 - lean * 0.3), (edge, y1 + lean * 0.2), (hinge, y1)]
        c.poly(pts, WOOD, ow=5)
        for k in range(1, 4):  # panels
            yy = y0 + (y1 - y0) * k / 4
            c.line([(hinge, yy), (edge, yy)], WOOD_D, 5)
        if lw > 40:
            for k in range(4):  # brass studs
                for j in range(2):
                    fx = hinge - s * lw * (0.3 + 0.4 * j)
                    fy = y0 + (y1 - y0) * (k + 0.5) / 4
                    c.ell(fx, fy, 9, 9, BRASS, ow=3)
            c.ell(edge + s * 22, (y0 + y1) / 2, 13, 13, BRASS, ow=3.5)  # ring handle
    # gold kalasha on top
    c.ell(W / 2, 30, 26, 22, GOLD, ow=4)
    c.poly([(W / 2 - 8, 10), (W / 2 + 8, 10), (W / 2, -22)], GOLD, ow=3.5)
    return c.done()


def gopuram(h=900):
    """Tiered South Indian temple tower (bold outlines, bright)."""
    W = 520
    c = Pen(W, h, pad=40)
    tiers = 6
    base_h = h * 0.22
    c.poly([(10, h), (W - 10, h), (W - 10, h - base_h), (10, h - base_h)], STONE)
    c.poly([(W / 2 - 60, h), (W / 2 + 60, h), (W / 2 + 60, h - base_h * 0.75), (W / 2, h - base_h * 0.92),
            (W / 2 - 60, h - base_h * 0.75)], (60, 36, 30), ow=5)
    top_y = 110
    cols = [(240, 120, 60), (60, 160, 220), (250, 200, 60), (230, 80, 120), (80, 180, 110), (250, 150, 50)]
    for k in range(tiers):
        ya = h - base_h - (h - base_h - top_y) * k / tiers
        yb = h - base_h - (h - base_h - top_y) * (k + 1) / tiers
        wa = (W - 30) * (1 - 0.55 * k / tiers) / 2
        wb = (W - 30) * (1 - 0.55 * (k + 1) / tiers) / 2
        c.poly([(W / 2 - wa, ya), (W / 2 + wa, ya), (W / 2 + wb, yb), (W / 2 - wb, yb)], STONE)
        n = max(2, 6 - k)
        for j in range(n):  # little painted figures/niches
            fx = W / 2 - wb * 0.8 + (2 * wb * 0.8) * (j + 0.5) / n
            c.ell(fx, (ya + yb) / 2 + 4, 10, 14, cols[(j + k) % 6], ow=3)
    # barrel roof + kalashas
    wt = (W - 30) * 0.45 / 2
    c.poly([(W / 2 - wt - 14, top_y), (W / 2 + wt + 14, top_y)] + P.ell(W / 2, top_y, wt + 14, 60, n=20, a0=360, a1=180)[1:-1],
           (240, 120, 60))
    for j in range(5):
        fx = W / 2 - wt + 2 * wt * j / 4
        c.ell(fx, top_y - 58 + abs(j - 2) * 6, 11, 13, GOLD, ow=3)
        c.poly([(fx - 4, top_y - 68 + abs(j - 2) * 6), (fx + 4, top_y - 68 + abs(j - 2) * 6), (fx, top_y - 88 + abs(j - 2) * 6)], GOLD, ow=2.5)
    return c.done()


def vimana(w=420):
    """Ananda Nilayam: the golden dome over Balaji's sanctum."""
    H = int(w * 1.05)
    c = Pen(w, H, pad=40)
    c.poly([(0, H), (w, H), (w - 20, H - 120), (20, H - 120)], GOLD)
    for j in range(6):
        c.ell(40 + j * (w - 80) / 5, H - 60, 16, 26, GOLD_D, ow=3.5)
    c.poly([(30, H - 120), (w - 30, H - 120), (w - 60, H - 200), (60, H - 200)], GOLD)
    dome = [(70, H - 200), (w - 70, H - 200)] + P.ell(w / 2, H - 200, w / 2 - 70, 140, n=24, a0=360, a1=180)[1:-1]
    c.poly(dome, GOLD)
    c.ell(w / 2, H - 260, 34, 40, (255, 236, 150), ow=4)  # Vimana Venkateswara niche
    c.ell(w / 2, H - 260, 18, 22, (52, 72, 150), ol=False)
    c.poly([(w / 2 - 30, H - 340), (w / 2 + 30, H - 340), (w / 2 + 18, H - 380), (w / 2 - 18, H - 380)], GOLD, ow=4)
    c.ell(w / 2, H - 398, 18, 22, GOLD, ow=4)
    c.poly([(w / 2 - 6, H - 416), (w / 2 + 6, H - 416), (w / 2, H - 448)], GOLD, ow=3)
    spr = c.done()
    return P.glow(spr, (255, 214, 90), radius=50, strength=1.5)


def tree(kind="round", seed=0, h=360):
    w = int(h * 0.7)
    c = Pen(w, h, pad=30)
    if kind == "palm":
        c.limb([(w / 2, h), (w / 2 + 10, h * 0.6), (w / 2 - 6, h * 0.22)], 12, (150, 100, 55))
        for a in (-150, -120, -60, -30, -95):
            th = math.radians(a)
            tip = (w / 2 - 6 + 120 * math.cos(th), h * 0.22 - 60 * math.sin(-th) * 0.6 + 40)
            mid = (w / 2 - 6 + 60 * math.cos(th), h * 0.22 - 40)
            c.poly([(w / 2 - 6, h * 0.22), mid, tip, (mid[0], mid[1] + 18)], (60, 170, 70), ow=4)
        c.ell(w / 2 - 6, h * 0.24, 14, 12, (120, 80, 40), ow=3)
    else:
        c.limb([(w / 2, h), (w / 2, h * 0.55)], 16, (150, 95, 50))
        g = (70, 175, 75) if seed % 2 == 0 else (95, 190, 70)
        for dx, dy, r in ((-0.22, 0.42, 0.26), (0.22, 0.42, 0.26), (0, 0.28, 0.32), (0, 0.48, 0.28)):
            c.ell(w / 2 + dx * w, h * dy, r * w, r * w * 0.9, g, ow=5)
        for k in range(4):
            c.ell(w / 2 + (k - 1.5) * 34, h * 0.36 + (k % 2) * 30, 9, 9, (255, 120, 80) if seed % 3 else (255, 200, 60), ow=2.5)
    return c.done()


def hills7(W=1080, H=900):
    """Seven Hills of Tirumala, bold-outlined, bright greens (layered)."""
    c = Pen(W, H, pad=20, ow=5)
    greens = [(150, 210, 120), (130, 200, 110), (110, 190, 100), (95, 180, 95), (80, 168, 90), (66, 155, 84), (55, 140, 78)]
    peaks = [(160, 230), (930, 250), (380, 320), (700, 300), (90, 430), (1000, 450), (540, 470)]
    for (px, py), g in zip(peaks, greens):
        pts = [(px - 420, H), (px - 260, py + 140), (px - 90, py + 20), (px, py), (px + 90, py + 20), (px + 260, py + 140),
               (px + 420, H)]
        c.poly(pts, g)
    return c.done(shadow=False)


def pillar(h=1000):
    w = 120
    c = Pen(w, h, pad=20)
    c.poly([(0, 0), (w, 0), (w, 50), (0, 50)], STONE_D)
    c.poly([(12, 50), (w - 12, 50), (w - 12, h - 50), (12, h - 50)], STONE)
    for k in range(5):
        y = 120 + k * (h - 240) / 4
        c.poly([(12, y - 18), (w - 12, y - 18), (w - 12, y + 18), (12, y + 18)], STONE_D, ow=4)
        c.ell(w / 2, y, 14, 14, (240, 130, 60), ow=3)
    c.poly([(0, h - 50), (w, h - 50), (w, h), (0, h)], STONE_D)
    return c.done()


def calendar(top="दिसंबर", big="20-29", sub="", w=520, color=RED):
    c = Pen(w, int(w * 1.05), pad=30)
    h = int(w * 1.05)
    c.poly([(0, 40), (w, 40), (w, h), (0, h)], (255, 252, 240))
    c.poly([(0, 40), (w, 40), (w, 170), (0, 170)], color)
    for k in range(4):
        x = 80 + k * (w - 160) / 3
        c.ell(x, 40, 14, 30, (200, 200, 210), ow=4)
    spr = c.done()
    t1 = P.text_plain(top, size=int(w * 0.16), fill=(255, 255, 255), stroke=4, stroke_fill=INK, glow_col=color)
    t2 = P.text_plain(big, size=int(w * 0.30), fill=(60, 20, 20), stroke=0, stroke_fill=INK, glow_col=(255, 252, 240))
    img = spr.img.copy()
    img.alpha_composite(t1.img, (int(spr.pad + w / 2 - t1.pad - t1.w / 2), int(spr.pad + 105 - t1.pad - t1.h / 2)))
    img.alpha_composite(t2.img, (int(spr.pad + w / 2 - t2.pad - t2.w / 2), int(spr.pad + (170 + h) / 2 - t2.pad - t2.h / 2)))
    if sub:
        t3 = P.text_plain(sub, size=int(w * 0.11), fill=(150, 40, 30), stroke=0, glow_col=(255, 252, 240))
        img.alpha_composite(t3.img, (int(spr.pad + w / 2 - t3.pad - t3.w / 2), int(spr.pad + h - 70 - t3.pad - t3.h / 2)))
    return P.Spr(img, spr.pad, spr.w, spr.h)


def ekadashi_moon(r=120):
    c = Pen(2 * r, 2 * r, pad=30)
    c.ell(r, r, r, r, (255, 240, 170))
    c.poly([(0, 0)] + P.ell(r * 0.15, r, r * 0.55, r * 1.02, n=24, a0=90, a1=270)[::-1] + [(0, 2 * r)], (30, 40, 90), ol=False)
    for x, y, rr in ((r * 1.2, r * 0.7, 14), (r * 1.4, r * 1.3, 10), (r * 0.9, r * 1.5, 8)):
        c.ell(x, y, rr, rr, (240, 220, 150), ol=False)
    spr = c.done(shadow=False)
    return P.glow(spr, (255, 236, 160), radius=40, strength=1.2)


def diya(lit=True, w=180):
    h = int(w * 0.9)
    c = Pen(w, h, pad=40)
    c.poly([(0, h * 0.55), (w, h * 0.55), (w * 0.8, h), (w * 0.2, h)], (200, 90, 40))
    c.poly([(w * 0.1, h * 0.55), (w * 0.9, h * 0.55), (w * 0.85, h * 0.66), (w * 0.15, h * 0.66)], (240, 140, 60), ow=4)
    if lit:
        c.poly([(w / 2, 0), (w / 2 + 26, h * 0.3), (w / 2, h * 0.55), (w / 2 - 26, h * 0.3)], (255, 150, 30), ow=4)
        c.poly([(w / 2, h * 0.16), (w / 2 + 12, h * 0.36), (w / 2, h * 0.5), (w / 2 - 12, h * 0.36)], (255, 240, 150), ol=False)
    spr = c.done()
    return P.glow(spr, (255, 190, 80), radius=40, strength=1.3) if lit else spr


def cloud_c(w=420, seed=0):
    h = int(w * 0.45)
    c = Pen(w, h, pad=20, ow=5)
    for dx, dy, r in ((0.25, 0.65, 0.2), (0.45, 0.45, 0.25), (0.7, 0.55, 0.22), (0.5, 0.72, 0.22)):
        c.ell(w * dx, h * dy, w * r, w * r * 0.7, (255, 255, 255))
    for dx, dy, r in ((0.25, 0.65, 0.2), (0.45, 0.45, 0.25), (0.7, 0.55, 0.22), (0.5, 0.72, 0.22)):
        c.ell(w * dx, h * dy, w * r - 6, w * r * 0.7 - 6, (255, 255, 255), ol=False)
    return c.done(shadow=False)


def heaven_gate(u=0.0):
    """Golden gates of Vaikuntha in the clouds (u: 0 shut .. 1 open)."""
    W, H = 900, 760
    c = Pen(W, H, pad=40)
    c.poly([(0, H), (0, 160)] + P.ell(W / 2, 160, W / 2, 160, n=30, a0=180, a1=360)[1:-1] + [(W, 160), (W, H)], GOLD)
    c.poly([(70, H), (70, 200)] + P.ell(W / 2, 200, W / 2 - 70, 130, n=30, a0=180, a1=360)[1:-1] + [(W - 70, 200), (W - 70, H)],
           (255, 246, 210), ow=5)
    half = (W - 140) / 2
    lw = half * max(0.0, math.cos(u * math.pi * 0.47))
    for s in (-1, 1):
        hinge = 70 if s < 0 else W - 70
        edge = hinge - s * lw
        if lw < 4:
            continue
        c.poly([(hinge, 200), (edge, 200), (edge, H), (hinge, H)], (250, 190, 50), ow=5)
        n = max(1, int(lw / 50))
        for k in range(n + 1):
            x = hinge - s * lw * k / max(n, 1)
            c.line([(x, 210), (x, H - 10)], GOLD_D, 6)
        c.line([(hinge, 420), (edge, 420)], GOLD_D, 8)
    c.ell(W / 2, 70, 40, 40, (255, 150, 30), ow=4)
    return c.done()


def south_map(W=900, H=1000):
    """Simple paper map of south India with Tirumala and Srirangam pins."""
    c = Pen(W, H, pad=0, ow=5)
    land = [(80, 0), (820, 0), (800, 160), (700, 330), (640, 520), (600, 700), (520, 860), (450, 980), (400, 960),
            (330, 800), (260, 620), (200, 430), (130, 250), (60, 120)]
    c.poly(land, (240, 210, 140))
    c.line([(470, 330), (560, 640)], (90, 160, 220), 5)  # river hint
    return c.done(shadow=False)


def petal(color=(255, 120, 150), seed=0):
    c = Pen(40, 40, pad=10, ow=3)
    c.poly(P.ell(20, 20, 18, 10, n=16), color)
    return c.done(shadow=False)


# ---------------------------------------------------------------- Shorts 2 and 3

from cartoon import YELLOW, PINK, eyes, brows, smile, halo, lotus, bangles, hand  # noqa: E402


def asura(kind="madhu", pose="angry"):
    """Big cartoon asura (Madhu or Kaitabha): horns, fangs, big eyes, no halo. pose: angry | pray."""
    W, H = 420, 700
    c = Pen(W, H, pad=50)
    cx = W / 2
    skin = (70, 120, 90) if kind == "madhu" else (150, 60, 70)
    cloth = (110, 40, 120) if kind == "madhu" else (40, 70, 140)
    hy = 170
    if pose == "pray":  # kneeling: short folded legs
        c.poly([(cx - 110, 560), (cx + 110, 560), (cx + 130, 690), (cx - 130, 690)], cloth)
        c.ell(cx - 100, 690, 42, 16, skin, ow=4.5)
        c.ell(cx + 100, 690, 42, 16, skin, ow=4.5)
        body_bottom = 580
    else:
        c.limb([(cx - 55, 520), (cx - 75, 680)], 30, skin)
        c.limb([(cx + 55, 520), (cx + 75, 680)], 30, skin)
        c.poly([(cx - 100, 440), (cx + 100, 440), (cx + 115, 600), (cx - 115, 600)], cloth)
        body_bottom = 470
    # torso (wide, muscular)
    c.poly([(cx - 135, 250), (cx + 135, 250), (cx + 100, body_bottom), (cx - 100, body_bottom)], skin)
    c.arc(cx - 45, 300, 40, 26, 20, 160, P.shade(skin, 0.7), 4)
    c.arc(cx + 45, 300, 40, 26, 20, 160, P.shade(skin, 0.7), 4)
    c.poly([(cx - 104, body_bottom - 30), (cx + 104, body_bottom - 30), (cx + 102, body_bottom), (cx - 102, body_bottom)], GOLD, ow=4)
    if pose == "pray":
        c.limb([(cx - 130, 270), (cx - 120, 380), (cx - 14, 330)], 24, skin)
        c.limb([(cx + 130, 270), (cx + 120, 380), (cx + 14, 330)], 24, skin)
        c.poly([(cx, 270), (cx + 22, 340), (cx, 356), (cx - 22, 340)], skin, ow=4.5)
    else:  # fists raised, angry
        c.limb([(cx - 130, 270), (cx - 190, 200), (cx - 180, 110)], 24, skin)
        c.limb([(cx + 130, 270), (cx + 190, 200), (cx + 180, 110)], 24, skin)
        c.ell(cx - 180, 95, 30, 30, skin, ow=5)
        c.ell(cx + 180, 95, 30, 30, skin, ow=5)
    for s in (-1, 1):
        bangles(c, cx + s * (125 if pose == "pray" else 175), 150 if pose != "pray" else 360, 2)
    # head: wild hair, horns, fangs
    hair = (30, 20, 25)
    c.poly([(cx - 100, hy + 20), (cx - 110, hy - 60), (cx - 60, hy - 100), (cx, hy - 110), (cx + 60, hy - 100),
            (cx + 110, hy - 60), (cx + 100, hy + 20), (cx + 120, hy + 60), (cx - 120, hy + 60)], hair)
    for s in (-1, 1):
        c.poly([(cx + s * 50, hy - 60), (cx + s * 80, hy - 70), (cx + s * 110, hy - 150), (cx + s * 72, hy - 100)],
               (245, 235, 210), ow=4.5)
    c.ell(cx, hy, 80, 82, skin, ow=6)
    c.poly([(cx - 30, hy - 72), (cx + 30, hy - 72), (cx + 20, hy - 58), (cx - 20, hy - 58)], GOLD, ow=3)
    eyes(c, cx, hy + 4, 32, 1.15, look=(0, 0.2))
    for s in (-1, 1):  # angry brows
        c.line([(cx + s * 12, hy - 18), (cx + s * 52, hy - 34)], INK, 8)
    c.ell(cx, hy + 30, 16, 12, P.shade(skin, 0.8), ow=4)
    c.poly([(cx - 34, hy + 50), (cx + 34, hy + 50), (cx + 26, hy + 64), (cx - 26, hy + 64)], (120, 30, 40), ow=4)
    for s in (-1, 1):
        c.poly([(cx + s * 22, hy + 50), (cx + s * 30, hy + 50), (cx + s * 26, hy + 70)], WHITE, ow=2.5)
    c.poly([(cx - 70, hy + 40), (cx - 30, hy + 44), (cx, hy + 40), (cx + 30, hy + 44), (cx + 70, hy + 40), (cx + 40, hy + 52),
            (cx, hy + 48), (cx - 40, hy + 52)], hair, ow=3)  # moustache
    return c.done()


def brahma():
    """Brahma seated on a lotus: three visible faces, white beards, holding the Vedas; gold halo."""
    W, H = 520, 620
    c = Pen(W, H, pad=80)
    cx = W / 2
    skin = (240, 170, 90)
    halo(c, cx, 170, 190)
    # lotus seat
    c.poly([(cx - 230, 560), (cx + 230, 560), (cx + 200, 610), (cx - 200, 610)], (240, 100, 150), ow=5)
    # crossed legs + body
    c.poly([(cx - 170, 470), (cx + 170, 470), (cx + 190, 555), (cx - 190, 555)], (250, 250, 245))
    for k in (-3, 3, -2, 2, -1, 1, 0):  # lotus petals in front
        c.poly(P.ell(cx + k * 64, 600, 40, 70, n=18, a0=180, a1=360) + [(cx + k * 64 + 40, 600)], (255, 140, 180), ow=4)
    c.poly([(cx - 100, 250), (cx + 100, 250), (cx + 90, 480), (cx - 90, 480)], skin)
    c.poly([(cx - 100, 250), (cx - 50, 250), (cx + 90, 420), (cx + 80, 460)], (255, 200, 40), ow=4)  # angavastram
    # arms holding Vedas (left) and kamandalu (right)
    c.limb([(cx - 100, 270), (cx - 140, 380), (cx - 90, 420)], 20, skin)
    c.limb([(cx + 100, 270), (cx + 140, 380), (cx + 100, 430)], 20, skin)
    c.poly([(cx - 150, 395), (cx - 40, 395), (cx - 40, 440), (cx - 150, 440)], (190, 120, 60), ow=4)
    c.line([(cx - 150, 417), (cx - 40, 417)], (240, 60, 60), 4)
    c.ell(cx + 110, 440, 30, 26, GOLD, ow=4)
    # three faces: left, centre, right
    for dx, sc in ((-95, 0.75), (95, 0.75), (0, 1.0)):
        fx, fy = cx + dx, 170 + (20 if dx else 0)
        c.ell(fx, fy, 62 * sc, 66 * sc, skin, ow=5)
        c.poly([(fx - 50 * sc, fy + 20 * sc), (fx + 50 * sc, fy + 20 * sc), (fx + 34 * sc, fy + 100 * sc), (fx, fy + 120 * sc),
                (fx - 34 * sc, fy + 100 * sc)], (250, 250, 250), ow=4)  # white beard
        eyes(c, fx, fy - 4 * sc, 24 * sc, 0.9 * sc, lids=True)
        smile(c, fx, fy + 30 * sc, 12 * sc)
        c.poly([(fx - 54 * sc, fy - 40 * sc), (fx + 54 * sc, fy - 40 * sc), (fx + 30 * sc, fy - 120 * sc), (fx - 30 * sc, fy - 120 * sc)],
               GOLD, ow=4)
        c.ell(fx, fy - 70 * sc, 10 * sc, 12 * sc, RED, ow=3)
    return P.glow(c.done(), (255, 210, 90), radius=50, strength=1.2)


def vedas(glow_on=False):
    c = Pen(220, 120, pad=30)
    for k in range(3):
        c.poly([(10, 20 + k * 30), (210, 20 + k * 30), (210, 48 + k * 30), (10, 48 + k * 30)], (210, 150, 80), ow=4)
    c.line([(110, 10), (110, 112)], (220, 40, 40), 5)
    spr = c.done()
    return P.glow(spr, (255, 220, 120), radius=36, strength=1.6) if glow_on else spr


def goddess(kind="sridevi"):
    """Sridevi or Bhudevi: crown, saree, lotus in hand, big eyes, gold halo."""
    W, H = 300, 620
    c = Pen(W, H, pad=70)
    cx = W / 2
    skin = (250, 200, 130) if kind == "sridevi" else (220, 160, 110)
    saree, border = ((230, 40, 90), GOLD) if kind == "sridevi" else ((40, 160, 90), GOLD)
    hy = 140
    halo(c, cx, hy - 30, 120)
    c.poly([(cx - 60, 320), (cx + 60, 320), (cx + 90, 600), (cx - 90, 600)], saree)
    c.poly([(cx - 90, 580), (cx + 90, 580), (cx + 92, 600), (cx - 92, 600)], border, ow=4)
    c.poly([(cx - 70, 205), (cx + 70, 205), (cx + 62, 340), (cx - 62, 340)], saree)
    c.line([(cx + 60, 212), (cx - 50, 330)], border, 6)
    c.arc(cx, 205, 50, 34, 20, 160, GOLD, 6)
    c.limb([(cx - 66, 220), (cx - 80, 300), (cx - 60, 360)], 14, skin)
    c.limb([(cx + 66, 220), (cx + 86, 290), (cx + 70, 250)], 14, skin)
    bangles(c, cx - 76, 320, 2, RED)
    lotus(c, cx + 72, 230, 0.8)
    hand(c, cx - 60, 366, skin, 13)
    c.ell(cx, hy, 56, 60, skin, ow=5.5)
    c.poly([(cx - 56, hy), (cx - 40, hy - 44), (cx, hy - 58), (cx + 40, hy - 44), (cx + 56, hy), (cx + 40, hy - 24),
            (cx, hy - 36), (cx - 40, hy - 24)], (40, 25, 25), ow=4)
    eyes(c, cx, hy + 10, 22, 0.9, lids=True)
    c.ell(cx, hy - 16, 5, 5, RED, ol=False)
    smile(c, cx, hy + 38, 12)
    for s in (-1, 1):
        c.ell(cx + s * 56, hy + 26, 6, 9, GOLD, ow=2.5)
    c.poly([(cx - 52, hy - 40), (cx + 52, hy - 40), (cx + 36, hy - 110), (cx, hy - 130), (cx - 36, hy - 110)], GOLD)
    c.ell(cx, hy - 76, 10, 12, RED, ow=3)
    return c.done()


def chariot():
    """Golden chariot (Swarna Ratham): body with an open shrine, tiered roof, big wheels."""
    W, H = 900, 1100
    c = Pen(W, H, pad=40)
    cx = W / 2
    # roof tiers
    for k in range(4):
        y = 300 - k * 70
        w = 380 - k * 80
        c.poly([(cx - w, y), (cx + w, y), (cx + w - 40, y - 70), (cx - w + 40, y - 70)], GOLD)
        for j in range(5):
            c.ell(cx - w + 60 + j * (2 * w - 120) / 4, y - 34, 10, 12, RED if j % 2 else GREEN, ow=2.5)
    c.ell(cx, 0, 34, 30, GOLD, ow=4)
    c.poly([(cx - 10, -24), (cx + 10, -24), (cx, -70)], GOLD, ow=3)
    # shrine frame with pillars (deities go inside, x = cx±260, y 300..760)
    c.poly([(cx - 400, 300), (cx + 400, 300), (cx + 400, 800), (cx - 400, 800)], (255, 236, 170), ow=6)
    for x in (cx - 380, cx + 340):
        c.poly([(x, 300), (x + 40, 300), (x + 40, 800), (x, 800)], GOLD, ow=4)
    # platform + wheels
    c.poly([(cx - 440, 800), (cx + 440, 800), (cx + 400, 920), (cx - 400, 920)], GOLD)
    for j in range(8):
        c.ell(cx - 380 + j * 108, 860, 20, 24, GOLD_D, ow=3)
    for x in (cx - 260, cx + 260):
        c.ell(x, 960, 140, 140, (200, 120, 40), ow=6)
        c.ell(x, 960, 110, 110, GOLD, ow=5)
        for k in range(8):
            a = math.pi * k / 4
            c.line([(x, 960), (x + 105 * math.cos(a), 960 + 105 * math.sin(a))], GOLD_D, 8)
        c.ell(x, 960, 28, 28, RED, ow=4)
    return c.done()


def chariot_rail():
    W = 820
    c = Pen(W, 90, pad=20)
    c.poly([(0, 20), (W, 20), (W, 90), (0, 90)], GOLD)
    for j in range(12):
        c.ell(30 + j * (W - 60) / 11, 55, 14, 18, RED if j % 2 else GREEN, ow=3)
    return c.done()


def pushkarini(W=1000, H=760):
    """Swami Pushkarini temple tank: stepped stone sides, blue water, small mandapam."""
    c = Pen(W, H, pad=30)
    c.poly([(0, 120), (W, 120), (W, H), (0, H)], STONE)
    for k in range(5):  # steps
        m = 30 + k * 34
        c.poly([(m, 120 + m * 0.7), (W - m, 120 + m * 0.7), (W - m, H - m * 0.4), (m, H - m * 0.4)],
               STONE if k % 2 == 0 else STONE_D, ow=4)
    m = 200
    c.poly([(m, 120 + m * 0.7), (W - m, 120 + m * 0.7), (W - m, H - m * 0.4), (m, H - m * 0.4)], (70, 160, 230), ow=5)
    for k in range(4):
        y = 300 + k * 70
        c.arc(W / 2 + (k % 2) * 60 - 30, y, 120, 14, 200, 340, (160, 220, 255), 4)
    # little mandapam in the middle
    c.poly([(W / 2 - 50, 380), (W / 2 + 50, 380), (W / 2 + 50, 470), (W / 2 - 50, 470)], STONE)
    c.poly([(W / 2 - 66, 380), (W / 2 + 66, 380), (W / 2, 320)], (240, 120, 60), ow=4)
    c.ell(W / 2, 312, 10, 12, GOLD, ow=3)
    return c.done()


def chakra_big(r=120):
    c = Pen(3 * r, 3 * r, pad=30)
    chakra(c, 1.5 * r, 1.5 * r, r)
    return P.glow(c.done(shadow=False), (255, 200, 90), radius=40, strength=1.6)


def flash(r=200, color=(255, 240, 160)):
    c = Pen(2 * r, 2 * r, pad=10, ow=5)
    pts = []
    for i in range(16):
        a = math.pi * i / 8
        rr = r * (1.0 if i % 2 == 0 else 0.45)
        pts.append((r + rr * math.cos(a), r + rr * math.sin(a)))
    c.poly(pts, color)
    return c.done(shadow=False)

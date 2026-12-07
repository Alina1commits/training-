"""2D cartoon backgrounds + props for the Nidhivan reel (illustrated, outlined, with depth / perspective)."""
import functools
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'look'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from cartoon2d import INK, Pen, arc, chaikin

W, H = 1080, 1920
BW = 1300                      # backgrounds are wider than the frame, for camera pans
GOLD = (246, 192, 56)

SKY = {
    'dusk': [(0, (34, 64, 128)), (0.32, (44, 128, 168)), (0.52, (214, 96, 140)), (0.66, (252, 150, 70)), (1, (255, 196, 100))],
    'night': [(0, (14, 24, 74)), (0.35, (28, 70, 136)), (0.55, (96, 66, 150)), (0.68, (206, 96, 128)), (1, (240, 150, 96))],
    'morning': [(0, (70, 150, 210)), (0.4, (140, 200, 220)), (0.62, (255, 210, 140)), (1, (255, 230, 170))],
}


def gradient(stops, w=BW, h=H):
    y = np.linspace(0, 1, h)[:, None, None]
    out = np.zeros((h, 1, 3), np.float32) + np.asarray(stops[0][1], np.float32)
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        k = np.clip((y - a) / (b - a), 0, 1)
        out = np.where((y >= a) & (y <= b), np.asarray(ca) + (np.asarray(cb) - np.asarray(ca)) * k, out)
    return np.repeat(out, w, 1)


@functools.lru_cache(None)
def sky(kind='dusk', moon=True):
    img = gradient(SKY[kind])
    yy, xx = np.mgrid[0:H, 0:BW]
    if moon and kind != 'morning':
        mx, my = BW * 0.84, H * 0.15
        d = np.hypot(xx - mx, yy - my)
        img += (np.exp(-(d / 210) ** 2) * 90)[..., None] * np.float32([1, 0.95, 0.78])
        rng = np.random.default_rng(3)
        for _ in range(110):
            x, y = rng.integers(0, BW), rng.integers(0, int(H * 0.42))
            r = rng.choice([2, 3, 4])
            img[y:y + r, x:x + r] = 240
    im = Image.fromarray(np.uint8(np.clip(img, 0, 255))).convert('RGBA')
    if moon and kind != 'morning':
        p = Pen(220, 220)
        p.circle(110, 110, 70, (255, 246, 214), w=4, shade=0.25)
        p.circle(85, 95, 12, (240, 226, 190), w=0, shade=0)
        p.circle(130, 130, 9, (240, 226, 190), w=0, shade=0)
        im.alpha_composite(p.image(), (int(BW * 0.84) - 110, int(H * 0.15) - 110))
    return im


@functools.lru_cache(None)
def skyline(col=(92, 52, 120)):
    """far Vrindavan skyline: hills + temple shikharas, flat silhouettes with outlines"""
    p = Pen(BW, 700, ss=1)
    pts = [(0, 520)] + [(x, 470 + 40 * math.sin(x / 140) + 20 * math.sin(x / 47)) for x in range(0, BW + 1, 40)] + [(BW, 700), (0, 700)]
    p.poly(pts, (120, 70, 140), w=4, shade=0.2)
    for x, h, w in ((180, 300, 120), (430, 220, 90), (900, 340, 140), (1130, 200, 80)):
        base = 520
        p.poly(chaikin([(x - w / 2, base), (x - w / 2, base - h * 0.4), (x - w * 0.3, base - h * 0.8), (x, base - h),
                        (x + w * 0.3, base - h * 0.8), (x + w / 2, base - h * 0.4), (x + w / 2, base)], 1), col, w=4, shade=0.3)
        p.line([(x, base - h), (x, base - h - 50)], 5, GOLD, w=2, shade=0)
        p.poly([(x, base - h - 50), (x + 34, base - h - 38), (x, base - h - 28)], (255, 120, 40), w=2, shade=0)
        p.poly([(x - w * 0.7, base), (x + w * 0.7, base), (x + w * 0.62, base - 60), (x - w * 0.62, base - 60)], col, w=4, shade=0.3)
    return p.image()


@functools.lru_cache(None)
def tulsi(seed=0, h=520, leaf=(54, 150, 76)):
    """a cartoon tulsi pair: two twisting trunks + leafy canopy + purple spikes; sprite, base bottom-centre"""
    rng = np.random.default_rng(seed)
    w_ = int(h * 1.2)
    p = Pen(w_, h + 20)
    cx = w_ / 2
    for ph in (0, math.pi):
        pts = [(cx + 34 * math.sin(ph + u * 3.4), h - u * h * 0.62) for u in np.linspace(0, 1, 9)]
        p.line(pts, h * 0.055, (122, 72, 50), w=4.5, shade=0.4)
        for k in range(2):                                                         # side branches
            b0 = pts[4 + 2 * k]
            p.line([b0, (b0[0] + (1 if (k + int(ph)) % 2 else -1) * h * 0.25, b0[1] - h * 0.12)], h * 0.03, (122, 72, 50), w=3.5, shade=0.3)
    blobs = []
    for k in range(10):
        a = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0, 1)
        blobs.append((cx + math.cos(a) * h * 0.42 * rr, h * 0.33 + math.sin(a) * h * 0.18 * rr, rng.uniform(0.16, 0.24) * h))
    blobs.sort(key=lambda b: b[1])
    for x, y, r in blobs:
        g = rng.uniform(-14, 14)
        p.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), (leaf[0] + g, leaf[1] + g, leaf[2] + g), w=4.5, shade=0.5, hl=0.35)
    for k in range(6):
        x, y, _ = blobs[rng.integers(0, len(blobs))]
        x += rng.uniform(-30, 30)
        p.poly([(x - 9, y - 10), (x, y - 60), (x + 9, y - 10)], (170, 80, 190), w=3, shade=0.2)
    return p.image()


def ground_layer(col=(70, 130, 64), col2=(112, 94, 60), horizon=1080, path=True):
    """ground plane in perspective: band colours + a path narrowing to the horizon"""
    p = Pen(BW, H, ss=1)
    p.poly([(0, horizon), (BW, horizon), (BW, H), (0, H)], col, w=0, shade=0)
    for k in range(7):                                                             # receding stripes
        y0 = horizon + (H - horizon) * (k / 7) ** 1.6
        y1 = horizon + (H - horizon) * ((k + 0.5) / 7) ** 1.6
        p.poly([(0, y0), (BW, y0), (BW, y1), (0, y1)], tuple(int(c * 0.93) for c in col), ink=None, w=0, shade=0)
    if path:
        p.poly([(BW / 2 - 40, horizon), (BW / 2 + 40, horizon), (BW / 2 + 420, H), (BW / 2 - 420, H)], col2, w=4, shade=0.15)
    p.ink_line([(0, horizon), (BW, horizon)], 4)
    return p.image()


def diya_sprite(s=1.0):
    p = Pen(int(140 * s), int(150 * s))
    c = 70 * s
    p.glow(c, 60 * s, 68 * s, (255, 190, 90), 0.55)
    p.poly(chaikin([(c - 52 * s, 110 * s), (c + 52 * s, 110 * s), (c + 30 * s, 140 * s), (c - 30 * s, 140 * s)], 1), (200, 96, 44), w=4, shade=0.4)
    p.poly(chaikin([(c, 50 * s), (c + 18 * s, 95 * s), (c, 112 * s), (c - 18 * s, 95 * s)], 1), (255, 200, 70), w=3, shade=0.2)
    p.poly(chaikin([(c, 74 * s), (c + 8 * s, 98 * s), (c, 106 * s), (c - 8 * s, 98 * s)], 1), (255, 250, 220), w=0, shade=0)
    return p.image()


@functools.lru_cache(None)
def diya(s=1.0):
    return diya_sprite(s)


# ---------------------------------------------------------------- gate
@functools.lru_cache(None)
def gate_bg():
    """Nidhivan gate at dusk: walls receding in perspective, arched gateway with domes and diyas"""
    p = Pen(BW, H, ss=1)
    cx = BW / 2
    wall, wall_d, trim = (232, 128, 96), (196, 96, 80), (252, 210, 130)
    hz = 1130
    # side walls in perspective (vanishing point at the centre of the horizon)
    p.poly([(0, 760), (cx - 330, 900), (cx - 330, 1260), (0, 1500)], wall_d, w=5, shade=0.2)
    p.poly([(BW, 760), (cx + 330, 900), (cx + 330, 1260), (BW, 1500)], wall_d, w=5, shade=0.2)
    for k in range(5):
        x = k * (cx - 330) / 5
        y0 = 760 + (900 - 760) * x / (cx - 330)
        p.poly([(x, y0 - 30), (x + 40, y0 - 30 + 6), (x + 40, y0 + 4), (x, y0)], trim, w=3, shade=0.2)
        xr = BW - x
        p.poly([(xr, y0 - 30), (xr - 40, y0 - 30 + 6), (xr - 40, y0 + 4), (xr, y0)], trim, w=3, shade=0.2)
    # facade
    p.poly([(cx - 330, 700), (cx + 330, 700), (cx + 330, 1290), (cx - 330, 1290)], wall, w=6, shade=0.25)
    for sg in (-1, 1):
        x = cx + sg * 290
        p.poly([(x - 48, 600), (x + 48, 600), (x + 48, 1300), (x - 48, 1300)], trim, w=5, shade=0.35)
        p.ellipse((x - 70, 470, x + 70, 620), (240, 160, 70), w=5, shade=0.4, hl=0.3)
        p.line([(x, 470), (x, 420)], 8, GOLD, w=3, shade=0)
        p.circle(x, 412, 12, GOLD, w=3, shade=0.2)
    p.poly([(cx - 250, 640), (cx + 250, 640), (cx + 250, 720), (cx - 250, 720)], trim, w=5, shade=0.3)
    p.ellipse((cx - 120, 430, cx + 120, 660), (248, 170, 70), w=5, shade=0.4, hl=0.3)
    p.line([(cx, 430), (cx, 360)], 10, GOLD, w=3, shade=0)
    p.poly([(cx, 360), (cx + 50, 376), (cx, 392)], (255, 110, 40), w=3, shade=0)
    # arch opening (dark inside: the grove at night)
    arch = [(cx - 190, 1290), (cx - 190, 900)] + arc(cx, 900, 190, 170, 180, 360, 30) + [(cx + 190, 1290)]
    p.poly(arch, (30, 40, 70), w=6, shade=0)
    p.ink_line(arc(cx, 900, 214, 192, 180, 360, 30), 10, (252, 210, 130))
    # sign board
    p.poly([(cx - 170, 735), (cx + 170, 735), (cx + 170, 810), (cx - 170, 810)], (130, 40, 40), w=5, shade=0.2)
    # ground
    g = ground_layer((92, 120, 70), (140, 104, 70), horizon=hz, path=False)
    out = Image.new('RGBA', (BW, H))
    out.alpha_composite(g)
    p.poly([(cx - 330, 1290), (cx + 330, 1290), (cx + 420, 1340), (cx - 420, 1340)], (210, 180, 150), w=5, shade=0.2)
    out.alpha_composite(p.image())
    for x in (cx - 290, cx + 290):
        out.alpha_composite(diya(0.8), (int(x - 56), 520))
    return out


@functools.lru_cache(None)
def door(close_q):
    """the two doors under the arch; close_q 0..10 (0 open, 10 shut). Sprite 380x560 = the arch opening."""
    close = close_q / 10
    p = Pen(380, 560)
    wd, wd_d = (150, 74, 38), (120, 56, 30)
    for sg in (-1, 1):
        w = 190 * (0.12 + 0.88 * close)
        x0 = 190 + sg * 190
        x1 = x0 - sg * w
        xa, xb = min(x0, x1), max(x0, x1)
        top = arc(190, 170, 190, 170, 180, 360, 30)
        pts = [(x, y) for x, y in top if xa - 1 <= x <= xb + 1]
        pts = [(xa, 560)] + ([(xa, 170)] if sg < 0 else []) + pts + ([(xb, 170)] if sg > 0 else []) + [(xb, 560)]
        p.poly(pts, wd if sg < 0 else wd_d, w=4, shade=0.3)
        for y in (260, 440):
            p.poly([(xa + 8, y), (xb - 8, y), (xb - 8, y + 18), (xa + 8, y + 18)], GOLD, w=2.5, shade=0.2)
        if close > 0.9:
            p.circle(190 - sg * 18, 350, 9, GOLD, w=2.5, shade=0.2)
    return p.image()


# ---------------------------------------------------------------- Rang Mahal room (one-point perspective)
@functools.lru_cache(None)
def room_bg(morning=False):
    p = Pen(BW, H, ss=1)
    cx, vy = BW / 2, 820
    back = (cx - 360, 420, cx + 360, 1180)
    wall, side, floor_c = (226, 92, 120), (196, 70, 104), (176, 98, 70)
    if morning:
        wall, side, floor_c = (240, 128, 140), (214, 100, 124), (196, 120, 88)
    p.poly([(0, 0), (back[0], back[1]), (back[0], back[3]), (0, H)], side, w=5, shade=0.15)
    p.poly([(BW, 0), (back[2], back[1]), (back[2], back[3]), (BW, H)], side, w=5, shade=0.15)
    p.poly([(0, 0), (BW, 0), (back[2], back[1]), (back[0], back[1])], (150, 50, 80), w=5, shade=0.1)
    p.poly([(0, H), (back[0], back[3]), (back[2], back[3]), (BW, H)], floor_c, w=5, shade=0.1)
    for k in range(-6, 7):                                                         # floor tiles converging
        xb = cx + k * 60
        p.ink_line([(xb, back[3]), (cx + k * 300, H)], 3, (0, 0, 0), alpha=0.25)
    for k in range(1, 6):
        u = (k / 6) ** 1.7
        y = back[3] + (H - back[3]) * u
        x0 = back[0] - (back[0]) * u
        p.ink_line([(x0, y), (BW - x0, y)], 3, (0, 0, 0), alpha=0.25)
    p.poly([(back[0], back[1]), (back[2], back[1]), (back[2], back[3]), (back[0], back[3])], wall, w=5, shade=0.1)
    # arched jaali windows glowing
    for x in (cx - 200, cx + 200):
        arch = [(x - 85, 980), (x - 85, 700)] + arc(x, 700, 85, 90, 180, 360, 20) + [(x + 85, 980)]
        p.poly(arch, (255, 214, 140) if not morning else (255, 240, 200), w=6, shade=0)
        for k in range(5):
            p.ink_line([(x - 85 + k * 34, 640), (x - 85 + k * 34, 980)], 3, (196, 120, 60))
        for k in range(8):
            p.ink_line([(x - 85, 680 + k * 40), (x + 85, 680 + k * 40)], 3, (196, 120, 60))
        p.glow(x, 840, 200, (255, 190, 110), 0.35)
    # gold border along the top of the back wall + hanging lamps
    p.poly([(back[0], back[1]), (back[2], back[1]), (back[2], back[1] + 34), (back[0], back[1] + 34)], GOLD, w=4, shade=0.3)
    for x in (cx - 480, cx + 480):
        p.ink_line([(x, 0), (x, 300)], 4)
        p.poly(chaikin([(x - 50, 300), (x + 50, 300), (x + 30, 370), (x - 30, 370)], 1), GOLD, w=4, shade=0.4)
        p.glow(x, 400, 150, (255, 200, 110), 0.5)
        p.poly(chaikin([(x, 360), (x + 14, 396), (x, 410), (x - 14, 396)], 1), (255, 220, 120), w=2.5, shade=0)
    # curtains
    for sg in (-1, 1):
        x = cx + sg * 560
        p.poly(chaikin([(x - 120 * sg, 0), (x + 120 * sg, 0), (x + 40 * sg, 1000), (x - 60 * sg, 1100)], 2),
               (200, 30, 60), w=5, shade=0.45)
    return p.image()


@functools.lru_cache(None)
def bed(messy=False):
    """sandalwood bed seen from the front; sprite 820x560, base bottom-centre"""
    p = Pen(820, 560)
    wd, wd_d = (204, 140, 86), (166, 104, 60)
    p.poly(chaikin([(110, 300), (110, 70), (250, 20), (570, 20), (710, 70), (710, 300)], 2), wd, w=5.5, shade=0.4)
    p.poly(chaikin([(150, 290), (150, 100), (260, 60), (560, 60), (670, 100), (670, 290)], 2), wd_d, w=4, shade=0.2)
    for x in (100, 720):
        p.line([(x, 560), (x, 260)], 34, wd, w=4.5, shade=0.4)
        p.circle(x, 250, 24, GOLD, w=4, shade=0.3, hl=0.5)
    p.poly([(60, 330), (760, 330), (800, 420), (20, 420)], (255, 240, 236), w=5, shade=0.25)
    p.poly([(20, 420), (800, 420), (800, 470), (20, 470)], wd, w=5, shade=0.3)
    for x in (60, 760):
        p.line([(x, 470), (x, 545)], 30, wd_d, w=4.5, shade=0.3)
    if not messy:
        p.poly([(40, 370), (780, 370), (800, 420), (20, 420)], (240, 70, 110), w=4.5, shade=0.3)
        for x in (240, 580):
            p.ellipse((x - 120, 290, x + 120, 360), (255, 222, 120), w=4.5, shade=0.4, hl=0.4)
        rng = np.random.default_rng(1)
        for _ in range(14):
            x, y = rng.uniform(80, 740), rng.uniform(372, 412)
            p.ellipse((x - 9, y - 5, x + 9, y + 5), (210, 24, 50), w=1.5, shade=0)
    else:
        for x, y, r in ((170, 380, 90), (330, 395, 110), (520, 370, 100), (680, 395, 90), (420, 340, 70)):
            p.poly(chaikin([(x - r, y + 20), (x - r * 0.5, y - 40), (x + r * 0.3, y - 25), (x + r, y + 10), (x + r * 0.6, y + 40),
                            (x - r * 0.4, y + 40)], 2), (240, 70, 110), w=4.5, shade=0.45)
        p.ellipse((200, 286, 420, 350), (255, 222, 120), w=4.5, shade=0.4, hl=0.4)
        p.poly([(620, 300), (760, 280), (790, 340), (640, 350)], (255, 222, 120), w=4.5, shade=0.4)
    return p.image()


@functools.lru_cache(None)
def table_props(water=1, datun=1, paan=1, sweets=1, eaten=False):
    """low table with the night offerings; sprite 520x420 (counts are 0/1 visibility)"""
    p = Pen(520, 420)
    wd = (190, 110, 60)
    p.poly([(30, 250), (490, 250), (470, 300), (50, 300)], wd, w=5, shade=0.3)
    for x in (70, 450):
        p.line([(x, 300), (x, 400)], 22, (150, 84, 44), w=4, shade=0.3)
    if water:
        p.ellipse((50, 150, 170, 260), (236, 172, 58), w=5, shade=0.45, hl=0.6)
        p.poly([(85, 120), (135, 120), (128, 165), (92, 165)], (236, 172, 58), w=4.5, shade=0.3)
        p.ellipse((78, 108, 142, 128), (236, 172, 58), w=4, shade=0.2)
    if datun:
        for k in range(3):
            p.line([(180 + k * 6, 240 - k * 8), (290 + k * 6, 228 - k * 8)], 9, (160, 116, 62), w=3, shade=0.2)
    if paan:
        p.ellipse((300, 222, 400, 252), (220, 220, 230), w=4, shade=0.3)
        for k in range(1 if eaten else 3):
            x = 320 + k * 24
            p.poly(chaikin([(x, 236), (x + 22, 210), (x + 44, 236), (x + 22, 248)], 1), (62, 170, 70), w=3, shade=0.3)
        if eaten:
            p.ellipse((362, 226, 384, 240), (180, 30, 44), w=2, shade=0)
    if sweets:
        p.ellipse((395, 222, 505, 252), (220, 220, 230), w=4, shade=0.3)
        n = 2 if eaten else 5
        for k in range(n):
            x, y = 420 + (k % 3) * 28, 222 - (k // 3) * 24
            p.circle(x, y, 15, (255, 170, 40), w=3, shade=0.4)
    return p.image()


@functools.lru_cache(None)
def light_shaft():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(im).polygon([(80, 0), (460, 0), (980, 1700), (520, 1700)], fill=(255, 236, 170, 70))
    return im.filter(ImageFilter.GaussianBlur(30))

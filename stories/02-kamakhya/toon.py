"""Bright 2D cartoon sprites with thick outlines (story 02 style: big eyes, bright colours, glow).

Built on the paper engine (engine/paper.py): every sprite is a P.Spr, so Items, glow, scenes and
shot changes work unchanged. Drawn in code (original art, free for commercial use).
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import paper as P

SS = 3                       # supersampling
LINE = (58, 16, 28)          # outline colour: deep maroon, softer than black
GOLD = (255, 196, 54)
GOLD_D = (214, 140, 30)
RED = (222, 28, 58)
RED_D = (168, 14, 52)
SKIN = (252, 200, 162)
SKIN_D = (226, 156, 118)
HAIR = (40, 22, 44)
HAIR_HI = (96, 58, 110)


# ---------------------------------------------------------------- geometry

def spline(pts, n=10, closed=True):
    """Catmull-Rom through the points: smooth, hand-drawn looking curves."""
    pts = list(pts)
    m = len(pts)
    out = []
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0 = pts[(i - 1) % m] if closed else pts[max(i - 1, 0)]
        p1, p2 = pts[i], pts[(i + 1) % m]
        p3 = pts[(i + 2) % m] if closed else pts[min(i + 2, m - 1)]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(pts[-1])
    return out


def ellp(cx, cy, rx, ry, n=48, a0=0, a1=360):
    return P.ell(cx, cy, rx, ry, n, a0, a1)


def mirror(pts, cx):
    return [(2 * cx - x, y) for x, y in pts]


# ---------------------------------------------------------------- canvas

class Toon:
    """Draw filled shapes with outlines at SS x resolution, then add a thick outer outline."""

    def __init__(self, w, h, pad=30):
        self.w, self.h, self.pad = w, h, pad
        self.img = Image.new("RGBA", ((w + 2 * pad) * SS, (h + 2 * pad) * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def _p(self, pts):
        return [((x + self.pad) * SS, (y + self.pad) * SS) for x, y in pts]

    def shape(self, pts, fill, lw=4, line=LINE, smooth=False):
        if smooth:
            pts = spline(pts)
        pts = self._p(pts)
        self.d.polygon(pts, fill=fill + (255,) if len(fill) == 3 else fill)
        if lw:
            self.d.line(pts + [pts[0]], fill=line + (255,), width=int(lw * SS), joint="curve")
            r = lw * SS / 2
            for x, y in pts[:: max(1, len(pts) // 60)]:
                pass
        return self

    def circle(self, cx, cy, r, fill, lw=4, line=LINE, ry=None):
        ry = r if ry is None else ry
        b = self._p([(cx - r, cy - ry), (cx + r, cy + ry)])
        self.d.ellipse(b[0] + b[1], fill=None if fill is None else (fill + (255,) if len(fill) == 3 else fill),
                       outline=line + (255,) if lw else None, width=int(lw * SS))
        return self

    def line(self, pts, color=LINE, lw=4, smooth=False):
        if smooth:
            pts = spline(pts, closed=False)
        p = self._p(pts)
        self.d.line(p, fill=color + (255,) if len(color) == 3 else color, width=int(lw * SS), joint="curve")
        r = lw * SS / 2
        for x, y in (p[0], p[-1]):  # round caps
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=color + (255,) if len(color) == 3 else color)
        return self

    def soft(self, draw_fn, blur=0):
        """Draw semi-transparent things (blush, light) on their own layer and blend them in."""
        sub = Toon(self.w, self.h, self.pad)
        draw_fn(sub)
        im = sub.img.filter(ImageFilter.GaussianBlur(blur * SS)) if blur else sub.img
        self.img.alpha_composite(im)
        return self

    def clipped(self, mask_pts, draw_fn, smooth=True):
        """Draw with draw_fn(toon) on a fresh layer, keep only what is inside mask_pts."""
        sub = Toon(self.w, self.h, self.pad)
        draw_fn(sub)
        m = Image.new("L", self.img.size, 0)
        pts = spline(mask_pts) if smooth else mask_pts
        ImageDraw.Draw(m).polygon(self._p(pts), fill=255)
        a = np.minimum(np.asarray(sub.img.getchannel("A")), np.asarray(m))
        sub.img.putalpha(Image.fromarray(a))
        self.img.alpha_composite(sub.img)
        return self

    def done(self, outline=7, texture=True, seed=1, shadow=True):
        img = self.img
        if texture:  # faint paper grain keeps the channel's paper look
            rgb = np.asarray(img, np.float32)
            t = P.paper_texture(img.width, img.height, seed) ** 0.35
            rgb[..., :3] *= t[..., None]
            img = Image.fromarray(rgb.clip(0, 255).astype(np.uint8), "RGBA")
        img = img.resize((img.width // SS, img.height // SS), Image.LANCZOS)
        spr = P.Spr(img, self.pad, self.w, self.h)
        if outline:
            spr = thick(spr, outline)
        if shadow:
            spr = drop(spr)
        return spr


def thick(spr, width=7, color=LINE):
    """Thick outer outline around a whole sprite (sticker / 2D cartoon look)."""
    p = width + 2
    img = spr.img
    W2, H2 = img.width + 2 * p, img.height + 2 * p
    a = Image.new("L", (W2, H2), 0)
    a.paste(img.getchannel("A"), (p, p))
    a = a.point(lambda v: 255 if v > 90 else 0)
    k = 2 * width + 1
    big = a.filter(ImageFilter.MaxFilter(k if k % 2 else k + 1)).filter(ImageFilter.GaussianBlur(0.8))
    out = Image.new("RGBA", (W2, H2), color + (0,))
    out.putalpha(big)
    out.alpha_composite(img, (p, p))
    return P.Spr(out, spr.pad + p, spr.w, spr.h)


def drop(spr, off=(8, 12), blur=10, alpha=0.35):
    p = blur * 2 + max(off)
    img = spr.img
    W2, H2 = img.width + 2 * p, img.height + 2 * p
    a = Image.new("L", (W2, H2), 0)
    a.paste(img.getchannel("A"), (p + off[0], p + off[1]))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha))
    out = Image.new("RGBA", (W2, H2), (20, 0, 10, 0))
    out.putalpha(a)
    out.alpha_composite(img, (p, p))
    return P.Spr(out, spr.pad + p, spr.w, spr.h)


def outline_spr(spr, width=6):
    """Give an existing paper sprite (person, diya...) the same thick line."""
    return thick(spr, width)


# ---------------------------------------------------------------- backgrounds

def radial(W, H, inner, outer, cx=0.5, cy=0.4, r=0.9, seed=3):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x / W - cx) * W / H) ** 2 + (y / H - cy) ** 2) / r
    u = np.clip(d, 0, 1)[..., None] ** 1.2
    col = np.array(inner, np.float32) * (1 - u) + np.array(outer, np.float32) * u
    col *= P.paper_texture(W, H, seed)[..., None] ** 0.4
    return Image.fromarray(col.clip(0, 255).astype(np.uint8)).convert("RGBA")


def rays(w, h, color=(255, 220, 120), n=18, alpha=90, blur=14):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy, R = w / 2, h / 2, max(w, h)
    for k in range(n):
        a0 = k * 2 * math.pi / n
        a1 = a0 + math.pi / n * 0.7
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))],
                  fill=color + (alpha,))
    img = img.filter(ImageFilter.GaussianBlur(blur))
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    fall = np.clip(1 - np.sqrt(((x - cx) / (w / 2)) ** 2 + ((y - cy) / (h / 2)) ** 2), 0, 1) ** 0.6  # fade out before the edge
    a = np.asarray(img.getchannel("A"), np.float32) * fall
    img.putalpha(Image.fromarray(a.astype(np.uint8)))
    return P.Spr(img, 0, w, h)


def soft_light(r, color=(255, 210, 120), alpha=200):
    """A soft round glow (light source) of radius r."""
    s = 2 * r
    y, x = np.mgrid[0:s, 0:s].astype(np.float32)
    d = np.sqrt((x - r) ** 2 + (y - r) ** 2) / r
    a = (np.clip(1 - d, 0, 1) ** 1.8 * alpha).astype(np.uint8)
    img = Image.new("RGBA", (s, s), color + (0,))
    img.putalpha(Image.fromarray(a))
    return P.Spr(img, 0, s, s)


# ---------------------------------------------------------------- the goddess (Maa Kamakhya / Sati)

def _eye(t, cx, cy, side, mode):
    """side = -1 for the eye on the viewer's left, +1 for the right. Big, bright, kind eyes."""
    s = side  # side=+1: eye on the viewer's left (outer corner at cx - 54)
    if mode == "closed":  # peaceful closed eyes: a soft downward arc with lashes
        arc = [(cx - 50 * s, cy - 2), (cx - 20 * s, cy + 14), (cx + 22 * s, cy + 14), (cx + 50 * s, cy - 2)]
        t.line(arc, LINE, 8, smooth=True)
        for k in range(3):
            x = cx - (44 - k * 10) * s
            t.line([(x, cy + 2 + k * 4), (x - 12 * s, cy + 14 + k * 4)], LINE, 4)
        return
    almond = [(cx - 54 * s, cy + 2), (cx - 24 * s, cy - 32), (cx + 24 * s, cy - 32), (cx + 50 * s, cy - 6),
              (cx + 26 * s, cy + 26), (cx - 22 * s, cy + 28)]
    t.shape(almond, (255, 252, 246), lw=3, smooth=True)

    def iris(u):
        u.circle(cx + 4 * s, cy - 2, 30, (120, 62, 30), lw=3)
        u.circle(cx + 4 * s, cy + 6, 22, (168, 92, 40), lw=0)
        u.circle(cx + 4 * s, cy - 2, 15, (26, 10, 10), lw=0)
        u.circle(cx + 4 * s + 11, cy - 14, 9, (255, 255, 255), lw=0)
        u.circle(cx + 4 * s - 10, cy + 10, 4.5, (255, 255, 255), lw=0)
    t.clipped(almond, iris)
    # kajal: thick upper lash line with a wing at the outer corner
    upper = [(cx + 50 * s, cy - 4), (cx + 24 * s, cy - 33), (cx - 24 * s, cy - 33), (cx - 54 * s, cy + 2)]
    t.line(spline(upper, closed=False), LINE, 9)
    t.line([(cx - 52 * s, cy + 1), (cx - 74 * s, cy - 16)], LINE, 7)
    t.line(spline([(cx - 50 * s, cy + 6), (cx - 20 * s, cy + 28), (cx + 24 * s, cy + 26)], closed=False), LINE, 3)
    for k in range(3):  # lashes
        x0 = cx - (36 + k * 9) * s
        t.line([(x0, cy - 26 + k * 7), (x0 - 12 * s, cy - 40 + k * 7)], LINE, 4)


def goddess(eyes="open", seed=11, hand=True, lotus=False):
    """Half-figure of the Devi: gold mukut, red sari with gold border, big eyes, gentle smile.
    Canvas 800 x 1200; head centre about (400, 390)."""
    t = Toon(800, 1200)
    cx = 400
    # long hair behind
    t.shape([(400, 150), (560, 190), (630, 360), (650, 620), (700, 900), (680, 1120), (560, 1140), (520, 800), (400, 720),
             (280, 800), (240, 1140), (120, 1120), (100, 900), (150, 620), (170, 360), (240, 190)], HAIR, lw=5, smooth=True)
    for x in (190, 214):  # a few hair shine strokes
        t.line([(x + 20, 300), (x - 6, 520), (x - 30, 760)], HAIR_HI, 5, smooth=True)
        t.line(mirror([(x + 20, 300), (x - 6, 520), (x - 30, 760)], cx), HAIR_HI, 5, smooth=True)
    # neck
    t.shape([(352, 500), (448, 500), (456, 660), (400, 690), (344, 660)], SKIN_D, lw=4)
    # body / sari
    body = [(325, 628), (400, 706), (475, 628), (565, 640), (655, 690), (705, 810), (720, 1200), (80, 1200), (95, 810),
            (145, 690), (235, 640)]
    t.shape(body[:3], RED, lw=0)
    t.shape([(400, 706), (475, 628), (565, 640), (660, 700), (705, 820), (720, 1200), (80, 1200), (95, 820), (140, 700), (235, 640), (325, 628)],
            RED, lw=5, smooth=True)
    # pallu: darker drape across the body with a gold border
    pallu = [(520, 636), (640, 680), (300, 1200), (120, 1200)]
    t.shape(pallu, RED_D, lw=4)
    t.line([(520, 640), (120, 1200)], GOLD, 16)
    t.line([(640, 684), (300, 1200)], GOLD, 16)
    rng = random.Random(seed)
    for k in range(12):  # small gold buttis on the sari
        x, y = rng.uniform(150, 660), rng.uniform(820, 1160)
        t.circle(x, y, 7, GOLD, lw=2)
    for k in range(7):
        u = k / 6
        t.circle(520 + (120 - 520) * u + 18, 640 + 560 * u - 4, 5, (255, 240, 180), lw=0)
    # necklaces
    t.line(spline([(332, 630), (400, 712), (468, 630)], closed=False), GOLD, 14)
    t.line(spline([(300, 646), (400, 790), (500, 646)], closed=False), GOLD, 16)
    for k in range(5):
        u = (k + 1) / 6
        x = 300 + 200 * u
        y = 646 + (790 - 646) * math.sin(math.pi * u) ** 0.9
        t.circle(x, y + 8, 10 if k != 2 else 18, RED if k != 2 else (40, 160, 90), lw=3)
    # ears + jhumkas
    for s in (-1, 1):
        t.shape(ellp(cx + 152 * s, 410, 22, 34), SKIN_D, lw=4)
        t.circle(cx + 152 * s, 456, 9, GOLD, lw=3)
        t.shape([(cx + 152 * s - 22, 500), (cx + 152 * s, 462), (cx + 152 * s + 22, 500)], GOLD, lw=3)
        for k in range(4):
            t.circle(cx + 152 * s - 18 + k * 12, 506, 4, (255, 236, 160), lw=0)
    # face
    face = [(400, 205), (505, 236), (550, 340), (544, 440), (508, 520), (400, 572), (292, 520), (256, 440), (250, 340),
            (295, 236)]
    t.shape(face, SKIN, lw=5, smooth=True)
    t.soft(lambda u: [u.circle(cx + 100 * s, 474, 36, (255, 120, 140, 120), lw=0, ry=22) for s in (-1, 1)], blur=6)
    # front hair framing the face, middle parting with sindoor
    side = [(400, 206), (330, 214), (270, 262), (240, 350), (238, 470), (262, 380), (290, 300), (350, 250), (400, 236)]
    t.shape(side, HAIR, lw=4, smooth=True)
    t.shape(mirror(side, cx), HAIR, lw=4, smooth=True)
    t.line([(400, 200), (400, 236)], (230, 20, 40), 9)
    # eyebrows
    for s in (-1, 1):
        t.line(spline([(cx + 28 * s, 322), (cx + 72 * s, 304), (cx + 122 * s, 318)], closed=False), LINE, 7)
    # eyes
    _eye(t, cx - 74, 392, 1, eyes)
    _eye(t, cx + 74, 392, -1, eyes)
    # nose + nath
    t.line(spline([(404, 418), (394, 458), (406, 468)], closed=False), SKIN_D + (255,), 5)
    t.circle(420, 470, 15, None, lw=4, line=GOLD)
    t.circle(434, 482, 4, (255, 255, 255), lw=0)
    # gentle smile with full lips (cupid's bow upper lip, full lower lip)
    lips = [(352, 506), (376, 503), (392, 501), (400, 505), (408, 501), (424, 503), (448, 506), (430, 534), (400, 546), (370, 534)]
    t.shape(lips, (214, 44, 78), lw=4, smooth=True)
    t.shape([(362, 510), (400, 515), (438, 510), (420, 526), (400, 531), (380, 526)], (120, 18, 40), lw=0, smooth=True)
    t.shape([(368, 511), (400, 516), (432, 511), (424, 518), (376, 518)], (255, 250, 244), lw=0, smooth=True)
    t.line(spline([(356, 508), (400, 515), (444, 508)], closed=False), LINE, 3)
    t.soft(lambda u: u.circle(406, 536, 12, (255, 200, 210, 150), lw=0, ry=4), blur=1)   # lip shine
    for s in (-1, 1):
        t.line([(cx + 50 * s, 506), (cx + 56 * s, 499)], LINE, 4)
    # bindi
    t.circle(400, 352, 11, (230, 20, 40), lw=3)
    t.circle(400, 330, 5, GOLD, lw=0)
    # mukut
    for s in (-1, 1):  # side leaves of the mukut
        t.shape([(cx + 40 * s, 232), (cx + 70 * s, 150), (cx + 110 * s, 128), (cx + 128 * s, 170), (cx + 132 * s, 232)], GOLD, lw=5, smooth=True)
    t.shape([(330, 232), (338, 150), (372, 80), (400, 30), (428, 80), (462, 150), (470, 232)], GOLD, lw=5, smooth=True)
    t.shape([(360, 212), (366, 150), (400, 92), (434, 150), (440, 212)], (255, 220, 120), lw=3, smooth=True)
    t.shape([(266, 222), (534, 222), (530, 250), (270, 250)], GOLD_D, lw=4)
    for k in range(12):
        t.circle(282 + k * 21.5, 236, 5, (255, 246, 210), lw=0)
    t.circle(400, 178, 20, RED, lw=4)
    t.circle(394, 172, 6, (255, 200, 200), lw=0)
    for s in (-1, 1):
        t.circle(cx + 98 * s, 186, 11, (40, 170, 100), lw=3)
    t.circle(400, 120, 10, (40, 170, 100), lw=3)
    t.circle(400, 24, 9, RED, lw=3)
    # maang tikka
    t.line([(400, 250), (400, 274)], GOLD, 4)
    t.circle(400, 282, 10, GOLD, lw=3)
    t.circle(400, 282, 5, RED, lw=0)
    if hand:  # right hand raised in blessing (abhaya mudra)
        t.shape([(98, 740), (176, 720), (180, 940), (110, 950)], RED_D, lw=4)            # sleeve/upper arm
        t.shape([(112, 940), (170, 950), (226, 812), (176, 790)], SKIN, lw=4)            # forearm
        for k in range(3):
            t.shape(ellp(196 - k * 4, 812 + k * 16, 34, 10), GOLD, lw=3)                 # bangles
        for k in range(4):  # fingers (drawn first, palm overlaps their base)
            x = 170 + k * 18
            top = 664 + abs(k - 1.4) * 10
            t.shape([(x, 740), (x - 1, top + 8), (x + 8, top), (x + 17, top + 8), (x + 16, 740)], SKIN, lw=3, smooth=True)
        t.shape([(162, 730), (150, 700), (134, 690), (128, 704), (150, 760)], SKIN, lw=3, smooth=True)  # thumb
        t.shape([(166, 806), (160, 760), (166, 724), (204, 716), (242, 724), (246, 770), (236, 806)], SKIN, lw=4, smooth=True)  # palm
        t.circle(202, 762, 9, (230, 20, 40), lw=0)                                       # red mark on palm
    if lotus:  # left hand holds a pink lotus at the waist
        t.shape([(622, 720), (704, 740), (700, 950), (630, 940)], RED_D, lw=4)
        t.shape([(640, 960), (700, 930), (600, 1010), (560, 990)], SKIN, lw=4)
        t.line([(585, 990), (600, 900)], (60, 150, 70), 7)
        for a in (-50, -25, 0, 25, 50):
            r = math.radians(a - 90)
            px, py = 600 + 36 * math.cos(r), 880 + 36 * math.sin(r)
            t.shape([(600, 900), (px - 14, py + 8), (px, py - 24) if a == 0 else (px + 6 * math.cos(r), py + 6 * math.sin(r) - 10),
                     (px + 14, py + 8)], (255, 140, 180), lw=3, smooth=True)
        t.circle(600, 890, 9, GOLD, lw=2)
        t.shape([(548, 1000), (610, 960), (612, 1000), (560, 1020)], SKIN, lw=4, smooth=True)  # hand around the stem
    return t.done(outline=7, seed=seed)


def halo(r=330):
    """Golden halo disc with a ring of petals, for behind the goddess's head."""
    t = Toon(2 * r, 2 * r, pad=10)
    for k in range(24):
        a = math.radians(k * 15)
        a1, a2 = a - math.radians(6), a + math.radians(6)
        t.shape([(r + (r - 60) * math.cos(a1), r + (r - 60) * math.sin(a1)), (r + r * 0.98 * math.cos(a), r + r * 0.98 * math.sin(a)),
                 (r + (r - 60) * math.cos(a2), r + (r - 60) * math.sin(a2))], GOLD, lw=3)
    t.circle(r, r, r - 56, (255, 160, 40), lw=5)
    t.circle(r, r, r - 80, (255, 214, 100), lw=3)
    t.circle(r, r, r - 120, (255, 238, 170), lw=0)
    return P.glow(t.done(outline=4, shadow=False), (255, 200, 90), radius=60, strength=1.6)


# ---------------------------------------------------------------- Mahadev carrying Sati (glowing silhouette)

def mahadev_carry(color=(34, 26, 86), sati=(255, 214, 140), rim=(120, 210, 255)):
    """Mahadev walking, carrying Sati in his arms: glowing silhouette, Sati in deep red so she reads clearly."""
    t = Toon(800, 1000)
    c = color
    t.line([(140, 700), (330, 40)], c, 12)                                                   # trishul behind
    t.shape([(300, 90), (330, 40), (360, 90), (346, 70), (330, 0), (314, 70)], c, lw=0)
    t.shape([(300, 70), (360, 70), (372, 40), (356, 60), (304, 60), (288, 40)], c, lw=0)
    t.shape([(250, 520), (330, 520), (270, 760), (220, 960), (160, 950), (215, 750)], c, lw=0, smooth=True)   # back leg
    t.shape([(300, 520), (390, 520), (430, 740), (500, 950), (440, 962), (370, 760)], c, lw=0, smooth=True)   # front leg
    t.shape([(230, 470), (400, 470), (440, 640), (200, 640)], c, lw=0)                       # tiger-skin wrap
    t.shape([(220, 250), (300, 220), (390, 240), (410, 330), (390, 480), (240, 490), (215, 360)], c, lw=0, smooth=True)  # torso
    t.shape([(280, 240), (330, 240), (325, 200), (285, 200)], c, lw=0)                       # neck
    t.circle(305, 160, 52, c, lw=0)                                                          # head
    t.shape([(270, 120), (305, 40), (345, 120)], c, lw=0, smooth=True)                       # jata bun
    t.shape([(260, 130), (160, 220), (110, 330), (170, 300), (230, 230), (262, 200)], c, lw=0, smooth=True)  # jata flowing back
    t.shape([(250, 170), (150, 300), (120, 430), (180, 380), (250, 250)], c, lw=0, smooth=True)
    # his arm behind her, then Sati lying across his arms (head forward, clearly visible)
    t.shape([(360, 260), (470, 330), (500, 390), (470, 400), (400, 330)], c, lw=0, smooth=True)
    s_ = sati
    t.shape([(450, 330), (560, 316), (700, 330), (770, 352), (730, 384), (560, 392), (460, 390)], s_, lw=0, smooth=True)
    t.circle(470, 318, 40, s_, lw=0)                                                         # her head
    t.shape([(436, 330), (500, 340), (500, 540), (468, 590), (436, 540)], (236, 160, 80), lw=0, smooth=True)  # hair hanging
    t.shape([(580, 386), (690, 380), (700, 560), (640, 600), (580, 560)], s_, lw=0, smooth=True)  # sari pallu hanging
    t.line([(582, 560), (640, 598), (700, 560)], (240, 120, 40), 8, smooth=True)            # sari border
    t.line([(530, 388), (536, 500)], s_, 18)                                                 # her arm hanging
    t.circle(536, 504, 12, s_, lw=0)
    t.shape([(380, 320), (660, 396), (652, 424), (380, 372)], c, lw=0, smooth=True)        # his arm under her knees
    s = t.done(outline=0, texture=False, shadow=False)
    s = P.glow(s, rim, radius=34, strength=2.2)
    moon = Toon(80, 80, pad=6)
    moon.shape(ellp(40, 40, 34, 34), (255, 246, 200), lw=0)
    moon.shape(ellp(56, 30, 30, 30), (0, 0, 0, 0), lw=0)
    m = moon.done(outline=0, texture=False, shadow=False).img.resize((56, 56))
    s.img.alpha_composite(m, (int(s.pad + 320), int(s.pad + 60)))
    return s


# ---------------------------------------------------------------- props

def chakra(r=260):
    """Sudarshan chakra: golden serrated wheel with spokes."""
    t = Toon(2 * r, 2 * r, pad=10)
    n = 36
    teeth = []
    for k in range(n):
        a = 2 * math.pi * k / n
        teeth += [(r + r * math.cos(a), r + r * math.sin(a)), (r + (r - 34) * math.cos(a + math.pi / n), r + (r - 34) * math.sin(a + math.pi / n))]
    t.shape(teeth, GOLD, lw=5)
    t.circle(r, r, r - 50, (255, 150, 30), lw=5)
    t.circle(r, r, r - 72, (255, 222, 110), lw=4)
    for k in range(12):
        a = 2 * math.pi * k / 12
        t.line([(r + 50 * math.cos(a), r + 50 * math.sin(a)), (r + (r - 76) * math.cos(a), r + (r - 76) * math.sin(a))], GOLD_D, 12)
    t.circle(r, r, 56, GOLD, lw=5)
    t.circle(r, r, 22, RED, lw=4)
    return P.glow(t.done(outline=5, shadow=False), (255, 190, 60), radius=70, strength=2.0)


def temple(seed=21):
    """Kamakhya temple in a simple cartoon form: beehive (Nilachal style) dome, gold kalash, red flags."""
    t = Toon(760, 700)
    sand, sand_d, ochre = (250, 222, 170), (226, 186, 128), (236, 120, 40)
    t.shape([(0, 640), (760, 640), (740, 700), (20, 700)], (210, 160, 120), lw=5)        # platform
    for x0 in (60, 560):  # small side domes
        t.shape([(x0, 640), (x0 + 140, 640), (x0 + 140, 520), (x0, 520)], sand_d, lw=5)
        t.shape([(x0 - 6, 524), (x0 + 30, 420), (x0 + 70, 380), (x0 + 110, 420), (x0 + 146, 524)], sand, lw=5, smooth=True)
        for k in range(3):
            t.line(spline([(x0 + 20 + k * 50, 520), (x0 + 40 + k * 15, 430), (x0 + 70, 390)], closed=False), sand_d, 4)
        t.line([(x0 + 70, 384), (x0 + 70, 350)], GOLD, 8)
        t.circle(x0 + 70, 346, 10, GOLD, lw=3)
    t.shape([(180, 640), (580, 640), (580, 430), (180, 430)], sand_d, lw=5)                # main hall
    dome = [(160, 440), (190, 320), (240, 210), (300, 140), (380, 108), (460, 140), (520, 210), (570, 320), (600, 440)]
    t.shape(dome, sand, lw=6, smooth=True)
    for k in range(7):  # beehive ribs
        x = 200 + k * 60
        t.line(spline([(x, 436), ((x + 380) / 2 + (x - 380) * 0.3, 260), (380, 116)], closed=False), sand_d, 5)
    for y in (380, 300, 220):  # bands
        w = {380: 196, 300: 168, 220: 122}[y]
        t.line(spline([(380 - w, y + 8), (380, y + 18), (380 + w, y + 8)], closed=False), ochre, 7)
    t.line([(380, 112), (380, 40)], GOLD, 10)                                               # kalash
    t.circle(380, 84, 22, GOLD, lw=4)
    t.circle(380, 46, 12, GOLD, lw=3)
    t.line([(380, 40), (380, -20)], LINE, 5)
    t.shape([(384, -20), (460, -2), (384, 16)], RED, lw=4)                                  # flag
    t.shape([(320, 640), (440, 640), (440, 520), (380, 480), (320, 520)], (110, 40, 30), lw=5)  # door
    t.shape([(334, 640), (426, 640), (426, 528), (380, 498), (334, 528)], (60, 24, 20), lw=0)
    t.line([(180, 446), (580, 446)], RED, 10)                                               # red cloth band
    for k in range(9):
        t.circle(200 + k * 45, 452, 8, GOLD, lw=2)
    return t.done(outline=7, seed=seed)


def doors(open_k=0.0):
    """Two big temple doors (for the closed / open moments). open_k 0 = shut, 1 = open."""
    t = Toon(760, 900)
    t.shape([(0, 0), (760, 0), (760, 900), (0, 900)], (120, 46, 30), lw=6)
    w = 330 * (1 - open_k) + 60 * open_k
    gap = (380 - w)
    if open_k > 0:
        t.shape([(50, 70), (710, 70), (710, 900), (50, 900)], (255, 236, 170), lw=0)
    for side in (-1, 1):
        x0 = 380 - w if side < 0 else 380
        x0 = 50 if side < 0 else 710 - w
        t.shape([(x0, 70), (x0 + w, 70), (x0 + w, 900), (x0, 900)], (200, 110, 40), lw=5)
        for r in range(4):
            for c in range(2):
                bx = x0 + 20 + c * (w - 40) / 2
                t.shape([(bx, 100 + r * 190), (bx + (w - 60) / 2, 100 + r * 190), (bx + (w - 60) / 2, 260 + r * 190), (bx, 260 + r * 190)],
                        (176, 90, 30), lw=3)
                t.circle(bx + (w - 60) / 4, 180 + r * 190, 8, GOLD, lw=2)
        t.circle(x0 + (w - 40 if side < 0 else 40), 500, 18, GOLD, lw=4)
    t.shape([(0, 0), (760, 0), (760, 70), (0, 70)], (150, 60, 30), lw=5)
    for k in range(13):
        t.circle(30 + k * 58, 74, 14, (255, 140, 0), lw=3)  # marigold torana
    return t.done(outline=6)


def shila(red=0.0, seed=31):
    """The sacred rock in the cave, with flowers; red=0..1 tints the spring water (symbolic)."""
    t = Toon(900, 520)
    t.shape([(0, 520), (40, 380), (160, 300), (330, 250), (450, 240), (570, 250), (740, 300), (860, 380), (900, 520)],
            (96, 74, 70), lw=6, smooth=True)
    t.shape([(120, 520), (200, 400), (340, 340), (450, 330), (560, 340), (700, 400), (780, 520)], (126, 98, 90), lw=5, smooth=True)
    t.shape([(436, 330), (450, 336), (470, 520), (430, 520)], (50, 34, 34), lw=3)           # the cleft
    w = tuple(int(a + (b - a) * red) for a, b in zip((150, 220, 255), (230, 40, 50)))
    t.shape([(300, 520), (380, 470), (450, 455), (520, 470), (600, 520)], w, lw=4, smooth=True)   # pool
    rng = random.Random(seed)
    for k in range(16):  # marigolds and hibiscus around
        x = rng.choice([rng.uniform(40, 300), rng.uniform(600, 860)])
        y = rng.uniform(440, 510)
        if k % 3 == 0:
            for a in range(5):
                r = math.radians(a * 72)
                t.circle(x + 16 * math.cos(r), y + 16 * math.sin(r), 14, (232, 20, 50), lw=2)
            t.circle(x, y, 7, GOLD, lw=2)
        else:
            t.circle(x, y, 20, (255, 150, 0), lw=3)
            t.circle(x, y, 10, (255, 200, 40), lw=0)
    t.shape([(330, 380), (420, 370), (410, 430), (320, 440)], RED, lw=3, smooth=True)     # red cloth on the rock
    return t.done(outline=7, seed=seed)


def water_line(h=300, red=0.0):
    col = tuple(int(a + (b - a) * red) for a, b in zip((190, 236, 255), (240, 50, 60)))
    t = Toon(40, h, pad=10)
    t.shape([(14, 0), (26, 0), (30, h), (10, h)], col, lw=0)
    for y in range(0, h, 40):
        t.line([(20, y), (22, y + 18)], (255, 255, 255), 3)
    return P.glow(t.done(outline=0, texture=False, shadow=False), col, radius=16, strength=1.4)


def flame(seed=41, scale=1.0):
    t = Toon(300, 420)
    t.shape([(150, 0), (240, 170), (280, 300), (240, 400), (60, 400), (20, 300), (70, 170)], (255, 110, 20), lw=5, smooth=True)
    t.shape([(150, 90), (210, 220), (230, 320), (200, 390), (100, 390), (70, 320), (100, 220)], (255, 190, 40), lw=0, smooth=True)
    t.shape([(150, 200), (185, 280), (180, 360), (120, 360), (115, 280)], (255, 246, 180), lw=0, smooth=True)
    return P.glow(t.done(outline=6, shadow=False), (255, 140, 40), radius=50, strength=1.8)


def kund():
    t = Toon(640, 220)
    t.shape([(0, 60), (640, 60), (600, 220), (40, 220)], (200, 90, 50), lw=6)
    for r in range(2):
        for c in range(8):
            x = 40 + c * 72 + (36 if r else 0)
            t.shape([(x, 80 + r * 64), (x + 64, 80 + r * 64), (x + 60, 136 + r * 64), (x + 4, 136 + r * 64)], (226, 120, 70), lw=3)
    t.shape([(-10, 40), (650, 40), (650, 70), (-10, 70)], (240, 160, 90), lw=5)
    return t.done(outline=6)


def orb(r=40, color=(255, 220, 120)):
    t = Toon(2 * r, 2 * r, pad=6)
    t.circle(r, r, r, (255, 250, 220), lw=0)
    return P.glow(t.done(outline=0, texture=False, shadow=False), color, radius=int(r * 1.2), strength=2.2)


def hill(w, h, color, seed=5, peak=0.5):
    t = Toon(w, h)
    t.shape([(0, h), (w * 0.08, h * 0.5), (w * peak * 0.6, h * 0.12), (w * peak, 0), (w * (peak + (1 - peak) * 0.4), h * 0.12),
             (w * 0.92, h * 0.5), (w, h)], color, lw=6, smooth=True)
    rng = random.Random(seed)
    dark = tuple(int(c * 0.78) for c in color)
    for k in range(int(w / 50)):  # little trees
        x = rng.uniform(w * 0.1, w * 0.9)
        y = rng.uniform(h * 0.35, h * 0.95)
        t.shape(ellp(x, y, 26, 34), dark, lw=3)
    return t.done(outline=6, seed=seed)


def river(w, h, color=(40, 180, 210)):
    t = Toon(w, h)
    t.shape([(0, h * 0.2), (w * 0.3, 0), (w * 0.7, h * 0.15), (w, 0), (w, h), (0, h)], color, lw=6, smooth=False)
    rng = random.Random(3)
    for k in range(int(w / 70)):
        x, y = rng.uniform(0, w - 60), rng.uniform(h * 0.3, h * 0.9)
        t.line([(x, y), (x + 25, y - 8), (x + 50, y)], (230, 250, 255), 5, smooth=True)
    return t.done(outline=6, shadow=False)


def cloud(w=420, color=(236, 240, 250)):
    t = Toon(w, int(w * 0.45))
    h = w * 0.45
    t.shape([(0, h), (w * 0.08, h * 0.55), (w * 0.25, h * 0.4), (w * 0.35, h * 0.1), (w * 0.55, 0), (w * 0.7, h * 0.25),
             (w * 0.88, h * 0.35), (w, h)], color, lw=5, smooth=True)
    return t.done(outline=5, shadow=False)


def rain(W, H, seed=7, n=260, color=(220, 235, 255)):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = random.Random(seed)
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        L = rng.uniform(30, 60)
        d.line([(x, y), (x - L * 0.25, y + L)], fill=color + (150,), width=3)
    return P.Spr(img, 0, W, H)


def red_cloth():
    t = Toon(260, 200)
    t.shape([(0, 20), (260, 0), (240, 200), (120, 170), (20, 200)], RED, lw=5, smooth=False)
    t.line([(10, 40), (250, 22)], GOLD, 10)
    return t.done(outline=5)

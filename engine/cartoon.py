"""Bright 2D cartoon characters with bold outlines (story 02 style).

Flat bright colours, thick dark outlines, big expressive eyes. Gold halo only on the divine.
Free and offline: Pillow + numpy. Returns paper.Spr sprites, so they work in engine.Scene / Item.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import paper as P

INK = (34, 22, 30)          # outline colour
GOLD = (255, 196, 40)
GOLD_D = (214, 140, 20)
WHITE = (255, 255, 255)
RED = (220, 40, 50)
GREEN = (40, 170, 90)
PINK = (255, 120, 170)
YELLOW = (255, 212, 40)


class Pen:
    """Draws in local coords (0..w, 0..h) on a supersampled RGBA canvas."""

    def __init__(self, w, h, pad=60, ss=3, ow=6):
        self.w, self.h, self.pad, self.ss, self.ow = w, h, pad, ss, ow
        self.img = Image.new("RGBA", ((w + 2 * pad) * ss, (h + 2 * pad) * ss), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def p(self, x, y):
        return ((x + self.pad) * self.ss, (y + self.pad) * self.ss)

    def pts(self, pts):
        return [self.p(x, y) for x, y in pts]

    def poly(self, pts, fill, ol=True, ow=None):
        ow = self.ow if ow is None else ow
        self.d.polygon(self.pts(pts), fill=fill + (255,) if len(fill) == 3 else fill,
                       outline=INK + (255,) if ol else None, width=int(ow * self.ss) if ol else 0)

    def ell(self, cx, cy, rx, ry, fill, ol=True, ow=None):
        ow = self.ow if ow is None else ow
        x0, y0 = self.p(cx - rx, cy - ry)
        x1, y1 = self.p(cx + rx, cy + ry)
        self.d.ellipse([x0, y0, x1, y1], fill=fill + (255,) if fill and len(fill) == 3 else fill,
                       outline=INK + (255,) if ol else None, width=int(ow * self.ss) if ol else 0)

    def line(self, pts, color, w):
        q = self.pts(pts)
        self.d.line(q, fill=color + (255,), width=int(w * self.ss), joint="curve")
        r = w * self.ss / 2
        for x, y in (q[0], q[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=color + (255,))

    def limb(self, pts, r, fill):
        """A rounded arm/leg along a polyline, with a bold outline."""
        self.line(pts, INK, 2 * r + 2 * self.ow)
        self.line(pts, fill, 2 * r)

    def arc(self, cx, cy, rx, ry, a0, a1, color=INK, w=None):
        w = self.ow if w is None else w
        pts = P.ell(cx, cy, rx, ry, n=24, a0=a0, a1=a1)
        self.d.line(self.pts(pts), fill=color + (255,), width=int(w * self.ss), joint="curve")

    def done(self, shadow=True):
        img = self.img.resize((self.w + 2 * self.pad, self.h + 2 * self.pad), Image.LANCZOS)
        if shadow:
            a = img.getchannel("A").filter(ImageFilter.GaussianBlur(9))
            sh = Image.new("RGBA", img.size, (40, 20, 10, 0))
            sh.putalpha(a.point(lambda v: int(v * 0.35)))
            out = Image.new("RGBA", img.size, (0, 0, 0, 0))
            out.alpha_composite(sh, (6, 9))
            out.alpha_composite(img)
            img = out
        return P.Spr(img, self.pad, self.w, self.h)


# ---------------------------------------------------------------- shared parts

def eyes(c, cx, cy, gap, r=1.0, look=(0, 0), lids=None):
    """Big cartoon eyes: white, coloured iris, black pupil, two shine dots."""
    for s in (-1, 1):
        ex = cx + s * gap
        c.ell(ex, cy, 17 * r, 21 * r, WHITE, ow=4)
        ix, iy = ex + look[0] * 5 * r, cy + 2 * r + look[1] * 4 * r
        c.ell(ix, iy, 11.5 * r, 14 * r, (90, 50, 25), ol=False)
        c.ell(ix, iy + 1 * r, 7 * r, 8.5 * r, (15, 10, 10), ol=False)
        c.ell(ix - 4 * r, iy - 5 * r, 4 * r, 4 * r, WHITE, ol=False)
        c.ell(ix + 4 * r, iy + 4 * r, 2 * r, 2 * r, WHITE, ol=False)
        if lids:  # upper eyelid line (calm, gentle look)
            c.arc(ex, cy + 2 * r, 18 * r, 22 * r, 200, 340, INK, 4)


def brows(c, cx, cy, gap, r=1.0, color=INK):
    for s in (-1, 1):
        c.arc(cx + s * gap, cy + 10 * r, 16 * r, 10 * r, 215, 325, color, 4.5)


def smile(c, cx, cy, wdt=18, open_=False):
    if open_:
        c.poly([(cx - wdt, cy), (cx + wdt, cy)] + P.ell(cx, cy, wdt, wdt * 0.7, n=14, a0=0, a1=180)[1:-1],
               (170, 40, 50), ow=3.5)
    else:
        c.arc(cx, cy - 6, wdt, 12, 30, 150, INK, 4.5)


def halo(c, cx, cy, r):
    """Gold halo disc with a ring of points (only for the divine)."""
    n = 24
    pts = []
    for i in range(2 * n):
        a = math.pi * i / n
        rr = r * (1.12 if i % 2 == 0 else 0.98)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    c.poly(pts, (255, 214, 90), ow=4)
    c.ell(cx, cy, r * 0.9, r * 0.9, (255, 232, 140), ow=4)
    c.ell(cx, cy, r * 0.7, r * 0.7, (255, 244, 190), ol=False)


def chakra(c, cx, cy, r):
    n = 12
    pts = []
    for i in range(2 * n):
        a = math.pi * i / n
        rr = r * (1.22 if i % 2 == 0 else 1.0)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    c.poly(pts, (255, 150, 30), ow=4)
    c.ell(cx, cy, r * 0.92, r * 0.92, GOLD, ow=4)
    for i in range(8):
        a = math.pi * i / 4
        c.line([(cx, cy), (cx + r * 0.85 * math.cos(a), cy + r * 0.85 * math.sin(a))], GOLD_D, 3.5)
    c.ell(cx, cy, r * 0.3, r * 0.3, RED, ow=3.5)


def shankh(c, cx, cy, s=1.0):
    body = [(cx - 26 * s, cy - 6 * s), (cx - 10 * s, cy - 30 * s), (cx + 14 * s, cy - 28 * s), (cx + 30 * s, cy - 6 * s),
            (cx + 24 * s, cy + 18 * s), (cx + 4 * s, cy + 44 * s), (cx - 6 * s, cy + 40 * s), (cx - 20 * s, cy + 16 * s)]
    c.poly(body, (255, 252, 240), ow=4)
    c.arc(cx + 2 * s, cy - 4 * s, 16 * s, 14 * s, 160, 420, (200, 170, 140), 3.5)
    c.arc(cx + 2 * s, cy - 4 * s, 7 * s, 6 * s, 160, 420, (200, 170, 140), 3.5)


def gada(c, x, y0, y1):
    c.line([(x, y0), (x, y1)], INK, 18)
    c.line([(x, y0), (x, y1)], GOLD_D, 10)
    c.ell(x, y0 - 22, 30, 34, GOLD, ow=5)
    c.ell(x - 8, y0 - 32, 8, 10, (255, 240, 170), ol=False)
    c.ell(x, y0 + 14, 14, 7, RED, ow=3.5)


def lotus(c, cx, cy, s=1.0, col=PINK):
    for a, rx in ((-50, 1), (50, 1), (-25, 1), (25, 1), (0, 1)):
        th = math.radians(a - 90)
        px, py = cx + 22 * s * math.cos(th), cy + 22 * s * math.sin(th)
        c.poly(P.ell(px, py, 13 * s, 26 * s, n=16), col, ow=3.5)
    c.ell(cx, cy - 4 * s, 10 * s, 8 * s, YELLOW, ow=3)


def hand(c, x, y, skin, r=15):
    c.ell(x, y, r, r * 1.05, skin, ow=4.5)


def bangles(c, x, y, n=3, col=GOLD):
    for i in range(n):
        c.ell(x, y + i * 7, 16, 5, col, ow=2.5)


# ---------------------------------------------------------------- divine figures (with halo)

def deity(kind="balaji"):
    """kind='balaji' (Sri Venkateswara of Tirumala) or 'vishnu' (Vishnu in Vaikuntha)."""
    W, H = 460, 820
    c = Pen(W, H, pad=90)
    cx = W / 2
    if kind == "balaji":
        skin, skin_d = (52, 72, 150), (36, 50, 110)
        dhoti, border = (255, 205, 30), (210, 40, 60)
    else:
        skin, skin_d = (90, 150, 235), (60, 110, 190)
        dhoti, border = (255, 200, 40), (40, 140, 90)
    hy = 210  # head centre

    halo(c, cx, hy - 50, 185)

    # upper arms raised (behind the body), holding chakra and shankh
    c.limb([(cx - 78, 300), (cx - 150, 250), (cx - 150, 175)], 19, skin)
    c.limb([(cx + 78, 300), (cx + 150, 250), (cx + 150, 175)], 19, skin)
    bangles(c, cx - 150, 190, 2)
    bangles(c, cx + 150, 190, 2)
    hand(c, cx - 150, 168, skin)
    hand(c, cx + 150, 168, skin)
    chakra(c, cx - 150, 118, 38)
    shankh(c, cx + 152, 118, 1.0)

    # legs / dhoti
    c.poly([(cx - 70, 450), (cx + 70, 450), (cx + 92, 735), (cx - 92, 735)], dhoti)
    c.poly([(cx - 92, 735), (cx + 92, 735), (cx + 95, 752), (cx - 95, 752)], border, ow=4)
    for dx in (-40, 0, 40):  # pleats
        c.line([(cx + dx * 0.8, 470), (cx + dx * 1.1, 732)], (225, 160, 20), 4)
    c.poly([(cx - 18, 450), (cx + 18, 450), (cx + 12, 700), (cx - 12, 700)], (255, 225, 90), ow=4)  # front pleat
    # feet on a lotus pedestal
    c.poly([(cx - 130, 800), (cx + 130, 800), (cx + 104, 770), (cx - 104, 770)], (240, 110, 150), ow=5)
    for i in range(-3, 4):
        c.poly(P.ell(cx + i * 34, 770, 20, 14, n=14, a0=180, a1=360), (255, 150, 185), ow=3.5)
    c.ell(cx - 38, 760, 30, 13, skin, ow=4.5)
    c.ell(cx + 38, 760, 30, 13, skin, ow=4.5)

    # torso
    c.poly([(cx - 92, 275), (cx + 92, 275), (cx + 78, 360), (cx + 66, 455), (cx - 66, 455), (cx - 78, 360)], skin)
    c.poly([(cx - 72, 432), (cx + 72, 432), (cx + 74, 466), (cx - 74, 466)], border, ow=4.5)  # waist sash
    c.ell(cx, 449, 16, 16, GOLD, ow=3.5)
    # sacred thread + necklaces + garland
    c.line([(cx - 70, 285), (cx + 55, 440)], (255, 250, 235), 4)
    c.arc(cx, 270, 62, 40, 20, 160, GOLD_D, 9)
    c.arc(cx, 270, 62, 40, 20, 160, GOLD, 5)
    c.arc(cx, 282, 74, 74, 25, 155, GOLD_D, 9)
    c.arc(cx, 282, 74, 74, 25, 155, GOLD, 5)
    for k in range(3):
        c.ell(cx - 30 + 30 * k, 352 + (8 if k == 1 else 0), 9, 11, RED if k == 1 else GREEN, ow=3)
    for side in (-1, 1):  # flower garland down to the knees
        for i in range(14):
            u = i / 13
            gx = cx + side * (88 - 28 * u + 10 * math.sin(u * 3))
            gy = 285 + 360 * u
            c.ell(gx, gy, 11, 11, (255, 120, 40) if i % 2 else (255, 240, 120), ow=3)

    # lower arms: right hand (viewer's left) points to the feet (varada), left hand on hip (kati)
    c.limb([(cx - 92, 292), (cx - 120, 390), (cx - 112, 470)], 19, skin)
    bangles(c, cx - 112, 448, 2)
    c.poly([(cx - 126, 476), (cx - 98, 476), (cx - 100, 520), (cx - 112, 530), (cx - 124, 520)], skin, ow=4.5)
    if kind == "vishnu":  # lower left hand holds the gada
        c.limb([(cx + 92, 292), (cx + 126, 380), (cx + 140, 455)], 19, skin)
        bangles(c, cx + 128, 400, 2)
        gada(c, cx + 140, 410, 790)
        hand(c, cx + 140, 462, skin, 17)
    else:  # Balaji: left hand rests on the hip (kati hasta)
        c.limb([(cx + 92, 292), (cx + 122, 380), (cx + 82, 452)], 19, skin)
        bangles(c, cx + 112, 395, 2)
        hand(c, cx + 78, 455, skin)
    if kind == "vishnu":  # Vishnu holds gada and lotus instead
        lotus(c, cx - 112, 545, 0.9)

    # neck, ears, head
    c.poly([(cx - 26, 250), (cx + 26, 250), (cx + 30, 290), (cx - 30, 290)], skin_d)
    for s in (-1, 1):
        c.ell(cx + s * 66, hy + 8, 14, 20, skin, ow=4.5)
        c.ell(cx + s * 70, hy + 40, 13, 16, GOLD, ow=4)  # makara kundala
        c.ell(cx + s * 70, hy + 40, 5, 6, RED, ol=False)
    c.ell(cx, hy, 68, 72, skin, ow=6)
    eyes(c, cx, hy + 14, 28, 1.05, lids=True)
    c.poly([(cx - 5, hy + 32), (cx, hy + 22), (cx + 6, hy + 38), (cx - 2, hy + 42)], skin_d, ow=3)  # nose
    smile(c, cx, hy + 56, 17)
    if kind == "balaji":  # Sri Vaishnava namam: white U with a red centre line
        c.poly([(cx - 24, hy - 70), (cx - 12, hy - 70), (cx - 8, hy - 10), (cx + 8, hy - 10), (cx + 12, hy - 70),
                (cx + 24, hy - 70), (cx + 18, hy - 2), (cx - 18, hy - 2)], WHITE, ow=3.5)
        c.poly([(cx - 4, hy - 70), (cx + 4, hy - 70), (cx + 3, hy - 14), (cx - 3, hy - 14)], RED, ow=2.5)
    else:
        c.poly([(cx - 10, hy - 52), (cx + 10, hy - 52), (cx + 6, hy - 18), (cx - 6, hy - 18)], (255, 245, 230), ow=3)
        c.line([(cx, hy - 50), (cx, hy - 22)], RED, 4)

    # tall crown (kireetam)
    if kind == "balaji":
        crown = [(cx - 66, hy - 62), (cx + 66, hy - 62), (cx + 54, hy - 120), (cx + 34, hy - 190),
                 (cx + 16, hy - 222), (cx - 16, hy - 222), (cx - 34, hy - 190), (cx - 54, hy - 120)]
        top = hy - 222
    else:
        crown = [(cx - 64, hy - 58), (cx + 64, hy - 58), (cx + 50, hy - 112), (cx + 26, hy - 160),
                 (cx - 26, hy - 160), (cx - 50, hy - 112)]
        top = hy - 160
    c.poly(crown, GOLD)
    for k, yy in enumerate(range(int(hy - 80), int(top + 10), -36)):
        wv = 48 - k * 9
        c.line([(cx - wv, yy), (cx + wv, yy)], GOLD_D, 4)
    c.poly([(cx - 70, hy - 52), (cx + 70, hy - 52), (cx + 66, hy - 72), (cx - 66, hy - 72)], GOLD, ow=4.5)
    for k, col in enumerate((GREEN, RED, (60, 120, 230), RED, GREEN)):
        c.ell(cx - 44 + 22 * k, hy - 62, 7, 7, col, ow=2.5)
    c.ell(cx, hy - 108, 15, 18, RED, ow=4)
    c.ell(cx, top - 14, 14, 16, GOLD, ow=4)
    c.ell(cx - 4, top - 18, 4, 5, WHITE, ol=False)
    spr = c.done()
    return P.glow(spr, (255, 210, 90), radius=60, strength=1.4)


# ---------------------------------------------------------------- devotees (no halo)

def devotee(kind="man"):
    """kind: 'man' (pilgrim), 'woman' (pilgrim in saree), 'priest' (archaka with aarti lamp)."""
    W, H = 300, 640
    c = Pen(W, H, pad=50)
    cx = W / 2
    skin = {"man": (214, 150, 105), "woman": (230, 170, 125), "priest": (196, 132, 90)}[kind]
    skin_d = P.shade(skin, 0.82)
    hy = 140

    if kind == "woman":
        c.limb([(cx + 20, hy - 20), (cx + 70, hy + 60), (cx + 60, hy + 200)], 16, (40, 25, 25))  # braid
        for i in range(5):
            c.ell(cx + 66 - i * 1.5, hy + 70 + i * 26, 13, 10, (40, 25, 25), ow=3)
        c.ell(cx + 60, hy + 210, 12, 12, (255, 140, 40), ow=3)  # flower at braid end
    # legs / lower clothes
    if kind == "man":
        c.poly([(cx - 58, 360), (cx + 58, 360), (cx + 66, 600), (cx - 66, 600)], (250, 250, 245))
        c.poly([(cx - 66, 585), (cx + 66, 585), (cx + 67, 600), (cx - 67, 600)], (240, 150, 30), ow=4)
    elif kind == "woman":
        c.poly([(cx - 60, 340), (cx + 60, 340), (cx + 82, 605), (cx - 82, 605)], (240, 60, 120))
        c.poly([(cx - 82, 585), (cx + 82, 585), (cx + 84, 605), (cx - 84, 605)], GOLD, ow=4)
        for dx in (-30, 0, 30):
            c.line([(cx + dx, 360), (cx + dx * 1.3, 585)], (200, 40, 95), 4)
    else:
        c.poly([(cx - 58, 340), (cx + 58, 340), (cx + 64, 600), (cx - 64, 600)], (255, 150, 30))
        c.poly([(cx - 64, 585), (cx + 64, 585), (cx + 65, 600), (cx - 65, 600)], RED, ow=4)
    for s in (-1, 1):  # feet
        c.ell(cx + s * 28, 612, 26, 11, skin, ow=4.5)

    # torso
    if kind == "man":
        c.poly([(cx - 70, 205), (cx + 70, 205), (cx + 62, 380), (cx - 62, 380)], (250, 250, 245))
        c.poly([(cx - 70, 205), (cx - 30, 205), (cx + 62, 330), (cx + 50, 360)], (245, 140, 30), ow=4.5)  # angavastram
    elif kind == "woman":
        c.poly([(cx - 64, 205), (cx + 64, 205), (cx + 58, 290), (cx - 58, 290)], GREEN)  # blouse
        c.poly([(cx - 58, 290), (cx + 58, 290), (cx + 60, 350), (cx - 60, 350)], skin_d)
        c.poly([(cx + 64, 205), (cx + 30, 205), (cx - 60, 320), (cx - 62, 360), (cx - 30, 360), (cx + 62, 260)],
               (240, 60, 120), ow=4.5)  # pallu
        c.line([(cx + 46, 214), (cx - 44, 345)], GOLD, 5)
    else:
        c.poly([(cx - 66, 205), (cx + 66, 205), (cx + 58, 350), (cx - 58, 350)], skin)
        c.line([(cx - 55, 212), (cx + 46, 340)], (255, 250, 235), 4)
        c.poly([(cx - 62, 330), (cx + 62, 330), (cx + 64, 352), (cx - 64, 352)], RED, ow=4)
        c.ell(cx, 232, 8, 8, (130, 60, 40), ow=2.5)  # tulasi bead

    # arms: hands folded in namaste (priest holds an aarti plate)
    sleeve = {"man": (250, 250, 245), "woman": GREEN, "priest": skin}[kind]
    if kind == "priest":
        c.limb([(cx - 62, 220), (cx - 72, 300), (cx - 10, 318)], 15, skin)
        c.limb([(cx + 62, 220), (cx + 72, 300), (cx + 10, 318)], 15, skin)
        c.ell(cx, 318, 62, 14, GOLD, ow=4.5)
        c.ell(cx, 314, 50, 8, GOLD_D, ol=False)
        c.poly([(cx - 18, 312), (cx + 18, 312), (cx + 12, 296), (cx - 12, 296)], GOLD_D, ow=3.5)
        c.poly([(cx, 248), (cx + 13, 280), (cx, 297), (cx - 13, 280)], (255, 150, 30), ow=3.5)
        c.poly([(cx, 264), (cx + 6, 282), (cx, 292), (cx - 6, 282)], (255, 240, 150), ol=False)
        for s in (-1, 1):
            c.ell(cx + s * 30, 318, 12, 12, skin, ow=4)
    else:
        c.limb([(cx - 62, 220), (cx - 70, 290), (cx - 8, 258)], 15, sleeve)
        c.limb([(cx + 62, 220), (cx + 70, 290), (cx + 8, 258)], 15, sleeve)
        c.poly([(cx, 205), (cx + 16, 262), (cx + 10, 276), (cx - 10, 276), (cx - 16, 262)], skin, ow=4.5)
        c.line([(cx, 214), (cx, 270)], INK, 3)
        if kind == "woman":
            bangles(c, cx - 22, 268, 2, RED)
            bangles(c, cx + 22, 268, 2, RED)

    # head
    c.poly([(cx - 20, 180), (cx + 20, 180), (cx + 22, 212), (cx - 22, 212)], skin_d)
    for s in (-1, 1):
        c.ell(cx + s * 56, hy + 8, 11, 16, skin, ow=4)
    if kind == "woman":
        c.ell(cx, hy - 14, 64, 58, (40, 25, 25), ow=5)
    c.ell(cx, hy, 58, 62, skin, ow=5.5)
    if kind == "man":
        c.poly([(cx - 58, hy - 6), (cx - 50, hy - 46), (cx - 10, hy - 66), (cx + 36, hy - 60), (cx + 60, hy - 20),
                (cx + 56, hy - 4), (cx + 30, hy - 36), (cx - 20, hy - 40)], (35, 25, 25), ow=4.5)
        c.poly([(cx - 4, hy - 34), (cx + 4, hy - 34), (cx + 3, hy - 10), (cx - 3, hy - 10)], RED, ow=2)
    elif kind == "woman":
        c.poly([(cx - 58, hy - 2), (cx - 40, hy - 50), (cx, hy - 64), (cx + 40, hy - 50), (cx + 58, hy - 2),
                (cx + 40, hy - 30), (cx, hy - 44), (cx - 40, hy - 30)], (40, 25, 25), ow=4.5)
        c.ell(cx, hy - 22, 6, 6, RED, ow=2.5)
        for s in (-1, 1):
            c.ell(cx + s * 58, hy + 30, 6, 8, GOLD, ow=2.5)
    else:  # priest: shaved head with tuft and namam
        c.ell(cx + 6, hy - 66, 12, 9, (35, 25, 25), ow=3)
        c.poly([(cx - 18, hy - 48), (cx - 9, hy - 48), (cx - 6, hy - 14), (cx + 6, hy - 14), (cx + 9, hy - 48),
                (cx + 18, hy - 48), (cx + 13, hy - 8), (cx - 13, hy - 8)], WHITE, ow=2.5)
        c.poly([(cx - 3, hy - 48), (cx + 3, hy - 48), (cx + 2, hy - 18), (cx - 2, hy - 18)], RED, ow=1.5)
    eyes(c, cx, hy + 12, 24, 0.95, look=(0, -0.4))
    brows(c, cx, hy - 14, 24, 0.95)
    c.arc(cx + 2, hy + 30, 6, 8, 300, 420, skin_d, 4)
    smile(c, cx, hy + 46, 14, open_=(kind != "priest"))
    return c.done()


# ---------------------------------------------------------------- character sheet

def sheet(path, W=2400, H=1350):
    """Paper-cut background with all characters, for approval."""
    bg = P.sky(W, H, (255, 196, 120), (255, 236, 190), seed=3)
    canvas = bg.convert("RGBA") if hasattr(bg, "convert") else bg
    hills = P.hill(W, 420, (120, 190, 90), seed=5, base=0.25, amp=0.1)
    canvas.alpha_composite(hills.img, (-hills.pad, H - 420 - hills.pad + 30))
    ground = P.hill(W, 260, (90, 160, 70), seed=6, base=0.2, amp=0.05)
    canvas.alpha_composite(ground.img, (-ground.pad, H - 260 - ground.pad + 40))
    figs = [(devotee("priest"), "पुजारी", 0.95), (devotee("woman"), "भक्त (महिला)", 0.95),
            (deity("balaji"), "श्री वेंकटेश्वर (बालाजी)", 1.0), (deity("vishnu"), "भगवान विष्णु (वैकुंठ)", 1.0),
            (devotee("man"), "भक्त (पुरुष)", 0.95)]
    xs = [260, 640, 1130, 1700, 2150]
    for (spr, label, sc), x in zip(figs, xs):
        img = spr.img
        if sc != 1:
            img = img.resize((int(img.width * sc), int(img.height * sc)), Image.LANCZOS)
        foot = H - 150
        canvas.alpha_composite(img, (int(x - (spr.pad + spr.w / 2) * sc), int(foot - (spr.pad + spr.h) * sc)))
        card = P.text_card(label, size=40, kind="sans", ink=(70, 15, 10), paper=(250, 240, 214), maxw=520,
                           padx=24, pady=12, border=(214, 130, 40), seed=len(label))
        canvas.alpha_composite(card.img, (int(x - card.pad - card.w / 2), int(H - 125 - card.pad)))
    canvas.convert("RGB").save(path, quality=92)
    return path


if __name__ == "__main__":
    import sys
    sheet(sys.argv[1] if len(sys.argv) > 1 else "characters.jpg")

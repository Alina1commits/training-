"""2D cartoon characters (clean outlines, flat colours, one soft shade, expressive faces).
They return paper.Spr sprites, so they drop into the same scenes as the paper-cut backgrounds."""
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import paper as P

INK = (40, 26, 30)
GOLD = (240, 190, 60)
SS = 3


def _smooth(pts, n=10):
    """Closed Catmull-Rom curve through pts."""
    out = []
    k = len(pts)
    for i in range(k):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % k], pts[(i + 2) % k]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
                                    + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    return out


def _dark(c, f=0.8):
    return tuple(int(v * f) for v in c)


class Art:
    def __init__(self, w, h, pad=30):
        self.w, self.h, self.pad = w, h, pad
        self.size = ((w + 2 * pad) * SS, (h + 2 * pad) * SS)
        self.img = Image.new("RGBA", self.size, (0, 0, 0, 0))
        self.union = Image.new("L", self.size, 0)

    def p(self, x, y):
        return ((x + self.pad) * SS, (y + self.pad) * SS)

    def s(self, v):
        return v * SS

    # -------- primitives drawn into a mask
    def _draw(self, d, prim):
        kind = prim[0]
        if kind == "ell":
            _, cx, cy, rx, ry = prim
            (x0, y0), (x1, y1) = self.p(cx - rx, cy - ry), self.p(cx + rx, cy + ry)
            d.ellipse((x0, y0, x1, y1), fill=255)
        elif kind in ("poly", "spoly"):
            pts = prim[1] if kind == "poly" else _smooth(prim[1])
            d.polygon([self.p(x, y) for x, y in pts], fill=255)
        elif kind == "cap":  # capsule through a list of points with radius r
            _, pts, r = prim
            q = [self.p(x, y) for x, y in pts]
            d.line(q, fill=255, width=int(2 * r * SS), joint="curve")
            for x, y in q:
                d.ellipse((x - r * SS, y - r * SS, x + r * SS, y + r * SS), fill=255)
        elif kind == "rrect":
            _, x0, y0, x1, y1, r = prim
            d.rounded_rectangle((*self.p(x0, y0), *self.p(x1, y1)), radius=r * SS, fill=255)

    def mask(self, *prims):
        m = Image.new("L", self.size, 0)
        d = ImageDraw.Draw(m)
        for pr in prims:
            self._draw(d, pr)
        return m

    def part(self, prims, fill, shade=0.84, line=1.6, clip=None, sdir=(1, 1)):
        m = self.mask(*prims) if isinstance(prims, list) else prims
        if clip is not None:
            m = ImageChops.multiply(m, clip)
        layer = Image.new("RGBA", self.size, fill + (255,))
        layer.putalpha(m)
        self.img.alpha_composite(layer)
        if shade:
            k = int(6 * SS)
            sh = ImageChops.offset(m, -k * sdir[0], -k * sdir[1])
            band = ImageChops.subtract(m, sh).filter(ImageFilter.GaussianBlur(SS * 1.5))
            band = ImageChops.multiply(band, m)
            sl = Image.new("RGBA", self.size, _dark(fill, shade) + (255,))
            sl.putalpha(band)
            self.img.alpha_composite(sl)
        if line:
            n = int(line * SS) * 2 + 1
            edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(n)))
            el = Image.new("RGBA", self.size, INK + (255,))
            el.putalpha(edge)
            self.img.alpha_composite(el)
        self.union = ImageChops.lighter(self.union, m)
        return m

    # -------- direct details (face lines etc.)
    def d(self):
        return ImageDraw.Draw(self.img)

    def line(self, pts, w=2.5, color=INK):
        self.d().line([self.p(x, y) for x, y in pts], fill=color + (255,), width=int(w * SS), joint="curve")

    def arc(self, cx, cy, rx, ry, a0, a1, w=2.5, color=INK):
        self.d().arc((*self.p(cx - rx, cy - ry), *self.p(cx + rx, cy + ry)), a0, a1, fill=color + (255,), width=int(w * SS))

    def dot(self, cx, cy, r, color, outline=None, w=1.5):
        self.d().ellipse((*self.p(cx - r, cy - r), *self.p(cx + r, cy + r)), fill=color + (255,),
                         outline=(outline + (255,)) if outline else None, width=int(w * SS))

    def blush(self, cx, cy, rx, ry, color=(240, 120, 120), alpha=90):
        lay = Image.new("RGBA", self.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse((*self.p(cx - rx, cy - ry), *self.p(cx + rx, cy + ry)), fill=color + (alpha,))
        self.img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(SS * 2)))

    def done(self, outer=3.2, shadow=True):
        n = int(outer * SS)
        ring = ImageChops.subtract(self.union.filter(ImageFilter.MaxFilter(n * 2 + 1)), self.union)
        out = Image.new("RGBA", self.size, (0, 0, 0, 0))
        if shadow:  # soft paper-style drop shadow so the cartoon sits in the paper-cut world
            sm = self.union.filter(ImageFilter.MaxFilter(n * 2 + 1))
            sh = Image.new("RGBA", self.size, (20, 10, 10, 0))
            sh.putalpha(ImageChops.offset(sm, 5 * SS, 8 * SS).filter(ImageFilter.GaussianBlur(8 * SS)).point(lambda v: int(v * 0.4)))
            out.alpha_composite(sh)
        rl = Image.new("RGBA", self.size, INK + (255,))
        rl.putalpha(ring)
        out.alpha_composite(rl)
        out.alpha_composite(self.img)
        out = out.resize((self.size[0] // SS, self.size[1] // SS), Image.LANCZOS)
        return P.Spr(out, self.pad, self.w, self.h)


# ---------------------------------------------------------------- faces

def face(a, cx, cy, mood="smile", eyes="open", lash=False, iris=(60, 40, 30)):
    if eyes == "open":
        for ex in (-28, 28):
            a.dot(cx + ex, cy + 6, 13, (255, 255, 255), outline=INK, w=2)
            a.dot(cx + ex + 2, cy + 10, 9, iris)
            a.dot(cx + ex + 2, cy + 11, 5, (20, 14, 14))
            a.dot(cx + ex + 5, cy + 5, 3.5, (255, 255, 255))
            if lash:
                a.line([(cx + ex - 13, cy - 2), (cx + ex - 18, cy - 8)], 2.2)
        for ex in (-28, 28):
            if mood == "sad":  # worried brows: inner ends raised
                sx = 1 if ex > 0 else -1
                a.line([(cx + ex - sx * 12, cy - 16), (cx + ex + sx * 14, cy - 6)], 3.4)
            else:
                a.arc(cx + ex, cy - 6, 13, 6, 200, 340, 3)
    else:  # calm, gently closed (divine) eyes
        for ex in (-27, 27):
            a.arc(cx + ex, cy + 2, 13, 9, 20, 160, 3.2)
            a.line([(cx + ex - 12, cy + 7), (cx + ex - 16, cy + 11)], 2)
        for ex in (-27, 27):
            a.arc(cx + ex, cy - 12, 14, 6, 200, 340, 3)
    a.arc(cx, cy + 22, 6, 6, 10, 120, 2.4)  # nose
    if mood == "smile":
        a.arc(cx, cy + 34, 15, 10, 20, 160, 3)
    elif mood == "sad":
        a.arc(cx, cy + 46, 15, 9, 205, 335, 3.4)
        a.dot(cx + 36, cy + 22, 4, (150, 200, 240))  # a tear
    elif mood == "shout":
        a.dot(cx, cy + 42, 9, (120, 30, 40), outline=INK, w=2)
    else:
        a.line([(cx - 10, cy + 40), (cx + 10, cy + 40)], 3)
    if mood != "sad":
        a.blush(cx - 44, cy + 28, 12, 7)
        a.blush(cx + 44, cy + 28, 12, 7)


# ---------------------------------------------------------------- people

def person(skin=(222, 165, 120), robe=(230, 130, 40), sash=(200, 50, 50), hair=(40, 28, 26), crown="small",
           prop=None, mood="smile", eyes="open", pose="stand", broad=1.0, shiva=False, seed=0, mustache=False, beard=False):
    """A chibi-style person, 300 x 560 local units (pose='wide' → 640 x 800 for giant Bhima)."""
    wide = pose == "wide"
    a = Art(640 if wide else 300, 790 if wide else 524)
    ox = 170 if wide else 0
    cx = 150 + ox
    bw = broad

    def X(x):  # widen the body around the centre
        return cx + (x - 150) * bw

    # back hair / jata
    if shiva:
        a.part([("ell", cx, 34, 40, 44), ("ell", cx, 125, 80, 84), ("cap", [(cx - 70, 130), (cx - 86, 250)], 18),
                ("cap", [(cx + 70, 130), (cx + 86, 250)], 18)], (70, 45, 40))
    else:
        a.part([("ell", cx, 122, 80, 80)], hair, shade=0.8)
    # back arm
    if prop == "pray":
        pass
    else:
        a.part([("cap", [(X(98), 210), (X(84), 320)], 17)], skin)
        a.part([("ell", X(84), 330, 16, 16)], skin)
    # legs
    if wide:
        for sx in (-1, 1):  # strong legs: thick thighs, firm calves
            a.part([("cap", [(cx + sx * 40, 420), (cx + sx * 150, 590)], 46)], skin)
            a.part([("cap", [(cx + sx * 150, 590), (cx + sx * 262, 760)], 33)], skin)
            a.part([("ell", cx + sx * 270, 772, 40, 16)], _dark(skin, 0.9))
            a.part([("rrect", cx + sx * 262 - 22, 735, cx + sx * 262 + 22, 748, 5)], GOLD, shade=0)
    else:
        for lx in (128, 172):
            a.part([("cap", [(X(lx), 440), (X(lx), 500)], 16)], skin)
            a.part([("ell", X(lx) + (lx - 150) * 0.3, 510, 26, 12)], _dark(skin, 0.9))
            a.part([("rrect", X(lx) - 15, 482, X(lx) + 15, 490, 3)], GOLD, shade=0)
    # lower garment
    if shiva:  # tiger skin
        m = a.part([("spoly", [(X(100), 296), (X(200), 296), (X(226), 410), (X(205), 460), (X(150), 448), (X(95), 462), (X(74), 410)])],
                   (236, 150, 50))
        d = ImageDraw.Draw(a.img)
        stripes = Image.new("L", a.size, 0)
        sd = ImageDraw.Draw(stripes)
        for k in range(7):
            x0 = X(88 + k * 20)
            sd.line([a.p(x0, 300 + (k % 2) * 30), a.p(x0 + 8, 340 + (k % 3) * 20), a.p(x0 - 4, 380 + (k % 2) * 30)], fill=255, width=7 * SS)
        stripes = ImageChops.multiply(stripes, m)
        sl = Image.new("RGBA", a.size, INK + (255,))
        sl.putalpha(stripes)
        a.img.alpha_composite(sl)
        del d
    elif wide:
        a.part([("spoly", [(cx - 66, 296), (cx + 66, 296), (cx + 104, 400), (cx + 160, 500), (cx + 96, 528), (cx + 40, 460), (cx, 440),
                           (cx - 40, 460), (cx - 96, 528), (cx - 160, 500), (cx - 104, 400)])], robe)
        for sx in (-1, 1):
            a.part([("cap", [(cx + sx * 102, 516), (cx + sx * 160, 490)], 7)], GOLD, shade=0, line=1)
    else:
        a.part([("spoly", [(X(100), 296), (X(200), 296), (X(224), 470), (X(150), 482), (X(76), 470)])], robe)
        a.line([(X(150), 318), (X(146), 470)], 2, _dark(robe, 0.7))
        a.part([("spoly", [(X(78), 455), (X(150), 467), (X(222), 455), (X(224), 470), (X(150), 482), (X(76), 470)])], GOLD, shade=0, line=1)
    # torso
    a.part([("spoly", [(X(110), 188), (X(190), 188), (X(208), 245), (X(198), 312), (X(102), 312), (X(92), 245)])], skin)
    if not shiva:
        a.part([("poly", [(X(112), 192), (X(136), 186), (X(206), 296), (X(186), 312)])], sash, line=1.2)
    a.part([("rrect", X(98), 296, X(202), 316, 6)], GOLD if not shiva else (150, 90, 50), line=1.2)
    # necklace / rudraksha + snake
    if shiva:
        for k in range(13):
            ang = math.pi * (0.15 + 0.7 * k / 12)
            a.dot(cx + math.cos(ang) * 46, 196 + math.sin(ang) * 52, 5, (120, 60, 40), outline=INK, w=1)
        a.part([("cap", [(cx - 52, 196), (cx - 30, 222), (cx, 230), (cx + 30, 222), (cx + 52, 196)], 9)], (80, 160, 90), line=1.3)
        a.part([("ell", cx + 58, 186, 14, 11)], (80, 160, 90), line=1.3)
        a.dot(cx + 62, 183, 2.5, INK)
    else:
        a.arc(cx, 196, 40, 36, 20, 160, 4, GOLD)
        a.dot(cx, 233, 7, (200, 40, 60), outline=INK, w=1.5)
    # neck
    a.part([("cap", [(cx, 168), (cx, 192)], 18)], skin, shade=0.88)
    # front arm (+ prop)
    if prop == "pray":
        a.part([("cap", [(X(112), 212), (X(130), 270), (cx - 4, 250)], 16)], skin)
        a.part([("cap", [(X(188), 212), (X(170), 270), (cx + 4, 250)], 16)], skin)
        a.part([("spoly", [(cx - 12, 262), (cx, 200), (cx + 12, 262)])], skin)
    elif prop == "bless":
        a.part([("cap", [(X(202), 212), (X(228), 250), (X(238), 196)], 17)], skin)
        a.part([("spoly", [(X(226), 200), (X(232), 160), (X(244), 156), (X(254), 162), (X(254), 200)])], skin)
        a.part([("rrect", X(214), 222, X(236), 232, 4)], GOLD, shade=0, line=1)
    elif wide:  # hands on hips
        for sx in (-1, 1):
            a.part([("cap", [(cx + sx * 52, 210), (cx + sx * 98, 250), (cx + sx * 62, 292)], 19)], skin)
            a.part([("rrect", cx + sx * 80 - 12, 228, cx + sx * 80 + 12, 240, 4)], GOLD, shade=0, line=1)
    else:
        a.part([("cap", [(X(202), 210), (X(220), 322)], 17)], skin)
        a.part([("rrect", X(204), 236, X(226), 246, 4)], GOLD, shade=0, line=1)
    if prop == "gada":
        hx = X(222) if not wide else cx + 150
        hy = 330 if not wide else 120
        if wide:
            a.part([("cap", [(cx + 62, 292), (hx, hy + 120)], 7)], (130, 80, 40))
        else:
            a.part([("cap", [(hx, 345), (hx + 22, 175)], 7)], (130, 80, 40))
            hy = 160
            hx += 22
        a.part([("ell", hx, hy, 34, 40)], GOLD)
        for k in (-14, 0, 14):
            a.line([(hx + k, hy - 34), (hx + k, hy + 34)], 2, _dark(GOLD, 0.7))
        a.part([("ell", hx, hy - 44, 10, 10)], GOLD, line=1.2)
    elif prop == "bow":
        a.d().arc((*a.p(X(170), 160), *a.p(X(290), 440)), 270, 90, fill=(120, 70, 35, 255), width=9 * SS)
        a.line([(X(230), 164), (X(230), 436)], 1.6)
    elif prop == "trishul":
        tx = X(232)
        a.part([("cap", [(tx, 520), (tx, 70)], 6)], (170, 170, 180))
        a.part([("spoly", [(tx - 34, 70), (tx - 30, 20), (tx - 22, 64), (tx, 4), (tx + 22, 64), (tx + 30, 20), (tx + 34, 70), (tx, 88)])],
               (215, 215, 225))
        a.part([("poly", [(tx - 18, 110), (tx + 18, 110), (tx - 18, 140), (tx + 18, 140)])], (200, 60, 50), line=1.2)  # damaru
    if prop not in ("pray",) and not wide and prop != "bless":
        a.part([("ell", X(221), 332, 16, 16)], skin)
    # ears + earrings
    for sx in (-1, 1):
        a.part([("ell", cx + sx * 70, 132, 12, 16)], skin, shade=0.9)
        a.dot(cx + sx * 72, 152, 6 if not shiva else 8, GOLD if not shiva else (230, 230, 230), outline=INK, w=1.2)
    # head
    a.part([("ell", cx, 120, 72, 70)], skin, shade=0.9)
    # front hair
    if shiva:
        a.part([("spoly", [(cx - 74, 112), (cx - 62, 62), (cx, 44), (cx + 62, 62), (cx + 74, 112), (cx + 50, 76), (cx, 68), (cx - 50, 76)])], (70, 45, 40))
        a.part([("ell", cx, 26, 34, 32)], (70, 45, 40))  # bun
        moon = ImageChops.subtract(a.mask(("ell", cx - 30, 14, 16, 16)), a.mask(("ell", cx - 22, 9, 14, 14)))
        a.part(moon, (252, 244, 210), shade=0, line=1)  # crescent moon
        a.part([("cap", [(cx + 20, 4), (cx + 34, -12), (cx + 52, -2), (cx + 64, -20)], 5)], (120, 190, 240), line=1)  # Ganga
        for k in range(3):  # tripundra
            a.line([(cx - 26, 90 + k * 6), (cx + 26, 90 + k * 6)], 2.4, (250, 250, 250))
        a.part([("spoly", [(cx, 78), (cx + 5, 86), (cx, 96), (cx - 5, 86)])], (220, 60, 50), shade=0, line=1)  # third eye
    else:
        a.part([("spoly", [(cx - 74, 116), (cx - 66, 70), (cx, 46), (cx + 66, 70), (cx + 74, 116), (cx + 52, 84), (cx, 74), (cx - 52, 84)])], hair, shade=0.8)
        a.part([("rrect", cx - 5, 88, cx + 5, 106, 4)], (220, 50, 40), shade=0, line=0)  # tilak
    if crown:
        big = crown == "big"
        top = 2 if big else 22
        a.part([("poly", [(cx - 56, 76), (cx - 54, top + 26), (cx - 30, 54), (cx, top), (cx + 30, 54), (cx + 54, top + 26), (cx + 56, 76)])], GOLD)
        a.dot(cx, 60, 8, (210, 40, 60), outline=INK, w=1.5)
        a.dot(cx - 32, 68, 5, (40, 140, 90), outline=INK, w=1)
        a.dot(cx + 32, 68, 5, (40, 140, 90), outline=INK, w=1)
    if beard:
        a.part([("spoly", [(cx - 52, 138), (cx - 30, 176), (cx, 196), (cx + 30, 176), (cx + 52, 138), (cx + 30, 160), (cx, 166), (cx - 30, 160)])],
               hair, shade=0.85, line=1.2)
    face(a, cx, 108, mood=mood, eyes=eyes, iris=(40, 30, 30) if not shiva else (40, 60, 90))
    if mustache or beard:
        a.part([("spoly", [(cx - 30, 140), (cx - 12, 132), (cx, 136), (cx + 12, 132), (cx + 30, 140), (cx + 14, 142), (cx, 140), (cx - 14, 142)])],
               hair, shade=0, line=1)
    return a.done()


def mahadev(**kw):
    return person(skin=(120, 165, 220), shiva=True, crown=None, prop=kw.pop("prop", "trishul"), eyes=kw.pop("eyes", "calm"), **kw)


PANDAVAS = {
    "yudhishthira": dict(robe=(245, 240, 225), sash=(220, 170, 40), crown="big", prop=None, beard=True),
    "bhima": dict(robe=(210, 90, 40), sash=(120, 60, 30), crown="small", prop="gada", broad=1.3, hair=(30, 22, 20), mustache=True),
    "arjuna": dict(robe=(60, 110, 190), sash=(240, 190, 60), crown="small", prop="bow"),
    "nakula": dict(robe=(60, 150, 90), sash=(240, 200, 90), crown="small", prop=None),
    "sahadeva": dict(robe=(150, 70, 150), sash=(240, 200, 90), crown="small", prop=None),
}


def pandava(name, **kw):
    cfg = dict(PANDAVAS[name])
    cfg.update(kw)
    return person(**cfg)


def giant_bhima(**kw):
    cfg = dict(PANDAVAS["bhima"])
    cfg.update(dict(pose="wide", broad=1.0, mood="smile"))
    cfg.update(kw)
    return person(**cfg)


# ---------------------------------------------------------------- animals

def bovine(body=(244, 240, 232), bull=True, patches=None, horn=(226, 214, 180), seed=0, bell=True):
    """Side view, facing right, 440 x 300 local units."""
    a = Art(440, 288)
    leg_far = _dark(body, 0.85)
    a.part([("cap", [(70, 120), (52, 170), (46, 215)], 6)], body)  # tail
    a.part([("ell", 44, 222, 10, 14)], (60, 45, 40))
    for x0, x1 in ((118, 120), (290, 296)):  # far legs
        a.part([("cap", [(x0, 180), (x1, 268)], 15)], leg_far)
        a.part([("rrect", x1 - 16, 262, x1 + 16, 280, 5)], (70, 50, 45))
    prims = [("ell", 200, 160, 140, 70)]
    if bull:
        prims.append(("ell", 272, 104, 44, 38))  # hump on the shoulders
    m = a.part(prims, body)
    if patches:
        pm = Image.new("L", a.size, 0)
        pd = ImageDraw.Draw(pm)
        for px, py, r in patches:
            pd.ellipse((*a.p(px - r, py - r * 0.7), *a.p(px + r, py + r * 0.7)), fill=255)
        pm = ImageChops.multiply(pm, m)
        a.part(pm, patches_col(body), line=1.0)
    for x0, x1 in ((145, 142), (305, 310)):  # near legs
        a.part([("cap", [(x0, 190), (x1, 274)], 17)], body)
        a.part([("rrect", x1 - 18, 268, x1 + 18, 287, 5)], (70, 50, 45))
    if bull:
        a.part([("spoly", [(318, 172), (344, 232), (298, 214)])], body)  # dewlap
    # horns and ear behind the head
    a.part([("cap", [(352, 92), (334, 66), (338, 44)], 7 if bull else 5)], horn)
    a.part([("cap", [(392, 92), (412, 66), (406, 44)], 7 if bull else 5)], horn)
    a.part([("ell", 330, 112, 22, 10)], _dark(body, 0.9))
    # head: long face
    a.part([("spoly", [(340, 92), (392, 90), (414, 140), (410, 196), (386, 214), (358, 200), (342, 146)])], body)
    a.part([("ell", 392, 198, 24, 16)], (240, 170, 170))
    a.dot(384, 198, 3, INK)
    a.dot(400, 198, 3, INK)
    a.dot(386, 136, 9, (255, 255, 255), outline=INK, w=2)
    a.dot(388, 139, 6, (40, 30, 30))
    a.dot(390, 135, 2.5, (255, 255, 255))
    a.arc(386, 128, 10, 5, 200, 340, 2.5)
    a.blush(372, 165, 10, 6)
    if bell:
        a.part([("cap", [(318, 160), (336, 196), (356, 206)], 6)], (220, 60, 50), line=1)
        a.part([("spoly", [(326, 196), (346, 196), (350, 222), (322, 222)])], GOLD, line=1.2)
    return a.done()


def patches_col(body):
    return (120, 80, 55) if sum(body) > 600 else (245, 238, 228)


def bull(**kw):
    return bovine(bull=True, **kw)


def cow(k=0):
    cols = [(196, 130, 80), (150, 100, 70), (230, 220, 205), (175, 110, 70), (120, 85, 65)]
    body = cols[k % len(cols)]
    rng = __import__("random").Random(k)
    patches = [(rng.uniform(110, 300), rng.uniform(120, 200), rng.uniform(22, 40)) for _ in range(3)] if k % 2 == 0 else None
    return bovine(body=body, bull=False, patches=patches, bell=k % 3 == 0, seed=k)


def deer(body=(200, 135, 75)):
    """Spotted deer, side view facing right, 360 x 300 local units."""
    a = Art(360, 300)
    far = _dark(body, 0.85)
    a.part([("ell", 58, 120, 14, 18)], (250, 245, 235))  # white tail
    for x0, x1 in ((96, 92), (236, 244)):
        a.part([("cap", [(x0, 160), (x1, 286)], 9)], far)
        a.part([("rrect", x1 - 10, 280, x1 + 10, 292, 4)], (60, 40, 35))
    m = a.part([("ell", 160, 140, 106, 48)], body)
    spots = Image.new("L", a.size, 0)
    sd = ImageDraw.Draw(spots)
    for k in range(14):
        x, y = 90 + (k * 37) % 150, 112 + (k * 23) % 34
        sd.ellipse((*a.p(x - 6, y - 6), *a.p(x + 6, y + 6)), fill=255)
    a.part(ImageChops.multiply(spots, m.filter(ImageFilter.MinFilter(9))), (250, 240, 220), shade=0, line=0)
    a.part([("ell", 160, 168, 80, 18)], (245, 232, 210), shade=0, line=0, clip=m)  # light belly
    for x0, x1 in ((112, 116), (220, 214)):
        a.part([("cap", [(x0, 165), (x1, 286)], 10)], body)
        a.part([("rrect", x1 - 11, 280, x1 + 11, 293, 4)], (60, 40, 35))
    a.part([("cap", [(238, 120), (270, 70)], 22)], body)  # neck
    for sx in (-1, 1):  # antlers
        bx = 288 + sx * 12
        a.part([("cap", [(bx, 34), (bx + sx * 10, 8), (bx + sx * 4, -22)], 4)], (150, 110, 70), line=1.2)
        a.part([("cap", [(bx + sx * 9, 10), (bx + sx * 26, 0)], 3.5)], (150, 110, 70), line=1.2)
    a.part([("ell", 262, 40, 20, 9)], body)  # ear
    a.part([("spoly", [(262, 44), (300, 34), (328, 62), (322, 84), (296, 90), (270, 76)])], body)  # head
    a.dot(322, 70, 5, (40, 30, 30))
    a.dot(292, 56, 8, (255, 255, 255), outline=INK, w=2)
    a.dot(294, 58, 5.5, (40, 30, 30))
    a.dot(296, 54, 2, (255, 255, 255))
    a.blush(302, 76, 8, 5)
    return a.done()


def scaled(spr, f):
    """Resize a sprite so its drawn size is multiplied by f (keeps anchors working)."""
    img = spr.img.resize((max(1, int(spr.img.width * f)), max(1, int(spr.img.height * f))), Image.LANCZOS)
    return P.Spr(img, spr.pad * f, spr.w * f, spr.h * f)

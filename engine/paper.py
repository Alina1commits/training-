"""Paper-cut sprite library: every shape is cut from textured paper with soft shadows.

Free and offline: only numpy + Pillow.
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SS = 2  # supersampling for clean edges
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = {
    "sans": os.path.join(HERE, "fonts", "NotoSansDevanagari-Bold.ttf"),
    "serif": os.path.join(HERE, "fonts", "NotoSerifDevanagari-Bold.ttf"),
    "serif_reg": os.path.join(HERE, "fonts", "NotoSerifDevanagari-Regular.ttf"),
}

# ---------------------------------------------------------------- helpers

def ell(cx, cy, rx, ry, n=44, a0=0, a1=360):
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def cut(pts, color, erase=False, rough=None):
    return {"pts": list(pts), "color": color, "erase": erase, "rough": rough}


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def lerp(a, b, u):
    return a + (b - a) * u


_tex = {}


def paper_texture(w, h, seed=0):
    key = (w, h, seed)
    if key in _tex:
        return _tex[key]
    rng = np.random.default_rng(seed)
    coarse = rng.normal(0, 1, (h // 48 + 2, w // 48 + 2))
    coarse = np.asarray(Image.fromarray(((coarse * 40) + 128).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) - 128
    mid = rng.normal(0, 1, (h // 6 + 2, w // 6 + 2))
    mid = np.asarray(Image.fromarray(((mid * 40) + 128).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), np.float32) - 128
    fine = rng.normal(0, 1, (h, w)).astype(np.float32) * 14
    t = 1 + (coarse * 0.35 + mid * 0.45 + fine * 0.5) / 255 * 0.55
    _tex[key] = t
    return t


def roughen(pts, step, amp, rng):
    out = []
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        d = math.hypot(x1 - x0, y1 - y0)
        k = max(1, int(d / step))
        for j in range(k):
            u = j / k
            out.append((x0 + (x1 - x0) * u + rng.uniform(-amp, amp), y0 + (y1 - y0) * u + rng.uniform(-amp, amp)))
    return out


class Spr:
    """A rendered sprite. Local drawing coords (0..w, 0..h) sit at img offset (pad, pad)."""

    def __init__(self, img, pad, w, h):
        self.img, self.pad, self.w, self.h = img, pad, w, h


def build(w, h, cuts, seed=1, shadow=True, sh_off=(7, 10), sh_blur=10, sh_alpha=0.45,
          inner=True, rough=0.9, pad=40):
    Wc, Hc = (w + 2 * pad) * SS, (h + 2 * pad) * SS
    rgb = np.zeros((Hc, Wc, 3), np.float32)
    a = np.zeros((Hc, Wc), np.float32)
    tex = paper_texture(Wc, Hc, seed)
    rng = random.Random(seed)
    for c in cuts:
        m = Image.new("L", (Wc, Hc), 0)
        pts = [((x + pad) * SS, (y + pad) * SS) for x, y in c["pts"]]
        r = rough if c["rough"] is None else c["rough"]
        if r:
            pts = roughen(pts, 7 * SS, r * SS, rng)
        ImageDraw.Draw(m).polygon(pts, fill=255)
        ma = np.asarray(m, np.float32) / 255
        if c["erase"]:
            a *= 1 - ma
            continue
        if inner and a.max() > 0:
            s = np.asarray(m.filter(ImageFilter.GaussianBlur(5 * SS)), np.float32) / 255
            s = np.roll(s, (4 * SS, 3 * SS), (0, 1))
            rgb *= (1 - 0.38 * s * (1 - ma))[..., None]
        col = np.array(c["color"], np.float32)
        layer = col[None, None, :] * tex[..., None]
        rgb = rgb * (1 - ma[..., None]) + layer * ma[..., None]
        a = np.maximum(a, ma)
    if shadow:
        sa = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sh_blur * SS)), np.float32) / 255
        sa = np.roll(sa, (sh_off[1] * SS, sh_off[0] * SS), (0, 1)) * sh_alpha
    else:
        sa = np.zeros_like(a)
    A = a + sa * (1 - a)
    C = rgb * (a / np.maximum(A, 1e-6))[..., None]
    img = Image.fromarray(np.dstack([C.clip(0, 255), A * 255]).astype(np.uint8), "RGBA")
    img = img.resize((w + 2 * pad, h + 2 * pad), Image.LANCZOS)
    return Spr(img, pad, w, h)


def glow(spr, color, radius=40, strength=1.6):
    """Return a new sprite with a soft coloured halo behind it."""
    p = radius * 2
    W2, H2 = spr.img.width + 2 * p, spr.img.height + 2 * p
    base = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    a = Image.new("L", (W2, H2), 0)
    a.paste(spr.img.getchannel("A"), (p, p))
    a = a.filter(ImageFilter.GaussianBlur(radius))
    a = a.point(lambda v: min(255, int(v * strength)))
    halo = Image.new("RGBA", (W2, H2), color + (0,))
    halo.putalpha(a)
    base.alpha_composite(halo)
    base.alpha_composite(spr.img, (p, p))
    return Spr(base, spr.pad + p, spr.w, spr.h)


def flip(spr):
    return Spr(spr.img.transpose(Image.FLIP_LEFT_RIGHT), spr.pad, spr.w, spr.h)


def tint(spr, color, k=1.0):
    """Recolour a sprite to a flat colour (keeps alpha) - for silhouettes."""
    img = spr.img.copy()
    a = img.getchannel("A")
    flat = Image.new("RGBA", img.size, color + (255,))
    flat.putalpha(a)
    return Spr(flat, spr.pad, spr.w, spr.h)


# ---------------------------------------------------------------- backgrounds

def sky(w, h, top, bottom, seed=3, mid=None):
    y = np.linspace(0, 1, h)[:, None, None]
    top, bottom = np.array(top, np.float32), np.array(bottom, np.float32)
    if mid is not None:
        mid = np.array(mid, np.float32)
        col = np.where(y < 0.5, top + (mid - top) * (y / 0.5), mid + (bottom - mid) * ((y - 0.5) / 0.5))
    else:
        col = top + (bottom - top) * y
    col = np.broadcast_to(col, (h, w, 3)) * paper_texture(w, h, seed)[..., None] ** 0.6
    return Image.fromarray(col.clip(0, 255).astype(np.uint8)).convert("RGBA")


def stars(img, n=120, seed=5, region=(0, 0, 1, 0.55)):
    rng = random.Random(seed)
    d = ImageDraw.Draw(img)
    W, H = img.size
    for _ in range(n):
        x = rng.uniform(region[0], region[2]) * W
        y = rng.uniform(region[1], region[3]) * H
        r = rng.choice([1, 1, 1.5, 2, 2.5])
        v = rng.randint(170, 255)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 245, 220, v))
    return img


# ---------------------------------------------------------------- landscape

def mountains(w, h, n, color, snow=True, seed=1, lo=0.08, hi=0.35, valley=(0.45, 0.7), snow_col=(245, 244, 238)):
    rng = random.Random(seed)
    xs = np.linspace(-30, w + 30, n * 2 + 1)
    pts = [(xs[0], h)]
    peaks = []
    for i, x in enumerate(xs):
        if i % 2 == 1:
            y = rng.uniform(lo, hi) * h
            peaks.append(len(pts))
        else:
            y = rng.uniform(*valley) * h
        pts.append((x + (rng.uniform(-25, 25) if 0 < i < len(xs) - 1 else 0), y))
    pts.append((xs[-1], h))
    cuts = [cut(pts, color)]
    if snow:
        for k in peaks:
            P, L, R = pts[k], pts[k - 1], pts[k + 1]
            f = rng.uniform(0.28, 0.4)
            a = (lerp(P[0], L[0], f), lerp(P[1], L[1], f))
            b = (lerp(P[0], R[0], f), lerp(P[1], R[1], f))
            cap = [P, b]
            m = 5
            for j in range(1, m):
                u = j / m
                x = lerp(b[0], a[0], u)
                y = lerp(b[1], a[1], u) + (14 if j % 2 else -10) * rng.uniform(0.6, 1.2)
                cap.append((x, y))
            cap.append(a)
            cuts.append(cut(cap, snow_col))
    return build(int(w), int(h), cuts, seed=seed, sh_off=(0, -6), sh_blur=14, sh_alpha=0.3)


def hill(w, h, color, seed=2, base=0.25, amp=0.08, waves=2.0, top_pts=None):
    rng = random.Random(seed)
    ph = [rng.uniform(0, 6.28) for _ in range(3)]
    pts = []
    for i in range(61):
        x = w * i / 60
        u = i / 60
        y = h * (base + amp * (math.sin(u * waves * 3.14 + ph[0]) * 0.7 + 0.3 * math.sin(u * waves * 7.1 + ph[1])))
        pts.append((x, y))
    if top_pts:
        pts = top_pts
    pts += [(w, h), (0, h)]
    return build(int(w), int(h), [cut(pts, color)], seed=seed, sh_off=(0, -8), sh_blur=14, sh_alpha=0.35)


def mound(w, h, color, seed=4, peak=0.5, top=0.0):
    """A single rounded hill with its summit at x=peak*w, y=top*h."""
    pts = []
    for i in range(61):
        u = i / 60
        d = (u - peak) / max(peak, 1 - peak)
        y = top * h + (h * 0.85) * (d * d) ** 0.85
        pts.append((u * w, min(h, y)))
    pts += [(w, h), (0, h)]
    return build(int(w), int(h), [cut(pts, color)], seed=seed, sh_off=(0, -8), sh_blur=14, sh_alpha=0.35)


def cloud(w, color=(250, 246, 238), seed=7):
    rng = random.Random(seed)
    h = int(w * 0.42)
    cuts = [cut(ell(w * 0.5, h * 0.7, w * 0.48, h * 0.28), color)]
    for k in range(4):
        cx = w * (0.2 + 0.2 * k) + rng.uniform(-10, 10)
        r = w * rng.uniform(0.13, 0.2)
        cuts.append(cut(ell(cx, h * 0.62 - r * 0.5, r, r), color))
    return build(int(w), h, cuts, seed=seed, sh_alpha=0.25)


def sun(r, color=(255, 214, 120), seed=8):
    return glow(build(2 * r, 2 * r, [cut(ell(r, r, r, r, 60), color)], seed=seed, shadow=False), (255, 200, 120), radius=int(r * 0.7), strength=1.2)


def moon(r, color=(250, 240, 210), sky_col=(20, 22, 50)):
    s = build(2 * r, 2 * r, [cut(ell(r, r, r, r, 60), color), cut(ell(r * 1.45, r * 0.8, r * 0.9, r * 0.9, 60), sky_col, erase=True)], shadow=False)
    return glow(s, (255, 240, 200), radius=int(r * 0.6), strength=1.0)


# ---------------------------------------------------------------- characters

def cow(body=(150, 95, 60), bull=False, seed=0, horn=(225, 210, 170)):
    dark = shade(body, 0.72)
    light = shade(body, 1.15)
    c = []
    c += [cut(rect(90, 112, 104, 182), dark), cut(rect(180, 112, 194, 182), dark)]  # far legs
    c.append(cut([(44, 78), (28, 160), (38, 162), (54, 86)], dark))  # tail
    c.append(cut(ell(24 + 9, 165, 9, 13), dark))
    c.append(cut(ell(122, 98, 92, 42), body))  # body
    c.append(cut([(176, 104), (206, 108), (196, 146), (184, 138)], shade(body, 0.92)))  # dewlap
    if bull:
        c.append(cut(ell(160, 62, 30, 24), body))  # hump over the shoulders
    c.append(cut([(178, 70), (212, 58), (222, 110), (190, 122)], body))  # neck
    c.append(cut([(206, 52), (198, 22), (204, 20), (216, 50)], horn))  # horns
    c.append(cut([(232, 50), (246, 20), (252, 22), (240, 54)], horn))
    c.append(cut([(204, 70), (180, 62), (200, 84)], dark))  # ear
    c.append(cut([(204, 58), (238, 60), (262, 108), (246, 122), (218, 110)], body))  # long face
    c.append(cut(ell(250, 112, 15, 12), light))  # muzzle
    c.append(cut(ell(228, 76, 4, 4, 16), (30, 20, 15), rough=0))  # eye
    c += [cut(rect(60, 116, 76, 186), body), cut(rect(150, 116, 166, 186), body)]  # near legs
    c += [cut(rect(58, 180, 78, 190), (50, 35, 25)), cut(rect(148, 180, 168, 190), (50, 35, 25))]  # hooves
    return build(270, 192, c, seed=seed, sh_off=(6, 8), sh_blur=8)


def person(skin=(196, 140, 100), robe=(220, 120, 40), hair=(35, 25, 25), seed=0, crown=None, gada=False, sash=(240, 200, 90)):
    c = []
    c.append(cut([(42, 92), (22, 186), (34, 190), (54, 100)], skin))  # back arm
    c.append(cut(rect(50, 270, 64, 332), skin))  # legs
    c.append(cut(rect(76, 270, 90, 332), skin))
    c.append(cut(rect(46, 326, 66, 336), shade(skin, 0.6)))
    c.append(cut(rect(74, 326, 94, 336), shade(skin, 0.6)))
    c.append(cut([(42, 84), (98, 84), (92, 190), (48, 190)], skin))  # torso
    c.append(cut([(44, 84), (64, 84), (96, 190), (80, 190)], sash))  # uttariya
    c.append(cut([(42, 184), (98, 184), (110, 282), (30, 282)], robe))  # dhoti
    c.append(cut(rect(42, 182, 98, 194), sash))
    c.append(cut(rect(62, 70, 78, 88), skin))  # neck
    c.append(cut(ell(70, 50, 23, 27), skin))  # head
    c.append(cut(ell(70, 32, 25, 16, 30, 180, 360), hair))
    c.append(cut(ell(70, 14, 10, 9), hair))
    if crown:
        c.append(cut([(48, 30), (54, 8), (62, 22), (70, 0), (78, 22), (86, 8), (92, 30)], crown))
    c.append(cut([(96, 92), (116, 180), (104, 186), (86, 100)], skin))  # front arm
    if gada:
        c.append(cut([(108, 182), (114, 182), (128, 60), (122, 58)], (120, 80, 40)))
        c.append(cut(ell(126, 52, 18, 22), (200, 160, 60)))
    return build(140, 340, c, seed=seed, sh_off=(5, 7), sh_blur=7)


def giant_bhima(seed=11):
    skin = (176, 118, 78)
    sk_d = shade(skin, 0.8)
    saffron = (232, 128, 30)
    gold = (236, 190, 70)
    hair = (30, 22, 20)
    oy = 150
    c = []
    # legs spread across two hills
    c.append(cut([(372, 500 + oy), (462, 548 + oy), (140, 1270 + oy), (52, 1270 + oy)], skin))
    c.append(cut([(438, 548 + oy), (528, 500 + oy), (848, 1270 + oy), (760, 1270 + oy)], skin))
    c.append(cut(ell(95, 1272 + oy, 55, 18), sk_d))
    c.append(cut(ell(805, 1272 + oy, 55, 18), sk_d))
    c.append(cut(rect(108, 1210 + oy, 132, 1230 + oy), gold))  # anklets
    c.append(cut(rect(770, 1210 + oy, 794, 1230 + oy), gold))
    # dhoti
    c.append(cut([(350, 450 + oy), (550, 450 + oy), (620, 650 + oy), (450, 600 + oy), (280, 650 + oy)], saffron))
    c.append(cut([(430, 470 + oy), (470, 470 + oy), (480, 700 + oy), (420, 700 + oy)], shade(saffron, 0.85)))
    c.append(cut(rect(345, 440 + oy, 555, 475 + oy), gold))
    # left arm down
    c.append(cut([(318, 270 + oy), (362, 262 + oy), (336, 470 + oy), (292, 468 + oy)], skin))
    c.append(cut(rect(296, 400 + oy, 340, 418 + oy), gold))
    # torso
    c.append(cut([(345, 250 + oy), (555, 250 + oy), (530, 470 + oy), (370, 470 + oy)], skin))
    c.append(cut([(380, 300 + oy), (520, 300 + oy), (450, 380 + oy)], sk_d))  # chest shade
    c.append(cut(ell(450, 300 + oy, 70, 40, 30, 0, 180), gold))  # necklace
    c.append(cut(ell(450, 300 + oy, 56, 28, 30, 0, 180), skin))
    c.append(cut(ell(345, 272 + oy, 42, 36), skin))
    c.append(cut(ell(555, 272 + oy, 42, 36), skin))
    # right arm raised with gada
    c.append(cut([(540, 262 + oy), (585, 250 + oy), (690, 150 + oy), (660, 125 + oy)], skin))
    c.append(cut([(668, 152 + oy), (682, 160 + oy), (790, -40 + oy), (776, -48 + oy)], (110, 70, 35)))
    c.append(cut(ell(800, -80 + oy, 52, 62), gold))
    c.append(cut(rect(756, -86 + oy, 844, -70 + oy), shade(gold, 0.8)))
    c.append(cut(ell(676, 140 + oy, 26, 24), skin))  # fist
    # head
    c.append(cut(rect(425, 225 + oy, 475, 262 + oy), skin))
    c.append(cut(ell(450, 180 + oy, 52, 62), skin))
    c.append(cut(ell(450, 140 + oy, 58, 36, 30, 180, 360), hair))
    c.append(cut([(392, 140 + oy), (404, 80 + oy), (425, 110 + oy), (450, 60 + oy), (475, 110 + oy), (496, 80 + oy), (508, 140 + oy)], gold))
    c.append(cut(ell(450, 92 + oy, 10, 10), (200, 40, 40)))
    c.append(cut(ell(428, 182 + oy, 6, 5, 16), (25, 18, 15), rough=0))
    c.append(cut(ell(472, 182 + oy, 6, 5, 16), (25, 18, 15), rough=0))
    c.append(cut([(420, 212 + oy), (450, 204 + oy), (480, 212 + oy), (488, 222 + oy), (450, 214 + oy), (412, 222 + oy)], hair))
    c.append(cut(ell(397, 190 + oy, 9, 12), gold))
    c.append(cut(ell(503, 190 + oy, 9, 12), gold))
    return build(900, 1450, c, seed=seed, sh_off=(10, 14), sh_blur=14)


def trishul(seed=21, metal=(235, 235, 240), wood=(150, 100, 50)):
    c = []
    c.append(cut(rect(92, 120, 108, 520), wood))
    c.append(cut([(100, 0), (114, 40), (108, 150), (92, 150), (86, 40)], metal))  # centre prong
    c.append(cut([(20, 30), (36, 34), (48, 110), (100, 140), (100, 160), (40, 140), (26, 100)], metal))
    c.append(cut([(180, 30), (164, 34), (152, 110), (100, 140), (100, 160), (160, 140), (174, 100)], metal))
    c.append(cut(rect(70, 150, 130, 166), (220, 180, 70)))
    # damru
    c.append(cut([(60, 200), (140, 200), (100, 235)], (180, 60, 50)))
    c.append(cut([(60, 270), (140, 270), (100, 235)], (180, 60, 50)))
    c.append(cut(rect(94, 228, 106, 242), (230, 190, 80)))
    return build(200, 520, c, seed=seed, sh_alpha=0.3)


def battlefield(w=1300, h=560, color=(36, 20, 24), seed=31):
    c = []
    c.append(cut([(0, h * 0.62)] + [(w * i / 20, h * 0.6 + 18 * math.sin(i * 1.3)) for i in range(21)] + [(w, h), (0, h)], color))
    # broken chariot wheel
    cx, cy, r = 330, 300, 130
    c.append(cut(ell(cx, cy, r, r, 60), color))
    c.append(cut(ell(cx, cy, r - 18, r - 18, 60), color, erase=True))
    for k in range(8):
        a = k * math.pi / 8
        dx, dy = math.cos(a) * (r - 10), math.sin(a) * (r - 10)
        nx, ny = -math.sin(a) * 5, math.cos(a) * 5
        c.append(cut([(cx - dx + nx, cy - dy + ny), (cx + dx + nx, cy + dy + ny), (cx + dx - nx, cy + dy - ny), (cx - dx - nx, cy - dy - ny)], color))
    c.append(cut(ell(cx, cy, 26, 26), color))
    # broken chariot body
    c.append(cut([(420, 360), (700, 330), (720, 420), (430, 440)], color))
    c.append(cut([(690, 340), (760, 250), (775, 262), (712, 360)], color))
    # spears / arrows
    rng = random.Random(seed)
    for k in range(14):
        x = rng.uniform(40, w - 40)
        L = rng.uniform(150, 300)
        a = math.radians(rng.uniform(-30, 30))
        x2, y2 = x + math.sin(a) * L, h * 0.62 - math.cos(a) * L
        c.append(cut([(x - 3, h * 0.64), (x + 3, h * 0.64), (x2 + 3, y2), (x2 - 3, y2)], color, rough=0.3))
        if k % 3 == 0:
            c.append(cut([(x2, y2), (x2 + 60 * math.cos(a), y2 + 20), (x2 + 4, y2 + 40)], color))
    # banner pole
    c.append(cut(rect(980, 80, 992, 400), color))
    c.append(cut([(992, 90), (1120, 120), (1060, 150), (1130, 190), (992, 170)], color))
    return build(w, h, c, seed=seed, shadow=False)


# ---------------------------------------------------------------- text

def font(kind, size):
    return ImageFont.truetype(FONTS[kind], size, layout_engine=ImageFont.Layout.RAQM)


def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _textify(f):
    def g(*a, **k):
        s = f(*a, **k)
        s.is_text = True
        return s
    return g


def text_card(text, size=72, kind="serif", ink=(110, 20, 20), paper=(246, 234, 205), maxw=860, padx=46, pady=30,
              seed=41, border=(200, 120, 40), line_gap=1.25, shadow=True):
    f = font(kind, size)
    lines = []
    for part in text.split("\n"):
        lines += wrap(part, f, maxw)
    widths = [f.getlength(l) for l in lines]
    asc, desc = f.getmetrics()
    lh = int(size * line_gap * 1.25)
    tw = int(max(widths))
    th = lh * len(lines)
    w, h = tw + 2 * padx, th + 2 * pady
    cuts = []
    if border:
        cuts.append(cut(rect(-10, -10, w + 10, h + 10), border))
    cuts.append(cut(rect(0, 0, w, h), paper))
    s = build(w, h, cuts, seed=seed, shadow=shadow)
    d = ImageDraw.Draw(s.img)
    for i, l in enumerate(lines):
        x = s.pad + (w - widths[i]) / 2
        y = s.pad + pady + i * lh + (lh - (asc + desc)) / 2
        d.text((x, y), l, font=f, fill=ink)
    return s


def text_plain(text, size=90, kind="serif", fill=(255, 215, 110), stroke=6, stroke_fill=(70, 20, 10), glow_col=(255, 170, 60)):
    f = font(kind, size)
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    pad = 60
    img = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((pad - l, pad - t), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    s = Spr(img, pad, r - l, b - t)
    return glow(s, glow_col, radius=26, strength=1.3) if glow_col else s


# ---------------------------------------------------------------- temples, places & props (story 01)

STONE = (150, 146, 140)
GOLD = (228, 178, 64)


def dot(r=4, color=(255, 255, 255)):
    return build(2 * r, 2 * r, [cut(ell(r, r, r, r, 16), color, rough=0)], shadow=False, pad=4)


def kedar_temple(seed=61):
    s, s2, s3 = STONE, shade(STONE, 0.86), shade(STONE, 1.1)
    c = [
        cut(rect(0, 560, 560, 640), (176, 170, 162)),
        cut(rect(200, 600, 360, 640), (196, 190, 182)),
        cut(rect(130, 330, 430, 565), s),
        cut([(110, 345), (450, 345), (402, 252), (158, 252)], s2),
        cut([(162, 258), (398, 258), (360, 170), (200, 170)], s3),
        cut([(204, 176), (356, 176), (320, 100), (240, 100)], s2),
        cut([(244, 106), (316, 106), (280, 44)], s3),
        cut(rect(276, 8, 284, 34), GOLD),
        cut(ell(280, 34, 16, 12), GOLD),
        cut(ell(280, 8, 7, 7), GOLD),
        cut(rect(318, 0, 322, 104), (110, 80, 50)),
        cut([(322, 2), (384, 18), (322, 34)], (240, 120, 30)),
        cut([(40, 425), (520, 425), (476, 372), (84, 372)], s2),
        cut(rect(80, 420, 480, 565), s3),
        cut(rect(225, 448, 335, 565), (205, 160, 70)),
        cut(rect(240, 462, 320, 565), (52, 34, 26)),
        cut(ell(280, 462, 40, 22, 30, 180, 360), (52, 34, 26)),
    ]
    for x in (100, 170, 390, 460):
        c.append(cut(rect(x - 8, 440, x + 8, 560), s2))
    c.append(cut(rect(250, 430, 310, 442), (200, 40, 40)))  # bells / torana
    return build(560, 640, c, seed=seed)


def pashupati_temple(seed=62):
    wood, gold, gd = (112, 52, 34), (222, 172, 58), (186, 136, 40)
    c = [
        cut(rect(10, 590, 630, 640), (206, 196, 176)),
        cut(rect(60, 548, 580, 594), (190, 180, 160)),
        cut(rect(150, 388, 490, 550), wood),
    ]
    for x in (200, 295, 390):
        c.append(cut(rect(x, 432, x + 50, 550), gold))
        c.append(cut(rect(x + 8, 446, x + 42, 550), gd))
    c += [
        cut([(36, 398), (604, 398), (506, 300), (134, 300)], gold),
        cut([(36, 398), (14, 372), (60, 392)], gold),
        cut([(604, 398), (626, 372), (580, 392)], gold),
        cut(rect(64, 396, 576, 408), gd),
        cut(rect(198, 232, 442, 304), wood),
        cut(rect(214, 248, 426, 262), gold),
        cut([(106, 244), (534, 244), (424, 150), (216, 150)], gold),
        cut([(106, 244), (88, 222), (126, 240)], gold),
        cut([(534, 244), (552, 222), (514, 240)], gold),
        cut(rect(124, 242, 516, 252), gd),
        cut([(296, 152), (344, 152), (334, 112), (306, 112)], gold),
        cut(ell(320, 96, 15, 18), gold),
        cut([(315, 82), (325, 82), (320, 36)], gold),
    ]
    for x in (60, 120, 520, 580):  # hanging bells under roof
        c.append(cut(ell(x, 412, 6, 8), gd))
    return build(640, 640, c, seed=seed)


def lingam_kedar(seed=63):
    rock, rock2 = (96, 92, 90), (78, 74, 74)
    c = [
        cut(ell(280, 372, 270, 44), (160, 150, 140)),
        cut(ell(280, 364, 250, 34), (184, 176, 168)),
        cut([(60, 362), (110, 290), (180, 200), (250, 128), (300, 112), (350, 160), (420, 250), (470, 300), (505, 362)], rock),
        cut([(230, 200), (300, 120), (340, 170), (290, 230)], rock2),
    ]
    for k in range(3):
        y = 214 + k * 16
        c.append(cut([(232, y), (338, y - 4), (340, y + 6), (230, y + 10)], (238, 214, 168), rough=0.4))
    c.append(cut(ell(286, 268, 11, 11), (200, 30, 30), rough=0.3))
    rng = random.Random(seed)
    for k in range(19):
        u = k / 18
        x = 80 + u * 410
        y = 352 - 20 * math.sin(u * math.pi)
        c.append(cut(ell(x, y, 15, 15, 20), (246, 140, 20) if k % 2 else (252, 196, 40), rough=1.2))
    for k in range(6):
        x = rng.uniform(120, 440)
        c.append(cut(ell(x, 330 + rng.uniform(-10, 10), 16, 8), (70, 130, 50)))
    return build(560, 420, c, seed=seed)


def diya(seed=64):
    s = build(70, 90, [cut(ell(35, 42, 12, 26), (255, 196, 60), rough=0.4),
                       cut(ell(35, 50, 6, 14), (255, 244, 200), rough=0.3),
                       cut([(4, 66), (66, 66), (54, 86), (16, 86)], (170, 80, 40))], seed=seed, sh_alpha=0.3)
    return glow(s, (255, 170, 60), radius=26, strength=1.4)


def deer(seed=65):
    b, bl, dk = (176, 112, 60), (232, 200, 160), (70, 45, 30)
    c = [
        cut([(80, 120), (40, 150), (6, 186), (16, 192), (56, 160), (98, 132)], b),  # back legs
        cut([(100, 118), (70, 160), (30, 206), (40, 210), (84, 168), (118, 126)], shade(b, 0.85)),
        cut([(210, 116), (250, 150), (296, 160), (296, 170), (244, 162), (198, 128)], b),  # front legs
        cut([(200, 114), (236, 160), (284, 188), (280, 196), (228, 170), (188, 126)], shade(b, 0.85)),
        cut(ell(150, 108, 86, 32), b),
        cut(ell(150, 124, 60, 14), bl),
        cut([(206, 96), (232, 52), (252, 62), (232, 110)], b),
        cut(ell(258, 48, 24, 14), b),
        cut([(236, 40), (222, 26), (242, 34)], b),
        cut(ell(68, 96, 10, 8), bl),
        cut(ell(266, 44, 3, 3, 12), dk, rough=0),
    ]
    for p in ([(242, 38), (236, 6), (240, 4), (246, 36)], [(238, 20), (222, 8), (224, 4), (242, 16)], [(244, 12), (258, 0), (262, 4), (246, 16)]):
        c.append(cut(p, dk, rough=0.3))
    rng = random.Random(seed)
    for _ in range(9):
        c.append(cut(ell(rng.uniform(100, 210), rng.uniform(92, 112), 5, 4, 12), (245, 232, 210), rough=0.3))
    return build(300, 220, c, seed=seed)


def palace(seed=66):
    sand, sd = (214, 160, 104), (186, 128, 80)
    c = [cut(rect(0, 280, 900, 520), sand), cut(rect(0, 270, 900, 292), sd)]
    for x in range(40, 900, 110):
        c.append(cut(rect(x, 360, x + 60, 520), (92, 52, 40)))
        c.append(cut(ell(x + 30, 362, 30, 30, 30, 180, 360), (92, 52, 40)))
    c += [cut(rect(330, 170, 570, 290), sand), cut(ell(450, 176, 110, 100, 40, 180, 360), (240, 230, 210)),
          cut(rect(446, 20, 454, 80), GOLD), cut([(454, 22), (510, 36), (454, 50)], (240, 120, 30))]
    for x in (60, 840):
        c += [cut(rect(x - 40, 200, x + 40, 290), sand), cut(ell(x, 204, 46, 40, 30, 180, 360), (240, 230, 210))]
    return build(900, 520, c, seed=seed)


def shikhara(h=360, color=(200, 130, 70), seed=67):
    w = int(h * 0.5)
    pts = []
    for i in range(21):
        u = i / 20
        pts.append((w * 0.5 * (1 - u) ** 0.8 * (1 if True else 0), h - u * (h * 0.85)))
    left = [(w / 2 - x, y) for x, y in pts]
    right = [(w / 2 + x, y) for x, y in reversed(pts)]
    c = [cut(left + [(w / 2, h * 0.12)] + right, color),
         cut(rect(w / 2 - 4, 0, w / 2 + 4, h * 0.14), GOLD),
         cut(ell(w / 2, h * 0.13, 12, 9), GOLD)]
    for k in range(1, 6):
        y = h - k * h * 0.14
        hw = w * 0.5 * (1 - (h - y) / (h * 0.88)) ** 0.8
        c.append(cut(rect(w / 2 - hw, y - 5, w / 2 + hw, y + 3), shade(color, 0.82), rough=0.4))
    return build(w, h, c, seed=seed)


def boat(seed=68, color=(60, 40, 30)):
    return build(220, 60, [cut([(0, 10), (220, 10), (190, 56), (30, 56)], color), cut(rect(100, -30, 106, 12), color)], seed=seed, sh_alpha=0.3)


def pin(color=(196, 36, 36), seed=69):
    s = build(60, 86, [cut(ell(30, 30, 28, 28, 30), color), cut([(6, 44), (54, 44), (30, 86)], color),
                       cut(ell(30, 30, 11, 11, 20), (250, 240, 220), rough=0.3)], seed=seed)
    return s


def scroll_rod(w=760, seed=70):
    return build(w, 40, [cut(rect(20, 6, w - 20, 34), (120, 70, 30)), cut(ell(16, 20, 18, 22), GOLD), cut(ell(w - 16, 20, 18, 22), GOLD)], seed=seed)


def rays(w=1400, h=1400, color=(255, 230, 160), n=14):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = w / 2, h / 2
    for k in range(n):
        a0 = k * 2 * math.pi / n
        a1 = a0 + math.pi / n * 0.6
        d.polygon([(cx, cy), (cx + w * math.cos(a0), cy + h * math.sin(a0)), (cx + w * math.cos(a1), cy + h * math.sin(a1))], fill=color + (70,))
    img = img.filter(ImageFilter.GaussianBlur(18))
    return Spr(img, 0, w, h)


def map_bg(w, h, seed=71, paper=(238, 224, 190), ink=(120, 80, 50)):
    img = sky(w, h, paper, shade(paper, 0.93), seed=seed)
    d = ImageDraw.Draw(img)
    m = int(min(w, h) * 0.04)
    for k in range(3):
        d.rectangle((m + k * 6, m + k * 6, w - m - k * 6, h - m - k * 6), outline=ink + (160 - k * 40,), width=3 - k)
    return img


def mountain_icon(sz=60, seed=72):
    return build(sz, int(sz * 0.7), [cut([(0, sz * 0.7), (sz * 0.5, 0), (sz, sz * 0.7)], (150, 120, 90)),
                                      cut([(sz * 0.32, sz * 0.25), (sz * 0.5, 0), (sz * 0.68, sz * 0.25), (sz * 0.5, sz * 0.32)], (250, 248, 240))],
                 seed=seed, sh_alpha=0.25, sh_off=(3, 4), sh_blur=4, pad=10)


def rock_hump(seed=73, color=(30, 22, 20)):
    return build(300, 170, [cut([(0, 170), (40, 110), (110, 30), (160, 0), (210, 50), (260, 120), (300, 170)], color)], seed=seed, shadow=False)


text_card = _textify(text_card)
text_plain = _textify(text_plain)


# ---------------------------------------------------------------- story 02: deer, gods, forest, cow

def _lighter(c, k=1.3):
    return tuple(min(255, int(v * k)) for v in c)


def deer2(body=(176, 112, 60), antlers=True, run=False, horn=(70, 45, 30), seed=80):
    """Deer facing right. run=True: leaping pose. antlers=False: a doe (or the deer after the horn broke)."""
    b, bl, dk, far = body, _lighter(body, 1.35), (60, 40, 28), shade(body, 0.8)
    c = []
    if run:
        c += [cut([(80, 120), (40, 150), (6, 186), (16, 192), (56, 160), (98, 132)], far),
              cut([(210, 116), (250, 150), (296, 160), (296, 170), (244, 162), (198, 128)], far)]
    else:
        c += [cut(rect(110, 118, 120, 204), far), cut(rect(198, 118, 208, 204), far)]
    c.append(cut(ell(70, 96, 11, 9), bl))  # tail
    c.append(cut(ell(150, 108, 86, 32), b))  # body
    c.append(cut(ell(150, 124, 60, 13), bl))  # belly
    c.append(cut([(204, 98), (230, 50), (252, 60), (232, 112)], b))  # neck
    c.append(cut(ell(258, 50, 25, 14), b))  # head
    c.append(cut(ell(280, 54, 5, 4, 12), dk, rough=0))  # nose
    c.append(cut([(238, 42), (220, 26), (244, 36)], b))  # ear
    c.append(cut(ell(264, 46, 3.5, 3.5, 12), dk, rough=0))  # eye
    if run:
        c += [cut([(100, 118), (70, 160), (30, 206), (40, 210), (84, 168), (118, 126)], b),
              cut([(200, 114), (236, 160), (284, 188), (280, 196), (228, 170), (188, 126)], b)]
    else:
        c += [cut(rect(90, 120, 102, 206), b), cut(rect(180, 120, 192, 206), b),
              cut(rect(88, 200, 104, 210), dk), cut(rect(178, 200, 194, 210), dk)]
    rng = random.Random(seed)
    for _ in range(9):
        c.append(cut(ell(rng.uniform(100, 210), rng.uniform(92, 112), 5, 4, 12), (245, 232, 210), rough=0.3))
    if antlers:
        for p in ([(244, 40), (236, 4), (241, 2), (249, 38)], [(239, 22), (222, 8), (225, 4), (243, 17)],
                  [(245, 14), (260, -2), (264, 3), (247, 19)], [(251, 40), (262, 8), (267, 10), (256, 41)],
                  [(259, 22), (276, 12), (277, 17), (261, 27)]):
            c.append(cut(p, horn, rough=0.3))
    return build(300, 212, c, seed=seed)


def horn_piece(k=0, color=(250, 226, 150), seed=90):
    shapes = [[(0, 60), (8, 0), (16, 2), (10, 62)], [(0, 50), (14, 0), (22, 4), (8, 52), (20, 30), (34, 22), (34, 30)],
              [(0, 44), (10, 0), (18, 2), (10, 46)], [(0, 40), (18, 6), (24, 10), (8, 42)]]
    s = build(40, 64, [cut(shapes[k % 4], color, rough=0.3)], seed=seed + k, shadow=False, pad=10)
    return glow(s, (255, 200, 90), radius=22, strength=1.8)


def figure(skin=(196, 140, 100), robe=(220, 120, 40), hair=(35, 25, 25), sash=(240, 200, 90), crown=None, seed=0,
           beard=None, heads=0, jata=False, crescent=False, trishul=False, chakra=False, vajra=False, staff=False,
           saree=False, stripes=None, turban=None, long_hair=False, arm_up=False):
    """A standing deity or person facing the viewer (140 x 340), cut from paper."""
    c = []
    if long_hair:
        c.append(cut([(44, 40), (96, 40), (100, 176), (40, 176)], hair))
    if arm_up:
        c.append(cut([(46, 96), (12, 60), (22, 52), (56, 88)], skin))
    else:
        c.append(cut([(42, 92), (22, 186), (34, 190), (54, 100)], skin))
    if chakra:
        c.append(cut(ell(16, 40, 22, 22, 30), (236, 190, 70)))
        c.append(cut(ell(16, 40, 12, 12, 24), (200, 120, 40)))
        for k in range(8):
            a = k * math.pi / 4
            c.append(cut(ell(16 + 18 * math.cos(a), 40 + 18 * math.sin(a), 4, 4, 10), (255, 230, 150), rough=0))
    if not saree:
        c += [cut(rect(50, 270, 64, 332), skin), cut(rect(76, 270, 90, 332), skin),
              cut(rect(46, 326, 66, 336), shade(skin, 0.6)), cut(rect(74, 326, 94, 336), shade(skin, 0.6))]
    c.append(cut([(42, 84), (98, 84), (92, 190), (48, 190)], skin))
    c.append(cut([(44, 84), (64, 84), (96, 190), (80, 190)], sash))
    if saree:
        c.append(cut([(42, 184), (98, 184), (114, 336), (26, 336)], robe))
        c.append(cut([(26, 322), (114, 322), (114, 336), (26, 336)], sash))
    else:
        c.append(cut([(42, 184), (98, 184), (110, 282), (30, 282)], robe))
    if stripes:
        for k, x in enumerate((48, 64, 80, 94)):
            c.append(cut([(x, 200 + k % 2 * 14), (x + 6, 204 + k % 2 * 14), (x + 2, 250), (x - 4, 246)], stripes, rough=0.5))
    c.append(cut(rect(42, 182, 98, 194), sash))
    c.append(cut(rect(62, 70, 78, 88), skin))
    for k in range(heads):
        hx = 44 if k == 0 else 96
        c.append(cut(ell(hx, 56, 17, 21), shade(skin, 0.88)))
        if crown:
            c.append(cut([(hx - 14, 40), (hx - 8, 24), (hx, 34), (hx + 8, 24), (hx + 14, 40)], shade(crown, 0.9)))
    c.append(cut(ell(70, 50, 23, 27), skin))
    if beard:
        c.append(cut([(50, 56), (90, 56), (84, 90), (70, 104), (56, 90)], beard))
        for hx in ([44, 96] if heads else []):
            c.append(cut([(hx - 12, 62), (hx + 12, 62), (hx, 84)], beard))
    if turban:
        c.append(cut(ell(70, 30, 28, 17), turban))
    else:
        c.append(cut(ell(70, 32, 25, 16, 30, 180, 360), hair))
    if jata:
        c.append(cut(ell(70, 10, 17, 22), hair))
        c.append(cut(rect(54, 18, 86, 26), shade(hair, 1.6)))
    elif not turban and not crown:
        c.append(cut(ell(70, 14, 10, 9), hair))
    if crescent:
        outer = ell(50, 8, 11, 11, 20, 110, 290)
        inner = ell(54, 8, 8, 9, 20, 110, 290)[::-1]
        c.append(cut(outer + inner, (250, 246, 230), rough=0.2))
    if crown:
        c.append(cut([(48, 30), (54, 4), (62, 20), (70, -6), (78, 20), (86, 4), (92, 30)], crown))
        c.append(cut(ell(70, 22, 5, 5, 12), (200, 40, 40), rough=0))
    if trishul:
        wood, metal = (150, 100, 50), (236, 236, 242)
        c.append(cut([(110, 334), (117, 334), (121, 14), (114, 14)], wood))
        c.append(cut([(117, -36), (122, -22), (120, 10), (114, 10), (112, -22)], metal))
        c.append(cut([(96, -22), (102, -20), (106, 6), (117, 12), (117, 18), (102, 14), (96, 2)], metal))
        c.append(cut([(138, -22), (132, -20), (128, 6), (117, 12), (117, 18), (132, 14), (138, 2)], metal))
        c.append(cut([(104, 22), (112, 14), (112, 34)], (180, 60, 50)))
        c.append(cut([(130, 22), (122, 14), (122, 34)], (180, 60, 50)))
    if staff:
        c.append(cut([(108, 336), (114, 336), (120, 70), (114, 70)], (130, 90, 50)))
    c.append(cut([(96, 92), (116, 180), (104, 186), (86, 100)], skin))
    if vajra:
        c += [cut(ell(112, 172, 9, 7), (236, 190, 70)), cut(rect(108, 176, 116, 196), (236, 190, 70)), cut(ell(112, 200, 9, 7), (236, 190, 70))]
    return build(140, 340, c, seed=seed, sh_off=(5, 7), sh_blur=7)


def elephant(color=(150, 148, 160), seed=91):
    dk, far = shade(color, 0.75), shade(color, 0.85)
    c = [cut(rect(96, 130, 122, 214), far), cut(rect(186, 130, 212, 214), far),
         cut([(44, 100), (30, 150), (38, 152), (52, 106)], dk),
         cut(ell(140, 110, 96, 62), color),
         cut(rect(68, 140, 96, 216), color), cut(rect(160, 140, 188, 216), color),
         cut(ell(234, 92, 48, 50), color),
         cut([(256, 112), (280, 120), (284, 186), (296, 204), (280, 210), (266, 194), (262, 132), (244, 122)], color),
         cut([(248, 128), (276, 146), (272, 154), (244, 138)], (246, 240, 224)),
         cut(ell(206, 94, 30, 42), dk),
         cut(ell(252, 80, 4, 4, 12), (30, 25, 25), rough=0)]
    return build(300, 220, c, seed=seed)


def bird(color=(60, 120, 170), wing=None, seed=92):
    wing = wing or shade(color, 0.8)
    c = [cut([(30, 26), (6, 2), (20, 2), (40, 22)], wing), cut([(40, 26), (66, 0), (74, 4), (50, 26)], wing),
         cut(ell(40, 30, 22, 9), color), cut(ell(62, 26, 8, 7), color), cut([(68, 26), (80, 28), (68, 30)], (240, 170, 50), rough=0),
         cut([(20, 30), (2, 24), (4, 36)], color)]
    return build(82, 40, c, seed=seed, sh_alpha=0.25, sh_off=(3, 5), sh_blur=5, pad=12)


def tree(h=420, kind="shal", leaf=(64, 116, 58), trunk=(100, 70, 45), seed=93):
    w = int(h * 0.62)
    rng = random.Random(seed)
    c = []
    if kind == "tal":
        c.append(cut([(w * 0.47, h), (w * 0.55, h), (w * 0.56, h * 0.16), (w * 0.52, h * 0.16)], trunk))
        cx, cy = w * 0.54, h * 0.16
        for k in range(9):
            a = math.radians(-170 + k * 20 + rng.uniform(-6, 6))
            L = h * rng.uniform(0.22, 0.3)
            tx, ty = cx + L * math.cos(a), cy + L * math.sin(a) * 0.7 + L * 0.25
            nx, ny = -math.sin(a) * 12, math.cos(a) * 12
            c.append(cut([(cx, cy), ((cx + tx) / 2 + nx, (cy + ty) / 2 + ny - 10), (tx, ty), ((cx + tx) / 2 - nx, (cy + ty) / 2 - ny - 10)],
                         shade(leaf, rng.uniform(0.85, 1.15))))
        return build(w, h, c, seed=seed)
    c.append(cut([(w * 0.44, h), (w * 0.56, h), (w * 0.53, h * 0.4), (w * 0.47, h * 0.4)], trunk))
    c.append(cut([(w * 0.5, h * 0.55), (w * 0.3, h * 0.38), (w * 0.33, h * 0.36), (w * 0.52, h * 0.5)], trunk))
    for k in range(9):
        r = h * rng.uniform(0.12, 0.18)
        x = w * 0.5 + rng.uniform(-w * 0.28, w * 0.28)
        y = h * 0.3 + rng.uniform(-h * 0.14, h * 0.12)
        c.append(cut(ell(x, y, r, r * 0.9, 30), shade(leaf, rng.uniform(0.82, 1.18))))
    return build(w, h, c, seed=seed)


def kailash(w=760, h=560, rock=(126, 120, 160), snow=(248, 248, 252), seed=94):
    c = [cut([(0, h), (w * 0.36, h * 0.16), (w * 0.5, 0), (w * 0.64, h * 0.16), (w, h)], rock),
         cut([(w * 0.28, h * 0.32), (w * 0.36, h * 0.16), (w * 0.5, 0), (w * 0.64, h * 0.16), (w * 0.72, h * 0.32),
              (w * 0.62, h * 0.26), (w * 0.56, h * 0.34), (w * 0.5, h * 0.27), (w * 0.44, h * 0.35), (w * 0.38, h * 0.27)], snow)]
    for k, y in enumerate((0.46, 0.6, 0.73)):
        x0 = w * (0.5 - 0.5 * y * 1.05)
        x1 = w - x0
        c.append(cut([(x0 + 30, h * y), (x1 - 30, h * y - 6), (x1 - 40, h * y + 10), (x0 + 40, h * y + 14)], snow, rough=1.5))
    return build(w, h, c, seed=seed, sh_off=(0, -6), sh_blur=14, sh_alpha=0.3)


def lingam_round(seed=95, stone=(64, 60, 66)):
    c = [cut(ell(180, 284, 170, 40), (150, 140, 130)),
         cut([(316, 268), (366, 262), (366, 290), (316, 298)], (150, 140, 130)),
         cut(ell(180, 270, 150, 30), (176, 166, 156)),
         cut(rect(110, 120, 250, 270), stone),
         cut(ell(180, 122, 70, 62, 40, 180, 360), stone)]
    for k in range(3):
        y = 160 + k * 18
        c.append(cut([(116, y), (244, y - 4), (244, y + 6), (116, y + 10)], (238, 226, 200), rough=0.4))
    c.append(cut(ell(180, 222, 10, 10), (200, 30, 30), rough=0.3))
    for k in range(17):
        u = k / 16
        c.append(cut(ell(30 + u * 300, 298 - 14 * math.sin(u * math.pi), 14, 14, 20), (246, 140, 20) if k % 2 else (252, 196, 40), rough=1.2))
    return build(370, 330, c, seed=seed)


def milk_stream(h=160, seed=96):
    s = build(24, h, [cut([(8, 0), (16, 0), (20, h - 14), (24, h), (0, h), (4, h - 14)], (252, 250, 244), rough=0.4),
                      cut(ell(12, h, 26, 8), (252, 250, 244), rough=0.4)], seed=seed, shadow=False, pad=20)
    return glow(s, (255, 250, 230), radius=14, strength=1.2)

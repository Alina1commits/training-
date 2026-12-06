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

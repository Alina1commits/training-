"""Paper-cut stomach character + flat 2D graphics for the 'why does your stomach growl' reel."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import paper as P  # noqa: E402
from paper import cut, ell, rect, shade, build, Spr  # noqa: E402

PINK = (232, 128, 128)
PINK_D = (196, 84, 96)
LINING = (250, 186, 176)
INK = (60, 20, 30)

# centre line of a J-shaped stomach (local coords, 620 x 640), esophagus top-left, duodenum bottom-right
CTRL = [(230, -10), (236, 70), (222, 150), (180, 250), (178, 360), (232, 460), (340, 520),
        (450, 500), (520, 430), (560, 400), (596, 420), (608, 500), (604, 600)]
# radius along the line (same count as CTRL)
RAD = [24, 26, 60, 132, 150, 140, 118, 92, 52, 30, 30, 30, 30]
SW, SH = 640, 640


def _catmull(pts, n=18):
    out = []
    p = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    out.append(pts[-1])
    return out


def _radius_curve(n):
    xs = np.linspace(0, 1, len(RAD))
    return np.interp(np.linspace(0, 1, n), xs, RAD)


LINE = _catmull(CTRL)
_L = np.array(LINE)
_seg = np.r_[0, np.cumsum(np.hypot(*np.diff(_L, axis=0).T))]
S_OF = _seg / _seg[-1]          # arc-length parameter 0..1 of every line point
R0 = _radius_curve(len(LINE))
# smooth radius in arc length (control radius indexed by control point index, fine)


def point_at(s):
    """(x, y) on the centre line at arc parameter s (0..1)."""
    return float(np.interp(s, S_OF, _L[:, 0])), float(np.interp(s, S_OF, _L[:, 1]))


def radius_at(s, squeeze=None):
    r = float(np.interp(s, S_OF, R0))
    if squeeze:
        r *= squeeze_factor(np.array([s]), squeeze)[0]
    return r


def squeeze_factor(s, squeeze):
    """squeeze = list of (pos, depth, width): constriction rings travelling along the stomach."""
    f = np.ones_like(s, dtype=float)
    for pos, depth, width in squeeze:
        f *= 1 - depth * np.exp(-((s - pos) / width) ** 2)
    return f


def outline(squeeze=(), scale=1.0):
    r = R0 * squeeze_factor(S_OF, squeeze) * scale
    d = np.gradient(_L, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    left = _L + nrm * r[:, None]
    right = _L - nrm * r[:, None]
    return [tuple(p) for p in left] + [tuple(p) for p in right[::-1]], r


def stomach(squeeze=(), face="happy", blush=False, seed=7, body=PINK, empty=False, look=(0, 0)):
    """The stomach character. squeeze: constriction rings. face: happy / sad / wow / squint / none."""
    poly, r = outline(squeeze)
    inner, _ = outline(squeeze, scale=0.72)
    c = [cut(poly, body)]
    c.append(cut(inner, shade(body, 1.12)))
    # rugae (folds of the lining) as short curved slits
    for k, s in enumerate(np.linspace(0.3, 0.68, 6)):
        x, y = point_at(s)
        rr = radius_at(s, squeeze) * 0.45
        a = 0.8 + 0.5 * k
        c.append(cut(ell(x + 18 * math.cos(a), y + 18 * math.sin(a), rr * 0.55, 6, 14, 0, 360), shade(body, 0.95), rough=0.4))
    # muscle ring at each constriction (2D accent)
    for pos, depth, width in squeeze:
        if depth > 0.15 and 0.2 < pos < 0.95:
            x, y = point_at(pos)
            x2, y2 = point_at(min(1, pos + 0.01))
            ang = math.atan2(y2 - y, x2 - x) + math.pi / 2
            rr = radius_at(pos, squeeze) * 1.04
            dx, dy = math.cos(ang) * rr, math.sin(ang) * rr
            w = 9
            tx, ty = -math.sin(ang) * w, math.cos(ang) * w
            c.append(cut([(x + dx + tx, y + dy + ty), (x - dx + tx, y - dy + ty), (x - dx - tx, y - dy - ty), (x + dx - tx, y + dy - ty)], PINK_D, rough=0.5))
    # face on the body
    if face != "none":
        fx, fy = point_at(0.5)
        fx += 10 + look[0]
        fy -= 20 + look[1]
        white, pup = (252, 248, 240), (40, 20, 24)
        for ex in (-46, 46):
            if face == "squint":
                c.append(cut([(fx + ex - 24, fy - 4), (fx + ex + 24, fy - 4), (fx + ex + 24, fy + 6), (fx + ex - 24, fy + 6)], INK, rough=0.3))
            else:
                ry = 30 if face == "wow" else 26
                c.append(cut(ell(fx + ex, fy, 22, ry, 30), white, rough=0.3))
                py = 4 if face == "sad" else 0
                c.append(cut(ell(fx + ex + 4 + look[0] * 0.3, fy + 4 + py, 11, 13, 20), pup, rough=0))
                c.append(cut(ell(fx + ex + 8, fy - 2 + py, 4, 4, 10), white, rough=0))
                if face == "sad":
                    c.append(cut([(fx + ex - 26, fy - 34 + (ex < 0) * 12), (fx + ex + 26, fy - 34 + (ex > 0) * 12),
                                  (fx + ex + 26, fy - 26 + (ex > 0) * 12), (fx + ex - 26, fy - 26 + (ex < 0) * 12)], INK, rough=0.2))
        my = fy + 62
        if face == "happy":
            c.append(cut(ell(fx, my - 12, 34, 26, 30, 10, 170), INK, rough=0.3))
            c.append(cut(ell(fx, my + 2, 16, 8, 20, 10, 170), (230, 90, 100), rough=0))
        elif face == "sad":
            c.append(cut(ell(fx, my + 16, 26, 18, 30, 190, 350), INK, rough=0.3))
        elif face in ("wow", "squint"):
            c.append(cut(ell(fx, my, 18 if face == "wow" else 30, 24 if face == "wow" else 14, 30), INK, rough=0.3))
        if blush or face == "squint":
            for ex in (-78, 78):
                c.append(cut(ell(fx + ex, fy + 40, 20, 11, 20), (240, 96, 110), rough=0.2))
    return build(SW, SH, c, seed=seed, sh_off=(8, 12), sh_blur=12, sh_alpha=0.4)


class Frames:
    """Pre-renders a looping set of stomach poses; pick a frame from time."""

    def __init__(self, fn, n):
        self.frames = [fn(k / n) for k in range(n)]
        self.n = n


class AnimItem:
    """Item whose sprite changes with time: wraps engine.Item behaviour."""


def flat(w, h, draw_fn, pad=20):
    """Crisp flat 2D graphic (no paper texture), drawn at 2x and reduced."""
    img = Image.new("RGBA", ((w + 2 * pad) * 2, (h + 2 * pad) * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    draw_fn(d, lambda v: (v + pad) * 2, 2)
    img = img.resize((w + 2 * pad, h + 2 * pad), Image.LANCZOS)
    return Spr(img, pad, w, h)


# ---------------------------------------------------------------- other paper-cut characters & props
SKIN = (214, 160, 120)


def student(shirt=(245, 245, 240), hair=(40, 28, 24), look=0, mood="calm", seed=0, tie=None):
    c = []
    c.append(cut([(30, 380), (56, 250), (244, 250), (270, 380)], shirt))
    c.append(cut([(110, 250), (150, 300), (190, 250), (176, 244), (150, 272), (124, 244)], shade(shirt, 0.86)))
    if tie:
        c.append(cut([(142, 276), (158, 276), (166, 370), (150, 384), (134, 370)], tie))
    c.append(cut(rect(128, 205, 172, 262), shade(SKIN, 0.9)))
    c.append(cut(ell(70, 156, 16, 22), SKIN))
    c.append(cut(ell(230, 156, 16, 22), SKIN))
    c.append(cut(ell(150, 150, 80, 92), SKIN))
    c.append(cut(ell(150, 112, 86, 64, 40, 180, 360), hair))
    c.append(cut([(66, 112), (234, 112), (226, 132), (180, 120), (150, 138), (110, 118), (72, 134)], hair))
    white, ink = (252, 250, 244), (40, 24, 22)
    for ex in (-30, 30):
        if mood == "squint":
            c.append(cut([(150 + ex - 16, 154), (150 + ex + 16, 148), (150 + ex + 16, 156), (150 + ex - 16, 162)], ink, rough=0.2))
        else:
            ry = 19 if mood == "shock" else 15
            c.append(cut(ell(150 + ex, 156, 13, ry, 24), white, rough=0.2))
            c.append(cut(ell(150 + ex + look * 6, 158, 6.5, 8, 16), ink, rough=0))
        c.append(cut([(150 + ex - 16, 128), (150 + ex + 16, 128 - (mood == "shock") * 6), (150 + ex + 16, 134 - (mood == "shock") * 6), (150 + ex - 16, 134)], hair, rough=0.2))
    if mood == "calm":
        c.append(cut(ell(150, 196, 16, 8, 20, 10, 170), ink, rough=0.2))
    elif mood == "shock":
        c.append(cut(ell(150 + look * 3, 202, 9, 12, 20), ink, rough=0.2))
    else:
        c.append(cut([(132, 200), (168, 196), (168, 202), (132, 206)], ink, rough=0.2))
        for ex in (-52, 52):
            c.append(cut(ell(150 + ex, 184, 16, 9, 20), (236, 104, 104), rough=0.2))
    return build(300, 384, c, seed=seed, sh_off=(5, 7), sh_blur=7)


def desk(w=460, seed=0, wood=(160, 104, 60)):
    c = [cut(rect(0, 0, w, 26), shade(wood, 1.15)), cut(rect(10, 22, w - 10, 170), wood),
         cut(rect(30, 50, w - 30, 140), shade(wood, 0.88))]
    return build(w, 170, c, seed=seed, sh_off=(4, 8), sh_blur=8)


def brain(face="calm", seed=0):
    col, d = (236, 160, 186), (206, 120, 156)
    c = [cut(ell(200, 150, 190, 135, 60), col)]
    for x, y, r in [(80, 90, 70), (170, 60, 80), (270, 70, 78), (330, 140, 60), (90, 190, 62), (300, 210, 60)]:
        c.append(cut(ell(x, y, r, r * 0.85, 40), col))
    c.append(cut(rect(196, 20, 206, 270), d, rough=0.6))
    for x, y in [(90, 110), (150, 170), (270, 120), (300, 200), (140, 70), (250, 60)]:
        c.append(cut(ell(x, y, 34, 7, 20, 0, 360), d, rough=0.6))
    c.append(cut([(210, 260), (250, 280), (240, 330), (214, 320)], (220, 140, 170)))
    if face:
        white, ink = (252, 248, 240), (60, 20, 40)
        for ex in (-40, 40):
            c.append(cut(ell(200 + ex, 170, 20, 24, 30), white, rough=0.2))
            c.append(cut(ell(200 + ex + 3, 176, 10, 12, 20), ink, rough=0))
        if face == "calm":
            c.append(cut(ell(200, 220, 22, 12, 20, 10, 170), ink, rough=0.2))
        else:
            c.append(cut(ell(200, 228, 22, 22, 30), ink, rough=0.2))
    return build(400, 340, c, seed=seed)


def drop(seed=0, col=(255, 196, 60)):
    c = [cut([(30, 0), (44, 28), (54, 50)] + ell(30, 52, 24, 24, 30, 0, 180)[::-1][::1] + [(6, 50), (16, 28)], col, rough=0.3)]
    c = [cut([(30, 0)] + ell(30, 50, 24, 24, 30, -20, 200), col, rough=0.3)]
    c.append(cut(ell(22, 50, 5, 7, 12), (60, 30, 10), rough=0))
    c.append(cut(ell(38, 50, 5, 7, 12), (60, 30, 10), rough=0))
    c.append(cut(ell(30, 62, 8, 4, 12, 10, 170), (60, 30, 10), rough=0))
    return build(60, 76, c, seed=seed, sh_off=(3, 4), sh_blur=4, sh_alpha=0.35, pad=16)


def food(kind, seed=0):
    if kind == "roti":
        return build(54, 44, [cut(ell(27, 22, 27, 20, 24), (226, 180, 100)), cut(ell(20, 18, 5, 4, 10), (176, 120, 60), rough=0)], seed=seed, pad=12, sh_blur=4, sh_off=(2, 3))
    if kind == "pea":
        return build(30, 30, [cut(ell(15, 15, 15, 15, 20), (110, 170, 70)), cut(ell(10, 10, 4, 4, 8), (170, 220, 120), rough=0)], seed=seed, pad=12, sh_blur=4, sh_off=(2, 3))
    if kind == "carrot":
        return build(36, 36, [cut(rect(0, 0, 36, 36), (236, 128, 40))], seed=seed, pad=12, sh_blur=4, sh_off=(2, 3))
    return build(40, 24, [cut(ell(20, 12, 20, 12, 18), (250, 244, 226))], seed=seed, pad=12, sh_blur=4, sh_off=(2, 3))  # rice


def broom(seed=0):
    c = [cut(rect(46, 0, 58, 260), (150, 100, 50)),
         cut([(20, 250), (84, 250), (104, 380), (0, 380)], (230, 196, 110))]
    for x in range(8, 100, 14):
        c.append(cut([(x, 300), (x + 4, 300), (x + 6, 380), (x + 2, 380)], (196, 156, 80), rough=0.2))
    c.append(cut(rect(34, 244, 70, 262), (196, 60, 50)))
    return build(104, 380, c, seed=seed)


# ---------------------------------------------------------------- flat 2D graphics (crisp, no paper)

def bubble(r=26):
    def dr(d, m, s):
        d.ellipse((m(0), m(0), m(2 * r), m(2 * r)), fill=(200, 236, 255, 150), outline=(255, 255, 255, 235), width=3 * s)
        d.ellipse((m(r * 0.45), m(r * 0.4), m(r * 0.85), m(r * 0.75)), fill=(255, 255, 255, 230))
    return flat(2 * r, 2 * r, dr, pad=6)


def ring(r=200, col=(255, 255, 255), width=10):
    def dr(d, m, s):
        d.arc((m(0), m(0), m(2 * r), m(2 * r)), -60, 60, fill=col + (255,), width=width * s)
        d.arc((m(0), m(0), m(2 * r), m(2 * r)), 120, 240, fill=col + (255,), width=width * s)
    return flat(2 * r, 2 * r, dr, pad=10)


def tag(text, size=50, bg=(40, 60, 120), fg=(255, 255, 255), latin=False):
    from PIL import ImageFont
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size) if latin else P.font("sans", size)
    l, t, r, b = f.getbbox(text)
    w, h = int(r - l + size * 1.0), int(size * 1.55)

    def dr(d, m, s):
        d.rounded_rectangle((m(4), m(6), m(w + 4), m(h + 6)), radius=h * s // 2, fill=(0, 0, 0, 70))
        d.rounded_rectangle((m(0), m(0), m(w), m(h)), radius=h * s // 2, fill=bg + (255,))
    spr = flat(w, h, dr, pad=14)
    ImageDraw.Draw(spr.img).text((spr.pad + (w - (r - l)) / 2 - l, spr.pad + (h - size * 1.3) / 2 - 2), text, font=f, fill=fg)
    spr.is_text = True
    return spr


def bang(text, size=130, fill=(255, 222, 60), stroke=(120, 30, 20)):
    s = P.text_plain(text, size=size, kind="sans", fill=fill, stroke=10, stroke_fill=stroke, glow_col=None)
    s.is_text = True
    return s


def dotted_path(pts, col=(255, 230, 150), r=6, gap=30):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, y0 = min(xs) - 20, min(ys) - 20
    w, h = int(max(xs) - x0 + 20), int(max(ys) - y0 + 20)

    def dr(d, m, s):
        acc = 0
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            L = math.hypot(bx - ax, by - ay)
            k = acc
            while k < L:
                x, y = ax + (bx - ax) * k / L - x0, ay + (by - ay) * k / L - y0
                d.ellipse((m(x - r), m(y - r), m(x + r), m(y + r)), fill=col + (220,))
                k += gap
            acc = k - L
    return flat(w, h, dr, pad=10), (x0, y0)


def clock(r=90):
    def dr(d, m, s):
        d.ellipse((m(0), m(0), m(2 * r), m(2 * r)), fill=(255, 250, 236, 255), outline=(40, 60, 120, 255), width=10 * s)
        for k in range(12):
            a = k * math.pi / 6
            d.line((m(r + math.cos(a) * r * 0.72), m(r + math.sin(a) * r * 0.72), m(r + math.cos(a) * r * 0.84), m(r + math.sin(a) * r * 0.84)), fill=(40, 60, 120, 255), width=5 * s)
    return flat(2 * r, 2 * r, dr, pad=10)


def hand(length, width=10, col=(200, 50, 50)):
    def dr(d, m, s):
        d.rounded_rectangle((m(0), m(0), m(width), m(length)), radius=width * s // 2, fill=col + (255,))
    return flat(width, length, dr, pad=6)


def speedlines(w=300, h=200, col=(255, 255, 255)):
    def dr(d, m, s):
        for k, y in enumerate((20, 80, 140, 190)):
            d.line((m(20 + 30 * (k % 2)), m(y), m(w - 20 * k), m(y)), fill=col + (200,), width=8 * s)
    return flat(w, h, dr)


def body_xray(w=760, h=1500, col=(120, 220, 255)):
    def dr(d, m, s):
        lw = 7 * s
        c = col + (255,)
        cx = w / 2
        d.ellipse((m(cx - 130), m(20), m(cx + 130), m(310)), outline=c, width=lw)
        d.line([(m(cx - 60), m(300)), (m(cx - 64), m(380)), (m(cx - 300), m(450)), (m(cx - 360), m(560)), (m(cx - 380), m(1000)),
                (m(cx - 320), m(1010)), (m(cx - 300), m(640)), (m(cx - 270), m(900)), (m(cx - 250), m(1200)),
                (m(cx - 230), m(1500))], fill=c, width=lw, joint="curve")
        d.line([(m(cx + 60), m(300)), (m(cx + 64), m(380)), (m(cx + 300), m(450)), (m(cx + 360), m(560)), (m(cx + 380), m(1000)),
                (m(cx + 320), m(1010)), (m(cx + 300), m(640)), (m(cx + 270), m(900)), (m(cx + 250), m(1200)),
                (m(cx + 230), m(1500))], fill=c, width=lw, joint="curve")
        for k in range(6):  # ribs
            y = 520 + k * 52
            d.arc((m(cx - 230 + k * 6), m(y), m(cx + 230 - k * 6), m(y + 120)), 200, 340, fill=col + (90,), width=5 * s)
        d.line([(m(cx), m(440)), (m(cx), m(1150))], fill=col + (70,), width=8 * s)
    return flat(w, h, dr)

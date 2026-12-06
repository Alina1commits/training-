"""Example frames of each animation style the channel can use (all drawn in code, free).
Same subject in every frame: Pashupatinath and the deer (next story).
Run: python3 styles.py  ->  out/*.jpg and out/all-styles.jpg"""
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import paper as P  # noqa: E402

W, H = 1920, 1080
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
STORY1 = os.path.join(HERE, "..", "01-kedarnath-pashupatinath", "out", "main.mp4")


# ---------------------------------------------------------------- sprite helpers

def fit(spr, height):
    """Sprite image scaled so the drawn shape is `height` px tall; returns RGBA crop of the shape."""
    s = height / spr.h
    img = spr.img.resize((int(spr.img.width * s), int(spr.img.height * s)), Image.LANCZOS)
    a = img.getchannel("A").point(lambda v: 255 if v > 140 else 0)
    img.putalpha(a)
    return img.crop(a.getbbox())


def mask_of(img):
    return img.getchannel("A")


def grow(m, px):
    return m.filter(ImageFilter.MaxFilter(px * 2 + 1)) if px > 0 else m


def put(canvas, img, cx, base):
    """Paste RGBA `img` with its bottom centre at (cx, base)."""
    canvas.alpha_composite(img, (int(cx - img.width / 2), int(base - img.height)))


def solid(m, color):
    im = Image.new("RGBA", m.size, color + (255,))
    im.putalpha(m)
    return im


def outline(m, px, color=(20, 14, 10)):
    return solid(ImageChops.subtract(grow(m, px), m), color)


def flat(img, colors=6, sat=1.35):
    """Posterise a sprite into a few flat colours (folk-painting look)."""
    a = mask_of(img)
    rgb = img.convert("RGB").quantize(colors, method=Image.Quantize.MEDIANCUT).convert("RGB")
    arr = np.asarray(rgb, np.float32)
    g = arr.mean(2, keepdims=True)
    arr = (g + (arr - g) * sat).clip(0, 255).astype(np.uint8)
    out = Image.fromarray(arr).convert("RGBA")
    out.putalpha(a)
    edges = rgb.filter(ImageFilter.FIND_EDGES).convert("L").point(lambda v: 255 if v > 18 else 0)
    edges = ImageChops.multiply(grow(edges, 1), a)
    out.alpha_composite(solid(edges, (25, 15, 10)))
    return out


def label(text, size=64, color=(70, 15, 10), kind="serif"):
    f = P.font(kind, size)
    l, t, r, b = f.getbbox(text)
    im = Image.new("RGBA", (r - l + 20, b - t + 30), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - l, 10 - t), text, font=f, fill=color)
    return im


TEMPLE = P.pashupati_temple()
DEER = P.deer()
SHIVA = P.person(skin=(120, 150, 200), robe=(230, 120, 40), hair=(35, 25, 25), crown=(240, 200, 90))


# ---------------------------------------------------------------- 1. paper-cut / 4. map (frames from story 01)

def from_video(t, name):
    out = os.path.join(OUT, name)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", STORY1, "-frames:v", "1", "-q:v", "3", out], check=True)
    return out


# ---------------------------------------------------------------- 2. shadow silhouettes

def silhouette():
    c = P.sky(W, H, (60, 20, 40), (250, 150, 60), mid=(220, 80, 50))
    sun = P.sun(170, (255, 210, 120))
    c.alpha_composite(sun.img, (int(W * 0.62 - sun.img.width / 2), int(H * 0.52 - sun.img.height / 2)))
    ink = (28, 12, 16)
    d = ImageDraw.Draw(c)
    rng = random.Random(4)
    pts = [(0, H)] + [(x, H * 0.78 - 40 * math.sin(x / 300) - rng.uniform(0, 12)) for x in range(0, W + 40, 40)] + [(W, H)]
    d.polygon(pts, fill=ink)
    put(c, solid(mask_of(fit(TEMPLE, 520)), ink), W * 0.66, H * 0.8)
    put(c, solid(mask_of(fit(DEER, 230)), ink), W * 0.3, H * 0.84)
    put(c, solid(mask_of(fit(SHIVA, 330)), ink), W * 0.43, H * 0.83)
    for x, h in ((80, 520), (250, 420), (1800, 560)):  # trees
        d.line((x, H, x, H - h * 0.6), fill=ink, width=22)
        for dx, dy, r in ((0, 0.75, 130), (-90, 0.62, 100), (90, 0.62, 100), (-40, 0.9, 90), (50, 0.88, 95)):
            d.ellipse((x + dx - r, H - h * dy - r * 0.8, x + dx + r, H - h * dy + r * 0.8), fill=ink)
    return c


# ---------------------------------------------------------------- 3. Pattachitra-inspired folk painting

def border_band(c, inset, width, base, motif, color):
    d = ImageDraw.Draw(c)
    x0, y0, x1, y1 = inset, inset, W - inset, H - inset
    d.rectangle((x0, y0, x1, y1), outline=(20, 14, 10), width=4)
    d.rectangle((x0 + width, y0 + width, x1 - width, y1 - width), outline=(20, 14, 10), width=4)
    for side in range(4):
        n = int(((x1 - x0) if side % 2 == 0 else (y1 - y0)) / width)
        for k in range(n):
            if side == 0:
                cx, cy = x0 + (k + 0.5) * width, y0 + width / 2
            elif side == 1:
                cx, cy = x0 + (k + 0.5) * width, y1 - width / 2
            elif side == 2:
                cx, cy = x0 + width / 2, y0 + (k + 0.5) * width
            else:
                cx, cy = x1 - width / 2, y0 + (k + 0.5) * width
            motif(d, cx, cy, width * 0.36, color)


def m_triangle(d, cx, cy, r, col):
    d.polygon([(cx - r, cy + r * 0.7), (cx + r, cy + r * 0.7), (cx, cy - r)], fill=col, outline=(20, 14, 10))


def m_dot(d, cx, cy, r, col):
    d.ellipse((cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55), fill=col, outline=(20, 14, 10), width=2)


def m_petal(d, cx, cy, r, col):
    d.ellipse((cx - r, cy - r * 0.45, cx + r, cy + r * 0.45), fill=col, outline=(20, 14, 10), width=2)
    d.ellipse((cx - r * 0.2, cy - r * 0.2, cx + r * 0.2, cy + r * 0.2), fill=(20, 14, 10))


def folk_tree(c, x, base, h, leaf, outline_col=(20, 14, 10)):
    d = ImageDraw.Draw(c)
    d.polygon([(x - 18, base), (x + 18, base), (x + 8, base - h * 0.55), (x - 8, base - h * 0.55)], fill=(120, 60, 30), outline=outline_col)
    for k in range(16):
        a = k / 16 * 2 * math.pi
        r = h * 0.28
        lx, ly = x + math.cos(a) * r, base - h * 0.7 + math.sin(a) * r * 0.8
        d.ellipse((lx - 46, ly - 26, lx + 46, ly + 26), fill=leaf, outline=outline_col, width=3)
    d.ellipse((x - h * 0.22, base - h * 0.88, x + h * 0.22, base - h * 0.52), fill=leaf, outline=outline_col, width=3)


def pattachitra():
    c = Image.new("RGBA", (W, H), (176, 38, 30, 255))
    border_band(c, 14, 56, None, m_triangle, (240, 220, 170))
    border_band(c, 70, 44, None, m_petal, (60, 120, 60))
    d = ImageDraw.Draw(c)
    d.rectangle((118, 118, W - 118, H - 118), fill=(232, 176, 62), outline=(20, 14, 10), width=5)
    d.rectangle((118, H - 260, W - 118, H - 118), fill=(70, 120, 60), outline=(20, 14, 10), width=5)
    for k in range(40):  # flower dots on the ground
        x, y = 150 + k * 44, H - 200 + (k % 2) * 40
        m_petal(d, x, y, 14, (240, 220, 170))
    cx, cy = W * 0.5, 240  # sun with rays
    for k in range(16):
        a = k / 16 * 2 * math.pi
        d.polygon([(cx + math.cos(a - 0.12) * 70, cy + math.sin(a - 0.12) * 70), (cx + math.cos(a) * 120, cy + math.sin(a) * 120),
                   (cx + math.cos(a + 0.12) * 70, cy + math.sin(a + 0.12) * 70)], fill=(200, 50, 30), outline=(20, 14, 10))
    d.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=(250, 210, 80), outline=(20, 14, 10), width=4)
    folk_tree(c, 300, H - 230, 520, (40, 110, 50))
    folk_tree(c, W - 300, H - 230, 520, (40, 110, 50))
    t = flat(fit(TEMPLE, 560))
    c.alpha_composite(outline(mask_of(t), 5), (int(W * 0.66 - t.width / 2), int(H - 220 - t.height)))
    put(c, t, W * 0.66, H - 220)
    deer = flat(fit(DEER, 280), sat=1.6)
    dm = mask_of(deer)
    spots = Image.new("L", deer.size, 0)
    sd = ImageDraw.Draw(spots)
    rng = random.Random(3)
    for _ in range(60):
        x, y = rng.uniform(0, deer.width), rng.uniform(deer.height * 0.3, deer.height * 0.6)
        sd.ellipse((x - 6, y - 6, x + 6, y + 6), fill=255)
    deer.alpha_composite(solid(ImageChops.multiply(spots, dm.filter(ImageFilter.MinFilter(9))), (250, 240, 210)))
    c.alpha_composite(outline(dm, 5), (int(W * 0.34 - deer.width / 2), int(H - 200 - deer.height)))
    put(c, deer, W * 0.34, H - 200)
    return c


# ---------------------------------------------------------------- 4. Madhubani-inspired

def hatch(size, cols, step=12, angle=1):
    im = Image.new("RGBA", size, cols[0] + (255,))
    d = ImageDraw.Draw(im)
    w, h = size
    for k, x in enumerate(range(-h, w + h, step)):
        d.line((x, 0, x + h * angle, h), fill=cols[1 + k % (len(cols) - 1)] + (255,), width=step // 2)
    return im


def madhu_fill(img, cols):
    m = mask_of(img)
    pat = hatch(img.size, cols)
    pat.putalpha(m.filter(ImageFilter.MinFilter(13)))
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.alpha_composite(solid(m, (245, 232, 200)))
    out.alpha_composite(pat)
    inner = ImageChops.subtract(m.filter(ImageFilter.MinFilter(9)), m.filter(ImageFilter.MinFilter(13)))
    out.alpha_composite(solid(inner, (20, 14, 10)))
    return out


def madhubani():
    c = Image.new("RGBA", (W, H), (244, 230, 196, 255))
    d = ImageDraw.Draw(c)
    for inset in (20, 34, 90, 104):
        d.rectangle((inset, inset, W - inset, H - inset), outline=(20, 14, 10), width=4)
    for x in range(40, W - 40, 36):  # scallop band
        for y in (52, H - 88):
            d.pieslice((x, y, x + 36, y + 36), 0, 180, fill=(200, 40, 60), outline=(20, 14, 10))
    for y in range(110, H - 110, 36):
        for x in (52, W - 88):
            d.pieslice((x, y, x + 36, y + 36), 90, 270, fill=(30, 110, 70), outline=(20, 14, 10))
    cx, cy, r = 330, 300, 90  # sun with a face
    for k in range(24):
        a = k / 24 * 2 * math.pi
        d.line((cx + math.cos(a) * r, cy + math.sin(a) * r, cx + math.cos(a) * (r + 60), cy + math.sin(a) * (r + 60)), fill=(220, 120, 20), width=8)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(245, 190, 40), outline=(20, 14, 10), width=5)
    d.ellipse((cx - r + 12, cy - r + 12, cx + r - 12, cy + r - 12), outline=(20, 14, 10), width=3)
    for ex in (-30, 30):
        d.ellipse((cx + ex - 16, cy - 22, cx + ex + 16, cy - 2), fill=(255, 255, 255), outline=(20, 14, 10), width=3)
        d.ellipse((cx + ex - 6, cy - 18, cx + ex + 6, cy - 6), fill=(20, 14, 10))
    d.arc((cx - 34, cy + 4, cx + 34, cy + 44), 20, 160, fill=(200, 30, 40), width=5)
    for k, (fx, fy) in enumerate(((W - 420, 250), (W - 300, 330))):  # pair of fish
        d.ellipse((fx - 90, fy - 34, fx + 90, fy + 34), fill=(30, 130, 160), outline=(20, 14, 10), width=4)
        d.polygon([(fx + 80, fy), (fx + 140, fy - 40), (fx + 140, fy + 40)], fill=(200, 40, 60), outline=(20, 14, 10))
        d.ellipse((fx - 70, fy - 10, fx - 52, fy + 8), fill=(255, 255, 255), outline=(20, 14, 10), width=3)
        for s in range(-40, 70, 18):
            d.arc((fx + s - 14, fy - 24, fx + s + 14, fy + 24), 270, 90, fill=(20, 14, 10), width=2)
    d.line((120, H - 210, W - 120, H - 210), fill=(20, 14, 10), width=4)
    for x in range(140, W - 140, 70):  # lotus row
        d.polygon([(x, H - 214), (x + 18, H - 260), (x + 36, H - 214)], fill=(220, 70, 110), outline=(20, 14, 10))
    t = madhu_fill(fit(TEMPLE, 520), [(250, 200, 60), (200, 40, 60), (250, 200, 60), (30, 110, 70)])
    c.alpha_composite(outline(mask_of(t), 5), (int(W * 0.66 - t.width / 2), int(H - 214 - t.height)))
    put(c, t, W * 0.66, H - 214)
    dr = madhu_fill(fit(DEER, 300), [(240, 170, 60), (200, 40, 60), (20, 14, 10)])
    c.alpha_composite(outline(mask_of(dr), 5), (int(W * 0.33 - dr.width / 2), int(H - 214 - dr.height)))
    put(c, dr, W * 0.33, H - 214)
    return c


# ---------------------------------------------------------------- 5. Warli-inspired

def warli_person(d, x, y, s, col, arms="up", phase=0):
    d.ellipse((x - 9 * s, y - 64 * s, x + 9 * s, y - 46 * s), fill=col)
    d.polygon([(x - 16 * s, y - 44 * s), (x + 16 * s, y - 44 * s), (x, y - 22 * s)], fill=col)
    d.polygon([(x - 15 * s, y), (x + 15 * s, y), (x, y - 22 * s)], fill=col)
    w = max(2, int(3 * s))
    d.line((x - 6 * s, y, x - 14 * s, y + 26 * s), fill=col, width=w)
    d.line((x + 6 * s, y, x + 14 * s, y + 26 * s), fill=col, width=w)
    up = -20 if arms == "up" else 10
    d.line((x - 15 * s, y - 42 * s, x - 34 * s, y + (up - 30) * s), fill=col, width=w)
    d.line((x + 15 * s, y - 42 * s, x + 34 * s, y + (up - 30 - phase) * s), fill=col, width=w)


def warli():
    bg = np.full((H, W, 3), (150, 72, 42), np.float32) * P.paper_texture(W, H, 9)[..., None] ** 0.8
    c = Image.fromarray(bg.clip(0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(c)
    col = (246, 240, 228)
    cx, cy = 520, 690  # tarpa dance circle
    for k in range(16):
        a = k / 16 * 2 * math.pi
        warli_person(d, cx + math.cos(a) * 300, cy + math.sin(a) * 120, 1.1 + 0.25 * math.sin(a), col, phase=(k % 2) * 10)
    warli_person(d, cx, cy + 20, 1.5, col)
    d.line((cx + 30, cy - 70, cx + 70, cy - 110), fill=col, width=6)  # tarpa player instrument
    d.ellipse((cx + 60, cy - 126, cx + 90, cy - 96), outline=col, width=4)
    tx, ty = 1450, 760  # temple / hut
    d.polygon([(tx - 220, ty - 230), (tx + 220, ty - 230), (tx, ty - 470)], outline=col, width=8)
    d.rectangle((tx - 180, ty - 230, tx + 180, ty), outline=col, width=8)
    d.rectangle((tx - 40, ty - 120, tx + 40, ty), fill=col)
    for k in range(7):
        d.line((tx - 200 + k * 66, ty - 230, tx, ty - 470), fill=col, width=3)
    d.line((tx, ty - 470, tx, ty - 540), fill=col, width=6)  # trishul on top
    for dx in (-20, 0, 20):
        d.line((tx + dx, ty - 540, tx + dx, ty - 575), fill=col, width=5)
    d.line((tx - 20, ty - 540, tx + 20, ty - 540), fill=col, width=5)
    for k, (x, y, s) in enumerate(((1000, 900, 1.3), (1130, 940, 1.0))):  # deer
        d.polygon([(x - 60 * s, y - 70 * s), (x + 50 * s, y - 70 * s), (x - 5 * s, y - 30 * s)], fill=col)
        d.polygon([(x - 60 * s, y - 70 * s), (x + 50 * s, y - 70 * s), (x - 5 * s, y - 100 * s)], fill=col)
        for lx in (-50, -30, 30, 45):
            d.line((x + lx * s, y - 60 * s, x + (lx + 6) * s, y), fill=col, width=4)
        d.line((x + 50 * s, y - 80 * s, x + 80 * s, y - 120 * s), fill=col, width=6)
        d.ellipse((x + 70 * s, y - 135 * s, x + 100 * s, y - 112 * s), fill=col)
        for a in (-1, 1):
            d.line((x + 85 * s, y - 132 * s, x + (85 + a * 20) * s, y - 175 * s), fill=col, width=4)
            d.line((x + (85 + a * 10) * s, y - 152 * s, x + (85 + a * 32) * s, y - 160 * s), fill=col, width=3)
    for x in (120, 1820):  # trees
        d.line((x, 980, x, 420), fill=col, width=10)
        for k in range(9):
            y = 440 + k * 55
            for a in (-1, 1):
                d.line((x, y, x + a * (150 - k * 10), y - 40), fill=col, width=4)
                for j in range(5):
                    lx, ly = x + a * (40 + j * 25), y - 10 - j * 6
                    d.ellipse((lx - 6, ly - 10, lx + 6, ly + 4), fill=col)
    d.ellipse((1650, 120, 1770, 240), fill=col)  # sun
    d.ellipse((250, 110, 330, 190), outline=col, width=5)  # moon
    d.line((0, 1000, W, 1000), fill=col, width=4)
    for x in range(0, W, 40):
        d.polygon([(x, 1000), (x + 20, 1000), (x + 10, 985)], fill=col)
    return c


# ---------------------------------------------------------------- 6. watercolour and ink

def wash(canvas, m, color, opacity=0.6, blur=8, seed=0, edge=0.6):
    """Multiply a watercolour wash of `color` through mask `m` (L image) with darker pooled edges."""
    rng = np.random.default_rng(seed)
    mb = np.asarray(m.filter(ImageFilter.GaussianBlur(blur)), np.float32) / 255
    noise = np.asarray(Image.fromarray((rng.random((H // 60, W // 60)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    inner = np.asarray(m.filter(ImageFilter.GaussianBlur(blur * 3)), np.float32) / 255
    pool = np.clip(mb - inner, 0, 1) * edge * 2
    k = np.clip(mb * (0.75 + 0.35 * noise) + pool, 0, 1) * opacity
    col = np.array(color, np.float32) / 255
    canvas *= 1 - k[..., None] * (1 - col)


def poly_mask(pts):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def watercolour():
    canvas = np.full((H, W, 3), 1.0, np.float32) * (np.array((252, 247, 236), np.float32) / 255)
    canvas *= (0.97 + 0.03 * P.paper_texture(W, H, 12))[..., None]
    sky = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sky).rectangle((0, 0, W, H * 0.75), fill=255)
    wash(canvas, sky, (190, 205, 235), 0.55, blur=40, seed=1, edge=0.1)
    sunm = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sunm).ellipse((1300, 120, 1520, 340), fill=255)
    wash(canvas, sunm, (250, 190, 140), 0.7, blur=14, seed=2)
    rng = random.Random(5)
    for k, (col, base, amp) in enumerate((((150, 160, 200), 0.55, 0.25), ((110, 125, 170), 0.65, 0.2), ((90, 120, 110), 0.78, 0.12))):
        pts = [(0, H)]
        for x in range(0, W + 80, 80):
            pts.append((x, H * (base - amp * abs(math.sin(x / (260 + k * 90) + k)) - rng.uniform(0, 0.03))))
        pts.append((W, H))
        wash(canvas, poly_mask(pts), col, 0.55, blur=6, seed=10 + k)
    t = fit(TEMPLE, 500)
    tm = Image.new("L", (W, H), 0)
    tm.paste(mask_of(t), (int(W * 0.66 - t.width / 2), int(H * 0.82 - t.height)))
    wash(canvas, tm, (215, 160, 80), 0.7, blur=3, seed=20)
    dm_ = fit(DEER, 260)
    dm = Image.new("L", (W, H), 0)
    dm.paste(mask_of(dm_), (int(W * 0.3 - dm_.width / 2), int(H * 0.88 - dm_.height)))
    wash(canvas, dm, (205, 140, 80), 0.7, blur=3, seed=21)
    img = Image.fromarray((canvas * 255).clip(0, 255).astype(np.uint8)).convert("RGBA")
    for m in (tm, dm):  # ink lines
        tex = Image.fromarray(np.asarray(img.convert("RGB")).copy())
        edges = ImageChops.subtract(grow(m, 4), m).filter(ImageFilter.GaussianBlur(1.0))
        img.alpha_composite(solid(edges, (40, 30, 30)))
        del tex
    d = ImageDraw.Draw(img)
    for k in range(5):  # a few loose brush strokes of grass
        x = 120 + k * 60
        d.line((x, H - 60, x + 30, H - 190), fill=(60, 90, 60, 160), width=5)
    title = label("पशुपतिनाथ", 120, (60, 30, 30))
    img.alpha_composite(title, (140, 90))
    return img


# ---------------------------------------------------------------- run

def main():
    frames = [
        ("1-paper-cut.jpg", "Paper-cut (current)", lambda: from_video(9, "1-paper-cut.jpg")),
        ("2-silhouette.jpg", "Shadow silhouettes", silhouette),
        ("3-pattachitra.jpg", "Pattachitra-inspired", pattachitra),
        ("4-madhubani.jpg", "Madhubani-inspired", madhubani),
        ("5-warli.jpg", "Warli-inspired", warli),
        ("6-watercolour.jpg", "Watercolour and ink", watercolour),
        ("7-map-and-text.jpg", "Kinetic text and maps", lambda: from_video(171, "7-map-and-text.jpg")),
    ]
    tiles = []
    for name, title, fn in frames:
        r = fn()
        path = os.path.join(OUT, name)
        if isinstance(r, Image.Image):
            r.convert("RGB").save(path, quality=88)
        tiles.append((Image.open(path).convert("RGB").resize((640, 360)), title))
        print(path)
    sheet = Image.new("RGB", (640 * 4, 410 * 2), (30, 24, 22))
    from PIL import ImageFont
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    for k, (im, title) in enumerate(tiles):
        x, y = (k % 4) * 640, (k // 4) * 410
        sheet.paste(im, (x, y))
        ImageDraw.Draw(sheet).text((x + 14, y + 366), f"{k + 1}. {title}", font=f, fill=(250, 235, 200))
    sheet.save(os.path.join(OUT, "all-styles.jpg"), quality=88)


if __name__ == "__main__":
    main()

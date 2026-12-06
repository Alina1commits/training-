#!/usr/bin/env python3
"""Photo thumbnail / cover (1080x1920): a real temple photo with a brush-stroke title banner,
location pin, Om and a yellow swoosh, in the style the user asked for.

usage: thumbnail.py PHOTO OUT.png "Line one" "Line two" [--hi "हिंदी पंक्ति"] [--y 380]

Fonts (free, SIL OFL, in fonts/): Kaushan Script (Latin brush), Kalam Bold (Devanagari + Om).
"""
import argparse
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BRUSH = os.path.join(HERE, 'fonts', 'KaushanScript-Regular.ttf')
DEVA = os.path.join(HERE, 'fonts', 'Kalam-Bold.ttf')
W, H = 1080, 1920


def cover_crop(img):
    img = img.convert('RGB')
    s = max(W / img.width, H / img.height)
    img = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    x, y = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x, y, x + W, y + H))


def punch(img):
    img = ImageEnhance.Color(img).enhance(1.25)
    img = ImageEnhance.Contrast(img).enhance(1.08)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.45 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.55) / (H * 0.7)) ** 2, 0, 1)
    return Image.fromarray(np.uint8(np.asarray(img, np.float32) * v[..., None]))


def fit_font(path, text, max_w, start):
    size = start
    while size > 40:
        f = ImageFont.truetype(path, size)
        if f.getbbox(text)[2] - f.getbbox(text)[0] <= max_w:
            return f
        size -= 4
    return ImageFont.truetype(path, size)


def brush_banner(y0, y1, seed=3):
    """Dark brush stroke with ragged ends and a red under-glow."""
    r = np.random.default_rng(seed)
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    n = 22
    for k in range(n):
        yc = y0 + (y1 - y0) * (k + 0.5) / n
        th = (y1 - y0) / n * 1.9
        xl = r.uniform(-40, 90) if k % 5 else r.uniform(40, 160)
        xr = W - r.uniform(-40, 90) if k % 4 else W - r.uniform(40, 170)
        d.rounded_rectangle((xl, yc - th / 2, xr, yc + th / 2), radius=th / 2, fill=int(r.uniform(205, 245)))
    for _ in range(40):  # dry-brush streaks at the ends
        yc = r.uniform(y0, y1)
        side = r.integers(0, 2)
        x0 = r.uniform(-20, 60) if side == 0 else r.uniform(W - 220, W - 120)
        d.line((x0, yc, x0 + r.uniform(80, 200), yc + r.uniform(-6, 6)), fill=int(r.uniform(120, 220)), width=int(r.uniform(3, 9)))
    m = m.filter(ImageFilter.GaussianBlur(1.2))
    red = m.filter(ImageFilter.GaussianBlur(28))
    return m, red


def outlined(canvas, xy, text, font, fill, stroke, sw, glow=None):
    if glow:
        g = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).text(xy, text, font=font, fill=glow, anchor='mm', stroke_width=sw + 10, stroke_fill=glow)
        canvas.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
    sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 6, xy[1] + 8), text, font=font, fill=(0, 0, 0, 170), anchor='mm', stroke_width=sw, stroke_fill=(0, 0, 0, 170))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(canvas).text(xy, text, font=font, fill=fill, anchor='mm', stroke_width=sw, stroke_fill=stroke)


def pin(canvas, cx, cy, s=1.0):
    g = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.ellipse((cx - 85 * s, cy + 70 * s, cx + 85 * s, cy + 112 * s), outline=(255, 214, 40, 255), width=int(9 * s))
    canvas.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
    canvas.alpha_composite(g)
    p = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    r = 62 * s
    top = cy - 70 * s
    d.ellipse((cx - r, top - r, cx + r, top + r), fill=(226, 30, 36, 255), outline=(255, 255, 255, 255), width=int(6 * s))
    d.polygon([(cx - r * 0.86, top + r * 0.5), (cx + r * 0.86, top + r * 0.5), (cx, cy + 90 * s)], fill=(226, 30, 36, 255))
    d.line([(cx - r * 0.86, top + r * 0.5), (cx, cy + 90 * s), (cx + r * 0.86, top + r * 0.5)], fill=(255, 255, 255, 255), width=int(6 * s))
    d.ellipse((cx - r * 0.42, top - r * 0.42, cx + r * 0.42, top + r * 0.42), fill=(255, 255, 255, 255))
    sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 150), (0, 0), p.split()[3])
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (6, 10))
    canvas.alpha_composite(p)


def sparks(canvas, cx, cy):
    d = ImageDraw.Draw(canvas)
    for ang, ln in ((-120, 70), (-100, 80), (-80, 70), (-60, 60)):
        a = math.radians(ang)
        x0, y0 = cx + 90 * math.cos(a), cy + 90 * math.sin(a)
        d.line((x0, y0, x0 + ln * math.cos(a), y0 + ln * math.sin(a)), fill=(255, 255, 255, 240), width=9)


def swoosh_om(canvas, y):
    g = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    pts = [(x, y - 26 * math.sin(math.pi * (x - 200) / 720)) for x in range(200, 921, 10)]
    for k, w in enumerate((14, 9, 5)):
        d.line([(x, yy + k * 5) for x, yy in pts], fill=(255, 215, 40, 255 - 50 * k), width=w, joint='curve')
    f = ImageFont.truetype(DEVA, 120)
    d.line((300, y + 95, 470, y + 95), fill=(255, 205, 40, 230), width=5)
    d.line((610, y + 95, 780, y + 95), fill=(255, 205, 40, 230), width=5)
    canvas.alpha_composite(g.filter(ImageFilter.GaussianBlur(8)))
    canvas.alpha_composite(g)
    outlined(canvas, (540, y + 90), 'ॐ', f, (255, 206, 40, 255), (110, 40, 0, 255), 4, glow=(255, 150, 0, 170))


def make(photo, out, l1, l2, hi=None, y=380):
    bg = punch(cover_crop(Image.open(photo))).convert('RGBA')
    m, red = brush_banner(y - 175, y + 175)
    bg.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 200), Image.new('L', (W, H), 20), Image.new('L', (W, H), 20),
                                           red.point(lambda v: int(v * 0.9))]))
    bg.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 18), Image.new('L', (W, H), 8), Image.new('L', (W, H), 8), m]))
    sparks(bg, 560, y - 120)
    f1 = fit_font(BRUSH, l1, 760, 150)
    f2 = fit_font(BRUSH, l2, 900, 160)
    outlined(bg, (620, y - 70), l1, f1, (255, 255, 255, 255), (20, 10, 10, 255), 7)
    outlined(bg, (540, y + 85), l2, f2, (255, 228, 40, 255), (60, 15, 0, 255), 8, glow=(255, 120, 0, 150))
    pin(bg, 115, y - 90)
    swoosh_om(bg, y + 220)
    if hi:
        fh = fit_font(DEVA, hi, 900, 84)
        g = Image.new('RGBA', bg.size, (0, 0, 0, 0))
        tw = fh.getbbox(hi)[2] + 80
        ImageDraw.Draw(g).rounded_rectangle((540 - tw / 2, 1640, 540 + tw / 2, 1780), radius=26, fill=(150, 20, 15, 235))
        bg.alpha_composite(g)
        outlined(bg, (540, 1712), hi, fh, (255, 240, 210, 255), (60, 10, 0, 255), 3)
    bg.convert('RGB').save(out, quality=95)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('photo')
    ap.add_argument('out')
    ap.add_argument('line1')
    ap.add_argument('line2')
    ap.add_argument('--hi')
    ap.add_argument('--y', type=int, default=380)
    a = ap.parse_args()
    make(a.photo, a.out, a.line1, a.line2, a.hi, a.y)

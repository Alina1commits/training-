"""Bright, glowing finish for every reel (free, PIL + numpy only).

finish(img_rgb, t, particles=('sparks',), flares=[(x, y, k), ...]) -> RGB image
  - warm, saturated grade (saffron / gold / deep red / turquoise; no muddy tones)
  - bloom (soft glow) around bright parts: diyas, faces, shikhara, gold
  - drifting particles: diya sparks, marigold petals, incense smoke
  - light flares / colour bursts at key moments
Call it in frame() BEFORE drawing the captions.
"""
import functools
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920


def grade(arr, sat=1.05, contrast=1.04, warmth=0.04, lift=0, exposure=0.9):
    lum = arr @ np.array([0.299, 0.587, 0.114], np.float32)
    arr = lum[..., None] + (arr - lum[..., None]) * sat
    arr = (arr - 128) * contrast + 128 + lift
    arr = arr * exposure
    arr[..., 0] *= 1 + warmth
    arr[..., 1] *= 1 + warmth * 0.35
    arr[..., 2] *= 1 - warmth * 0.5
    return arr


def bloom(arr, thresh=200, strength=0.32):
    small = Image.fromarray(np.uint8(np.clip(arr, 0, 255))).resize((W // 4, H // 4), Image.BILINEAR)
    s = np.asarray(small, np.float32)
    lum = s.max(axis=2, keepdims=True)
    m = np.clip((lum - thresh) / (255 - thresh), 0, 1) ** 1.5
    br = Image.fromarray(np.uint8(s * m))
    b1 = np.asarray(br.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR), np.float32)
    b2 = np.asarray(br.filter(ImageFilter.GaussianBlur(11)).resize((W, H), Image.BILINEAR), np.float32)
    b = b1 * 0.6 + b2 * 0.9
    return 255 - (255 - arr) * (255 - np.clip(b * strength, 0, 255)) / 255   # screen blend


@functools.lru_cache(None)
def _flare_sprite(size=900):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) - size / 2
    r = np.sqrt(xx ** 2 + yy ** 2) / (size / 2)
    ang = np.arctan2(yy, xx)
    core = np.exp(-(r / 0.12) ** 2) * 1.0 + np.exp(-(r / 0.35) ** 2) * 0.45
    rays = (np.abs(np.cos(ang * 6)) ** 40) * np.exp(-r / 0.45) * 0.55 + (np.abs(np.cos(ang * 6 + 0.26)) ** 60) * np.exp(-r / 0.3) * 0.35
    k = np.clip(core + rays, 0, 1.5)
    col = np.array([255, 214, 140], np.float32)
    return k[..., None] * col


def add_flare(arr, x, y, k):
    if k <= 0.01:
        return arr
    sp = _flare_sprite()
    n = sp.shape[0]
    x0, y0 = int(x - n / 2), int(y - n / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + n), min(H, y0 + n)
    if xa >= xb or ya >= yb:
        return arr
    arr[ya:yb, xa:xb] += sp[ya - y0:yb - y0, xa - x0:xb - x0] * k * 0.75
    return arr


def burst(arr, k, col=(255, 190, 90)):
    """whole-frame warm flash (colour burst) for a key moment"""
    if k > 0.01:
        arr += np.array(col, np.float32) * 0.25 * k
    return arr


def particles(img, t, kinds=('sparks',), seed=0):
    d = ImageDraw.Draw(img, 'RGBA')
    r = np.random.default_rng(seed)
    if 'sparks' in kinds:      # diya sparks rising, flickering
        for k in range(46):
            x0, sp, ph, sz = r.uniform(0, W), r.uniform(60, 140), r.uniform(0, 1), r.uniform(3, 7)
            u = (t * sp / H + ph) % 1.0
            x = x0 + 30 * math.sin(t * 1.3 + k)
            y = H * 1.02 - u * H * 1.1
            fl = 0.55 + 0.45 * math.sin(t * 9 + k * 1.7)
            d.ellipse((x - sz, y - sz, x + sz, y + sz), fill=(255, 214, 110, int(230 * fl)))
    if 'petals' in kinds:      # marigold / rose petals falling
        for k in range(22):
            x0, sp, ph = r.uniform(0, W), r.uniform(80, 150), r.uniform(0, 1)
            u = (t * sp / H + ph) % 1.0
            x = x0 + 60 * math.sin(t * 1.6 + k * 2)
            y = -40 + u * (H + 80)
            a = t * 2 + k
            col = ((255, 150, 30), (240, 90, 30), (200, 30, 50))[k % 3]
            dx, dy = 16 * math.cos(a), 9 * math.sin(a)
            d.polygon([(x - dx, y - dy), (x + dy, y - dx * 0.5), (x + dx, y + dy), (x - dy, y + dx * 0.5)], fill=col + (235,))
    if 'smoke' in kinds:       # incense smoke: soft pale wisps
        sm = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sm)
        for k in range(10):
            ph = r.uniform(0, 1)
            u = (t * 0.06 + ph) % 1.0
            x = r.uniform(100, W - 100) + 80 * math.sin(t * 0.7 + k)
            y = H * 0.95 - u * H * 0.8
            rr = 60 + 140 * u
            ds.ellipse((x - rr, y - rr * 0.6, x + rr, y + rr * 0.6), fill=(255, 240, 225, int(60 * (1 - u))))
        img.alpha_composite(sm.filter(ImageFilter.GaussianBlur(18)))
    return img


def soft_highlights(arr, knee=205, ceil=246):
    """roll bright values off smoothly so saturated colours never clip to glare"""
    over = np.clip(arr - knee, 0, None)
    span = ceil - knee
    return np.where(arr > knee, knee + span * (1 - np.exp(-over / span)), arr)


def finish(img, t, kinds=('sparks',), flares=(), burst_k=0.0, seed=0, vivid=False):
    """img: RGBA or RGB frame. Returns RGBA, ready for captions.
    vivid=True: the 2D-cartoon standard look: richer saturation (1.2) with a soft highlight roll-off, easy on the eyes."""
    im = img.convert('RGBA')
    if kinds:
        im = particles(im, t, kinds, seed)
    arr = np.asarray(im.convert('RGB'), np.float32)
    arr = grade(arr, sat=1.2, contrast=1.02, exposure=0.93) if vivid else grade(arr)
    for x, y, k in flares:
        arr = add_flare(arr, x, y, k)
    arr = burst(arr, burst_k)
    arr = bloom(arr, strength=0.28) if vivid else bloom(arr)
    if vivid:
        arr = soft_highlights(arr)
    return Image.fromarray(np.uint8(np.clip(arr, 0, 255)), 'RGB').convert('RGBA')

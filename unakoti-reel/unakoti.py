#!/usr/bin/env python3
"""Unakoti — paper-cut reel (1080x1920), episode 2 of the sacred-places series.

usage: unakoti.py frames OUT.mp4 | still OUTDIR T... | cover OUT.png
"""
import functools
import math
import os
import subprocess
import sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'muktinath-reel'))

import numpy as np
from PIL import Image, ImageDraw

import render as mk  # series toolkit: captions, pops, flames, wipes
import timeline as TL
from paper import (FONT_SANS, FONT_SERIF, H, W, Layer, add_shadow, chip, circle_pts, clamp, ease, ease_back, ease_out,
                   hexc, lerp, make_layer, mountain_items, paper_text, paste, rect, rot_pts, rough, sky_bands,
                   text_mask)

FPS = 15
DUR = TL.DUR
B = TL.scene_bounds()
CAPS = [tuple(c) for c in TL.captions()]
TR = 0.4
pop = mk.pop


def cap_t(sub):
    """Start time of the caption containing `sub`."""
    return next(c[0] for c in CAPS if sub in c[2])


def line_t(part, i):
    return TL.line(part, i)['start']


@functools.lru_cache(None)
def caption_layer(i):
    tilt = [-1.2, 0.8, -0.5, 1.1, -0.9, 0.4][i % 6]
    return chip(CAPS[i][2], size=60, seed=300 + i, tilt=tilt, max_w=860, padx=38, pady=20)


def draw_caption(canvas, t):
    for i, (s, e, _) in enumerate(CAPS):
        if s <= t < e:
            a = t - s
            caption_layer(i).draw_center(canvas, W / 2, 1390 + (1 - ease_out(a / 0.2)) * 30,
                                         scale=lerp(0.82, 1.0, ease_back(a / 0.2)))


# ------------------------------------------------------------------ shapes
def canopy_pts(w, base, amp, seed, bump=(70, 150)):
    r = np.random.default_rng(seed)
    pts = []
    x = -100
    while x < w + 100:
        bw = r.uniform(*bump)
        bh = amp * r.uniform(0.45, 1.0)
        for k in range(10):
            u = k / 9
            pts.append((x + bw * u, base - bh * math.sin(math.pi * u) ** 0.6 + r.normal(0, 1.5)))
        x += bw * 0.8
    return pts


def canopy_layer(w, h, base, amp, color, seed, bump=(70, 150), shade=None):
    pts = canopy_pts(w, base, amp, seed, bump)
    items = [{'color': color, 'shapes': [('poly', pts + [(w + 100, h + 100), (-100, h + 100)])]}]
    if shade:
        r = np.random.default_rng(seed + 5)
        blobs = []
        for _ in range(int(w / 90)):
            x = r.uniform(0, w)
            y = base + r.uniform(30, h * 0.5)
            s_ = r.uniform(30, 70)
            blobs.append(('ellipse', (x - s_, y - s_ * 0.7, x + s_, y + s_ * 0.7)))
        items.append({'color': shade, 'shapes': blobs, 'shadow': (2, 4, 4, 0.25)})
    return make_layer(w, h, items, seed=seed)


def fern_shapes(x0, y0, L, ang, curl, n=14):
    pts, leaves = [], []
    a, x, y = ang, x0, y0
    seg = L / n
    for k in range(n):
        nx, ny = x + seg * math.cos(a), y + seg * math.sin(a)
        pts.append((x, y))
        lw = (1 - k / n) * L * 0.24 + 8
        for s in (-1, 1):
            pa = a + s * math.radians(62)
            leaves.append(('poly', [(x, y), (x + lw * math.cos(pa), y + lw * math.sin(pa)), (nx, ny)]))
        x, y = nx, ny
        a += curl
    pts.append((x, y))
    return [('line', pts, 5)] + leaves


def ferns_layer(w, h, seed, color='#1d4433', n=7, base=None, sway=0.0):
    r = np.random.default_rng(seed)
    base = h if base is None else base
    shapes = []
    for k in range(n):
        x = r.uniform(-40, w + 40)
        L = r.uniform(220, 380)
        side = 1 if x < w / 2 else -1
        ang = -math.pi / 2 + side * r.uniform(0.2, 0.7) + sway * math.sin(k)
        shapes += fern_shapes(x, base + 20, L, ang, side * r.uniform(0.04, 0.09))
    return make_layer(w, h, [{'color': color, 'shapes': shapes}], seed=seed, shadow=(5, 8, 6, 0.4))


def face_items(w, h, stone='#8d8a7c', dark='#55524a', light='#a9a596', moss='#5f7a45', crown=True, eyes='closed',
               seed=0):
    cx = w / 2
    it = []
    top = 0.36 * h if crown else 0.08 * h
    if crown:
        tiers = []
        for k in range(4):
            y0 = k * top / 4
            ww = w * (0.28 + 0.07 * k)
            tiers.append(('poly', rough([(cx - ww * 0.8, y0), (cx + ww * 0.8, y0), (cx + ww, y0 + top / 4 + 4), (cx - ww, y0 + top / 4 + 4)],
                                        step=20, amp=1.5, seed=seed + k)))
        it.append({'color': stone, 'shapes': tiers})
        it.append({'color': light, 'shapes': [('poly', rect(cx - w * (0.3 + 0.07 * k), (k + 1) * top / 4 - 6, cx + w * (0.3 + 0.07 * k), (k + 1) * top / 4 + 2))
                                              for k in range(4)], 'shadow': (2, 3, 2, 0.3)})
    fy0, fy1 = top - 0.02 * h, 0.97 * h
    it.append({'color': stone, 'shapes': [('ellipse', (cx - 0.37 * w, fy0 - 0.02 * h, cx + 0.37 * w, fy1)),
                                          ('ellipse', (cx - 0.47 * w, fy0 + 0.16 * h, cx - 0.30 * w, fy0 + 0.42 * h)),
                                          ('ellipse', (cx + 0.30 * w, fy0 + 0.16 * h, cx + 0.47 * w, fy0 + 0.42 * h))]})
    fh = fy1 - fy0
    ey = fy0 + 0.33 * fh
    shapes = []
    for s in (-1, 1):
        ex = cx + s * 0.15 * w
        shapes.append(('poly', [(ex - 0.09 * w, ey - 0.075 * fh), (ex, ey - 0.105 * fh), (ex + 0.09 * w, ey - 0.075 * fh),
                                (ex + 0.09 * w, ey - 0.06 * fh), (ex, ey - 0.085 * fh), (ex - 0.09 * w, ey - 0.06 * fh)]))
        if eyes == 'closed':
            shapes.append(('poly', [(ex - 0.08 * w, ey), (ex, ey + 0.03 * fh), (ex + 0.08 * w, ey), (ex, ey + 0.012 * fh)]))
        else:
            shapes.append(('ellipse', (ex - 0.075 * w, ey - 0.025 * fh, ex + 0.075 * w, ey + 0.03 * fh)))
    shapes.append(('poly', [(cx - 0.012 * w, ey - 0.02 * fh), (cx + 0.05 * w, ey + 0.24 * fh), (cx - 0.05 * w, ey + 0.24 * fh)]))
    shapes.append(('ellipse', (cx - 0.12 * w, ey + 0.34 * fh, cx + 0.12 * w, ey + 0.41 * fh)))
    for s in (-1, 1):
        shapes.append(('ellipse', (cx + s * 0.385 * w - 0.05 * w, fy0 + 0.44 * fh, cx + s * 0.385 * w + 0.05 * w, fy0 + 0.56 * fh)))
    it.append({'color': dark, 'shapes': shapes, 'shadow': None})
    it.append({'color': light, 'shapes': [('poly', [(cx - 0.02 * w, ey - 0.02 * fh), (cx + 0.03 * w, ey + 0.2 * fh), (cx, ey + 0.2 * fh)]),
                                          ('poly', [(cx - 0.11 * w, ey + 0.335 * fh), (cx + 0.11 * w, ey + 0.335 * fh), (cx, ey + 0.36 * fh)])],
               'shadow': None})
    if crown:
        it.append({'color': '#d9a43b', 'alpha': 0.0, 'shapes': [('ellipse', (cx - 10, 0.33 * h, cx + 10, 0.36 * h))], 'shadow': None})
    r = np.random.default_rng(seed + 50)
    blobs = [('ellipse', (x - s_, y - s_ * 0.6, x + s_, y + s_ * 0.6)) for x, y, s_ in
             [(r.uniform(0.15, 0.85) * w, r.uniform(0.0, 0.3) * h, r.uniform(0.04, 0.09) * w) for _ in range(5)]]
    it.append({'color': moss, 'shapes': blobs, 'shadow': (2, 3, 2, 0.3)})
    return it


def face_layer(w, h, seed=0, **kw):
    return make_layer(w, h, face_items(w, h, seed=seed, **kw), seed=seed, ss=2, shadow=(6, 9, 7, 0.5))


def figure_shapes(x, y, s=1.0, lying=0.0):
    """A god in a robe with a halo. (x,y)=feet. lying: 0 standing -> 1 lying down."""
    ang = -lying * math.pi / 2
    body = [(x - 26 * s, y), (x + 26 * s, y), (x + 16 * s, y - 92 * s), (x - 16 * s, y - 92 * s)]
    head = circle_pts(x, y - 112 * s, 20 * s, 24)
    halo = circle_pts(x, y - 112 * s, 34 * s, 28)
    halo_in = circle_pts(x, y - 112 * s, 27 * s, 28)
    ox, oy = x, y
    if lying:
        oy = y - 8 * s * lying
    rot = lambda p: rot_pts(p, ox, oy, ang)
    return rot(body), rot(head), rot(halo), rot(halo_in)


def figures_layer(positions, s, colors, lying=0.0, glow=True):
    """positions: list of (x,y); colors: list of (robe, skin) per figure. Drawn into a full-frame layer."""
    groups = {}
    halos = []
    for (x, y), (robe, skin) in zip(positions, colors):
        body, head, halo, halo_in = figure_shapes(x, y, s, lying)
        groups.setdefault(robe, []).append(('poly', body))
        groups.setdefault(skin, []).append(('poly', head))
        if glow:
            halos.append(('poly', halo))
            halos.append(('poly', halo_in, 0))
    items = []
    if halos:
        items.append({'color': '#f7d77a', 'shapes': halos, 'shadow': None, 'alpha': 0.85})
    for c, sh in groups.items():
        items.append({'color': c, 'shapes': sh})
    return make_layer(W, H, items, pad=0, ss=1, seed=17, shadow=(4, 6, 4, 0.4))


def trishul_shapes(cx, base, s=1.0):
    sh = [('poly', rect(cx - 7 * s, base - 420 * s, cx + 7 * s, base))]
    sh.append(('poly', [(cx - 14 * s, base - 420 * s), (cx, base - 520 * s), (cx + 14 * s, base - 420 * s)]))
    for sd in (-1, 1):
        sh.append(('poly', [(cx, base - 400 * s), (cx + sd * 70 * s, base - 410 * s), (cx + sd * 78 * s, base - 490 * s),
                            (cx + sd * 64 * s, base - 470 * s), (cx + sd * 56 * s, base - 425 * s), (cx, base - 418 * s)]))
    return sh


def damru_shapes(cx, cy, s=1.0):
    return [('poly', [(cx - 26 * s, cy - 30 * s), (cx + 26 * s, cy - 30 * s), (cx + 4 * s, cy), (cx + 26 * s, cy + 30 * s),
                      (cx - 26 * s, cy + 30 * s), (cx - 4 * s, cy)])]


def trishul_layer(s=1.0):
    w, h = 220 * s, 560 * s
    cx, base = w / 2, h - 10
    return make_layer(w, h, [{'color': '#e2b04a', 'shapes': trishul_shapes(cx, base, s)},
                             {'color': '#8c2f1b', 'shapes': damru_shapes(cx, base - 340 * s, s * 0.9), 'shadow': (2, 3, 2, 0.3)},
                             {'color': '#f2efe6', 'shapes': [('poly', rect(cx - 9 * s, base - 300 * s, cx + 9 * s, base - 286 * s))], 'shadow': None}],
                      seed=19, ss=2)


def glow_arr(cx, cy, r, col):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r ** 2))[..., None] * np.array(col, np.float32)


def add_glow(c, g, k):
    arr = np.asarray(c, np.float32)[..., :3] + g * k
    return Image.fromarray(np.uint8(np.clip(arr, 0, 255)), 'RGB').convert('RGBA')


def fireflies(c, t, n=28, seed=0, ymin=600, ymax=1700, col=(250, 236, 140)):
    r = np.random.default_rng(seed)
    d = ImageDraw.Draw(c)
    for k in range(n):
        x0, y0 = r.uniform(30, W - 30), r.uniform(ymin, ymax)
        ph = r.uniform(0, 6)
        x = x0 + 30 * math.sin(t * 0.7 + ph)
        y = y0 + 20 * math.sin(t * 1.1 + ph * 2)
        a = 0.5 + 0.5 * math.sin(t * 3 + ph * 3)
        rr = 3 + 3 * a
        d.ellipse((x - rr * 2.4, y - rr * 2.4, x + rr * 2.4, y + rr * 2.4), fill=col + (int(50 * a),))
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (int(255 * a),))


def stars_layer(seed=1, n=60, ymax=900):
    r = np.random.default_rng(seed)
    st = []
    for _ in range(n):
        x, y, s_ = r.uniform(20, W - 20), r.uniform(30, ymax), r.uniform(3, 8)
        st.append(('poly', [(x, y - s_ * 2), (x + s_ * 0.45, y - s_ * 0.45), (x + s_ * 2, y), (x + s_ * 0.45, y + s_ * 0.45),
                            (x, y + s_ * 2), (x - s_ * 0.45, y + s_ * 0.45), (x - s_ * 2, y), (x - s_ * 0.45, y - s_ * 0.45)]))
    return make_layer(W, ymax + 40, [{'color': '#f6ecc8', 'shapes': st, 'shadow': None}], pad=0, ss=2, seed=seed)


def moon_layer(r=110):
    return make_layer(2 * r, 2 * r, [{'color': '#f4ecc9', 'shapes': [('ellipse', (0, 0, 2 * r, 2 * r))], 'shadow': None},
                                     {'color': '#e5dbb2', 'shapes': [('ellipse', (r * 0.3, r * 0.5, r * 0.7, r * 0.8)),
                                                                     ('ellipse', (r * 1.1, r * 1.1, r * 1.45, r * 1.4))], 'shadow': None}],
                      pad=10, seed=21)


def waterfall(c, x, y0, y1, t, wdt=46):
    tex = A['stream']
    sh = int((t * 700) % 1200)
    strm = tex.crop((0, 1200 - sh, 40, 1200 - sh + int(y1 - y0))).resize((wdt, int(y1 - y0)))
    paste(c, strm, x - wdt / 2, y0)


# ------------------------------------------------------------------ assets
A = {}
NIGHT = ['#0e1230', '#161d44', '#1f2a58', '#2b3a6a', '#3a4a78']
DAWN = ['#e98d50', '#f0a868', '#f5c486', '#f9dca8', '#fbeccb']
DAY = ['#a9cdbf', '#bcd8c8', '#cfe3d4', '#e0ecdc', '#edf2e4']
BANDS = [380, 720, 980, 1180]


def build_assets():
    if A:
        return
    mk.build_assets()
    A['stream'] = mk.A['stream']
    A['sky_night'] = sky_bands(NIGHT, BANDS, seed=31)
    A['sky_dawn'] = sky_bands(DAWN, BANDS, seed=31)
    A['sky_day'] = sky_bands(DAY, BANDS, seed=32)
    A['sky_dusk'] = sky_bands(['#2a2550', '#4b3466', '#7a4570', '#c0607a', '#ef8a5d'], BANDS, seed=33)
    A['stars'] = stars_layer()
    A['moon'] = moon_layer()
    # jungle layers (day colours) and night versions
    A['j_far'] = canopy_layer(W + 200, 1500, 700, 120, '#9fbfa6', 41, (120, 220))
    A['j_mid'] = canopy_layer(W + 200, 1400, 600, 160, '#5c8f5f', 42, (90, 180), shade='#4f8254')
    A['j_near'] = canopy_layer(W + 200, 1100, 400, 170, '#3f7550', 43, (80, 160), shade='#356848')
    A['j_fg'] = ferns_layer(W, 700, 44, '#1d4433', n=9)
    A['n_far'] = canopy_layer(W + 200, 1500, 700, 120, '#26305a', 41, (120, 220))
    A['n_mid'] = canopy_layer(W + 200, 1400, 600, 160, '#1c2548', 42, (90, 180))
    A['n_near'] = canopy_layer(W + 200, 1100, 400, 170, '#131a36', 43, (80, 160))
    A['n_fg'] = ferns_layer(W, 700, 44, '#0b1026', n=9)
    A['mist'] = make_layer(W + 400, 260, [{'color': '#eef3ea', 'alpha': 0.55, 'shadow': None, 'grain': False,
                                          'shapes': [('ellipse', (x, 60 + 40 * math.sin(x), x + 420, 200)) for x in range(-100, W + 400, 300)]}],
                           pad=0, ss=1, seed=45)
    rg = np.random.default_rng(46)
    tufts, rocks = [], []
    for _ in range(26):
        x, y = rg.uniform(-20, W + 60), rg.uniform(330, 860)
        s_ = 0.6 + (y - 330) / 530
        tufts.append(('poly', [(x - 30 * s_, y), (x - 18 * s_, y - 50 * s_), (x - 8 * s_, y - 8 * s_), (x, y - 70 * s_), (x + 8 * s_, y - 8 * s_),
                               (x + 20 * s_, y - 46 * s_), (x + 30 * s_, y)]))
    for _ in range(9):
        x, y = rg.uniform(0, W + 60), rg.uniform(360, 860)
        s_ = 0.6 + (y - 330) / 530
        rocks.append(('ellipse', (x - 60 * s_, y - 34 * s_, x + 60 * s_, y + 10 * s_)))
    A['ground_n'] = make_layer(W + 80, 900, [
        {'color': '#1a2140', 'shapes': [('poly', [(x, 60 + 25 * math.sin(x / 140)) for x in range(-40, W + 120, 40)] + [(W + 120, 960), (-40, 960)])]},
        {'color': '#2a3360', 'shapes': rocks, 'shadow': (3, 5, 4, 0.4)},
        {'color': '#243d4a', 'shapes': tufts, 'shadow': (3, 5, 4, 0.4)}], seed=46)
    # faces
    A['face_night'] = face_layer(560, 760, seed=3, stone='#3f4a6a', dark='#1e2440', light='#56628a', moss='#2b3b50')
    A['face_big'] = face_layer(900, 1600, seed=5)
    A['face_small'] = [face_layer(260, 360, seed=10 + k, crown=k % 2 == 0, eyes='open' if k % 3 == 0 else 'closed') for k in range(4)]
    A['token'] = face_layer(64, 84, seed=60, crown=True)
    A['trishul'] = trishul_layer(1.0)
    A['trishul_s'] = trishul_layer(0.6)
    # cliffs (stone)
    A['cliff'] = make_layer(1700, 1100, [
        {'color': '#7d7a6c', 'shapes': [('poly', rough([(0, 120), (300, 60), (700, 90), (1100, 40), (1500, 100), (1700, 70), (1700, 1100), (0, 1100)], step=40, amp=6, seed=47))]},
        {'color': '#6c695d', 'shapes': [('poly', rough([(80, 300), (260, 260), (300, 700), (120, 760)], step=30, amp=4, seed=48)),
                                        ('poly', rough([(1250, 280), (1500, 240), (1560, 640), (1300, 700)], step=30, amp=4, seed=49))], 'shadow': (3, 5, 4, 0.3)},
    ], seed=47)
    A['rockwall'] = make_layer(640, 1200, [
        {'color': '#6e6b60', 'shapes': [('poly', rough([(60, 0), (640, 0), (640, 1200), (0, 1200), (30, 600)], step=40, amp=6, seed=51))]},
    ], seed=51)
    # titles & chips
    A['h1'] = paper_text('एक रात…', 150, '#f6ecd6', outline=('#0e1230', 9))
    A['h2'] = paper_text('करोड़ों देवता', 140, '#f39a3c', outline=('#3b1408', 9))
    A['h3'] = paper_text('पत्थर?', 190, '#f6ecd6', outline=('#3b1408', 11))
    A['t_title'] = paper_text('उनाकोटी', 210, '#f39a3c', outline=('#1d3b2a', 11))
    A['chip_tripura'] = chip('त्रिपुरा, भारत', size=58, bg='#f6ecd6', fg='#1d4433', seed=61, tilt=1.5)
    A['c_crore'] = paper_text('1,00,00,000', 150, '#f6ecd6', path=FONT_SANS, outline=('#1d3b2a', 9))
    A['c_less'] = paper_text('99,99,999', 170, '#f7c35a', path=FONT_SANS, outline=('#3b1408', 10))
    A['stamp_minus'] = chip('-1', size=110, bg='#b3261e', fg='#f6ecd6', seed=62, tilt=-8, padx=26, pady=4)
    A['chip_unakoti'] = chip('उना = कम  |  कोटि = करोड़', size=48, bg='#2b3358', fg='#f6ecd6', seed=63, tilt=-1)
    A['chip_kashi'] = chip('काशी की ओर', size=54, bg='#d9a43b', fg='#2b1a0c', seed=64, tilt=-1.5)
    A['chip_sunrise'] = chip('सूर्योदय से पहले!', size=56, bg='#f6ecd6', fg='#6b1d10', seed=65, tilt=1.5)
    A['chip_curse'] = paper_text('श्राप!', 190, '#f6ecd6', outline=('#4a1a0c', 11))
    A['chip_kallu'] = chip('कल्लू कुम्हार', size=60, bg='#d9a43b', fg='#2b1a0c', seed=66, tilt=-1.5)
    A['stamp_ek'] = chip('एक कम!', size=96, bg='#b3261e', fg='#f6ecd6', seed=67, tilt=-7, padx=28, pady=6)
    A['chip_bhairav'] = chip('उनाकोटीश्वर काल भैरव', size=58, bg='#f6ecd6', fg='#6b1d10', seed=68, tilt=-1)
    A['chip_30'] = chip('लगभग 30 फ़ुट', size=64, bg='#d9a43b', fg='#2b1a0c', seed=69, tilt=2)
    A['chip_century'] = chip('7वीं – 9वीं सदी', size=58, bg='#2b3358', fg='#f6ecd6', seed=70, tilt=-1.5)
    A['chip_story'] = chip('जहाँ हर चट्टान एक कहानी है', size=54, bg='#f6ecd6', fg='#6b1d10', seed=71, tilt=1)
    A['z'] = paper_text('z', 60, '#f6ecd6', path='/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf', shadow=(2, 3, 2, 0.3))
    A['Z'] = paper_text('Z', 84, '#f6ecd6', path='/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf', shadow=(2, 3, 2, 0.3))
    # CTA
    A['s11_bg'] = mk.A['s10_bg']
    A['q1'] = paper_text('क्या आपने', 96, '#6b1d10', path=FONT_SANS, shadow=(3, 4, 3, 0.3))
    A['q2'] = paper_text('उनाकोटी का नाम सुना था?', 80, '#e8892b', outline=('#6b1d10', 7))
    A['c_label'] = mk.A['c_label']
    A['bubble'] = mk.A['bubble']
    A['c_har'] = paper_text('हर हर महादेव', 112, '#b3261e', path=FONT_SERIF, shadow=(3, 4, 3, 0.3))
    A['next'] = chip('अगली कड़ी: एक और अनसुना धाम', size=48, bg='#d9a43b', fg='#2b1a0c', seed=72, tilt=1)
    A['follow'] = mk.A['follow']
    A['face_cta'] = face_layer(300, 420, seed=80)
    # glows
    A['g_moon'] = glow_arr(800, 360, 260, (90, 100, 150))
    A['g_tri'] = glow_arr(540, 980, 230, (255, 190, 90))
    A['g_sun'] = glow_arr(540, 1080, 420, (255, 170, 80))
    # procession / camp layout
    r = np.random.default_rng(90)
    A['fig_cols'] = [(['#e8892b', '#c0392b', '#d9a43b', '#2f63a8', '#2e8b57', '#8c2f1b'][k % 6], '#c4865a') for k in range(16)]
    A['camp_pos'] = [(x, 1250 + (k % 2) * 40) for k, x in enumerate([110, 220, 330, 430, 650, 750, 850, 960])]


def new_canvas():
    return Image.new('RGBA', (W, H), (0, 0, 0, 255))


def sky(c, which, t=0.0):
    A['sky_' + which].draw(c, 0, 0)


def night_bg(c, t, p=0.0, moon_y=360):
    A['sky_night'].draw(c, 0, 0)
    A['stars'].draw(c, 0, 0)
    A['moon'].draw_center(c, 800, moon_y)


# ------------------------------------------------------------------ scenes
def s0(t, D):  # cold-open hook
    c = new_canvas()
    night_bg(c, t)
    c = add_glow(c, A['g_moon'], 0.9)
    A['n_far'].draw(c, -100, 520)
    sc = lerp(0.95, 1.08, t / D)
    A['face_night'].draw_center(c, 540, 1080, scale=sc)
    A['n_near'].draw(c, -100, 1300)
    A['n_fg'].draw(c, 0, 1300)
    fireflies(c, t, seed=1)
    A['h1'].draw_center(c, 540, 260, scale=1 + 0.02 * math.sin(t * 4))
    a = t - cap_t('करोड़ों')
    pop(A['h2'], c, 540, 430, a, dur=0.3)
    pop(A['h3'], c, 540, 600, a - 0.9, dur=0.3)
    return c


def s1(t, D):  # jungle reveal + title
    c = new_canvas()
    p = ease(t / D)
    A['sky_day'].draw(c, 0, 0)
    A['j_far'].draw(c, -100 + 20 * p, 380 + 60 * p)
    A['mist'].draw(c, -200 + (t * 30) % 300, 900 + 60 * p)
    A['j_mid'].draw(c, -100 - 20 * p, 700 + 160 * p)
    A['face_small'][0].draw_center(c, 760, 1180 + 200 * p, scale=0.8)
    A['j_near'].draw(c, -100 + 30 * p, 1100 + 300 * p)
    A['j_fg'].draw(c, 0, 1300 + 400 * p)
    a = line_t('main', 1) - B[1]
    pop(A['t_title'], c, 540, 330, t - a, dur=0.35)
    pop(A['chip_tripura'], c, 540, 520, t - a - 0.4)
    return c


def s2(t, D):  # one crore minus one
    c = new_canvas()
    A['j_bg2'].draw(c, 0, 0)
    cols, rows = 10, 8
    gap_k = 57
    total = cols * rows
    shown = int(total * ease_out(t / 2.3))
    for k in range(min(shown, total)):
        if k == gap_k:
            continue
        x = 100 + (k % cols) * 98
        y = 700 + (k // cols) * 92
        A['token'].draw_center(c, x, y)
    if shown > gap_k:
        x = 100 + (gap_k % cols) * 98
        y = 700 + (gap_k // cols) * 92
        d = ImageDraw.Draw(c)
        if int(t * 4) % 2 == 0:
            d.rounded_rectangle((x - 34, y - 44, x + 34, y + 44), radius=8, outline=(247, 195, 90, 255), width=5)
    a = cap_t('एक कम।') - B[2]
    if t < a:
        A['c_crore'].draw_center(c, 540, 330, scale=lerp(0.7, 1, ease_back(t / 0.25)))
    else:
        pop(A['c_less'], c, 540, 330, t - a, dur=0.25)
        pop(A['stamp_minus'], c, 860, 200, t - a + 0.05, dur=0.2)
    pop(A['chip_unakoti'], c, 540, 500, t - 0.4)
    return c


def s3(t, D):  # night procession towards Kashi
    c = new_canvas()
    night_bg(c, t)
    c = add_glow(c, A['g_moon'], 0.9)
    A['n_far'].draw(c, -100 - 10 * t, 560)
    A['n_mid'].draw(c, -100 - 20 * t, 820)
    A['ground_n'].draw(c, -40, 1180)
    lead = 260 + t * 120
    pos, cols = [], []
    for k in range(12):
        x = lead - 140 - k * 120
        bob = abs(math.sin(t * 6 + k)) * 8
        pos.append((x, 1270 - bob - (k % 2) * 16))
        cols.append(A['fig_cols'][k])
    figures_layer(pos, 1.1, cols).draw(c, 0, 0)
    A['trishul'].draw_center(c, lead, 1270 - 280)
    A['n_fg'].draw(c, 0, 1420)
    fireflies(c, t, n=16, seed=3, ymin=900, ymax=1500)
    pop(A['chip_kashi'], c, 540, 360, t - 2.4)
    return c


def s4(t, D):  # rest for the night
    c = new_canvas()
    night_bg(c, t, moon_y=360 + 60 * t / D)
    c = add_glow(c, A['g_moon'], 0.8)
    A['n_far'].draw(c, -140, 560)
    A['n_mid'].draw(c, -200, 820)
    A['ground_n'].draw(c, -40, 1180)
    c = add_glow(c, A['g_tri'], 0.35 + 0.05 * math.sin(t * 5))
    lie = ease((t - 3.6) / 0.8)
    figures_layer(A['camp_pos'], 1.05, A['fig_cols'][:8], lying=lie).draw(c, 0, 0)
    A['trishul'].draw_center(c, 540, 1240 - 280)
    if lie > 0.9:
        for k, (x, y) in enumerate(A['camp_pos'][::3]):
            zz = (t * 0.8 + k * 0.3) % 1.0
            A['z'].draw_center(c, x + 30 + 30 * zz, y - 90 - 120 * zz, alpha=1 - zz)
    A['n_fg'].draw(c, 0, 1460)
    pop(A['chip_sunrise'], c, 540, 360, t - (cap_t('सूर्योदय') - B[4]))
    return c


def s5(t, D):  # dawn: no one wakes
    c = new_canvas()
    k = ease(t / 1.6)
    c.alpha_composite(Image.blend(A['sky_night'].img, A['sky_dawn'].img, k))
    sun_y = lerp(1250, 980, ease(t / D))
    c = add_glow(c, A['g_sun'], 0.5 * k)
    mk.A['s1_sun'].draw_center(c, 540, sun_y)
    A['j_far'].draw(c, -140, 560)
    A['ground_n'].draw(c, -40, 1180)
    figures_layer(A['camp_pos'], 1.05, A['fig_cols'][:8], lying=1.0).draw(c, 0, 0)
    c = add_glow(c, A['g_tri'], 0.4 + 0.2 * math.sin(t * 6))
    A['trishul'].draw_center(c, 540, 1240 - 280)
    for j, (x, y) in enumerate(A['camp_pos'][::3]):
        zz = (t * 0.8 + j * 0.3) % 1.0
        A['Z'].draw_center(c, x + 30 + 30 * zz, y - 90 - 140 * zz, alpha=1 - zz)
    return c


def s6(t, D):  # the curse: gods become stone
    c = new_canvas()
    A['sky_dawn'].draw(c, 0, 0)
    mk.A['s1_sun'].draw_center(c, 540, 980)
    A['j_far'].draw(c, -140, 560)
    A['ground_n'].draw(c, -40, 1180)
    turn_t = cap_t('और सभी देवता') - B[6]
    cols = []
    for k, (x, y) in enumerate(A['camp_pos']):
        d = abs(x - 540) / 540
        tk = ease((t - turn_t - d * 1.0) / 0.25)
        cols.append(('#7d7a6c', '#8d8a7c') if tk >= 1 else (('#f2efe6', '#f2efe6') if tk > 0 else A['fig_cols'][k]))
    figures_layer(A['camp_pos'], 1.05, cols, lying=1.0, glow=False).draw(c, 0, 0)
    flash = max(0.0, 1 - (t - 0.2) / 0.6) if t > 0.2 else 0.0
    c = add_glow(c, A['g_tri'], 0.6 + 1.2 * flash)
    A['trishul'].draw_center(c, 540, 1240 - 280, scale=1 + 0.05 * flash)
    if flash > 0:
        c.alpha_composite(Image.new('RGBA', (W, H), (255, 250, 230, int(170 * flash))))
    pop(A['chip_curse'], c, 540, 330, t - 0.25, dur=0.25)
    # dust puffs as each god turns
    d = ImageDraw.Draw(c)
    rr = np.random.default_rng(int(t * FPS))
    for k, (x, y) in enumerate(A['camp_pos']):
        dd = abs(x - 540) / 540
        a = t - turn_t - dd * 1.0
        if 0 < a < 0.6:
            for _ in range(6):
                px, py = x + rr.normal(0, 30), y - 30 + rr.normal(0, 18) - a * 60
                rad = 6 + a * 20
                d.ellipse((px - rad, py - rad, px + rad, py + rad), fill=(200, 196, 182, int(160 * (1 - a / 0.6))))
    return c


def carver_layer(t, hammering=True):
    a = math.sin(t * 2 * math.pi * 2.2) if hammering else -0.6
    items = []
    x, y = 140, 540
    sh = (x, y - 330)
    upper = rot_pts([(sh[0] - 12, sh[1]), (sh[0] + 12, sh[1]), (sh[0] + 10, sh[1] + 140), (sh[0] - 10, sh[1] + 140)], sh[0], sh[1], math.radians(-110 + 45 * a))
    hand = upper[2]
    hammer = rot_pts([(hand[0] - 6, hand[1] - 70), (hand[0] + 6, hand[1] - 70), (hand[0] + 6, hand[1]), (hand[0] - 6, hand[1])], hand[0], hand[1], math.radians(-110 + 45 * a))
    head = rot_pts([(hand[0] - 24, hand[1] - 92), (hand[0] + 24, hand[1] - 92), (hand[0] + 24, hand[1] - 66), (hand[0] - 24, hand[1] - 66)], hand[0], hand[1], math.radians(-110 + 45 * a))
    items.append({'color': '#d8cfbd', 'shapes': [('poly', rect(x - 45, y - 170, x - 8, y)), ('poly', rect(x + 8, y - 170, x + 45, y))]})
    items.append({'color': '#3f6b8c', 'shapes': [('poly', [(x - 55, y - 340), (x + 50, y - 340), (x + 62, y - 150), (x - 62, y - 150)])]})
    items.append({'color': '#6b4428', 'shapes': [('poly', hammer)], 'grain': False})
    items.append({'color': '#555555', 'shapes': [('poly', head)]})
    items.append({'color': '#3f6b8c', 'shapes': [('poly', upper)]})
    items.append({'color': '#b9805a', 'shapes': [('ellipse', (x - 36, y - 440, x + 40, y - 350)), ('ellipse', (hand[0] - 13, hand[1] - 13, hand[0] + 13, hand[1] + 13))]})
    items.append({'color': '#f2efe6', 'shapes': [('poly', [(x - 40, y - 410), (x - 30, y - 446), (x + 12, y - 452), (x + 42, y - 418), (x - 4, y - 424)])], 'shadow': (2, 3, 2, 0.3)})
    # chisel in other hand
    items.append({'color': '#b9805a', 'shapes': [('ellipse', (x + 112, y - 262, x + 138, y - 236))]})
    items.append({'color': '#3f6b8c', 'shapes': [('poly', [(x + 30, y - 320), (x + 52, y - 312), (x + 132, y - 252), (x + 120, y - 236)])]})
    items.append({'color': '#888888', 'shapes': [('poly', [(x + 130, y - 254), (x + 190, y - 276), (x + 194, y - 266), (x + 134, y - 240)])], 'grain': False})
    return make_layer(300, 560, items, pad=30, ss=2, seed=88, shadow=(5, 7, 4, 0.45))


FACE_SLOTS = [(640, 760, 0.55), (860, 700, 0.5), (760, 1010, 0.6), (950, 990, 0.45), (640, 1230, 0.45), (900, 1250, 0.55),
              (1010, 820, 0.4), (700, 560, 0.4)]


def s7(t, D):  # Kallu Kumhar carves through the night
    c = new_canvas()
    dawn_t = cap_t('पर सुबह होते') - B[7]
    k = ease((t - dawn_t) / 1.4)
    c.alpha_composite(Image.blend(A['sky_night'].img, A['sky_dawn'].img, k))
    if k < 1:
        st = A['stars'].img.copy()
        st.putalpha(st.getchannel('A').point(lambda v: int(v * (1 - k))))
        c.alpha_composite(st)
    A['moon'].draw_center(c, lerp(900, 180, clamp(t / dawn_t)), 300 + 200 * (t / D))
    A['n_far'].draw(c, -100, 600)
    A['rockwall'].draw(c, 480, 420)
    n = int(len(FACE_SLOTS) * clamp((t - 1.0) / (dawn_t - 1.2)))
    for j in range(n):
        x, y, s = FACE_SLOTS[j]
        A['face_small'][j % 4].draw_center(c, x, y, scale=s * ease_back(clamp((t - 1.0 - j * (dawn_t - 1.2) / len(FACE_SLOTS)) / 0.3)))
    A['ground_n'].draw(c, -40, 1250)
    carver_layer(t, hammering=t < dawn_t).draw(c, 250, 1270 - 560)
    if t < dawn_t and int(t * FPS) % 2 == 0:
        d = ImageDraw.Draw(c)
        rr = np.random.default_rng(int(t * FPS))
        for _ in range(8):
            px, py = 500 + rr.normal(0, 14), 1000 + rr.normal(0, 14)
            d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(255, 220, 140, 255))
    pop(A['chip_kallu'], c, 540, 540, t - (cap_t('कल्लू') - B[7]))
    ct = cap_t('एक ही रात') - B[7]
    if t > ct:
        frac = ease_out(clamp((t - ct) / (dawn_t - ct)))
        num = int(9999999 * frac)
        s_ = f'{num:,}'
        if num >= 1000:
            head, tail = str(num)[:-3], str(num)[-3:]
            groups = []
            while len(head) > 2:
                groups.insert(0, head[-2:])
                head = head[:-2]
            if head:
                groups.insert(0, head)
            s_ = ','.join(groups + [tail])
        paper_text(s_, 150, '#f6ecd6', path=FONT_SANS, outline=('#1d3b2a', 9)).draw_center(c, 540, 320)
    pop(A['stamp_ek'], c, 820, 200, t - (cap_t('बस एक मूर्ति') - B[7]), dur=0.2)
    return c


def s8(t, D):  # faces in the jungle today
    c = new_canvas()
    A['sky_day'].draw(c, 0, 0)
    pan = 500 * ease(t / D)
    A['j_far'].draw(c, -100 - pan * 0.1, 300)
    A['cliff'].draw(c, -pan, 420)
    for j, (x, y, s) in enumerate([(260, 760, 1.0), (620, 700, 1.3), (980, 820, 0.9), (1300, 760, 1.2), (1560, 880, 0.8)]):
        A['face_small'][j % 4].draw_center(c, x - pan, y + 120, scale=s)
    waterfall(c, 120 - pan * 0.6, 430, 1300, t)
    A['j_near'].draw(c, -100 - pan * 0.4, 1150)
    A['j_fg'].draw(c, 0, 1360)
    return c


def s9(t, D):  # the giant Kal Bhairava face
    c = new_canvas()
    A['sky_day'].draw(c, 0, 0)
    A['j_far'].draw(c, -100, 300)
    p = ease(t / 4.5)
    sc = lerp(1.25, 0.82, p)
    fy = lerp(1100, 860, p)
    A['face_big'].draw_center(c, 540, fy, scale=sc)
    base = fy + 800 * sc + 20
    # tiny person for scale
    pl = mk.pilgrim_layer(0.0, bob=False)
    ps = 0.33 * sc
    img = pl.img.resize((int(pl.img.width * ps), int(pl.img.height * ps)))
    paste(c, img, 920 - img.width / 2, base - img.height + 8)
    A['j_near'].draw(c, -100, base - 60)
    a30 = cap_t('लगभग तीस') - B[9]
    if t > a30:
        e = ease_out((t - a30) / 0.6)
        top = fy - 800 * sc
        d = ImageDraw.Draw(c)
        y1 = lerp(base, top, e)
        d.line([(1020, base), (1020, y1)], fill=(247, 195, 90, 255), width=8)
        for yy in (base, y1):
            d.line([(995, yy), (1045, yy)], fill=(247, 195, 90, 255), width=8)
        pop(A['chip_30'], c, 880, (base + top) / 2, t - a30 - 0.3)
    pop(A['chip_bhairav'], c, 540, 300, t - (cap_t('उनाकोटीश्वर') - B[9]))
    pop(A['chip_century'], c, 540, 460, t - (cap_t('ये नक्काशियाँ') - B[9]))
    return c


def s10(t, D):  # dusk close
    c = new_canvas()
    A['sky_dusk'].draw(c, 0, 0)
    A['stars'].draw(c, 0, 0)
    A['n_far'].draw(c, -100, 520)
    A['face_night'].draw_center(c, 330, 1060, scale=0.8)
    A['face_small'][1].draw_center(c, 820, 1140, scale=1.0)
    waterfall(c, 600, 820, 1350, t, wdt=34)
    A['n_near'].draw(c, -100, 1320)
    A['n_fg'].draw(c, 0, 1380)
    fireflies(c, t, n=30, seed=7)
    a = line_t('main', 13) - B[10]
    pop(A['t_title'], c, 540, 330, t - a, dur=0.35)
    return c


def s11(t, D):  # call to action
    c = new_canvas()
    A['s11_bg'].draw(c, 0, 0)
    pop(A['q1'], c, 540, 440, t - 0.1)
    pop(A['q2'], c, 540, 580, t - 0.3, dur=0.3)
    tb = line_t('cta', 1) - B[11]
    fade = 1 - ease((t - tb + 0.2) / 0.3)
    if fade > 0:
        A['face_cta'].draw_center(c, 540, 960, scale=0.9 + 0.1 * fade, alpha=fade)
    pop(A['bubble'], c, 540, 960, t - tb, dur=0.3)
    pop(A['c_label'], c, 540, 735, t - tb)
    th = line_t('cta', 2) - B[11]
    if t > th:
        sc = 1 + 0.04 * math.sin((t - th) * 6) * math.exp(-(t - th) * 0.8)
        pop(A['c_har'], c, 540, 945, t - th, dur=0.3, scale=sc)
    tf = line_t('cta', 3) - B[11]
    pop(A['next'], c, 540, 1185, t - tf)
    if t > tf:
        pop(A['follow'], c, 540, 1585, t - tf, dur=0.3, scale=1 + 0.05 * max(0.0, math.sin((t - tf) * 5)))
    return c


SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11]
assert len(SCENES) == len(B) - 1, (len(SCENES), B)


def scene_frame(k, t):
    return SCENES[k](max(0.0, t - B[k]), B[k + 1] - B[k])


def frame(t):
    k = max(i for i in range(len(SCENES)) if B[i] <= t)
    nb = B[k + 1] if k + 1 < len(SCENES) else None
    if nb is not None and t >= nb - TR / 2:
        kp, kn = k, k + 1
    elif k > 0 and t < B[k] + TR / 2:
        kp, kn = k - 1, k
    else:
        img = scene_frame(k, t)
        draw_caption(img, t)
        return img.convert('RGB')
    b = B[kn]
    p = ease_out((t - (b - TR / 2)) / TR)
    a = np.asarray(scene_frame(kp, t).convert('RGB'), np.float32)
    bi = np.asarray(scene_frame(kn, t).convert('RGB'), np.float32)
    edge = (H + 80) * (1 - p) - 40 + mk.tear_edge(kn + 20)
    yy = np.arange(H)[:, None]
    m = yy >= edge[None, :]
    out = np.where(m[..., None], bi, a)
    fib = (yy >= edge[None, :] - 7) & ~m
    out[fib] = (251, 246, 234)
    sh = np.clip((edge[None, :] - 7 - yy) / 40, 0, 1)
    out *= np.where(yy < edge[None, :] - 7, 1 - 0.35 * (1 - sh), 1)[..., None]
    img = Image.fromarray(np.uint8(np.clip(out, 0, 255)), 'RGB').convert('RGBA')
    draw_caption(img, t)
    return img.convert('RGB')


def render_index(i):
    return frame(i / FPS).tobytes()


def build_extra():
    A['j_bg2'] = make_layer(W, H, [
        {'color': '#1d4433', 'shapes': [('poly', rect(0, 0, W, H))], 'shadow': None},
        {'color': '#24523d', 'shapes': [('poly', [(540, 960), (540 + 1600 * math.cos(a), 960 + 1600 * math.sin(a)),
                                                  (540 + 1600 * math.cos(a + 0.13), 960 + 1600 * math.sin(a + 0.13))])
                                        for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)], 'shadow': None},
    ], pad=0, ss=1, seed=95)


def main():
    build_assets()
    build_extra()
    if sys.argv[1] == 'still':
        for ts in sys.argv[3:]:
            frame(float(ts)).save(os.path.join(sys.argv[2], f'f_{float(ts):05.2f}.png'))
        return
    if sys.argv[1] == 'cover':
        mk.NO_POPS = True
        c = s10(2.0, 8.0)
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        for y in range(0, 700):
            dr.line([(0, y), (W, y)], fill=(10, 8, 20, int(160 * (1 - y / 700))))
        c.alpha_composite(ov)
        A['t_title'].draw_center(c, 540, 300)
        chip('UNAKOTI • TRIPURA', size=54, bg='#2b3358', fg='#f6ecd6', path='/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf',
             seed=130, tilt=-1.5).draw_center(c, 540, 480)
        chip('करोड़ों देवता बन गए पत्थर?', size=64, bg='#b3261e', fg='#f6ecd6', seed=131, tilt=2).draw_center(c, 540, 1560)
        c.convert('RGB').save(sys.argv[2])
        return
    out = sys.argv[2]
    n = int(round(DUR * FPS))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-vf', 'fps=30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for j, b in enumerate(pool.imap(render_index, range(n), chunksize=4)):
            ff.stdin.write(b)
            if j % 60 == 0:
                print(f'frame {j}/{n}', file=sys.stderr, flush=True)
    ff.stdin.close()
    ff.wait()


if __name__ == '__main__':
    main()

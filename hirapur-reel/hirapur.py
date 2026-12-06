#!/usr/bin/env python3
"""Chausath Yogini, Hirapur — paper-cut reel (1080x1920), episode 7 of the sacred-places series.

usage: hirapur.py frames OUT.mp4 | still OUTDIR T... | cover OUT.png
"""
import functools
import math
import os
import subprocess
import sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, '..', 'muktinath-reel'))
sys.path.insert(2, os.path.join(HERE, '..', 'unakoti-reel'))
sys.path.insert(3, os.path.join(HERE, '..', 'lepakshi-reel'))

import numpy as np
from PIL import Image, ImageDraw

import hp_timeline as TL
import render as mk
import unakoti as uk
import lepakshi as lp
from paper import (FONT_SANS, FONT_SERIF, H, W, Layer, chip, circle_pts, clamp, ease, ease_back, ease_out, lerp,
                   make_layer, paper_text, paste, rect, rot_pts, rough, sky_bands)

FPS = 15
DUR = TL.DUR
B = TL.scene_bounds()
CAPS = [tuple(c) for c in TL.captions()]
TR = 0.4
pop = mk.pop
LATIN = '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
from paper import mountain_items, cloud_shapes


def cap_t(sub):
    return next(c[0] for c in CAPS if sub in c[2])


def line_t(part, i):
    return TL.line(part, i)['start']


@functools.lru_cache(None)
def caption_layer(i):
    tilt = [-1.2, 0.8, -0.5, 1.1, -0.9, 0.4][i % 6]
    return chip(CAPS[i][2], size=60, seed=400 + i, tilt=tilt, max_w=860, padx=38, pady=20)


def draw_caption(canvas, t):
    for i, (s, e, _) in enumerate(CAPS):
        if s <= t < e:
            a = t - s
            caption_layer(i).draw_center(canvas, W / 2, 1390 + (1 - ease_out(a / 0.2)) * 30,
                                         scale=lerp(0.82, 1.0, ease_back(a / 0.2)))


# ------------------------------------------------------------------ pieces
SAND, SAND_D, SAND_L, INNER, FLOOR, CHLORITE = '#c48d58', '#a8743f', '#dcae7a', '#7d5a3c', '#b08a5e', '#2a2a30'
RCX, RCY, RRX, RRY, RWH = 450, 170, 420, 130, 200   # ring temple: top ellipse + wall height (layer 900x520)


def ell(cx, cy, rx, ry, a0, a1, n=40, dy=0):
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)) + dy) for a in np.linspace(a0, a1, n)]


def yogini_shapes(x, y, s):
    """A small yogini figure, feet at (x, y), height about 70*s."""
    return [('poly', [(x - 11 * s, y), (x + 11 * s, y), (x + 7 * s, y - 42 * s), (x - 7 * s, y - 42 * s)]),
            ('poly', [(x - 16 * s, y - 40 * s), (x + 16 * s, y - 40 * s), (x + 10 * s, y - 50 * s), (x - 10 * s, y - 50 * s)]),
            ('ellipse', (x - 8 * s, y - 66 * s, x + 8 * s, y - 50 * s))]


def ring_items():
    """Circular open-air temple, three-quarter view: back wall with yogini niches, central mandapa, front wall, doorway."""
    cx, cy, rx, ry, wh = RCX, RCY, RRX, RRY, RWH
    it = [{'color': INNER, 'shapes': [('poly', ell(cx, cy, rx, ry, 0, 360, 80))], 'shadow': None},
          {'color': FLOOR, 'shapes': [('ellipse', (cx - 360, cy - 10, cx + 360, cy + 190))], 'shadow': (0, -4, 6, 0.35)}]
    niches, figs = [], []
    for a in np.linspace(198, 342, 11):
        x = cx + (rx - 45) * math.cos(math.radians(a))
        y = cy + (ry - 12) * math.sin(math.radians(a)) + 92
        niches.append(('poly', [(x - 22, y + 4), (x + 22, y + 4), (x + 22, y - 62), (x, y - 80), (x - 22, y - 62)]))
        figs += yogini_shapes(x, y, 0.95)
    it.append({'color': '#5b4029', 'shapes': niches, 'shadow': None})
    it.append({'color': CHLORITE, 'shapes': figs, 'shadow': (1, 2, 1, 0.3)})
    mx, my = cx, cy + 105   # central mandapa
    it.append({'color': SAND_D, 'shapes': [('poly', rect(mx - 75, my - 10, mx + 75, my + 22))]})
    it.append({'color': '#6b4a30', 'shapes': [('poly', rect(mx + dx - 6, my - 70, mx + dx + 6, my - 8)) for dx in (-60, -22, 22, 60)]})
    it.append({'color': SAND, 'shapes': [('poly', rect(mx - 85, my - 88, mx + 85, my - 66)), ('poly', [(mx - 60, my - 88), (mx + 60, my - 88), (mx, my - 120)])]})
    front = ell(cx, cy, rx, ry, 0, 180, 60) + ell(cx, cy, rx, ry, 180, 0, 60, dy=wh)
    it.append({'color': SAND, 'shapes': [('poly', front)], 'shadow': (6, 8, 8, 0.45)})
    it.append({'color': SAND_D, 'shapes': [('line', ell(cx, cy, rx - 2, ry, 8, 172, 50, dy=d), 4) for d in (60, 110, 160)], 'shadow': None, 'grain': False})
    on, of = [], []
    for a in (25, 52, 128, 155):
        x = cx + rx * math.cos(math.radians(a))
        y = cy + ry * math.sin(math.radians(a)) + 150
        on.append(('poly', [(x - 20, y + 4), (x + 20, y + 4), (x + 20, y - 70), (x, y - 86), (x - 20, y - 70)]))
        of += yogini_shapes(x, y, 0.9)
    it.append({'color': '#6e4a2c', 'shapes': on, 'shadow': None})
    it.append({'color': '#3a2c22', 'shapes': of, 'shadow': None})
    it.append({'color': SAND_L, 'shapes': [('line', ell(cx, cy, rx, ry, 0, 360, 90), 12)], 'shadow': None})
    dy0 = cy + ry - 16
    it.append({'color': '#b67c48', 'shapes': [('poly', rect(cx - 62, dy0, cx + 62, cy + ry + wh + 14))], 'shadow': (4, 5, 5, 0.4)})
    it.append({'color': SAND_L, 'shapes': [('poly', rect(cx - 72, dy0 - 10, cx + 72, dy0 + 8))]})
    it.append({'color': '#22150c', 'shapes': [('poly', rect(cx - 22, cy + ry + wh - 120, cx + 22, cy + ry + wh + 14))], 'shadow': None})
    return it


def plan_items():
    """Top-down plan: ring wall, floor, central mandapa, entrance gap. 700x760, centre (350,350)."""
    c, r = 350, 330
    return [{'color': SAND, 'shapes': [('poly', circle_pts(c, c, r, 80)), ('poly', rect(c - 55, c + r - 30, c + 55, c + r + 70))]},
            {'color': FLOOR, 'shapes': [('poly', circle_pts(c, c, r - 52, 80)), ('poly', rect(c - 18, c + r - 60, c + 18, c + r + 70))], 'shadow': None},
            {'color': SAND_D, 'shapes': [('poly', rect(c - 70, c - 70, c + 70, c + 70))], 'shadow': (3, 5, 5, 0.4)},
            {'color': SAND_L, 'shapes': [('poly', rect(c - 50, c - 50, c + 50, c + 50))], 'shadow': None}]


def palm_items(x, ground, h, lean, seed):
    r = np.random.default_rng(seed)
    top = (x + lean, ground - h)
    trunk = [(x + lean * (u ** 1.6), ground - h * u) for u in np.linspace(0, 1, 12)]
    fr = []
    for k in range(8):
        a = math.radians(-180 + k * 26 + r.uniform(-8, 8))
        L = r.uniform(120, 170)
        tip = (top[0] + L * math.cos(a), top[1] + L * math.sin(a) * 0.55 + 40 * abs(math.cos(a)))
        mid = ((top[0] + tip[0]) / 2, (top[1] + tip[1]) / 2 - 22)
        fr.append(('poly', [top, mid, tip, (mid[0], mid[1] + 26)]))
    return [{'color': '#6b4a2e', 'shapes': [('line', trunk, 16)]}, {'color': '#3f7a3a', 'shapes': fr}]


def land_layer():
    """Flat Odisha countryside: tree line, paddy bands, palms. Full-frame, top of land at y=1000."""
    tl = [(x, 1000 - 50 - 30 * math.sin(x / 70) - 18 * math.sin(x / 23)) for x in range(-40, W + 60, 20)] + [(W + 60, 1060), (-40, 1060)]
    bands = []
    for k in range(9):
        y = 1040 + k * 110
        bands.append(('poly', [(-40, y), (W + 40, y + 12), (W + 40, y + 60), (-40, y + 50)]))
    items = [{'color': '#3f6a35', 'shapes': [('poly', tl)], 'shadow': None},
             {'color': '#7fae4a', 'shapes': [('poly', rect(-40, 1020, W + 40, H + 40))], 'shadow': (0, -4, 6, 0.3)},
             {'color': '#94c25a', 'shapes': bands, 'shadow': None}]
    for x, h, lean, s in ((80, 520, 30, 1), (230, 430, -20, 2), (900, 560, -40, 3), (1010, 440, 20, 4)):
        items += palm_items(x, 1100, h, lean, s)
    return make_layer(W, H, items, pad=0, ss=1, seed=90)


def demon_layer(s=1.0):
    """Raktabija: horned dark demon, arms up. Box 300x420 * s, feet at bottom."""
    k = lambda pts: [(x * s, y * s) for x, y in pts]
    return make_layer(300 * s, 420 * s, [
        {'color': '#3a2440', 'shapes': [('poly', k([(90, 420), (120, 250), (70, 160), (230, 160), (180, 250), (210, 420)])),
                                         ('poly', k([(70, 170), (10, 60), (30, 50), (95, 170)])), ('poly', k([(230, 170), (290, 60), (270, 50), (205, 170)]))]},
        {'color': '#4d7a52', 'shapes': [('ellipse', tuple(v * s for v in (100, 60, 200, 170)))]},
        {'color': '#efe3c8', 'shapes': [('poly', k([(108, 90), (80, 20), (122, 74)])), ('poly', k([(192, 90), (220, 20), (178, 74)])),
                                         ('poly', k([(130, 150), (138, 172), (144, 150)])), ('poly', k([(156, 150), (162, 172), (170, 150)]))], 'shadow': None},
        {'color': '#ffd23a', 'shapes': [('ellipse', tuple(v * s for v in (122, 100, 142, 116))), ('ellipse', tuple(v * s for v in (158, 100, 178, 116)))], 'shadow': None, 'grain': False},
        {'color': '#b3261e', 'shapes': [('poly', k([(120, 140), (180, 140), (170, 152), (130, 152)]))], 'shadow': None},
    ], seed=91, ss=2, shadow=(6, 9, 7, 0.45))


def durga_layer():
    """Durga with eight arms, crown and halo. Full-frame, feet at (540, 1250)."""
    x, y, sc = 540, 1250, 3.2
    body, head, _, _ = uk.figure_shapes(x, y, sc)
    hy = y - 112 * sc
    sy = y - 82 * sc
    arms, hands = [], []
    for side in (-1, 1):
        for k, a in enumerate((-35, -5, 25, 55)):
            ang = math.radians(a)
            ex, ey = x + side * (40 + 200 * math.cos(ang)), sy + 200 * math.sin(ang) - 60
            arms.append(('line', [(x + side * 36, sy), (ex, ey)], 20))
            hands.append(('ellipse', (ex - 16, ey - 16, ex + 16, ey + 16)))
    return make_layer(W, H, [
        {'color': '#f6c453', 'shapes': [('poly', circle_pts(x, hy, 150, 48)), ('poly', circle_pts(x, hy, 128, 48), 0)], 'shadow': None},
        {'color': '#d99a6a', 'shapes': arms + hands},
        {'color': '#c0392b', 'shapes': [('poly', body)]},
        {'color': '#d9a43b', 'shapes': [('poly', rect(x - 70, sy - 6, x + 70, sy + 22))], 'shadow': None},
        {'color': '#2a1a10', 'shapes': [('poly', circle_pts(x, hy - 4, 22 * sc + 8, 32))]},
        {'color': '#d99a6a', 'shapes': [('poly', circle_pts(x, hy + 8, 20 * sc, 32))], 'shadow': None},
        {'color': '#b3261e', 'shapes': [('ellipse', (x - 6, hy - 30, x + 6, hy - 14))], 'shadow': None, 'grain': False},
        {'color': '#2a1a10', 'shapes': [('poly', [(x - 30, hy + 6), (x - 10, hy + 6), (x - 20, hy + 12)]), ('poly', [(x + 10, hy + 6), (x + 30, hy + 6), (x + 20, hy + 12)])], 'shadow': None, 'grain': False},
        {'color': '#d9a43b', 'shapes': [('poly', [(x - 60, hy - 50), (x + 60, hy - 50), (x + 42, hy - 110), (x + 18, hy - 85), (x, hy - 140), (x - 18, hy - 85), (x - 42, hy - 110)])]},
    ], pad=0, ss=1, seed=92, shadow=(6, 9, 8, 0.45))


def stars_img(seed=5, n=140, ymax=1000):
    r = np.random.default_rng(seed)
    im = Image.new('RGBA', (W, ymax), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y, rr = r.uniform(0, W), r.uniform(0, ymax), r.uniform(1.5, 4)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 248, 220, int(r.uniform(120, 255))))
    return im


# ------------------------------------------------------------------ assets
A = {}


def build_assets():
    if A:
        return
    lp.build_assets()
    A.update({k: lp.A[k] for k in ('b_like', 'b_share', 'b_follow', 'cta_bg', 'c_label', 'bubble')})
    BANDS = [380, 720, 980, 1180]
    A['sky_day'] = sky_bands(['#3f86c9', '#5f9bd4', '#8fbbe2', '#c3dcee', '#eef0e6'], BANDS, seed=42)
    A['sky_night'] = sky_bands(['#0f1430', '#1c2350', '#2f3570', '#4a4686', '#6e5a92'], BANDS, seed=43)
    A['sky_dusk'] = sky_bands(['#2a2550', '#5b3566', '#9a4a6a', '#d8706a', '#f3a35a'], BANDS, seed=44)
    A['sky_blood'] = sky_bands(['#1f0a0e', '#3e1016', '#6a1a1c', '#9a3424', '#c8622e'], BANDS, seed=45)
    A['sky_gold'] = sky_bands(['#6a2a1a', '#a8442c', '#d8763a', '#f0a84a', '#f8d68a'], BANDS, seed=46)
    A['stars'] = stars_img()
    A['land'] = land_layer()
    A['ground_dark'] = make_layer(W + 80, 800, [{'color': '#3b2218', 'shapes': [('poly', [(x, 40 + 14 * math.sin(x / 60)) for x in range(-40, W + 120, 30)] + [(W + 120, 900), (-40, 900)])]}], seed=93)
    A['ground_warm'] = make_layer(W + 80, 800, [{'color': '#8a4a26', 'shapes': [('poly', [(x, 40 + 14 * math.sin(x / 60)) for x in range(-40, W + 120, 30)] + [(W + 120, 900), (-40, 900)])]}], seed=94)
    A['ring'] = make_layer(900, 520, ring_items(), seed=95, ss=2, shadow=(8, 12, 9, 0.5))
    A['plan'] = make_layer(700, 760, plan_items(), seed=96, ss=2, shadow=(8, 12, 9, 0.5))
    A['g_ring'] = uk.glow_arr(540, 1020, 300, (255, 190, 110))
    A['g_queen'] = uk.glow_arr(540, 900, 300, (255, 190, 110))
    A['g_durga'] = uk.glow_arr(540, 880, 380, (255, 200, 110))
    A['palace'] = make_layer(W, H, [
        {'color': '#3b1c1a', 'shapes': [('poly', rect(0, 0, W, H))], 'shadow': None},
        {'color': '#1a2550', 'shapes': [('poly', [(300, 1000), (300, 560), (540, 330), (780, 560), (780, 1000)])], 'shadow': None},
        {'color': '#7a3a22', 'shapes': [('poly', [(250, 1040), (250, 540), (540, 270), (830, 540), (830, 1040), (790, 1040), (790, 560), (540, 330), (290, 560), (290, 1040)])]},
        {'color': '#6b4428', 'shapes': [('poly', rect(-20, 1240, W + 20, H + 20))], 'shadow': (0, -6, 8, 0.4)}], pad=0, ss=1, seed=97)
    A['queen'] = uk.figures_layer([(540, 1250)], 2.6, [('#b3261e', '#c4865a')], glow=True)
    A['crown'] = make_layer(110, 64, [{'color': '#d9a43b', 'shapes': [('poly', [(0, 64), (0, 10), (27, 38), (55, 0), (83, 38), (110, 10), (110, 64)])]}], seed=98)
    A['demon'] = demon_layer(1.0)
    A['demon_s'] = demon_layer(0.45)
    A['durga'] = durga_layer()
    A['yog'] = [make_layer(80, 150, [{'color': col, 'shapes': [('poly', circle_pts(40, 52, 30, 24)), ('poly', circle_pts(40, 52, 23, 24), 0)], 'shadow': None},
                                      {'color': CHLORITE, 'shapes': yogini_shapes(40, 150, 1.6)}], seed=100 + k, ss=2)
                for k, col in enumerate(('#f6c453', '#f39a3c', '#f6e08a'))]
    A['scholar'] = uk.figures_layer([(0, 0)], 1.0, [('#f2ead8', '#c4865a')], glow=False)
    A['h1'] = paper_text('छत ही नहीं!', 160, '#f6ecd6', outline=('#3b1408', 10))
    A['h2'] = paper_text('64 योगिनियाँ', 130, '#f39a3c', outline=('#3b1408', 9))
    A['t_title'] = paper_text('चौंसठ योगिनी', 150, '#f39a3c', outline=('#3b1408', 10))
    A['t_hira'] = paper_text('हीरापुर', 190, '#f39a3c', outline=('#3b1408', 11))
    A['chip_place'] = chip('हीरापुर, ओडिशा', size=60, bg='#f6ecd6', fg='#6b1d10', seed=71, tilt=1.5)
    A['chip_km'] = chip('भुवनेश्वर से लगभग 20 किमी', size=50, bg='#2b3358', fg='#f6ecd6', seed=72, tilt=-1)
    A['chip_9'] = chip('9वीं सदी', size=64, bg='#2b3358', fg='#f6ecd6', seed=73, tilt=-1.5)
    A['n_queen'] = chip('रानी हीरादेवी', size=50, bg='#f39a3c', fg='#2b1a0c', seed=74, tilt=1)
    A['chip_dyn'] = chip('भौम-कर वंश', size=54, bg='#f6ecd6', fg='#6b1d10', seed=75, tilt=1)
    A['chip_belief'] = chip('माना जाता है', size=44, bg='#d9a43b', fg='#2b1a0c', seed=76, tilt=-1)
    A['chip_round'] = chip('गोल मंदिर — छत नहीं', size=58, bg='#b3261e', fg='#f6ecd6', seed=77, tilt=-1.5)
    A['chip_sky'] = chip('ऊपर खुला आसमान', size=54, bg='#f6ecd6', fg='#2b3358', seed=78, tilt=1)
    A['chip_stone'] = chip('काले पत्थर की योगिनियाँ', size=56, bg='#2a2a30', fg='#f6ecd6', seed=79, tilt=1.5)
    A['chip_rakta'] = chip('रक्तबीज', size=72, bg='#b3261e', fg='#f6ecd6', seed=80, tilt=-2)
    A['chip_drop'] = chip('हर बूँद से नया दैत्य!', size=54, bg='#f6ecd6', fg='#6b1d10', seed=81, tilt=1)
    A['chip_64'] = chip('दुर्गा — 64 योगिनियों के रूप में', size=50, bg='#f6ecd6', fg='#6b1d10', seed=82, tilt=-1)
    A['chip_catch'] = chip('खून ज़मीन तक नहीं पहुँचा!', size=54, bg='#b3261e', fg='#f6ecd6', seed=83, tilt=1.5)
    A['y1953'] = paper_text('1953', 200, '#f6ecd6', path=FONT_SANS, outline=('#3b1408', 11))
    A['chip_kedar'] = chip('केदारनाथ महापात्र', size=56, bg='#2b3358', fg='#f6ecd6', seed=84, tilt=-1.5)
    A['chip_small'] = chip('सबसे छोटे योगिनी मंदिरों में से एक', size=48, bg='#f6ecd6', fg='#6b1d10', seed=85, tilt=1)
    A['chip_25'] = chip('लगभग 25 फ़ुट', size=60, bg='#d9a43b', fg='#2b1a0c', seed=86, tilt=-1)
    A['chip_close'] = chip('जहाँ शक्ति, खुले आसमान के नीचे विराजती है', size=44, bg='#f6ecd6', fg='#6b1d10', seed=87, tilt=1)
    A['q1'] = paper_text('क्या आप', 96, '#6b1d10', path=FONT_SANS, shadow=(3, 4, 3, 0.3))
    A['q2'] = paper_text('हीरापुर गए हैं?', 104, '#e8892b', outline=('#6b1d10', 7))
    A['c_jay'] = paper_text('जय चौंसठ योगिनी माँ', 78, '#b3261e', path=FONT_SERIF, shadow=(3, 4, 3, 0.3))
    A['ring_cta'] = Layer(A['ring'].img.resize((A['ring'].img.width * 55 // 100, A['ring'].img.height * 55 // 100)), A['ring'].pad * 0.55)


def new_canvas():
    return Image.new('RGBA', (W, H), (0, 0, 0, 255))


def ring(c, base, scale=1.0, cx=540, alpha=1.0):
    """Draw the ring temple with the bottom of its front wall at y=base."""
    A['ring'].draw_center(c, cx, base - 260 * scale, scale=scale, alpha=alpha)


def night(c, t):
    A['sky_night'].draw(c, 0, 0)
    paste(c, A['stars'], 0, 0)
    d = ImageDraw.Draw(c)
    d.ellipse((820, 150, 930, 260), fill=(246, 238, 210, 255))


def sun_rays(c, t, cx=540, top=0, bot=1150, k=0.18):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(5):
        w0 = 60 + 30 * i
        sway = 20 * math.sin(t * 0.8 + i)
        x = cx - 260 + i * 130 + sway
        d.polygon([(x - w0 / 3, top), (x + w0 / 3, top), (x + w0, bot), (x - w0, bot)], fill=(255, 240, 190, int(255 * k)))
    c.alpha_composite(ov)


def walker(c, x, y, phase, right, s=0.42):
    pl = mk.pilgrim_layer(phase, bob=True)
    img = pl.img.resize((int(pl.img.width * s), int(pl.img.height * s)))
    if not right:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    paste(c, img, x - img.width / 2, y - img.height + 18 * s)


# ------------------------------------------------------------------ scenes
def s0(t, D):  # hook: a temple without a roof, at night
    c = new_canvas()
    night(c, t)
    A['ground_dark'].draw(c, -40, 1180)
    c = uk.add_glow(c, A['g_ring'], 0.35 + 0.15 * ease(t / D) + 0.05 * math.sin(t * 5))
    ring(c, 1330, scale=lerp(1.08, 1.15, t / D))
    uk.fireflies(c, t, n=14, seed=3, ymin=900, ymax=1300)
    A['h1'].draw_center(c, 540, 340, scale=1 + 0.02 * math.sin(t * 4))
    pop(A['h2'], c, 540, 530, t - cap_t('और अंदर'), dur=0.3)
    return c


def s1(t, D):  # Odisha, Hirapur village
    c = new_canvas()
    p = ease(t / D)
    A['sky_day'].draw(c, 0, 0)
    A['land'].draw(c, 0, 0)
    ring(c, 1250, scale=lerp(0.7, 0.85, p))
    pop(A['chip_place'], c, 540, 300, t - 0.2)
    pop(A['chip_km'], c, 540, 430, t - (cap_t('भुवनेश्वर') - B[1]))
    pop(A['t_title'], c, 540, 600, t - (cap_t('चौंसठ योगिनी मंदिर') - B[1]), dur=0.35, scale=0.9)
    return c


def s2(t, D):  # Queen Hiradevi, 9th century
    c = new_canvas()
    A['palace'].draw(c, 0, 0)
    c = uk.add_glow(c, A['g_queen'], 0.4 + 0.4 * ease((t - 0.5) / 1.0))
    A['queen'].draw(c, 0, 0)
    A['crown'].draw_center(c, 540, 1250 - 112 * 2.6 - 44 * 2.6 + 8)
    pop(A['chip_belief'], c, 540, 260, t - 0.15)
    pop(A['chip_9'], c, 540, 370, t - (cap_t('9वीं सदी') - B[2]))
    pop(A['chip_dyn'], c, 540, 500, t - (cap_t('भौम-कर') - B[2]))
    pop(A['n_queen'], c, 540, 760, t - (cap_t('भौम-कर') - B[2]) - 0.6)
    return c


def s3(t, D):  # round and open to the sky; then the plan with the yoginis
    c = new_canvas()
    tp = cap_t('अंदर की दीवार') - B[3]
    if t < tp:
        A['sky_day'].draw(c, 0, 0)
        A['land'].draw(c, 0, 80)
        sun_rays(c, t, bot=1100, k=0.16 * ease(t / 1.0))
        ring(c, 1300, scale=lerp(1.0, 1.12, ease(t / tp)))
        pop(A['chip_round'], c, 540, 330, t - 0.2)
        pop(A['chip_sky'], c, 540, 470, t - (cap_t('और ऊपर से') - B[3]))
    else:
        u = t - tp
        ImageDraw.Draw(c).rectangle((0, 0, W, H), fill=(138, 74, 38, 255))
        A['ground_warm'].draw(c, -40, 1500)
        A['plan'].draw_center(c, 540, 860, scale=1.15)
        d = ImageDraw.Draw(c)
        n = int(clamp(u / 2.6) * 64)
        for k in range(n):
            a = math.radians(90 + 360 * (k + 0.5) / 64)
            if abs(math.degrees(a) % 360 - 90) < 7:
                continue
            x, y = 540 + 350 * math.cos(a), 860 - 22 + 350 * math.sin(a)
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(42, 42, 48, 255))
            d.ellipse((x - 4, y - 17, x + 4, y - 9), fill=(246, 196, 83, 255))
        pop(A['chip_stone'], c, 540, 300, u - 0.3)
    return c


DROPS = [(200, 1.0), (880, 1.6), (340, 2.2), (740, 2.8), (110, 3.4), (970, 4.0)]


def s4(t, D):  # Raktabija: each drop becomes a demon
    c = new_canvas()
    A['sky_blood'].draw(c, 0, 0)
    A['ground_dark'].draw(c, -40, 1200)
    t0 = cap_t('दैत्य रक्तबीज') - B[4]
    d = ImageDraw.Draw(c)
    for x, dt in DROPS:
        u = t - t0 - dt + 0.8
        if 0 < u < 0.8:
            q = u / 0.8
            px, py = lerp(540, x, q), lerp(820, 1260, q * q) - 160 * math.sin(math.pi * q)
            d.ellipse((px - 12, py - 16, px + 12, py + 16), fill=(200, 24, 24, 255))
        if u >= 0.8:
            pop(A['demon_s'], c, x, 1270 - 95, u - 0.8, dur=0.25)
    A['demon'].draw_center(c, 540, 1260 - 210 + 6 * math.sin(t * 3))
    pop(A['chip_rakta'], c, 540, 330, t - t0)
    pop(A['chip_drop'], c, 540, 470, t - (cap_t('एक नया दैत्य') - B[4]))
    return c


YOG = [(540 + 430 * math.cos(math.radians(a)), 980 + 330 * math.sin(math.radians(a)) + 75) for a in (180, 205, 230, 255, 285, 310, 335, 360)]


def s5(t, D):  # Durga becomes the 64 yoginis; they drink the blood before it falls
    c = new_canvas()
    A['sky_gold'].draw(c, 0, 0)
    A['ground_warm'].draw(c, -40, 1220)
    c = uk.add_glow(c, A['g_durga'], 0.45 + 0.1 * math.sin(t * 4))
    A['durga'].draw(c, 0, 0)
    for k, (x, y) in enumerate(YOG):
        pop(A['yog'][k % 3], c, x, y, t - 0.5 - 0.22 * k, dur=0.25)
    pop(A['chip_64'], c, 540, 260, t - 0.3)
    tc = cap_t('और योगिनियों ने') - B[5]
    if t > tc:
        d = ImageDraw.Draw(c)
        for k in range(6):
            u = (t - tc) * 1.1 - k * 0.35
            if u < 0:
                continue
            u = u % 1.6
            x = 140 + k * 160
            y = 420 + 520 * min(u, 1.0)
            if u < 1.0:
                d.ellipse((x - 11, y - 15, x + 11, y + 15), fill=(200, 24, 24, 255))
            elif u < 1.25:
                r = 30 * (u - 1.0) / 0.25
                d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 220, 120, 255), width=6)
        pop(A['chip_catch'], c, 540, 380, t - tc - 0.6)
    return c


def s6(t, D):  # 1953 rediscovery; then the size
    c = new_canvas()
    ts = cap_t('यह भारत के') - B[6]
    A['sky_day'].draw(c, 0, 0)
    if t < ts:
        A['land'].draw(c, 0, 0)
        ring(c, 1240, scale=0.8, cx=640)
        x = lerp(-60, 300, ease_out(t / max(1.0, ts - 0.8)))
        walker(c, x, 1300, t * 8 if x < 299 else 0, True, 0.5)
        pop(A['y1953'], c, 540, 330, t - 0.2, dur=0.35)
        pop(A['chip_kedar'], c, 540, 500, t - (cap_t('केदारनाथ') - B[6]))
    else:
        u = t - ts
        A['land'].draw(c, 0, 120)
        ring(c, 1280, scale=1.05)
        q = ease_out(u / 0.6)
        y = 1280 - 520 * 1.05 - 40
        d = ImageDraw.Draw(c)
        x0, x1 = 540 - 441 * q, 540 + 441 * q
        d.line((x0, y, x1, y), fill=(255, 255, 255, 255), width=8)
        for xx, sgn in ((x0, 1), (x1, -1)):
            d.polygon([(xx, y), (xx + sgn * 30, y - 18), (xx + sgn * 30, y + 18)], fill=(255, 255, 255, 255))
        pop(A['chip_small'], c, 540, 320, u - 0.1)
        pop(A['chip_25'], c, 540, y, t - (cap_t('25 फ़ुट') - B[6]), dur=0.3)
    return c


def s7(t, D):  # closing: shakti under the open sky
    c = new_canvas()
    night(c, t)
    A['ground_dark'].draw(c, -40, 1180)
    c = uk.add_glow(c, A['g_ring'], 0.55 + 0.1 * math.sin(t * 4))
    ring(c, 1320, scale=1.1)
    uk.fireflies(c, t, n=20, seed=8, ymin=700, ymax=1300)
    pop(A['t_hira'], c, 540, 330, t - 0.1, dur=0.35)
    pop(A['chip_close'], c, 540, 520, t - (cap_t('खुले आसमान') - B[7]))
    return c


def s8(t, D):  # CTA
    c = new_canvas()
    A['cta_bg'].draw(c, 0, 0)
    pop(A['q1'], c, 540, 440, t - 0.1)
    pop(A['q2'], c, 540, 570, t - 0.3, dur=0.3)
    tb = line_t('cta', 1) - B[8]
    fade = 1 - ease((t - tb + 0.2) / 0.3)
    if fade > 0:
        A['ring_cta'].draw_center(c, 540, 960, alpha=fade)
    pop(A['bubble'], c, 540, 960, t - tb, dur=0.3)
    pop(A['c_label'], c, 540, 735, t - tb)
    tj = line_t('cta', 2) - B[8]
    if t > tj:
        sc = 1 + 0.04 * math.sin((t - tj) * 6) * math.exp(-(t - tj) * 0.8)
        pop(A['c_jay'], c, 540, 945, t - tj, dur=0.3, scale=sc)
    for key, sub, x in (('b_like', 'लाइक', 250), ('b_share', 'शेयर कीजिए', 540), ('b_follow', 'फ़ॉलो', 830)):
        ts = cap_t(sub) - B[8]
        if key == 'b_like':
            ts += 1.4
        pulse = 1 + 0.06 * max(0.0, math.sin((t - ts) * 6)) * math.exp(-max(0.0, t - ts) * 0.6)
        pop(A[key], c, x, 1200, t - ts, dur=0.25, scale=pulse)
    return c


def cover_frame():
    c = new_canvas()
    A['sky_dusk'].draw(c, 0, 0)
    paste(c, A['stars'], 0, -300)
    A['ground_dark'].draw(c, -40, 1200)
    c = uk.add_glow(c, A['g_ring'], 0.6)
    ring(c, 1350, scale=1.12)
    A['t_title'].draw_center(c, 540, 300)
    chip('CHAUSATH YOGINI  |  HIRAPUR, ODISHA', size=42, bg='#2b3358', fg='#f6ecd6', path=LATIN, seed=130, tilt=-1.5).draw_center(c, 540, 460)
    chip('छत नहीं, खुला आसमान — 64 योगिनियाँ', size=52, bg='#b3261e', fg='#f6ecd6', seed=131, tilt=2).draw_center(c, 540, 1620)
    return c


SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8]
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
    edge = (H + 80) * (1 - p) - 40 + mk.tear_edge(kn + 70)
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


def main():
    build_assets()
    if sys.argv[1] == 'still':
        for ts in sys.argv[3:]:
            frame(float(ts)).save(os.path.join(sys.argv[2], f'f_{float(ts):05.2f}.png'))
        return
    if sys.argv[1] == 'cover':
        mk.NO_POPS = True
        c = cover_frame()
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

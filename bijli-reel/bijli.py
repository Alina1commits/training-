#!/usr/bin/env python3
"""Bijli Mahadev — paper-cut reel (1080x1920), episode 5 of the sacred-places series.

usage: bijli.py frames OUT.mp4 | still OUTDIR T... | cover OUT.png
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

import bj_timeline as TL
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
STONE, STONE_D, STONE_L = '#55585e', '#3d4045', '#70747b'


def kullu_temple_items():
    """Kath-kuni style temple: stone-and-timber walls, two slate roofs. Box 460x520, base y=520."""
    wood, stone, slate, slate_d = '#8a5a34', '#b9ad98', '#5f6670', '#4a5058'
    items = [
        {'color': '#8d8273', 'shapes': [('poly', rect(10, 470, 450, 520))]},
        {'color': stone, 'shapes': [('poly', rect(60, 260, 400, 474))]},
        {'color': wood, 'shapes': [('poly', rect(60, 300 + 44 * k, 400, 312 + 44 * k)) for k in range(4)], 'shadow': (2, 3, 2, 0.3)},
        {'color': '#3a2416', 'shapes': [('poly', rect(196, 360, 264, 474))], 'shadow': (2, 3, 2, 0.35)},
        {'color': slate, 'shapes': [('poly', [(0, 270), (230, 130), (460, 270), (430, 290), (30, 290)])]},
        {'color': slate_d, 'shapes': [('poly', [(90, 140), (230, 40), (370, 140), (350, 156), (110, 156)])]},
        {'color': wood, 'shapes': [('poly', rect(130, 150, 330, 200))], 'shadow': (2, 3, 2, 0.3)},
        {'color': '#d9a43b', 'shapes': [('ellipse', (218, 12, 242, 44)), ('poly', rect(226, 0, 234, 30))], 'shadow': (2, 3, 2, 0.3)},
        {'color': '#b3261e', 'shapes': [('poly', rect(0, 270, 460, 282))], 'shadow': None},
    ]
    return items


def staff_layer(h=900):
    """The tall wooden staff (dhvaja) with a cloth pennant. Box 140xh, base y=h."""
    return make_layer(140, h, [
        {'color': '#6b4428', 'shapes': [('poly', [(60, h), (80, h), (74, 20), (66, 20)])]},
        {'color': '#b3261e', 'shapes': [('poly', [(74, 24), (140, 50), (74, 80)])], 'shadow': (2, 3, 2, 0.3)},
        {'color': '#d9a43b', 'shapes': [('ellipse', (60, 0, 80, 26))], 'shadow': (2, 3, 2, 0.3)},
    ], seed=21, ss=2)


def peak_layer(color='#5f7d4a', snow=None):
    """The hilltop meadow the temple sits on. Box W+80 x 900, crest at y~120."""
    pts = [(x, 120 + 0.0009 * (x - 560) ** 2 + 8 * math.sin(x / 50)) for x in range(-40, W + 120, 30)]
    return make_layer(W + 80, 900, [{'color': color, 'shapes': [('poly', pts + [(W + 120, 960), (-40, 960)])]}], seed=22)


LING_PTS = [(40, 300), (40, 110)] + [(130 + 90 * math.cos(math.pi - math.pi * k / 16), 110 - 100 * math.sin(math.pi * k / 16)) for k in range(17)] + [(220, 300)]
CUTS = {'l': lambda x, y: x < 128 + 10 * math.sin(y / 18), 't': lambda x, y: y < 150 + 0.2 * (x - 130) + 8 * math.sin(x / 15)}


def ling_piece(name):
    """One of 4 fragments of the lingam (box 260x300): name in 'lt', 'rt', 'lb', 'rb'."""
    m = Image.new('L', (260, 300), 0)
    ImageDraw.Draw(m).polygon(LING_PTS, fill=255)
    a = np.asarray(m).copy()
    yy, xx = np.mgrid[0:300, 0:260]
    left = xx < 128 + 10 * np.sin(yy / 18)
    top = yy < 150 + 0.2 * (xx - 130) + 8 * np.sin(xx / 15)
    sel = (left if name[0] == 'l' else ~left) & (top if name[1] == 't' else ~top)
    a[~sel] = 0
    return make_layer(260, 300, [{'color': STONE, 'shapes': [('mask', Image.fromarray(a), 0, 0)]}], seed=23 + len(name) + ord(name[0]) + ord(name[1]),
                      shadow=(4, 6, 4, 0.45))


def yoni_layer():
    return make_layer(560, 160, [
        {'color': STONE_D, 'shapes': [('ellipse', (40, 20, 520, 150)), ('poly', [(480, 60), (560, 70), (560, 110), (480, 120)])]},
        {'color': STONE_L, 'shapes': [('ellipse', (70, 26, 490, 110))], 'shadow': (2, 3, 2, 0.3)},
    ], seed=24)


def bolt_pts(x0, y0, x1, y1, seed, n=11):
    r = np.random.default_rng(seed)
    pts = []
    for k in range(n + 1):
        u = k / n
        j = 0 if k in (0, n) else r.uniform(-60, 60)
        pts.append((lerp(x0, x1, u) + j, lerp(y0, y1, u)))
    return pts


def draw_bolt(c, x0, y0, x1, y1, seed, strength=1.0):
    """Lightning: glow + white core, and a full-frame flash."""
    if strength <= 0:
        return c
    pts = bolt_pts(x0, y0, x1, y1, seed)
    over = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    a = int(255 * strength)
    d.line(pts, fill=(170, 200, 255, int(90 * strength)), width=46, joint='curve')
    d.line(pts, fill=(210, 230, 255, int(170 * strength)), width=20, joint='curve')
    d.line(pts, fill=(255, 255, 255, a), width=8, joint='curve')
    br = bolt_pts(pts[4][0], pts[4][1], pts[4][0] - 220, pts[4][1] + 260, seed + 1, 6)
    d.line(br, fill=(230, 240, 255, int(180 * strength)), width=5, joint='curve')
    c.alpha_composite(Image.new('RGBA', (W, H), (200, 215, 255, int(110 * strength))))
    c.alpha_composite(over)
    return c


def serpent_layer(t, thick=110):
    """Kulant: a giant python coiled across the valley. Full-frame layer."""
    pts_top, pts_bot = [], []
    for k in range(41):
        u = k / 40
        x = lerp(-120, 1000, u)
        y = 1180 + 110 * math.sin(u * 7 + t * 2.2) - 120 * u
        th = thick * (0.35 + 0.65 * math.sin(math.pi * min(1.0, u * 1.05)) ** 0.4)
        pts_top.append((x, y - th / 2))
        pts_bot.append((x, y + th / 2))
    hx, hy = pts_top[-1][0] + 30, (pts_top[-1][1] + pts_bot[-1][1]) / 2
    head = circle_pts(hx + 30, hy, 90, 24, 60)
    spots = [('ellipse', (x - 18, (yt + yb) / 2 - 12, x + 18, (yt + yb) / 2 + 12)) for (x, yt), (_, yb) in zip(pts_top[2:-2:3], pts_bot[2:-2:3])]
    return make_layer(W, H, [
        {'color': '#2f5a3a', 'shapes': [('poly', pts_top + pts_bot[::-1]), ('poly', head)]},
        {'color': '#5c8a4a', 'shapes': spots, 'shadow': None},
        {'color': '#f2d34b', 'shapes': [('ellipse', (hx + 40, hy - 40, hx + 64, hy - 18))], 'shadow': None},
        {'color': '#b3261e', 'shapes': [('poly', [(hx + 110, hy + 10), (hx + 170, hy), (hx + 150, hy + 14), (hx + 172, hy + 28), (hx + 110, hy + 22)])], 'shadow': None},
    ], pad=0, ss=1, seed=25, shadow=(6, 9, 6, 0.45))


def huts_layer():
    shapes_w, shapes_r, shapes_l = [], [], []
    for k, (x, y) in enumerate([(120, 1500), (300, 1560), (520, 1520), (720, 1580), (900, 1510), (210, 1680), (640, 1700), (860, 1690)]):
        shapes_w.append(('poly', rect(x - 50, y - 50, x + 50, y + 30)))
        shapes_r.append(('poly', [(x - 70, y - 44), (x, y - 100), (x + 70, y - 44)]))
        shapes_l.append(('poly', rect(x - 14, y - 26, x + 14, y)))
    return make_layer(W, H, [{'color': '#b9ad98', 'shapes': shapes_w}, {'color': '#5f6670', 'shapes': shapes_r},
                             {'color': '#f7c35a', 'shapes': shapes_l, 'shadow': None}], pad=0, ss=1, seed=26, shadow=(4, 6, 4, 0.4))


def rain(c, t, alpha=90):
    d = ImageDraw.Draw(c)
    r = np.random.default_rng(int(t * FPS))
    for _ in range(140):
        x, y = r.uniform(-100, W), r.uniform(0, H)
        d.line([(x, y), (x + 14, y + 46)], fill=(190, 205, 230, alpha), width=2)


# ------------------------------------------------------------------ assets
A = {}


def build_assets():
    if A:
        return
    lp.build_assets()
    A.update({k: lp.A[k] for k in ('b_like', 'b_share', 'b_follow', 'cta_bg', 'c_label', 'bubble')})
    BANDS = [380, 720, 980, 1180]
    A['sky_storm'] = sky_bands(['#141a2c', '#1d2540', '#283252', '#344062', '#3e4a6c'], BANDS, seed=41)
    A['sky_day'] = sky_bands(['#5d93c4', '#77a7d2', '#9fc3e2', '#c9ddec', '#e8eef2'], BANDS, seed=42)
    A['sky_dawn'] = sky_bands(['#3b3f78', '#6d5b8f', '#c47a86', '#f0a77a', '#f8d6a0'], BANDS, seed=43)
    A['sky_dusk'] = sky_bands(['#2a2550', '#5b3566', '#9a4a6a', '#d8706a', '#f3a35a'], BANDS, seed=44)
    A['m_far'] = make_layer(W + 120, 1500, mountain_items(W + 120, 1500, 700, 480, '#a9b9d2', 31, '#f6f7f9', 560, shade='#95a6c2'), seed=31)
    A['m_mid'] = make_layer(W + 120, 1500, mountain_items(W + 120, 1500, 820, 380, '#6f8a6a', 32, shade='#5f7a5c'), seed=32)
    A['n_far'] = make_layer(W + 120, 1500, mountain_items(W + 120, 1500, 700, 480, '#3a4466', 31, '#8f97b0', 560, shade='#323b5a'), seed=31)
    A['n_mid'] = make_layer(W + 120, 1500, mountain_items(W + 120, 1500, 820, 380, '#26304a', 32, shade='#202840'), seed=32)
    A['peak'] = peak_layer()
    A['peak_n'] = peak_layer('#1f2a3a')
    A['temple'] = make_layer(460, 520, kullu_temple_items(), seed=27, ss=2, shadow=(7, 10, 7, 0.5))
    A['staff'] = staff_layer()
    A['clouds'] = [make_layer(420, 190, [{'color': col, 'shapes': cloud_shapes(210, 120, 1.3, s)}], seed=s, shadow=(5, 7, 6, 0.3))
                   for s, col in ((5, '#f3ede4'), (6, '#e9e4dc'), (7, '#5a6078'), (8, '#4a5068'))]
    A['river'] = make_layer(W + 80, 500, [
        {'color': '#4d8ec4', 'shapes': [('poly', [(-40, 60), (420, 260), (560, 300), (560, 360), (400, 330), (-40, 160)]),
                                        ('poly', [(W + 40, 40), (680, 250), (560, 300), (560, 360), (720, 320), (W + 40, 150)]),
                                        ('poly', [(530, 300), (590, 300), (640, 500), (480, 500)])]}], seed=28)
    A['flood'] = make_layer(W + 80, 700, [{'color': '#3f7fb8', 'alpha': 0.85, 'shapes': [('poly', [(x, 20 + 10 * math.sin(x / 60)) for x in range(-40, W + 120, 30)] + [(W + 120, 760), (-40, 760)])]}], seed=29)
    A['yoni'] = yoni_layer()
    A['ling'] = {k: ling_piece(k) for k in ('lt', 'rt', 'lb', 'rb')}
    A['butter'] = make_layer(260, 300, [{'color': '#f3e2a2', 'alpha': 0.92, 'shapes': [('poly', LING_PTS)]},
                                        {'color': '#fbf0c4', 'shapes': [('ellipse', (80, 40, 150, 90))], 'shadow': None}], seed=30, shadow=(4, 6, 4, 0.4))
    A['ling_bg'] = make_layer(W, H, [{'color': '#2c2420', 'shapes': [('poly', rect(0, 0, W, H))], 'shadow': None},
                                     {'color': '#3d322b', 'shapes': [('poly', rect(0, 0, W, 1250))], 'shadow': None},
                                     {'color': '#5a4a3e', 'shapes': [('poly', rect(-20, 1250, W + 20, H + 20))], 'shadow': (0, -6, 8, 0.4)}],
                              pad=0, ss=1, seed=33)
    A['g_ling'] = uk.glow_arr(540, 1000, 300, (255, 190, 100))
    A['g_staff'] = uk.glow_arr(760, 500, 240, (200, 215, 255))
    A['priest'] = uk.figures_layer([(830, 1330)], 2.3, [('#e8892b', '#c4865a')], glow=False)
    A['bowl'] = make_layer(160, 70, [{'color': '#a8692e', 'shapes': [('poly', [(0, 10), (160, 10), (130, 70), (30, 70)])]},
                                     {'color': '#f3e2a2', 'shapes': [('ellipse', (20, 0, 140, 26))], 'shadow': None}], seed=34)
    A['huts'] = huts_layer()
    A['trishul'] = uk.A['trishul']
    A['h1'] = paper_text('बिजली!', 220, '#f7e48a', path=FONT_SANS, outline=('#1d2540', 11))
    A['h2'] = paper_text('शिवलिंग टुकड़े-टुकड़े!', 96, '#f6ecd6', outline=('#3b1408', 8))
    A['t_title'] = paper_text('बिजली महादेव', 170, '#f39a3c', outline=('#3b1408', 10))
    A['chip_place'] = chip('कुल्लू, हिमाचल प्रदेश', size=58, bg='#f6ecd6', fg='#6b1d10', seed=51, tilt=1.5)
    A['chip_alt'] = chip('लगभग 2,460 मीटर', size=56, bg='#d9a43b', fg='#2b1a0c', seed=52, tilt=-2)
    A['chip_rivers'] = chip('ब्यास और पार्वती का संगम', size=50, bg='#2f63a8', fg='#f6ecd6', seed=53, tilt=1)
    A['chip_kulant'] = chip('दैत्य कुलांत', size=64, bg='#2f5a3a', fg='#f6ecd6', seed=54, tilt=-1.5)
    A['chip_shiva'] = chip('महादेव', size=70, bg='#f39a3c', fg='#2b1a0c', seed=55, tilt=1.5)
    A['chip_kullu'] = chip('पहाड़ बना — कुल्लू', size=58, bg='#f6ecd6', fg='#6b1d10', seed=56, tilt=-1)
    A['chip_60'] = chip('लगभग 60 फ़ुट', size=64, bg='#d9a43b', fg='#2b1a0c', seed=57, tilt=2)
    A['chip_12'] = chip('लगभग हर 12 साल', size=60, bg='#2b3358', fg='#f6ecd6', seed=58, tilt=-1.5)
    A['chip_lore'] = chip('मान्यता', size=46, bg='#2b3358', fg='#f6ecd6', seed=59, tilt=2)
    A['chip_butter'] = chip('मक्खन + सत्तू', size=62, bg='#f3e2a2', fg='#6b3a10', seed=60, tilt=-1.5)
    A['chip_whole'] = chip('फिर से पहले जैसा!', size=62, bg='#f39a3c', fg='#2b1a0c', seed=61, tilt=1.5)
    A['chip_save'] = chip('घाटी की रक्षा', size=62, bg='#f6ecd6', fg='#6b1d10', seed=62, tilt=-1)
    A['chip_close'] = chip('जहाँ आस्था, बिजली से भी बड़ी है', size=50, bg='#f6ecd6', fg='#6b1d10', seed=63, tilt=1)
    A['q1'] = paper_text('क्या आप', 96, '#6b1d10', path=FONT_SANS, shadow=(3, 4, 3, 0.3))
    A['q2'] = paper_text('बिजली महादेव गए हैं?', 92, '#e8892b', outline=('#6b1d10', 7))
    A['c_jay'] = paper_text('जय बिजली महादेव', 96, '#b3261e', path=FONT_SERIF, shadow=(3, 4, 3, 0.3))


def new_canvas():
    return Image.new('RGBA', (W, H), (0, 0, 0, 255))


def hills(c, night=False, sky=None, drift=0.0):
    A[sky or ('sky_storm' if night else 'sky_day')].draw(c, 0, 0)
    A['n_far' if night else 'm_far'].draw(c, -60 - 30 * drift, 260)
    A['n_mid' if night else 'm_mid'].draw(c, -60 - 60 * drift, 420)


def hilltop(c, night=False, glow=0.0, cx=540, base=1150, scale=1.0, staff=True):
    """Temple + staff on the meadow crest."""
    A['peak_n' if night else 'peak'].draw(c, -40, base - 140)
    if glow > 0:
        c = uk.add_glow(c, A['g_staff'], glow)
    if staff:
        A['staff'].draw_center(c, cx + 250 * scale, base - 450 * scale, scale=scale)
    A['temple'].draw_center(c, cx, base - 250 * scale, scale=scale)
    return c


def shivling(c, cx, cy, spread=0.0, butter=0.0, scale=1.0):
    """Lingam on its yoni; spread 0 = whole, 1 = blown apart."""
    A['yoni'].draw_center(c, cx, cy + 150 * scale, scale=scale)
    offs = {'lt': (-1, -1, -14), 'rt': (1, -1.2, 18), 'lb': (-1.1, 0.2, -8), 'rb': (1.2, 0.3, 10)}
    for k, (dx, dy, rot) in offs.items():
        l = A['ling'][k]
        img = l.img
        if scale != 1.0:
            img = img.resize((int(img.width * scale), int(img.height * scale)), Image.BICUBIC)
        if spread > 0:
            img = img.rotate(rot * spread, resample=Image.BICUBIC)
        paste(c, img, cx - img.width / 2 + dx * 150 * spread * scale, cy - img.height / 2 + dy * 120 * spread * scale)
    if butter > 0:
        A['butter'].draw_center(c, cx, cy, scale=scale, alpha=butter)


# ------------------------------------------------------------------ scenes
def s0(t, D):  # hook: lightning strikes the shivling
    c = new_canvas()
    A['ling_bg'].draw(c, 0, 0)
    strike = 0.9
    hit = t >= strike
    c = uk.add_glow(c, A['g_ling'], 0.4)
    shivling(c, 540, 1010, spread=ease_out((t - strike) / 0.5) if hit else 0.0)
    if strike - 0.05 <= t < strike + 0.35:
        c = draw_bolt(c, 700, -40, 540, 900, seed=int(t * FPS), strength=1 - (t - strike) / 0.4)
    rain(c, t, 60)
    A['h1'].draw_center(c, 540, 260, scale=1 + 0.03 * math.sin(t * 9))
    pop(A['h2'], c, 540, 440, t - cap_t('और शिवलिंग'), dur=0.3)
    return c


def s1(t, D):  # where: Kullu, 2,460 m, view of the confluence
    c = new_canvas()
    p = ease(t / D)
    hills(c, drift=p)
    for k, cl in enumerate(A['clouds'][:2]):
        cl.draw(c, -300 + 260 * k + 80 * t, 520 + 180 * k)
    tr = cap_t('बिजली महादेव का') - B[1]
    if t < tr:
        A['river'].draw(c, -40, 1200)
    c = hilltop(c, scale=lerp(0.7, 0.85, p), base=1220 if t >= tr else 1500 + 300 * (1 - ease_out(t / 0.8)))
    pop(A['chip_place'], c, 540, 300, t - 0.2)
    pop(A['chip_alt'], c, 540, 440, t - (cap_t('2,460') - B[1]))
    if t < tr:
        pop(A['chip_rivers'], c, 540, 580, t - 0.6)
    if t >= tr:
        pop(A['t_title'], c, 540, 600, t - tr, dur=0.35, scale=0.85)
    return c


def s2(t, D):  # Kulant the python; Shiva; the body becomes the mountains
    c = new_canvas()
    tf = cap_t('और ब्यास नदी') - B[2]
    ts = cap_t('तब भगवान शिव') - B[2]
    tm = cap_t('उसका शरीर') - B[2]
    hills(c, night=t < tm, sky='sky_dusk' if t >= tm else None)
    if t < tm:
        A['river'].draw(c, -40, 1100)
        if t > tf:
            A['flood'].draw(c, -40, lerp(1700, 1240, ease((t - tf) / 3.0)))
        alpha = 1.0 if t < ts + 1.0 else 1 - ease((t - ts - 1.0) / 1.2)
        sl = serpent_layer(t if t < ts else ts)
        sl.draw(c, 0, 0, alpha=alpha)
        if t > ts:
            g = ease((t - ts) / 0.4)
            c = uk.add_glow(c, A['g_staff'], 0.9 * g)
            A['trishul'].draw_center(c, 760, lerp(200, 760, ease_out((t - ts) / 0.5)), scale=1.3)
            if t < ts + 0.4:
                c = draw_bolt(c, 760, 900, 760, 1150, seed=7, strength=1 - (t - ts) / 0.4)
            pop(A['chip_shiva'], c, 540, 330, t - ts - 0.1, dur=0.3)
        else:
            pop(A['chip_kulant'], c, 540, 330, t - 0.6)
    else:
        q = ease_out((t - tm) / 0.8)
        A['m_mid'].draw(c, -60, lerp(900, 560, q))
        A['peak'].draw(c, -40, lerp(1600, 1300, q))
        pop(A['chip_kullu'], c, 540, 330, t - (cap_t('इसी से नाम') - B[2]))
    return c


def s3(t, D):  # the 60 ft staff
    c = new_canvas()
    hills(c, sky='sky_day')
    p = ease(t / D)
    A['peak'].draw(c, -40, 1260)
    A['staff'].draw_center(c, 700, 1260 - 450 * 1.25 + 40, scale=1.25)
    A['temple'].draw_center(c, 380, 1260 - 250 * 0.75 + 40, scale=0.75)
    pl = mk.pilgrim_layer(0.0, bob=False)
    img = pl.img.resize((int(pl.img.width * 0.3), int(pl.img.height * 0.3)))
    paste(c, img, 760, 1300 - img.height + 10)
    g = ease_out((t - 0.6) / 0.8)
    if g > 0:
        d = ImageDraw.Draw(c)
        x = 880
        y0, y1 = 1300, 1300 - 1080 * g
        d.line([(x, y0), (x, y1)], fill=(247, 195, 90, 255), width=8)
        d.line([(x - 22, y1), (x + 22, y1)], fill=(247, 195, 90, 255), width=8)
        d.line([(x - 22, y0), (x + 22, y0)], fill=(247, 195, 90, 255), width=8)
    pop(A['chip_60'], c, 540, 330 + 20 * p, t - 1.0)
    return c


def s4(t, D):  # every ~12 years: lightning; the lingam shatters
    c = new_canvas()
    tb = cap_t('यहाँ आसमान से') - B[4] + 0.5
    tsh = cap_t('और शिवलिंग टूटकर') - B[4]
    if t < tsh - 0.2:
        hills(c, night=True)
        for k, cl in enumerate(A['clouds'][2:]):
            cl.draw(c, -200 + 520 * k + 30 * t, 160 + 60 * k)
        c = hilltop(c, night=True, glow=0.8 if tb <= t < tb + 0.5 else 0.0, scale=0.85, base=1250)
        if tb <= t < tb + 0.5:
            c = draw_bolt(c, 640, -40, 540 + 250 * 0.85, 1250 - 450 * 0.85 - 330, seed=int(t * FPS), strength=1 - (t - tb) / 0.55)
        rain(c, t)
        pop(A['chip_12'], c, 540, 330, t - 0.3)
        pop(A['chip_lore'], c, 540, 470, t - 0.5)
    else:
        A['ling_bg'].draw(c, 0, 0)
        c = uk.add_glow(c, A['g_ling'], 0.3)
        sp = ease_out((t - tsh) / 0.5)
        shivling(c, 540, 1010, spread=sp)
        if t < tsh + 0.3:
            c = draw_bolt(c, 600, -40, 540, 880, seed=3, strength=1 - (t - tsh) / 0.35)
    return c


def s5(t, D):  # the priest rejoins it with butter and sattu
    c = new_canvas()
    A['ling_bg'].draw(c, 0, 0)
    tw = cap_t('और शिवलिंग फिर') - B[5]
    c = uk.add_glow(c, A['g_ling'], 0.3 + 0.6 * ease((t - tw) / 0.6))
    sp = 1 - ease((t - 0.6) / max(0.5, tw - 0.8))
    shivling(c, 450, 1010, spread=sp, butter=ease((t - tw + 0.4) / 0.6))
    A['priest'].draw(c, 0, 0)
    A['bowl'].draw_center(c, 760, 1150 + 6 * math.sin(t * 5))
    pop(A['chip_butter'], c, 540, 330, t - (cap_t('मक्खन') - B[5]) - 0.6)
    pop(A['chip_whole'], c, 540, 480, t - tw - 0.4, dur=0.3)
    return c


def s6(t, D):  # Mahadev takes the lightning to protect the valley
    c = new_canvas()
    hills(c, night=True)
    for k, cl in enumerate(A['clouds'][2:]):
        cl.draw(c, -200 + 520 * k + 30 * t, 140 + 60 * k)
    c = hilltop(c, night=True, glow=0.4 + 0.5 * (t % 1.6 < 0.35), scale=0.6, base=900, cx=700)
    A['huts'].draw(c, 0, -60)
    tb = t % 1.6
    if tb < 0.35:
        c = draw_bolt(c, 760, -40, 700 + 250 * 0.6, 900 - 450 * 0.6 - 230, seed=int(t / 1.6), strength=1 - tb / 0.4)
    rain(c, t, 50)
    pop(A['chip_save'], c, 540, 330, t - (cap_t('घाटी को') - B[6]))
    return c


def s7(t, D):  # closing at dawn
    c = new_canvas()
    hills(c, sky='sky_dawn')
    c = hilltop(c, glow=0.5 + 0.15 * math.sin(t * 3), scale=0.95, base=1250)
    pop(A['t_title'], c, 540, 320, t - 0.1, dur=0.35)
    pop(A['chip_close'], c, 540, 500, t - (cap_t('बिजली से भी') - B[7]))
    return c


def s8(t, D):  # CTA
    c = new_canvas()
    A['cta_bg'].draw(c, 0, 0)
    pop(A['q1'], c, 540, 440, t - 0.1)
    pop(A['q2'], c, 540, 570, t - 0.3, dur=0.3)
    tb = line_t('cta', 1) - B[8]
    fade = 1 - ease((t - tb + 0.2) / 0.3)
    if fade > 0 and t > 0.3:
        tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        shivling(tmp, 540, 960, scale=0.8, butter=1.0)
        tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * fade)))
        c.alpha_composite(tmp)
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
    hills(c, night=True)
    for k, cl in enumerate(A['clouds'][2:]):
        cl.draw(c, -200 + 520 * k, 160 + 60 * k)
    c = hilltop(c, night=True, glow=0.9, scale=0.85, base=1250)
    c = draw_bolt(c, 640, -40, 540 + 250 * 0.85, 1250 - 450 * 0.85 - 330, seed=11, strength=0.45)
    A['t_title'].draw_center(c, 540, 300)
    chip('BIJLI MAHADEV  |  KULLU', size=50, bg='#2b3358', fg='#f6ecd6', path=LATIN, seed=130, tilt=-1.5).draw_center(c, 540, 470)
    chip('बिजली गिरती है… शिवलिंग टूट जाता है!', size=56, bg='#b3261e', fg='#f6ecd6', seed=131, tilt=2).draw_center(c, 540, 1560)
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
    edge = (H + 80) * (1 - p) - 40 + mk.tear_edge(kn + 60)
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

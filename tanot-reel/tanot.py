#!/usr/bin/env python3
"""Tanot Mata — paper-cut reel (1080x1920), episode 4 of the sacred-places series.

usage: tanot.py frames OUT.mp4 | still OUTDIR T... | cover OUT.png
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

import tn_timeline as TL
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
SAND, SAND_D, SAND_L = '#d9a15c', '#b97f42', '#ecc287'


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
def temple_items(w=760, h=720):
    """Tanot Mata temple, front view: white shikhara, side chhatris, saffron flag. Base at y=h."""
    cx = w / 2
    cream, shade, red, gold = '#f4ead6', '#d9cbb0', '#b3261e', '#d9a43b'
    tower = [(cx - 120, 330)]
    for k in range(13):
        u = k / 12
        tower.append((cx - 120 + 120 * u - 18 * math.sin(u * math.pi), 330 - 230 * u ** 0.8))
    tower += [(cx + 120 - 120 * u + 18 * math.sin(u * math.pi), 330 - 230 * u ** 0.8) for u in [1 - k / 12 for k in range(13)]]
    items = [
        {'color': shade, 'shapes': [('poly', rect(20, h - 70, w - 20, h)), ('poly', rect(60, h - 100, w - 60, h - 66))]},
        {'color': cream, 'shapes': [('poly', rect(80, 400, w - 80, h - 96)), ('poly', tower),
                                    ('poly', rect(cx - 150, 330, cx + 150, 410))]
         + [('poly', [(x - 70, 400), (x + 70, 400), (x + 50, 350), (x, 300), (x - 50, 350)]) for x in (170, w - 170)]},
        {'color': red, 'shapes': [('poly', rect(80, 400, w - 80, 420)), ('poly', rect(cx - 150, 330, cx + 150, 344))]
         + [('poly', rect(cx - 125 + 10 * k, 330 - 60 * k, cx + 125 - 10 * k, 336 - 60 * k)) for k in (1, 2, 3)], 'shadow': (2, 3, 2, 0.3)},
        {'color': '#5a2a14', 'shapes': [('poly', [(x - 38, h - 100), (x + 38, h - 100), (x + 38, 530), (x, 480), (x - 38, 530)])
                                        for x in (cx - 190, cx, cx + 190)], 'shadow': (2, 3, 2, 0.35)},
        {'color': gold, 'shapes': [('ellipse', (cx - 18, 82, cx + 18, 118)), ('poly', rect(cx - 4, 0, cx + 4, 100))]
         + [('ellipse', (x - 12, 292, x + 12, 316)) for x in (170, w - 170)], 'shadow': (2, 3, 2, 0.3)},
        {'color': '#e8892b', 'shapes': [('poly', [(cx + 4, 4), (cx + 110, 34), (cx + 4, 70)])], 'shadow': (2, 3, 2, 0.3)},
        {'color': '#f7c35a', 'shapes': [('ellipse', (cx - 20, 560, cx + 20, 600))], 'shadow': None},
    ]
    return items


def dunes_layer(seed, color, y0, amp, h=900, freq=1.0):
    r = np.random.default_rng(seed)
    ph = r.uniform(0, 6)
    pts = [(x, y0 + amp * math.sin(x / 260 * freq + ph) + amp * 0.4 * math.sin(x / 97 + ph * 2)) for x in range(-40, W + 120, 30)]
    return make_layer(W + 80, h, [{'color': color, 'shapes': [('poly', pts + [(W + 120, h + 40), (-40, h + 40)])]}], seed=seed)


def shell_layer():
    return make_layer(36, 110, [{'color': '#4d5a3a', 'shapes': [('poly', [(0, 110), (0, 40), (8, 14), (18, 0), (28, 14), (36, 40), (36, 110)])]},
                                {'color': '#b08a3e', 'shapes': [('poly', rect(0, 84, 36, 96))], 'shadow': None}],
                      pad=12, ss=2, seed=77, shadow=(3, 4, 3, 0.4))


def draw_shell(c, x, y, ang, sc=1.0):
    """(x,y) = nose tip; ang in degrees (0 = nose down)."""
    img = A['shell'].img
    if sc != 1.0:
        img = img.resize((int(img.width * sc), int(img.height * sc)), Image.BICUBIC)
    img = img.rotate(180 + ang, resample=Image.BICUBIC, expand=True)
    # nose ends up near the centre-bottom; centre the image on a point 45px behind the tip
    a = math.radians(ang)
    cx, cy = x - 45 * sc * math.sin(a), y - 45 * sc * math.cos(a)
    paste(c, img, cx - img.width / 2, cy - img.height / 2)


SHELLS = [(0.35 + 0.31 * k + 0.07 * math.sin(k * 3.1), lerp(90, 990, ((k * 0.618) % 1)),
           (1300 + 40 * ((k * 0.37) % 1)) if k % 2 else (1500 + 60 * ((k * 0.37) % 1)))
          for k in range(40)]


def shells(c, t, t0, rate=1.0, n=40, mound=(185, 127, 66), trail=True, stuck=True):
    """Shells drop from the top-right; land and stick in the sand (they don't explode)."""
    d = ImageDraw.Draw(c)
    for k in range(n):
        st, xt, yt = SHELLS[k]
        st = t0 + st / rate
        p = (t - st) / 0.85
        if p < 0:
            continue
        ang = -28 + 10 * math.sin(k)
        if p < 1:
            q = p * p
            x = lerp(xt + 520, xt, q)
            y = lerp(-140, yt, q)
            if trail:
                for j in range(6):
                    qq = max(0.0, q - 0.05 * (j + 1))
                    tx, ty = lerp(xt + 520, xt, qq), lerp(-140, yt, qq)
                    rr = 10 + 4 * j
                    d.ellipse((tx - rr, ty - rr, tx + rr, ty + rr), fill=(225, 214, 196, int(120 - 18 * j)))
            draw_shell(c, x, y, ang)
        elif stuck:
            draw_shell(c, xt, yt + 34, ang, 1.0)
            d.ellipse((xt - 46, yt + 22, xt + 46, yt + 44), fill=mound + (255,))


def jawan_layer(salute=0.0, aarti=False):
    """BSF jawan, front view. Box 300x620, feet at y=600."""
    x, y = 150, 600
    olive, dark, skin, boot = '#5d6b3f', '#4a5632', '#c4865a', '#2a2018'
    a = math.radians(lerp(10, 150, salute))
    sh = (x + 52, y - 420)
    arm = rot_pts([(sh[0] - 13, sh[1]), (sh[0] + 13, sh[1]), (sh[0] + 11, sh[1] + 150), (sh[0] - 11, sh[1] + 150)], sh[0], sh[1], -a)
    items = [
        {'color': boot, 'shapes': [('poly', rect(x - 46, y - 40, x - 6, y)), ('poly', rect(x + 6, y - 40, x + 46, y))]},
        {'color': dark, 'shapes': [('poly', [(x - 48, y - 270), (x + 48, y - 270), (x + 44, y - 38), (x + 6, y - 38), (x, y - 200), (x - 6, y - 38), (x - 44, y - 38)])]},
        {'color': olive, 'shapes': [('poly', [(x - 60, y - 430), (x + 60, y - 430), (x + 54, y - 260), (x - 54, y - 260)]),
                                    ('poly', [(x - 60, y - 425), (x - 74, y - 270), (x - 52, y - 268), (x - 44, y - 400)]),
                                    ('poly', arm)]},
        {'color': '#3b3020', 'shapes': [('poly', rect(x - 56, y - 285, x + 56, y - 266))], 'shadow': None},
        {'color': skin, 'shapes': [('ellipse', (x - 34, y - 520, x + 34, y - 440)), ('poly', rect(x - 12, y - 446, x + 12, y - 426))]},
        {'color': '#2d2a3a', 'shapes': [('poly', [(x - 38, y - 510), (x + 30, y - 526), (x + 50, y - 508), (x + 36, y - 498), (x - 38, y - 500)])]},
        {'color': '#2a1a10', 'shapes': [('ellipse', (x - 16, y - 486, x - 8, y - 478)), ('ellipse', (x + 8, y - 486, x + 16, y - 478))], 'shadow': None, 'grain': False},
        {'color': '#d9a43b', 'shapes': [('ellipse', (x - 28, y - 514, x - 16, y - 502))], 'shadow': None},
    ]
    if aarti:
        items.append({'color': '#d9a43b', 'shapes': [('poly', [(x - 70, y - 330), (x + 70, y - 330), (x + 50, y - 312), (x - 50, y - 312)])]})
        items.append({'color': skin, 'shapes': [('ellipse', (x - 66, y - 340, x - 42, y - 314)), ('ellipse', (x + 42, y - 340, x + 66, y - 314))], 'shadow': None})
    return make_layer(300, 620, items, seed=81, ss=2, shadow=(5, 7, 5, 0.4))


def tank_layer():
    olive, dark = '#6b6a3e', '#4b4a2a'
    w, h = 620, 260
    items = [
        {'color': dark, 'shapes': [('poly', rough([(20, 170), (600, 170), (560, 250), (60, 250)], step=30, amp=1, seed=3))]},
        {'color': olive, 'shapes': [('poly', [(10, 120), (610, 120), (590, 175), (30, 175)]),
                                    ('poly', [(190, 120), (230, 60), (390, 60), (430, 120)]),
                                    ('poly', rect(-60, 78, 210, 94))]},
        {'color': '#2f2e1c', 'shapes': [('ellipse', (x - 24, 196, x + 24, 244)) for x in range(100, 560, 66)], 'shadow': None},
    ]
    return make_layer(w, h, items, pad=80, seed=83, shadow=(6, 8, 6, 0.45))


def stambh_layer():
    """Vijay Stambh: tall white victory pillar on a plinth. Box 220x900, base at y=900."""
    cream, shade = '#f2ead8', '#cfc2a6'
    items = [
        {'color': shade, 'shapes': [('poly', rect(0, 820, 220, 900)), ('poly', rect(30, 770, 190, 824))]},
        {'color': cream, 'shapes': [('poly', [(60, 772), (160, 772), (140, 120), (80, 120)]), ('poly', rect(64, 90, 156, 124)),
                                    ('poly', [(76, 90), (144, 90), (110, 20)])]},
        {'color': '#b3261e', 'shapes': [('poly', rect(70, 330, 150, 344)), ('poly', rect(76, 560, 144, 574))], 'shadow': None},
        {'color': '#d9a43b', 'shapes': [('ellipse', (100, 0, 120, 24))], 'shadow': (2, 3, 2, 0.3)},
    ]
    return make_layer(220, 900, items, seed=85, ss=2, shadow=(7, 9, 7, 0.45))


def fence_layer(y=0):
    shapes = [('poly', rect(x, 0, x + 12, 230)) for x in range(-20, W + 40, 150)]
    wires = [('line', [(xx, 30 + 50 * k + 6 * math.sin(xx / 40)) for xx in range(-30, W + 60, 30)], 3) for k in range(4)]
    return make_layer(W + 60, 240, [{'color': '#5b4a3a', 'shapes': shapes}, {'color': '#6d6156', 'shapes': wires, 'shadow': (2, 3, 2, 0.3), 'grain': False}],
                      seed=86, ss=1)


def sign_layer():
    from paper import text_mask
    m = text_mask('तनोट', FONT_SANS, 52)
    m2 = text_mask('120 km', LATIN, 40)
    return make_layer(260, 300, [
        {'color': '#5b4a3a', 'shapes': [('poly', rect(120, 120, 140, 300))]},
        {'color': '#f2ead8', 'shapes': [('poly', [(0, 0), (230, 0), (260, 60), (230, 120), (0, 120)])]},
        {'color': '#b3261e', 'shapes': [('mask', m, 20, 6), ('mask', m2, 30, 70)], 'shadow': None, 'grain': False},
    ], seed=87)


# ------------------------------------------------------------------ assets
A = {}


def build_assets():
    if A:
        return
    lp.build_assets()
    A.update({k: lp.A[k] for k in ('b_like', 'b_share', 'b_follow', 'cta_bg', 'c_label', 'bubble', 'arrow_up')})
    BANDS = [380, 720, 980, 1180]
    A['sky_night'] = sky_bands(['#0e1230', '#161d44', '#22285a', '#3b2f5e', '#6a3f5a'], BANDS, seed=31)
    A['sky_day'] = sky_bands(['#6aa0cf', '#86b3d9', '#a9c9e3', '#d7e2e4', '#f1dcb2'], BANDS, seed=32)
    A['sky_dusk'] = sky_bands(['#2a2550', '#5b3566', '#9a4a6a', '#d8706a', '#f3a35a'], BANDS, seed=33)
    A['sky_dawn'] = sky_bands(['#3b3f78', '#6d5b8f', '#c47a86', '#f0a77a', '#f8d6a0'], BANDS, seed=34)
    A['stars'] = uk.A['stars']
    A['temple'] = make_layer(760, 720, temple_items(), seed=71, ss=2, shadow=(8, 11, 8, 0.5))
    A['dune_far'] = dunes_layer(72, SAND_L, 120, 40)
    A['dune_mid'] = dunes_layer(73, SAND, 100, 55)
    A['dune_near'] = dunes_layer(74, SAND_D, 80, 60, freq=1.3)
    A['n_far'] = dunes_layer(72, '#4a3d5c', 120, 40)
    A['n_mid'] = dunes_layer(73, '#3a2f4c', 100, 55)
    A['n_near'] = dunes_layer(74, '#2a2238', 80, 60, freq=1.3)
    A['shell'] = shell_layer()
    A['fence'] = fence_layer()
    A['sign'] = sign_layer()
    A['tank'] = tank_layer()
    A['stambh'] = stambh_layer()
    A['jawan'] = jawan_layer(0.0)
    A['jawan_salute'] = jawan_layer(1.0)
    A['jawan_aarti'] = jawan_layer(0.0, aarti=True)
    A['king'] = uk.figures_layer([(540, 1250)], 2.4, [('#b3261e', '#c4865a')], glow=False)
    A['crown'] = make_layer(120, 70, [{'color': '#d9a43b', 'shapes': [('poly', [(0, 70), (0, 10), (30, 40), (60, 0), (90, 40), (120, 10), (120, 70)])]}], seed=88)
    A['trishul'] = uk.A['trishul']
    A['g_temple'] = uk.glow_arr(540, 1020, 320, (255, 200, 110))
    A['g_tri'] = uk.glow_arr(540, 900, 260, (255, 170, 90))
    A['g_diya'] = uk.glow_arr(540, 1040, 160, (255, 190, 100))
    A['shelf'] = make_layer(900, 330, [{'color': '#6b4428', 'shapes': [('poly', rect(0, 260, 900, 300)), ('poly', rect(40, 300, 70, 330)), ('poly', rect(830, 300, 860, 330))]},
                                       {'color': '#8a5a34', 'shapes': [('poly', rect(0, 250, 900, 266))], 'shadow': None}], seed=89)
    A['museum_bg'] = make_layer(W, H, [{'color': '#3a2c24', 'shapes': [('poly', rect(0, 0, W, H))], 'shadow': None},
                                       {'color': '#4a382c', 'shapes': [('poly', rect(0, 0, W, 1250))], 'shadow': None},
                                       {'color': '#6b5240', 'shapes': [('poly', rect(-20, 1250, W + 20, H + 20))], 'shadow': (0, -6, 8, 0.4)}],
                                  pad=0, ss=1, seed=90)
    A['h1'] = paper_text('3000 गोले…', 170, '#f6ecd6', path=FONT_SANS, outline=('#2c1a10', 10))
    A['h2'] = paper_text('पर मंदिर को कुछ नहीं हुआ!', 84, '#f39a3c', outline=('#3b1408', 8))
    A['t_title'] = paper_text('तनोट माता', 190, '#f39a3c', outline=('#3b1408', 11))
    A['chip_place'] = chip('जैसलमेर, राजस्थान', size=58, bg='#f6ecd6', fg='#6b1d10', seed=91, tilt=1.5)
    A['chip_border'] = chip('भारत | पाकिस्तान सीमा', size=52, bg='#2b3358', fg='#f6ecd6', seed=92, tilt=-1.5)
    A['chip_king'] = chip('भाटी राजा तनु राव', size=58, bg='#d9a43b', fg='#2b1a0c', seed=93, tilt=-1.5)
    A['chip_1200'] = chip('लगभग 1200 साल पहले', size=52, bg='#f6ecd6', fg='#6b1d10', seed=94, tilt=1)
    A['chip_hinglaj'] = chip('हिंगलाज माता का रूप', size=60, bg='#b3261e', fg='#f6ecd6', seed=95, tilt=1.5)
    A['y1965'] = paper_text('1965', 210, '#f6ecd6', path=FONT_SANS, outline=('#3b1408', 11))
    A['chip_war'] = chip('भारत-पाक युद्ध', size=56, bg='#b3261e', fg='#f6ecd6', seed=96, tilt=-1.5)
    A['chip_dud'] = chip('एक भी नहीं फटा!', size=72, bg='#f39a3c', fg='#2b1a0c', seed=97, tilt=-2.5)
    A['chip_lore'] = chip('मान्यता', size=46, bg='#2b3358', fg='#f6ecd6', seed=98, tilt=2)
    A['chip_museum'] = chip('तनोट माता संग्रहालय', size=58, bg='#f6ecd6', fg='#6b1d10', seed=99, tilt=1)
    A['chip_bsf'] = chip('BSF', size=80, bg='#2b3358', fg='#f6ecd6', path=LATIN, seed=100, tilt=-2, padx=40)
    A['chip_bsf2'] = chip('सीमा सुरक्षा बल', size=54, bg='#f6ecd6', fg='#2b3358', seed=101, tilt=1.5)
    A['chip_aarti'] = chip('जवान करते हैं आरती', size=58, bg='#d9a43b', fg='#2b1a0c', seed=102, tilt=-1)
    A['y1971'] = paper_text('1971', 190, '#f6ecd6', path=FONT_SANS, outline=('#1d2b18', 10))
    A['chip_longe'] = chip('लोंगेवाला की जीत', size=58, bg='#2e8b57', fg='#f6ecd6', seed=103, tilt=1.5)
    A['chip_stambh'] = chip('विजय स्तंभ', size=62, bg='#f6ecd6', fg='#6b1d10', seed=104, tilt=-1.5)
    A['chip_close'] = chip('सरहद पर खड़े जवानों की देवी', size=52, bg='#f6ecd6', fg='#6b1d10', seed=105, tilt=1)
    A['q1'] = paper_text('जवानों के साथ', 100, '#6b1d10', path=FONT_SANS, shadow=(3, 4, 3, 0.3))
    A['q2'] = paper_text('आरती करेंगे?', 104, '#e8892b', outline=('#6b1d10', 7))
    A['chip_priest'] = chip('यहाँ के पुजारी', size=60, bg='#f6ecd6', fg='#6b1d10', seed=106, tilt=1.5)
    A['c_jay'] = paper_text('जय तनोट माता', 108, '#b3261e', path=FONT_SERIF, shadow=(3, 4, 3, 0.3))
    A['temple_cta'] = Layer(A['temple'].img.resize((A['temple'].img.width * 6 // 10, A['temple'].img.height * 6 // 10)), A['temple'].pad * 0.6)


def new_canvas():
    return Image.new('RGBA', (W, H), (0, 0, 0, 255))


def desert(c, night=False, sky=None, drift=0.0):
    pre = 'n_' if night else 'dune_'
    A[sky or ('sky_night' if night else 'sky_day')].draw(c, 0, 0)
    if night:
        A['stars'].draw(c, 0, 0)
    A[pre + 'far' if night else 'dune_far'].draw(c, -40 - 20 * drift, 860)
    A[pre + 'mid' if night else 'dune_mid'].draw(c, -40 - 40 * drift, 1010)


def near_dune(c, night=False, drift=0.0):
    A['n_near' if night else 'dune_near'].draw(c, -40 - 60 * drift, 1230)


def temple(c, cx=540, base=1240, scale=1.0, glow=0.0):
    if glow > 0:
        c = uk.add_glow(c, A['g_temple'], glow)
    A['temple'].draw_center(c, cx, base - 360 * scale, scale=scale)
    return c


# ------------------------------------------------------------------ scenes
def s0(t, D):  # "Tanot Mata!" then 1965: 3000 shells rain down
    c = new_canvas()
    t65 = line_t('hook', 1)
    t3k = cap_t('3000 गोले')
    desert(c, night=True)
    flash = 0.4 * max(0.0, math.sin(t * 13)) * clamp((t - t3k) / 0.3)
    c = temple(c, scale=lerp(0.8, 0.9, ease(t / D)), glow=0.3 + flash)
    near_dune(c, night=True)
    if t > t3k - 0.4:
        shells(c, t, t3k - 0.4, rate=2.4, n=40, mound=(48, 38, 66))
    if t < t65 - 0.05:
        A['t_title'].draw_center(c, 540, 360, scale=1 + 0.03 * math.sin(t * 8))
    elif t < t3k:
        pop(A['y1965'], c, 540, 330, t - t65, dur=0.3)
        pop(A['chip_war'], c, 540, 500, t - t65 - 0.3)
    else:
        n = int(round(lerp(10, 3000, ease_out((t - t3k) / 2.0)), -1))
        paper_text(f'{n:,}', 190, '#f6ecd6', path=FONT_SANS, outline=('#3b1408', 10)).draw_center(c, 540, 330)
        pop(A['chip_war'], c, 540, 500, 1.0)
    return c


def s1(t, D):  # ...but not one shell near the temple exploded
    c = new_canvas()
    desert(c, night=True)
    t6 = cap_t('मंदिर के पास गिरा') - B[1]
    c = temple(c, scale=0.86, glow=0.25 + 0.8 * ease((t - t6 - 0.6) / 0.5))
    near_dune(c, night=True)
    shells(c, t + 6, 0, rate=2.4, n=40, mound=(48, 38, 66))
    pop(A['chip_lore'], c, 540, 300, t - 0.2)
    pop(A['chip_dud'], c, 540, 440, t - t6 - 0.6, dur=0.3)
    return c


def s2(t, D):  # the museum of unexploded shells
    c = new_canvas()
    A['museum_bg'].draw(c, 0, 0)
    c = uk.add_glow(c, A['g_diya'], 0.5)
    A['shelf'].draw_center(c, 540, 1140)
    for k in range(5):
        x = 220 + k * 160
        if t > 0.2 + 0.3 * k:
            draw_shell(c, x, 1012, 180, 1.9)
    pop(A['chip_museum'], c, 540, 400, t - (cap_t('संग्रहालय') - B[2]))
    return c


def s3(t, D):  # where: Jaisalmer, ~120 km, the border
    c = new_canvas()
    p = ease(t / D)
    desert(c, drift=p)
    A['fence'].draw(c, -30, 1000 - 10 * p)
    c = temple(c, cx=lerp(600, 540, p), scale=lerp(0.62, 0.74, p))
    near_dune(c, drift=p)
    A['sign'].draw_center(c, 170, 1320)
    pop(A['chip_place'], c, 540, 300, t - 0.2)
    pop(A['chip_border'], c, 540, 450, t - (cap_t('पाकिस्तान सीमा') - B[3]))
    return c


def s4(t, D):  # the priests here are... BSF jawans!
    c = new_canvas()
    tb = cap_t('बीएसएफ के जवान') - B[4]
    desert(c, sky='sky_dusk')
    c = temple(c, cx=540, scale=0.72, glow=0.3)
    near_dune(c)
    pop(A['chip_priest'], c, 540, 300, t - 0.2)
    if t > tb - 0.1:
        ja = A['jawan_aarti']
        sway = 28 * math.sin((t - tb) * 2.4)
        pop(ja, c, 540 + sway * 0.3, 1290, t - tb + 0.1, dur=0.25, scale=1.15)
        if t > tb + 0.15:
            fl = mk.flame_layer(t, 0.22, seed=4)
            fl.draw_center(c, 540 + sway * 0.3, 1290 + (270 - 310) * 1.15 - fl.h / 2 + 6)
        pop(A['chip_bsf'], c, 540, 450, t - tb, dur=0.3)
    return c


def s5(t, D):  # since the war, the Border Security Force looks after it
    c = new_canvas()
    desert(c, sky='sky_day')
    A['fence'].draw(c, -30, 990)
    c = temple(c, cx=540, scale=0.66)
    near_dune(c)
    sal = ease((t - 0.8) / 0.4)
    for x in (220, 860):
        (A['jawan_salute'] if sal > 0.5 else A['jawan']).draw_center(c, x, 1300)
    pop(A['chip_bsf2'], c, 540, 300, t - (cap_t('सीमा सुरक्षा बल') - B[5]))
    pop(A['chip_aarti'], c, 540, 450, t - 2.2)
    return c


def s6(t, D):  # King Tanu Rao built it ~1200 years ago
    c = new_canvas()
    desert(c, sky='sky_dawn')
    c = temple(c, cx=760, scale=lerp(0.3, 0.6, ease_out((t - 1.0) / 1.6)), glow=0.0)
    near_dune(c)
    ka = ease_out(t / 0.6)
    x = lerp(-200, 330, ka) - 540
    A['king'].draw(c, x, 0)
    A['crown'].draw_center(c, 540 + x, 1250 - 112 * 2.4 - 48 * 2.4 + 10)
    pop(A['chip_1200'], c, 540, 300, t - (cap_t('1200 साल') - B[6]))
    pop(A['chip_king'], c, 540, 440, t - (cap_t('भाटी राजा') - B[6]))
    return c


def s7(t, D):  # a form of Hinglaj Mata
    c = new_canvas()
    desert(c, sky='sky_dusk')
    c = temple(c, cx=540, scale=0.7, glow=0.4)
    near_dune(c)
    g = ease((t - 0.2) / 0.6)
    c = uk.add_glow(c, A['g_tri'], 0.9 * g)
    A['trishul'].draw_center(c, 540, 820 + 60 * (1 - g), alpha=g, scale=1.2)
    uk.fireflies(c, t, n=14, seed=5, ymin=600, ymax=1200, col=(250, 220, 150))
    pop(A['chip_hinglaj'], c, 540, 330, t - (cap_t('हिंगलाज') - B[7]), dur=0.3)
    return c


def s8(t, D):  # 1971 Longewala; the victory pillar
    c = new_canvas()
    tst = cap_t('विजय स्तंभ') - B[8]
    desert(c, sky='sky_day')
    if t < tst - 0.6:
        x = lerp(1300, 560, ease_out(t / 1.6))
        A['tank'].draw_center(c, x, 1180 + 3 * math.sin(t * 20))
        near_dune(c)
        pop(A['y1971'], c, 540, 320, t - 0.1, dur=0.35)
        pop(A['chip_longe'], c, 540, 490, t - (cap_t('लोंगेवाला') - B[8]))
    else:
        g = ease_out((t - tst + 0.6) / 0.9)
        c = temple(c, cx=760, scale=0.55)
        st = A['stambh']
        img = st.img.crop((0, 0, st.img.width, int(st.pad + 900 * g + st.pad)))
        paste(c, img, 330 - st.img.width / 2, 1250 - 900 * g - st.pad)
        near_dune(c)
        pop(A['chip_stambh'], c, 540, 330, t - tst)
    return c


def s9(t, D):  # CTA: will you do the aarti with the jawans?
    c = new_canvas()
    A['cta_bg'].draw(c, 0, 0)
    pop(A['q1'], c, 540, 420, t - 0.05)
    pop(A['q2'], c, 540, 560, t - 0.3, dur=0.3)
    ja = A['jawan_aarti']
    sway = 20 * math.sin(t * 2.4)
    pop(ja, c, 540 + sway * 0.3, 1000, t - 0.5, dur=0.25, scale=0.7)
    if t > 0.75:
        fl = mk.flame_layer(t, 0.15, seed=4)
        fl.draw_center(c, 540 + sway * 0.3, 1000 + (270 - 310) * 0.7 - fl.h / 2 + 4)
    tb = line_t('cta', 1) - B[9]
    pop(A['c_jay'], c, 540, 760, t - tb, dur=0.3, scale=0.8)
    for key, x, dt in (('b_like', 250, 0.6), ('b_share', 540, 0.85), ('b_follow', 830, 1.1)):
        ts = tb + dt
        pulse = 1 + 0.06 * max(0.0, math.sin((t - ts) * 6)) * math.exp(-max(0.0, t - ts) * 0.6)
        pop(A[key], c, x, 1200, t - ts, dur=0.25, scale=pulse)
    return c


def cover_frame():
    c = new_canvas()
    desert(c, night=True)
    c = temple(c, scale=0.9, glow=0.7)
    near_dune(c, night=True)
    shells(c, 6.0, 0, rate=2.4, n=40, mound=(48, 38, 66))
    A['t_title'].draw_center(c, 540, 330)
    chip('TANOT MATA  |  JAISALMER', size=50, bg='#2b3358', fg='#f6ecd6', path=LATIN, seed=130, tilt=-1.5).draw_center(c, 540, 500)
    chip('3000 गोले… एक भी नहीं फटा!', size=66, bg='#b3261e', fg='#f6ecd6', seed=131, tilt=2).draw_center(c, 540, 1560)
    return c


SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9]
assert len(SCENES) == len(B) - 1, (len(SCENES), B)


def camera(img, k, u):
    """Gentle continuous push-in (even scenes) / pull-out (odd scenes) with a small drift."""
    z = 1.0 + 0.07 * (u if k % 2 == 0 else 1 - u)
    if k == len(SCENES) - 1:
        return img
    w, h = W / z, H / z
    cx = W / 2 + 25 * math.sin(k * 1.7) * (u - 0.5)
    cy = H / 2 - 30 * (u - 0.5)
    cx = min(max(cx, w / 2), W - w / 2)
    cy = min(max(cy, h / 2), H - h / 2)
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    return img.resize((W, H), Image.BICUBIC, box=box)


def scene_frame(k, t):
    D = B[k + 1] - B[k]
    lt = max(0.0, t - B[k])
    return camera(SCENES[k](lt, D), k, clamp(lt / D))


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
    edge = (H + 80) * (1 - p) - 40 + mk.tear_edge(kn + 50)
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
        c = new_canvas()
        desert(c, night=True)
        c = temple(c, scale=0.9, glow=0.5)
        near_dune(c, night=True)
        shells(c, 3.0, 0.0, rate=2.2, n=10, mound=(48, 38, 66))
        A['t_title'].draw_center(c, 540, 280)
        chip('TANOT MATA  |  JAISALMER', size=50, bg='#2b3358', fg='#f6ecd6', path=LATIN, seed=130, tilt=-1.5).draw_center(c, 540, 450)
        chip('3000 गोले… एक भी नहीं फटा!', size=64, bg='#b3261e', fg='#f6ecd6', seed=131, tilt=2).draw_center(c, 540, 1560)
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

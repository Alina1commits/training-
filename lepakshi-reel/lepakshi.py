#!/usr/bin/env python3
"""Lepakshi — paper-cut reel (1080x1920), episode 3 of the sacred-places series.

usage: lepakshi.py frames OUT.mp4 | still OUTDIR T... | cover OUT.png
"""
import functools
import math
import os
import subprocess
import sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'muktinath-reel'))
sys.path.insert(1, os.path.join(HERE, '..', 'unakoti-reel'))

import numpy as np
from PIL import Image, ImageDraw

import lp_timeline as TL
import render as mk
import unakoti as uk
from paper import (FONT_SANS, FONT_SERIF, H, W, Layer, chip, circle_pts, clamp, ease, ease_back, ease_out, lerp,
                   make_layer, paper_text, paste, rect, rot_pts, rough, sky_bands, text_mask)

FPS = 15
DUR = TL.DUR
B = TL.scene_bounds()
CAPS = [tuple(c) for c in TL.captions()]
TR = 0.4
GAP = 34
pop = mk.pop
LATIN = '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'

GRANITE, G_DARK, G_LIGHT = '#a39784', '#7a6f60', '#c4b8a1'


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
def pillar_items(w, h, seed=0):
    """A carved granite pillar: base, shaft with relief panels, bracket capital. Box w x h."""
    cx = w / 2
    it = [{'color': G_DARK, 'shapes': [('poly', rect(cx - w * 0.5, h - 70, cx + w * 0.5, h)),
                                       ('poly', rect(cx - w * 0.5, 0, cx + w * 0.5, 50)),
                                       ('poly', [(cx - w * 0.5, 50), (cx + w * 0.5, 50), (cx + w * 0.34, 110), (cx - w * 0.34, 110)])]},
          {'color': GRANITE, 'shapes': [('poly', rect(cx - w * 0.33, 105, cx + w * 0.33, h - 65))]}]
    panels, dots = [], []
    n = 4
    ph = (h - 200) / n
    for k in range(n):
        y0 = 120 + k * ph
        panels.append(('poly', rough(rect(cx - w * 0.26, y0 + 10, cx + w * 0.26, y0 + ph - 14), step=16, amp=1, seed=seed + k)))
        dots.append(('ellipse', (cx - 14, y0 + ph * 0.25, cx + 14, y0 + ph * 0.25 + 28)))
        dots.append(('poly', [(cx - 22, y0 + ph * 0.25 + 30), (cx + 22, y0 + ph * 0.25 + 30), (cx + 16, y0 + ph - 26), (cx - 16, y0 + ph - 26)]))
    it.append({'color': G_LIGHT, 'shapes': panels, 'shadow': (2, 3, 2, 0.3)})
    it.append({'color': G_DARK, 'shapes': dots, 'shadow': (2, 3, 2, 0.35)})
    return it


@functools.lru_cache(None)
def pillar_layer(w=150, h=760, seed=0):
    return make_layer(w, h, pillar_items(w, h, seed), seed=seed, ss=1, shadow=(8, 10, 8, 0.5))


def hall(c, t, hang_gap=0.0, pillars=7, shown=None, light=0.0):
    """Interior of the natya mandapa. The centre pillar hangs `hang_gap` px above the floor."""
    A['hall_bg'].draw(c, 0, 0)
    floor = 1240
    xs = [540 + (k - pillars // 2) * 170 for k in range(pillars)]
    for k, x in enumerate(xs):
        if shown is not None and k >= shown:
            continue
        if k == pillars // 2:
            continue
        pillar_layer(120, 600, seed=k).draw_center(c, x, floor - 300)
    A['beam'].draw(c, -40, 600)
    ImageDraw.Draw(c).ellipse((440, floor - 12, 640, floor + 14), fill=(30, 22, 16, 160))
    if light > 0:
        c = uk.add_glow(c, A['g_gap'], light)
    A['pillar_big'].draw_center(c, 540, floor - 390 - hang_gap)
    return c


def cloth_layer(p, wave_t):
    """Saffron cloth pulled through: p 0..1 = how far it has travelled left->right."""
    x0 = lerp(-500, 1100, p)
    pts_top, pts_bot = [], []
    for k in range(21):
        u = k / 20
        x = x0 + u * 520
        y = 1236 + 4 * math.sin(u * 9 + wave_t * 8)
        pts_top.append((x, y - 14))
        pts_bot.append((x, y + 2))
    return make_layer(W, H, [{'color': '#e8892b', 'shapes': [('poly', pts_top + pts_bot[::-1])]},
                             {'color': '#c0392b', 'shapes': [('poly', [(x, y + 2) for x, y in pts_top] + [(x, y - 3) for x, y in pts_bot[::-1]])], 'shadow': None}],
                      pad=0, ss=1, seed=5, shadow=(3, 4, 3, 0.4))


def bird_layer(wing=0.0, head=0.0, glow=False):
    """Jatayu: big paper bird. wing 0 = drooping/wounded, 1 = raised. head 0 down, 1 up."""
    w, h = 520, 360
    cx, cy = 260, 220
    wa = math.radians(lerp(-10, 35, wing))
    wing_pts = [(cx - 20, cy - 20), (cx - 250, cy - 40), (cx - 210, cy + 10), (cx - 240, cy + 30), (cx - 180, cy + 40), (cx - 30, cy + 20)]
    wing_back = [(cx + 10, cy - 30), (cx + 230, cy - 80), (cx + 200, cy - 30), (cx + 230, cy - 10), (cx + 160, cy + 10), (cx + 20, cy + 10)]
    ha = math.radians(lerp(40, -10, head))
    neck = rot_pts([(cx - 70, cy - 10), (cx - 120, cy - 60), (cx - 100, cy - 70), (cx - 50, cy - 20)], cx - 60, cy - 10, ha)
    hd = rot_pts(circle_pts(cx - 120, cy - 78, 26, 20), cx - 60, cy - 10, ha)
    beak = rot_pts([(cx - 140, cy - 86), (cx - 182, cy - 70), (cx - 140, cy - 68)], cx - 60, cy - 10, ha)
    eye = rot_pts(circle_pts(cx - 124, cy - 84, 5, 10), cx - 60, cy - 10, ha)
    items = [
        {'color': '#5e3a20', 'shapes': [('poly', rot_pts(wing_back, cx, cy, -wa))]},
        {'color': '#7a4a2a', 'shapes': [('ellipse', (cx - 90, cy - 50, cx + 110, cy + 50)), ('poly', [(cx + 90, cy - 10), (cx + 190, cy + 30), (cx + 170, cy + 50), (cx + 80, cy + 30)])]},
        {'color': '#e9dcc4', 'shapes': [('poly', neck), ('poly', hd)]},
        {'color': '#e7b62f', 'shapes': [('poly', beak)], 'shadow': (1, 2, 1, 0.3)},
        {'color': '#1a1208', 'shapes': [('poly', eye)], 'shadow': None},
        {'color': '#94603a', 'shapes': [('poly', rot_pts(wing_pts, cx, cy, wa))]},
        {'color': '#b07a4a', 'shapes': [('poly', rot_pts([(cx - 60, cy - 10), (cx - 200, cy - 20), (cx - 180, cy + 5), (cx - 60, cy + 10)], cx, cy, wa))], 'shadow': None},
    ]
    if glow:
        items.insert(0, {'color': '#f7d77a', 'alpha': 0.5, 'shadow': None, 'grain': False, 'shapes': [('ellipse', (40, 60, 480, 360))]})
    return make_layer(w, h, items, seed=31, ss=1, shadow=(6, 9, 6, 0.45))


def nandi_layer():
    """Seated monolithic Nandi, side view facing left. Box 900x620."""
    s = GRANITE
    items = [
        {'color': G_DARK, 'shapes': [('poly', rough(rect(40, 540, 880, 620), step=30, amp=2, seed=4))]},
        {'color': s, 'shapes': [('ellipse', (180, 230, 820, 590)),                        # body
                                ('poly', [(420, 250), (520, 150), (620, 170), (660, 260)]),  # hump
                                ('poly', [(300, 290), (190, 220), (120, 215), (70, 250), (45, 330), (60, 410), (110, 440), (170, 425), (300, 410)]),  # head/neck
                                ('poly', [(220, 520), (420, 520), (430, 590), (200, 590)]),   # folded front leg
                                ('poly', [(780, 420), (880, 470), (870, 520), (790, 500)])]},  # tail
        {'color': G_DARK, 'shapes': [('poly', [(130, 222), (112, 180), (126, 150), (140, 152), (132, 182), (152, 220)]),   # horns
                                     ('poly', [(172, 224), (186, 184), (210, 166), (220, 176), (200, 192), (194, 228)]),
                                     ('poly', [(205, 250), (265, 232), (250, 268)]),                  # ear
                                     ('ellipse', (100, 270, 126, 292)), ('ellipse', (48, 380, 70, 400))], 'shadow': (2, 3, 2, 0.35)},
        {'color': G_LIGHT, 'shapes': [('poly', rough([(330, 300), (700, 300), (720, 460), (310, 460)], step=20, amp=1.5, seed=6))],
         'shadow': (2, 3, 2, 0.3)},
        {'color': '#8f6a2e', 'shapes': [('ellipse', (x - 16, 470 + 20 * math.sin(x / 60), x + 16, 502 + 20 * math.sin(x / 60))) for x in range(250, 700, 40)]
         + [('ellipse', (215, 400, 255, 440)), ('ellipse', (255, 425, 295, 465))], 'shadow': (2, 3, 2, 0.35)},
        {'color': G_DARK, 'shapes': [('line', [(250, 410), (330, 440), (420, 460)], 10)], 'shadow': None, 'grain': False},
    ]
    return make_layer(900, 620, items, seed=41, ss=2, shadow=(8, 12, 9, 0.5))


def boulders_layer(seed, color, n=6, y0=300, h=700):
    r = np.random.default_rng(seed)
    shapes = []
    for _ in range(n):
        x = r.uniform(-60, W + 60)
        s_ = r.uniform(120, 260)
        y = y0 + r.uniform(0, 120)
        shapes.append(('poly', rough(circle_pts(x, y, s_, 28, s_ * 0.72), step=30, amp=6, seed=int(r.integers(1e6)))))
    shapes.append(('poly', rect(-60, y0 + 60, W + 60, h + 60)))
    return make_layer(W, h, [{'color': color, 'shapes': shapes}], seed=seed)


def temple_build_layer(p):
    """Mandapa rising piece by piece: p 0..1."""
    items = []
    steps = clamp(p / 0.2)
    if steps > 0:
        items.append({'color': G_DARK, 'shapes': [('poly', rect(140, 1180 - 60 * steps, 940, 1180))]})
    npil = int(6 * clamp((p - 0.2) / 0.45))
    if npil:
        items.append({'color': GRANITE, 'shapes': [('poly', rect(200 + k * 128, 880, 250 + k * 128, 1120)) for k in range(npil)]})
    if p > 0.7:
        items.append({'color': G_DARK, 'shapes': [('poly', rect(170, 840, 910, 885))]})
    if p > 0.82:
        tiers = int(4 * clamp((p - 0.82) / 0.18)) + 1
        items.append({'color': GRANITE, 'shapes': [('poly', [(320 + k * 40, 840 - k * 70), (760 - k * 40, 840 - k * 70), (740 - k * 40, 780 - k * 70), (340 + k * 40, 780 - k * 70)])
                                                   for k in range(tiers)]})
        items.append({'color': '#d9a43b', 'shapes': [('ellipse', (520, 840 - tiers * 70 - 40, 560, 840 - tiers * 70 + 6))]})
    if not items:
        return None
    return make_layer(W, H, items, pad=0, ss=1, seed=51)


# ------------------------------------------------------------------ assets
A = {}


def build_assets():
    if A:
        return
    uk.build_assets()
    A['stream'] = mk.A['stream']
    A['sky_day'] = sky_bands(['#5d93c4', '#77a7d2', '#9fc3e2', '#c9ddec', '#e9d9b6'], [360, 700, 980, 1160], seed=61)
    A['sky_dusk'] = uk.A['sky_dusk']
    A['sky_dawn'] = uk.A['sky_dawn']
    A['sky_night'] = uk.A['sky_night']
    A['stars'] = uk.A['stars']
    A['hall_bg'] = make_layer(W, H, [
        {'color': '#2c231c', 'shapes': [('poly', rect(0, 0, W, H))], 'shadow': None},
        {'color': '#3d3127', 'shapes': [('poly', rect(0, 600, W, 1240))], 'shadow': None},
        {'color': '#6e6253', 'shapes': [('poly', rect(-20, 1240, W + 20, H + 20))], 'shadow': (0, -6, 8, 0.4)},
        {'color': '#7d7061', 'shapes': [('poly', rect(-20, 1240 + k * 90, W + 20, 1244 + k * 90)) for k in range(1, 8)], 'shadow': None},
    ], pad=0, ss=1, seed=62)
    A['beam'] = make_layer(W + 80, 130, [{'color': G_DARK, 'shapes': [('poly', rect(0, 0, W + 80, 90))]},
                                         {'color': G_LIGHT, 'shapes': [('poly', rect(0, 90, W + 80, 120))]}], seed=63)
    A['pillar_big'] = make_layer(220, 780, pillar_items(220, 780, 9), seed=9, ss=1, shadow=(10, 12, 10, 0.55))
    A['g_gap'] = uk.glow_arr(540, 1236, 140, (255, 200, 110))
    A['g_tri'] = uk.A['g_tri']
    A['bould_far'] = boulders_layer(71, '#c2a37c', n=7, y0=200, h=900)
    A['bould_near'] = boulders_layer(72, '#9c7f5c', n=5, y0=220, h=800)
    A['ground'] = make_layer(W + 80, 700, [{'color': '#c9a46a', 'shapes': [('poly', [(x, 40 + 15 * math.sin(x / 120)) for x in range(-40, W + 120, 40)] + [(W + 120, 760), (-40, 760)])]}], seed=73)
    A['nandi'] = nandi_layer()
    A['rock_top'] = make_layer(W + 80, 900, [{'color': '#5a4a3c', 'shapes': [('poly', rough([(-40, 300), (200, 220), (520, 260), (760, 200), (1120, 280), (1120, 900), (-40, 900)], step=40, amp=6, seed=74))]}], seed=74)
    A['h1'] = paper_text('एक खंभा…', 160, '#f6ecd6', outline=('#2c1a10', 10))
    A['h2'] = paper_text('ज़मीन को छूता ही नहीं!', 100, '#f39a3c', outline=('#3b1408', 8))
    A['t_title'] = paper_text('लेपाक्षी', 220, '#f39a3c', outline=('#3b1408', 11))
    A['chip_ap'] = chip('आंध्र प्रदेश, भारत', size=58, bg='#f6ecd6', fg='#6b1d10', seed=81, tilt=1.5)
    A['chip_le'] = chip('"ले पक्षी" = उठो, पक्षी', size=58, bg='#d9a43b', fg='#2b1a0c', seed=82, tilt=-1.5)
    A['chip_era'] = chip('16वीं सदी  |  विजयनगर', size=56, bg='#2b3358', fg='#f6ecd6', seed=83, tilt=-1)
    A['chip_bro'] = chip('विरूपण्णा और विरण्णा', size=56, bg='#f6ecd6', fg='#6b1d10', seed=84, tilt=1.2)
    A['chip_70'] = chip('खंभे', size=56, bg='#f6ecd6', fg='#6b1d10', seed=85, tilt=1)
    A['chip_luck'] = chip('सौभाग्य!', size=70, bg='#e8892b', fg='#2b1a0c', seed=86, tilt=-2)
    A['chip_27'] = chip('लगभग 27 फ़ुट', size=60, bg='#d9a43b', fg='#2b1a0c', seed=87, tilt=1.5)
    A['chip_mono'] = chip('एक ही पत्थर से बना नंदी', size=54, bg='#2b3358', fg='#f6ecd6', seed=88, tilt=-1)
    A['chip_close'] = chip('जहाँ पत्थर भी हवा में ठहर जाते हैं', size=50, bg='#f6ecd6', fg='#6b1d10', seed=89, tilt=1)
    arrow = [(0, 0), (60, 30), (24, 30), (24, 80), (-24, 80), (-24, 30), (-60, 30)]
    A['arrow_up'] = make_layer(120, 80, [{'color': '#f7c35a', 'shapes': [('poly', [(x + 60, y) for x, y in arrow])]}], seed=90)
    # CTA
    A['cta_bg'] = mk.A['s10_bg']
    A['q1'] = paper_text('क्या आप', 96, '#6b1d10', path=FONT_SANS, shadow=(3, 4, 3, 0.3))
    A['q2'] = paper_text('लेपाक्षी गए हैं?', 110, '#e8892b', outline=('#6b1d10', 7))
    A['c_label'] = mk.A['c_label']
    A['bubble'] = mk.A['bubble']
    A['c_jay'] = paper_text('जय वीरभद्र', 118, '#b3261e', path=FONT_SERIF, shadow=(3, 4, 3, 0.3))
    A['pillar_cta'] = make_layer(150, 520, pillar_items(150, 520, 3), seed=3, ss=1)

    def button(label, icon, col, seed):
        m = text_mask(label, FONT_SANS, 50)
        bw = m.width + 150
        return make_layer(bw, 120, [
            {'color': col, 'shapes': [('poly', rough([(24, 0), (bw - 24, 0), (bw, 24), (bw, 96), (bw - 24, 120), (24, 120), (0, 96), (0, 24)], step=24, amp=1.2, seed=seed))]},
            {'color': '#f7c35a', 'shapes': icon, 'shadow': (2, 3, 2, 0.3)},
            {'color': '#fbf3e0', 'shapes': [('mask', m, 115, (120 - m.height) // 2)], 'shadow': None, 'grain': False},
        ], seed=seed)

    heart = [('ellipse', (30, 34, 62, 66)), ('ellipse', (56, 34, 88, 66)), ('poly', [(32, 56), (86, 56), (59, 92)])]
    share = [('poly', [(30, 80), (30, 60), (60, 44), (60, 30), (92, 56), (60, 82), (60, 66), (42, 72)])]
    bell = [('poly', [(60, 26), (78, 36), (86, 68), (94, 84), (26, 84), (34, 68), (42, 36)]), ('ellipse', (52, 84, 68, 98))]
    A['b_like'] = button('लाइक', heart, '#b3261e', 91)
    A['b_share'] = button('शेयर', share, '#2f63a8', 92)
    A['b_follow'] = button('फ़ॉलो', bell, '#2e8b57', 93)


def new_canvas():
    return Image.new('RGBA', (W, H), (0, 0, 0, 255))


# ------------------------------------------------------------------ scenes
def s0(t, D):  # hook: the hanging pillar
    c = new_canvas()
    c = hall(c, t, hang_gap=GAP, light=0.9)
    cl = clamp((t - 1.6) / 1.4)
    if cl > 0:
        cloth_layer(cl, t).draw(c, 0, 0)
    for k, x in enumerate((420, 660)):
        A['arrow_up'].draw_center(c, x, 1300 + 8 * math.sin(t * 8 + k))
    A['h1'].draw_center(c, 540, 260, scale=1 + 0.02 * math.sin(t * 4))
    pop(A['h2'], c, 540, 430, t - cap_t('जो ज़मीन'), dur=0.3)
    return c


def s1(t, D):  # Lepakshi, Andhra Pradesh
    c = new_canvas()
    p = ease(t / D)
    A['sky_day'].draw(c, 0, 0)
    A['bould_far'].draw(c, 0, 700 + 40 * p)
    sc = lerp(0.5, 0.58, p)
    l = temple_build_layer(1.0)
    img = l.img.resize((int(W * sc), int(H * sc)))
    paste(c, img, 540 - img.width / 2, 1010 - img.height * 0.62)
    A['bould_near'].draw(c, 0, 1050 + 80 * p)
    A['ground'].draw(c, -40, 1500 + 60 * p)
    a = cap_t('लेपाक्षी।') - B[1]
    pop(A['t_title'], c, 540, 330, t - a, dur=0.35)
    pop(A['chip_ap'], c, 540, 520, t - a - 0.3)
    return c


def s2(t, D):  # Jatayu falls; "ले पक्षी"
    c = new_canvas()
    A['sky_dusk'].draw(c, 0, 0)
    A['stars'].draw(c, 0, 0)
    A['rock_top'].draw(c, -40, 1080)
    fall = ease((t - 0.3) / 1.6)
    bx = lerp(820, 440, fall)
    by = lerp(-200, 1060, fall)
    rot = lerp(-35, 8, fall)
    ts = cap_t('ले पक्षी') - B[2]
    rise = ease((t - ts - 0.5) / 0.8)
    bl = bird_layer(wing=rise, head=rise, glow=rise > 0)
    img = bl.img.rotate(rot * (1 - rise), resample=Image.BICUBIC, expand=True)
    paste(c, img, bx - img.width / 2, by - img.height / 2 - 30 * rise)
    # Shri Ram arrives (simple halo figure with a bow)
    ra = ease((t - (cap_t('श्रीराम') - B[2])) / 0.6)
    if ra > 0:
        x = lerp(1200, 820, ra)
        uk.figures_layer([(x, 1150)], 1.6, [('#2f63a8', '#4a7fc0')]).draw(c, 0, 0)
        bow = [(x + 50 + 40 * math.sin(a_), 1000 + 110 * math.cos(a_)) for a_ in np.linspace(-1.3, 1.3, 20)]
        make_layer(W, H, [{'color': '#8a5a2b', 'shapes': [('line', bow, 8)], 'grain': False}], pad=0, ss=1).draw(c, 0, 0)
    pop(A['chip_le'], c, 540, 330, t - ts - 0.3)
    return c


def s3(t, D):  # the brothers build the temple
    c = new_canvas()
    A['sky_day'].draw(c, 0, 0)
    A['bould_far'].draw(c, 0, 640)
    l = temple_build_layer(clamp(t / (D - 1.2)))
    if l:
        l.draw(c, 0, 0)
    A['ground'].draw(c, -40, 1170)
    working = t < D - 1.2
    uk.carver_layer(t, hammering=working).draw(c, 20, 1210 - 560)
    cv = uk.carver_layer(t + 0.23, hammering=working)
    img = cv.img.transpose(Image.FLIP_LEFT_RIGHT)
    paste(c, img, W - 20 - img.width, 1210 - 560 - cv.pad)
    pop(A['chip_era'], c, 540, 300, t - 0.1)
    pop(A['chip_bro'], c, 540, 450, t - (cap_t('विरूपण्णा') - B[3]))
    return c


def s4(t, D):  # 70 pillars... one doesn't touch the ground
    c = new_canvas()
    tw = cap_t('पर इनमें से') - B[4]
    gap = GAP * ease((t - tw) / 0.5)
    c = hall(c, t, hang_gap=gap, light=0.9 * ease((t - tw) / 0.5), shown=int(7 * clamp(t / 1.4)) + 1)
    n = int(round(lerp(1, 70, ease_out(t / 2.0))))
    paper_text(str(n), 200, '#f6ecd6', path=FONT_SANS, outline=('#2c1a10', 10)).draw_center(c, 470, 330)
    pop(A['chip_70'], c, 700, 350, t - 0.4)
    zoom = ease((t - tw - 0.6) / 1.2)
    if zoom > 0:
        z = lerp(1.0, 1.8, zoom)
        cx, cy = 540, lerp(960, 1180, zoom)
        cw, chh = W / z, H / z
        crop = c.crop((int(cx - cw / 2), int(cy - chh / 2), int(cx + cw / 2), int(cy + chh / 2))).resize((W, H), Image.BICUBIC)
        c = crop
    if t > tw + 0.4:
        for k, x in enumerate((420, 660)):
            A['arrow_up'].draw_center(c, x, 1300 + 8 * math.sin(t * 8 + k))
    return c


def s5(t, D):  # cloth passes under — good luck
    c = new_canvas()
    c = hall(c, t, hang_gap=GAP, light=0.9)
    cl = clamp((t - 0.2) / 2.6)
    cloth_layer(cl, t).draw(c, 0, 0)
    # zoomed view of the pillar base
    z, cx, cy = 1.8, 540, 1180
    cw, chh = W / z, H / z
    c = c.crop((int(cx - cw / 2), int(cy - chh / 2), int(cx + cw / 2), int(cy + chh / 2))).resize((W, H), Image.BICUBIC)
    pop(A['chip_luck'], c, 540, 330, t - (cap_t('इससे सौभाग्य') - B[5]), dur=0.25)
    return c


def s6(t, D):  # the monolithic Nandi
    c = new_canvas()
    p = ease(t / D)
    A['sky_day'].draw(c, 0, 0)
    A['bould_far'].draw(c, -30 * p, 620)
    A['ground'].draw(c, -40, 1180)
    sc = lerp(1.05, 0.95, p)
    A['nandi'].draw_center(c, 560, 1000, scale=sc)
    pl = mk.pilgrim_layer(0.0, bob=False)
    ps = 0.36
    img = pl.img.resize((int(pl.img.width * ps), int(pl.img.height * ps)))
    paste(c, img, 1000 - img.width / 2, 1300 - img.height + 8)
    a27 = cap_t('लगभग सत्ताईस') - B[6]
    if t > a27:
        e = ease_out((t - a27) / 0.6)
        x0, x1 = 560 - 430 * sc, 560 + 430 * sc
        d = ImageDraw.Draw(c)
        xe = lerp(x0, x1, e)
        d.line([(x0, 1330), (xe, 1330)], fill=(247, 195, 90, 255), width=8)
        for xx in (x0, xe):
            d.line([(xx, 1305), (xx, 1355)], fill=(247, 195, 90, 255), width=8)
        pop(A['chip_27'], c, 540, 560, t - a27 - 0.2)
    pop(A['chip_mono'], c, 540, 330, t - (cap_t('एक ही पत्थर') - B[6]))
    return c


def s7(t, D):  # closing at dusk
    c = new_canvas()
    c = hall(c, t, hang_gap=GAP, light=1.1)
    c.alpha_composite(Image.new('RGBA', (W, H), (40, 20, 50, 70)))
    uk.fireflies(c, t, n=24, seed=9, ymin=700, ymax=1700)
    pop(A['t_title'], c, 540, 300, t - 0.1, dur=0.35)
    pop(A['chip_close'], c, 540, 490, t - (cap_t('जहाँ पत्थर') - B[7]))
    return c


def s8(t, D):  # CTA: comment, like, share, follow
    c = new_canvas()
    A['cta_bg'].draw(c, 0, 0)
    pop(A['q1'], c, 540, 440, t - 0.1)
    pop(A['q2'], c, 540, 580, t - 0.3, dur=0.3)
    tb = line_t('cta', 1) - B[8]
    fade = 1 - ease((t - tb + 0.2) / 0.3)
    if fade > 0:
        A['pillar_cta'].draw_center(c, 540, 960, scale=0.9, alpha=fade)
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
    edge = (H + 80) * (1 - p) - 40 + mk.tear_edge(kn + 40)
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
        c = hall(new_canvas(), 0, hang_gap=GAP, light=1.0)
        cloth_layer(0.55, 0.3).draw(c, 0, 0)
        for k, x in enumerate((420, 660)):
            A['arrow_up'].draw_center(c, x, 1300)
        A['t_title'].draw_center(c, 540, 300)
        chip('LEPAKSHI  |  HANGING PILLAR', size=50, bg='#2b3358', fg='#f6ecd6', path=LATIN, seed=130, tilt=-1.5).draw_center(c, 540, 480)
        chip('ज़मीन को छूता ही नहीं!', size=66, bg='#b3261e', fg='#f6ecd6', seed=131, tilt=2).draw_center(c, 540, 1560)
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

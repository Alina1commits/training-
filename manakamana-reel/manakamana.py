#!/usr/bin/env python3
"""Manakamana — paper-cut reel (1080x1920), episode 6 of the sacred-places series.

usage: manakamana.py frames OUT.mp4 | still OUTDIR T... | cover OUT.png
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

import mk_timeline as TL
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
def pagoda_items(w=520, h=700):
    """Nepali pagoda temple: stepped brick plinth, carved wooden walls, three roofs, golden pinnacle. Base y=h."""
    cx = w / 2
    brick, brick_d, wood, roof, gold = '#a8442c', '#86331f', '#5a3420', '#3e2c24', '#d9a43b'
    items = [
        {'color': brick_d, 'shapes': [('poly', rect(cx - 250, h - 50, cx + 250, h)), ('poly', rect(cx - 210, h - 95, cx + 210, h - 48))]},
        {'color': brick, 'shapes': [('poly', rect(cx - 150, h - 300, cx + 150, h - 95)), ('poly', rect(cx - 105, h - 430, cx + 105, h - 320)),
                                    ('poly', rect(cx - 70, h - 540, cx + 70, h - 450))]},
        {'color': wood, 'shapes': [('poly', rect(cx - 40, h - 230, cx + 40, h - 95)), ('poly', rect(cx - 120, h - 250, cx - 70, h - 190)),
                                   ('poly', rect(cx + 70, h - 250, cx + 120, h - 190)), ('poly', rect(cx - 60, h - 410, cx + 60, h - 350))],
         'shadow': (2, 3, 2, 0.35)},
    ]
    roofs = []
    for k, (y, hw) in enumerate(((h - 300, 230), (h - 430, 170), (h - 540, 120))):
        roofs.append(('poly', [(cx - hw, y + 10), (cx + hw, y + 10), (cx + hw * 0.55, y - 70), (cx - hw * 0.55, y - 70)]))
    items.append({'color': roof, 'shapes': roofs})
    items.append({'color': gold, 'shapes': [('poly', rect(cx - hw2, y + 4, cx + hw2, y + 14)) for y, hw2 in ((h - 300, 230), (h - 430, 170), (h - 540, 120))]
                  + [('poly', [(cx - 30, h - 610), (cx + 30, h - 610), (cx + 12, h - 650), (cx, h - 700), (cx - 12, h - 650)])], 'shadow': (2, 3, 2, 0.3)})
    items.append({'color': '#b3261e', 'shapes': [('poly', [(cx + 4, h - 700), (cx + 4, h - 690), (cx + 70, h - 660), (cx + 4, h - 640)])], 'shadow': (1, 2, 1, 0.3)})
    return items


def bell_layer(s=1.0):
    return make_layer(90 * s, 130 * s, [
        {'color': '#6b6156', 'shapes': [('poly', rect(42 * s, 0, 48 * s, 40 * s))], 'grain': False},
        {'color': '#d9a43b', 'shapes': [('poly', [(45 * s, 34 * s), (68 * s, 44 * s), (78 * s, 100 * s), (90 * s, 112 * s), (0, 112 * s), (12 * s, 100 * s), (22 * s, 44 * s)])]},
        {'color': '#a8762a', 'shapes': [('ellipse', (36 * s, 106 * s, 54 * s, 128 * s))], 'shadow': None},
    ], seed=31, ss=2, shadow=(3, 5, 3, 0.4))


def ox_layer():
    """A plough ox, side view facing right. Box 360x260, hooves at y=260."""
    c, d = '#e6dccb', '#b8ad9a'
    return make_layer(360, 260, [
        {'color': d, 'shapes': [('poly', rect(60, 150, 82, 260)), ('poly', rect(240, 150, 262, 260))]},
        {'color': c, 'shapes': [('ellipse', (30, 70, 290, 180)), ('poly', [(250, 90), (330, 60), (360, 110), (330, 140), (270, 140)]),
                                ('poly', rect(90, 150, 112, 260)), ('poly', rect(210, 150, 232, 260)), ('poly', [(120, 70), (170, 40), (200, 75)])]},
        {'color': '#6b6156', 'shapes': [('poly', [(318, 64), (330, 30), (340, 34), (332, 68)]), ('poly', [(20, 100), (0, 150), (8, 152), (30, 108)])], 'shadow': None},
        {'color': '#2a1a10', 'shapes': [('ellipse', (330, 78, 340, 88))], 'shadow': None, 'grain': False},
    ], seed=32, ss=2)


def gondola_layer(col='#c0392b'):
    return make_layer(120, 150, [
        {'color': '#4a4a4a', 'shapes': [('poly', rect(57, 0, 63, 50)), ('poly', rect(40, 0, 80, 10))], 'grain': False},
        {'color': col, 'shapes': [('poly', [(10, 50), (110, 50), (120, 70), (116, 140), (4, 140), (0, 70)])]},
        {'color': '#cfe3ee', 'shapes': [('poly', rect(18, 66, 102, 104))], 'shadow': None},
    ], seed=33, ss=2, shadow=(4, 6, 4, 0.35))


def station_layer(w=260, h=160):
    return make_layer(w, h, [{'color': '#9a9488', 'shapes': [('poly', rect(0, 40, w, h))]},
                             {'color': '#c0392b', 'shapes': [('poly', [(-10, 46), (w / 2, 0), (w + 10, 46)])]},
                             {'color': '#3a3a3a', 'shapes': [('poly', rect(w / 2 - 30, 80, w / 2 + 30, h))], 'shadow': None}], seed=34)


def palace_bg():
    return make_layer(W, H, [
        {'color': '#3b1c1a', 'shapes': [('poly', rect(0, 0, W, H))], 'shadow': None},
        {'color': '#1a2550', 'shapes': [('poly', [(300, 1000), (300, 520), (540, 300), (780, 520), (780, 1000)])], 'shadow': None},
        {'color': '#f4ecc9', 'shapes': [('ellipse', (600, 420, 700, 520))], 'shadow': None},
        {'color': '#5a2a1a', 'shapes': [('poly', [(260, 1040), (260, 500), (540, 250), (820, 500), (820, 1040), (780, 1040), (780, 520), (540, 300), (300, 520), (300, 1040)])]},
        {'color': '#6b4428', 'shapes': [('poly', rect(-20, 1240, W + 20, H + 20))], 'shadow': (0, -6, 8, 0.4)},
    ], pad=0, ss=1, seed=35)


def fields_layer():
    rows = [('poly', [(x, 40 + 30 * k + 8 * math.sin(x / 90 + k)) for x in range(-40, W + 120, 40)]
             + [(x, 52 + 30 * k + 8 * math.sin(x / 90 + k)) for x in range(W + 80, -80, -40)]) for k in range(0, 24, 2)]
    return make_layer(W + 80, 800, [{'color': '#8a6a3a', 'shapes': [('poly', rect(-40, 0, W + 120, 800))]},
                                   {'color': '#6f5530', 'shapes': rows, 'shadow': None}], seed=36)


def trail_pts():
    """Zig-zag stepped trail from the valley (bottom) up to the temple (top)."""
    pts = []
    for k in range(9):
        y = 1720 - k * 135
        x = 180 if k % 2 == 0 else 900
        pts.append((x, y))
    return pts


def along(pts, u):
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    L = sum(seg) * clamp(u)
    for (a, b), s in zip(zip(pts, pts[1:]), seg):
        if L <= s:
            f = L / s
            return lerp(a[0], b[0], f), lerp(a[1], b[1], f), b[0] > a[0]
        L -= s
    return pts[-1][0], pts[-1][1], True


# ------------------------------------------------------------------ assets
A = {}


def build_assets():
    if A:
        return
    lp.build_assets()
    A.update({k: lp.A[k] for k in ('b_like', 'b_share', 'b_follow', 'cta_bg', 'c_label', 'bubble')})
    BANDS = [380, 720, 980, 1180]
    A['sky_day'] = sky_bands(['#5d93c4', '#77a7d2', '#9fc3e2', '#c9ddec', '#e8eef2'], BANDS, seed=42)
    A['sky_dawn'] = sky_bands(['#3b3f78', '#6d5b8f', '#c47a86', '#f0a77a', '#f8d6a0'], BANDS, seed=43)
    A['sky_dusk'] = sky_bands(['#2a2550', '#5b3566', '#9a4a6a', '#d8706a', '#f3a35a'], BANDS, seed=44)
    A['m_far'] = make_layer(W + 120, 1500, mountain_items(W + 120, 1500, 640, 420, '#b5c3da', 61, '#f6f7f9', 470, shade='#a1b0ca'), seed=61)
    A['h_mid'] = make_layer(W + 120, 1500, [{'color': '#6f9a5a', 'shapes': [('poly', [(x, 820 - 160 * math.sin(x / 230 + 1) - 50 * math.sin(x / 80)) for x in range(-60, W + 180, 30)] + [(W + 180, 1560), (-60, 1560)])]}], seed=62)
    A['h_near'] = make_layer(W + 120, 1500, [{'color': '#4f7f44', 'shapes': [('poly', [(x, 1000 - 120 * math.sin(x / 180 + 4) - 30 * math.sin(x / 60)) for x in range(-60, W + 180, 30)] + [(W + 180, 1560), (-60, 1560)])]}], seed=63)
    A['peak'] = make_layer(W + 80, 900, [{'color': '#5f8a4a', 'shapes': [('poly', [(x, 120 + 0.0011 * (x - 560) ** 2 + 6 * math.sin(x / 50)) for x in range(-40, W + 120, 30)] + [(W + 120, 960), (-40, 960)])]}], seed=64)
    A['temple'] = make_layer(520, 700, pagoda_items(), seed=65, ss=2, shadow=(7, 10, 7, 0.5))
    A['bell'] = bell_layer(1.4)
    A['beam'] = make_layer(W + 80, 70, [{'color': '#5a3420', 'shapes': [('poly', rect(0, 0, W + 80, 60))]}], seed=66)
    A['clouds'] = [make_layer(420, 190, [{'color': col, 'shapes': cloud_shapes(210, 120, 1.3, s)}], seed=s, shadow=(5, 7, 6, 0.25))
                   for s, col in ((5, '#f6f1ea'), (6, '#eee8df'), (7, '#f9f5ee'))]
    A['palace'] = palace_bg()
    A['king'] = uk.figures_layer([(300, 1250)], 2.4, [('#2b3358', '#c4865a')], glow=False)
    A['queen'] = uk.figures_layer([(540, 1250)], 2.4, [('#b3261e', '#c4865a')], glow=True)
    A['thapa'] = uk.figures_layer([(800, 1250)], 2.2, [('#f2ead8', '#c4865a')], glow=False)
    A['crown'] = make_layer(110, 64, [{'color': '#d9a43b', 'shapes': [('poly', [(0, 64), (0, 10), (27, 38), (55, 0), (83, 38), (110, 10), (110, 64)])]}], seed=67)
    A['g_queen'] = uk.glow_arr(540, 900, 300, (255, 190, 110))
    A['g_stone'] = uk.glow_arr(600, 1200, 220, (255, 230, 200))
    A['g_temple'] = uk.glow_arr(540, 700, 320, (255, 200, 120))
    A['fields'] = fields_layer()
    A['ox'] = ox_layer()
    A['stone'] = make_layer(220, 150, [{'color': '#7a7468', 'shapes': [('poly', rough(circle_pts(110, 80, 100, 24, 66), step=20, amp=4, seed=3))]}], seed=68)
    A['trail'] = make_layer(W, H, [{'color': '#c9a46a', 'shapes': [('line', trail_pts(), 46)]},
                                   {'color': '#a8834e', 'shapes': [('line', [(x, y + 10) for x, y in trail_pts()], 6)], 'shadow': None, 'grain': False}],
                            pad=0, ss=1, seed=69, shadow=(3, 5, 3, 0.35))
    A['gondola'] = [gondola_layer(c) for c in ('#c0392b', '#e7b62f', '#2f63a8')]
    A['station'] = station_layer()
    A['h1'] = paper_text('3 घंटे की चढ़ाई…', 130, '#f6ecd6', outline=('#3b1408', 10))
    A['h2'] = paper_text('अब 10 मिनट!', 170, '#f39a3c', outline=('#3b1408', 11))
    A['y17'] = paper_text('17वीं सदी', 170, '#f6ecd6', outline=('#3b1408', 11))
    A['chip_real'] = chip('असली कहानी…', size=60, bg='#b3261e', fg='#f6ecd6', seed=88, tilt=-2)
    A['chip_walk'] = chip('पहले: पैदल, घाटी से', size=58, bg='#f6ecd6', fg='#6b1d10', seed=89, tilt=1.5)
    A['o_walk'] = chip('पैदल', size=64, bg='#d9a43b', fg='#2b1a0c', seed=90, tilt=-2)
    A['o_cable'] = chip('केबल कार', size=64, bg='#2f63a8', fg='#f6ecd6', seed=91, tilt=2)
    A['t_title'] = paper_text('मनकामना', 200, '#f39a3c', outline=('#3b1408', 11))
    A['chip_place'] = chip('गोरखा, नेपाल', size=60, bg='#f6ecd6', fg='#6b1d10', seed=71, tilt=1.5)
    A['chip_mean'] = chip('मन की कामना पूरी करने वाली देवी', size=50, bg='#b3261e', fg='#f6ecd6', seed=72, tilt=-1)
    A['chip_17'] = chip('17वीं सदी | गोरखा', size=56, bg='#2b3358', fg='#f6ecd6', seed=73, tilt=-1.5)
    A['n_king'] = chip('राजा राम शाह', size=44, bg='#f6ecd6', fg='#2b3358', seed=74, tilt=1)
    A['n_queen'] = chip('रानी', size=48, bg='#f39a3c', fg='#2b1a0c', seed=75, tilt=-1)
    A['n_thapa'] = chip('लखन थापा', size=44, bg='#f6ecd6', fg='#6b1d10', seed=76, tilt=1.5)
    A['chip_secret'] = chip('दिव्य शक्तियाँ — एक रहस्य', size=54, bg='#d9a43b', fg='#2b1a0c', seed=77, tilt=1)
    A['chip_promise'] = chip('वचन: "मैं लौटूँगी"', size=60, bg='#f6ecd6', fg='#6b1d10', seed=78, tilt=-1.5)
    A['chip_milk'] = chip('दूध और खून!', size=72, bg='#b3261e', fg='#f6ecd6', seed=79, tilt=-2)
    A['chip_priest'] = chip('पुजारी: लखन थापा के वंशज', size=54, bg='#f6ecd6', fg='#6b1d10', seed=80, tilt=1)
    A['chip_3h'] = chip('लगभग 3 घंटे की चढ़ाई', size=58, bg='#d9a43b', fg='#2b1a0c', seed=81, tilt=-1.5)
    A['y1998'] = paper_text('1998', 200, '#f6ecd6', path=FONT_SANS, outline=('#3b1408', 11))
    A['chip_first'] = chip('नेपाल की पहली केबल कार', size=56, bg='#b3261e', fg='#f6ecd6', seed=82, tilt=1.5)
    A['chip_dist'] = chip('लगभग 2.8 किमी  |  10 मिनट', size=56, bg='#f6ecd6', fg='#2b3358', seed=83, tilt=-1.5)
    A['chip_close'] = chip('जहाँ भक्ति, बादलों के ऊपर से गुज़रती है', size=46, bg='#f6ecd6', fg='#6b1d10', seed=84, tilt=1)
    A['q1'] = paper_text('आप कैसे जाएँगे?', 104, '#6b1d10', path=FONT_SANS, shadow=(3, 4, 3, 0.3))
    A['q2'] = paper_text('पैदल या केबल कार?', 96, '#e8892b', outline=('#6b1d10', 7))
    A['c_jay'] = paper_text('जय माँ मनकामना', 100, '#b3261e', path=FONT_SERIF, shadow=(3, 4, 3, 0.3))
    A['temple_cta'] = Layer(A['temple'].img.resize((A['temple'].img.width * 55 // 100, A['temple'].img.height * 55 // 100)), A['temple'].pad * 0.55)


def new_canvas():
    return Image.new('RGBA', (W, H), (0, 0, 0, 255))


def hills(c, sky='sky_day', drift=0.0):
    A[sky].draw(c, 0, 0)
    A['m_far'].draw(c, -60 - 30 * drift, 200)
    A['h_mid'].draw(c, -60 - 60 * drift, 300)


def hilltop(c, base=1150, scale=1.0, cx=540, glow=0.0):
    A['peak'].draw(c, -40, base - 140)
    if glow > 0:
        c = uk.add_glow(c, A['g_temple'], glow)
    A['temple'].draw_center(c, cx, base - 350 * scale, scale=scale)
    return c


def bells(c, t, y=0):
    A['beam'].draw(c, -40, y - 40)
    for k, x in enumerate((130, 330, 750, 950)):
        ang = 9 * math.sin(t * 3 + k * 1.3)
        img = A['bell'].img.rotate(ang, resample=Image.BICUBIC, center=(A['bell'].img.width / 2, A['bell'].pad))
        paste(c, img, x - img.width / 2, y + 10 - A['bell'].pad)


def walker(c, x, y, phase, right, s=0.42):
    pl = mk.pilgrim_layer(phase, bob=True)
    img = pl.img.resize((int(pl.img.width * s), int(pl.img.height * s)))
    if not right:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    paste(c, img, x - img.width / 2, y - img.height + 18 * s)


CAB_A, CAB_B = (130, 1640), (900, 560)


def cable(c, t, speed=0.09):
    d = ImageDraw.Draw(c)
    for off in (-14, 14):
        d.line([(CAB_A[0], CAB_A[1] + off), (CAB_B[0], CAB_B[1] + off)], fill=(60, 60, 60, 255), width=4)
    for k in range(3):
        u = (t * speed + k / 3) % 1
        x, y = lerp(CAB_A[0], CAB_B[0], u), lerp(CAB_A[1], CAB_B[1], u) - 14
        A['gondola'][k].draw(c, x - 60, y - 6)


# ------------------------------------------------------------------ scenes
def trail_scene(c, t, n=5, temple=True):
    A['sky_day'].draw(c, 0, 0)
    A['h_mid'].draw(c, -60, -200)
    A['h_near'].draw(c, -60, 200)
    A['trail'].draw(c, 0, 0)
    if temple:
        A['temple'].draw_center(c, 900, 520 - 350 * 0.45, scale=0.45)
    pts = trail_pts()
    for k in range(n):
        u = (t * 0.06 + k * 0.17) % 1 * 0.9
        x, y, right = along(pts, u)
        walker(c, x, y + 6, t * 8 + k, right, 0.34)


def cable_scene(c, t, speed=0.09):
    hills(c)
    A['h_near'].draw(c, -60, 520)
    hilltop(c, base=760, scale=0.42, cx=880)
    A['station'].draw_center(c, CAB_A[0] + 30, CAB_A[1] + 40)
    A['station'].draw_center(c, CAB_B[0] - 40, CAB_B[1] + 50, scale=0.7)
    cable(c, t, speed)


def s0(t, D):  # hook: 3-hour climb ... now 10 minutes
    c = new_canvas()
    th = line_t('hook', 1)
    if t < th - 0.05:
        trail_scene(c, t * 2.5, n=7, temple=False)
        A['h1'].draw_center(c, 540, 330, scale=1 + 0.03 * math.sin(t * 6))
    else:
        u = t - th
        cable_scene(c, 3 + u, speed=0.25)
        pop(A['h2'], c, 520, 330, u, dur=0.3, scale=1 + 0.04 * math.sin(u * 7))
    return c


def s1(t, D):  # the temple on the Gorkha hilltop
    c = new_canvas()
    p = ease(t / D)
    hills(c, sky='sky_dawn', drift=p)
    for k, cl in enumerate(A['clouds']):
        cl.draw(c, -300 + 380 * k + 60 * t, 980 + 70 * (k % 2))
    c = hilltop(c, base=1300, scale=lerp(0.8, 0.95, p), glow=0.4 + 0.1 * math.sin(t * 4))
    bells(c, t)
    pop(A['t_title'], c, 540, 330, t - 0.1, dur=0.35, scale=0.9)
    pop(A['chip_place'], c, 540, 500, t - (cap_t('गोरखा की') - B[1]))
    return c


def s2(t, D):  # before: on foot from the valley
    c = new_canvas()
    trail_scene(c, t)
    pop(A['chip_walk'], c, 450, 330, t - 0.2)
    pop(A['chip_3h'], c, 450, 460, t - (cap_t('पैदल चढ़कर') - B[2]))
    return c


def s3(t, D):  # 1998: Nepal's first cable car
    c = new_canvas()
    cable_scene(c, t)
    pop(A['y1998'], c, 480, 330, t - (cap_t('1998') - B[3]) + 0.4, dur=0.35)
    pop(A['chip_first'], c, 480, 500, t - (cap_t('नेपाल की पहली') - B[3]))
    if t > D - 1.2:
        pop(A['chip_dist'], c, 480, 640, t - D + 1.2)
    return c


def s4(t, D):  # twist: the real story is from the 17th century
    c = new_canvas()
    A['palace'].draw(c, 0, 0)
    k = ease(t / 0.6)
    c = uk.add_glow(c, A['g_queen'], 0.5 * k)
    c.alpha_composite(Image.new('RGBA', (W, H), (10, 6, 20, int(200 * (1 - k)))))
    pop(A['chip_real'], c, 540, 330, t - 0.1)
    pop(A['y17'], c, 540, 520, t - (cap_t('17वीं सदी') - B[4]), dur=0.35, scale=1 + 0.03 * math.sin(t * 6))
    return c


def s5(t, D):  # the queen's secret, Lakhan Thapa, the promise
    c = new_canvas()
    A['palace'].draw(c, 0, 0)
    tk = cap_t('सिर्फ़ उनके') - B[5]
    tp = cap_t('रानी सती') - B[5]
    g = 0.4 + 0.5 * ease(t / 0.8)
    if t > tp:
        g = 0.9 + 0.6 * ease((t - tp - 0.8) / 1.2)
    c = uk.add_glow(c, A['g_queen'], g)
    qa = 1.0 if t < tp + 0.8 else 1 - ease((t - tp - 0.8) / 1.4)
    A['queen'].draw(c, 0, 0, alpha=qa)
    pop(A['n_queen'], c, 540, 830, t - 0.2)
    pop(A['chip_secret'], c, 540, 330, t - (cap_t('रानी की दिव्य') - B[5]))
    if t > tk - 0.2:
        A['thapa'].draw(c, 0, 0)
        pop(A['n_thapa'], c, 800, 820, t - tk)
    if t > tp:
        pop(A['chip_promise'], c, 540, 470, t - tp - 0.3)
    return c


def s6(t, D):  # the plough strikes the stone: milk and blood
    c = new_canvas()
    tm = cap_t('और बहने लगा') - B[6]
    hills(c)
    A['fields'].draw(c, -40, 1080)
    x = lerp(-100, 520, ease_out(t / max(0.5, tm - 0.6)))
    hit = t > tm - 0.6
    A['stone'].draw_center(c, 640, 1240)
    if t > tm - 0.2:
        q = ease_out((t - tm + 0.2) / 0.8)
        c = uk.add_glow(c, A['g_stone'], 0.6 * q)
        d = ImageDraw.Draw(c)
        for col, dx in (((250, 248, 240, 255), -30), ((190, 30, 30, 255), 30)):
            pts = [(640 + dx + 10 * math.sin(u * 8 + t * 6), 1240 + 120 * u * q) for u in np.linspace(0, 1, 12)]
            d.line(pts, fill=col, width=18, joint='curve')
        pop(A['chip_milk'], c, 540, 340, t - tm, dur=0.3)
    bob = 0 if hit else 4 * math.sin(t * 8)
    A['ox'].draw_center(c, x - 10, 1180 + bob)
    d = ImageDraw.Draw(c)
    d.line([(x - 170, 1170), (x - 230, 1250)], fill=(107, 68, 40, 255), width=10)
    walker(c, x - 280, 1280, 0.0 if hit else t * 8, True, 0.5)
    return c


def s7(t, D):  # the temple rises; Thapa's descendants are the priests
    c = new_canvas()
    hills(c)
    A['fields'].draw(c, -40, 1080)
    q = ease_out(t / 0.9)
    c = uk.add_glow(c, A['g_stone'], 0.45)
    A['temple'].draw_center(c, 540, 1240 - 350 * 0.8 + 260 * (1 - q), scale=0.8, alpha=q)
    A['thapa'].draw(c, 120, 60)
    pop(A['chip_priest'], c, 540, 340, t - (cap_t('और आज भी') - B[7]))
    return c


def s8(t, D):  # CTA: on foot or by cable car?
    c = new_canvas()
    A['cta_bg'].draw(c, 0, 0)
    pop(A['q1'], c, 540, 430, t - 0.05)
    pop(A['q2'], c, 540, 560, t - 0.25, dur=0.3)
    pop(A['o_walk'], c, 330, 800, t - 0.6, dur=0.25, scale=1 + 0.05 * math.sin(t * 6))
    pop(A['o_cable'], c, 750, 800, t - 0.8, dur=0.25, scale=1 + 0.05 * math.sin(t * 6 + 1))
    tb = line_t('cta', 1) - B[8]
    pop(A['c_label'], c, 540, 960, t - tb)
    for key, x, dt in (('b_like', 250, 0.0), ('b_share', 540, 0.25), ('b_follow', 830, 0.5)):
        ts = tb + dt
        pulse = 1 + 0.06 * max(0.0, math.sin((t - ts) * 6)) * math.exp(-max(0.0, t - ts) * 0.6)
        pop(A[key], c, x, 1180, t - ts, dur=0.25, scale=pulse)
    return c


def cover_frame():
    c = new_canvas()
    hills(c, sky='sky_dawn')
    c = hilltop(c, base=1150, scale=0.8, cx=640, glow=0.5)
    for k, cl in enumerate(A['clouds']):
        cl.draw(c, -260 + 400 * k, 1180 + 90 * (k % 2), scale=1.3)
    d = ImageDraw.Draw(c)
    d.line([(-60, 1700), (520, 980)], fill=(60, 60, 60, 255), width=4)
    A['gondola'][0].draw(c, 220 - 60, 1330 - 20, scale=1.4)
    A['t_title'].draw_center(c, 540, 290)
    chip('MANAKAMANA  |  NEPAL', size=50, bg='#2b3358', fg='#f6ecd6', path=LATIN, seed=130, tilt=-1.5).draw_center(c, 540, 460)
    chip('हर मनोकामना पूरी करने वाली देवी', size=56, bg='#b3261e', fg='#f6ecd6', seed=131, tilt=2).draw_center(c, 540, 1620)
    return c


SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8]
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

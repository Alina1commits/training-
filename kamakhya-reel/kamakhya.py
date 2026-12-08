#!/usr/bin/env python3
"""Maa Kamakhya (Nilachal hill, Guwahati, Assam) — three-style mix: 2D cartoon characters (kk_chars2d), low-poly 3D
temple (kk_struct3d), paper-cut backgrounds (paper.py). Voice: Kokoro hf_beta with moods (kk_timeline).
Hook first (bilingual on screen: THE GODDESS WHO BLEEDS / वो देवी, जो रजस्वला होती हैं) → "ये है माँ कामाख्या का धाम!" → story.

usage: kamakhya.py frames OUT.mp4 | still OUTDIR T... | cover OUT.png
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
sys.path.insert(4, os.path.join(HERE, '..', 'seetha-reel'))
sys.path.insert(5, os.path.join(HERE, '..', 'look'))

import numpy as np
from PIL import Image, ImageDraw

import kk_timeline as TL
import kk_chars2d as C
import kk_struct3d as S
import kk_test as T
import render as mk
import unakoti as uk
import lepakshi as lp
import look
from paper import (FONT_SANS, FONT_SERIF, H, W, chip, clamp, ease, ease_back, ease_out, lerp, make_layer, paper_text,
                   paste, sky_bands)
from st_test import hills

FPS = 15
DUR = TL.DUR
B = TL.scene_bounds()
CAPS = [tuple(c) for c in TL.captions()]
TR = 0.4
pop = mk.pop
BANDS = [380, 720, 980, 1180]
A = {}


def cap_t(sub):
    return next(c[0] for c in CAPS if sub in c[2])


def line_t(i):
    return TL.line(i)['start']


def rel(sub, k):
    return cap_t(sub) - B[k]


@functools.lru_cache(None)
def caption_layer(i):
    tilt = [-1.2, 0.8, -0.5, 1.1, -0.9, 0.4][i % 6]
    return chip(CAPS[i][2], size=60, seed=400 + i, tilt=tilt, max_w=880, padx=38, pady=20)


def draw_caption(canvas, t):
    for i, (s, e, _) in enumerate(CAPS):
        if s <= t < e:
            a = t - s
            caption_layer(i).draw_center(canvas, W / 2, 1390 + (1 - ease_out(a / 0.2)) * 30,
                                         scale=lerp(0.82, 1.0, ease_back(a / 0.2)))


def blink_at(t, off=0.0):
    return 1 if (t + off) % 3.1 < 0.12 else 0


@functools.lru_cache(maxsize=256)
def sized(key, h, flip=False):
    fn, args = key
    img = A[fn] if fn in A and not args else getattr(C, fn)(*args)
    img = img.resize((max(1, int(img.width * h / img.height)), int(h)), Image.LANCZOS)
    return img.transpose(Image.FLIP_LEFT_RIGHT) if flip else img


def put(c, key, x, y, h, flip=False, alpha=1.0):
    img = sized(key, int(h), flip)
    if alpha < 1:
        img = img.copy()
        img.putalpha(img.getchannel('A').point(lambda v: int(v * alpha)))
    paste(c, img, x - img.width / 2, y - img.height)
    return img


def layer_img(layer, x=-40, y=0):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    layer.draw(im, x, y)
    return im


def over(c, img, alpha):
    if alpha <= 0:
        return
    if alpha < 1:
        img = img.copy()
        img.putalpha(img.getchannel('A').point(lambda v: int(v * alpha)))
    c.alpha_composite(img)


def build_assets():
    if 'temple0' in A:
        return
    lp.build_assets()
    A.update({k: lp.A[k] for k in ('b_like', 'b_share', 'b_follow')})
    A['temple0'] = S.temple(0)
    A['temple1'] = S.temple(1)
    A['sky_hook'] = sky_bands(['#3a0a2a', '#7a1430', '#c8282e', '#f0602a', '#ffa03a'], BANDS, seed=31)
    A['sky_day'] = sky_bands(['#2aa8cf', '#4fc0d8', '#93dbe0', '#f4e0a0', '#ffd08a'], BANDS, seed=32)
    A['sky_cosmic'] = sky_bands(['#0a0a2a', '#1a1450', '#3a1e6a', '#6a2a7a', '#a83a6a'], BANDS, seed=33)
    A['sky_chakra'] = sky_bands(['#1a1450', '#3a1e6a', '#8a2a7a', '#e0603a', '#ffb03a'], BANDS, seed=34)
    A['sky_dusk'] = sky_bands(['#3a1a6a', '#8a2a7a', '#d8405a', '#f57a3a', '#ffb43a'], BANDS, seed=35)
    A['sky_cave'] = sky_bands(['#1a0a0a', '#2a120e', '#3a1a12', '#4a2216', '#5a2a1a'], BANDS, seed=36)
    A['sky_rain'] = sky_bands(['#2a3a5a', '#3a4a6a', '#5a6a8a', '#7a8aa0', '#9aa8b8'], BANDS, seed=37)
    A['sky_red'] = sky_bands(['#4a0a2a', '#8a1a3a', '#d0383a', '#f0703a', '#ffb04a'], BANDS, seed=38)
    A['sky_gold'] = sky_bands(['#ff9a3a', '#ffb04a', '#ffc86a', '#ffd98a', '#ffe6a8'], BANDS, seed=39)
    A['hk1'] = hills(3, '#8a1e3a', 1060, 40)
    A['hk2'] = hills(4, '#5a0e2a', 1270, 30)
    A['far'] = hills(11, '#5aa46a', 760, 70)
    A['nil'] = T.nilachal()
    A['nil_dusk'] = T.nilachal(6, '#3a3a6a', 980)
    A['river'] = T.river(1120)
    A['river_wide'] = T.river(1180, seed=10)
    A['cos_hills'] = hills(21, '#2a1a4a', 1250, 40)
    A['land'] = hills(31, '#3f7a3a', 1150, 50)
    A['land2'] = hills(32, '#2f6a32', 1320, 30)
    A['rain_hills'] = hills(51, '#2f6a4a', 900, 50)
    A['rain_near'] = hills(52, '#245a3a', 960, 30)
    A['red_hills'] = hills(61, '#6a2a4a', 860, 60)
    A['red_bank'] = hills(62, '#3a5a3a', 1060, 24)
    A['river_blue'] = layer_img(T.river(1150, seed=12))
    A['river_red'] = layer_img(T.river(1150, col='#c8202e', seed=12))
    A['gold_hills'] = hills(71, '#e07a2a', 1000, 50)
    A['gold_near'] = hills(72, '#c0502a', 1300, 30)
    A['cave'] = make_layer(W + 80, H, [{'color': '#4a2a1e', 'shapes': [('poly', [(-40, -40), (W + 120, -40), (W + 120, H + 40),
                           (940, H + 40), (980, 900), (880, 560), (700, 380), (380, 380), (200, 560), (100, 900), (140, H + 40),
                           (-40, H + 40)])]},
                          {'color': '#6a3a26', 'shapes': [('ellipse', (x - 60, y - 30, x + 60, y + 30)) for x, y in
                                                          ((150, 300), (900, 260), (80, 700), (1000, 760), (60, 1100), (1020, 1200))]}],
                         seed=41)
    # temple doors (close-up): stone arch + two wooden leaves
    A['arch'] = make_layer(W + 80, H, [{'color': '#a8583a', 'shapes': [('poly', [(-40, -40), (W + 120, -40), (W + 120, H + 40),
                           (880, H + 40), (880, 560), (780, 420), (540, 360), (300, 420), (200, 560), (200, H + 40), (-40, H + 40)])]},
                          {'color': '#f3dcb0', 'shapes': [('line', [(200, 560), (300, 420), (540, 360), (780, 420), (880, 560)], 22)]}],
                         seed=42)
    for side, x0, x1 in (('door_l', 200, 540), ('door_r', 540, 880)):
        studs = [('ellipse', (x - 12, y - 12, x + 12, y + 12)) for x in np.linspace(x0 + 50, x1 - 50, 4) for y in range(560, 1380, 110)]
        A[side] = make_layer(x1 - x0 + 40, 1100, [
            {'color': '#7a3a1e', 'shapes': [('poly', [(20, 60), (x1 - x0 + 20, 60), (x1 - x0 + 20, 1100), (20, 1100)])]},
            {'color': '#5a2814', 'shapes': [('poly', [(50, 120 + k * 330), (x1 - x0 - 10, 120 + k * 330), (x1 - x0 - 10, 380 + k * 330),
                                                      (50, 380 + k * 330)]) for k in range(3)], 'shadow': (2, 2, 2, 0.3)},
            {'color': '#f2b632', 'shapes': [('ellipse', (x - x0 + 20 - 12, y - 440 - 12, x - x0 + 20 + 12, y - 440 + 12))
                                            for x in np.linspace(x0 + 50, x1 - 50, 4) for y in range(560, 1380, 110)]}], seed=43 + len(side))
    A['door_glow'] = uk.glow_arr(540, 900, 420, (255, 200, 110))
    # glows
    A['g_hook'] = uk.glow_arr(540, 760, 420, (255, 150, 90))
    A['g_temple'] = uk.glow_arr(540, 700, 330, (255, 210, 130))
    A['g_shiva'] = uk.glow_arr(540, 900, 420, (150, 180, 255))
    A['g_vishnu'] = uk.glow_arr(330, 600, 330, (255, 210, 120))
    A['g_orb'] = uk.glow_arr(780, 760, 260, (255, 200, 120))
    A['g_land'] = uk.glow_arr(540, 1100, 520, (255, 200, 110))
    A['g_hill'] = uk.glow_arr(540, 720, 300, (255, 220, 140))
    A['g_cave'] = uk.glow_arr(540, 1000, 480, (255, 170, 80))
    A['g_red'] = uk.glow_arr(540, 1250, 520, (255, 90, 80))
    A['g_devi'] = uk.glow_arr(540, 700, 440, (255, 190, 110))
    A['g_cta'] = uk.glow_arr(540, 820, 360, (255, 205, 120))
    # text
    LATIN = T.LATIN
    A['h_en1'] = paper_text('THE GODDESS', 104, '#ffffff', path=LATIN, outline=('#2a0a10', 10))
    A['h_en2'] = paper_text('WHO BLEEDS', 128, '#ffd23a', path=LATIN, outline=('#2a0a10', 11))
    A['h_hi'] = chip('वो देवी, जो रजस्वला होती हैं', size=62, bg='#b3261e', fg='#f6ecd6', seed=12, tilt=-1.5)
    A['t_title'] = paper_text('माँ कामाख्या धाम', 132, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 11))
    A['chip_assam'] = chip('गुवाहाटी, असम', size=58, bg='#b3261e', fg='#f6ecd6', seed=13, tilt=-1.5)
    A['chip_city'] = chip('गुवाहाटी', size=52, bg='#2b3358', fg='#f6ecd6', seed=14, tilt=-2)
    A['chip_nil'] = chip('नीलाचल पहाड़ी', size=56, bg='#2e8b57', fg='#f6ecd6', seed=15, tilt=1.5)
    A['chip_brahm'] = chip('ब्रह्मपुत्र', size=56, bg='#1f6f9a', fg='#f6ecd6', seed=16, tilt=-1.5)
    A['chip_katha'] = chip('कथा', size=52, bg='#2b3358', fg='#f6ecd6', seed=23, tilt=2)
    A['chip_sati'] = chip('सती', size=50, bg='#b3261e', fg='#f6ecd6', seed=24, tilt=-2)
    A['chip_chakra'] = chip('सुदर्शन चक्र', size=60, bg='#f39a3c', fg='#2b1a0c', seed=25, tilt=-2)
    A['chip_peeth'] = chip('शक्तिपीठ', size=72, bg='#f6ecd6', fg='#6b1d10', seed=26, tilt=1.5)
    A['chip_lore'] = chip('मान्यता', size=50, bg='#2b3358', fg='#f6ecd6', seed=27, tilt=-2)
    A['chip_noidol'] = chip('कोई मूर्ति नहीं', size=72, bg='#f6ecd6', fg='#6b1d10', seed=33, tilt=-1.5)
    A['chip_shila'] = chip('पवित्र शिला', size=60, bg='#b3261e', fg='#f6ecd6', seed=34, tilt=1.5)
    A['chip_spring'] = chip('प्राकृतिक जलधारा', size=56, bg='#1f8fb8', fg='#f6ecd6', seed=35, tilt=-1.5)
    A['h_ambu'] = paper_text('अंबुबाची मेला', 120, '#ffd23a', path=FONT_SANS, outline=('#2a0a10', 10))
    A['chip_june'] = chip('हर साल जून', size=58, bg='#1f6f9a', fg='#f6ecd6', seed=43, tilt=2)
    A['chip_closed'] = chip('3 दिन मंदिर बंद', size=64, bg='#b3261e', fg='#f6ecd6', seed=44, tilt=-2)
    A['chip_folk'] = chip('लोक मान्यता', size=56, bg='#2b3358', fg='#f6ecd6', seed=45, tilt=-2)
    A['chip_redriver'] = chip('लाल जल?', size=70, bg='#c8202e', fg='#f6ecd6', seed=46, tilt=1.5)
    A['chip_day4'] = chip('चौथा दिन', size=66, bg='#f6ecd6', fg='#2b3358', seed=47, tilt=-1.5)
    A['chip_prasad'] = chip('प्रसाद: लाल वस्त्र', size=64, bg='#c8202e', fg='#f6ecd6', seed=48, tilt=2)
    A['chip_lajja'] = chip('लज्जा नहीं…', size=66, bg='#2b3358', fg='#f6ecd6', seed=49, tilt=-2)
    A['h_shakti'] = paper_text('शक्ति!', 220, '#ffd23a', path=FONT_SANS, outline=('#2a0a10', 13))
    A['q1'] = paper_text('क्या आप', 100, '#ffffff', path=FONT_SANS, outline=('#2a0a10', 9))
    A['q2'] = paper_text('अंबुबाची मेले में जाएँगे?', 88, '#ffd23a', path=FONT_SANS, outline=('#2a0a10', 9))
    A['c_jay'] = paper_text('जय माँ कामाख्या', 104, '#ffd23a', path=FONT_SERIF, outline=('#2a0a10', 10))


def new_canvas(sky):
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    A[sky].draw(c, 0, 0)
    return c


def stars(c, t, n=90, seed=0):
    d = ImageDraw.Draw(c)
    r = np.random.default_rng(seed)
    for k in range(n):
        x, y, s = r.uniform(0, W), r.uniform(0, 1150), r.uniform(2, 6)
        a = int(150 + 100 * math.sin(t * 3 + k))
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 240, 200, a))


def rain(c, t, n=220, seed=6, alpha=150):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    r = np.random.default_rng(seed)
    for _ in range(n):
        x0, y0, sp = r.uniform(0, W + 200), r.uniform(0, H), r.uniform(1400, 2000)
        y = (y0 + sp * t) % (H + 60) - 30
        x = x0 - 0.25 * (y - y0) % (W + 200)
        d.line([(x, y), (x - 9, y + 42)], fill=(220, 235, 255, alpha), width=3)
    c.alpha_composite(ov)


def water_glints(c, y0, h, t, seed=0, col=(220, 250, 255), n=22, alpha=200):
    r = np.random.default_rng(seed)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for k in range(n):
        x0, yy, w_, sp = r.uniform(0, W), r.uniform(y0 + 30, y0 + h - 20), r.uniform(30, 80), r.uniform(40, 90)
        x = (x0 + sp * t) % (W + 100) - 50
        a = int(alpha * (0.5 + 0.5 * math.sin(t * 3 + k)))
        d.ellipse((x, yy, x + w_, yy + 6), fill=col + (a,))
    c.alpha_composite(ov)


def birds(c, t, n=4, seed=0, y0=420):
    d = ImageDraw.Draw(c)
    r = np.random.default_rng(seed)
    for k in range(n):
        x = (r.uniform(0, W) + 70 * t) % (W + 200) - 100
        y = y0 + r.uniform(-80, 80) + 10 * math.sin(t * 2 + k)
        f = 14 * math.sin(t * 9 + k * 1.3)
        d.line([(x - 26, y - f), (x, y), (x + 26, y - f)], fill=(40, 30, 50), width=5, joint='curve')


def light_dot(d, x, y, r, a=255):
    d.ellipse((x - r * 2.2, y - r * 2.2, x + r * 2.2, y + r * 2.2), fill=(255, 210, 120, int(a * 0.25)))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 236, 170, a))


# shrine points for the Shakti Peeth scene (x, y on the land)
PEETH = [(130, 1210), (300, 1170), (470, 1230), (640, 1180), (820, 1215), (960, 1170), (210, 1300), (560, 1310), (880, 1300),
         (380, 1260), (740, 1270)]


# ------------------------------------------------------------------ scenes
def s0(t, D):  # A goddess… who bleeds every year!
    c = new_canvas('sky_hook')
    A['hk1'].draw(c, -40, 0)
    rise = ease_out(t / 1.4)
    c = uk.add_glow(c, A['g_hook'], 0.35 + 0.2 * rise + 0.05 * math.sin(t * 5))
    put(c, ('devi', (blink_at(t, 0.8),)), 540, lerp(1260, 1180, rise), 720, alpha=lerp(0.6, 1.0, rise))
    put(c, ('temple1', ()), 540, 1330, lerp(400, 440, ease(t / D)))
    A['hk2'].draw(c, -40, 0)
    sc = 1 + 0.03 * math.sin(t * 6)
    A['h_en1'].draw_center(c, 540, 190, scale=sc)                 # on screen from frame 0
    A['h_en2'].draw_center(c, 540, 310, scale=sc)
    A['h_hi'].draw_center(c, 540, 440)
    return c


def s1(t, D):  # This is Maa Kamakhya's dham, Assam!
    c = new_canvas('sky_day')
    A['far'].draw(c, -40 - 20 * t / D, 0)
    A['nil'].draw(c, -40, 0)
    c = uk.add_glow(c, A['g_temple'], 0.35 + 0.2 * ease(t / 0.6))
    e = ease_back(t / 0.5)
    put(c, ('temple0', ()), 560, 960, lerp(420, 600, e) + 15 * ease(t / D))
    A['river'].draw(c, -40, 0)
    water_glints(c, 1130, 400, t, seed=1)
    pop(A['t_title'], c, 540, 220, t - 0.05, dur=0.3, scale=1 + 0.02 * math.sin(t * 6))
    pop(A['chip_assam'], c, 540, 380, t - 0.45)
    return c


def s2(t, D):  # In Guwahati, on Nilachal hill, by the Brahmaputra
    c = new_canvas('sky_day')
    p = ease(t / D)
    A['far'].draw(c, -40 + 20 * p, 0)
    # city skyline (simple paper boxes) at the left
    d = ImageDraw.Draw(c)
    for k, (x, h) in enumerate(((40, 150), (110, 220), (190, 170), (260, 260), (330, 190))):
        d.rectangle((x, 900 - h, x + 62, 920), fill=(240, 230, 210, 255), outline=(150, 120, 110, 255), width=3)
        for wy in range(int(900 - h) + 20, 900, 40):
            d.rectangle((x + 14, wy, x + 26, wy + 14), fill=(255, 200, 90, 255))
    A['nil'].draw(c, 120 + 30 * p, 60)
    c = uk.add_glow(c, A['g_hill'], 0.25)
    put(c, ('temple0', ()), 700 + 30 * p, 880, 300)
    A['river_wide'].draw(c, -40, 0)
    water_glints(c, 1190, 400, t, seed=2, n=30)
    bx = lerp(-150, 1150, t / D)                                    # a country boat on the river
    d = ImageDraw.Draw(c)
    d.polygon([(bx - 110, 1260), (bx + 110, 1260), (bx + 80, 1290), (bx - 80, 1290)], fill=(110, 60, 30, 255))
    d.polygon([(bx - 60, 1260), (bx - 50, 1225), (bx + 50, 1225), (bx + 60, 1260)], fill=(240, 200, 120, 255))
    birds(c, t, 4, seed=3, y0=420)
    pop(A['chip_city'], c, 230, 620, t - rel('गुवाहाटी', 2))
    pop(A['chip_nil'], c, 720, 420, t - rel('गुवाहाटी', 2) - 0.9)
    pop(A['chip_brahm'], c, 540, 1180 - 60, t - rel('ब्रह्मपुत्र', 2))
    return c


def s3(t, D):  # The legend: after Sati gave up her body, grieving Shiva wandered carrying her
    c = new_canvas('sky_cosmic')
    stars(c, t, seed=3)
    A['cos_hills'].draw(c, -40 - 30 * t / D, 0)
    c = uk.add_glow(c, A['g_shiva'], 0.3 + 0.06 * math.sin(t * 2))
    x = lerp(640, 470, t / D)
    put(c, ('shiva_carry', (blink_at(t, 0.4),)), x, 1340 + 10 * abs(math.sin(t * 2.2)), 1000)
    pop(A['chip_katha'], c, 540, 200, t - 0.1)
    pop(A['chip_sati'], c, 230, 980, t - 0.9)
    return c


def s4(t, D):  # then Vishnu's Sudarshan chakra divided Sati's body into many parts (shown as light)
    c = new_canvas('sky_chakra')
    stars(c, t, 50, seed=4)
    A['land'].draw(c, -40, 0)
    tl = rel('सती का शरीर', 4)
    c = uk.add_glow(c, A['g_vishnu'], 0.4)
    k = 900 / 1300
    vx, vy = 300, 1180
    put(c, ('vishnu', (blink_at(t, 1.1),)), vx, vy, 900)
    hx, hy = vx - 450 * k + C.CHAKRA_AT[0] * k, vy - 900 + C.CHAKRA_AT[1] * k
    fly = clamp((t - tl + 0.4) / 0.7)
    cx, cy = lerp(hx, 780, ease(fly)), lerp(hy, 760, ease(fly)) - 120 * math.sin(math.pi * fly)
    burst = clamp((t - tl - 0.3) / 1.6)
    if burst < 0.2:        # Sati's presence as a glowing lotus-orb of light (her body is never shown cut)
        c = uk.add_glow(c, A['g_orb'], 0.5 + 0.1 * math.sin(t * 6))
        d = ImageDraw.Draw(c)
        light_dot(d, 780, 760, 46 * (1 - burst * 3))
    if burst > 0:
        d = ImageDraw.Draw(c)
        r = np.random.default_rng(7)
        for j in range(26):
            a = r.uniform(0, 2 * math.pi)
            sp = r.uniform(250, 620)
            x = 780 + math.cos(a) * sp * ease_out(burst)
            y = 760 + math.sin(a) * sp * ease_out(burst) * 0.7 + 380 * burst ** 2
            light_dot(d, x, y, r.uniform(7, 14), int(255 * (1 - 0.5 * burst)))
    ch = C.chakra(int(t * 15) % 8)
    s = 230 if fly < 1 else 230
    paste(c, ch.resize((s, s)), cx - s / 2, cy - s / 2)
    pop(A['chip_chakra'], c, 700, 260, t - 0.3)
    return c


def s5(t, D):  # wherever the parts fell, Shakti Peeths arose
    c = new_canvas('sky_dusk')
    A['land'].draw(c, -40, 0)
    A['land2'].draw(c, -40, 0)
    c = uk.add_glow(c, A['g_land'], 0.15 + 0.25 * ease(t / D))
    d = ImageDraw.Draw(c)
    for j, (x, y) in enumerate(PEETH):
        t0 = 0.12 * j
        u = clamp((t - t0) / 0.6)
        if u <= 0:
            continue
        if u < 1:
            light_dot(d, x + (1 - u) * 120, lerp(-40, y - 40, ease(u)), 12)
        else:
            g = ease_out((t - t0 - 0.6) / 0.4)
            put(c, ('temple1', ()), x, y, 90 * g + 1)
            d = ImageDraw.Draw(c)
            light_dot(d, x, y - 100 * g, 8, int(200 * (0.6 + 0.4 * math.sin(t * 5 + j))))
    pop(A['chip_peeth'], c, 540, 320, t - rel('वहाँ शक्तिपीठ', 5))
    return c


def s6(t, D):  # believed: the yoni part fell here… so there is no idol here
    c = new_canvas('sky_dusk')
    stars(c, t, 40, seed=6)
    A['far'].draw(c, -40, 0)
    A['nil_dusk'].draw(c, -40, 0)
    fall = clamp(t / 1.1)
    d = ImageDraw.Draw(c)
    if fall < 1:
        light_dot(d, 540, lerp(-40, 640, ease(fall)), 18)
    g = ease_out((t - 1.0) / 0.8)
    c = uk.add_glow(c, A['g_hill'], 0.6 * g + 0.1)
    if g > 0:
        put(c, ('temple1', ()), 540, lerp(1000, 900, g), 440 * g + 1, alpha=min(1, g * 1.4))
    A['river'].draw(c, -40, 0)
    water_glints(c, 1130, 400, t, seed=6, alpha=140)
    pop(A['chip_lore'], c, 540, 200, t - 0.1)
    pop(A['chip_noidol'], c, 540, 330, t - rel('इसलिए', 6), dur=0.3)
    return c


def s7(t, D):  # in the cave is a stone, over which a natural spring always flows
    c = new_canvas('sky_cave')
    c = uk.add_glow(c, A['g_cave'], 0.45 + 0.08 * math.sin(t * 7) + 0.05 * math.sin(t * 13))
    A['cave'].draw(c, -40, 0)
    put(c, ('shila', ()), 540, 1200, lerp(600, 660, ease(t / D)))
    water_glints(c, 1090, 60, t, seed=7, n=10, alpha=230)
    pop(A['chip_shila'], c, 540, 260, t - 0.2)
    pop(A['chip_spring'], c, 540, 380, t - rel('जिस पर', 7))
    return c


def s8(t, D):  # every June, at the Ambubachi Mela, the temple stays closed for three days
    tc = rel('मंदिर 3 दिन', 8)
    if t < tc - 0.2:
        c = new_canvas('sky_rain')
        A['rain_hills'].draw(c, -40, 0)
        put(c, ('temple1', ()), 540, 1000, 520)
        A['rain_near'].draw(c, -40, 60)
        for k, x in enumerate((150, 360, 720, 930)):
            put(c, ('devotee', (k, blink_at(t, k))), x, 1320, 380)
        rain(c, t)
        pop(A['h_ambu'], c, 540, 220, t - 0.1, dur=0.3)
        pop(A['chip_june'], c, 540, 370, t - 0.4)
        return c
    c = new_canvas('sky_cave')
    c = uk.add_glow(c, A['door_glow'], 0.35)
    u = ease_out((t - tc + 0.2) / 0.7)                                # the doors swing shut
    A['door_l'].draw(c, lerp(-160, 180, u), 420)
    A['door_r'].draw(c, lerp(900, 520, u), 420)
    A['arch'].draw(c, -40, 0)
    if u > 0.95:   # red cloth across the closed doors
        d = ImageDraw.Draw(c)
        d.polygon([(320, 860), (760, 840), (760, 900), (320, 920)], fill=(200, 26, 46, 255), outline=(60, 10, 20, 255))
    rain(c, t, 120, alpha=110)
    pop(A['chip_closed'], c, 540, 260, t - tc, dur=0.3)
    return c


def s9(t, D):  # folk belief: in these days Maa bleeds… and the Brahmaputra's water turns red too!
    tr = rel('और ब्रह्मपुत्र', 9)
    k = ease((t - tr - 0.3) / 1.6)
    c = new_canvas('sky_red' if k > 0.5 else 'sky_dusk')
    A['red_hills'].draw(c, -40, 0)
    put(c, ('temple1', ()), 540, 940, 300)
    A['red_bank'].draw(c, -40, 0)
    over(c, A['river_blue'], 1.0)
    over(c, A['river_red'], k)
    c = uk.add_glow(c, A['g_red'], 0.35 * k)
    water_glints(c, 1160, 500, t, seed=9, col=(255, 220, 220) if k > 0.5 else (220, 250, 255), alpha=170)
    if t < tr:
        put(c, ('devi', (1, False)), 540, 830, 520, alpha=0.55 * ease(t / 0.8))
    pop(A['chip_folk'], c, 540, 220, t - 0.1)
    pop(A['chip_redriver'], c, 540, 350, t - tr - 0.8, dur=0.3)
    return c


def s10(t, D):  # on the 4th day the doors open, and the prasad is… red cloth!
    tp = rel('और प्रसाद', 10)
    c = new_canvas('sky_gold')
    o = ease_out(t / 0.9)
    c = uk.add_glow(c, A['door_glow'], 0.3 + 0.5 * o)
    if t < 1.4:
        A['door_l'].draw(c, lerp(180, -260, o), 420)
        A['door_r'].draw(c, lerp(520, 960, o), 420)
        A['arch'].draw(c, -40, 0)
        pop(A['chip_day4'], c, 540, 260, t - 0.05)
        return c
    A['gold_hills'].draw(c, -40, 0)
    put(c, ('temple1', ()), 540, 1000, 420)
    A['gold_near'].draw(c, -40, -200)
    put(c, ('priest', (blink_at(t), 1)), 540, 1330, 600)
    for k, x in enumerate((160, 920)):
        put(c, ('devotee', (k + 2, blink_at(t, k), True)), x, 1320, 400)
    g = ease_back((t - tp - 0.6) / 0.5)
    if g > 0:
        put(c, ('cloth', ()), 540, 1130 + 12 * math.sin(t * 3), 170 * g + 1)
    pop(A['chip_prasad'], c, 540, 260, t - tp - 0.6, dur=0.3)
    return c


def s11(t, D):  # here, menstruation is not shame… it is seen as Shakti
    ts = rel('शक्ति माना', 11)
    c = new_canvas('sky_gold')
    A['gold_hills'].draw(c, -40, 0)
    g = ease((t - ts) / 0.6)
    c = uk.add_glow(c, A['g_devi'], 0.4 + 0.4 * g)
    put(c, ('devi', (blink_at(t, 0.3), True)), 540, 1180, lerp(700, 760, ease(t / D)))
    for k, x in enumerate((120, 310, 770, 960)):
        put(c, ('devotee', (k, blink_at(t, k * 0.7), t > ts)), x, 1330, 380)
    pop(A['chip_lajja'], c, 540, 220, t - 0.2)
    pop(A['h_shakti'], c, 540, 380, t - ts, dur=0.3, scale=1 + 0.03 * math.sin(t * 6))
    return c


def s12(t, D):  # CTA: will you go to the Ambubachi Mela? / comment Jai Maa Kamakhya, follow for more stories
    c = new_canvas('sky_dusk')
    A['far'].draw(c, -40, 0)
    c = uk.add_glow(c, A['g_cta'], 0.55)
    put(c, ('temple0', ()), 540, 1010, 440)
    A['rain_near'].draw(c, -40, 80)
    for k, x in enumerate((180, 900)):
        put(c, ('devotee', (k, blink_at(t, k), True)), x, 1180, 340)
    pop(A['q1'], c, 540, 230, t - 0.05)
    pop(A['q2'], c, 540, 360, t - 0.3, dur=0.3)
    tb = line_t(13) - B[12]
    pop(A['c_jay'], c, 540, 1120, t - tb, dur=0.3, scale=0.8)
    for key, x, dt in (('b_like', 250, 0.5), ('b_share', 540, 0.75), ('b_follow', 830, 2.4)):
        ts = tb + dt
        pulse = 1 + 0.06 * max(0.0, math.sin((t - ts) * 6)) * math.exp(-max(0.0, t - ts) * 0.6)
        pop(A[key], c, x, 1262, t - ts, dur=0.25, scale=pulse)
    return c


def cover_frame():
    c = new_canvas('sky_hook')
    A['hk1'].draw(c, -40, 0)
    c = uk.add_glow(c, A['g_hook'], 0.7)
    put(c, ('devi', (0,)), 540, 1240, 760)
    put(c, ('temple1', ()), 540, 1500, 520)
    A['hk2'].draw(c, -40, 160)
    A['h_en1'].draw_center(c, 540, 190)
    A['h_en2'].draw_center(c, 540, 310)
    A['h_hi'].draw_center(c, 540, 440)
    chip('माँ कामाख्या | असम', size=64, bg='#f6ecd6', fg='#6b1d10', seed=131, tilt=2).draw_center(c, 540, 1660)
    return c


SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12]
assert len(SCENES) == len(B) - 1, (len(SCENES), B)


def camera(img, k, u):
    if k in (0, len(SCENES) - 1):
        return img
    z = 1.0 + 0.07 * (u if k % 2 == 0 else 1 - u)
    w, h = W / z, H / z
    cx = W / 2 + 25 * math.sin(k * 1.7) * (u - 0.5)
    cy = H / 2 - 30 * (u - 0.5)
    cx = min(max(cx, w / 2), W - w / 2)
    cy = min(max(cy, h / 2), H - h / 2)
    return img.resize((W, H), Image.BICUBIC, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))


def scene_frame(k, t):
    D = B[k + 1] - B[k]
    lt = max(0.0, t - B[k])
    return camera(SCENES[k](lt, D), k, clamp(lt / D))


def key_moments():
    return [(0.6, 540, 700, 0.45), (B[1] + 0.1, 560, 700, 0.6), (cap_t('सती का शरीर') + 0.3, 780, 760, 0.7),
            (cap_t('वहाँ शक्तिपीठ') + 0.2, 540, 1200, 0.3), (B[6] + 1.0, 540, 700, 0.6), (B[7] + 0.2, 540, 1000, 0.3),
            (cap_t('और ब्रह्मपुत्र') + 1.0, 540, 1250, 0.4), (B[10] + 0.4, 540, 900, 0.6),
            (cap_t('और प्रसाद') + 0.6, 540, 900, 0.5), (cap_t('शक्ति माना'), 540, 600, 0.7)]


KINDS = {0: ('sparks', 'petals'), 1: ('petals',), 2: ('petals',), 3: ('sparks',), 4: ('sparks',), 5: ('sparks',),
         6: ('sparks',), 7: ('sparks', 'smoke'), 8: ('sparks',), 9: ('sparks',), 10: ('petals', 'sparks'),
         11: ('petals', 'sparks'), 12: ('petals', 'sparks')}


def finish(img, t):
    k = max(i for i in range(len(SCENES)) if B[i] <= t)
    fl = []
    for tk, x, y, amp in key_moments():
        u = t - tk
        if -0.1 < u < 1.4:
            fl.append((x, y, amp * math.exp(-max(0.0, u) / 0.35) * clamp((u + 0.1) / 0.1)))
    return look.finish(img, t, KINDS.get(k, ('sparks',)), fl, 0.0, seed=k, vivid=True)


def frame(t):
    k = max(i for i in range(len(SCENES)) if B[i] <= t)
    nb = B[k + 1] if k + 1 < len(SCENES) else None
    if nb is not None and t >= nb - TR / 2:
        kp, kn = k, k + 1
    elif k > 0 and t < B[k] + TR / 2:
        kp, kn = k - 1, k
    else:
        img = finish(scene_frame(k, t), t)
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
    img = finish(Image.fromarray(np.uint8(np.clip(out, 0, 255)), 'RGB'), t)
    draw_caption(img, t)
    return img.convert('RGB')


def render_index(i):
    return frame(i / FPS).tobytes()


def main():
    build_assets()
    if sys.argv[1] == 'still':
        os.makedirs(sys.argv[2], exist_ok=True)
        for ts in sys.argv[3:]:
            frame(float(ts)).save(os.path.join(sys.argv[2], f'f_{float(ts):05.2f}.png'))
        return
    if sys.argv[1] == 'cover':
        mk.NO_POPS = True
        c = look.finish(cover_frame(), 0.5, ('sparks', 'petals'), [(540, 800, 0.4)], 0.0, vivid=True)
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

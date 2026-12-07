#!/usr/bin/env python3
"""Seetha Amman Temple (Sita Eliya, Sri Lanka) — three-style mix: 2D cartoon characters (st_chars2d), low-poly 3D
structures (st_struct3d: kovil, Ayodhya mandir), paper-cut backgrounds (paper.py). Timed to the user's own narration
(st_timeline.py, $ST_AUDIO). Hook first: the Sri Lankan stone in Ayodhya → "ये है सीता अम्मन मंदिर!" → story.

usage: seetha.py frames OUT.mp4 | still OUTDIR T... | cover OUT.png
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
sys.path.insert(4, os.path.join(HERE, '..', 'look'))

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import st_timeline as TL
import st_chars2d as C
import st_struct3d as S
import st_test as T
import render as mk
import unakoti as uk
import lepakshi as lp
import look
from paper import (FONT_SANS, FONT_SERIF, H, W, Layer, chip, clamp, ease, ease_back, ease_out, lerp, make_layer,
                   paper_text, paste, sky_bands)

FPS = 15
DUR = TL.DUR
B = TL.scene_bounds()
CAPS = [tuple(c) for c in TL.captions()]
TR = 0.4
pop = mk.pop
LATIN = '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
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
    img = A[fn] if fn in ('kovil', 'mandir') else getattr(C, fn)(*args)
    img = img.resize((max(1, int(img.width * h / img.height)), int(h)), Image.LANCZOS)
    return img.transpose(Image.FLIP_LEFT_RIGHT) if flip else img


def put(c, key, x, y, h, flip=False, alpha=1.0):
    img = sized(key, int(h), flip)
    if alpha < 1:
        img = img.copy()
        img.putalpha(img.getchannel('A').point(lambda v: int(v * alpha)))
    paste(c, img, x - img.width / 2, y - img.height)
    return img


def mist_img(seed, h=420):
    r = np.random.default_rng(seed)
    im = Image.new('L', (W * 2, h), 0)
    d = ImageDraw.Draw(im)
    for _ in range(26):
        x, y = r.uniform(0, W * 2), r.uniform(h * 0.3, h * 0.7)
        d.ellipse((x - r.uniform(160, 340), y - r.uniform(40, 80), x + r.uniform(160, 340), y + r.uniform(40, 80)), fill=150)
    im = im.filter(ImageFilter.GaussianBlur(40))
    m = Image.new('RGBA', im.size, (255, 250, 240, 0))
    m.putalpha(im)
    return m


def build_assets():
    if 'kovil' in A:
        return
    lp.build_assets()
    A.update({k: lp.A[k] for k in ('b_like', 'b_share', 'b_follow')})
    A['kovil'] = S.kovil()
    A['mandir'] = S.mandir()
    A['sky_gold'] = sky_bands(['#ff9a3a', '#ffb04a', '#ffc86a', '#ffd98a', '#ffe6a8'], BANDS, seed=31)
    A['sky_day'] = sky_bands(['#2aa8cf', '#4fc0d8', '#93dbe0', '#f4e0a0', '#ffd08a'], BANDS, seed=32)
    A['sky_fresh'] = sky_bands(['#2aa8cf', '#4fc0d8', '#93dbe0', '#d8f0c0', '#b8e0a0'], BANDS, seed=33)
    A['sky_vatika'] = sky_bands(['#2a1a5a', '#5a2a7a', '#a83a6a', '#e06a4a', '#f59a4a'], BANDS, seed=34)
    A['sky_ring'] = sky_bands(['#1f8fb8', '#3fb0c8', '#ffcf7a', '#ffb05a', '#ff9a4a'], BANDS, seed=35)
    A['sky_fire'] = sky_bands(['#3a0a1a', '#7a1a1a', '#c8321e', '#f0702a', '#ffb03a'], BANDS, seed=36)
    A['sky_night'] = sky_bands(['#0e1640', '#1a2560', '#2a3a7a', '#3a4a8a', '#5a5a9a'], BANDS, seed=37)
    A['sky_dusk'] = sky_bands(['#3a1a6a', '#8a2a7a', '#d8405a', '#f57a3a', '#ffb43a'], BANDS, seed=38)
    # hills / estates
    A['hk1'] = T.hills(3, '#f28a3a', 1040, 40)
    A['hk2'] = T.hills(4, '#d96a2a', 1230, 30)
    A['far'] = T.hills(11, '#5aa46a', 760, 70)
    A['tea'] = T.hills(12, '#3f9a4a', 900, 60, rows='#2e7a36')
    A['near'] = T.hills(13, '#2f8a3a', 1480, 26, rows='#22702c')
    A['tea3a'] = T.hills(51, '#6ab07a', 700, 80)
    A['tea3b'] = T.hills(52, '#4aa04e', 860, 70, rows='#358a3c')
    A['tea3c'] = T.hills(53, '#36903e', 1060, 60, rows='#287a30')
    A['tea3d'] = T.hills(54, '#2a7e32', 1300, 40, rows='#1e6a28')
    A['stream1'] = T.stream(1220)
    A['stream5'] = T.stream(1180, h=300, seed=11)
    A['stream6'] = T.stream(1010, h=320, seed=9)
    A['stream8'] = T.stream(1120, h=300, seed=13)
    A['vat_trees'] = make_layer(W + 80, H, T.ashoka_tree(160, 1300, 1) + T.ashoka_tree(900, 1250, 2), seed=21)
    A['vat_tree'] = make_layer(W + 80, H, T.ashoka_tree(540, 1150, 5), seed=31)
    A['vat_ground'] = T.hills(22, '#3a6a2a', 1180, 30)
    A['ring_ground'] = T.hills(32, '#3f9a4a', 1150, 30)
    A['f_hills'] = T.hills(41, '#3f9a4a', 820, 60, rows='#2e7a36')
    A['rock'] = make_layer(760, 420, [
        {'color': '#7e7268', 'shapes': [('poly', [(0, 420), (60, 120), (260, 20), (560, 40), (740, 200), (760, 420)])]},
        {'color': '#5e544e', 'shapes': [('ellipse', (x - 62, y - 40, x + 62, y + 40)) for x, y in ((260, 190), (470, 250))],
         'shadow': None}], seed=42)
    A['soil_hills'] = T.hills(61, '#5a3a2a', 900, 50)
    r = np.random.default_rng(62)
    A['soil'] = make_layer(W + 80, H, [
        {'color': '#2a1c18', 'shapes': [('poly', [(x, 1060 + 30 * math.sin(x / 130)) for x in range(-40, W + 120, 30)]
                                         + [(W + 120, H + 40), (-40, H + 40)])]},
        {'color': '#3e2a22', 'shapes': [('ellipse', (x - w_, y - w_ * 0.5, x + w_, y + w_ * 0.5)) for x, y, w_ in
                                         [(r.uniform(0, W), r.uniform(1120, 1900), r.uniform(20, 70)) for _ in range(60)]],
         'shadow': (2, 2, 2, 0.3)},
        {'color': '#151010', 'shapes': [('ellipse', (x - 8, y - 5, x + 8, y + 5)) for x, y in
                                         [(r.uniform(0, W), r.uniform(1100, 1900)) for _ in range(120)]], 'shadow': None}], seed=63)
    A['n_hills'] = T.hills(71, '#1f3a4a', 880, 60, rows='#183040')
    A['n_near'] = T.hills(72, '#142a36', 1440, 30)
    A['sea'] = make_layer(W + 80, H, [
        {'color': '#1f8fc4', 'shapes': [('poly', [(x, 1180 + 10 * math.sin(x / 90)) for x in range(-40, W + 120, 30)]
                                         + [(W + 120, H + 40), (-40, H + 40)])]},
        {'color': '#7fd0ef', 'shapes': [('line', [(x, 1240 + 60 * k + 8 * math.sin(x / 60 + k)) for x in range(-40, W + 120, 30)], 5)
                                        for k in range(6)], 'shadow': None, 'grain': False}], seed=81)
    A['isle_l'] = make_layer(500, 300, [{'color': '#3f9a4a', 'shapes': [('poly', [(0, 300), (80, 120), (230, 40), (380, 110), (500, 300)])]},
                                        {'color': '#2e7a36', 'shapes': [('line', [(60 + 20 * k, 260 - 30 * k), (440 - 20 * k, 260 - 30 * k)], 8)
                                                                        for k in range(5)], 'shadow': None}], seed=82)
    A['isle_r'] = make_layer(560, 300, [{'color': '#e8a24a', 'shapes': [('poly', [(0, 300), (60, 150), (280, 90), (500, 150), (560, 300)])]}], seed=83)
    A['mist1'] = mist_img(1)
    A['mist2'] = mist_img(2, 360)
    # glows (full-frame, shared with the workers)
    A['g_hook'] = uk.glow_arr(540, 900, 380, (255, 200, 120))
    A['g_stone'] = uk.glow_arr(540, 1180, 230, (255, 210, 130))
    A['g_kovil'] = uk.glow_arr(540, 980, 330, (255, 210, 130))
    A['g_sita'] = uk.glow_arr(330, 1050, 220, (255, 200, 120))
    A['g_ring'] = uk.glow_arr(540, 1000, 260, (255, 215, 130))
    A['g_marks'] = uk.glow_arr(470, 1050, 200, (255, 200, 110))
    A['g_tea'] = uk.glow_arr(560, 950, 300, (255, 215, 140))
    A['g_fire'] = uk.glow_arr(540, 1000, 520, (255, 120, 40))
    A['g_idols'] = uk.glow_arr(540, 1150, 330, (255, 215, 140))
    A['g_cta'] = uk.glow_arr(540, 820, 360, (255, 205, 120))
    # text
    A['h_ay'] = paper_text('अयोध्या में…', 120, '#ffffff', path=FONT_SANS, outline=('#3a0a0a', 10))
    A['h_sl'] = paper_text('श्रीलंका का पत्थर?', 132, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 11))
    A['t_title'] = paper_text('सीता अम्मन मंदिर', 140, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 11))
    A['chip_place'] = chip('सीता एलिया | नुवारा एलिया, श्रीलंका', size=54, bg='#b3261e', fg='#f6ecd6', seed=12, tilt=-1.5)
    A['chip_lore'] = chip('मान्यता', size=46, bg='#2b3358', fg='#f6ecd6', seed=23, tilt=2)
    A['chip_vatika'] = chip('यही है अशोक वाटिका', size=66, bg='#f39a3c', fg='#2b1a0c', seed=24, tilt=-2)
    A['chip_nuwara'] = chip('नुवारा एलिया', size=70, bg='#f6ecd6', fg='#1e5a2a', seed=25, tilt=-1.5)
    A['chip_tea'] = chip('चाय के बागान', size=58, bg='#2e8b57', fg='#f6ecd6', seed=26, tilt=1.5)
    A['chip_said'] = chip('कहते हैं…', size=46, bg='#2b3358', fg='#f6ecd6', seed=27, tilt=-2)
    A['chip_ring'] = chip('श्रीराम की अंगूठी', size=66, bg='#f6ecd6', fg='#6b1d10', seed=33, tilt=-1.5)
    A['chip_stream'] = chip('पवित्र धारा', size=64, bg='#1f8fb8', fg='#f6ecd6', seed=34, tilt=1.5)
    A['chip_marks'] = chip('हनुमान जी के पदचिह्न?', size=64, bg='#f39a3c', fg='#2b1a0c', seed=43, tilt=-2)
    A['chip_soil'] = chip('काली मिट्टी', size=72, bg='#2a1c18', fg='#ffd23a', seed=44, tilt=1.5)
    A['chip_fire'] = chip('हनुमान जी की आग?', size=60, bg='#c8321e', fg='#f6ecd6', seed=45, tilt=-1.5)
    A['chip_100'] = chip('लगभग 100 साल पहले', size=62, bg='#f6ecd6', fg='#2b3358', seed=46, tilt=-1.5)
    A['chip_idols'] = chip('तीन मूर्तियाँ', size=66, bg='#d9a43b', fg='#2b1a0c', seed=47, tilt=1.5)
    A['h2021'] = paper_text('2021', 220, '#ffd23a', path=FONT_SANS, outline=('#2a0a10', 12))
    A['chip_lanka'] = chip('श्रीलंका', size=50, bg='#2e8b57', fg='#f6ecd6', seed=48, tilt=-2)
    A['chip_ayodhya'] = chip('अयोध्या', size=50, bg='#b3261e', fg='#f6ecd6', seed=49, tilt=2)
    A['chip_mandir'] = chip('राम मंदिर के लिए', size=58, bg='#f6ecd6', fg='#6b1d10', seed=50, tilt=-1)
    A['q1'] = paper_text('क्या आप', 100, '#ffffff', path=FONT_SANS, outline=('#2a0a10', 9))
    A['q2'] = paper_text('अशोक वाटिका जाएँगे?', 96, '#ffd23a', path=FONT_SANS, outline=('#2a0a10', 9))
    A['c_jay'] = paper_text('जय सीता माता', 108, '#ffd23a', path=FONT_SERIF, outline=('#2a0a10', 10))


def new_canvas(sky):
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    A[sky].draw(c, 0, 0)
    return c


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


def draw_mist(c, key, y, t, speed=30, alpha=1.0):
    m = A[key]
    x = -((t * speed) % W)
    if alpha < 1:
        m = m.copy()
        m.putalpha(m.getchannel('A').point(lambda v: int(v * alpha)))
    c.alpha_composite(m, (int(x), int(y)))


def birds(c, t, n=4, seed=0, y0=420):
    d = ImageDraw.Draw(c)
    r = np.random.default_rng(seed)
    for k in range(n):
        x = (r.uniform(0, W) + 70 * t) % (W + 200) - 100
        y = y0 + r.uniform(-80, 80) + 10 * math.sin(t * 2 + k)
        f = 14 * math.sin(t * 9 + k * 1.3)
        d.line([(x - 26, y - f), (x, y), (x + 26, y - f)], fill=(40, 30, 50), width=5, joint='curve')


def tint(c, col, k):
    if k <= 0:
        return c
    ov = Image.new('RGBA', (W, H), col + (int(255 * k),))
    c.alpha_composite(ov)
    return c


# ------------------------------------------------------------------ scenes
def s0(t, D):  # In Ayodhya's Ram temple… a stone from Sri Lanka?
    c = new_canvas('sky_gold')
    ts = rel('श्रीलंका का', 0)
    A['hk1'].draw(c, -40, 0)
    c = uk.add_glow(c, A['g_hook'], 0.25 + 0.05 * math.sin(t * 4))
    put(c, ('mandir', ()), 540, 1230, lerp(600, 660, ease(t / D)))
    A['hk2'].draw(c, -40, 0)
    A['h_ay'].draw_center(c, 540, 230, scale=1 + 0.03 * math.sin(t * 6))
    g = ease_out((t - ts + 0.15) / 0.6)
    if g > 0:
        c = uk.add_glow(c, A['g_stone'], 0.3 * g)
        put(c, ('stone', (1,)), 540, lerp(1700, 1340, g) + 8 * math.sin(t * 3), 360)
        pop(A['h_sl'], c, 540, 390, t - ts, dur=0.3)
    return c


def s1(t, D):  # This is the Seetha Amman temple, Sri Lanka!
    c = new_canvas('sky_day')
    A['far'].draw(c, -40 - 20 * t / D, 0)
    A['tea'].draw(c, -40, 0)
    draw_mist(c, 'mist2', 640, t, 40, 0.7)
    c = uk.add_glow(c, A['g_kovil'], 0.45 + 0.1 * ease(t / 0.6))
    put(c, ('kovil', ()), 560, 1260, lerp(520, 570, ease_out(t / D)))
    A['stream1'].draw(c, -40, 0)
    water_glints(c, 1225, 250, t, seed=1)
    A['near'].draw(c, -40, 0)
    pop(A['t_title'], c, 540, 250, t - 0.05, dur=0.3, scale=1 + 0.02 * math.sin(t * 6))
    pop(A['chip_place'], c, 540, 420, t - 0.45)
    return c


def s2(t, D):  # belief: this is Ashok Vatika, where Ravana held Sita captive
    c = new_canvas('sky_vatika')
    tr = rel('जहाँ रावण', 2)
    A['vat_trees'].draw(c, -40 - 25 * t / D, 0)
    A['vat_ground'].draw(c, -40, 0)
    if t > tr - 0.3:
        e = ease_out((t - tr + 0.3) / 0.6)
        put(c, ('ravana', (blink_at(t),)), lerp(1300, 760, e), 1230, 880)
        c = tint(c, (40, 0, 30), 0.12 * e)
    c = uk.add_glow(c, A['g_sita'], 0.5)
    put(c, ('sita', ('sad', blink_at(t, 1.0), 0)), 300, 1290 + 3 * math.sin(t * 1.5), 520)
    pop(A['chip_lore'], c, 540, 220, t - 0.1)
    pop(A['chip_vatika'], c, 540, 330, t - 0.5)
    return c


def s3(t, D):  # in the hills of Nuwara Eliya, among the tea gardens
    c = new_canvas('sky_fresh')
    p = ease(t / D)
    A['tea3a'].draw(c, -40 + 10 * p, 0)
    draw_mist(c, 'mist1', 560, t, 25, 0.8)
    A['tea3b'].draw(c, -40 + 25 * p - 20, 0)
    c = uk.add_glow(c, A['g_tea'], 0.3)
    put(c, ('kovil', ()), lerp(600, 560, p), 1120, 420)
    A['tea3c'].draw(c, -40 + 45 * p - 40, 0)
    draw_mist(c, 'mist2', 950, t + 7, 45, 0.6)
    A['tea3d'].draw(c, -80 + 70 * p, 0)
    birds(c, t, 4, seed=3, y0=420)
    pop(A['chip_nuwara'], c, 540, 260, t - 0.1)
    pop(A['chip_tea'], c, 540, 400, t - rel('चाय के', 3))
    return c


def s4(t, D):  # it is said, here Hanuman gave Sita Shri Ram's ring
    c = new_canvas('sky_ring')
    tr = rel('श्रीराम की', 4)
    A['vat_tree'].draw(c, -40, 0)
    A['ring_ground'].draw(c, -40, 0)
    gl = ease((t - tr) / 0.5)
    c = uk.add_glow(c, A['g_ring'], 0.35 + 0.4 * gl)
    put(c, ('sita', ('hope' if t > tr - 0.6 else 'sad', blink_at(t), 1 if t > tr - 0.3 else 0)), 290, 1300, 540)
    land = ease_out(t / 0.8)
    if t < 0.8:
        put(c, ('hanuman', (1, 0)), lerp(1250, 800, land), lerp(500, 1250, land), 560, flip=True)
    else:
        put(c, ('hanuman', (0, blink_at(t, 0.5))), 790, 1300, 700, flip=True)
    pop(A['chip_said'], c, 540, 200, t - 0.1)
    pop(A['chip_ring'], c, 540, 310, t - tr, dur=0.3)
    return c


def s5(t, D):  # Sita bathed in this stream by the temple
    c = new_canvas('sky_day')
    A['far'].draw(c, -40, 0)
    A['tea'].draw(c, -60 + 20 * t / D, 0)
    put(c, ('kovil', ()), 820, 1130, 300)
    A['stream5'].draw(c, -40, 0)
    water_glints(c, 1185, 290, t, seed=5, n=28)
    c = uk.add_glow(c, A['g_sita'], 0.3)
    put(c, ('sita', ('calm', blink_at(t), 0)), 320, 1250 + 4 * math.sin(t * 1.4), 480)
    A['near'].draw(c, -40, 60)
    pop(A['chip_stream'], c, 540, 280, t - rel('बहती इस', 5) - 0.6)
    return c


def s6(t, D):  # round marks on the rock: believed to be Hanuman's footprints
    c = new_canvas('sky_fresh')
    th = rel('हनुमान जी के पैरों', 6)
    A['f_hills'].draw(c, -40, 0)
    A['stream6'].draw(c, -40, -150)
    water_glints(c, 865, 310, t, seed=6)
    A['rock'].draw(c, 120, 820)
    pulse = 0.18 + 0.12 * (0.5 + 0.5 * math.sin(t * 5)) * ease((t - 0.3) / 0.5)
    c = uk.add_glow(c, A['g_marks'], pulse * 0.7)
    if t > th - 0.2:
        u = clamp((t - th + 0.2) / 1.6)
        x = lerp(1250, -200, u)
        y = 820 - 220 * math.sin(math.pi * u)
        put(c, ('hanuman', (1, 0)), x, y, 460)
    pop(A['chip_marks'], c, 540, 300, t - 0.4)
    return c


def flames_row(c, t, y, xs, s=0.8):
    for k, x in enumerate(xs):
        fl = mk.flame_layer(t + k * 0.37, s * (0.8 + 0.3 * ((k * 7) % 5) / 4), seed=k + 11)
        fl.draw_center(c, x, y - fl.h / 2 + 40)


def s7(t, D):  # the soil here is black… it is said, from the fire Hanuman lit
    tf = rel('हनुमान जी की लगाई', 7)
    fire = ease((t - tf + 0.3) / 0.6)
    c = new_canvas('sky_fire' if fire > 0.5 else 'sky_dusk')
    A['soil_hills'].draw(c, -40, 0)
    put(c, ('kovil', ()), 760, 960, 240)
    if fire > 0:
        c = uk.add_glow(c, A['g_fire'], 0.6 * fire)
        flames_row(c, t, 1000, range(-40, W + 80, 150), s=0.6 + 0.35 * fire)
        u = clamp((t - tf) / 1.8)
        put(c, ('hanuman', (1, 0)), lerp(-200, 1250, u), 1060 - 120 * math.sin(math.pi * u), 420, flip=True)
    A['soil'].draw(c, -40, 0)
    pop(A['chip_soil'], c, 540, 300, t - 0.3)
    pop(A['chip_fire'], c, 540, 440, t - tf)
    return c


def s8(t, D):  # about 100 years ago, three idols were found in this stream
    c = new_canvas('sky_night')
    ti = rel('इसी धारा में तीन', 8)
    A['n_hills'].draw(c, -40, 0)
    A['stream8'].draw(c, -40, 0)
    c = tint(c, (10, 20, 60), 0.35)
    water_glints(c, 1125, 290, t, seed=8, col=(200, 220, 255), alpha=140)
    g = ease((t - ti) / 1.2)
    c = uk.add_glow(c, A['g_idols'], 0.25 + 0.4 * g)
    for k, x in enumerate((330, 540, 750)):
        e = ease_out((t - ti - 0.35 * k) / 0.7)
        if e > 0:
            put(c, ('idol', (k,)), x, lerp(1500, 1280, e) + 6 * math.sin(t * 2 + k), 300 if k == 1 else 250, alpha=min(1, e * 1.5))
    uk.fireflies(c, t, n=18, seed=8, ymin=500, ymax=1200, col=(255, 230, 150))
    pop(A['chip_100'], c, 540, 280, t - 0.1)
    pop(A['chip_idols'], c, 540, 420, t - ti)
    return c


def s9(t, D):  # and in 2021, a stone from this very stream was taken to Ayodhya!
    c = new_canvas('sky_day')
    ts = rel('इसी धारा का', 9)
    ta = rel('अयोध्या ले', 9)
    A['sea'].draw(c, -40, 0)
    A['isle_l'].draw(c, -30, 960)
    put(c, ('kovil', ()), 230, 1080, 190)
    A['isle_r'].draw(c, 560, 940)
    put(c, ('mandir', ()), 840, 1070, 260)
    pop(A['chip_lanka'], c, 230, 1150, t - 0.2)
    pop(A['chip_ayodhya'], c, 840, 1150, t - 0.35)
    u = ease((t - ts) / max(0.6, ta - ts + 0.9))
    if t > ts - 0.1:
        for k in range(10):          # spark trail
            uu = u - 0.025 * (k + 1)
            if uu > 0:
                x, y = lerp(230, 840, uu), 900 - 380 * math.sin(math.pi * uu)
                d = ImageDraw.Draw(c)
                rr = 14 - k
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 220, 120, 255))
        x, y = lerp(230, 840, u), 900 - 380 * math.sin(math.pi * u)
        put(c, ('stone', (1,)), x, y + 70, 150)
    pop(A['h2021'], c, 540, 300, t - 0.05, dur=0.35, scale=1 + 0.02 * math.sin(t * 6))
    pop(A['chip_mandir'], c, 540, 470, t - ta - 0.4)
    return c


def s10(t, D):  # CTA: will you go to see Ashok Vatika? / write Jai Sita Mata, follow
    c = new_canvas('sky_dusk')
    A['far'].draw(c, -40, 0)
    c = uk.add_glow(c, A['g_cta'], 0.55)
    put(c, ('kovil', ()), 540, 1000, 400)
    A['ring_ground'].draw(c, -40, -100)
    put(c, ('sita', ('joy', blink_at(t), 0)), 230, 1110, 380)
    put(c, ('hanuman', (2, blink_at(t, 1))), 860, 1110, 470, flip=True)
    pop(A['q1'], c, 540, 260, t - 0.05)
    pop(A['q2'], c, 540, 390, t - 0.3, dur=0.3)
    tb = line_t(11) - B[10]
    pop(A['c_jay'], c, 540, 1140, t - tb, dur=0.3, scale=0.8)
    for key, x, dt in (('b_like', 250, 0.5), ('b_share', 540, 0.75), ('b_follow', 830, 1.0)):
        ts = tb + dt
        pulse = 1 + 0.06 * max(0.0, math.sin((t - ts) * 6)) * math.exp(-max(0.0, t - ts) * 0.6)
        pop(A[key], c, x, 1262, t - ts, dur=0.25, scale=pulse)
    return c


def cover_frame():
    c = new_canvas('sky_dusk')
    A['far'].draw(c, -40, 0)
    A['tea'].draw(c, -40, 0)
    c = uk.add_glow(c, A['g_kovil'], 0.7)
    put(c, ('kovil', ()), 540, 1240, 560)
    A['stream1'].draw(c, -40, 0)
    A['near'].draw(c, -40, 0)
    put(c, ('sita', ('calm', 0, 0)), 220, 1560, 420)
    put(c, ('hanuman', (2, 0)), 870, 1560, 520, flip=True)
    A['t_title'].draw_center(c, 540, 240)
    chip('अशोक वाटिका | श्रीलंका', size=58, bg='#b3261e', fg='#f6ecd6', seed=130, tilt=-1.5).draw_center(c, 540, 410)
    chip('यहीं से अयोध्या गया पत्थर!', size=62, bg='#f6ecd6', fg='#6b1d10', seed=131, tilt=2).draw_center(c, 540, 1700)
    return c


SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]
assert len(SCENES) == len(B) - 1, (len(SCENES), B)


def camera(img, k, u):
    if k == len(SCENES) - 1:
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
    return [(cap_t('श्रीलंका का') + 0.3, 540, 1180, 0.5), (B[1] + 0.1, 560, 1000, 0.6),
            (cap_t('श्रीराम की') + 0.1, 560, 1000, 0.7), (cap_t('गोल निशान') + 0.4, 470, 1050, 0.2),
            (cap_t('हनुमान जी की लगाई') + 0.1, 540, 950, 0.6), (cap_t('इसी धारा में तीन') + 0.3, 540, 1180, 0.6),
            (cap_t('अयोध्या ले') + 0.8, 840, 900, 0.7)]


KINDS = {0: ('sparks', 'petals'), 1: ('petals',), 2: ('petals',), 3: ('petals',), 4: ('sparks', 'petals'), 5: ('petals',),
         6: ('sparks',), 7: ('sparks', 'smoke'), 8: ('sparks',), 9: ('sparks',), 10: ('petals', 'sparks')}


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
        c = look.finish(cover_frame(), 0.5, ('sparks', 'petals'), [(540, 1000, 0.4)], 0.0, vivid=True)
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

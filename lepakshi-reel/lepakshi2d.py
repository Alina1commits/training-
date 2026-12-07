#!/usr/bin/env python3
"""Lepakshi REMAKE — new standard style: 2D cartoon people/props (lp_chars2d.py) on paper-cut sets, vivid colour,
free male Kokoro voice (voice2.py / lp2_timeline.py).

usage: lepakshi2d.py frames OUT.mp4 | still OUTDIR T... | cover OUT.png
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
sys.path.insert(3, os.path.join(HERE, '..', 'look'))

import numpy as np
from PIL import Image, ImageDraw

import lp2_timeline as TL
import lepakshi as lp            # the old paper-cut pieces (pillars, hall, cloth, temple, CTA buttons)
import lp_chars2d as C
import render as mk
import unakoti as uk
import look
from lowpoly import rim_light
from paper import (FONT_SANS, FONT_SERIF, H, W, Layer, chip, clamp, ease, ease_back, ease_out, lerp, make_layer,
                   paper_text, paste, rect, sky_bands)

FPS = 15
DUR = TL.DUR
B = TL.scene_bounds()
CAPS = [tuple(c) for c in TL.captions()]
TR = 0.4
GAP = 34
pop = mk.pop
LATIN = '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'

# warm, bright granite for the paper-cut pillars (the old reel's grey looked dull)
lp.GRANITE, lp.G_DARK, lp.G_LIGHT = '#e0a85a', '#a8642e', '#f6d08a'


def cap_t(sub):
    return next(c[0] for c in CAPS if sub in c[2])


def line_t(part, i):
    return TL.line(part, i)['start']


@functools.lru_cache(None)
def caption_layer(i):
    tilt = [-1.2, 0.8, -0.5, 1.1, -0.9, 0.4][i % 6]
    return chip(CAPS[i][2], size=60, seed=500 + i, tilt=tilt, max_w=860, padx=38, pady=20)


def draw_caption(canvas, t):
    for i, (s, e, _) in enumerate(CAPS):
        if s <= t < e:
            a = t - s
            caption_layer(i).draw_center(canvas, W / 2, 1390 + (1 - ease_out(a / 0.2)) * 30,
                                         scale=lerp(0.82, 1.0, ease_back(a / 0.2)))


def blink_at(t, off=0.0):
    return 1 if (t + off) % 3.1 < 0.12 else 0


def sprite(img, h):
    return img.resize((max(1, int(img.width * h / img.height)), int(h)), Image.LANCZOS)


@functools.lru_cache(maxsize=256)
def sized(key, h, flip=False):
    fn, args = key
    img = sprite(getattr(C, fn)(*args), h)
    return img.transpose(Image.FLIP_LEFT_RIGHT) if flip else img


def put(c, key, x, y, h, flip=False, anchor='bottom'):
    img = sized(key, int(h), flip)
    if anchor == 'bottom':
        paste(c, img, x - img.width / 2, y - img.height)
    else:
        paste(c, img, x - img.width / 2, y - img.height / 2)
    return img


A = {}


def build_assets():
    if A:
        return
    lp.build_assets()
    uk.build_assets()
    A.update({k: lp.A[k] for k in ('b_like', 'b_share', 'b_follow', 'cta_bg', 'arrow_up')})
    BANDS = [360, 700, 980, 1160]
    A['sky_day'] = sky_bands(['#0f8fb0', '#26a9c0', '#5cc8c8', '#ffd27a', '#ffe7a8'], BANDS, seed=161)
    A['sky_dusk'] = sky_bands(['#3a0f4a', '#6a1a5a', '#b02a52', '#ec6a3a', '#ffb44a'], BANDS, seed=162)
    A['sky_gold'] = sky_bands(['#b8302e', '#e0602a', '#f59a2a', '#ffc94a', '#ffe9a0'], BANDS, seed=163)
    A['stars'] = uk.A['stars']
    # the mandapa: deep red walls, gold beam, warm floor
    A['hall_bg'] = make_layer(W, H, [
        {'color': '#5a1424', 'shapes': [('poly', rect(0, 0, W, H))], 'shadow': None},
        {'color': '#8a1f2e', 'shapes': [('poly', rect(0, 600, W, 1240))], 'shadow': None},
        {'color': '#c0662e', 'shapes': [('poly', rect(-20, 1240, W + 20, H + 20))], 'shadow': (0, -6, 8, 0.4)},
        {'color': '#d8823a', 'shapes': [('poly', rect(-20, 1240 + k * 90, W + 20, 1244 + k * 90)) for k in range(1, 8)], 'shadow': None},
    ], pad=0, ss=1, seed=162)
    lp.A['hall_bg'] = A['hall_bg']
    lp.A['beam'] = make_layer(W + 80, 130, [{'color': '#a8642e', 'shapes': [('poly', rect(0, 0, W + 80, 90))]},
                                            {'color': '#f2b13a', 'shapes': [('poly', rect(0, 90, W + 80, 120))]}], seed=163)
    lp.A['pillar_big'] = make_layer(220, 780, lp.pillar_items(220, 780, 9), seed=9, ss=1, shadow=(10, 12, 10, 0.55))
    lp.A['g_gap'] = uk.glow_arr(540, 1236, 170, (255, 200, 90))
    A['bould_far'] = lp.boulders_layer(171, '#e8a05a', n=7, y0=200, h=900)
    A['bould_near'] = lp.boulders_layer(172, '#b8602e', n=5, y0=220, h=800)
    A['ground'] = make_layer(W + 80, 700, [{'color': '#d8883a', 'shapes': [('poly', [(x, 40 + 15 * math.sin(x / 120)) for x in range(-40, W + 120, 40)] + [(W + 120, 760), (-40, 760)])]}], seed=173)
    A['rock_top'] = make_layer(W + 80, 900, [{'color': '#8a3a2a', 'shapes': [('poly', lp.rough([(-40, 300), (200, 220), (520, 260), (760, 200), (1120, 280), (1120, 900), (-40, 900)], step=40, amp=6, seed=174))]}], seed=174)
    A['g_rama'] = uk.glow_arr(300, 900, 420, (255, 214, 120))
    A['g_jat'] = uk.glow_arr(700, 1040, 300, (255, 200, 110))
    A['g_naga'] = uk.glow_arr(540, 820, 520, (255, 196, 90))
    A['g_luck'] = uk.glow_arr(540, 1200, 360, (255, 210, 100))
    # text
    A['h1'] = paper_text('खंभे के नीचे से…', 120, '#ffffff', path=FONT_SANS, outline=('#3a0a0a', 10))
    A['h2'] = paper_text('आर-पार!', 190, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 12))
    A['t_title'] = paper_text('लेपाक्षी', 220, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 13))
    A['chip_vb'] = chip('वीरभद्र मंदिर', size=66, bg='#b3261e', fg='#f6ecd6', seed=181, tilt=-1.5)
    A['chip_ap'] = chip('आंध्र प्रदेश', size=56, bg='#f6ecd6', fg='#6b1d10', seed=182, tilt=1.5)
    A['chip_70'] = chip('खंभे', size=60, bg='#f6ecd6', fg='#6b1d10', seed=183, tilt=1)
    A['chip_one'] = chip('एक खंभा… हवा में!', size=64, bg='#1f8f9a', fg='#f6ecd6', seed=184, tilt=-1.5)
    A['chip_luck'] = chip('सौभाग्य!', size=76, bg='#e8892b', fg='#2b1a0c', seed=185, tilt=-2)
    A['chip_lore'] = chip('कहते हैं', size=48, bg='#2b3358', fg='#f6ecd6', seed=186, tilt=2)
    A['chip_brit'] = chip('अंग्रेज़ों का ज़माना', size=60, bg='#f6ecd6', fg='#1d2b5a', seed=187, tilt=-1.5)
    A['chip_shift'] = chip('खंभा खिसक गया!', size=66, bg='#b3261e', fg='#f6ecd6', seed=188, tilt=2)
    A['chip_era'] = chip('16वीं सदी  |  विजयनगर', size=58, bg='#2b3358', fg='#f6ecd6', seed=189, tilt=-1)
    A['chip_bro'] = chip('विरूपण्णा और विरण्णा', size=58, bg='#f6ecd6', fg='#6b1d10', seed=190, tilt=1.2)
    A['chip_belief'] = chip('मान्यता', size=48, bg='#2b3358', fg='#f6ecd6', seed=191, tilt=-2)
    A['chip_le'] = chip('"ले पक्षी" = उठो, पक्षी', size=62, bg='#d9a43b', fg='#2b1a0c', seed=192, tilt=-1.5)
    A['chip_mono'] = chip('एक ही पत्थर से बना', size=58, bg='#2b3358', fg='#f6ecd6', seed=193, tilt=-1)
    A['chip_7'] = chip('सात फन वाला नाग', size=62, bg='#2e8b57', fg='#f6ecd6', seed=194, tilt=1.5)
    A['chip_27'] = chip('लगभग 27 फ़ुट', size=66, bg='#d9a43b', fg='#2b1a0c', seed=195, tilt=1.5)
    A['chip_nandi'] = chip('एक ही पत्थर का नंदी', size=56, bg='#2b3358', fg='#f6ecd6', seed=196, tilt=-1)
    A['q1'] = paper_text('क्या आप भी', 100, '#ffffff', path=FONT_SANS, outline=('#3a0a0a', 9))
    A['q2'] = paper_text('कपड़ा निकालेंगे?', 116, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 10))
    A['c_jay'] = paper_text('जय वीरभद्र', 120, '#ffd23a', path=FONT_SERIF, outline=('#3a0a0a', 10))
    A['pillar_cta'] = make_layer(150, 520, lp.pillar_items(150, 520, 3), seed=3, ss=1)


def new_canvas():
    return Image.new('RGBA', (W, H), (0, 0, 0, 255))


def hall(c, t, gap=GAP, light=0.9, shown=None, shift=0.0):
    c = lp.hall(c, t, hang_gap=0, pillars=7, shown=shown, light=light)
    if shift or gap != 0:
        pass
    return c


def hall_with_pillar(c, t, gap=GAP, light=0.9, shown=None, dx=0.0, rot=0.0):
    """lp.hall draws the big pillar itself; we redraw it ourselves so it can shift/tilt."""
    lp.A['hall_bg'].draw(c, 0, 0)
    floor = 1240
    xs = [540 + (k - 3) * 170 for k in range(7)]
    for k, x in enumerate(xs):
        if (shown is not None and k >= shown) or k == 3:
            continue
        lp.pillar_layer(120, 600, seed=k).draw_center(c, x, floor - 300)
    lp.A['beam'].draw(c, -40, 600)
    ImageDraw.Draw(c).ellipse((440 + dx, floor - 12, 640 + dx, floor + 14), fill=(60, 20, 10, 150))
    if light > 0:
        c = uk.add_glow(c, lp.A['g_gap'], light)
    img = lp.A['pillar_big'].img
    if rot:
        img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
    paste(c, img, 540 + dx - img.width / 2, floor - 390 - gap - img.height / 2)
    return c


def sparkles(c, cx, cy, t, n=10, r=160, col=(255, 236, 150)):
    d = ImageDraw.Draw(c, 'RGBA')
    for k in range(n):
        a = k / n * 2 * math.pi + t * 1.2
        rr = r * (0.6 + 0.4 * math.sin(t * 3 + k))
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.6
        s = 8 + 6 * math.sin(t * 6 + k)
        d.polygon([(x, y - s * 2), (x + s * 0.5, y), (x, y + s * 2), (x - s * 0.5, y)], fill=col + (220,))
        d.polygon([(x - s * 2, y), (x, y + s * 0.5), (x + s * 2, y), (x, y - s * 0.5)], fill=col + (220,))


# ------------------------------------------------------------------ scenes
def zoom_crop(c, z, cx, cy):
    cw, chh = W / z, H / z
    return c.crop((int(cx - cw / 2), int(cy - chh / 2), int(cx + cw / 2), int(cy + chh / 2))).resize((W, H), Image.BICUBIC)


def s0(t, D):  # hook: a cloth passing right under a stone pillar (zoomed on the gap)
    c = new_canvas()
    c = hall_with_pillar(c, t, light=1.0)
    cl = clamp(0.08 + t / 3.6)
    lp.cloth_layer(cl, t).draw(c, 0, 0)
    z = lerp(1.75, 1.55, ease(t / D)); cx, cy = 540, 1060
    c = zoom_crop(c, z, cx, cy)
    hx = lerp(-500, 1100, cl) + 520
    put(c, ('hand', (int(t * 4) % 2,)), (hx + 60 - cx) * z + 540, (1230 - cy) * z + 960, 300, anchor='center')
    A['h1'].draw_center(c, 540, 260, scale=1 + 0.02 * math.sin(t * 4))
    pop(A['h2'], c, 540, 440, t - cap_t('आर-पार') + 0.2, dur=0.3, scale=1 + 0.03 * math.sin(t * 6))
    return c


def s1(t, D):  # This is Lepakshi's Veerabhadra temple!
    c = new_canvas()
    p = ease(t / D)
    A['sky_gold'].draw(c, 0, 0)
    A['bould_far'].draw(c, 0, 700 + 40 * p)
    sc = lerp(0.56, 0.62, p)
    l = lp.temple_build_layer(1.0)
    img = l.img.resize((int(W * sc), int(H * sc)))
    c = uk.add_glow(c, A['g_naga'], 0.35)
    paste(c, img, 540 - img.width / 2, 1010 - img.height * 0.62)
    A['bould_near'].draw(c, 0, 1060 + 80 * p)
    A['ground'].draw(c, -40, 1500 + 60 * p)
    put(c, ('nandi', (blink_at(t),)), 860, 1180 + 30 * p, 170)
    pop(A['t_title'], c, 540, 330, t - 0.05, dur=0.35)
    pop(A['chip_vb'], c, 540, 520, t - 0.4)
    pop(A['chip_ap'], c, 540, 630, t - 0.8)
    return c


def s2(t, D):  # of the 70 pillars, one doesn't fully touch the ground
    c = new_canvas()
    tw = cap_t('ज़मीन को पूरा') - B[2]
    gap = GAP * ease((t - tw) / 0.5)
    shown = int(7 * clamp(t / 1.4)) + 1
    c = hall_with_pillar(c, t, gap=gap, light=0.9 * ease((t - tw) / 0.5), shown=shown)
    n = int(round(lerp(1, 70, ease_out(t / 2.0))))
    paper_text(str(n), 200, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 11)).draw_center(c, 450, 330)
    pop(A['chip_70'], c, 700, 350, t - 0.4)
    zoom = ease((t - tw - 0.5) / 1.2)
    if zoom > 0:
        z = lerp(1.0, 1.7, zoom)
        cx, cy = 540, lerp(960, 1150, zoom)
        cw, chh = W / z, H / z
        c = c.crop((int(cx - cw / 2), int(cy - chh / 2), int(cx + cw / 2), int(cy + chh / 2))).resize((W, H), Image.BICUBIC)
        pop(A['chip_one'], c, 540, 300, t - tw - 1.0)
    if t > tw + 0.4:
        for k, x in enumerate((430, 650)):
            A['arrow_up'].draw_center(c, x, 1310 + 8 * math.sin(t * 8 + k))
    return c


def s3(t, D):  # people pass a cloth under it — belief: it brings good luck
    c = new_canvas()
    c = hall_with_pillar(c, t, light=1.0)
    tl = cap_t('इससे सौभाग्य') - B[3]
    cl = clamp((t - 0.2) / 2.8)
    lp.cloth_layer(cl, t).draw(c, 0, 0)
    # two devotees kneel on either side and hold the cloth's ends
    put(c, ('gopi', (0, 4, blink_at(t), False)), 200, 1330, 560)
    put(c, ('gopi', (3, 5, blink_at(t, 1.3), False)), 880, 1330, 560, flip=True)
    if t > tl:
        c = uk.add_glow(c, A['g_luck'], 0.45 * ease((t - tl) / 0.4))
        sparkles(c, 540, 1160, t, n=12, r=220)
    pop(A['chip_luck'], c, 540, 330, t - tl, dur=0.25)
    return c


def s4(t, D):  # legend: in British times an engineer tried to move it... and it shifted a little
    c = new_canvas()
    ts = cap_t('और खंभा थोड़ा') - B[4]
    heave = 0.5 + 0.5 * math.sin(t * 7)
    shifted = ease((t - ts) / 0.35)
    shake = 9 * math.sin(t * 50) * clamp(1 - abs(t - ts - 0.2) / 0.5)
    c = hall_with_pillar(c, t, light=0.8, dx=22 * shifted + shake, rot=-1.5 * shifted)
    if t < ts:
        bar = sized(('iron_bar', ()), 46)
        bar = bar.rotate(8 + 6 * heave, resample=Image.BICUBIC, expand=True)
        paste(c, bar, 470, 1180 - bar.height / 2)
        put(c, ('engineer', (0, blink_at(t))), 800, 1340, 640)
    else:
        put(c, ('engineer', (1, 0)), 860 + 40 * shifted, 1340 - 30 * math.sin(clamp((t - ts) / 0.4) * math.pi), 640)
        d = ImageDraw.Draw(c, 'RGBA')
        for k in range(10):   # dust puffs from the base
            u = clamp((t - ts) / 1.2)
            x = 540 + (k - 5) * 34 * (1 + u)
            r = 16 + 40 * u
            d.ellipse((x - r, 1230 - 50 * u - r, x + r, 1230 - 50 * u + r), fill=(250, 220, 170, int(170 * (1 - u))))
    pop(A['chip_lore'], c, 540, 230, t - 0.05)
    pop(A['chip_brit'], c, 540, 340, t - 0.3)
    pop(A['chip_shift'], c, 540, 470, t - ts, dur=0.25)
    return c


def s5(t, D):  # built in the 16th century by the brothers Virupanna and Viranna
    c = new_canvas()
    A['sky_day'].draw(c, 0, 0)
    A['bould_far'].draw(c, 0, 640)
    l = lp.temple_build_layer(clamp(t / (D - 1.0)))
    if l:
        l.draw(c, 0, 0)
    A['ground'].draw(c, -40, 1170)
    up = int(t * 5) % 2
    put(c, ('sculptor', (0, up, blink_at(t))), 220, 1330, 520)
    put(c, ('sculptor', (1, 1 - up, blink_at(t, 1.1))), 860, 1330, 520, flip=True)
    if up:
        d = ImageDraw.Draw(c, 'RGBA')
        for x in (330, 750):
            for k in range(5):
                a = k * 1.2 + t * 9
                d.ellipse((x + 30 * math.cos(a) - 5, 1230 + 20 * math.sin(a) - 5, x + 30 * math.cos(a) + 5, 1230 + 20 * math.sin(a) + 5),
                          fill=(255, 220, 120, 230))
    pop(A['chip_era'], c, 540, 300, t - 0.1)
    pop(A['chip_bro'], c, 540, 440, t - (cap_t('विरूपण्णा') - B[5]))
    return c


def s6(t, D):  # belief: wounded Jatayu fell here... Shri Ram said "Le Pakshi!" — rise, O bird
    c = new_canvas()
    A['sky_dusk'].draw(c, 0, 0)
    A['stars'].draw(c, 0, 0)
    A['rock_top'].draw(c, -40, 1060)
    tr = cap_t('और श्रीराम') - B[6]
    tu = cap_t('यानी, उठो') - B[6]
    fall = ease((t - 0.2) / 1.4)
    rise = ease((t - tu + 0.4) / 0.9)
    bx, by = lerp(1000, 720, fall), lerp(200, 1250, fall)
    ra = ease((t - tr + 0.3) / 0.6)
    if ra > 0:
        c = uk.add_glow(c, A['g_rama'], 0.75 * ra)
        put(c, ('rama', (blink_at(t),)), lerp(-200, 290, ra), 1330, 820)
    if rise > 0:
        c = uk.add_glow(c, A['g_jat'], 0.6 * rise)
    img = sized(('jatayu', (round(rise, 1), blink_at(t, 0.6))), 360, False)
    if fall < 1:
        img = img.rotate(-30 * (1 - fall), resample=Image.BICUBIC, expand=True)
    paste(c, img, bx - img.width / 2, by - img.height - 40 * rise)
    if t < tr:
        d = ImageDraw.Draw(c, 'RGBA')
        for k in range(6):   # falling feathers
            u = (t * 0.6 + k / 6) % 1
            x, y = 820 + 120 * math.sin(k * 2 + t * 2), 300 + 900 * u
            d.ellipse((x - 8, y - 18, x + 8, y + 18), fill=(150, 86, 44, int(220 * (1 - u))))
    pop(A['chip_belief'], c, 540, 230, t - 0.05)
    pop(A['chip_le'], c, 540, 350, t - tr - 0.6)
    return c


def s7(t, D):  # nearby: a seven-hooded serpent carved from one stone shades the Shivling
    c = new_canvas()
    p = ease(t / D)
    A['sky_gold'].draw(c, 0, 0)
    A['bould_far'].draw(c, -20 * p, 820)
    A['ground'].draw(c, -40, 1180)
    c = uk.add_glow(c, A['g_naga'], 0.55 + 0.12 * math.sin(t * 3))
    put(c, ('naga_lingam', ()), 540, 1330, lerp(820, 880, p))
    for x in (180, 900):     # diyas
        d = ImageDraw.Draw(c, 'RGBA')
        d.ellipse((x - 40, 1290, x + 40, 1320), fill=(150, 70, 30, 255))
        fl = 1 + 0.15 * math.sin(t * 13 + x)
        d.polygon([(x - 12, 1292), (x, 1292 - 50 * fl), (x + 12, 1292)], fill=(255, 200, 60, 255))
    pop(A['chip_mono'], c, 540, 260, t - 0.1)
    pop(A['chip_7'], c, 540, 380, t - (cap_t('सात फनों') - B[7]))
    return c


def s8(t, D):  # and a Nandi from one stone, about 27 ft long
    c = new_canvas()
    p = ease(t / D)
    A['sky_day'].draw(c, 0, 0)
    A['bould_far'].draw(c, -30 * p, 620)
    A['ground'].draw(c, -40, 1180)
    sc = lerp(1.0, 0.94, p)
    put(c, ('nandi', (blink_at(t, 0.4),)), 560, 1290, 620 * sc)
    pl = C.gopi(2, 0, 0, False)
    put(c, ('gopi', (2, 0, 0, False)), 990, 1300, 250)
    del pl
    a27 = cap_t('लगभग 27') - B[8]
    if t > a27:
        e = ease_out((t - a27) / 0.6)
        x0, x1 = 560 - 470 * sc, 560 + 470 * sc
        d = ImageDraw.Draw(c)
        xe = lerp(x0, x1, e)
        d.line([(x0, 1320), (xe, 1320)], fill=(255, 214, 80, 255), width=9)
        for xx in (x0, xe):
            d.line([(xx, 1296), (xx, 1344)], fill=(255, 214, 80, 255), width=9)
        pop(A['chip_27'], c, 540, 460, t - a27 - 0.1)
    pop(A['chip_nandi'], c, 540, 320, t - 0.1)
    return c


def s9(t, D):  # CTA: back in the glowing hall, cloth passing under the pillar
    c = new_canvas()
    c = hall_with_pillar(c, t, light=0.8)
    lp.cloth_layer(clamp(t / 3.0), t).draw(c, 0, 0)
    c = zoom_crop(c, 1.25, 540, 1000)
    pop(A['q1'], c, 540, 300, t - 0.05)
    pop(A['q2'], c, 540, 420, t - 0.3, dur=0.3)
    tb = line_t('cta', 1) - B[9]
    pop(A['c_jay'], c, 540, 1110, t - tb, dur=0.3, scale=0.9)
    for key, x, dt in (('b_like', 250, 0.4), ('b_share', 540, 0.65), ('b_follow', 830, 0.9)):
        ts = tb + dt
        pulse = 1 + 0.06 * max(0.0, math.sin((t - ts) * 6)) * math.exp(-max(0.0, t - ts) * 0.6)
        pop(A[key], c, x, 1250, t - ts, dur=0.25, scale=pulse)
    return c


def cover_frame():
    c = new_canvas()
    c = hall_with_pillar(c, 0.5, light=1.1)
    lp.cloth_layer(0.55, 0.3).draw(c, 0, 0)
    for x in (430, 650):
        A['arrow_up'].draw_center(c, x, 1310)
    A['t_title'].draw_center(c, 540, 300)
    chip('LEPAKSHI  |  HANGING PILLAR', size=50, bg='#2b3358', fg='#f6ecd6', path=LATIN, seed=230, tilt=-1.5).draw_center(c, 540, 480)
    chip('ज़मीन को छूता ही नहीं!', size=66, bg='#b3261e', fg='#f6ecd6', seed=231, tilt=2).draw_center(c, 540, 1560)
    return c


SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9]
assert len(SCENES) == len(B) - 1, (len(SCENES), B)


def camera(img, k, u):
    if k in (2, len(SCENES) - 1):
        return img
    z = 1.0 + 0.06 * (u if k % 2 == 0 else 1 - u)
    w, h = W / z, H / z
    cx = W / 2 + 22 * math.sin(k * 1.9) * (u - 0.5)
    cy = H / 2 - 26 * (u - 0.5)
    cx = min(max(cx, w / 2), W - w / 2)
    cy = min(max(cy, h / 2), H - h / 2)
    return img.resize((W, H), Image.BICUBIC, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))


def scene_frame(k, t):
    D = B[k + 1] - B[k]
    lt = max(0.0, t - B[k])
    return camera(SCENES[k](lt, D), k, clamp(lt / D))


def key_moments():
    return [(cap_t('आर-पार') + 0.4, 540, 1236, 0.6), (cap_t('इससे सौभाग्य') + 0.2, 540, 1180, 0.8),
            (cap_t('और खंभा थोड़ा') + 0.1, 540, 1230, 0.7), (cap_t('यानी, उठो') + 0.1, 720, 1050, 1.1),
            (B[7] + 0.2, 540, 820, 0.8)]


KINDS = {0: ('sparks',), 1: ('petals',), 2: ('sparks',), 3: ('petals', 'sparks'), 4: ('smoke',), 5: ('sparks',),
         6: ('sparks',), 7: ('smoke', 'sparks'), 8: ('petals',), 9: ('petals', 'sparks')}


def finish(img, t):
    k = max(i for i in range(len(SCENES)) if B[i] <= t)
    fl, bk = [], 0.0
    for tk, x, y, amp in key_moments():
        u = t - tk
        if -0.1 < u < 1.4:
            e = amp * math.exp(-max(0.0, u) / 0.35) * clamp((u + 0.1) / 0.1)
            fl.append((x, y, e))
            bk = max(bk, 0.5 * e if amp > 1.0 else 0.0)
    return look.finish(img, t, KINDS.get(k, ('sparks',)), fl, bk, seed=k, vivid=True)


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
    edge = (H + 80) * (1 - p) - 40 + mk.tear_edge(kn + 70)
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
        for ts in sys.argv[3:]:
            frame(float(ts)).save(os.path.join(sys.argv[2], f'f_{float(ts):05.2f}.png'))
        return
    if sys.argv[1] == 'cover':
        mk.NO_POPS = True
        c = look.finish(cover_frame(), 0.5, ('sparks', 'petals'), [(540, 1236, 0.4)], 0.0, vivid=True)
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

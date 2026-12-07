#!/usr/bin/env python3
"""Gosaikunda (Rasuwa, Nepal) — 2D cartoon characters (gk_chars2d.py) on paper-cut backgrounds (1080x1920).

usage: gosaikunda.py frames OUT.mp4 | still OUTDIR T... | cover OUT.png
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

import gk_timeline as TL
import render as mk
import unakoti as uk
import lepakshi as lp
import look
from lowpoly import lowpoly, rim_light
import gk_chars2d as C2
from paper import (FONT_SANS, FONT_SERIF, H, W, Layer, chip, circle_pts, clamp, ease, ease_back, ease_out, flags_layer,
                   lerp, make_layer, mountain_items, paper_text, paste, rect, sky_bands, cloud_shapes)

FPS = 15
DUR = TL.DUR
B = TL.scene_bounds()
CAPS = [tuple(c) for c in TL.captions()]
TR = 0.4
pop = mk.pop
LATIN = '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'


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


# ------------------------------------------------------------------ the Shiva character (expressive face)
SKIN, SKIN_D, HAIR, NEEL = (78, 138, 214), (52, 104, 186), (40, 24, 30), (22, 40, 140)
SS = 2  # supersample


def _mix(a, b, k):
    return tuple(int(lerp(x, y, k)) for x, y in zip(a, b))


@functools.lru_cache(maxsize=512)
def shiva_img(mood='calm', blue=0.0, blink=0.0, arm=False, bowl=False):
    """2D cartoon Shiva bust, 700x1000, face centre at (350, 330), golden aura behind."""
    fig = C2.shiva(mood, blue, blink, arm, bowl)
    return rim_light(fig, (255, 200, 90), spread=10, blur=12, strength=1.1)


def pilgrim3d(k=0, phase=0, wet=False):
    """2D cartoon pilgrim (328x608, feet at the bottom), walking right or standing in water (seen from behind)."""
    return Layer(C2.pilgrim(k, phase, wet), 0)


def blink_at(t):
    u = (t + 0.7) % 2.9
    return 1.0 if u < 0.12 else 0.0


def draw_shiva(c, cx, cy, s, mood='calm', blue=0.0, t=0.0, arm=False, bowl=False):
    """(cx, cy) = centre of the face."""
    img = shiva_img(mood, round(blue, 1), blink_at(t), arm, bowl)
    if s != 1.0:
        img = img.resize((int(700 * s), int(1000 * s)), Image.BICUBIC)
    bob = 4 * math.sin(t * 2.2) * s
    paste(c, img, cx - 350 * s, cy - 330 * s + bob)


# ------------------------------------------------------------------ pieces
def lake_layer(rx=400, ry=120):
    w, h = 2 * rx + 200, 2 * ry + 160
    cx, cy = w / 2, h / 2
    return make_layer(w, h, [
        {'color': '#b8862a', 'shapes': [('poly', circle_pts(cx, cy + 10, rx + 70, 60, ry + 50))]},
        {'color': '#0fb2b8', 'shapes': [('poly', circle_pts(cx, cy, rx, 60, ry))], 'shadow': (0, -6, 8, 0.35)},
        {'color': '#5fe6dc', 'alpha': 0.85, 'shapes': [('poly', circle_pts(cx - 40, cy - 20, rx * 0.7, 50, ry * 0.55))], 'shadow': None},
        {'color': '#a8e6e0', 'alpha': 0.7, 'shapes': [('poly', rect(cx - 220, cy - 30, cx - 60, cy - 24)), ('poly', rect(cx + 40, cy + 10, cx + 200, cy + 16))], 'shadow': None},
    ], seed=61, ss=2, shadow=(6, 10, 8, 0.4))


def pagoda_items(cx, base, s=1.0):
    """Kumbheshwar: a five-tiered pagoda on a brick plinth."""
    items = [{'color': '#9a4a2c', 'shapes': [('poly', rect(cx - 150 * s, base - 70 * s, cx + 150 * s, base))]}]
    roofs, walls = [], []
    y = base - 70 * s
    for k in range(5):
        hw = (120 - 18 * k) * s
        wall_h = (52 - 4 * k) * s
        walls.append(('poly', rect(cx - hw * 0.7, y - wall_h, cx + hw * 0.7, y)))
        y -= wall_h
        roofs.append(('poly', [(cx - hw - 30 * s, y + 14 * s), (cx + hw + 30 * s, y + 14 * s), (cx + hw * 0.55, y - 34 * s), (cx - hw * 0.55, y - 34 * s)]))
        y -= 30 * s
    items.append({'color': '#7a3a22', 'shapes': walls})
    items.append({'color': '#4a2a1e', 'shapes': roofs})
    items.append({'color': '#e2b04a', 'shapes': [('poly', [(cx - 10 * s, y + 10 * s), (cx + 10 * s, y + 10 * s), (cx, y - 50 * s)])]})
    return items


A = {}


def build_assets():
    if A:
        return
    lp.build_assets()
    A.update({k: lp.A[k] for k in ('b_like', 'b_share', 'b_follow', 'cta_bg', 'c_label')})
    uk.build_assets()
    A['trishul'] = Layer(C2.trishul(), 0)
    A['stars'] = uk.A['stars']
    BANDS = [380, 720, 980, 1180]
    A['sky_night'] = sky_bands(['#2a0f4a', '#4a1a6a', '#8a2a6a', '#d0505a', '#ff9a4a'], BANDS, seed=71)
    A['sky_day'] = sky_bands(['#0f7f9a', '#1fa3b4', '#4fc6c4', '#ffd27a', '#ffe9b0'], BANDS, seed=72)
    A['sky_dawn'] = sky_bands(['#8a1a2a', '#c8402a', '#f07a2a', '#ffb43a', '#ffe08a'], BANDS, seed=73)
    A['sky_sea'] = sky_bands(['#3a0a2a', '#5e1238', '#8a1a3a', '#b8302e', '#e0602a'], BANDS, seed=74)
    A['m_far'] = make_layer(W + 160, 1500, mountain_items(W + 160, 1500, 700, 520, '#f0a070', 31, '#ffd8a0', 600, shade='#d47e58'), seed=31)
    A['m_mid'] = make_layer(W + 160, 1500, mountain_items(W + 160, 1500, 860, 360, '#9a3a4a', 32, '#ffc890', 760, shade='#7e2a3c'), seed=32)
    A['n_far'] = make_layer(W + 160, 1500, mountain_items(W + 160, 1500, 700, 520, '#c06a6a', 31, '#ffd8c0', 600, shade='#a05058'), seed=31)
    A['n_mid'] = make_layer(W + 160, 1500, mountain_items(W + 160, 1500, 860, 360, '#5a1a4a', 32, '#e8a0a0', 760, shade='#4a123c'), seed=32)
    A['shore'] = make_layer(W + 80, 700, [{'color': '#8a3a22', 'shapes': [('poly', [(x, 60 + 30 * math.sin(x / 90) + 12 * math.sin(x / 23)) for x in range(-40, W + 120, 20)] + [(W + 120, 800), (-40, 800)])]}], seed=75)
    A['n_shore'] = make_layer(W + 80, 700, [{'color': '#5a1a2a', 'shapes': [('poly', [(x, 60 + 30 * math.sin(x / 90) + 12 * math.sin(x / 23)) for x in range(-40, W + 120, 20)] + [(W + 120, 800), (-40, 800)])]}], seed=75)
    A['lake'] = lake_layer()
    A['lake_s'] = lake_layer(170, 55)
    A['sea'] = make_layer(W + 80, 900, [{'color': '#1b2c6a', 'shapes': [('poly', [(x, 40 + 18 * math.sin(x / 70)) for x in range(-40, W + 120, 20)] + [(W + 120, 1000), (-40, 1000)])]},
                                         {'color': '#2c48a0', 'shapes': [('poly', [(x, 160 + 20 * math.sin(x / 55 + 1)) for x in range(-40, W + 120, 20)] + [(W + 120, 1000), (-40, 1000)])]}], seed=76)
    A['pot'] = make_layer(260, 260, [{'color': '#8a5a2c', 'shapes': [('ellipse', (20, 60, 240, 260)), ('poly', rect(80, 20, 180, 80))]},
                                     {'color': '#5a3a1c', 'shapes': [('poly', rect(70, 10, 190, 30))]}], seed=77)
    A['pagoda'] = make_layer(420, 640, pagoda_items(210, 620, 1.0), seed=78, ss=2, shadow=(6, 10, 7, 0.45))
    A['pond'] = make_layer(360, 140, [{'color': '#9a4a2c', 'shapes': [('poly', rect(0, 0, 360, 140))]},
                                      {'color': '#2a9aa4', 'shapes': [('poly', rect(20, 18, 340, 122))], 'shadow': (0, -4, 6, 0.4)}], seed=79)
    A['shrine'] = make_layer(120, 160, [{'color': '#f2efe6', 'shapes': [('poly', rect(10, 60, 110, 160))]},
                                        {'color': '#b3261e', 'shapes': [('poly', [(0, 64), (120, 64), (60, 0)])]}], seed=80)
    A['g_lake'] = uk.glow_arr(540, 1180, 380, (90, 220, 220))
    A['g_throat'] = uk.glow_arr(540, 990, 160, (90, 130, 255))
    A['g_flash'] = uk.glow_arr(760, 700, 520, (210, 225, 255))
    # text
    A['t_title'] = paper_text('गोसाइँकुण्ड', 200, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 13))
    A['q_tri'] = paper_text('शिव के त्रिशूल से बनी झील?', 84, '#ffffff', path=FONT_SANS, outline=('#3a0a0a', 9))
    A['chip_lore'] = chip('कथा', size=46, bg='#2b3358', fg='#f6ecd6', seed=82, tilt=2)
    A['chip_lore2'] = chip('मान्यता', size=46, bg='#2b3358', fg='#f6ecd6', seed=83, tilt=-2)
    A['chip_manthan'] = chip('समुद्र मंथन', size=60, bg='#f6ecd6', fg='#1d2b5a', seed=84, tilt=1.5)
    A['chip_visha'] = chip('हलाहल विष', size=66, bg='#2e8b57', fg='#f6ecd6', seed=85, tilt=-1.5)
    A['chip_neel'] = chip('नीलकंठ', size=78, bg='#1c3a96', fg='#f6ecd6', seed=86, tilt=1.5)
    A['chip_strike'] = chip('त्रिशूल का वार!', size=66, bg='#b3261e', fg='#f6ecd6', seed=87, tilt=-2)
    A['chip_place'] = chip('रसुवा, नेपाल', size=62, bg='#f6ecd6', fg='#6b1d10', seed=88, tilt=1.5)
    A['chip_alt'] = chip('लगभग 4,380 मीटर', size=60, bg='#d9a43b', fg='#2b1a0c', seed=89, tilt=-1.5)
    A['chip_janai'] = chip('जनै पूर्णिमा (अगस्त)', size=58, bg='#f6ecd6', fg='#6b1d10', seed=90, tilt=-1)
    A['chip_icy'] = chip('बर्फ़ीला जल', size=60, bg='#1f8f9a', fg='#f6ecd6', seed=96, tilt=-1.5)
    A['chip_frozen'] = chip('लगभग 6 महीने जमी', size=60, bg='#f6ecd6', fg='#1d2b5a', seed=97, tilt=1.5)
    A['chip_river'] = chip('त्रिशूली नदी', size=66, bg='#1f8f9a', fg='#f6ecd6', seed=98, tilt=-1.5)
    A['ice'] = make_layer(1000, 400, [{'color': '#e6f7fa', 'shapes': [('poly', circle_pts(500, 200, 400, 60, 120))]},
                                      {'color': '#bfe9f0', 'alpha': 0.9, 'shapes': [('poly', circle_pts(460, 185, 260, 40, 70))], 'shadow': None}],
                          seed=99, ss=2, shadow=(4, 8, 6, 0.35))
    A['g_ice'] = uk.glow_arr(540, 1000, 420, (200, 240, 255))
    A['n_10k'] = paper_text('10,000+', 190, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 12))
    A['chip_yearly'] = chip('श्रद्धालु हर साल', size=56, bg='#2b3358', fg='#f6ecd6', seed=91, tilt=1.5)
    A['chip_np'] = chip('नेपाल', size=62, bg='#b3261e', fg='#f6ecd6', seed=92, tilt=-2)
    A['chip_in'] = chip('भारत', size=62, bg='#e8892b', fg='#f6ecd6', seed=93, tilt=2)
    A['plus'] = paper_text('+', 100, '#ffffff', path=FONT_SANS, outline=('#3a0a0a', 7))
    A['chip_kumbh'] = chip('कुंभेश्वर मंदिर, पाटन', size=58, bg='#f6ecd6', fg='#6b1d10', seed=94, tilt=-1.5)
    A['chip_lake'] = chip('गोसाइँकुण्ड', size=52, bg='#1f8f9a', fg='#f6ecd6', seed=95, tilt=1.5)
    A['q1'] = paper_text('इतनी ऊँचाई चढ़कर', 96, '#ffffff', path=FONT_SANS, outline=('#3a0a0a', 9))
    A['q2'] = paper_text('डुबकी लगाएँगे?', 108, '#e8892b', path=FONT_SANS, outline=('#6b1d10', 6))
    A['c_har'] = paper_text('हर हर महादेव', 100, '#b3261e', path=FONT_SERIF, shadow=(3, 4, 3, 0.3))


def new_canvas():
    return Image.new('RGBA', (W, H), (0, 0, 0, 255))


def peaks(c, night=False, sky=None, drift=0.0):
    A[sky or ('sky_night' if night else 'sky_day')].draw(c, 0, 0)
    if night:
        A['stars'].draw(c, 0, 0)
    A['n_far' if night else 'm_far'].draw(c, -80 - 40 * drift, 200)
    A['n_mid' if night else 'm_mid'].draw(c, -80 - 80 * drift, 380)


def ripples(c, cx, cy, t, t0, n=3, col=(220, 250, 250, 255), rmax=260):
    d = ImageDraw.Draw(c)
    for k in range(n):
        u = (t - t0 - 0.35 * k) / 1.4
        if 0 < u < 1:
            r = rmax * ease_out(u)
            d.ellipse((cx - r, cy - r * 0.3, cx + r, cy + r * 0.3), outline=col[:3] + (int(255 * (1 - u)),), width=5)


def water_burst(c, cx, base, t, t0, h=700):
    """fountain of water drops rising from the ground"""
    if t < t0:
        return
    d = ImageDraw.Draw(c)
    r = np.random.default_rng(5)
    for k in range(70):
        ph = r.uniform(0, 1)
        u = ((t - t0) * 1.3 + ph) % 1.0
        vx = r.uniform(-1, 1) * 240
        x = cx + vx * u
        y = base - h * (4 * u * (1 - u)) * r.uniform(0.6, 1.0) * min(1, (t - t0) / 0.4)
        rr = r.uniform(7, 15)
        d.ellipse((x - rr, y - rr * 1.3, x + rr, y + rr * 1.3), fill=(150, 225, 240, 230))
    d.polygon([(cx - 40, base), (cx + 40, base), (cx + 14, base - h * 0.8 * min(1, (t - t0) / 0.4)), (cx - 14, base - h * 0.8 * min(1, (t - t0) / 0.4))], fill=(190, 240, 250, 200))


# ------------------------------------------------------------------ scenes
def s0(t, D):  # "Gosaikunda!" ... did you know Shiva made this lake with his trishul?
    c = new_canvas()
    peaks(c, sky='sky_dawn', drift=ease(t / D))
    c = uk.add_glow(c, A['g_lake'], 0.35 + 0.1 * math.sin(t * 3))
    A['shore'].draw(c, -40, 1120)
    A['lake'].draw_center(c, 540, 1180)
    tq = line_t('hook', 1)
    if t < cap_t('शिव ने अपने') + 0.3:
        draw_shiva(c, 540, 780, 0.62, 'calm', 1.0, t)
    td = cap_t('शिव ने अपने') + 0.3
    if t > td:
        u = ease((t - td) / 0.7)
        A['trishul'].draw_center(c, 540, lerp(300, 960, u), scale=0.9, alpha=1 - 0.6 * clamp((t - td - 0.7) / 0.5))
        ripples(c, 540, 1180, t, td + 0.6, rmax=360)
    if t < tq:
        A['q_tri'].draw_center(c, 540, 380, scale=0.98 + 0.02 * math.sin(t * 7))
    else:
        pop(A['t_title'], c, 540, 360, t - tq, dur=0.3, scale=1 + 0.03 * math.sin(t * 7))
        A['q_tri'].draw_center(c, 540, 540)
    return c


def s1(t, D):  # the churning of the ocean: halahal poison; Shiva drinks it
    c = new_canvas()
    td = cap_t('शिव ने पी लिया') - B[1] - 0.2
    if t < td:
        A['sky_sea'].draw(c, 0, 0)
        A['sea'].draw(c, -40, 1080 + 10 * math.sin(t * 3))
        y = lerp(1300, 980, ease_out(t / 1.0))
        d = ImageDraw.Draw(c)
        for k in range(14):  # green poison fumes
            u = (t * 0.8 + k / 14) % 1
            x = 540 + 120 * math.sin(k * 2.1 + t * 2) * u
            r = 30 + 70 * u
            d.ellipse((x - r, y - 120 - 520 * u - r, x + r, y - 120 - 520 * u + r), fill=(70, 190, 80, int(200 * (1 - u))))
        A['pot'].draw_center(c, 540, y)
        pop(A['chip_lore'], c, 540, 260, t - 0.05)
        pop(A['chip_manthan'], c, 540, 370, t - 0.3)
        pop(A['chip_visha'], c, 540, 490, t - (cap_t('हलाहल') - B[1]))
    else:
        A['sky_dawn'].draw(c, 0, 0)
        draw_shiva(c, 540, 700, 1.25, 'drink', 0.0, t, bowl=True)
        A['shore'].draw(c, -40, 1400)
        pop(A['chip_visha'], c, 540, 260, 1.0)
    return c


def s2(t, D):  # his throat turns blue; the burning grows
    c = new_canvas()
    A['sky_dawn'].draw(c, 0, 0)
    blue = ease(t / 1.2)
    tp = cap_t('और जलन') - B[2]
    mood = 'pain' if t > tp else 'calm'
    c = uk.add_glow(c, A['g_throat'], blue * (0.5 + 0.25 * math.sin(t * 9)))
    shake = 6 * math.sin(t * 40) if t > tp else 0
    draw_shiva(c, 540 + shake, 700, 1.25, mood, blue, t)
    A['shore'].draw(c, -40, 1400)
    pop(A['chip_neel'], c, 540, 230, t - 0.5, dur=0.3)
    return c


def s3(t, D):  # he strikes the Himalaya with his trishul; water bursts out
    c = new_canvas()
    tb = cap_t('और पानी की धार') - B[3] - 0.25
    flash = clamp(1 - abs(t - tb) / 0.25)
    peaks(c, sky='sky_dawn')
    A['shore'].draw(c, -40, 1180)
    if flash > 0:
        c = uk.add_glow(c, A['g_flash'], flash * 1.2)
    if t < tb:
        draw_shiva(c, 470, 640, 0.85, 'fierce', 1.0, t, arm=True)
        raise_ = ease_out(t / 0.8)
        A['trishul'].draw_center(c, 752, lerp(780, 540, raise_), scale=0.85)
        pop(A['chip_strike'], c, 540, 230, t - 0.6)
    else:
        draw_shiva(c, 330, 640, 0.75, 'calm', 1.0, t)
        A['trishul'].draw_center(c, 760, 1050, scale=0.85)
        water_burst(c, 760, 1220, t, tb)
    return c


def s3b(t, D):  # it is said Shiva entered this icy water and calmed the poison's burning
    c = new_canvas()
    peaks(c, sky='sky_dawn', drift=0.3 * ease(t / D))
    c = uk.add_glow(c, A['g_lake'], 0.45 + 0.1 * math.sin(t * 2.5))
    A['shore'].draw(c, -40, 1080)
    A['lake'].draw_center(c, 540, 1230, scale=1.55)
    calm = clamp((t - 1.0) / 1.2)
    c = uk.add_glow(c, A['g_throat'], (1 - calm) * (0.45 + 0.2 * math.sin(t * 9)))
    draw_shiva(c, 540, 830 + 8 * math.sin(t * 1.6), 0.95, 'pain' if t < 1.1 else 'serene', 1.0, t)
    # water covers him from the chest down (see-through turquoise), with a bright rim
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    wl = [(x, 1150 + 10 * math.sin(x / 60 + t * 3)) for x in range(-20, W + 40, 20)]
    d.polygon(wl + [(W + 40, H), (-20, H)], fill=(18, 168, 178, 205))
    d.line(wl, fill=(190, 250, 250, 255), width=8)
    c.alpha_composite(ov)
    ripples(c, 540, 1160, t % 1.6, 0.0, n=2, rmax=300)
    # steam: the heat leaving him, fading as he calms
    d = ImageDraw.Draw(c, 'RGBA')
    for k in range(12):
        u = (t * 0.45 + k / 12) % 1
        side = -1 if k % 2 else 1
        x = 540 + side * (230 + 35 * (k // 2) % 140) + 25 * math.sin(t * 2 + k) + side * 90 * u
        r = 22 + 48 * u
        a = int(150 * (1 - u) * (1 - 0.75 * calm))
        d.ellipse((x - r, 1130 - 380 * u - r, x + r, 1130 - 380 * u + r), fill=(250, 250, 255, a))
    pop(A['chip_lore'], c, 540, 240, t - 0.05)
    pop(A['chip_icy'], c, 540, 360, t - (cap_t('बर्फ़ीले') - B[4]))
    return c


def s4(t, D):  # it became Gosaikunda lake: Rasuwa, Nepal, ~4,380 m
    c = new_canvas()
    p = ease(t / D)
    peaks(c, sky='sky_dawn', drift=p)
    lay, x0, y0 = flags_layer((-40, 180), (1120, 300), 100, t, n=16)
    lay.draw(c, x0, y0)
    A['shore'].draw(c, -40, 1100)
    A['lake'].draw_center(c, 540, 1190, scale=lerp(0.9, 1.05, p))
    A['shrine'].draw_center(c, 880, 1080)
    ripples(c, 400, 1190, t % 2.0, 0.0, n=2, rmax=160)
    pop(A['t_title'], c, 540, 470, t - 0.05, dur=0.3, scale=0.8)
    pop(A['chip_place'], c, 540, 640, t - (cap_t('नेपाल के रसुवा') - B[5]))
    pop(A['chip_alt'], c, 540, 760, t - (cap_t('4,380') - B[5]))
    return c


def s4b(t, D):  # frozen for about six months a year ... and the Trishuli river flows out of it
    c = new_canvas()
    tr = cap_t('त्रिशूली') - B[6]
    melt = clamp((t - (tr - 0.9)) / 0.8)
    A['sky_day'].draw(c, 0, 0)
    A['m_far'].draw(c, -80, 120)
    A['m_mid'].draw(c, -80, 300)
    A['shore'].draw(c, -40, 900)
    A['shore'].draw(c, -40, 1520)
    A['lake'].draw_center(c, 540, 1000, scale=0.95)
    if melt < 1:
        c = uk.add_glow(c, A['g_ice'], 0.35 * (1 - melt))
        A['ice'].draw_center(c, 540, 1000, scale=0.95, alpha=1 - melt)
        d = ImageDraw.Draw(c, 'RGBA')
        a = int(220 * (1 - melt))
        for pts in (((380, 960), (450, 1000), (430, 1050)), ((600, 940), (650, 990), (720, 1000)), ((520, 1040), (560, 1070))):
            d.line(pts, fill=(120, 170, 200, a), width=4)
        r = np.random.default_rng(3)          # snow falling
        for k in range(60):
            x0, sp, ph = r.uniform(0, W), r.uniform(90, 170), r.uniform(0, 1)
            y = ((t * sp + ph * H) % H)
            x = x0 + 20 * math.sin(t * 2 + k)
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 255, 255, int(230 * (1 - melt))))
    if melt > 0:   # the river winding down from the lake
        path = C2.chaikin([(560, 1110), (700, 1250), (520, 1400), (330, 1540), (480, 1700), (640, 1820), (600, 1960)], 3, closed=False)
        prog = ease(clamp((t - (tr - 0.6)) / 1.6))
        pts = []
        ns = len(path) - 1
        for k in range(121):
            u = k / 120 * prog
            seg = min(int(u * ns), ns - 1)
            q = u * ns - seg
            pts.append((lerp(path[seg][0], path[seg + 1][0], q), lerp(path[seg][1], path[seg + 1][1], q)))
        d = ImageDraw.Draw(c, 'RGBA')
        if len(pts) > 1:
            d.line(pts, fill=(12, 96, 130, 255), width=80, joint='curve')
            d.line(pts, fill=(26, 176, 200, 255), width=62, joint='curve')
            d.line(pts, fill=(90, 214, 226, 255), width=26, joint='curve')
            for k in range(0, len(pts) - 1, 4):          # glints drifting down the current
                j = (k + int(t * 20)) % max(1, len(pts) - 1)
                x, y = pts[j]
                off = 16 * math.sin(k * 2.3)
                d.ellipse((x + off - 7, y - 3, x + off + 7, y + 3), fill=(235, 252, 255, 200))
    pop(A['chip_frozen'], c, 540, 300, t - (cap_t('छह महीने') - B[6]))
    pop(A['chip_river'], c, 540, 430, t - tr)
    return c

def s5(t, D):  # every Janai Purnima: thousands from Nepal and India walk for days to bathe here
    c = new_canvas()
    tw = cap_t('कई दिन पैदल') - B[7]
    tdip = cap_t('डुबकी लगाने') - B[7]
    if t < tdip - 0.2:
        peaks(c, sky='sky_dawn')
        A['shore'].draw(c, -40, 1040)
        # zig-zag trail of pilgrims climbing
        d = ImageDraw.Draw(c)
        path = [(1100, 1700), (200, 1500), (900, 1320), (300, 1180), (700, 1080)]
        d.line(path, fill=(214, 190, 150, 255), width=26, joint='curve')
        for k in range(9):
            u = ((t * 0.08 + k / 9) % 1)
            seg = min(int(u * 4), 3)
            q = u * 4 - seg
            x = lerp(path[seg][0], path[seg + 1][0], q)
            y = lerp(path[seg][1], path[seg + 1][1], q)
            sc = lerp(0.42, 0.16, u)
            pl = pilgrim3d(k, int(t * 8 + k * 3) % 8)
            img = pl.img.resize((max(1, int(pl.img.width * sc)), max(1, int(pl.img.height * sc))))
            if path[seg + 1][0] < path[seg][0]:
                img = img.transpose(Image.FLIP_LEFT_RIGHT)
            paste(c, img, x - img.width / 2, y - img.height + 10)
        pop(A['chip_janai'], c, 540, 240, t - 0.05)
        pop(A['n_10k'], c, 540, 400, t - 0.5, dur=0.3)
        pop(A['chip_yearly'], c, 540, 530, t - 0.8)
        pop(A['chip_np'], c, 380, 660, t - (cap_t('नेपाल और भारत') - B[7]))
        pop(A['plus'], c, 540, 660, t - (cap_t('नेपाल और भारत') - B[7]) - 0.2)
        pop(A['chip_in'], c, 700, 660, t - (cap_t('नेपाल और भारत') - B[7]) - 0.4)
    else:
        peaks(c)
        A['shore'].draw(c, -40, 1100)
        A['lake'].draw_center(c, 540, 1190, scale=1.05)
        for k, x in enumerate((300, 520, 760)):
            ripples(c, x, 1200, t, tdip + 0.25 * k, n=2, rmax=120)
            pl = pilgrim3d(k, 0, True)
            img = pl.img.resize((int(pl.img.width * 0.3), int(pl.img.height * 0.3)))
            dip = 40 * max(0.0, math.sin((t - tdip - 0.25 * k) * 3))
            crop = img.crop((0, 0, img.width, int(img.height * 0.62)))
            paste(c, crop, x - img.width / 2, 1200 - crop.height + 20 + dip)
        pop(A['n_10k'], c, 540, 400, 1.0, scale=0.7)
    return c


def s6(t, D):  # belief: this lake's water reaches the Kumbheshwar pond in Patan
    c = new_canvas()
    A['sky_day'].draw(c, 0, 0)
    A['m_far'].draw(c, 60, -60)
    A['lake_s'].draw_center(c, 840, 640)
    A['shore'].draw(c, -40, 1040)
    A['pagoda'].draw_center(c, 330, 900, scale=0.85)
    A['pond'].draw_center(c, 330, 1250)
    # dotted path of water from the lake down to the pond
    d = ImageDraw.Draw(c)
    path = [(840, 680), (900, 820), (760, 980), (600, 1100), (470, 1210), (420, 1240)]
    prog = ease((t - 0.8) / 2.4)
    total = len(path) - 1
    for k in range(60):
        u = k / 60
        if u > prog:
            break
        seg = min(int(u * total), total - 1)
        q = u * total - seg
        x = lerp(path[seg][0], path[seg + 1][0], q)
        y = lerp(path[seg][1], path[seg + 1][1], q)
        r = 8 + 3 * math.sin(t * 6 - k * 0.5)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(60, 190, 210, 255))
    if prog >= 1:
        ripples(c, 330, 1250, t, 0.8 + 2.4, n=3, rmax=150)
    pop(A['chip_lore2'], c, 540, 230, t - 0.05)
    pop(A['chip_lake'], c, 840, 520, t - 0.3)
    pop(A['chip_kumbh'], c, 540, 340, t - (cap_t('कुंभेश्वर') - B[8]))
    return c


def s7(t, D):  # CTA: will you climb this high and take a dip?
    c = new_canvas()
    A['cta_bg'].draw(c, 0, 0)
    pop(A['q1'], c, 540, 380, t - 0.05)
    pop(A['q2'], c, 540, 500, t - 0.3, dur=0.3)
    tb = line_t('cta', 1) - B[9]
    if t > 0.4:
        draw_shiva(c, 540, 720, 0.5, 'smile' if t > tb else 'calm', 1.0, t)
    pop(A['c_har'], c, 540, 1140, t - tb, dur=0.3, scale=0.85)
    for key, x, dt in (('b_like', 250, 0.4), ('b_share', 540, 0.65), ('b_follow', 830, 0.9)):
        ts = tb + dt
        pulse = 1 + 0.06 * max(0.0, math.sin((t - ts) * 6)) * math.exp(-max(0.0, t - ts) * 0.6)
        pop(A[key], c, x, 1240, t - ts, dur=0.25, scale=pulse)
    return c


def cover_frame():
    c = new_canvas()
    peaks(c, sky='sky_dawn')
    c = uk.add_glow(c, A['g_lake'], 0.45)
    A['shore'].draw(c, -40, 1120)
    A['lake'].draw_center(c, 540, 1180)
    draw_shiva(c, 540, 760, 0.62, 'calm', 1.0, 0.5)
    A['q_tri'].draw_center(c, 540, 330, scale=1.0)
    A['t_title'].draw_center(c, 540, 1500, scale=0.85)
    chip('GOSAIKUNDA  |  NEPAL', size=50, bg='#2b3358', fg='#f6ecd6', path=LATIN, seed=130, tilt=-1.5).draw_center(c, 540, 1660)
    return c


SCENES = [s0, s1, s2, s3, s3b, s4, s4b, s5, s6, s7]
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


def key_moments():
    td = cap_t('शिव ने अपने') + 0.3 + 0.65             # trishul hits the lake
    tb = cap_t('और पानी की धार') - 0.25               # the strike
    return [(td, 540, 1180, 1.15), (tb, 760, 1000, 1.05), (B[4] + 1.4, 540, 900, 0.6), (B[5] + 0.1, 540, 1150, 0.8), (cap_t('त्रिशूली') - 0.3, 560, 1110, 0.6), (B[8] + 3.2, 330, 1250, 0.7)]


KINDS = {0: ('sparks',), 1: ('smoke',), 2: ('sparks', 'smoke'), 3: ('sparks',), 4: ('sparks',), 5: ('petals', 'sparks'),
         6: (), 7: ('petals',), 8: ('sparks',), 9: ('petals', 'sparks')}


def finish(img, t):
    k = max(i for i in range(len(SCENES)) if B[i] <= t)
    fl, bk = [], 0.0
    for tk, x, y, amp in key_moments():
        u = t - tk
        if -0.1 < u < 1.4:
            e = amp * math.exp(-max(0.0, u) / 0.35) * clamp((u + 0.1) / 0.1)
            fl.append((x, y, e))
            bk = max(bk, 0.5 * e if amp > 1.1 else 0.0)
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
    edge = (H + 80) * (1 - p) - 40 + mk.tear_edge(kn + 60)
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
        c = cover_frame()
        c = look.finish(c, 0.5, ('sparks', 'petals'), [(540, 560, 0.35)], 0.0, vivid=True)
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

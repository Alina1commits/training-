#!/usr/bin/env python3
"""Test stills for the Seetha Amman reel: 2D cartoon characters (st_chars2d) + low-poly structures (st_struct3d)
+ paper-cut backgrounds (paper.py). usage: st_test.py OUTDIR"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, '..', 'muktinath-reel'))
sys.path.insert(2, os.path.join(HERE, '..', 'unakoti-reel'))
sys.path.insert(3, os.path.join(HERE, '..', 'look'))

import numpy as np
from PIL import Image

import look
import st_chars2d as C
import st_struct3d as S
import unakoti as uk
from paper import FONT_SANS, H, W, chip, make_layer, paper_text, paste, rect, sky_bands

BANDS = [380, 720, 980, 1180]


def put(c, img, x, y, h, flip=False):
    img = img.resize((max(1, int(img.width * h / img.height)), int(h)), Image.LANCZOS)
    if flip:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    paste(c, img, x - img.width / 2, y - img.height)


def hills(seed, color, y0, amp, freq=1.0, rows=None, h=H + 60):
    r = np.random.default_rng(seed)
    ph = r.uniform(0, 6)
    f = lambda x: y0 + amp * math.sin(x / 300 * freq + ph) + amp * 0.35 * math.sin(x / 110 + ph * 2)
    pts = [(x, f(x)) for x in range(-40, W + 120, 30)]
    items = [{'color': color, 'shapes': [('poly', pts + [(W + 120, h + 40), (-40, h + 40)])]}]
    if rows:   # tea-bush rows following the slope
        lines = []
        for k in range(1, 14):
            lines.append(('line', [(x, f(x) + 34 * k + 6 * math.sin(x / 50 + k)) for x in range(-40, W + 120, 24)], 9))
        items.append({'color': rows, 'shapes': lines, 'shadow': (2, 3, 2, 0.25), 'grain': False})
    return make_layer(W + 80, h, items, seed=seed)


def stream(y, h=260, seed=7):
    """water band whose top edge is at canvas y; drawn with .draw(c, -40, 0)"""
    r = np.random.default_rng(seed)
    top = [(x, y + 18 * math.sin(x / 140)) for x in range(-40, W + 80, 40)]
    bot = [(x, y + h + 22 * math.sin(x / 170 + 1)) for x in range(W + 80, -80, -40)]
    rocks = [('ellipse', (x - rw, y + h * 0.5 - rh + yo, x + rw, y + h * 0.5 + rh + yo))
             for x, rw, rh, yo in [(r.uniform(0, W), r.uniform(50, 110), r.uniform(26, 44), r.uniform(-60, 80)) for _ in range(7)]]
    glints = [('ellipse', (x, y + yy, x + r.uniform(30, 70), y + yy + 7)) for x, yy in
              [(r.uniform(0, W), r.uniform(30, h - 30)) for _ in range(16)]]
    return make_layer(W + 80, H, [
        {'color': '#1fa3c4', 'shapes': [('poly', top + bot)]},
        {'color': '#7fdcef', 'shapes': glints, 'shadow': None, 'grain': False},
        {'color': '#8c8a96', 'shapes': rocks}], seed=seed)


def ashoka_tree(x0, h, seed):
    r = np.random.default_rng(seed)
    trunk = [('poly', [(x0 - 18, 0 + h), (x0 + 18, h), (x0 + 10, h * 0.35), (x0 - 10, h * 0.35)])]
    leaves = [('ellipse', (x0 + dx - 110, h * 0.35 + dy - 70, x0 + dx + 110, h * 0.35 + dy + 70))
              for dx, dy in [(r.uniform(-140, 140), r.uniform(-260, 40)) for _ in range(9)]]
    flowers = [('ellipse', (x0 + dx - 12, h * 0.3 + dy - 12, x0 + dx + 12, h * 0.3 + dy + 12))
               for dx, dy in [(r.uniform(-200, 200), r.uniform(-300, 60)) for _ in range(26)]]
    return [{'color': '#7a3a1e', 'shapes': trunk}, {'color': '#2f8a3a', 'shapes': leaves},
            {'color': '#ff8a1e', 'shapes': flowers, 'shadow': (2, 2, 2, 0.3)}]


def caption(c, text):
    chip(text, size=60, seed=401, tilt=-0.8, max_w=860, padx=38, pady=20).draw_center(c, W / 2, 1390)


def base(sky):
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    sky_bands(sky, BANDS, seed=31).draw(c, 0, 0)
    return c


def t1_hook():   # A stone from Sri Lanka… in Ayodhya's Ram temple?
    c = base(['#ff9a3a', '#ffb04a', '#ffc86a', '#ffd98a', '#ffe6a8'])
    hills(3, '#f28a3a', 1040, 40).draw(c, -40, 0)
    c = uk.add_glow(c, uk.glow_arr(540, 900, 380, (255, 200, 120)), 0.5)
    put(c, S.mandir(), 540, 1230, 640)
    hills(4, '#d96a2a', 1230, 30).draw(c, -40, 0)
    put(c, C.stone(), 540, 1330, 300)
    paper_text('अयोध्या में…', 120, '#ffffff', path=FONT_SANS, outline=('#3a0a0a', 10)).draw_center(c, 540, 230)
    paper_text('श्रीलंका का पत्थर?', 132, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 11)).draw_center(c, 540, 390)
    c = look.finish(c, 0.5, ('sparks', 'petals'), [(540, 1200, 0.25)], 0.0, vivid=True)
    caption(c, 'अयोध्या के राम मंदिर में…')
    return c


def t2_title():  # This is the Seetha Amman temple, Sri Lanka!
    c = base(['#2aa8cf', '#4fc0d8', '#93dbe0', '#f4e0a0', '#ffd08a'])
    hills(11, '#5aa46a', 760, 70).draw(c, -40, 0)                     # misty far hills
    hills(12, '#3f9a4a', 900, 60, rows='#2e7a36').draw(c, -40, 0)     # tea estate
    c = uk.add_glow(c, uk.glow_arr(540, 980, 330, (255, 210, 130)), 0.45)
    put(c, S.kovil(), 560, 1260, 560)
    stream(1220).draw(c, -40, 0)
    hills(13, '#2f8a3a', 1480, 26, rows='#22702c').draw(c, -40, 0)
    paper_text('सीता अम्मन मंदिर', 140, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 11)).draw_center(c, 540, 250)
    chip('सीता एलिया | नुवारा एलिया, श्रीलंका', size=54, bg='#b3261e', fg='#f6ecd6', seed=12, tilt=-1.5).draw_center(c, 540, 420)
    c = look.finish(c, 0.5, ('petals',), [], 0.0, vivid=True)
    caption(c, 'ये है सीता अम्मन मंदिर, श्रीलंका!')
    return c


def t3_vatika():  # belief: this is Ashok Vatika, where Ravana held Sita captive
    c = base(['#2a1a5a', '#5a2a7a', '#a83a6a', '#e06a4a', '#f59a4a'])
    make_layer(W + 80, H, ashoka_tree(160, 1300, 1) + ashoka_tree(900, 1250, 2), seed=21).draw(c, -40, 0)
    hills(22, '#3a6a2a', 1180, 30).draw(c, -40, 0)
    put(c, C.ravana(), 760, 1230, 880)
    c = uk.add_glow(c, uk.glow_arr(330, 1050, 220, (255, 200, 120)), 0.5)
    put(c, C.sita('sad'), 300, 1290, 520)
    chip('मान्यता', size=46, bg='#2b3358', fg='#f6ecd6', seed=23, tilt=2).draw_center(c, 540, 220)
    chip('यही है अशोक वाटिका', size=66, bg='#f39a3c', fg='#2b1a0c', seed=24, tilt=-2).draw_center(c, 540, 330)
    c = look.finish(c, 0.5, ('petals',), [], 0.0, vivid=True)
    caption(c, 'जहाँ रावण ने माता सीता को क़ैद रखा।')
    return c


def t4_ring():   # it is said, here Hanuman gave Sita Shri Ram's ring
    c = base(['#1f8fb8', '#3fb0c8', '#ffcf7a', '#ffb05a', '#ff9a4a'])
    make_layer(W + 80, H, ashoka_tree(540, 1150, 5), seed=31).draw(c, -40, 0)
    hills(32, '#3f9a4a', 1150, 30).draw(c, -40, 0)
    c = uk.add_glow(c, uk.glow_arr(540, 1000, 260, (255, 215, 130)), 0.7)
    put(c, C.sita('hope', arm=1), 290, 1300, 540)
    put(c, C.hanuman(0), 790, 1300, 700, flip=True)
    chip('श्रीराम की अंगूठी', size=66, bg='#f6ecd6', fg='#6b1d10', seed=33, tilt=-1.5).draw_center(c, 540, 300)
    c = look.finish(c, 0.5, ('sparks', 'petals'), [(560, 1000, 0.6)], 0.0, vivid=True)
    caption(c, 'यहीं हनुमान जी ने सीता माता को, श्रीराम की अंगूठी दी।')
    return c


def t5_footprints():  # round marks on the rock: believed to be Hanuman's footprints
    c = base(['#2aa8cf', '#4fc0d8', '#93dbe0', '#d8f0c0', '#b8e0a0'])
    hills(41, '#3f9a4a', 820, 60, rows='#2e7a36').draw(c, -40, 0)
    stream(1010, h=320, seed=9).draw(c, -40, 0)
    rock = make_layer(760, 420, [{'color': '#7e7268', 'shapes': [('poly', [(0, 420), (60, 120), (260, 20), (560, 40), (740, 200), (760, 420)])]},
                                 {'color': '#5e544e', 'shapes': [('ellipse', (x - 62, y - 40, x + 62, y + 40)) for x, y in ((260, 190), (470, 250))],
                                  'shadow': None}], seed=42)
    rock.draw(c, 120, 1000)
    c = uk.add_glow(c, uk.glow_arr(470, 1230, 200, (255, 200, 110)), 0.25)
    put(c, C.hanuman(1), 860, 860, 520)
    chip('हनुमान जी के पदचिह्न?', size=64, bg='#f39a3c', fg='#2b1a0c', seed=43, tilt=-2).draw_center(c, 540, 300)
    c = look.finish(c, 0.5, ('sparks',), [(400, 1230, 0.15)], 0.0, vivid=True)
    caption(c, 'हनुमान जी के पैरों के निशान माने जाते हैं!')
    return c


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    fs = []
    for k, fn in enumerate((t1_hook, t2_title, t3_vatika, t4_ring, t5_footprints), 1):
        f = os.path.join(out, f'test_{k}_{fn.__name__[3:]}.png')
        fn().convert('RGB').save(f)
        fs.append(f)
    sheet = Image.new('RGB', (5 * 432, 768))
    for i, f in enumerate(fs):
        sheet.paste(Image.open(f).resize((432, 768)), (i * 432, 0))
    sheet.save(os.path.join(out, 'sheet.png'))

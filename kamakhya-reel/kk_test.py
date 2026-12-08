#!/usr/bin/env python3
"""Test stills for the Kamakhya reel: 2D cartoon characters (kk_chars2d) + low-poly temple (kk_struct3d)
+ paper-cut backgrounds. usage: kk_test.py OUTDIR"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, '..', 'muktinath-reel'))
sys.path.insert(2, os.path.join(HERE, '..', 'unakoti-reel'))
sys.path.insert(3, os.path.join(HERE, '..', 'seetha-reel'))
sys.path.insert(4, os.path.join(HERE, '..', 'look'))

import numpy as np
from PIL import Image, ImageDraw

import look
import kk_chars2d as C
import kk_struct3d as S
import unakoti as uk
from paper import FONT_SANS, H, W, chip, make_layer, paper_text, paste, sky_bands
from st_test import hills, put, stream

LATIN = '/usr/share/fonts/truetype/noto/NotoSans-Black.ttf'
if not os.path.exists(LATIN):
    LATIN = '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
BANDS = [380, 720, 980, 1180]


def base(cols, seed=31):
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    sky_bands(cols, BANDS, seed=seed).draw(c, 0, 0)
    return c


def caption(c, text):
    chip(text, size=60, seed=401, tilt=-0.8, max_w=860, padx=38, pady=20).draw_center(c, W / 2, 1390)


def stars(c, n=90, seed=0):
    d = ImageDraw.Draw(c)
    r = np.random.default_rng(seed)
    for _ in range(n):
        x, y, s = r.uniform(0, W), r.uniform(0, 1100), r.uniform(2, 6)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 240, 200, int(r.uniform(120, 255))))


def nilachal(seed=5, col='#2f7a4a', y0=980):
    """Nilachal hill: a broad green dome-shaped hill"""
    pts = [(x, y0 - 330 * max(0.0, 1 - ((x - 540) / 720) ** 2) ** 0.8 + 12 * math.sin(x / 70)) for x in range(-40, W + 120, 30)]
    return make_layer(W + 80, H, [{'color': col, 'shapes': [('poly', pts + [(W + 120, H + 40), (-40, H + 40)])]},
                                  {'color': '#3f9a5a', 'shapes': [('ellipse', (x - 70, y - 40, x + 70, y + 40)) for x, y in
                                                                  [(150 + 120 * k, y0 - 120 + 40 * math.sin(k)) for k in range(7)]],
                                   'shadow': (2, 2, 2, 0.25)}], seed=seed)


def river(y, col='#1f9fc8', seed=9):
    top = [(x, y + 14 * math.sin(x / 150)) for x in range(-40, W + 120, 40)]
    return make_layer(W + 80, H, [{'color': col, 'shapes': [('poly', top + [(W + 120, H + 40), (-40, H + 40)])]},
                                  {'color': '#8fe0f4', 'shapes': [('line', [(x, y + 50 + 70 * k + 8 * math.sin(x / 60 + k))
                                                                            for x in range(-40, W + 120, 30)], 5) for k in range(5)],
                                   'shadow': None, 'grain': False}], seed=seed)


def fin(c, kinds=('sparks',), fl=()):
    return look.finish(c, 0.7, kinds, list(fl), 0.0, seed=1, vivid=True)


def t_hook():
    c = base(['#3a0a2a', '#7a1430', '#c8282e', '#f0602a', '#ffa03a'])
    hills(3, '#8a1e3a', 1060, 40).draw(c, -40, 0)
    c = uk.add_glow(c, uk.glow_arr(540, 760, 420, (255, 150, 90)), 0.55)
    put(c, C.devi(), 540, 1180, 720)
    put(c, S.temple(1), 540, 1330, 440)
    hills(4, '#5a0e2a', 1270, 30).draw(c, -40, 0)
    c = fin(c, ('sparks', 'petals'), [(540, 700, 0.4)])
    paper_text('THE GODDESS', 104, '#ffffff', path=LATIN, outline=('#2a0a10', 10)).draw_center(c, 540, 190)
    paper_text('WHO BLEEDS', 128, '#ffd23a', path=LATIN, outline=('#2a0a10', 11)).draw_center(c, 540, 310)
    chip('वो देवी, जो रजस्वला होती हैं', size=62, bg='#b3261e', fg='#f6ecd6', seed=12, tilt=-1.5).draw_center(c, 540, 440)
    caption(c, 'एक देवी… जो हर साल रजस्वला होती हैं!')
    return c


def t_title():
    c = base(['#2aa8cf', '#4fc0d8', '#93dbe0', '#f4e0a0', '#ffd08a'])
    hills(11, '#5aa46a', 760, 70).draw(c, -40, 0)
    nilachal().draw(c, -40, 0)
    c = uk.add_glow(c, uk.glow_arr(540, 700, 330, (255, 210, 130)), 0.45)
    put(c, S.temple(0), 560, 960, 600)
    river(1120).draw(c, -40, 0)
    c = fin(c, ('petals',), [(540, 560, 0.5)])
    paper_text('माँ कामाख्या धाम', 132, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 11)).draw_center(c, 540, 220)
    chip('नीलाचल पहाड़ी | गुवाहाटी, असम', size=54, bg='#b3261e', fg='#f6ecd6', seed=13, tilt=-1.5).draw_center(c, 540, 380)
    chip('ब्रह्मपुत्र', size=50, bg='#1f6f9a', fg='#f6ecd6', seed=14, tilt=2).draw_center(c, 820, 1200)
    caption(c, 'ये है माँ कामाख्या का धाम, असम!')
    return c


def t_shiva():
    c = base(['#0a0a2a', '#1a1450', '#3a1e6a', '#6a2a7a', '#a83a6a'])
    stars(c, seed=3)
    hills(21, '#2a1a4a', 1250, 40).draw(c, -40, 0)
    c = uk.add_glow(c, uk.glow_arr(540, 900, 420, (150, 180, 255)), 0.35)
    put(c, C.shiva_carry(), 540, 1330, 1000)
    c = fin(c, ('sparks',))
    chip('कथा', size=48, bg='#2b3358', fg='#f6ecd6', seed=23, tilt=2).draw_center(c, 540, 200)
    caption(c, 'शोक में डूबे शिव, उनका शरीर लेकर घूमने लगे।')
    return c


def t_chakra():
    c = base(['#1a1450', '#3a1e6a', '#8a2a7a', '#e0603a', '#ffb03a'])
    stars(c, 50, seed=4)
    land = hills(31, '#3f7a3a', 1150, 50)
    land.draw(c, -40, 0)
    c = uk.add_glow(c, uk.glow_arr(330, 600, 330, (255, 210, 120)), 0.4)
    put(c, C.vishnu(), 330, 1180, 900)
    k = 900 / 1300
    cx, cy = 330 - 450 * k + C.CHAKRA_AT[0] * k, 1180 - 900 + C.CHAKRA_AT[1] * k
    ch = C.chakra(3)
    paste(c, ch.resize((230, 230)), cx - 115, cy - 115)
    d = ImageDraw.Draw(c)
    r = np.random.default_rng(5)
    for j in range(16):            # points of light falling to the land, each becoming a little shrine glow
        x, y = r.uniform(560, 1040), r.uniform(560, 1230)
        rr = r.uniform(8, 16)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 226, 140, 255))
    c = fin(c, ('sparks',), [(cx, cy, 0.6)])
    chip('सुदर्शन चक्र', size=60, bg='#f39a3c', fg='#2b1a0c', seed=24, tilt=-2).draw_center(c, 700, 260)
    caption(c, 'तब विष्णु जी के सुदर्शन चक्र से…')
    return c


def t_cave():
    c = base(['#1a0a0a', '#2a120e', '#3a1a12', '#4a2216', '#5a2a1a'])
    cave = make_layer(W + 80, H, [{'color': '#4a2a1e', 'shapes': [('poly', [(-40, -40), (W + 120, -40), (W + 120, H + 40),
                                   (940, H + 40), (980, 900), (880, 560), (700, 380), (380, 380), (200, 560), (100, 900), (140, H + 40),
                                   (-40, H + 40)])]},
                                  {'color': '#6a3a26', 'shapes': [('ellipse', (x - 60, y - 30, x + 60, y + 30)) for x, y in
                                                                  ((150, 300), (900, 260), (80, 700), (1000, 760), (60, 1100), (1020, 1200))]}],
                      seed=41)
    c = uk.add_glow(c, uk.glow_arr(540, 1000, 480, (255, 170, 80)), 0.55)
    cave.draw(c, -40, 0)
    put(c, C.shila(), 540, 1200, 650)
    c = fin(c, ('sparks', 'smoke'), [(540, 1000, 0.3)])
    chip('कोई मूर्ति नहीं', size=66, bg='#f6ecd6', fg='#6b1d10', seed=33, tilt=-1.5).draw_center(c, 540, 260)
    chip('प्राकृतिक जलधारा', size=56, bg='#1f8fb8', fg='#f6ecd6', seed=34, tilt=1.5).draw_center(c, 540, 380)
    caption(c, 'गुफा में एक शिला है, जिस पर प्राकृतिक जलधारा…')
    return c


def t_ambubachi():
    c = base(['#2a3a5a', '#3a4a6a', '#5a6a8a', '#7a8aa0', '#9aa8b8'])
    hills(51, '#2f6a4a', 900, 50).draw(c, -40, 0)
    put(c, S.temple(1), 540, 900, 440)
    d = ImageDraw.Draw(c)
    r = np.random.default_rng(6)
    for _ in range(220):          # monsoon rain
        x, y = r.uniform(0, W), r.uniform(0, H)
        d.line([(x, y), (x - 8, y + 40)], fill=(220, 235, 255, 150), width=3)
    hills(52, '#245a3a', 960, 30).draw(c, -40, 0)
    for k, x in enumerate((130, 330, 750, 950)):
        put(c, C.devotee(k), x, 1290, 420)
    put(c, C.priest(), 540, 1320, 560)
    c = fin(c, ('sparks',), [(540, 1050, 0.3)])
    paper_text('अंबुबाची मेला', 120, '#ffd23a', path=FONT_SANS, outline=('#2a0a10', 10)).draw_center(c, 540, 210)
    chip('3 दिन मंदिर बंद', size=60, bg='#b3261e', fg='#f6ecd6', seed=43, tilt=-2).draw_center(c, 540, 360)
    caption(c, 'प्रसाद में मिलता है… लाल वस्त्र!')
    return c


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    tests = [t_hook, t_title, t_shiva, t_chakra, t_cave, t_ambubachi]
    ims = []
    for f in tests:
        im = f().convert('RGB')
        im.save(os.path.join(out, f.__name__ + '.png'))
        ims.append(im.resize((360, 640)))
    sh = Image.new('RGB', (360 * 3 + 40, 640 * 2 + 30), (30, 20, 30))
    for i, im in enumerate(ims):
        sh.paste(im, (10 + (i % 3) * 370, 10 + (i // 3) * 650))
    sh.save(os.path.join(out, 'sheet.png'))

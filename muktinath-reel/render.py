#!/usr/bin/env python3
"""Muktinath — paper-cut reel (1080x1920). Renders picture to stdout/ffmpeg.

usage: render.py frames OUT.mp4        # full picture track (no audio)
       render.py still T OUT.png       # one frame at time T (seconds)
"""
import functools
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from paper import (text_mask, FONT_SANS, FONT_SERIF, H, W, Layer, add_shadow, chip, circle_pts, clamp, cloud_shapes, ease,
                   ease_back, ease_out, flags_layer, hexc, lerp, make_layer, mountain_items, paper_text, paste, poplar, rect,
                   rot_pts, rough, sky_bands)

FPS = 15          # stop-motion: drawings change on "twos" of a 30 fps master
HOOK_AT = 0.15    # hook voice (sped up 1.1x) starts here
SHIFT = 4.85      # how far the main film moved to make room for the cold-open hook
OFF = 0.6 + SHIFT # main narration starts at 5.45 s
CTA_AT = 65.1     # call-to-action voice starts here
DUR = 75.4

# ------------------------------------------------------------------ timeline (video seconds)
BOUNDS = [0.0, 5.1] + [b + SHIFT for b in (8.4, 13.5, 19.45, 24.9, 33.9, 40.0, 43.9, 50.45, 60.1)] + [DUR]
TR = 0.4  # torn-paper wipe length

# captions: (voiceover start seconds, text)
CAPS_VO = [
    (0.0, 'नेपाल के हिमालय में,'),
    (1.6, 'सैंतीस सौ मीटर से भी ऊपर,'),
    (3.95, 'एक ऐसा मंदिर है,'),
    (5.45, 'जिसका नाम ही है —'),
    (6.95, 'मुक्ति।'),
    (7.8, 'यह है मुक्तिनाथ।'),
    (9.55, 'मुस्तांग ज़िले में,'),
    (10.85, 'थोरोंग-ला दर्रे की तलहटी पर।'),
    (12.9, 'हिंदुओं के लिए यह भगवान विष्णु का धाम है —'),
    (16.0, 'एक सौ आठ दिव्य देशमों में से एक।'),
    (18.85, 'और बौद्धों के लिए यह है छुमिग ग्यात्सा —'),
    (22.05, 'यानी सौ झरनों की जगह।'),
    (24.3, 'मंदिर के चारों ओर,'),
    (26.0, 'एक सौ आठ गौमुख धाराओं से बर्फ़ीला पानी गिरता है।'),
    (30.25, 'श्रद्धालु हर एक धारा के नीचे से गुज़रते हैं।'),
    (33.3, 'पास ही है ज्वाला माई मंदिर,'),
    (35.4, 'जहाँ पानी के पास एक प्राकृतिक लौ सदियों से जल रही है।'),
    (39.4, 'आग, पानी और धरती —'),
    (41.95, 'तीनों एक ही जगह।'),
    (43.3, 'नीचे बहती काली गंडकी नदी में मिलते हैं शालिग्राम —'),
    (47.2, 'जिन्हें स्वयं विष्णु का रूप माना जाता है।'),
    (49.85, 'कहते हैं,'),
    (50.75, 'यहाँ आने वाला हर यात्री,'),
    (53.0, 'मोक्ष की ओर एक कदम बढ़ाता है।'),
    (55.85, 'मुक्तिनाथ —'),
    (57.0, 'जहाँ यात्रा ही प्रार्थना है।'),
]
VO_END = 59.3
HOOK_CAPS = [(0.0, 'पानी के साथ जलती आग?'), (2.1, 'हिमालय के इस मंदिर में…'), (3.8, 'ये सच है!')]
HOOK_END = 4.7
CTA_CAPS = [(0.0, 'क्या आप कभी मुक्तिनाथ गए हैं?'), (2.45, 'कमेंट में लिखिए —'), (3.6, 'जय मुक्तिनाथ!'),
            (5.05, 'और ऐसे ही पवित्र धामों की कहानियों के लिए,'), (8.05, 'चैनल को फ़ॉलो करें।')]
CTA_END = 9.4


def _timed(chunks, at, end):
    out = []
    for i, (s, txt) in enumerate(chunks):
        e = chunks[i + 1][0] if i + 1 < len(chunks) else end
        out.append((s + at, e + at - 0.02, txt))
    return out


CAPS = _timed(HOOK_CAPS, HOOK_AT, HOOK_END) + _timed(CAPS_VO, OFF, VO_END) + _timed(CTA_CAPS, CTA_AT, CTA_END)

CAP_Y = 1390  # caption centre line (inside reel safe area)


@functools.lru_cache(None)
def caption_layer(i):
    tilt = [-1.2, 0.8, -0.5, 1.1, -0.9, 0.4][i % 6]
    return chip(CAPS[i][2], size=60, seed=200 + i, tilt=tilt, max_w=860, padx=38, pady=20)


def draw_caption(canvas, t):
    for i, (s, e, _) in enumerate(CAPS):
        if s <= t < e:
            a = t - s
            sc = lerp(0.82, 1.0, ease_back(a / 0.2))
            dy = (1 - ease_out(a / 0.2)) * 30
            caption_layer(i).draw_center(canvas, W / 2, CAP_Y + dy, scale=sc)


NO_POPS = False


def pop(layer, canvas, cx, cy, age, dur=0.25, scale=1.0):
    if age < 0 or NO_POPS:
        return
    sc = scale * lerp(0.6, 1.0, ease_back(age / dur))
    layer.draw_center(canvas, cx, cy, scale=sc, alpha=clamp(age / 0.1))


# ------------------------------------------------------------------ pieces
def temple_layer(glow=False):
    items = []
    gold = '#d9a43b'
    roof = '#7b4a24'
    cream = '#efe3c8'
    red = '#9b2d1f'
    items.append({'color': '#9a8d7b', 'shapes': [('poly', rough(rect(70, 800, 630, 885), seed=1))]})
    items.append({'color': '#b3a691', 'shapes': [('poly', rough(rect(130, 755, 570, 805), seed=2))]})
    items.append({'color': cream, 'shapes': [('poly', rect(190, 570, 510, 760)), ('poly', rect(250, 385, 450, 470)),
                                             ('poly', rect(290, 255, 410, 310))]})
    items.append({'color': red, 'shapes': [('poly', rect(185, 575, 515, 600)), ('poly', rect(245, 440, 455, 458)),
                                           ('poly', rect(286, 290, 414, 302))], 'shadow': (2, 3, 2, 0.3)})
    items.append({'color': gold, 'shapes': [('poly', [(290, 760), (290, 655), (350, 615), (410, 655), (410, 760)])],
                  'shadow': (3, 4, 3, 0.3)})
    door = '#f2b24a' if glow else '#3a2318'
    items.append({'color': door, 'shapes': [('poly', [(305, 760), (305, 662), (350, 632), (395, 662), (395, 760)]),
                                            ('poly', rect(215, 640, 260, 700)), ('poly', rect(440, 640, 485, 700)),
                                            ('poly', rect(325, 400, 375, 440))], 'shadow': None})
    roofs = [[(95, 575), (130, 560), (205, 470), (495, 470), (570, 560), (605, 575)],
             [(170, 395), (200, 382), (262, 312), (438, 312), (500, 382), (530, 395)],
             [(225, 262), (250, 252), (300, 192), (400, 192), (450, 252), (475, 262)]]
    items.append({'color': roof, 'shapes': [('poly', r) for r in roofs]})
    items.append({'color': '#5e3519', 'shapes': [('poly', [(205, 470), (495, 470), (470, 500), (230, 500)]),
                                                 ('poly', [(262, 312), (438, 312), (420, 333), (280, 333)])],
                  'shadow': None})
    items.append({'color': gold, 'shapes': [('poly', rect(92, 568, 608, 584)), ('poly', rect(168, 389, 532, 401)),
                                            ('poly', rect(222, 256, 478, 266)),
                                            ('ellipse', (328, 162, 372, 197)), ('ellipse', (336, 128, 364, 168)),
                                            ('poly', [(350, 64), (361, 132), (339, 132)])]
                  + [('ellipse', (x - 6, 586, x + 6, 600)) for x in range(120, 600, 40)]
                  + [('ellipse', (x - 5, 403, x + 5, 415)) for x in range(185, 530, 38)],
                  'shadow': (3, 5, 3, 0.35)})
    return make_layer(700, 900, items, pad=40, ss=2, seed=77)


def gaumukh_layer():
    bronze, dark, hi = '#b5833a', '#6e4a1e', '#d9a95a'
    items = [
        {'color': dark, 'shapes': [('poly', [(10, 40), (2, 8), (30, 28)]), ('poly', [(110, 40), (118, 8), (90, 28)])]},
        {'color': bronze, 'shapes': [('poly', [(20, 30), (100, 30), (92, 92), (78, 128), (42, 128), (28, 92)]),
                                     ('ellipse', (0, 36, 30, 56)), ('ellipse', (90, 36, 120, 56))]},
        {'color': hi, 'shapes': [('ellipse', (40, 98, 80, 132))], 'shadow': (2, 3, 2, 0.3)},
        {'color': '#2a1a0e', 'shapes': [('ellipse', (42, 58, 52, 66)), ('ellipse', (68, 58, 78, 66)),
                                        ('ellipse', (52, 116, 68, 130))], 'shadow': None},
    ]
    return make_layer(120, 135, items, pad=20, ss=3, seed=8, shadow=(5, 7, 4, 0.45))


def pilgrim_layer(phase, bob=True, wet=0.0):
    """Cut-out puppet walking to the right. Content box 280x560, feet at y=545."""
    s_leg = math.sin(phase)
    hip = (140, 318 - (abs(math.sin(phase)) * 9 if bob else 0))
    sh = (hip[0], hip[1] - 150)

    def limb(p, length, width, ang, foot=False):
        a = math.radians(ang)
        dx, dy = -math.sin(a), math.cos(a)
        nx, ny = math.cos(a), math.sin(a)
        x, y = p
        w = width / 2
        poly = [(x - nx * w, y - ny * w), (x + nx * w, y + ny * w),
                (x + nx * w * 0.8 + dx * length, y + ny * w * 0.8 + dy * length),
                (x - nx * w * 0.8 + dx * length, y - ny * w * 0.8 + dy * length)]
        end = (x + dx * length, y + dy * length)
        return poly, end

    legA = 28 * s_leg
    legB = -28 * s_leg
    armA = -30 * s_leg
    armB = 30 * s_leg
    items = []
    # back arm & leg
    pa, ea = limb(sh, 150, 26, armB)
    pl, el = limb(hip, 205, 36, legB)
    items.append({'color': '#b75a1a', 'shapes': [('poly', pa)]})
    items.append({'color': '#cfc3ad', 'shapes': [('poly', pl), ('ellipse', (el[0] - 10, el[1] - 14, el[0] + 34, el[1] + 8))]})
    # staff in back hand
    items.append({'color': '#6b4428', 'shapes': [('line', [(ea[0] + 10, ea[1] - 120), (ea[0] + 4, ea[1] + 200)], 9)],
                  'grain': False})
    items.append({'color': '#b9805a', 'shapes': [('ellipse', (ea[0] - 13, ea[1] - 13, ea[0] + 13, ea[1] + 13))]})
    # body
    by = hip[1]
    body = [(sh[0] - 42, sh[1] - 10), (sh[0] + 40, sh[1] - 10), (sh[0] + 50, by + 40), (sh[0] - 52, by + 40)]
    items.append({'color': '#e07b2a', 'shapes': [('poly', body)]})
    items.append({'color': '#8c2f1b', 'shapes': [('poly', [(sh[0] - 40, sh[1] - 8), (sh[0] - 14, sh[1] - 10),
                                                           (sh[0] + 46, by + 20), (sh[0] + 30, by + 34)])],
                  'shadow': (2, 3, 2, 0.3)})
    # head
    hx, hy = sh[0] + 4, sh[1] - 52
    items.append({'color': '#c4865a', 'shapes': [('ellipse', (hx - 38, hy - 40, hx + 38, hy + 40)),
                                                 ('poly', [(hx + 34, hy - 4), (hx + 48, hy + 10), (hx + 34, hy + 14)]),
                                                 ('poly', rect(hx - 12, hy + 30, hx + 14, hy + 52))]})
    items.append({'color': '#f2efe6', 'shapes': [('poly', [(hx - 42, hy - 8), (hx - 30, hy - 44), (hx + 10, hy - 52),
                                                           (hx + 40, hy - 30), (hx + 36, hy - 18), (hx - 8, hy - 22),
                                                           (hx - 30, hy + 4)])], 'shadow': (2, 3, 2, 0.3)})
    items.append({'color': '#2a1a12', 'shapes': [('ellipse', (hx + 14, hy - 4, hx + 22, hy + 4))], 'shadow': None})
    items.append({'color': '#c0392b', 'shapes': [('poly', rect(hx + 22, hy - 16, hx + 26, hy - 6))], 'shadow': None})
    # front leg & arm
    pl2, el2 = limb(hip, 205, 36, legA)
    items.append({'color': '#ece2cf', 'shapes': [('poly', pl2), ('ellipse', (el2[0] - 10, el2[1] - 14, el2[0] + 34, el2[1] + 8))]})
    pa2, ea2 = limb(sh, 150, 26, armA)
    items.append({'color': '#d06c22', 'shapes': [('poly', pa2)]})
    items.append({'color': '#c4865a', 'shapes': [('ellipse', (ea2[0] - 13, ea2[1] - 13, ea2[0] + 13, ea2[1] + 13))]})
    if wet > 0:
        items.append({'color': '#bfe3f2', 'alpha': 0.8 * wet, 'shadow': None, 'grain': False,
                      'shapes': [('ellipse', (hx - 30 + k * 18, hy - 70 - (k % 2) * 16, hx - 22 + k * 18, hy - 56 - (k % 2) * 16))
                                 for k in range(4)]})
    return make_layer(280, 560, items, pad=24, ss=2, seed=31, shadow=(6, 8, 5, 0.45))


# ------------------------------------------------------------------ static scene assets (built once)
A = {}


def build_assets():
    if A:
        return
    # S1 Himalaya dawn
    A['s1_sky'] = sky_bands(['#26335c', '#34477a', '#5c6494', '#a7809a', '#e3a78a', '#f5cfa0'],
                            [300, 620, 900, 1120, 1300], seed=1)
    A['s1_sun'] = make_layer(260, 260, [{'color': '#f9e2ad', 'shapes': [('ellipse', (0, 0, 260, 260))], 'shadow': None},
                                        {'color': '#fbedc9', 'shapes': [('ellipse', (40, 40, 220, 220))], 'shadow': None}],
                             pad=10, seed=3)
    A['s1_far'] = make_layer(W + 120, 1500, mountain_items(W + 120, 1500, 760, 560, '#8d8fb6', 11, '#f4eee6', 640, shade='#7a7ca6'), seed=11)
    A['s1_mid'] = make_layer(W + 120, 1500, mountain_items(W + 120, 1500, 820, 470, '#5f6a98', 12, '#e9e6ee', 560, shade='#525c88'), seed=12)
    A['s1_near'] = make_layer(W + 120, 1500, mountain_items(W + 120, 1500, 900, 360, '#414c7a', 13, '#dcdbe8', 640, shade='#38426c'), seed=13)
    A['s1_fg'] = make_layer(W + 120, 1200, mountain_items(W + 120, 1200, 700, 200, '#28304f', 14), seed=14)
    A['cloud'] = [make_layer(320, 150, [{'color': '#f3e4dc', 'shapes': cloud_shapes(160, 100, 1.0, s)}], seed=s, shadow=(5, 7, 6, 0.3))
                  for s in (21, 22, 23)]
    A['t_mukti'] = paper_text('मुक्ति', 230, '#f39a3c', outline=('#6b1d10', 10))
    A['chip_alt'] = chip('3,710 मीटर', size=54, bg='#d9a43b', fg='#2b1a0c', seed=41, tilt=-2)

    # S2 temple reveal
    A['s2_sky'] = sky_bands(['#3a73b2', '#5590c6', '#7fb0da', '#b7d3ea'], [420, 760, 1060], seed=2)
    A['s2_far'] = make_layer(W + 200, 1400, mountain_items(W + 200, 1400, 700, 520, '#a9b9d2', 31, '#f6f7f9', 600, shade='#95a6c2'), seed=31)
    A['s2_hill1'] = make_layer(W + 200, 1300, [{'color': '#c98b4a', 'shapes': [('poly', [(x, 520 - 120 * math.sin(x / 260 + 1) - 40 * math.sin(x / 90)) for x in range(-60, W + 260, 30)] + [(W + 260, 1360), (-60, 1360)])]}], seed=32)
    A['s2_hill2'] = make_layer(W + 200, 1100, [{'color': '#a8693a', 'shapes': [('poly', [(x, 360 - 70 * math.sin(x / 200 + 3) - 22 * math.sin(x / 70)) for x in range(-60, W + 260, 30)] + [(W + 260, 1160), (-60, 1160)])]}], seed=33)
    A['s2_hill3'] = make_layer(W + 200, 800, [{'color': '#7d4a2a', 'shapes': [('poly', [(x, 200 - 50 * math.sin(x / 150 + 5)) for x in range(-60, W + 260, 30)] + [(W + 260, 860), (-60, 860)])]}], seed=34)
    trees_t, trees_c = [], []
    for k, (x, hgt) in enumerate([(120, 260), (210, 320), (860, 300), (960, 250), (300, 200), (780, 210)]):
        tt, cc = poplar(x, 600, hgt, 60 + k)
        trees_t += tt
        trees_c += cc
    A['s2_trees'] = make_layer(W, 620, [{'color': '#5b3a24', 'shapes': trees_t}, {'color': '#7d953f', 'shapes': trees_c}], seed=35)
    A['temple'] = temple_layer()
    A['temple_glow'] = temple_layer(glow=True)
    A['t_title'] = paper_text('मुक्तिनाथ', 170, '#f39a3c', outline=('#6b1d10', 9))
    A['chip_place'] = chip('मुस्तांग, नेपाल', size=56, bg='#f6ecd6', fg='#6b1d10', seed=42, tilt=1.5)
    A['chip_pass'] = chip('थोरोंग-ला दर्रा', size=46, bg='#2b3358', fg='#f6ecd6', seed=43, tilt=-1.5)

    # S3 Vishnu: rays, chakra, lotus
    rays = []
    R = 1500
    for k in range(24):
        a0 = 2 * math.pi * k / 24
        a1 = a0 + 2 * math.pi / 48
        rays.append(('poly', [(R, R), (R + R * math.cos(a0), R + R * math.sin(a0)), (R + R * math.cos(a1), R + R * math.sin(a1))]))
    A['s3_rays'] = make_layer(2 * R, 2 * R, [{'color': '#7a2716', 'shapes': [('poly', rect(0, 0, 2 * R, 2 * R))], 'shadow': None},
                                             {'color': '#94361c', 'shapes': rays, 'shadow': None}], pad=0, ss=1, seed=50)
    cx = cy = 330
    teeth = []
    for k in range(32):
        a = 2 * math.pi * k / 32
        teeth.append(('poly', rot_pts([(cx - 16, cy - 300), (cx + 16, cy - 300), (cx, cy - 330)], cx, cy, a)))
    spokes = []
    for k in range(12):
        a = 2 * math.pi * k / 12
        spokes.append(('poly', rot_pts([(cx - 9, cy - 70), (cx + 9, cy - 70), (cx + 5, cy - 245), (cx - 5, cy - 245)], cx, cy, a)))
    A['chakra'] = make_layer(660, 660, [
        {'color': '#d9a43b', 'shapes': teeth + [('ellipse', (cx - 300, cy - 300, cx + 300, cy + 300)), ('ellipse', (cx - 250, cy - 250, cx + 250, cy + 250), 0)]},
        {'color': '#e8b84f', 'shapes': spokes + [('ellipse', (cx - 80, cy - 80, cx + 80, cy + 80))]},
        {'color': '#b07f22', 'shapes': [('ellipse', (cx - 36, cy - 36, cx + 36, cy + 36))]},
    ], pad=20, seed=51, shadow=None)
    A['t_divya'] = chip('दिव्य देशम', size=64, bg='#f6ecd6', fg='#6b1d10', seed=44, tilt=-1)

    # S4 Buddhist
    A['s4_sky'] = sky_bands(['#1d5a63', '#2a7176', '#46908d', '#7fb8aa', '#b8d8c6'], [480, 860, 1180, 1500], seed=4)
    A['s4_hills'] = make_layer(W + 120, 900, mountain_items(W + 120, 900, 420, 260, '#c7a27a', 41, '#f4efe6', 260), seed=41)
    cxs = 540
    ch = [
        {'color': '#e9e1d2', 'shapes': [('poly', rough(rect(cxs - 300, 1220, cxs + 300, 1310), seed=5)),
                                        ('poly', rough(rect(cxs - 240, 1150, cxs + 240, 1225), seed=6)),
                                        ('poly', rough(rect(cxs - 190, 1090, cxs + 190, 1155), seed=7))]},
        {'color': '#f4efe6', 'shapes': [('ellipse', (cxs - 180, 860, cxs + 180, 1180))]},
        {'color': '#c0392b', 'shapes': [('poly', rect(cxs - 80, 830, cxs + 80, 880))]},
        {'color': '#d9a43b', 'shapes': [('poly', [(cxs - 60, 830), (cxs + 60, 830), (cxs + 22, 600), (cxs - 22, 600)]),
                                        ('ellipse', (cxs - 30, 560, cxs + 30, 610)), ('poly', [(cxs, 500), (cxs + 10, 565), (cxs - 10, 565)])]},
        {'color': '#a87d22', 'shapes': [('poly', rect(cxs - 50 + k * 4, 800 - k * 26, cxs + 50 - k * 4, 806 - k * 26)) for k in range(8)], 'shadow': None},
        {'color': '#d9a43b', 'shapes': [('poly', rect(cxs - 178, 1150, cxs + 178, 1166))], 'shadow': (2, 3, 2, 0.3)},
    ]
    A['chorten'] = make_layer(W, 1330, ch, pad=20, seed=45)
    A['t_chumig'] = paper_text('छुमिग ग्यात्सा', 120, '#f6ecd6', outline=('#1d3b40', 8))
    A['chip_100'] = chip('= सौ झरने', size=58, bg='#e7b62f', fg='#2b1a0c', seed=46, tilt=2)

    # S5 108 spouts
    A['s5_sky'] = sky_bands(['#4f86bd', '#6a9cca', '#93bddf', '#c4dcee'], [260, 520, 720], seed=5)
    A['s5_far'] = make_layer(W + 200, 900, mountain_items(W + 200, 900, 520, 380, '#a9b9d2', 52, '#f6f7f9', 400, shade='#95a6c2'), seed=52)
    trees_t, trees_c = [], []
    for k in range(14):
        tt, cc = poplar(60 + k * 160 + (k % 3) * 30, 520, 360 + (k % 4) * 50, 80 + k)
        trees_t += tt
        trees_c += cc
    A['s5_trees'] = make_layer(2400, 540, [{'color': '#5b3a24', 'shapes': trees_t}, {'color': '#6f8a3c', 'shapes': trees_c}], seed=53)
    nsp = 15
    wall_w = 300 + nsp * 250
    r = np.random.default_rng(54)
    groups = [[], [], []]
    for row in range(9):
        y = row * 56
        x = -(row % 2) * 60
        while x < wall_w:
            w_ = r.uniform(90, 140)
            groups[r.integers(0, 3)].append(('poly', rough(rect(x + 3, y + 3, x + w_ - 3, y + 53), step=30, amp=1.2, seed=int(r.integers(1e6)))))
            x += w_
    A['wall'] = make_layer(wall_w, 500, [
        {'color': '#6a5d4e', 'shapes': [('poly', rect(0, 0, wall_w, 500))], 'shadow': None},
        {'color': '#c9b79c', 'shapes': groups[0], 'shadow': (2, 3, 2, 0.35)},
        {'color': '#bba98d', 'shapes': groups[1], 'shadow': (2, 3, 2, 0.35)},
        {'color': '#d4c4aa', 'shapes': groups[2], 'shadow': (2, 3, 2, 0.35)},
        {'color': '#8f7f68', 'shapes': [('poly', rect(-10, -26, wall_w + 10, 8))]},
    ], pad=30, ss=1, seed=54)
    A['wall_n'] = nsp
    A['gaumukh'] = gaumukh_layer()
    A['s5_ground'] = make_layer(W + 80, 700, [
        {'color': '#7f7566', 'shapes': [('poly', rect(-40, 0, W + 120, 120))]},
        {'color': '#5f8fb0', 'shapes': [('poly', rect(-40, 22, W + 120, 70))], 'shadow': None},
        {'color': '#a58e6c', 'shapes': [('poly', [(x, 110 + 8 * math.sin(x / 50)) for x in range(-40, W + 140, 40)] + [(W + 120, 720), (-40, 720)])]},
    ], seed=55)
    # water stream texture
    tex = np.zeros((2400, 40, 4), np.uint8)
    tex[..., :3] = hexc('#8fc6e3')
    tex[..., 3] = 225
    rr = np.random.default_rng(56)
    for _ in range(260):
        y = rr.integers(0, 2400)
        x = rr.integers(4, 34)
        l = rr.integers(20, 60)
        tex[y:y + l, x:x + rr.integers(2, 6), :3] = (235, 248, 252)
    for x in (0, 1, 38, 39):
        tex[:, x, 3] = 120
    A['stream'] = Image.fromarray(tex, 'RGBA')

    # S6 Jwala Mai
    A['s6_bg'] = make_layer(W, H, [
        {'color': '#24170f', 'shapes': [('poly', rect(0, 0, W, H))], 'shadow': None},
        {'color': '#4a3828', 'shapes': [('poly', rough([(60, 1500), (60, 640), (160, 420), (360, 290), (540, 260), (720, 290), (920, 420), (1020, 640), (1020, 1500)], step=30, amp=3, seed=61)),
                                        ('poly', rough([(140, 1500), (140, 680), (230, 490), (400, 380), (540, 355), (680, 380), (850, 490), (940, 680), (940, 1500)], step=30, amp=3, seed=62), 0)]},
        {'color': '#5c4733', 'shapes': [('poly', rough([(0, 1920), (0, 1180), (180, 1120), (330, 1180), (300, 1920)], step=30, amp=4, seed=63)),
                                        ('poly', rough([(1080, 1920), (1080, 1160), (900, 1110), (760, 1190), (790, 1920)], step=30, amp=4, seed=64))]},
        {'color': '#3b2c20', 'shapes': [('poly', rough([(0, 1920), (0, 1500), (1080, 1460), (1080, 1920)], step=40, amp=4, seed=65))]},
        {'color': '#183f57', 'shapes': [('ellipse', (250, 1080, 830, 1260))]},
        {'color': '#245d7c', 'shapes': [('ellipse', (300, 1100, 780, 1235))], 'shadow': None},
    ], pad=0, ss=1, seed=60)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d2 = ((xx - 540) ** 2 + ((yy - 1000) * 1.1) ** 2)
    A['glow'] = np.exp(-d2 / (2 * 330 ** 2))[..., None] * np.array([255, 140, 50], np.float32)
    A['t_jwala'] = paper_text('ज्वाला माई', 130, '#f6b343', outline=('#4a1a0c', 9))
    A['diya'] = make_layer(120, 60, [{'color': '#a8692e', 'shapes': [('poly', [(0, 10), (120, 10), (95, 55), (25, 55)])]},
                                     {'color': '#7a4a20', 'shapes': [('ellipse', (8, 0, 112, 22))], 'shadow': None}], pad=20, seed=66)

    # S7 elements
    A['s7_bg'] = make_layer(W, H, [
        {'color': '#f3e6cc', 'shapes': [('poly', rect(0, 0, W, H))], 'shadow': None},
        {'color': '#ead7b5', 'shapes': [('ellipse', (540 - r_, 840 - r_, 540 + r_, 840 + r_)) if i % 2 == 0 else ('ellipse', (540 - r_, 840 - r_, 540 + r_, 840 + r_), 0)
                                        for i, r_ in enumerate([520, 500, 440, 425])], 'shadow': (0, 4, 5, 0.18)},
    ], pad=0, ss=1, seed=70)
    A['ic_fire'] = make_layer(220, 280, [
        {'color': '#c0392b', 'shapes': [('poly', [(110, 0), (150, 70), (205, 140), (200, 220), (150, 275), (70, 275), (20, 220), (20, 150), (60, 90)])]},
        {'color': '#e8892b', 'shapes': [('poly', [(110, 80), (150, 140), (165, 205), (140, 262), (80, 262), (55, 205), (70, 150)])]},
        {'color': '#f7d154', 'shapes': [('poly', [(110, 160), (135, 205), (130, 250), (90, 250), (85, 205)])]},
    ], seed=71)
    A['ic_water'] = make_layer(220, 280, [
        {'color': '#2f7fb8', 'shapes': [('poly', [(110, 0)] + [(110 + 100 * math.cos(a), 175 + 100 * math.sin(a)) for a in np.linspace(-0.55, math.pi + 0.55, 30)])]},
        {'color': '#7fc0e6', 'shapes': [('ellipse', (55, 150, 95, 230))], 'shadow': (2, 3, 2, 0.3)},
    ], seed=72)
    A['ic_earth'] = make_layer(280, 230, [
        {'color': '#6e8a3c', 'shapes': [('poly', [(0, 230), (95, 60), (150, 130), (190, 20), (280, 230)])]},
        {'color': '#f4efe6', 'shapes': [('poly', [(190, 20), (213, 75), (196, 66), (182, 82), (168, 66)]), ('poly', [(95, 60), (114, 96), (98, 88), (80, 96)])], 'shadow': (2, 3, 2, 0.3)},
        {'color': '#8a5a2b', 'shapes': [('poly', rect(0, 200, 280, 230))], 'shadow': None},
    ], seed=73)
    A['l_fire'] = chip('आग', size=58, bg='#c0392b', fg='#f6ecd6', seed=74, tilt=-2)
    A['l_water'] = chip('पानी', size=58, bg='#2f7fb8', fg='#f6ecd6', seed=75, tilt=2)
    A['l_earth'] = chip('धरती', size=58, bg='#6e8a3c', fg='#f6ecd6', seed=76, tilt=-1)
    sect = []
    for k, c in enumerate(['#e8892b', '#2f7fb8', '#6e8a3c']):
        a0 = -math.pi / 2 + k * 2 * math.pi / 3
        pts = [(220, 220)] + [(220 + 200 * math.cos(a), 220 + 200 * math.sin(a)) for a in np.linspace(a0, a0 + 2 * math.pi / 3, 24)]
        sect.append({'color': c, 'shapes': [('poly', pts)], 'shadow': (2, 3, 3, 0.3)})
    A['emblem'] = make_layer(440, 440, [{'color': '#d9a43b', 'shapes': [('ellipse', (0, 0, 440, 440))]}] + sect +
                             [{'color': '#f6ecd6', 'shapes': [('ellipse', (170, 170, 270, 270))]}], seed=77)

    # S8 river & shaligram
    river_l = [(470 - 30 * math.sin(y / 260), y) for y in range(520, 1960, 40)]
    river_r = [(610 + 30 * math.sin(y / 260 + 0.5), y) for y in range(520, 1960, 40)]
    widen = lambda pts, sgn: [(x + sgn * (y - 520) * 0.24, y) for x, y in pts]
    rl, rr_ = widen(river_l, -1), widen(river_r, 1)
    A['s8_river_mask'] = Image.new('L', (W, H), 0)
    ImageDraw.Draw(A['s8_river_mask']).polygon(rl + rr_[::-1], fill=255)
    A['s8_bg'] = make_layer(W, H, [
        {'color': '#a9cbe0', 'shapes': [('poly', rect(0, 0, W, H))], 'shadow': None},
        {'color': '#c9d6e6', 'shapes': [('poly', ridge_simple(520, 300, 81))]},
        {'color': '#a08a73', 'shapes': [('poly', [(0, 380), (380, 520), (520, 540), (1080, 420), (1080, 1920), (0, 1920)])]},
        {'color': '#b9a88f', 'shapes': [('poly', [(x - 80, y) for x, y in rl] + [(x + 80, y) for x, y in rr_][::-1])]},
    ], pad=0, ss=1, seed=80)
    A['s8_cliffs'] = make_layer(W, H, [
        {'color': '#7d6a58', 'shapes': [('poly', rough([(0, 300), (210, 420), (300, 700), (250, 1100), (140, 1500), (80, 1920), (0, 1920)], step=40, amp=6, seed=82))]},
        {'color': '#6f5d4d', 'shapes': [('poly', rough([(1080, 260), (880, 400), (790, 720), (850, 1150), (960, 1600), (1000, 1920), (1080, 1920)], step=40, amp=6, seed=83))]},
    ], pad=0, ss=1, seed=81)
    rs = np.random.default_rng(84)
    stones = []
    hl = []
    for _ in range(16):
        y = rs.uniform(1150, 1880)
        half = (y - 520) * 0.24 + 150
        x = 540 + rs.choice([-1, 1]) * rs.uniform(half * 0.55, half)
        s_ = 9 + (y - 1100) / 780 * 16
        stones.append(('ellipse', (x - s_ * 1.4, y - s_, x + s_ * 1.4, y + s_)))
        hl.append(('ellipse', (x - s_ * 0.8, y - s_ * 0.7, x - s_ * 0.1, y - s_ * 0.3)))
    A['s8_stones'] = make_layer(W, H, [{'color': '#2e2b29', 'shapes': stones},
                                       {'color': '#5a5550', 'shapes': hl, 'shadow': None}], pad=0, ss=2, seed=85, shadow=(3, 5, 3, 0.4))
    tex = np.zeros((H * 2, W, 3), np.float32)
    tex[:] = hexc('#3f7fa3')
    rr = np.random.default_rng(86)
    for _ in range(1600):
        y = rr.integers(0, 2 * H)
        x = rr.integers(0, W)
        l = rr.integers(30, 120)
        tex[y:y + l, x:x + rr.integers(3, 8)] = hexc('#8ec3dd') if rr.random() < 0.7 else hexc('#d6ecf5')
    A['s8_flow'] = tex.astype(np.uint8)
    A['stone_big'] = make_layer(220, 170, [{'color': '#23201e', 'shapes': [('ellipse', (0, 0, 220, 170))]},
                                           {'color': '#3a3633', 'shapes': [('ellipse', (40, 25, 110, 60))], 'shadow': None}], seed=87)
    half_l = [('poly', [(110 + 110 * math.cos(a), 85 + 85 * math.sin(a)) for a in np.linspace(math.pi / 2, 3 * math.pi / 2, 30)])]
    half_r = [('poly', [(110 + 110 * math.cos(a), 85 + 85 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 30)])]
    A['stone_l'] = make_layer(220, 170, [{'color': '#23201e', 'shapes': half_l}], seed=88)
    A['stone_r'] = make_layer(220, 170, [{'color': '#23201e', 'shapes': half_r}], seed=89)
    sp = []
    for k in range(260):
        th = k / 260 * 4.2 * math.pi
        rr_s = 8 + 92 * math.exp(-0.21 * (4.2 * math.pi - th))
        sp.append((110 + rr_s * math.cos(th), 85 + rr_s * 0.78 * math.sin(th)))
    ribs = []
    for k in range(0, 260, 6):
        x, y = sp[k]
        dx, dy = x - 110, y - 85
        n = math.hypot(dx, dy) + 1e-6
        ribs.append(('line', [(x, y), (x - dx / n * 16 * (n / 100 + 0.2), y - dy / n * 16 * (n / 100 + 0.2))], 3))
    A['ammonite'] = make_layer(220, 170, [{'color': '#9b8f78', 'shapes': [('ellipse', (4, 4, 216, 166))]},
                                          {'color': '#5c5345', 'shapes': [('line', sp, 6)] + ribs, 'shadow': (1, 2, 1, 0.3), 'grain': False}],
                               ss=3, seed=90)
    A['t_shaligram'] = paper_text('शालिग्राम', 140, '#f6ecd6', outline=('#23201e', 9))
    A['chip_kali'] = chip('काली गंडकी नदी', size=48, bg='#2b3358', fg='#f6ecd6', seed=47, tilt=-1.5)

    # S9 dusk climb
    A['s9_skyA'] = sky_bands(['#e98d50', '#f0a868', '#f5c486', '#f9dca8', '#fbeccb'], [380, 700, 960, 1180], seed=9)
    A['s9_skyB'] = sky_bands(['#1e1b45', '#3b2c62', '#6c3b6f', '#b5587a', '#ef8a5d'], [380, 700, 960, 1180], seed=9)
    A['s9_far'] = make_layer(W + 120, 1200, mountain_items(W + 120, 1200, 560, 420, '#8a6a8a', 91, '#f3d9d0', 380), seed=91)
    hill = [(x, 1060 - 260 * math.exp(-((x - 540) / 300) ** 2) - 20 * math.sin(x / 80)) for x in range(-40, W + 60, 30)]
    A['s9_hill'] = make_layer(W, H, [{'color': '#5a3b52', 'shapes': [('poly', hill + [(W + 60, H + 40), (-40, H + 40)])]}], pad=0, ss=1, seed=92)
    path = [(250, 1960), (820, 1700), (330, 1470), (720, 1260), (470, 1080), (560, 930)]
    A['s9_path'] = path
    A['s9_pathlay'] = make_layer(W, H, [{'color': '#c79a72', 'shapes': [('line', path, 74)]},
                                        {'color': '#a87a55', 'shapes': [('line', path, 10)], 'shadow': None, 'alpha': 0.5}],
                                 pad=0, ss=1, seed=93, shadow=(4, 6, 4, 0.4))
    A['s9_fg'] = make_layer(W + 80, 520, [{'color': '#33233b', 'shapes': [('poly', [(x, 200 + 90 * math.sin(x / 170 + 2) + 20 * math.sin(x / 47)) for x in range(-40, W + 120, 30)] + [(W + 120, 560), (-40, 560)])]}], seed=94)
    A['t_title2'] = paper_text('मुक्तिनाथ', 190, '#f7c35a', outline=('#3b1408', 10))
    st = []
    rs = np.random.default_rng(95)
    for _ in range(40):
        x, y, s_ = rs.uniform(30, W - 30), rs.uniform(40, 700), rs.uniform(4, 10)
        st.append(('poly', [(x, y - s_ * 2), (x + s_ * 0.5, y - s_ * 0.5), (x + s_ * 2, y), (x + s_ * 0.5, y + s_ * 0.5),
                            (x, y + s_ * 2), (x - s_ * 0.5, y + s_ * 0.5), (x - s_ * 2, y), (x - s_ * 0.5, y - s_ * 0.5)]))
    A['stars'] = make_layer(W, 760, [{'color': '#fbeccb', 'shapes': st, 'shadow': None}], pad=0, ss=2, seed=96)

    # S10 end card
    A['s10_bg'] = make_layer(W, H, [
        {'color': '#f3e6cc', 'shapes': [('poly', rect(0, 0, W, H))], 'shadow': None},
        {'color': '#8c2f1b', 'shapes': [('poly', rough(rect(60, 300, 1020, 1640), step=30, amp=2, seed=97)),
                                        ('poly', rough(rect(90, 330, 990, 1610), step=30, amp=2, seed=98), 0)]},
        {'color': '#e8892b', 'shapes': [('poly', rough(rect(110, 350, 970, 1590), step=30, amp=2, seed=99)),
                                        ('poly', rough(rect(130, 370, 950, 1570), step=30, amp=2, seed=100), 0)]},
    ], pad=0, ss=1, seed=101)
    A['e1'] = paper_text('अगली कड़ी में…', 84, '#6b1d10', path=FONT_SANS, shadow=(3, 4, 3, 0.3))
    A['e2'] = paper_text('एक और', 120, '#e8892b', outline=('#6b1d10', 7))
    A['e3'] = paper_text('पवित्र धाम', 150, '#e8892b', outline=('#6b1d10', 8))
    A['e4'] = chip('फ़ॉलो करें  |  शेयर करें', size=54, bg='#8c2f1b', fg='#f6ecd6', seed=48, tilt=-1)

    # hook (cold open)
    A['h1'] = paper_text('पानी के साथ', 128, '#f6ecd6', outline=('#2a1208', 9))
    A['h2'] = paper_text('जलती आग?', 175, '#f39a3c', outline=('#4a1a0c', 10))
    A['h_stamp'] = chip('सच है!', size=88, bg='#b3261e', fg='#f6ecd6', seed=120, tilt=-9, padx=30, pady=10)

    # call-to-action end card
    A['q1'] = paper_text('क्या आप कभी', 96, '#6b1d10', path=FONT_SANS, shadow=(3, 4, 3, 0.3))
    A['q2'] = paper_text('मुक्तिनाथ गए हैं?', 104, '#e8892b', outline=('#6b1d10', 7))
    A['c_label'] = chip('कमेंट में लिखिए', size=50, bg='#2b3358', fg='#f6ecd6', seed=121, tilt=-1.5)
    bub = rough([(120, 0), (640, 0), (700, 30), (720, 90), (720, 190), (700, 230), (640, 250), (330, 250), (250, 330),
                 (260, 250), (120, 250), (60, 230), (40, 190), (40, 90), (60, 30)], step=24, amp=1.5, seed=122)
    A['bubble'] = make_layer(760, 340, [{'color': '#fbf3e0', 'shapes': [('poly', bub)]}], seed=123)
    A['c_jay'] = paper_text('जय मुक्तिनाथ', 118, '#b3261e', path=FONT_SERIF, shadow=(3, 4, 3, 0.3))
    A['next'] = chip('अगली कड़ी: एक और पवित्र धाम', size=48, bg='#d9a43b', fg='#2b1a0c', seed=124, tilt=1)
    bell_icon = [('poly', [(60, 18), (84, 30), (94, 70), (104, 96), (16, 96), (26, 70), (36, 30)]),
                 ('ellipse', (50, 96, 70, 114)), ('ellipse', (54, 6, 66, 22))]
    ftxt = text_mask('फ़ॉलो करें', FONT_SANS, 72)
    bw = ftxt.width + 220
    A['follow'] = make_layer(bw, 150, [
        {'color': '#b3261e', 'shapes': [('poly', rough([(30, 0), (bw - 30, 0), (bw, 30), (bw, 120), (bw - 30, 150), (30, 150), (0, 120), (0, 30)], step=24, amp=1.2, seed=125))]},
        {'color': '#f7c35a', 'shapes': [('poly', [(x + 40, y + 16) for x, y in s[1]]) if s[0] == 'poly' else
                                        ('ellipse', (s[1][0] + 40, s[1][1] + 16, s[1][2] + 40, s[1][3] + 16)) for s in bell_icon],
         'shadow': (2, 3, 2, 0.3)},
        {'color': '#fbf3e0', 'shapes': [('mask', ftxt, 170, (150 - ftxt.height) // 2)], 'shadow': None, 'grain': False},
    ], seed=126)


def ridge_simple(base, amp, seed):
    from paper import ridge_pts
    pts = ridge_pts(W, base, amp, seed)
    return pts + [(W + 60, base + 400), (-60, base + 400)]


# ------------------------------------------------------------------ scenes (t = local seconds)
def new_canvas(col=(0, 0, 0)):
    return Image.new('RGBA', (W, H), col + (255,))


def s1(t, D):
    c = new_canvas()
    p = ease(t / D)
    A['s1_sky'].draw(c, 0, 0)
    A['s1_sun'].draw_center(c, 760, lerp(1180, 860, p))
    A['s1_far'].draw(c, -60 - 20 * p, 520 + 120 * (1 - p) * 0 + 80 * p)
    A['cloud'][0].draw(c, 1080 - (t * 38) % 1500, 760 + 120 * p)
    A['s1_mid'].draw(c, -60 + 15 * p, 700 + 260 * p)
    A['cloud'][1].draw(c, -300 + (t * 55) % 1500, 980 + 300 * p)
    A['s1_near'].draw(c, -60 - 25 * p, 900 + 480 * p)
    A['s1_fg'].draw(c, -60, 1250 + 650 * p)
    lay, x0, y0 = flags_layer((-40, 150), (1120, 330), 110, t, n=16)
    lay.draw(c, x0, y0)
    pop(A['chip_alt'], c, 540, 560, t - 1.4)
    pop(A['t_mukti'], c, 540, 860, t - 7.3, dur=0.35)
    return c


def s2(t, D):
    c = new_canvas()
    p = ease(t / D)
    A['s2_sky'].draw(c, 0, 0)
    A['s2_far'].draw(c, -100 + 20 * p, 330 - 30 * p)
    pop(A['chip_pass'], c, 250, 560 - 30 * p, t - 2.4)
    A['s2_hill1'].draw(c, -100 - 15 * p, 680 + 20 * p)
    sc = lerp(0.78, 0.95, p)
    A['temple'].draw_center(c, 540, 1020 - (450 * sc) + 450 * 0.95 - 40 * p, scale=sc)
    A['s2_trees'].draw(c, 0, 630 + 50 * p)
    A['s2_hill2'].draw(c, -100 - 40 * p, 1130 + 40 * p)
    A['s2_hill3'].draw(c, -100 + 50 * p, 1540 + 70 * p)
    lay, x0, y0 = flags_layer((540, 640 - 200 * p * 0), (1140, 900), 60, t, n=9, seed=2, fw=34, fh=44)
    lay.draw(c, x0, y0)
    lay, x0, y0 = flags_layer((-60, 900), (540, 640), 60, t + 1, n=9, seed=3, fw=34, fh=44)
    lay.draw(c, x0, y0)
    pop(A['t_title'], c, 540, 230, t - 0.15, dur=0.35)
    pop(A['chip_place'], c, 540, 390, t - 1.15)
    return c


def s3(t, D):
    c = new_canvas()
    ang = t * 6
    rays = A['s3_rays'].img.rotate(ang, resample=Image.BILINEAR)
    paste(c, rays, 540 - rays.width / 2, 900 - rays.height / 2)
    # chakra halo
    ch = A['chakra'].img.rotate(-t * 40, resample=Image.BICUBIC)
    sc = lerp(0.5, 1.0, ease_back((t - 0.1) / 0.6))
    if sc != 1:
        ch = ch.resize((int(ch.width * sc), int(ch.height * sc)), Image.BICUBIC)
    ch = add_shadow(ch, (8, 12, 10, 0.45), pad=30)
    paste(c, ch, 540 - ch.width / 2 + 10, 950 - ch.height / 2 + 6)
    # lotus blooms
    lotus(c, 540, 1240, ease_out((t - 0.4) / 1.8))
    # counter 1..108
    if t > 2.9:
        n = int(round(lerp(1, 108, ease_out((t - 2.9) / 1.0))))
        lay = paper_text(str(n), 210, '#f6d06a', path=FONT_SANS, outline=('#5a1608', 9))
        lay.draw_center(c, 540, 340, scale=lerp(0.7, 1, ease_back((t - 2.9) / 0.25)))
    pop(A['t_divya'], c, 540, 530, t - 3.6)
    return c


def lotus(c, cx, cy, o):
    """Lotus opening: o in [0,1]."""
    items = []
    rings = [('#c9566e', 7, 230, 70), ('#e47f96', 6, 200, 52), ('#f5b5c3', 5, 160, 34)]
    for ri, (col, n, ln, spread) in enumerate(rings):
        shapes = []
        for k in range(n):
            u = (k - (n - 1) / 2) / ((n - 1) / 2)
            ang = math.radians(u * spread * (0.15 + 0.85 * o))
            L = ln * (0.75 + 0.25 * o)
            wdt = 52 - ri * 6
            petal = [(0, 0), (wdt, -L * 0.45), (0, -L), (-wdt, -L * 0.45)]
            petal = [(x + 300, y + 300) for x, y in petal]
            shapes.append(('poly', rot_pts(petal, 300, 300, ang)))
        items.append({'color': col, 'shapes': shapes})
    items.append({'color': '#2e6b4e', 'shapes': [('ellipse', (40, 280, 560, 350))]})
    items.insert(0, items.pop())
    items.append({'color': '#e8b84f', 'shapes': [('ellipse', (255, 255 - 10 * o, 345, 300))], 'shadow': (2, 3, 3, 0.3)})
    lay = make_layer(600, 360, items, pad=20, ss=2, seed=52)
    lay.draw(c, cx - 300, cy - 300)


def s4(t, D):
    c = new_canvas()
    p = ease(t / D)
    A['s4_sky'].draw(c, 0, 0)
    A['s4_hills'].draw(c, -60 + 30 * p, 820)
    A['chorten'].draw(c, 0, 20 - 30 * p)
    for k, (a, b, sag) in enumerate([((540, 520), (-60, 1150), 120), ((540, 520), (1140, 1100), 120),
                                     ((540, 520), (-60, 760), 60), ((540, 520), (1140, 720), 60)]):
        lay, x0, y0 = flags_layer(a, b, sag, t + k, n=12, seed=k, fw=38, fh=50, wind=1.3)
        lay.draw(c, x0, y0 - 30 * p)
    prayer_wheels(c, t)
    pop(A['t_chumig'], c, 540, 250, t - 0.9, dur=0.35)
    pop(A['chip_100'], c, 540, 420, t - 2.75)
    return c


def prayer_wheels(c, t):
    items_body, items_band, items_band2, items_cap = [], [], [], []
    y0, y1 = 1560, 1760
    for k in range(6):
        x = 90 + k * 180
        items_body.append(('poly', rect(x - 62, y0, x + 62, y1)))
        items_cap.append(('ellipse', (x - 70, y0 - 18, x + 70, y0 + 18)))
        items_cap.append(('poly', rect(x - 6, y0 - 60, x + 6, y0 - 10)))
        items_cap.append(('poly', rect(x - 70, y1 - 8, x + 70, y1 + 12)))
        ph = (t * 1.6 + k * 0.37) % 1.0
        for j in range(4):
            u = (j / 4 + ph) % 1.0
            xx = x + 62 * math.cos(math.pi * (1 - u))
            ww = 10 * math.sin(math.pi * u) + 2
            items_band.append(('poly', rect(xx - ww, y0 + 40, xx + ww, y1 - 40)))
        items_band2.append(('poly', rect(x - 62, y0 + 18, x + 62, y0 + 30)))
        items_band2.append(('poly', rect(x - 62, y1 - 30, x + 62, y1 - 18)))
    lay = make_layer(W, 280, [
        {'color': '#a7322a', 'shapes': [('poly', [(px, py - y0 + 80) for px, py in s[1]]) for s in items_body]},
        {'color': '#e7b62f', 'shapes': [('poly', [(px, py - y0 + 80) for px, py in s[1]]) for s in items_band], 'shadow': None},
        {'color': '#d9a43b', 'shapes': [('poly', [(px, py - y0 + 80) for px, py in s[1]]) for s in items_band2], 'shadow': None},
        {'color': '#c48f2f', 'shapes': [(s[0], [(px, py - y0 + 80) for px, py in s[1]]) if s[0] == 'poly' else
                                        ('ellipse', (s[1][0], s[1][1] - y0 + 80, s[1][2], s[1][3] - y0 + 80)) for s in items_cap]},
    ], pad=20, ss=1, seed=57)
    lay.draw(c, 0, y0 - 80)


def s5(t, D):
    c = new_canvas()
    A['s5_sky'].draw(c, 0, 0)
    pan_p = ease((t - 1.6) / (D - 1.6))
    pan = 2600 * pan_p
    A['s5_far'].draw(c, -100 - pan * 0.05, 180)
    A['s5_trees'].draw(c, -pan * 0.3, 260)
    wall_x = -60 - pan
    wall_y = 760
    A['wall'].draw(c, wall_x, wall_y)
    # streams + spouts
    sh = int((t * 900) % 1200)
    mouth_y = wall_y + 255
    stream_h = 1290 - mouth_y
    strm = A['stream'].crop((0, 1200 - sh, 40, 1200 - sh + stream_h))
    px = 470  # pilgrim x on screen
    wet = 0.0
    for i in range(A['wall_n']):
        sx = wall_x + 230 + i * 250
        if -150 < sx < W + 150:
            paste(c, strm, sx - 20, mouth_y)
            A['gaumukh'].draw_center(c, sx, wall_y + 190)
            d = abs(sx - (px + 140))
            if d < 60:
                wet = max(wet, 1 - d / 60)
    A['s5_ground'].draw(c, -40, 1270)
    # splashes
    dr = ImageDraw.Draw(c)
    rr = np.random.default_rng(int(t * FPS))
    for i in range(A['wall_n']):
        sx = wall_x + 230 + i * 250
        if -50 < sx < W + 50:
            for _ in range(5):
                x = sx + rr.normal(0, 22)
                y = 1300 + rr.uniform(-30, 10)
                r_ = rr.uniform(3, 7)
                dr.ellipse((x - r_, y - r_, x + r_, y + r_), fill=(220, 240, 250, 255))
    # pilgrim walks in, then keeps walking as the wall slides by
    enter = ease_out((t - 0.6) / 1.4)
    pxx = lerp(-320, px, enter)
    walking = 1.0
    phase = t * 2 * math.pi * 1.4
    pil = pilgrim_layer(phase, wet=wet)
    pil.draw(c, pxx, 1300 - 545 + 10)
    # counter
    if t > 1.3:
        n = 1 + int(107 * ease((t - 1.6) / (D - 2.2)))
        lay = paper_text(f'{n} / 108', 120, '#f6ecd6', path=FONT_SANS, outline=('#1d3b56', 8))
        lay.draw_center(c, 540, 320, scale=lerp(0.7, 1, ease_back((t - 1.3) / 0.25)))
        pop(chip('गौमुख धाराएँ', size=50, bg='#b5833a', fg='#2b1a0c', seed=49, tilt=1.5), c, 540, 470, t - 1.5)
    return c


def s6(t, D):
    c = new_canvas()
    A['s6_bg'].draw(c, 0, 0)
    # trickle of water into the pool
    sh = int((t * 500) % 1200)
    flick = 0.85 + 0.15 * math.sin(t * 17) * math.sin(t * 7.3 + 1)
    arr = np.asarray(c, np.float32)
    rgb = arr[..., :3] + A['glow'] * (0.55 * flick * ease(t / 0.6))
    c = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)), 'RGB').convert('RGBA')
    # ripples
    ripple = []
    for k in range(3):
        ph = ((t * 0.6 + k / 3) % 1.0)
        rx, ry = 60 + 220 * ph, 14 + 50 * ph
        ripple.append(('line', circle_pts(540, 1170, rx, 40, ry) + [circle_pts(540, 1170, rx, 40, ry)[0]], 4))
    lay = make_layer(W, 300, [{'color': '#6fb3d6', 'alpha': 0.55, 'shadow': None, 'grain': False,
                               'shapes': [('line', [(x, y - 1020) for x, y in s[1]], 4) for s in ripple]}], pad=0, ss=1)
    lay.draw(c, 0, 1020)
    # reflection
    fl = flame_layer(t, 1.0)
    ref = fl.img.transpose(Image.FLIP_TOP_BOTTOM).resize((fl.img.width, int(fl.img.height * 0.45)))
    a = ref.getchannel('A').point(lambda v: int(v * 0.35))
    ref.putalpha(a)
    paste(c, ref, 540 - ref.width / 2, 1150)
    fl.draw_center(c, 540, 1150 - fl.h / 2 + 8)
    # diyas
    for k, x in enumerate((200, 880)):
        A['diya'].draw_center(c, x, 1100)
        small = flame_layer(t + k * 3.1, 0.22, seed=k + 3)
        small.draw_center(c, x, 1085 - small.h / 2)
    pop(A['t_jwala'], c, 540, 300, t - 0.3, dur=0.35)
    return c


def flame_layer(t, s=1.0, seed=0):
    q = math.floor(t * FPS)
    rr = np.random.default_rng(q * 7 + seed)

    def tongue(wd, ht, cx, base, jit):
        pts = []
        for k in range(21):
            u = k / 20
            yy = base - ht * u
            w = wd * math.sin(math.pi * min(1, u * 1.25)) * (1 - u) ** 0.4
            pts.append((cx - w + rr.normal(0, jit) - 18 * u * u * math.sin(t * 9 + seed), yy))
        for k in range(20, -1, -1):
            u = k / 20
            yy = base - ht * u
            w = wd * math.sin(math.pi * min(1, u * 1.25)) * (1 - u) ** 0.4
            pts.append((cx + w + rr.normal(0, jit) - 18 * u * u * math.sin(t * 9 + seed), yy))
        return pts

    h_ = 300 * (0.92 + 0.08 * math.sin(t * 13 + seed))
    items = [
        {'color': '#c0392b', 'shapes': [('poly', tongue(95, h_, 120, 330, 4))], 'shadow': None},
        {'color': '#e8892b', 'shapes': [('poly', tongue(70, h_ * 0.78, 120, 330, 3))], 'shadow': None},
        {'color': '#f7d154', 'shapes': [('poly', tongue(42, h_ * 0.5, 120, 330, 2))], 'shadow': None},
        {'color': '#4a90c8', 'shapes': [('ellipse', (92, 300, 148, 334))], 'shadow': None, 'alpha': 0.8},
    ]
    lay = make_layer(240, 340, items, pad=10, ss=1, seed=110)
    if s != 1.0:
        img = lay.img.resize((int(lay.img.width * s), int(lay.img.height * s)), Image.BICUBIC)
        lay = Layer(img, lay.pad * s)
    return lay


def s7(t, D):
    c = new_canvas()
    A['s7_bg'].draw(c, 0, 0)
    pos = {'fire': (300, 680), 'water': (780, 680), 'earth': (540, 1000)}
    starts = {'fire': 0.0, 'water': 0.7, 'earth': 1.35}
    frm = {'fire': (-300, 600), 'water': (1380, 600), 'earth': (540, 2200)}
    merge = ease((t - 2.45) / 0.75)
    for k in ('fire', 'water', 'earth'):
        a = t - starts[k]
        if a < 0:
            continue
        e = ease_out(a / 0.45)
        x = lerp(frm[k][0], pos[k][0], e)
        y = lerp(frm[k][1], pos[k][1], e)
        if merge > 0:
            cx, cy = 540, 820
            ang = math.atan2(y - cy, x - cx) + merge * math.pi
            rad = math.hypot(x - cx, y - cy) * (1 - merge)
            x, y = cx + rad * math.cos(ang), cy + rad * math.sin(ang)
        sc = 1 - 0.6 * merge
        if merge < 1:
            A['ic_' + k].draw_center(c, x, y, scale=sc)
            if merge < 0.05:
                pop(A['l_' + k], c, pos[k][0], pos[k][1] + 195 if k != 'earth' else pos[k][1] + 175, a - 0.3)
    if merge > 0.75:
        pop(A['emblem'], c, 540, 820, t - 3.0, dur=0.3)
        ring = chip('तीनों एक ही जगह', size=56, bg='#6b1d10', fg='#f6ecd6', seed=50)
        pop(ring, c, 540, 300, t - 3.05)
    return c


def s8(t, D):
    c = new_canvas()
    A['s8_bg'].draw(c, 0, 0)
    off = int((t * 260) % H)
    flow = A['s8_flow'][H - off:2 * H - off]
    fi = Image.fromarray(np.ascontiguousarray(flow), 'RGB').convert('RGBA')
    fi.putalpha(A['s8_river_mask'])
    c.alpha_composite(fi)
    A['s8_stones'].draw(c, 0, 0)
    A['s8_cliffs'].draw(c, 0, 0)
    pop(A['chip_kali'], c, 540, 620, t - 0.4)
    lift = ease((t - 3.2) / 0.9)
    if lift > 0:
        ov = Image.new('RGBA', (W, H), (20, 14, 10, int(150 * lift)))
        c.alpha_composite(ov)
    split = ease((t - 4.2) / 0.6)
    x = lerp(560, 540, lift)
    y = lerp(1560, 960, lift)
    sc = lerp(0.35, 2.6, lift)
    if split <= 0:
        A['stone_big'].draw_center(c, x, y, scale=sc)
    else:
        A['ammonite'].draw_center(c, x, y, scale=sc * lerp(0.9, 1.05, split))
        fade = 1 - ease((t - 4.7) / 0.5)
        if fade > 0:
            A['stone_l'].draw_center(c, x - 300 * split, y + 20 * split, scale=sc, alpha=fade)
            A['stone_r'].draw_center(c, x + 300 * split, y + 20 * split, scale=sc, alpha=fade)
    pop(A['t_shaligram'], c, 540, 300, t - 2.5, dur=0.35)
    return c


def s9(t, D):
    c = new_canvas()
    dusk = ease((t - 1.0) / (D - 2.0))
    sky = Image.blend(A['s9_skyA'].img, A['s9_skyB'].img, dusk)
    c.alpha_composite(sky)
    if dusk > 0.5:
        st = A['stars'].img.copy()
        st.putalpha(st.getchannel('A').point(lambda v: int(v * ease((dusk - 0.5) / 0.4))))
        c.alpha_composite(st)
    A['s9_far'].draw(c, -60, 480)
    A['s9_hill'].draw(c, 0, 0)
    A['s9_pathlay'].draw(c, 0, 0)
    tl = A['temple_glow'] if dusk > 0.55 else A['temple']
    tl.draw_center(c, 540, 930 - 0.42 * 450 + 0.42 * 0, scale=0.42)
    # pilgrim along path
    path = A['s9_path']
    seg = [math.hypot(path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1]) for i in range(len(path) - 1)]
    total = sum(seg)
    s = ease((t - 0.2) / (D - 3.6)) * total * 0.93 + total * 0.03
    acc = 0
    px, py, facing = path[0][0], path[0][1], 1
    for i, L in enumerate(seg):
        if acc + L >= s:
            u = (s - acc) / L
            px = lerp(path[i][0], path[i + 1][0], u)
            py = lerp(path[i][1], path[i + 1][1], u)
            facing = 1 if path[i + 1][0] > path[i][0] else -1
            break
        acc += L
    # diyas light as the pilgrim passes
    acc2 = 0
    for i, L in enumerate(seg):
        for j in (0.25, 0.75):
            dpos = acc2 + L * j
            dx = lerp(path[i][0], path[i + 1][0], j)
            dy = lerp(path[i][1], path[i + 1][1], j)
            ox = 70 if (i % 2) else -70
            A['diya'].draw_center(c, dx + ox, dy + 10, scale=0.35)
            if s > dpos:
                fl = flame_layer(t + i + j, 0.12, seed=i * 2 + int(j * 4))
                fl.draw_center(c, dx + ox, dy - fl.h / 2 + 4)
        acc2 += L
    moving = (t - 0.2) < (D - 3.6)
    phase = t * 2 * math.pi * 1.2 if moving else 0.0
    pil = pilgrim_layer(phase, bob=moving)
    sc = lerp(0.42, 0.22, clamp((1960 - py) / 1000))
    img = pil.img.resize((int(pil.img.width * sc), int(pil.img.height * sc)), Image.BICUBIC)
    if facing < 0:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    paste(c, img, px - img.width / 2, py - img.height + 24 * sc + 6)
    A['s9_fg'].draw(c, -40, 1560)
    pop(A['t_title2'], c, 540, 290, t - 5.95, dur=0.4)
    return c


def s0(t, D):
    """Cold-open hook: the fire beside water, with the question on screen from frame 0."""
    c = new_canvas()
    A['s6_bg'].draw(c, 0, 0)
    flick = 0.85 + 0.15 * math.sin(t * 17) * math.sin(t * 7.3 + 1)
    arr = np.asarray(c, np.float32)
    c = Image.fromarray(np.uint8(np.clip(arr[..., :3] + A['glow'] * 0.65 * flick, 0, 255)), 'RGB').convert('RGBA')
    fl = flame_layer(t, 1.35)
    ref = fl.img.transpose(Image.FLIP_TOP_BOTTOM).resize((fl.img.width, int(fl.img.height * 0.4)))
    ref.putalpha(ref.getchannel('A').point(lambda v: int(v * 0.35)))
    paste(c, ref, 540 - ref.width / 2, 1150)
    fl.draw_center(c, 540, 1150 - fl.h / 2 + 10)
    for k, x in enumerate((200, 880)):
        A['diya'].draw_center(c, x, 1100)
        small = flame_layer(t + k * 3.1, 0.22, seed=k + 3)
        small.draw_center(c, x, 1085 - small.h / 2)
    br = 1 + 0.025 * math.sin(t * 5)
    A['h1'].draw_center(c, 540, 300, scale=br)
    A['h2'].draw_center(c, 540, 480, scale=br)
    pop(A['h_stamp'], c, 790, 690, t - 3.95, dur=0.2, scale=1.0)
    return c


def s10(t, D):
    """Call to action: question -> comment prompt -> follow."""
    c = new_canvas()
    A['s10_bg'].draw(c, 0, 0)
    pop(A['q1'], c, 540, 440, t - 0.1)
    pop(A['q2'], c, 540, 580, t - 0.3, dur=0.3)
    fade = 1 - ease((t - 2.4) / 0.3)
    if fade > 0:
        A['temple'].draw_center(c, 540, 960, scale=0.42 * (0.9 + 0.1 * fade), alpha=fade)
    pop(A['bubble'], c, 540, 960, t - 2.6, dur=0.3)
    pop(A['c_label'], c, 540, 735, t - 2.55)
    if t > 3.7:
        sc = 1 + 0.04 * math.sin((t - 3.7) * 6) * math.exp(-(t - 3.7) * 0.8)
        pop(A['c_jay'], c, 540, 945, t - 3.7, dur=0.3, scale=sc)
    pop(A['next'], c, 540, 1185, t - 5.2)
    if t > 5.2:
        pulse = 1 + 0.05 * max(0.0, math.sin((t - 5.2) * 5))
        pop(A['follow'], c, 540, 1585, t - 5.2, dur=0.3, scale=pulse)
    return c


SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]


def scene_frame(k, t):
    D = BOUNDS[k + 1] - BOUNDS[k]
    return SCENES[k](max(0.0, t - BOUNDS[k]), D)


@functools.lru_cache(None)
def tear_edge(k):
    r = np.random.default_rng(500 + k)
    xs = np.arange(W)
    e = np.zeros(W)
    for f, a in ((1 / 160, 18), (1 / 55, 8), (1 / 17, 4)):
        e += a * np.sin(xs * f * 2 * math.pi + r.uniform(0, 6))
    e += r.normal(0, 1.6, W)
    return e


def frame(t):
    k = max(i for i in range(len(SCENES)) if BOUNDS[i] <= t)
    nb = BOUNDS[k + 1] if k + 1 < len(SCENES) else None
    if nb is not None and t >= nb - TR / 2:
        k_prev, k_next = k, k + 1
    elif k > 0 and t < BOUNDS[k] + TR / 2:
        k_prev, k_next = k - 1, k
    else:
        img = scene_frame(k, t)
        draw_caption(img, t)
        return img.convert('RGB')
    b = BOUNDS[k_next]
    p = ease_out((t - (b - TR / 2)) / TR)
    a = np.asarray(scene_frame(k_prev, t).convert('RGB'), np.float32)
    bimg = np.asarray(scene_frame(k_next, t).convert('RGB'), np.float32)
    edge = (H + 80) * (1 - p) - 40 + tear_edge(k_next)
    yy = np.arange(H)[:, None]
    m_new = yy >= edge[None, :]
    out = np.where(m_new[..., None], bimg, a)
    # torn white fibre edge + shadow on the old sheet
    fib = (yy >= edge[None, :] - 7) & ~m_new
    out[fib] = (251, 246, 234)
    sh = np.clip((edge[None, :] - 7 - yy) / 40, 0, 1)
    shade = np.where((yy < edge[None, :] - 7), 1 - 0.35 * (1 - sh), 1)
    out *= shade[..., None]
    img = Image.fromarray(np.uint8(np.clip(out, 0, 255)), 'RGB').convert('RGBA')
    draw_caption(img, t)
    return img.convert('RGB')


def render_index(i):
    return frame(i / FPS).tobytes()


def main():
    build_assets()
    if sys.argv[1] == 'cover':
        global NO_POPS
        NO_POPS = True
        c = s2(4.9, 5.1)
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        for y in range(0, 700):
            dr.line([(0, y), (W, y)], fill=(20, 12, 8, int(150 * (1 - y / 700))))
        c.alpha_composite(ov)
        paper_text('मुक्तिनाथ', 210, '#f39a3c', outline=('#6b1d10', 11)).draw_center(c, 540, 300)
        chip('MUKTINATH TEMPLE • NEPAL', size=54, bg='#2b3358', fg='#f6ecd6', path='/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf',
             seed=130, tilt=-1.5).draw_center(c, 540, 480)
        chip('पानी के साथ जलती आग!', size=66, bg='#b3261e', fg='#f6ecd6', seed=131, tilt=2).draw_center(c, 540, 1500)
        c.convert('RGB').save(sys.argv[2])
        return
    if sys.argv[1] == 'still':
        outdir = sys.argv[2]
        for ts in sys.argv[3:]:
            frame(float(ts)).save(os.path.join(outdir, f'f_{float(ts):05.2f}.png'))
        return
    out = sys.argv[2]
    n = int(round(DUR * FPS))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
           '-r', str(FPS), '-i', '-', '-vf', 'fps=30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17',
           '-pix_fmt', 'yuv420p', out]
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

#!/usr/bin/env python3
"""Nidhivan, Vrindavan: stylized 2D cartoon reel (free: numpy + Pillow, look/cartoon2d.py).

    python3 nidhivan2d.py still build/st 0.5 6 12        # stills
    python3 nidhivan2d.py cover upload/cover_1080x1920.png
    python3 nidhivan2d.py frames build/picture.mp4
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
from PIL import Image, ImageDraw

import nv_timeline as TL
import render as mk
import lepakshi as lp
import look
from paper import FONT_SANS, H, W, chip, clamp, ease, ease_back, ease_out, lerp, paper_text

FPS = 30
DUR = TL.DUR
B = TL.scene_bounds()
CAPS = [tuple(c) for c in TL.captions()]
TR = 0.4
pop = mk.pop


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


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


# ================================================================ text
A = {}


def build_assets():
    if A:
        return
    lp.build_assets()
    A.update({k: lp.A[k] for k in ('b_like', 'b_share', 'b_follow')})
    o = ('#2a0a2a', 11)
    A['h1'] = paper_text('क्या आप यहाँ', 100, '#ffffff', path=FONT_SANS, outline=o)
    A['h2'] = paper_text('एक रात रुक सकते हैं?', 104, '#ffd23a', path=FONT_SANS, outline=o)
    A['t_title'] = paper_text('निधिवन', 200, '#ffd23a', path=FONT_SANS, outline=('#2a0a2a', 14))
    A['t_place'] = chip('वृंदावन, उत्तर प्रदेश', size=58, bg='#13a3a8', fg='#ffffff', seed=120, tilt=-1.5)
    A['chip_aarti'] = chip('शाम की आरती के बाद', size=60, bg='#f6ecd6', fg='#6b1d10', seed=121, tilt=1.5)
    A['t_closed'] = paper_text('रात को प्रवेश बंद', 110, '#ff5a3a', path=FONT_SANS, outline=o)
    A['chip_rang'] = chip('रंग महल', size=70, bg='#ff5a8a', fg='#ffffff', seed=122, tilt=-1.5)
    for k, (n, s) in enumerate([('water', 'पानी'), ('datun', 'दातुन'), ('paan', 'पान'), ('sweets', 'मिठाई')]):
        A['p_' + n] = chip(s, size=56, bg=['#13a3a8', '#b07a3a', '#2e9a4a', '#ff8a1a'][k], fg='#ffffff', seed=130 + k, tilt=[-2, 2, -1.5, 1.5][k])
    A['chip_belief'] = chip('मान्यता', size=52, bg='#2b3358', fg='#f6ecd6', seed=140, tilt=2)
    A['chip_morning'] = chip('सुबह', size=60, bg='#ffd23a', fg='#3a0a0a', seed=141, tilt=-2)
    A['t_paan'] = paper_text('पान खाया हुआ!', 110, '#ffd23a', path=FONT_SANS, outline=o)
    A['t_raas'] = paper_text('रास लीला', 140, '#ffd23a', path=FONT_SANS, outline=o)
    A['chip_tulsi'] = chip('तुलसी के पेड़: जोड़ों में', size=58, bg='#2e9a4a', fg='#ffffff', seed=142, tilt=-1.5)
    A['chip_gopi'] = chip('रात को गोपियाँ?', size=60, bg='#c2185b', fg='#ffffff', seed=143, tilt=1.5)
    A['chip_haridas'] = chip('स्वामी हरिदास', size=62, bg='#f6ecd6', fg='#6b1d10', seed=144, tilt=1.5)
    A['t_bihari'] = paper_text('बाँके बिहारी जी', 120, '#ffd23a', path=FONT_SANS, outline=o)
    A['chip_dusk'] = chip('शाम होते ही', size=60, bg='#2b3358', fg='#f6ecd6', seed=145, tilt=-1.5)
    A['t_leave'] = paper_text('सब वन छोड़ देते हैं!', 100, '#ffffff', path=FONT_SANS, outline=o)
    A['q1'] = paper_text('क्या आप', 110, '#ffffff', path=FONT_SANS, outline=o)
    A['q2'] = paper_text('एक रात रुकेंगे?', 120, '#ffd23a', path=FONT_SANS, outline=o)
    A['c_radhe'] = paper_text('राधे राधे', 120, '#ff9ac8', path=FONT_SANS, outline=o)


def darken(c, k, col=(0, 0, 0)):
    if k > 0:
        c.alpha_composite(Image.new('RGBA', (W, H), col + (int(255 * clamp(k)),)))
    return c


def fireflies(c, t, n=40, seed=2):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    rng = np.random.default_rng(seed)
    for k in range(n):
        x0, y0, sp, ph = rng.uniform(0, W), rng.uniform(500, 1700), rng.uniform(0.3, 0.8), rng.uniform(0, 6.28)
        x = x0 + 60 * math.sin(t * sp + ph)
        y = y0 + 40 * math.sin(t * sp * 1.3 + ph * 2)
        a = int(200 * (0.5 + 0.5 * math.sin(t * 3 + ph)))
        dr.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(255, 230, 120, a // 3))
        dr.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 250, 200, a))
    c.alpha_composite(ov)


# ================================================================ 2D world
import chars2d as C
import sets2d as S2

BW = S2.BW
_rs = {}


def sized(key, img, h):
    """cached resize of a sprite to height h (rounded to 4 px)"""
    h = max(8, int(round(h / 4)) * 4)
    k = (key, h)
    if k not in _rs:
        if len(_rs) > 600:
            _rs.clear()
        _rs[k] = img.resize((max(1, int(img.width * h / img.height)), h), Image.LANCZOS)
    return _rs[k]


def put(c, key, img, x, y, h, anchor='bottom', alpha=1.0, flip=False, rot=0.0):
    """paste a sprite with its bottom-centre (or centre) at x, y, scaled to height h"""
    sp = sized(key + ('f' if flip else '') , img.transpose(Image.FLIP_LEFT_RIGHT) if flip else img, h) if flip else sized(key, img, h)
    if rot:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True, center=None)
    if alpha < 1:
        sp = sp.copy()
        sp.putalpha(sp.getchannel('A').point(lambda v: int(v * alpha)))
    x0 = int(x - sp.width / 2)
    y0 = int(y - sp.height) if anchor == 'bottom' else int(y - sp.height / 2)
    paste(c, sp, x0, y0)


def paste(c, sp, x0, y0):
    """alpha-composite with clipping on every side (sprites may leave the frame)"""
    l, t_ = max(0, -x0), max(0, -y0)
    r, b_ = min(sp.width, c.width - x0), min(sp.height, c.height - y0)
    if r > l and b_ > t_:
        c.alpha_composite(sp, (x0 + l, y0 + t_), (l, t_, r, b_))


def layer(c, img, pan=0.0, zoom=1.0, f=1.0, oy=0.0):
    """paste a wide layer with parallax: f = depth factor (0 far .. 1 near)"""
    z = 1 + (zoom - 1) * f
    w, h = int(img.width * z), int(img.height * z)
    im = img if z == 1 else img.resize((w, h), Image.BILINEAR)
    x0 = int((W - w) / 2 - pan * f)
    y0 = int((H - h) / 2 + oy * f)
    paste(c, im, x0, y0)


def sx(x, pan=0.0, zoom=1.0, f=1.0):
    """screen x of a layer-space x (layer centred at BW/2)"""
    z = 1 + (zoom - 1) * f
    return W / 2 + (x - BW / 2) * z - pan * f


def sy(y, zoom=1.0, f=1.0, oy=0.0):
    z = 1 + (zoom - 1) * f
    return H / 2 + (y - H / 2) * z + oy * f


def blink_at(t, seed=0):
    return 1 if ((t + seed * 1.37) % 3.1) < 0.12 else 0


def q15(t):
    """stop-motion pose clock: 15 drawings a second"""
    return int(t * 15)


def glow_spot(c, x, y, r, col=(255, 200, 100), k=0.5):
    ov = Image.new('RGBA', (int(2 * r), int(2 * r)), (0, 0, 0, 0))
    yy, xx = np.mgrid[0:int(2 * r), 0:int(2 * r)]
    d = np.hypot(xx - r, yy - r) / r
    a = (np.clip(1 - d, 0, 1) ** 2 * 255 * k).astype(np.uint8)
    arr = np.dstack([np.full_like(a, col[0]), np.full_like(a, col[1]), np.full_like(a, col[2]), a])
    paste(c, Image.fromarray(arr, 'RGBA'), int(x - r), int(y - r))


GROVE_TREES = [(-80, 1150, 430, 1), (300, 1120, 380, 2), (980, 1130, 400, 3), (1380, 1160, 440, 4), (640, 1090, 300, 5),
               (160, 1300, 640, 6), (1140, 1320, 660, 7)]


def grove(c, t, kind='dusk', pan=0.0, zoom=1.0, near=True, trees=GROVE_TREES, skip=()):
    layer(c, S2.sky(kind), pan, zoom, 0.1)
    layer(c, S2.skyline((70, 40, 110) if kind == 'night' else (110, 56, 130)), pan, zoom, 0.25, oy=0)
    c_ = c
    g = S2.ground_layer((64, 122, 66) if kind != 'night' else (44, 92, 70), (118, 96, 64) if kind != 'night' else (90, 76, 70),
                        horizon=1080)
    layer(c_, g, pan, zoom, 0.5)
    for i, (x, y, h, s) in enumerate(trees):
        if i in skip:
            continue
        f = 0.5 + 0.5 * (y - 1080) / 300
        put(c, ('tulsi', s, h), S2.tulsi(s, 520), sx(x, pan, zoom, f), sy(y, zoom, f), h * (1 + (zoom - 1) * f))


def diyas(c, pts, t, h=110):
    for k, (x, y) in enumerate(pts):
        fl = 1 + 0.06 * math.sin(t * 9 + k)
        glow_spot(c, x, y - h * 0.55, h * 1.1 * fl, (255, 190, 90), 0.45)
        put(c, ('diya',), S2.diya(1.0), x, y, h)


# ================================================================ scenes
def s0(t, D):  # hook: could you stay one night here?  This is Nidhivan, Vrindavan!
    pan = -30 + 40 * smooth(t / D)
    zoom = 1.0 + 0.06 * smooth(t / D)
    c = Image.new('RGBA', (W, H))
    grove(c, t, 'dusk', pan, zoom)
    sw = 2.0 * math.sin(t * 2.2)
    glow_spot(c, 540, 1000, 520, (255, 200, 110), 0.55)
    put(c, ('kr', blink_at(t)), C.krishna(blink_at(t)), 540, 1640, 1180, rot=sw)
    diyas(c, [(220, 1700), (860, 1700)], t)
    fireflies(c, t)
    ti = line_t('hook', 1)
    if t < ti:
        pop(A['h1'], c, 540, 200, t, dur=0.25)
        pop(A['h2'], c, 540, 330, t - 0.25, dur=0.3)
    else:
        lt = t - ti
        pop(A['t_title'], c, 540, 260, lt, dur=0.35)
        pop(A['t_place'], c, 540, 420, lt - 0.3, dur=0.3)
    return c


def s1(t, D):  # after evening aarti the gates close; no one stays inside at night
    zoom = 1.0 + 0.08 * smooth(t / D)
    close = smooth((t - 2.2) / 1.6)
    c = Image.new('RGBA', (W, H))
    layer(c, S2.sky('dusk'), 0, zoom, 0.1)
    layer(c, S2.gate_bg(), 0, zoom, 1.0)
    # doors fill the arch: arch in layer coords x 460..840, y 730..1290
    dq = int(round(close * 10))
    put(c, ('door', dq), S2.door(dq), sx(BW / 2, 0, zoom), sy(1290, zoom), 560 * zoom)
    glow_spot(c, sx(BW / 2 - 290, 0, zoom), sy(560, zoom), 160, (255, 190, 90), 0.4 + 0.08 * math.sin(t * 9))
    glow_spot(c, sx(BW / 2 + 290, 0, zoom), sy(560, zoom), 160, (255, 190, 90), 0.4 + 0.08 * math.sin(t * 9 + 1))
    pop(A['chip_aarti'], c, 540, 230, t - 0.1, dur=0.3)
    if close > 0.98:
        pop(A['t_closed'], c, 540, 370, t - 3.8, dur=0.3)
    return darken(c, 0.3 * close, (10, 10, 50))


def room(c, t, D, morning=False, push=0.08):
    zoom = 1.0 + push * smooth(t / D)
    pan = 20 * math.sin(t * 0.4)
    layer(c, S2.room_bg(morning), pan, zoom, 0.6)
    return pan, zoom


def s2(t, D):  # Rang Mahal: a sandalwood bed each night… water, datun, paan, sweets
    c = Image.new('RGBA', (W, H))
    pan, zoom = room(c, t, D)
    put(c, ('bed', 0), S2.bed(False), sx(BW / 2 - 60, pan, zoom, 0.85), sy(1500, zoom, 0.85), 560 * (1 + (zoom - 1) * 0.85) * 1.1)
    vis = []
    for sub, dt in (('पानी', 0), ('पानी', 0.55), ('पान और', 0), ('पान और', 0.6)):
        vis.append(1 if t >= cap_t(sub) - B[2] + dt else 0)
    tp = S2.table_props(*vis)
    put(c, ('tbl', *vis), tp, sx(BW / 2 + 300, pan, zoom, 1.0), sy(1760, zoom, 1.0), 420 * (1 + (zoom - 1)) * 1.05)
    diyas(c, [(sx(BW / 2 - 470, pan, zoom, 1.0), 1800)], t, 120)
    pop(A['chip_rang'], c, 540, 230, t - 0.05, dur=0.3)
    for k, n in enumerate(('water', 'datun', 'paan', 'sweets')):
        ts = cap_t('पानी' if k < 2 else 'पान और') - B[2] + [0, 0.55, 0, 0.6][k]
        pop(A['p_' + n], c, [250, 430, 650, 840][k], 1120, t - ts, dur=0.25)
    return c


def s3(t, D):  # it is believed: in the morning the bed is found messed up, the paan eaten
    c = Image.new('RGBA', (W, H))
    pan, zoom = room(c, t, D, morning=True, push=0.12)
    put(c, ('bed', 1), S2.bed(True), sx(BW / 2 - 60, pan, zoom, 0.85), sy(1500, zoom, 0.85), 560 * (1 + (zoom - 1) * 0.85) * 1.1)
    put(c, ('tbl', 'e'), S2.table_props(1, 1, 1, 1, True), sx(BW / 2 + 300, pan, zoom, 1.0), sy(1760, zoom, 1.0), 420 * zoom * 1.05)
    c.alpha_composite(S2.light_shaft())
    pop(A['chip_belief'], c, 540, 230, t - 0.05, dur=0.3)
    pop(A['chip_morning'], c, 540, 340, t - (cap_t('सुबह पलंग') - B[3]), dur=0.3)
    pop(A['t_paan'], c, 540, 470, t - (cap_t('और पान खाया') - B[3]) - 0.2, dur=0.3)
    return c


def raas_circle(c, t, cx=540, cy=1060, rx=420, ry=170, n=6, base_h=640, center=True, speed=24):
    items = []
    for k in range(n):
        a = math.radians(t * speed + k * 360 / n)
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        items.append((y, 'g', k, x))
    if center:
        items.append((cy - 20, 'kr', 0, cx - 80))
        items.append((cy - 15, 'ra', 0, cx + 110))
    items.sort()
    for y, kind, k, x in items:
        sc = 0.72 + 0.28 * (y - (cy - ry)) / (2 * ry)
        if kind == 'g':
            pose = (q15(t) // 2 + k * 3) % 8
            put(c, ('g', k, pose, blink_at(t, k)), C.gopi(k, pose, blink_at(t, k)), x, y + 120 * sc, base_h * sc * 1.05)
        elif kind == 'kr':
            glow_spot(c, x, y - 300, 380, (255, 210, 120), 0.45)
            put(c, ('kr', blink_at(t)), C.krishna(blink_at(t)), x, y + 140, base_h * 1.12, rot=2 * math.sin(t * 2.2))
        else:
            pose = (q15(t) // 2) % 8
            put(c, ('ra', pose), C.gopi(0, pose, 0, radha=True), x, y + 140, base_h * 1.02)


def s4(t, D):  # it is said Krishna performs raas here at night with Radha and the gopis
    c = Image.new('RGBA', (W, H))
    grove(c, t, 'night', 30 * math.sin(t * 0.4), 1.0, trees=GROVE_TREES[:5])
    raas_circle(c, t)
    fireflies(c, t, 50, 4)
    pop(A['t_raas'], c, 540, 250, t - 0.6, dur=0.35)
    return c


def s5(t, D):  # these short tangled tulsi trees grow in pairs… at night they become the gopis
    tm = cap_t('यही गोपियाँ') - B[5]
    u = smooth((t - tm) / 0.8)
    kind = 'dusk' if u < 0.5 else 'night'
    zoom = 1.0 + 0.06 * smooth(t / D)
    c = Image.new('RGBA', (W, H))
    grove(c, t, kind, 0, zoom, trees=GROVE_TREES[:5])
    spots = [(250, 1320, 700), (830, 1330, 720), (540, 1200, 540)]
    for i, (x, y, h) in sorted(enumerate(spots), key=lambda e: e[1][1]):
        if u < 1:
            put(c, ('tulsi', 20 + i, int(h * (1 - u * 0.6))), S2.tulsi(20 + i, 520), x, y, h * (1 - 0.6 * u), alpha=1 - u)
        if u > 0:
            pose = (q15(t) // 2 + i * 3) % 8
            glow_spot(c, x, y - h * 0.5, h * 0.6, (255, 180, 220), 0.35 * u)
            put(c, ('g', i + 1, pose, 0), C.gopi(i + 1, pose, 0), x, y, h * (0.4 + 0.6 * u), alpha=u)
    if u > 0:
        fireflies(c, t, 40, 5)
    pop(A['chip_tulsi'], c, 540, 230, t - 0.1, dur=0.3)
    pop(A['chip_gopi'], c, 540, 360, t - tm, dur=0.3)
    return c


def s6(t, D):  # Banke Bihari ji appeared here through Swami Haridas's devotion
    tb = cap_t('बाँके बिहारी') - B[6]
    u = smooth((t - tb + 0.2) / 0.8)
    zoom = 1.0 + 0.06 * smooth(t / D)
    c = Image.new('RGBA', (W, H))
    grove(c, t, 'dusk', 20, zoom, trees=GROVE_TREES[:5])
    put(c, ('tulsi', 9), S2.tulsi(9, 520), 250, 1150, 760)
    put(c, ('hd', blink_at(t, 2)), C.haridas(blink_at(t, 2)), 330, 1330, 720)
    if u > 0:
        glow_spot(c, 800, 1000, 420 * u, (255, 220, 130), 0.7 * u)
        put(c, ('bh',), C.bihari(), 800, 1330, 680 * (0.3 + 0.7 * u), alpha=min(1, u * 1.5))
    diyas(c, [(560, 1800), (1000, 1810)], t, 100)
    pop(A['chip_haridas'], c, 540, 230, t - (cap_t('स्वामी हरिदास') - B[6]), dur=0.3)
    pop(A['t_bihari'], c, 540, 370, t - tb, dur=0.35)
    return c


def s7(t, D):  # at dusk even monkeys and birds leave the forest
    c = Image.new('RGBA', (W, H))
    grove(c, t, 'dusk', 10 * t, 1.0)
    for k in range(3):
        tt = t - 0.35 * k
        x = -120 + 230 * tt + 150 * k
        y = 1220 + 50 * k
        if -200 < x < W + 200:
            put(c, ('mk', q15(t) // 2 % 4), C.monkey(q15(t) // 2 % 4), x, y, 300 + 40 * k)
    for k in range(7):
        rng = np.random.default_rng(k)
        x0, y0 = rng.uniform(100, 980), rng.uniform(900, 1150)
        tt = max(0.0, t - 0.22 * k)
        put(c, ('bd', (q15(t) + k) % 3), C.bird((q15(t) + k) % 3), x0 + 260 * tt, y0 - 300 * tt, 190, anchor='center')
    pop(A['chip_dusk'], c, 540, 230, t - 0.05, dur=0.3)
    pop(A['t_leave'], c, 540, 370, t - (cap_t('ये वन छोड़') - B[7]), dur=0.3)
    return darken(c, 0.35 * smooth(t / D), (20, 10, 60))


def s8(t, D):  # CTA: would you stay a night in Nidhivan?  Radhe Radhe, follow
    c = Image.new('RGBA', (W, H))
    grove(c, t, 'night', 15 * math.sin(t * 0.5), 1.03)
    glow_spot(c, 540, 1050, 560, (255, 200, 120), 0.5)
    put(c, ('kr', blink_at(t)), C.krishna(blink_at(t)), 400, 1690, 1080, rot=2 * math.sin(t * 2.2))
    pose = (q15(t) // 3) % 8
    put(c, ('ra', pose), C.gopi(0, pose, 0, radha=True), 790, 1700, 900)
    diyas(c, [(150, 1800), (950, 1810)], t)
    fireflies(c, t, 50, 6)
    pop(A['q1'], c, 540, 210, t - 0.05, dur=0.3)
    pop(A['q2'], c, 540, 340, t - 0.3, dur=0.3)
    tb = line_t('cta', 1) - B[8]
    pop(A['c_radhe'], c, 540, 1110, t - tb, dur=0.3)
    for key, x, dt in (('b_like', 250, 0.3), ('b_share', 540, 0.5), ('b_follow', 830, 0.7)):
        ts = tb + dt
        pulse = 1 + 0.06 * max(0.0, math.sin((t - ts) * 6)) * math.exp(-max(0.0, t - ts) * 0.6)
        pop(A[key], c, x, 1240, t - ts, dur=0.25, scale=pulse)
    return c


def cover_frame():
    c = Image.new('RGBA', (W, H))
    grove(c, 1.0, 'dusk', 0, 1.0)
    glow_spot(c, 540, 1000, 560, (255, 200, 110), 0.55)
    put(c, ('kr', 0), C.krishna(0), 420, 1660, 1120)
    put(c, ('ra', 2), C.gopi(0, 2, 0, radha=True), 800, 1680, 900)
    diyas(c, [(150, 1780), (950, 1790)], 1.0)
    fireflies(c, 1.0)
    A['h2'].draw_center(c, 540, 300, scale=1.0)
    A['t_title'].draw_center(c, 540, 1480, scale=0.95)
    A['t_place'].draw_center(c, 540, 1640)
    return c


SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8]
assert len(SCENES) == len(B) - 1, (len(SCENES), B)


def scene_frame(k, t):
    D = B[k + 1] - B[k]
    return SCENES[k](max(0.0, t - B[k]), D)


def key_moments():
    return [(line_t('hook', 1), 540, 900, 0.6), (B[4] + 0.6, 540, 900, 0.9), (cap_t('यही गोपियाँ'), 540, 1000, 1.15),
            (cap_t('बाँके बिहारी'), 760, 900, 1.15), (B[8] + 0.2, 540, 900, 0.6)]


KINDS = {0: ('sparks',), 1: ('sparks', 'smoke'), 2: ('petals', 'smoke'), 3: ('petals',), 4: ('petals', 'sparks'),
         5: ('sparks',), 6: ('sparks', 'smoke'), 7: (), 8: ('petals', 'sparks')}


def finish(img, t):
    k = max(i for i in range(len(SCENES)) if B[i] <= t)
    fl, bk = [], 0.0
    for tk, x, y, amp in key_moments():
        u = t - tk
        if -0.1 < u < 1.4:
            e = amp * math.exp(-max(0.0, u) / 0.35) * clamp((u + 0.1) / 0.1)
            fl.append((x, y, e))
            bk = max(bk, 0.5 * e if amp > 1.1 else 0.0)
    return look.finish(img, t, KINDS.get(k, ('sparks',)), fl, bk, seed=k)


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
    build_assets()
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
        c = cover_frame()
        c = look.finish(c, 0.5, ('sparks', 'petals'), [(600, 1060, 0.3)], 0.0)
        c.convert('RGB').save(sys.argv[2])
        return
    out = sys.argv[2]
    n = int(round(DUR * FPS))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out]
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

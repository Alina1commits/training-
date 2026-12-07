#!/usr/bin/env python3
"""Tanot Mata REDO — new standard style: 2D cartoon jawans, goddess, king and props (tn_chars2d.py) on the paper-cut
desert sets of tanot.py, vivid colour, same Kokoro voice; hook first (tn2_timeline.py: 1965 lines, then "तनोट माता!").

usage: tanot2d.py frames OUT.mp4 | still OUTDIR T... | cover OUT.png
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
from PIL import Image

import tn2_timeline as TL
import tanot as tn                 # the paper-cut desert, temple, fence, sign, stambh, chips
import tn_chars2d as C
import render as mk
import unakoti as uk
import look
from paper import FONT_SANS, FONT_SERIF, H, W, Layer, chip, clamp, ease, ease_out, lerp, paper_text, paste, sky_bands

FPS = 15
DUR = TL.DUR
B = TL.scene_bounds()
CAPS = [tuple(c) for c in TL.captions()]
tn.TL, tn.B, tn.CAPS, tn.DUR = TL, B, CAPS, DUR
TR = 0.4
pop = mk.pop
LATIN = tn.LATIN
A = tn.A
cap_t, line_t, draw_caption = tn.cap_t, tn.line_t, tn.draw_caption


def blink_at(t, off=0.0):
    return 1 if (t + off) % 3.1 < 0.12 else 0


@functools.lru_cache(maxsize=256)
def sized(key, h, flip=False):
    fn, args = key
    img = getattr(C, fn)(*args)
    img = img.resize((max(1, int(img.width * h / img.height)), int(h)), Image.LANCZOS)
    return img.transpose(Image.FLIP_LEFT_RIGHT) if flip else img


def put(c, key, x, y, h, flip=False, alpha=1.0):
    img = sized(key, int(h), flip)
    if alpha < 1:
        img = img.copy()
        img.putalpha(img.getchannel('A').point(lambda v: int(v * alpha)))
    paste(c, img, x - img.width / 2, y - img.height)
    return img


def build_assets():
    if 'g_goddess' in A:
        return
    tn.build_assets()
    BANDS = [380, 720, 980, 1180]
    # brighter, saturated skies (vivid rule), dunes warmed up
    A['sky_night'] = sky_bands(['#1a1050', '#2e1a6e', '#4a2280', '#8a2e7a', '#d0506a'], BANDS, seed=31)
    A['sky_day'] = sky_bands(['#1fa6c9', '#3dbbd6', '#7fd3dc', '#f2dc9a', '#ffc070'], BANDS, seed=32)
    A['sky_dusk'] = sky_bands(['#3a1a6a', '#8a2a7a', '#d8405a', '#f57a3a', '#ffb43a'], BANDS, seed=33)
    A['sky_dawn'] = sky_bands(['#3a3a9a', '#7a4aa0', '#e0608a', '#ff9a5a', '#ffd27a'], BANDS, seed=34)
    A['dune_far'] = tn.dunes_layer(72, '#f6b766', 120, 40)
    A['dune_mid'] = tn.dunes_layer(73, '#eb9a44', 100, 55)
    A['dune_near'] = tn.dunes_layer(74, '#d07a2c', 80, 60, freq=1.3)
    A['n_far'] = tn.dunes_layer(72, '#6a3a7a', 120, 40)
    A['n_mid'] = tn.dunes_layer(73, '#552a66', 100, 55)
    A['n_near'] = tn.dunes_layer(74, '#3e1e50', 80, 60, freq=1.3)
    s = C.shell(True).resize((63, 140), Image.LANCZOS)
    pad = Image.new('RGBA', (63 + 24, 140 + 24), (0, 0, 0, 0))
    pad.alpha_composite(s, (12, 12))
    A['shell'] = Layer(pad, 12)                                    # 2D cartoon shell for tanot.shells()
    A['museum_bg'] = sky_bands(['#7a2a1a', '#8a321e', '#9a3a22', '#7a2a1a', '#5a1e12'], [400, 800, 1100, 1250], seed=90)
    A['g_goddess'] = uk.glow_arr(540, 760, 420, (255, 200, 110))
    A['g_thali'] = uk.glow_arr(540, 1000, 200, (255, 190, 90))
    A['h1965'] = paper_text('1965', 230, '#ffd23a', path=FONT_SANS, outline=('#2a0a10', 12))
    A['t_title'] = paper_text('तनोट माता', 200, '#ffd23a', outline=('#3b0a08', 12))
    A['chip_shield'] = chip('माता का कवच', size=58, bg='#d9a43b', fg='#2b1a0c', seed=140, tilt=-1.5)
    A['q1'] = paper_text('जवानों के साथ', 104, '#ffffff', path=FONT_SANS, outline=('#2a0a10', 9))
    A['q2'] = paper_text('आरती करेंगे?', 112, '#ffd23a', path=FONT_SANS, outline=('#2a0a10', 10))
    A['c_jay'] = paper_text('जय तनोट माता', 112, '#ffd23a', path=FONT_SERIF, outline=('#2a0a10', 10))


def new_canvas():
    return Image.new('RGBA', (W, H), (0, 0, 0, 255))


def aarti_flame(c, x, base, h, t):
    """flame on the diya of a jawan sprite (pose 2) drawn at feet (x, base) with height h"""
    s = h / 1180
    fl = mk.flame_layer(t, 0.26 * s / 0.6, seed=4)
    fl.draw_center(c, x, base - h + 566 * s - fl.h / 2 + 6)


# ------------------------------------------------------------------ scenes
def s0(t, D):  # 1965… about 3000 shells rained down here
    c = new_canvas()
    t3k = cap_t('3000 गोले')
    tn.desert(c, night=True)
    flash = 0.4 * max(0.0, math.sin(t * 13)) * clamp((t - t3k) / 0.3)
    c = tn.temple(c, scale=lerp(0.8, 0.9, ease(t / D)), glow=0.35 + flash)
    tn.near_dune(c, night=True)
    tn.shells(c, t, 0.15, rate=2.4, n=40, mound=(90, 50, 100))
    if t < t3k:
        A['h1965'].draw_center(c, 540, 340, scale=1 + 0.03 * math.sin(t * 8))
        pop(A['chip_war'], c, 540, 530, t - 0.4)
    else:
        n = int(round(lerp(10, 3000, ease_out((t - t3k) / 1.8)), -1))
        paper_text(f'{n:,}', 200, '#ffd23a', path=FONT_SANS, outline=('#2a0a10', 11)).draw_center(c, 540, 330)
        A['chip_war'].draw_center(c, 540, 530)
    return c


def s1(t, D):  # but it is believed, not one shell that fell near the temple exploded
    c = new_canvas()
    tn.desert(c, night=True)
    t6 = cap_t('मंदिर के पास गिरा') - B[1]
    g = ease((t - t6 + 0.2) / 0.8)
    if g > 0:
        c = uk.add_glow(c, A['g_goddess'], 0.45 * g)
        put(c, ('goddess', (blink_at(t), 1)), 540, 1020 - 30 * g, 720, alpha=g)
    c = tn.temple(c, scale=0.86, glow=0.25 + 0.3 * g)
    tn.near_dune(c, night=True)
    tn.shells(c, t + 6, 0, rate=2.4, n=40, mound=(90, 50, 100))
    pop(A['chip_lore'], c, 540, 1560, t - 0.2)
    pop(A['chip_dud'], c, 540, 1680, t - t6 - 0.6, dur=0.3)
    return c


def s2(t, D):  # Tanot Mata!
    c = new_canvas()
    tn.desert(c, sky='sky_dusk')
    c = tn.temple(c, scale=lerp(0.78, 0.86, ease(t / D)), glow=0.8)
    tn.near_dune(c)
    pop(A['t_title'], c, 540, 340, t - 0.05, dur=0.3, scale=1 + 0.02 * math.sin(t * 6))
    pop(A['chip_place'], c, 540, 520, t - 0.35)
    return c


def s3(t, D):  # many unexploded shells are kept here in a museum
    c = new_canvas()
    A['museum_bg'].draw(c, 0, 0)
    c = uk.add_glow(c, A['g_thali'], 0.6)
    A['shelf'].draw_center(c, 540, 1150)
    for k in range(5):
        if t > 0.2 + 0.3 * k:
            put(c, ('shell', (True,)), 220 + k * 160, 1240 - 20 * (1 - ease_out((t - 0.2 - 0.3 * k) / 0.2)), 300)
    pop(A['chip_museum'], c, 540, 400, t - (cap_t('संग्रहालय') - B[3]))
    return c


def s4(t, D):  # ~120 km from Jaisalmer, near the Pakistan border
    c = new_canvas()
    p = ease(t / D)
    tn.desert(c, drift=p)
    A['fence'].draw(c, -30, 1000 - 10 * p)
    c = tn.temple(c, cx=lerp(600, 540, p), scale=lerp(0.62, 0.74, p))
    tn.near_dune(c, drift=p)
    x = lerp(1180, 760, ease_out(t / 3.5))
    put(c, ('jawan', (0, 0, blink_at(t))), x, 1440 + 6 * abs(math.sin(t * 6)), 480, flip=True)
    A['sign'].draw_center(c, 170, 1320)
    pop(A['chip_place'], c, 540, 300, t - 0.2)
    pop(A['chip_border'], c, 540, 450, t - (cap_t('पाकिस्तान सीमा') - B[4]))
    return c


def s5(t, D):  # and the priests here are… BSF jawans!
    c = new_canvas()
    tb = cap_t('बीएसएफ के जवान') - B[5]
    tn.desert(c, sky='sky_dusk')
    c = tn.temple(c, cx=540, scale=0.72, glow=0.35)
    tn.near_dune(c)
    pop(A['chip_priest'], c, 540, 300, t - 0.2)
    if t > tb - 0.15:
        e = ease_out((t - tb + 0.15) / 0.3)
        sway = 18 * math.sin((t - tb) * 2.4)
        c = uk.add_glow(c, A['g_thali'], 0.7 * e)
        h = 760 * lerp(0.85, 1.0, e)
        put(c, ('jawan', (2, 0, blink_at(t))), 540 + sway, 1560, h)
        aarti_flame(c, 540 + sway, 1560, h, t)
        pop(A['chip_bsf'], c, 540, 450, t - tb, dur=0.3)
    return c


def s6(t, D):  # since the war, the BSF looks after the temple
    c = new_canvas()
    tn.desert(c, sky='sky_day')
    A['fence'].draw(c, -30, 990)
    c = tn.temple(c, cx=540, scale=0.66)
    tn.near_dune(c)
    sal = 1 if t > 0.9 else 0
    for k, x in enumerate((210, 870)):
        put(c, ('jawan', (sal, k, blink_at(t, k))), x, 1500, 600, flip=(k == 1))
    pop(A['chip_bsf2'], c, 540, 300, t - (cap_t('सीमा सुरक्षा बल') - B[6]))
    pop(A['chip_aarti'], c, 540, 450, t - 2.2)
    return c


def s7(t, D):  # it is believed King Tanu Rao built it ~1200 years ago
    c = new_canvas()
    tn.desert(c, sky='sky_dawn')
    c = tn.temple(c, cx=770, scale=lerp(0.3, 0.6, ease_out((t - 1.0) / 1.6)), glow=0.3 * ease((t - 2.0) / 1.0))
    tn.near_dune(c)
    x = lerp(-200, 300, ease_out(t / 0.7))
    put(c, ('king', (blink_at(t),)), x, 1520, 760)
    pop(A['chip_1200'], c, 540, 300, t - (cap_t('1200 साल') - B[7]))
    pop(A['chip_king'], c, 540, 440, t - (cap_t('भाटी राजा') - B[7]))
    return c


def s8(t, D):  # Tanot Mata is believed to be a form of Hinglaj Mata
    c = new_canvas()
    tn.desert(c, sky='sky_dusk')
    g = ease((t - 0.1) / 0.6)
    c = uk.add_glow(c, A['g_goddess'], 0.9 * g)
    put(c, ('goddess', (blink_at(t), 0)), 540, 1330 + 60 * (1 - g), 1000, alpha=g)
    tn.near_dune(c)
    uk.fireflies(c, t, n=16, seed=5, ymin=500, ymax=1250, col=(255, 220, 140))
    pop(A['chip_hinglaj'], c, 540, 300, t - (cap_t('हिंगलाज') - B[8]), dur=0.3)
    return c


def s9(t, D):  # 1971 Longewala; the victory pillar
    c = new_canvas()
    tst = cap_t('विजय स्तंभ') - B[9]
    tn.desert(c, sky='sky_day')
    if t < tst - 0.6:
        x = lerp(1350, 560, ease_out(t / 1.6))
        tn.near_dune(c)
        put(c, ('tank', ()), x, 1330 + 3 * math.sin(t * 20), 330)
        pop(A['y1971'], c, 540, 320, t - 0.1, dur=0.35)
        pop(A['chip_longe'], c, 540, 490, t - (cap_t('लोंगेवाला') - B[9]))
    else:
        g = ease_out((t - tst + 0.6) / 0.9)
        c = tn.temple(c, cx=760, scale=0.55)
        st = A['stambh']
        img = st.img.crop((0, 0, st.img.width, int(st.pad + 900 * g + st.pad)))
        paste(c, img, 330 - st.img.width / 2, 1250 - 900 * g - st.pad)
        tn.near_dune(c)
        put(c, ('jawan', (1, 1, 0)), 580, 1320, 380)
        pop(A['chip_stambh'], c, 540, 330, t - tst)
    return c


def s10(t, D):  # CTA: will you do the aarti with the jawans?
    c = new_canvas()
    tn.desert(c, sky='sky_dusk')
    c = tn.temple(c, cx=540, base=1070, scale=0.6, glow=0.5)
    tn.near_dune(c)
    c = uk.add_glow(c, A['g_thali'], 0.6)
    for k, x in enumerate((300, 780)):
        sway = 10 * math.sin(t * 2.4 + k)
        put(c, ('jawan', (2, k, blink_at(t, k))), x + sway, 1060, 430)
        aarti_flame(c, x + sway, 1060, 430, t + k)
    pop(A['q1'], c, 540, 300, t - 0.05)
    pop(A['q2'], c, 540, 430, t - 0.3, dur=0.3)
    tb = line_t('cta', 1) - B[10]
    pop(A['c_jay'], c, 540, 1135, t - tb, dur=0.3, scale=0.8)
    for key, x, dt in (('b_like', 250, 0.6), ('b_share', 540, 0.85), ('b_follow', 830, 1.1)):
        ts = tb + dt
        pulse = 1 + 0.06 * max(0.0, math.sin((t - ts) * 6)) * math.exp(-max(0.0, t - ts) * 0.6)
        pop(A[key], c, x, 1262, t - ts, dur=0.25, scale=pulse)
    return c


def cover_frame():
    c = new_canvas()
    tn.desert(c, night=True)
    c = uk.add_glow(c, A['g_goddess'], 0.8)
    put(c, ('goddess', (0, 1)), 540, 1150, 900)
    c = tn.temple(c, scale=0.9, glow=0.6)
    tn.near_dune(c, night=True)
    tn.shells(c, 6.0, 0, rate=2.4, n=40, mound=(90, 50, 100))
    A['t_title'].draw_center(c, 540, 300)
    chip('TANOT MATA  |  JAISALMER', size=50, bg='#2b3358', fg='#f6ecd6', path=LATIN, seed=130, tilt=-1.5).draw_center(c, 540, 470)
    chip('3000 गोले… एक भी नहीं फटा!', size=66, bg='#b3261e', fg='#f6ecd6', seed=131, tilt=2).draw_center(c, 540, 1560)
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
    return [(cap_t('मंदिर के पास गिरा') + 0.4, 540, 700, 0.6), (B[2] + 0.1, 540, 900, 0.7),
            (cap_t('बीएसएफ के जवान') + 0.1, 540, 1000, 0.8), (cap_t('हिंगलाज') + 0.1, 540, 700, 0.6),
            (cap_t('विजय स्तंभ') + 0.3, 330, 700, 0.35)]


KINDS = {0: ('sparks',), 1: ('sparks', 'petals'), 2: ('petals',), 3: ('smoke',), 4: ('sparks',), 5: ('smoke', 'sparks'),
         6: ('petals',), 7: ('sparks',), 8: ('petals', 'sparks'), 9: ('sparks',), 10: ('petals', 'sparks')}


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

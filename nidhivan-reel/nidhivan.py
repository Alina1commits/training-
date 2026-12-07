#!/usr/bin/env python3
"""Nidhivan, Vrindavan: toon / cel-shaded 3D reel (free: numpy + Pillow, look/raster3d.py 'toon').

    python3 nidhivan.py still build/st 0.5 6 12        # stills
    python3 nidhivan.py cover upload/cover_1080x1920.png
    python3 nidhivan.py frames build/picture.mp4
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
import models3d as M
import poly3d as P3
import raster3d as R
from poly3d import Camera, box, col3, grid, merge, prism, sphere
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


# ================================================================ world
LIGHT_DUSK = dict(light=(-0.6, 0.55, -0.6), light_col=(1.0, 0.8, 0.6), ambient=(0.36, 0.32, 0.5))
LIGHT_NIGHT = dict(light=(0.5, 0.7, -0.5), light_col=(0.62, 0.72, 0.95), ambient=(0.34, 0.3, 0.52))
LIGHT_ROOM = dict(light=(-0.4, 0.7, -0.6), light_col=(0.78, 0.6, 0.45), ambient=(0.36, 0.28, 0.36))
LIGHT_MORN = dict(light=(-0.7, 0.6, -0.4), light_col=(0.9, 0.78, 0.6), ambient=(0.42, 0.38, 0.42))
INK = (36, 14, 30)

SKIES = {
    'dusk': [(0, (30, 60, 120)), (0.35, (40, 120, 160)), (0.58, (200, 80, 130)), (0.75, (250, 140, 60)), (1, (255, 190, 90))],
    'night': [(0, (12, 24, 70)), (0.4, (24, 70, 130)), (0.62, (90, 60, 140)), (0.8, (200, 90, 120)), (1, (240, 150, 90))],
    'gold': [(0, (40, 110, 170)), (0.4, (120, 180, 200)), (0.65, (250, 190, 110)), (1, (255, 220, 150))],
    'room': [(0, (120, 30, 50)), (1, (200, 70, 60))],
}


@functools.lru_cache(None)
def sky_img(kind, moon=(0.78, 0.16)):
    y = np.linspace(0, 1, H)[:, None, None]
    st = SKIES[kind]
    out = np.zeros((H, 1, 3), np.float32) + np.asarray(st[0][1], np.float32)
    for (a, ca), (b, cb) in zip(st, st[1:]):
        k = np.clip((y - a) / (b - a), 0, 1)
        out = np.where((y >= a) & (y <= b), np.asarray(ca) + (np.asarray(cb) - np.asarray(ca)) * k, out)
    img = np.repeat(out, W, 1)
    if moon and kind in ('dusk', 'night'):
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.hypot(xx - W * moon[0], yy - H * moon[1]) / W
        img += (np.exp(-(d / 0.13) ** 2) * 80)[..., None] * np.float32([1, 0.95, 0.8])
        img = np.where((d < 0.05)[..., None], np.float32([255, 246, 215]), img)
        rng = np.random.default_rng(3)
        for _ in range(140):
            x, yv = rng.integers(0, W), rng.integers(0, int(H * 0.45))
            img[yv:yv + 3, x:x + 3] = 235
    return Image.fromarray(np.uint8(np.clip(img, 0, 255)))


def ground(col=(58, 104, 56), col2=(96, 74, 50)):
    return grid(-12, 12, -6, 20, 20, 20, lambda X, Z: 0.06 * np.sin(X * 1.1) * np.cos(Z * 0.8),
                lambda cx, cy, cz, ny: np.stack([col[0] + (col2[0] - col[0]) * (0.5 + 0.5 * np.sin(cx * 0.7 + cz)),
                                                 col[1] + (col2[1] - col[1]) * (0.5 + 0.5 * np.sin(cx * 0.7 + cz)),
                                                 col[2] + (col2[2] - col[2]) * (0.5 + 0.5 * np.sin(cx * 0.7 + cz))], 1),
                jit=0.05)


@functools.lru_cache(None)
def tulsi_pair(seed, h=2.0):
    """two short tulsi trunks twisting round each other, with small-leaf canopies"""
    rng = np.random.default_rng(seed)
    P = []
    for ph in (0, math.pi):
        pts = []
        for k in range(7):
            u = k / 6
            a = ph + u * 3.2
            pts.append((0.18 * math.cos(a), u * h, 0.18 * math.sin(a)))
        for k in range(6):
            P.append(M.limb(pts[k], pts[k + 1], 0.09 - k * 0.008, 0.082 - k * 0.008, (104, 62, 46), n=8))
            P.append(sphere(0.082 - k * 0.008, (104, 62, 46), lat=4, lon=8, vary=0.02).xf(t=pts[k + 1]))
        for k in range(7):
            c = np.array(pts[-1]) + np.array((rng.uniform(-0.55, 0.55), rng.uniform(-0.45, 0.25), rng.uniform(-0.45, 0.45)))
            col = (40 + rng.integers(0, 30), 120 + rng.integers(0, 40), 62 + rng.integers(0, 20))
            P.append(sphere(rng.uniform(0.22, 0.36), col, lat=6, lon=10, vary=0.02, squash=(1.2, 0.8, 1.1)).xf(t=tuple(c)))
        for k in range(4):                                                            # purple tulsi flower spikes
            c = np.array(pts[-1]) + np.array((rng.uniform(-0.5, 0.5), rng.uniform(0.1, 0.35), rng.uniform(-0.4, 0.4)))
            P.append(prism(0.04, 0.0, 0.22, (150, 70, 170), n=6, vary=0.02).xf(t=tuple(c)))
    return merge(P)


def diya(x, y, z, fl=1.0):
    return [prism(0.1, 0.06, 0.06, (190, 90, 40), n=10, vary=0.02).xf(t=(x, y, z)),
            sphere(0.035, (255, 210, 120), lat=5, lon=8, E=2.0 * fl, vary=0, squash=(1, 1.8, 1)).xf(t=(x, y + 0.1, z))]


def dpoint(x, y, z, k=1.0):
    return ((x, y + 0.2, z), (0.6 * k, 0.36 * k, 0.12 * k), 1.3)


@functools.lru_cache(None)
def grove_static():
    S = [ground()]
    for i, (x, z, h) in enumerate([(-3.2, 3.0, 2.1), (3.0, 3.5, 2.2), (-1.2, 6.5, 2.0), (1.6, 7.5, 2.1), (-4.6, 7.0, 2.3),
                                   (4.8, 7.2, 2.1), (-6.5, 4.0, 2.2), (6.6, 4.5, 2.0), (0.2, 10.5, 2.2)]):
        S.append(tulsi_pair(10 + i, h).xf(t=(x, 0, z), ry=i * 47))
    return merge(S)


@functools.lru_cache(None)
def krishna(blink=0):
    return M.krishna_mesh(hi=True, blink=blink).xf(t=(0, 0.4, 0))


@functools.lru_cache(None)
def gopi(k, ph_q, blink=0):
    cols = [((200, 30, 60), (250, 150, 30), (255, 120, 170)), ((20, 140, 150), (240, 60, 90), (255, 200, 60)),
            ((240, 120, 20), (40, 120, 200), (255, 230, 120)), ((130, 40, 150), (255, 190, 40), (40, 200, 190)),
            ((30, 120, 70), (230, 40, 70), (255, 150, 60)), ((220, 50, 110), (30, 160, 140), (250, 220, 90))]
    a, b, c = cols[k % 6]
    return M.gopi_mesh(a, b, c, dance=ph_q * math.pi / 8, blink=blink)


@functools.lru_cache(None)
def radha(ph_q=0):
    return M.gopi_mesh((210, 20, 50), (255, 180, 30), (255, 90, 130), crown=True, dance=ph_q * math.pi / 8)


def blink_at(t, seed=0):
    u = (t + seed * 1.37) % 3.1
    return 1.0 if u < 0.12 else 0


def shoot(meshes, cam, sky='dusk', light=LIGHT_DUSK, points=(), fog=((120, 70, 120), 8, 26, 0.5), glow=None,
          glow_col=(255, 200, 90), glow_k=0.9):
    img = R.shade(meshes, cam, 'toon', bg=sky_img(sky), points=points, fog=fog, ss=1, ink=INK, **light)
    if glow is not None:
        img = P3.glow_behind(img, P3.mask(glow, cam), glow_col, spread=22, blur=26, strength=glow_k)
    return img.convert('RGBA')


def cam(pos, tgt, fov=44):
    return Camera(pos, tgt, fov=fov, size=(W, H))


# ---------------------------------------------------------------- props
@functools.lru_cache(None)
def gate_static():
    wall, trim = (226, 120, 90), (250, 200, 120)
    P = []
    for sg in (-1, 1):
        P.append(box(2.8, 2.6, 0.5, wall, vary=0.02).xf(t=(sg * 2.35, 0, 0)))
        P.append(box(0.5, 3.4, 0.6, trim, vary=0.02).xf(t=(sg * 1.1, 0, 0)))
        P.append(sphere(0.3, trim, lat=8, lon=12, vary=0.02, E=0.1).xf(t=(sg * 1.1, 3.6, 0)))
        P.append(box(2.8, 0.2, 0.6, trim, vary=0.02).xf(t=(sg * 2.35, 2.6, 0)))
    P.append(box(2.7, 0.5, 0.6, trim, vary=0.02).xf(t=(0, 3.0, 0)))
    P.append(prism(1.3, 0.0, 0.7, (240, 160, 60), n=4, vary=0.02, E=0.1).xf(t=(0, 3.5, 0), ry=45, s=(1, 1, 0.3)))
    for x in (-1.6, 1.6):
        for k in range(3):
            P.extend(diya(x + (k - 1) * 0.35, 2.72, -0.32))
    return merge(P)


def doors(close):
    """two wooden doors swinging shut (close 0 = open, 1 = shut)"""
    P = []
    for sg in (-1, 1):
        a = sg * 80 * (1 - close)
        d = merge([box(0.85, 2.7, 0.08, (130, 66, 34), vary=0.03),
                   box(0.7, 0.08, 0.1, (220, 170, 70), vary=0, E=0.2).xf(t=(0, 0.6, 0)),
                   box(0.7, 0.08, 0.1, (220, 170, 70), vary=0, E=0.2).xf(t=(0, 2.0, 0)),
                   sphere(0.05, (230, 180, 70), lat=4, lon=8, E=0.3).xf(t=(-0.33, 1.35, -0.06))])
        d = d.xf(t=(-sg * 0.425, 0, 0), s=(sg, 1, 1) if sg < 0 else 1)
        P.append(d.xf(ry=a).xf(t=(sg * 0.85, 0, 0.05)))
    return P


@functools.lru_cache(None)
def room_static():
    wall, floor_c = (200, 80, 100), (150, 78, 60)
    P = [box(9, 0.1, 9, floor_c, vary=0.03).xf(t=(0, -0.1, 2)),
         box(9, 5, 0.3, wall, vary=0.02).xf(t=(0, 0, 4.2)),
         box(0.3, 5, 9, wall, vary=0.02).xf(t=(-3.6, 0, 2)),
         box(0.3, 5, 9, wall, vary=0.02).xf(t=(3.6, 0, 2))]
    for x in (-2.2, 2.2):                                                           # arched niches, jaali glow
        P.append(box(1.1, 2.0, 0.1, (255, 200, 130), vary=0, E=0.5).xf(t=(x, 1.2, 4.0)))
        P.append(sphere(0.55, (255, 200, 130), lat=6, lon=12, vary=0, E=0.5, squash=(1, 0.9, 0.1)).xf(t=(x, 3.2, 4.0)))
    P.append(box(9, 0.3, 0.4, (250, 200, 120), vary=0, E=0.1).xf(t=(0, 4.3, 4.0)))
    # sandalwood bed
    wd, wd2 = (196, 130, 80), (170, 100, 60)
    for x in (-1.0, 1.0):
        for z in (0.6, 2.4):
            P.append(prism(0.07, 0.07, 0.5, wd2, n=10, vary=0.02).xf(t=(x, 0, z)))
    P.append(box(2.2, 0.16, 2.0, wd, vary=0.02).xf(t=(0, 0.5, 1.5)))
    P.append(box(2.3, 1.0, 0.14, wd, vary=0.02).xf(t=(0, 0.5, 2.55)))
    P.append(sphere(0.5, wd, lat=8, lon=14, vary=0.02, squash=(2.2, 0.8, 0.2)).xf(t=(0, 1.5, 2.55)))
    return merge(P)


def bed_top(messy=0.0, t=0.0):
    P = [box(2.0, 0.14, 1.8, (255, 240, 235), vary=0.01).xf(t=(0, 0.66, 1.5))]
    if messy < 0.5:
        P.append(box(2.02, 0.04, 1.2, (240, 80, 110), vary=0.01).xf(t=(0, 0.8, 1.2)))
        for x in (-0.5, 0.5):
            P.append(sphere(0.25, (255, 220, 120), lat=8, lon=12, vary=0.01, squash=(1.5, 0.5, 0.8)).xf(t=(x, 0.92, 2.2)))
        for k in range(12):                                                         # rose petals scattered
            rng = np.random.default_rng(k)
            P.append(sphere(0.04, (220, 30, 60), lat=4, lon=6, squash=(1, 0.3, 1)).xf(t=(rng.uniform(-0.8, 0.8), 0.83, rng.uniform(0.7, 1.7))))
    else:
        rng = np.random.default_rng(4)
        for k in range(7):                                                          # crumpled sheet
            P.append(sphere(0.32, (240, 80, 110), lat=6, lon=10, vary=0.03, squash=(1.3, 0.35, 1.0))
                     .xf(t=(rng.uniform(-0.7, 0.7), 0.82, rng.uniform(0.6, 1.8)), ry=rng.uniform(0, 180)))
        P.append(sphere(0.25, (255, 220, 120), lat=8, lon=12, vary=0.01, squash=(1.5, 0.5, 0.8)).xf(t=(-0.3, 0.88, 1.9), rz=25, ry=30))
        P.append(sphere(0.25, (255, 220, 120), lat=8, lon=12, vary=0.01, squash=(1.5, 0.5, 0.8)).xf(t=(1.1, 0.25, 0.7), rz=70))
    return P


def props(show, eaten=False):
    """show: dict name -> scale (0..1). water lota, datun sticks, paan plate, sweets plate on a low table"""
    P = [box(1.0, 0.36, 0.7, (200, 120, 70), vary=0.02).xf(t=(1.75, 0, 1.0))]
    def sc(n):
        return max(0.001, show.get(n, 1.0))
    s = sc('water')
    P.append(sphere(0.13, (230, 170, 60), lat=8, lon=12, vary=0, E=0.25).xf(t=(1.45, 0.48, 0.85), s=s))
    P.append(prism(0.06, 0.08, 0.12, (230, 170, 60), n=12, vary=0, E=0.25).xf(t=(1.45, 0.58, 0.85), s=s))
    s = sc('datun')
    for k in range(3):
        P.append(prism(0.015, 0.015, 0.35, (150, 110, 60), n=6, vary=0).xf(rz=86, ry=10 * k).xf(s=s).xf(t=(1.55, 0.38 + 0.03 * k, 1.15)))
    s = sc('paan')
    P.append(prism(0.2, 0.22, 0.03, (215, 215, 225), n=16, vary=0, E=0.15).xf(t=(1.85, 0.36, 0.85), s=s))
    nleaf = 1 if eaten else 3
    for k in range(nleaf):
        P.append(sphere(0.07, (60, 160, 60), lat=4, lon=8, squash=(1, 0.4, 1.6)).xf(t=(1.8 + 0.08 * k, 0.43, 0.85), ry=30 * k, s=s))
    if eaten:
        P.append(sphere(0.05, (180, 40, 50), lat=4, lon=6, squash=(1, 0.3, 1.4)).xf(t=(1.95, 0.42, 0.8)))
    s = sc('sweets')
    P.append(prism(0.2, 0.22, 0.03, (215, 215, 225), n=16, vary=0, E=0.15).xf(t=(2.05, 0.36, 1.2), s=s))
    for k in range(4 if not eaten else 2):
        P.append(sphere(0.06, (255, 170, 40), lat=6, lon=8).xf(t=(2.0 + 0.09 * (k % 2), 0.45 + 0.08 * (k // 2), 1.2 + 0.05 * (k % 2)), s=s))
    return [p for p in P if p is not None]


@functools.lru_cache(None)
def haridas(blink=0):
    skin, robe = (205, 140, 100), (250, 140, 40)
    P = [sphere(0.7, robe, lat=10, lon=16, vary=0.02, squash=(1.2, 0.5, 1.0)).xf(t=(0, 0.3, 0)),
         prism(0.34, 0.42, 0.8, robe, n=16, vary=0.02).xf(t=(0, 0.45, 0), s=(1, 1, 0.65)),
         sphere(0.4, robe, lat=8, lon=14, vary=0.02, squash=(1.05, 0.35, 0.65)).xf(t=(0, 1.22, 0)),
         sphere(0.26, skin, lat=12, lon=18, vary=0.01, squash=(0.9, 1.05, 0.92)).xf(t=(0, 1.62, 0)),
         sphere(0.25, (245, 245, 240), lat=10, lon=14, vary=0.01, squash=(0.85, 1.15, 0.6)).xf(t=(0, 1.38, -0.12)),  # beard
         sphere(0.2, (245, 245, 240), lat=8, lon=12, vary=0.01, squash=(1.1, 0.6, 1)).xf(t=(0, 1.83, 0.04)),           # hair
         sphere(0.1, (245, 245, 240), lat=6, lon=10).xf(t=(0, 1.93, 0.1))]
    for sg in (-1, 1):
        ex = sg * 0.085
        if blink:
            P.append(box(0.11, 0.012, 0.02, (30, 20, 20), vary=0).xf(t=(ex, 1.66, -0.24)))
        else:
            P.append(sphere(0.04, (250, 248, 240), lat=6, lon=8, squash=(1.3, 0.5, 0.3)).xf(t=(ex, 1.66, -0.228)))
            P.append(sphere(0.022, (30, 20, 18), lat=5, lon=8, squash=(1, 0.8, 0.3)).xf(t=(ex, 1.655, -0.24)))
        P.append(M.limb((ex - sg * 0.05, 1.73, -0.235), (ex + sg * 0.06, 1.72, -0.225), 0.012, 0.008, (245, 245, 240), n=6))
    P.append(box(0.1, 0.06, 0.01, (255, 250, 240), vary=0, E=0.2).xf(t=(0, 1.75, -0.245)))
    P.append(sphere(0.03, skin, lat=4, lon=6).xf(t=(0, 1.6, -0.25)))
    # tanpura held upright on the left
    P.append(sphere(0.3, (200, 120, 60), lat=10, lon=14, vary=0.02).xf(t=(0.75, 0.45, 0.55)))
    P.append(prism(0.05, 0.04, 1.5, (170, 100, 50), n=10, vary=0.02).xf(t=(0.75, 0.65, 0.55), rz=-6))
    for sg in (-1, 1):
        P.append(M.limb((sg * 0.38, 1.2, 0), (sg * 0.45 if sg < 0 else 0.5, 0.85, -0.3), 0.09, 0.07, robe, n=10))
        P.append(sphere(0.07, skin, lat=6, lon=8).xf(t=(sg * 0.45 if sg < 0 else 0.5, 0.85, -0.32)))
    P.append(box(1.8, 0.12, 1.4, (200, 40, 60), vary=0.02).xf(t=(0, 0, 0)))                  # asana
    return merge(P)


def monkey(ph):
    br, fc = (130, 80, 50), (230, 180, 140)
    j = abs(math.sin(ph))
    P = [sphere(0.22, br, lat=6, lon=10, squash=(1, 0.8, 1.2)).xf(t=(0, 0.35 + j * 0.3, 0)),
         sphere(0.15, br, lat=6, lon=10).xf(t=(0, 0.6 + j * 0.3, -0.18)),
         sphere(0.1, fc, lat=6, lon=8, squash=(1, 0.9, 0.5)).xf(t=(0, 0.58 + j * 0.3, -0.3)),
         M.limb((0, 0.4 + j * 0.3, 0.2), (0.1, 0.9 + j * 0.3, 0.5), 0.03, 0.02, br, n=6)]
    for sg in (-1, 1):
        P.append(sphere(0.02, (20, 10, 10), lat=3, lon=5).xf(t=(sg * 0.04, 0.62 + j * 0.3, -0.33)))
        P.append(M.limb((sg * 0.12, 0.35 + j * 0.3, 0.05), (sg * 0.15, 0.05 + j * 0.25, -0.05 - j * 0.15), 0.05, 0.04, br, n=6))
    return merge(P)


def bird(flap, col=(250, 250, 245)):
    a = 35 * math.sin(flap)
    P = [sphere(0.12, col, lat=5, lon=8, squash=(0.8, 0.8, 1.6))]
    for sg in (-1, 1):
        P.append(box(0.4, 0.02, 0.16, col, vary=0).xf(t=(sg * 0.2, 0, 0)).xf(rz=sg * a))
    P.append(prism(0.03, 0.0, 0.08, (250, 160, 40), n=5).xf(rx=-90).xf(t=(0, 0, -0.2)))
    return merge(P)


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


# ================================================================ scenes
GROVE_PTS = [((-1.5, 0.4, -1.0), (0.5, 0.3, 0.1), 1.5), ((1.5, 0.4, -0.8), (0.5, 0.3, 0.1), 1.5)]


def s0(t, D):  # hook: could you stay one night here?  This is Nidhivan, Vrindavan!
    kb = blink_at(t)
    cm = cam((0.35 - 0.15 * t / D, 1.75, -5.0 + 0.5 * smooth(t / D)), (-0.1, 1.75, 0.6), fov=46)
    K = krishna(kb)
    S = [grove_static(), K] + diya(-0.9, 0, -0.9) + diya(1.0, 0, -0.7)
    c = shoot(S, cm, 'dusk', LIGHT_DUSK, GROVE_PTS, glow=K)
    fireflies(c, t)
    ti = line_t('hook', 1)
    if t < ti:
        pop(A['h1'], c, 540, 230, t - 0.0, dur=0.25)
        pop(A['h2'], c, 540, 360, t - 0.25, dur=0.3)
    else:
        lt = t - ti
        pop(A['h2'], c, 540, 230, -1, dur=0.3, scale=0.8)
        pop(A['t_title'], c, 540, 400, lt, dur=0.35)
        pop(A['t_place'], c, 540, 560, lt - 0.3, dur=0.3)
    return c


def s1(t, D):  # after evening aarti the gates close; no one stays inside at night
    close = smooth((t - 2.2) / 1.6)
    cm = cam((0.4 * math.sin(t * 0.3), 1.8, -10.5 + 1.0 * smooth(t / D)), (0, 2.0, 0), fov=46)
    pts = [dpoint(x, 2.7, -0.4, 1.0) for x in (-1.6, 1.6)]
    S = [ground(), gate_static()] + doors(close)
    for i, (x, z) in enumerate([(-3, 3), (3, 3.5), (0, 6)]):
        S.append(tulsi_pair(30 + i).xf(t=(x, 0, z)))
    c = shoot(S, cm, 'dusk', LIGHT_DUSK, pts)
    pop(A['chip_aarti'], c, 540, 260, t - 0.1, dur=0.3)
    if close > 0.98:
        pop(A['t_closed'], c, 540, 400, t - 3.8, dur=0.3)
    return darken(c, 0.25 * close, (10, 10, 40))


def room_cam(t, D, push=0.6):
    return cam((-1.0 + 0.4 * smooth(t / D), 3.0, -4.6 + push * smooth(t / D)), (0.6, 0.6, 1.3), fov=54)


def s2(t, D):  # Rang Mahal: each night a sandalwood bed is made… water, datun, paan, sweets
    show = {}
    for n, sub in (('water', 'पानी'), ('datun', 'पानी'), ('paan', 'पान और'), ('sweets', 'पान और')):
        ts = cap_t(sub) - B[2] + (0.55 if n == 'datun' else 0) + (0.6 if n == 'sweets' else 0)
        show[n] = ease_back(clamp((t - ts) / 0.3))
    cm = room_cam(t, D)
    pts = [((-2.2, 1.5, 3.5), (0.5, 0.35, 0.2), 2.5), ((2.0, 1.2, 0.2), (0.5, 0.35, 0.12), 1.6)]
    S = [room_static()] + bed_top(0) + props(show) + diya(2.3, 0.36, 0.6)
    c = shoot(S, cm, 'room', LIGHT_ROOM, pts, fog=None)
    pop(A['chip_rang'], c, 540, 250, t - 0.05, dur=0.3)
    for k, n in enumerate(('water', 'datun', 'paan', 'sweets')):
        ts = cap_t('पानी' if k < 2 else 'पान और') - B[2] + [0, 0.55, 0, 0.6][k]
        pop(A['p_' + n], c, [250, 430, 650, 840][k], 1120, t - ts, dur=0.25)
    return c


def s3(t, D):  # and it is believed: in the morning the bed is found messed up, the paan eaten
    cm = room_cam(t, D, push=0.9)
    pts = [((-2.2, 1.5, 3.5), (0.6, 0.5, 0.3), 2.5)]
    S = [room_static()] + bed_top(1.0) + props({}, eaten=True)
    c = shoot(S, cm, 'room', LIGHT_MORN, pts, fog=None)
    # morning light shaft
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).polygon([(0, 0), (380, 0), (900, 1700), (420, 1700)], fill=(255, 230, 160, 60))
    c.alpha_composite(ov)
    pop(A['chip_belief'], c, 540, 230, t - 0.05, dur=0.3)
    pop(A['chip_morning'], c, 540, 340, t - (cap_t('सुबह पलंग') - B[3]), dur=0.3)
    pop(A['t_paan'], c, 540, 470, t - (cap_t('और पान खाया') - B[3]) - 0.2, dur=0.3)
    return c


def raas(t, cm, n=6, r=2.2, krishna_on=True, radha_on=True, sky='night', fog=((80, 60, 140), 8, 26, 0.45), extra=()):
    S = [grove_static()] + list(extra)
    K = None
    if krishna_on:
        K = krishna(blink_at(t))
        S.append(K)
    if radha_on:
        S.append(radha(int(t * 4) % 16).xf(t=(0.95, 0, 0.35), ry=-20))
    for k in range(n):
        a = math.radians(t * 28 + k * 360 / n)
        S.append(gopi(k, int(t * 4 + k * 3) % 16, blink_at(t, k)).xf(t=(r * math.cos(a), 0, r * math.sin(a) + 0.4), ry=-math.degrees(a) - 90))
    pts = [((0, 1.5, -1.5), (0.45, 0.35, 0.5), 3.0)] + GROVE_PTS
    return S, K, pts


def s4(t, D):  # it is said Krishna performs raas here at night with Radha and the gopis
    a = math.radians(-90 + 25 * math.sin(t * 0.4))
    cm = cam((7.6 * math.cos(a), 2.9, 7.6 * math.sin(a) + 0.4), (0, 1.25, 0.4), fov=52)
    S, K, pts = raas(t, cm)
    c = shoot(S, cm, 'night', LIGHT_NIGHT, pts, glow=K)
    fireflies(c, t, 50, 4)
    pop(A['t_raas'], c, 540, 270, t - 0.6, dur=0.35)
    return c


def s5(t, D):  # these short tangled tulsi trees grow in pairs… believed to become gopis at night
    tm = cap_t('यही गोपियाँ') - B[5]
    u = smooth((t - tm) / 0.9)
    cm = cam((0.6 * math.sin(t * 0.3), 2.0 + 0.3 * smooth(t / D), -5.0 + 0.8 * smooth(t / D)), (0, 1.1, 1.5), fov=50)
    S = [ground()]
    spots = [(-1.6, 1.2), (1.6, 1.4), (0, 3.2), (-3.4, 3.6), (3.4, 3.8)]
    for i, (x, z) in enumerate(spots):
        if u < 1:
            S.append(tulsi_pair(50 + i, 2.0).xf(t=(x, 0, z), s=max(0.001, 1 - u), ry=i * 50))
        if u > 0:
            S.append(gopi(i, int(t * 4 + i * 3) % 16).xf(t=(x, 0, z), s=max(0.001, u)))
    for i, (x, z) in enumerate([(-5.5, 7), (5.5, 7.5), (-1.5, 8), (2, 9)]):
        S.append(tulsi_pair(60 + i, 2.2).xf(t=(x, 0, z)))
    sky = 'dusk' if u < 0.5 else 'night'
    c = shoot(S, cm, sky, LIGHT_DUSK if u < 0.5 else LIGHT_NIGHT, GROVE_PTS)
    if u > 0:
        fireflies(c, t, 40, 5)
    pop(A['chip_tulsi'], c, 540, 250, t - 0.1, dur=0.3)
    pop(A['chip_gopi'], c, 540, 380, t - tm, dur=0.3)
    return c


def s6(t, D):  # it is believed Banke Bihari ji appeared here through Swami Haridas's devotion
    tb = cap_t('बाँके बिहारी') - B[6]
    u = smooth((t - tb + 0.2) / 0.8)
    hb = 1 if (t % 2.7) < 0.12 else 0
    cm = cam((-0.2 + 0.4 * smooth(t / D), 1.7, -5.2 + 0.6 * smooth(t / D)), (0.1, 1.05, 0.3), fov=50)
    S = [ground(), grove_static(), haridas(hb).xf(t=(-0.75, 0, 0.6), ry=25)]
    K = None
    if u > 0:
        K = M.krishna_mesh(hi=True, blink=blink_at(t)).xf(t=(0, 0.4, 0), s=0.55 * u).xf(t=(1.0, 0.25 + 0.3 * u, 0.4), ry=-20)
        S.append(K)
        S.append(prism(0.45, 0.5, 0.25, (240, 184, 58), n=20, vary=0, E=0.3).xf(t=(1.0, 0, 0.4)))
    pts = GROVE_PTS + [((1.0, 1.2, -0.5), (0.9 * u, 0.7 * u, 0.3 * u), 2.0)]
    c = shoot(S, cm, 'dusk', LIGHT_DUSK, pts, glow=K, glow_k=1.2)
    pop(A['chip_haridas'], c, 540, 260, t - (cap_t('स्वामी हरिदास') - B[6]), dur=0.3)
    pop(A['t_bihari'], c, 540, 400, t - tb, dur=0.35)
    return c


def s7(t, D):  # at dusk even monkeys and birds leave the forest
    cm = cam((0.3 * math.sin(t * 0.4), 1.9, -5.0), (0, 1.0, 2.0), fov=54)
    S = [grove_static()]
    for k in range(3):
        tt = t - 0.4 * k
        x = -1.6 + 0.9 * k + 0.55 * max(0.0, tt)
        S.append(monkey(tt * 7).xf(t=(x, 0, 0.0 + k * 0.7), ry=-90, s=1.6))
    for k in range(7):
        rng = np.random.default_rng(k)
        x0, y0, z0 = rng.uniform(-3, 3), rng.uniform(1.6, 2.4), rng.uniform(1, 5)
        tt = max(0.0, t - 0.25 * k)
        S.append(bird(t * 14 + k).xf(t=(x0 + tt * 1.2, y0 + tt * 1.1, z0 + tt * 0.8), ry=-40, s=1.7))
    dk = smooth(t / D)
    c = shoot(S, cm, 'dusk', LIGHT_DUSK, GROVE_PTS)
    pop(A['chip_dusk'], c, 540, 260, t - 0.05, dur=0.3)
    pop(A['t_leave'], c, 540, 400, t - (cap_t('ये वन छोड़') - B[7]), dur=0.3)
    return darken(c, 0.3 * dk, (20, 10, 50))


def s8(t, D):  # CTA: would you stay a night in Nidhivan?  Radhe Radhe, follow
    a = math.radians(-90 + 10 * math.sin(t * 0.5))
    cm = cam((5.0 * math.cos(a) + 0.4, 1.8, 5.0 * math.sin(a) + 0.2), (0.45, 1.55, 0.2), fov=48)
    K = krishna(blink_at(t))
    S = [grove_static(), K, radha(int(t * 2) % 16).xf(t=(0.95, 0, 0.35), ry=-20)] + diya(-0.9, 0, -0.9) + diya(1.4, 0, -0.7)
    c = shoot(S, cm, 'night', LIGHT_NIGHT, GROVE_PTS + [((0, 1.5, -1.5), (0.45, 0.35, 0.5), 3.0)], glow=K)
    fireflies(c, t, 50, 6)
    pop(A['q1'], c, 540, 230, t - 0.05, dur=0.3)
    pop(A['q2'], c, 540, 360, t - 0.3, dur=0.3)
    tb = line_t('cta', 1) - B[8]
    pop(A['c_radhe'], c, 540, 1110, t - tb, dur=0.3)
    for key, x, dt in (('b_like', 250, 0.3), ('b_share', 540, 0.5), ('b_follow', 830, 0.7)):
        ts = tb + dt
        pulse = 1 + 0.06 * max(0.0, math.sin((t - ts) * 6)) * math.exp(-max(0.0, t - ts) * 0.6)
        pop(A[key], c, x, 1240, t - ts, dur=0.25, scale=pulse)
    return c


def cover_frame():
    cm = cam((0.6, 1.8, -4.8), (0.4, 1.7, 0.4), fov=46)
    K = krishna(0)
    S = [grove_static(), K, radha(2).xf(t=(0.95, 0, 0.35), ry=-20)] + diya(-0.9, 0, -0.9) + diya(1.0, 0, -0.7)
    c = shoot(S, cm, 'dusk', LIGHT_DUSK, GROVE_PTS, glow=K)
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
        c = look.finish(c, 0.5, ('sparks', 'petals'), [(540, 900, 0.7)], 0.0)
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

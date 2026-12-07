#!/usr/bin/env python3
"""Kedareshwar Cave (Harishchandragad, Maharashtra) — full LOW-POLY 3D model reel (1080x1920).

Characters and sets are low-poly 3D models built in code (../look/poly3d.py), lit with warm light and diyas,
with a moving 3D camera. Brand bits (captions, chips, torn wipes, title card) stay the same as the series.

usage: kedareshwar.py frames OUT.mp4 | still OUTDIR T... | cover OUT.png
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

import kd_timeline as TL
import render as mk
import lepakshi as lp
import look
import poly3d as P3
from poly3d import Camera, box, col3, merge, prism, sphere
from paper import FONT_SANS, FONT_SERIF, H, W, chip, clamp, ease, ease_back, ease_out, lerp, paper_text

FPS = 30            # smooth 3D camera (the paper-cut reels draw at 15)
DUR = TL.DUR
B = TL.scene_bounds()
CAPS = [tuple(c) for c in TL.captions()]
TR = 0.4
pop = mk.pop
SS = 2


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


# ================================================================ models
def person(cloth, cloth2, skin='#c98a5a', walk=0.0, arm_l=0.0, arm_r=0.0, hair='#2a1418', seed=0, turban=None,
           eyes=True, diya=False):
    """low-poly pilgrim facing +z, feet on y=0. walk: phase (radians), arm_*: forward angle (deg)."""
    sw = 24 * math.sin(walk)
    parts = []
    leg = prism(0.085, 0.07, 0.88, cloth2, n=5, seed=seed).xf(t=(0, -0.88, 0))
    for x, sg in ((-0.1, 1), (0.1, -1)):
        parts.append(leg.xf(rx=sg * sw).xf(t=(x, 0.9, 0)))
    parts.append(prism(0.2, 0.25, 0.6, cloth, n=6, seed=seed + 1).xf(t=(0, 0.86, 0)))
    parts.append(prism(0.25, 0.21, 0.16, cloth2, n=6, seed=seed + 2).xf(t=(0, 0.78, 0)))
    arm = prism(0.065, 0.05, 0.58, cloth, n=5, seed=seed + 3).xf(t=(0, -0.58, 0))
    for x, sg, a in ((-0.3, -1, arm_l), (0.3, 1, arm_r)):
        parts.append(arm.xf(rz=sg * 7).xf(rx=-(sg * sw * 0.8 if not a else 0) - a).xf(t=(x, 1.44, 0)))
        parts.append(sphere(0.06, skin, lat=3, lon=5, seed=seed + 4).xf(
            t=(x + sg * 0.07 * math.cos(math.radians(a)), 1.44 - 0.6 * math.cos(math.radians(a)),
               0.6 * math.sin(math.radians(a)))))
    parts.append(sphere(0.14, skin, lat=4, lon=7, seed=seed + 5).xf(t=(0, 1.66, 0)))
    if turban:
        parts.append(sphere(0.16, turban, lat=3, lon=7, seed=seed + 6, squash=(1, 0.7, 1)).xf(t=(0, 1.76, -0.01)))
    else:
        parts.append(sphere(0.15, hair, lat=3, lon=7, seed=seed + 6, squash=(1, 0.62, 1)).xf(t=(0, 1.73, -0.03)))
    if eyes:
        for x in (-0.05, 0.05):
            parts.append(box(0.035, 0.04, 0.02, '#1a0a0a').xf(t=(x, 1.66, 0.13)))
        parts.append(box(0.13, 0.025, 0.02, '#3a1010').xf(t=(0, 1.71, 0.135)))     # brows line
    if diya:
        a = math.radians(arm_r or 60)
        hx, hy, hz = 0.3, 1.44 - 0.6 * math.cos(a), 0.6 * math.sin(a)
        parts.append(diya_mesh().xf(t=(hx - 0.05, hy + 0.04, hz + 0.02)))
    return merge(parts)


@functools.lru_cache(None)
def diya_mesh(flame=True):
    parts = [prism(0.06, 0.1, 0.06, '#d0702a', n=6, seed=9)]
    if flame:
        parts.append(sphere(0.035, '#ffd060', lat=3, lon=5, seed=10, squash=(1, 1.9, 1), E=2.6).xf(t=(0, 0.11, 0)))
    return merge(parts)


def tree(x, y, z, s=1.0, seed=0, col='#2f9a62'):
    return merge([prism(0.12, 0.08, 0.9, '#8a3e20', n=5, seed=seed),
                  prism(0.9, 0.05, 1.7, col, n=6, seed=seed + 1, jit=0.12).xf(t=(0, 0.6, 0)),
                  prism(0.65, 0.04, 1.2, col, n=6, seed=seed + 2, jit=0.12).xf(t=(0, 1.5, 0), ry=20)]).xf(t=(x, y, z), s=s)


# ---------------------------------------------------------------- cave set
PPOS = [(-1.25, 1.25), (1.25, 1.25), (-1.25, -1.25), (1.25, -1.25)]        # satya, treta, dwapara, kali (front right)
PBROKE = [1.0, 1.35, 0.85, None]
PCOL = '#d08a4e'
ROOF_Y = 2.35
WATER = 0.95


@functools.lru_cache(None)
def cave_static():
    dome = sphere(7.2, '#6a2236', lat=8, lon=18, seed=3, jit=0.1, squash=(1, 0.55, 1)).xf(t=(0, 0.3, 0))
    roof = P3.grid(-2.4, 2.4, -2.4, 2.4, 7, 7, lambda x, z: ROOF_Y + 0.08 * np.sin(x * 3 + z * 2) + 0.05 * np.cos(z * 4),
                   lambda cx, cy, cz, ny: np.tile(col3('#7e2c30'), (len(cx), 1)), seed=5, jit=0.3)
    slab = box(5.0, 0.7, 5.0, '#7a2a30', seed=6, jit=0.12).xf(t=(0, ROOF_Y + 0.05, 0))
    parts = [dome, roof, slab]
    for i, (x, y, z, a) in enumerate(DIYAS):
        parts.append(box(0.7, y, 0.6, '#8a3a34', seed=20 + i, jit=0.08).xf(t=(x, 0, z), ry=a))
        parts.append(diya_mesh().xf(t=(x, y, z)))
    return merge(parts)


DIYAS = [(math.cos(math.radians(a)) * r, 1.05 + 0.08 * (i % 2), math.sin(math.radians(a)) * r, a)
         for i, (a, r) in enumerate([(185, 3.6), (355, 3.6), (30, 3.4), (150, 3.4), (70, 3.8), (110, 3.8), (90, 3.2)])]


def water_mesh(t, level=WATER, ext=6.8, n=18, E=0.12, col='#0a6a9e', hi='#2aaed0'):
    def hf(x, z):
        return level + 0.025 * np.sin(x * 2.1 + t * 2.0) + 0.025 * np.cos(z * 2.4 - t * 1.6)

    def cf(cx, cy, cz, ny):
        k = np.clip((cy - level) / 0.05 + 0.5, 0, 1)[:, None]
        return col3(col)[None] * (1 - k) + col3(hi)[None] * k

    return P3.grid(-ext, ext, -ext, ext, n, n, hf, cf, seed=11, jit=0.3, E=E)


@functools.lru_cache(None)
def lingam_mesh():
    st = '#3e2846'
    parts = [prism(0.3, 0.28, 0.72, st, n=10, seed=31, rings=2).xf(t=(0, 1.0, 0)),
             sphere(0.285, st, lat=4, lon=10, seed=32, squash=(1, 0.75, 1)).xf(t=(0, 1.72, 0))]
    for y in (1.38, 1.45, 1.52):
        parts.append(box(0.44, 0.035, 0.05, '#f6efe0', E=0.15).xf(t=(0, y, -0.29)))
    parts.append(box(0.07, 0.09, 0.05, '#e0202a', E=0.4).xf(t=(0, 1.28, -0.3)))
    return merge(parts)


@functools.lru_cache(None)
def yoni_mesh():
    st = '#4a3048'
    parts = [prism(0.82, 0.74, 0.3, st, n=10, seed=33).xf(t=(0, 0.72, 0)),
             box(0.32, 0.12, 0.62, st, seed=34).xf(t=(0, 0.9, -0.0)).xf(t=(0, 0, -0.78))]
    for i in range(16):
        a = 2 * math.pi * i / 16
        parts.append(sphere(0.075, '#ff9a1a' if i % 3 else '#ffd23a', lat=3, lon=5, seed=40 + i, E=0.25).xf(
            t=(0.62 * math.cos(a), 1.04, 0.62 * math.sin(a))))
    return merge(parts)


def pillar_mesh(i, spec, shake=0.0, E=0.0):
    x, z = PPOS[i]
    parts = [box(0.66, 0.22, 0.66, '#b8703e', seed=50 + i).xf(t=(x, ROOF_Y - 0.22, z)),
             box(0.66, 0.25, 0.66, '#b8703e', seed=60 + i).xf(t=(x, 0.82, z))]
    kind = spec[0]
    if kind == 'whole':
        parts.append(box(0.44, ROOF_Y - 0.22 - 1.07, 0.44, PCOL, seed=70 + i, jit=0.015, E=E).xf(t=(x + shake, 1.07, z)))
    else:
        h = PBROKE[i]
        parts.append(box(0.44, h, 0.44, PCOL, seed=80 + i, jit=0.06, E=E).xf(t=(x, 1.07, z)))
        parts.append(box(0.44, 0.28, 0.44, PCOL, seed=90 + i, jit=0.06).xf(t=(x, ROOF_Y - 0.5, z)))
        if kind == 'fall':
            u = spec[1]
            if u < 1:
                L = ROOF_Y - 0.5 - 1.07 - h
                sg = 1 if x > 0 else -1
                piece = box(0.44, L, 0.44, PCOL, seed=100 + i, jit=0.05).xf(t=(0, 0, 0))
                parts.append(piece.xf(rz=-sg * 80 * u * u).xf(t=(x + sg * 0.6 * u, 1.07 + h + 0.03 - 1.5 * u * u, z)))
    return merge(parts)


@functools.lru_cache(None)
def cave_bg():
    return P3.sky('#200a1e', '#3a1028', '#2a0c1c', facets=160, seed=4)


def cave_points(t, k=1.0, key=1.0):
    pts = []
    for i, (x, y, z, a) in enumerate(DIYAS):
        f = k * (1 + 0.08 * math.sin(t * 13 + i * 2.1) + 0.05 * math.sin(t * 23 + i))
        pts.append(((x, y + 0.25, z), (1.25 * f, 0.62 * f, 0.22 * f), 2.4))
    pts.append(((0, 2.0, -1.7), (1.25 * key, 0.92 * key, 0.45 * key), 2.4))
    pts.append(((0, 0.4, 0), (0.1 * k, 0.5 * k, 0.55 * k), 2.0))           # turquoise bounce from the water
    return pts


def cave_render(t, cam, pillars, level=WATER, diya_k=1.0, extra=(), shake=0.0, pE=(0, 0, 0, 0), gold=1.0, key=1.0):
    meshes = [cave_static(), water_mesh(t, level), yoni_mesh(), lingam_mesh()]
    meshes += [pillar_mesh(i, pillars[i], shake if i == 3 else 0.0, pE[i]) for i in range(4)]
    meshes += list(extra)
    img = P3.render(meshes, cam, bg=cave_bg(), light=(0.25, 0.6, -1.0), light_col=(0.45, 0.38, 0.3),
                    ambient=(0.3, 0.19, 0.26), points=cave_points(t, diya_k, key),
                    fog=('#2a0f26', 5.0, 13.0, 0.5), ss=SS)
    if gold > 0:
        img = P3.glow_behind(img, P3.mask(lingam_mesh(), cam), (255, 186, 70), spread=16, blur=30, strength=1.15 * gold)
    return img.convert('RGBA')


def orbit(r, a_deg, y, ty=1.3, tx=0.0, tz=0.0, fov=52):
    a = math.radians(a_deg)
    return Camera((tx + r * math.cos(a), y, tz + r * math.sin(a)), (tx, ty, tz), fov=fov)


WHOLE = [('whole',)] * 4
NOW = [('broken',), ('broken',), ('broken',), ('whole',)]


# ---------------------------------------------------------------- mountain set (Harishchandragad)
def ext_h(x, z):
    h = 1.3 * np.sin(x * 0.09) * np.cos(z * 0.07) + 0.8 * np.sin(x * 0.23 + z * 0.17)
    d = np.hypot(x * 0.9, z - 62) + 2.6 * np.sin(np.arctan2(z - 62, x) * 6)
    mesa = 17 * np.clip((27 - d) / 5.5, 0, 1) ** 1.25 + 0.7 * np.sin(x * 0.4) * np.clip((24 - d) / 3, 0, 1)
    ridge = (9 + 6 * np.sin(x * 0.06 + 1) + 3 * np.sin(x * 0.17)) * np.clip((z - 100) / 14, 0, 1)
    return h + mesa + ridge


def ext_c(cx, cy, cz, ny):
    low, mid, top = col3('#4fae5e'), col3('#d6a83a'), col3('#efbd52')
    cliff, cliff2 = col3('#9a3e28'), col3('#c25a30')
    k = np.clip(cy / 16, 0, 1)[:, None]
    g = np.where(k < 0.5, low * (1 - k * 2) + mid * (k * 2), mid * (2 - k * 2) + top * (k * 2 - 1))
    steep = (ny < 0.62)[:, None]
    cl = np.where((np.sin(cy * 1.7) > 0)[:, None], cliff, cliff2)
    return np.where(steep, cl, g)


@functools.lru_cache(None)
def ext_static():
    terr = P3.grid(-95, 95, -30, 150, 50, 46, ext_h, ext_c, seed=7, jit=0.35)
    parts = [terr]
    rng = np.random.default_rng(8)
    for _ in range(26):
        x, z = rng.uniform(-60, 60), rng.uniform(-20, 40)
        y = float(ext_h(np.array(x), np.array(z)))
        if y < 9:
            parts.append(tree(x, y, z, s=rng.uniform(1.6, 2.6), seed=int(rng.integers(1000)),
                              col=['#2f9a62', '#3aa86a', '#258a6a'][int(rng.integers(3))]))
    # fort walls and the Harishchandreshwar temple on the plateau
    top = float(ext_h(np.array(0.0), np.array(62.0)))
    for i, (x, z, w, a) in enumerate([(-9, 52, 7, 10), (8, 54, 6, -20), (-3, 72, 9, 5), (12, 66, 5, 70)]):
        y = float(ext_h(np.array(float(x)), np.array(float(z))))
        parts.append(box(w, 1.6, 0.8, '#d9a066', seed=200 + i, jit=0.2).xf(t=(x, y - 0.2, z), ry=a))
    parts.append(temple_mesh().xf(t=(1.5, top - 0.2, 60), s=1.6))
    return merge(parts)


@functools.lru_cache(None)
def temple_mesh():
    st = '#e8ae6a'
    return merge([box(2.4, 1.4, 2.4, st, seed=210), box(2.8, 0.3, 2.8, '#c98a50', seed=211),
                  prism(1.0, 0.18, 2.8, st, n=6, seed=212).xf(t=(0, 1.4, 0)),
                  sphere(0.22, '#ffd23a', lat=3, lon=6, seed=213, E=0.6).xf(t=(0, 4.25, 0)),
                  box(0.06, 1.2, 0.06, '#6a2a10').xf(t=(0, 4.2, 0)),
                  P3.Mesh([[0, 5.4, 0], [0, 4.9, 0], [0.9, 5.15, 0.05]], [[0, 1, 2]], col3('#ff7a1a'), E=0.5)])


@functools.lru_cache(None)
def ext_sky(kind='gold'):
    if kind == 'gold':
        s = P3.sky('#2a8fb0', '#ffb45a', '#ffe0a0', facets=150, seed=12)
        dr = ImageDraw.Draw(s)
        cx, cy, r = 300, 700, 95
        dr.polygon([(cx + r * math.cos(a * math.pi / 5), cy + r * math.sin(a * math.pi / 5)) for a in range(10)],
                   fill=(255, 236, 170))
        return s
    return P3.sky('#14305a', '#2a6a8e', '#5fa8b0', facets=150, seed=13)          # monsoon: deep teal, not grey


EXT_LIGHT = dict(light=(-0.75, 0.45, -0.45), light_col=(1.15, 0.86, 0.56), ambient=(0.4, 0.33, 0.42))


def ext_render(cam, extra=(), sky='gold', fog=('#ffb98a', 30, 170, 0.7), light=EXT_LIGHT):
    return P3.render([ext_static()] + list(extra), cam, bg=ext_sky(sky), points=(), fog=fog, ss=SS, **light).convert('RGBA')


# ---------------------------------------------------------------- cliff + cave-mouth set (the climb)
def wall_h(x, z):
    return 0.6 * np.sin(x * 0.9) * np.cos(z * 1.1) + 0.35 * np.sin(x * 2.3 + z * 1.7) + 0.25 * np.cos(z * 0.5)


def wall_c(cx, cy, cz, ny):
    a, b = col3('#a8452c'), col3('#d06a36')
    k = (np.sin(cz * 1.3 + cx * 0.4) * 0.5 + 0.5)[:, None]
    return a * (1 - k) + b * k


def mouth_mesh(x0, w=3.2, h=3.0, y0=2.0, z=8.75):
    pts = [(x0 - w / 2, y0), (x0 - w / 2 + 0.1, y0 + h * 0.6), (x0 - w * 0.3, y0 + h * 0.9), (x0, y0 + h),
           (x0 + w * 0.3, y0 + h * 0.9), (x0 + w / 2 - 0.1, y0 + h * 0.6), (x0 + w / 2, y0)]
    V = [(x0, y0 + h * 0.4, z)] + [(px, py, z) for px, py in pts]
    F = [[0, i, i + 1] for i in range(1, len(pts))]
    return P3.Mesh(V, F, col3('#1a0710'))


@functools.lru_cache(None)
def climb_static(mouths=(0.0,)):
    wall = P3.grid(-16, 16, -0.5, 16, 22, 14, wall_h, wall_c, seed=14, jit=0.3).xf(rx=-90).xf(t=(0, 0, 10))
    ground = P3.grid(-18, 18, -16, 10, 18, 14, lambda x, z: 0.25 * np.sin(x * 0.5) * np.cos(z * 0.4),
                     lambda cx, cy, cz, ny: np.where((np.abs(cx) < 1.2)[:, None], col3('#e0b060')[None], col3('#c9a03a')[None]) * np.ones((len(cx), 1)),
                     seed=15, jit=0.3)
    parts = [wall, ground, box(30, 2.0, 2.6, '#b8562e', seed=16, jit=0.12).xf(t=(0, 0, 8.4))]
    for i in range(8):                                                      # stone steps up to the ledge
        parts.append(box(1.8, 0.25 * (i + 1), 0.6, '#d48a50', seed=30 + i, jit=0.04).xf(t=(0, 0, 2.5 + 0.6 * i)))
    for x0 in mouths:
        parts.append(mouth_mesh(x0))
        if len(mouths) > 1:                                                 # carved pillars in the mouths
            for dx in (-0.8, 0.8):
                parts.append(box(0.32, 2.4, 0.32, '#e09a5a', seed=int(40 + x0 * 3 + dx * 5), jit=0.03).xf(t=(x0 + dx, 2.0, 8.5)))
    rng = np.random.default_rng(17)
    for _ in range(14):
        x, z = rng.uniform(-15, 15), rng.uniform(-14, 5)
        if abs(x) > 5 and z < -4:
            parts.append(tree(x, 0, z, s=rng.uniform(1.0, 1.7), seed=int(rng.integers(1000)),
                              col=['#2f9a62', '#3aa86a', '#258a6a'][int(rng.integers(3))]))
    return merge(parts)


def climb_render(cam, extra=(), sky='gold', fog=('#ffb98a', 18, 60, 0.55), light=EXT_LIGHT, mouths=(0.0,)):
    return P3.render([climb_static(mouths)] + list(extra), cam, bg=ext_sky(sky), fog=fog, ss=SS, **light).convert('RGBA')


def path_pos(s):
    """position along the trail: s in metres from the start (-9 m), climbs the steps to the ledge"""
    z = -9 + s
    y = 0.0
    if z > 2.2:
        y = min(2.0, (z - 2.2) / 0.6 * 0.25 + 0.25)
    return 0.0, y, min(z, 8.0)


PILGRIMS = [('#ff7a1a', '#ffd9a0', None), ('#c2185b', '#f6ecd6', '#ffb000'), ('#13a3a8', '#f2efe6', '#e0202a')]


# ================================================================ assets (2D text)
A = {}


def build_assets():
    if A:
        return
    lp.build_assets()
    A.update({k: lp.A[k] for k in ('b_like', 'b_share', 'b_follow')})
    out = ('#3a0a0a', 12)
    A['t_title'] = paper_text('केदारेश्वर गुफा', 170, '#ffd23a', path=FONT_SANS, outline=out)
    A['t_place'] = chip('हरिश्चंद्रगढ़, महाराष्ट्र', size=56, bg='#13a3a8', fg='#ffffff', seed=120, tilt=-1.5)
    A['t_4'] = paper_text('4 खंभे', 120, '#ffffff', path=FONT_SANS, outline=('#3a0a0a', 10))
    A['t_3'] = paper_text('3 टूट चुके!', 110, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 10))
    A['chip_belief'] = chip('मान्यता', size=50, bg='#2b3358', fg='#f6ecd6', seed=121, tilt=2)
    A['t_end'] = paper_text('कलियुग का अंत?', 120, '#ff5a3a', path=FONT_SANS, outline=('#2a0505', 11))
    A['chip_fort'] = chip('हरिश्चंद्रगढ़ किला', size=66, bg='#f6ecd6', fg='#6b1d10', seed=122, tilt=1.5)
    A['chip_mh'] = chip('महाराष्ट्र', size=56, bg='#b3261e', fg='#f6ecd6', seed=123, tilt=-2)
    A['chip_climb'] = chip('घंटों की चढ़ाई', size=60, bg='#f6ecd6', fg='#6b1d10', seed=124, tilt=-1.5)
    A['chip_5ft'] = chip('लगभग 5 फ़ुट', size=60, bg='#ffd23a', fg='#3a0a0a', seed=125, tilt=1.5)
    A['chip_cold'] = chip('बर्फ़ जैसा ठंडा पानी', size=60, bg='#13a3a8', fg='#ffffff', seed=126, tilt=-1.5)
    A['chip_waist'] = chip('कमर तक', size=54, bg='#2b3358', fg='#f6ecd6', seed=127, tilt=2)
    YUG = [('सतयुग', '#ffd23a', '#3a0a0a'), ('त्रेता', '#ff8a1a', '#2a0a05'), ('द्वापर', '#13a3a8', '#ffffff'),
           ('कलियुग', '#b3261e', '#ffffff')]
    for i, (s, bg, fg) in enumerate(YUG):
        A[f'yug{i}'] = chip(s, size=58, bg=bg, fg=fg, seed=130 + i, tilt=[-2, 2, -1.5, 1.5][i])
    A['t_one'] = paper_text('अब बस एक!', 120, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 11))
    A['chip_hist'] = chip('इतिहासकार', size=54, bg='#2b3358', fg='#f6ecd6', seed=140, tilt=-2)
    A['t_11'] = paper_text('लगभग 11वीं सदी', 120, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 11))
    A['chip_rain'] = chip('बारिश में', size=60, bg='#13a3a8', fg='#ffffff', seed=141, tilt=1.5)
    A['t_no'] = paper_text('लगभग नामुमकिन!', 110, '#ff5a3a', path=FONT_SANS, outline=('#2a0505', 11))
    A['q1'] = paper_text('चौथा खंभा', 130, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 12))
    A['q2'] = paper_text('कब तक खड़ा रहेगा?', 100, '#ffffff', path=FONT_SANS, outline=('#3a0a0a', 10))
    A['c_jai'] = paper_text('जय भोलेनाथ', 110, '#ff9a1a', path=FONT_SANS, outline=('#3a0a0a', 10))


@functools.lru_cache(None)
def alt_text(v):
    return paper_text(f'{v:,} मीटर', 130, '#ffd23a', path=FONT_SANS, outline=('#3a0a0a', 12))


def ring2d(c, x, y, r, a, col=(230, 255, 255)):
    if a <= 0.02:
        return
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).ellipse((x - r, y - r * 0.3, x + r, y + r * 0.3), outline=col + (int(255 * a),), width=6)
    c.alpha_composite(ov)


def rain(c, t, n=260, a=150):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    rng = np.random.default_rng(5)
    xs, ys, sp = rng.uniform(0, W, n), rng.uniform(0, H, n), rng.uniform(2200, 3200, n)
    for x, y, s in zip(xs, ys, sp):
        yy = (y + t * s) % (H + 200) - 100
        xx = (x - t * s * 0.18) % W
        dr.line((xx, yy, xx + 12, yy - 70), fill=(205, 240, 255, a), width=3)
    c.alpha_composite(ov)


def darken(c, k, col=(0, 0, 0)):
    if k <= 0:
        return c
    ov = Image.new('RGBA', (W, H), col + (int(255 * clamp(k)),))
    c.alpha_composite(ov)
    return c


# ================================================================ scenes (t local, D duration)
def s0(t, D):  # "Kedareshwar cave!" — four pillars… three have broken
    tg = B[0] + t
    cam = orbit(lerp(5.0, 4.4, smooth(t / D)), lerp(-112, -78, smooth(t / D)), lerp(2.05, 1.85, t / D), ty=1.25, fov=56)
    tb = cap_t('चार खंभे थे') + 1.15
    pil = []
    for i in range(4):
        if i == 3:
            pil.append(('whole',))
            continue
        u = (tg - (tb + 0.28 * i)) / 0.7
        pil.append(('whole',) if u < 0 else ('fall', clamp(u)))
    tn = line_t('hook', 1)
    shake = 0.02 * math.sin(t * 45) * (1 - clamp((tg - tn) / 0.3)) if tg < tn + 0.3 else 0.0
    c = cave_render(tg, cam, pil, shake=shake, pE=(0, 0, 0, 0.2 * (1 - clamp((tg - tn) / 0.5))))
    for i in range(3):
        u = tg - (tb + 0.28 * i + 0.7)
        if 0 < u < 1.0:
            x, y = cam.project((PPOS[i][0] * 1.4, WATER, PPOS[i][1]))
            ring2d(c, x, y, 60 + 260 * u, 1 - u)
    if tg < tn:
        A['t_end'].draw_center(c, 540, 330, scale=1.15 + 0.04 * math.sin(t * 8))
    else:
        pop(A['t_title'], c, 540, 300, tg - tn, dur=0.3, scale=1 + 0.025 * math.sin(t * 6))
        pop(A['t_place'], c, 540, 450, tg - tn - 0.4, dur=0.3)
    pop(A['t_4'], c, 540, 600, t - (cap_t('चार खंभे थे') - B[0]), dur=0.3)
    if tg > tb:
        pop(A['t_3'], c, 540, 735, tg - tb, dur=0.3)
    return c


def s1(t, D):  # belief: the day the fourth breaks, Kali Yuga ends
    tg = B[1] + t
    u = smooth(t / D)
    cam = Camera((lerp(3.1, 2.45, u), lerp(1.2, 1.05, u), lerp(-3.6, -2.9, u)), (1.2, 1.7, -1.2), fov=55)
    tq = cap_t('जिस दिन चौथा') - B[1]
    shake = 0.025 * math.sin(t * 45) * clamp((t - tq) / 0.3) if t > tq else 0.0
    red = 0.25 * clamp((t - tq) / 0.5) * (0.6 + 0.4 * math.sin(t * 9)) if t > tq else 0.0
    c = cave_render(tg, cam, NOW, shake=shake, pE=(0, 0, 0, red), gold=0.8)
    if t > tq:
        x0, y0 = cam.project((1.25, 1.9, -1.47))
        x1, y1 = cam.project((1.2, 1.35, -1.47))
        k = clamp((t - tq) / 1.2)
        ov = ImageDraw.Draw(c)
        pts = [(x0, y0), (x0 + 18, lerp(y0, y1, 0.3)), (x0 - 10, lerp(y0, y1, 0.55)), (x0 + 14, lerp(y0, y1, 0.8)), (x1, y1)]
        n = 1 + int(k * (len(pts) - 1))
        ov.line(pts[:n + 1] if n < len(pts) else pts, fill=(40, 8, 8, 255), width=7)
    pop(A['chip_belief'], c, 540, 250, t - 0.1, dur=0.3)
    pop(A['t_end'], c, 540, 400, t - (cap_t('उस दिन कलियुग') - B[1]), dur=0.3,
        scale=1 + 0.03 * math.sin(t * 8))
    return c


def s2(t, D):  # Harishchandragad fort, Maharashtra, ~1,400 m
    u = smooth(t / D)
    cam = Camera((lerp(-26, -4, u), lerp(24, 34, u), lerp(-38, 8, u)), (lerp(-4, 1, u), lerp(10, 15, u), 62), fov=50)
    c = ext_render(cam)
    tf = cap_t('महाराष्ट्र के') - B[2]
    pop(A['chip_fort'], c, 540, 260, t - tf, dur=0.3)
    pop(A['chip_mh'], c, 540, 380, t - tf - 0.35, dur=0.3)
    ta = cap_t('लगभग 1,400') - B[2]
    if t > ta:
        v = int(round(1400 * ease_out(clamp((t - ta) / 1.3)) / 50) * 50)
        alt_text(v).draw_center(c, 540, 560, scale=lerp(0.85, 1.0, ease_back(clamp((t - ta) / 0.3))))
    return c


def s3(t, D):  # after hours of climbing… a dark cave in the rock
    tg = B[3] + t
    tm = cap_t('चट्टान में') - B[3]
    ws = 1.25
    figs = []
    for j, (cl, cl2, tb) in enumerate(PILGRIMS):
        s = 3.0 + ws * t - 1.6 * j
        x, y, z = path_pos(s)
        figs.append(person(cl, cl2, walk=s * 4.2, turban=tb, seed=300 + j * 10).xf(t=(x + (j - 1) * 0.25, y, z)))
    lead = path_pos(3.0 + ws * t)
    if t < tm:
        cam = Camera((3.6, lead[1] + 3.4, lead[2] - 7.5), (0, lead[1] + 1.8, lead[2] + 3), fov=58)
    else:
        u = smooth((t - tm) / (D - tm))
        p0 = np.array((3.6, lead[1] + 3.4, lead[2] - 7.5))
        p1 = np.array((0.0, 3.3, 7.6))
        cam = Camera(tuple(p0 + (p1 - p0) * u), tuple(np.array((0, lead[1] + 1.8, lead[2] + 3)) * (1 - u) + np.array((0, 3.3, 9.5)) * u), fov=55)
    c = climb_render(cam, figs)
    pop(A['chip_climb'], c, 540, 260, t - 0.2, dur=0.3)
    if t > tm:
        darken(c, clamp((t - (D - 0.7)) / 0.6) * 0.85)
    return c


def s4(t, D):  # inside: ~5 ft Shivling standing in waist-deep ice-cold water
    tg = B[4] + t
    u = smooth(t / D)
    lit = smooth(t / 0.9)
    cam = Camera((lerp(0.6, -0.5, u), lerp(1.95, 1.75, u), lerp(-6.4, -4.3, u)), (0.1, 1.3, 0), fov=54)
    pil = person('#ff7a1a', '#ffd9a0', turban=None, arm_r=62, arm_l=55, seed=400, diya=True).xf(ry=25).xf(
        t=(-0.5, -0.05, -1.8))
    c = cave_render(tg, cam, NOW, diya_k=lerp(0.1, 1.0, lit), key=lerp(0.1, 1.0, lit), gold=lit, extra=[pil])
    x, y = cam.project((-0.5, WATER, -1.8))
    for k in range(2):
        ph = (t * 0.7 + k * 0.5) % 1
        ring2d(c, x, y, 30 + 140 * ph, 0.6 * (1 - ph))
    t5 = cap_t('लगभग 5 फ़ुट') - B[4]
    if t > t5:
        xa, ya = cam.project((0.55, 0.72, -0.3))
        xb, yb = cam.project((0.55, 2.0, -0.3))
        k = ease_out(clamp((t - t5) / 0.5))
        dr = ImageDraw.Draw(c)
        dr.line((xa, ya, xa, lerp(ya, yb, k)), fill=(255, 210, 58, 255), width=8)
        for yy in (ya, lerp(ya, yb, k)):
            dr.line((xa - 22, yy, xa + 22, yy), fill=(255, 210, 58, 255), width=8)
        pop(A['chip_5ft'], c, 540, 300, t - t5, dur=0.3)
    tc = cap_t('कमर तक') - B[4]
    pop(A['chip_cold'], c, 540, 430, t - tc - 0.8, dur=0.3)
    pop(A['chip_waist'], c, 760, 1180, t - tc, dur=0.3)
    return c


YUG_T = None


def yug_times():
    t0 = cap_t('सतयुग')
    return [t0 + 0.05, t0 + 0.45, t0 + 0.85, cap_t('और कलियुग')]


def s5(t, D):  # belief: the four pillars are the four yugas
    tg = B[5] + t
    u = smooth(t / D)
    cam = orbit(lerp(5.6, 5.0, u), lerp(-125, -60, u), 2.05, ty=1.45, fov=60)
    k = smooth(t / 0.8)
    pil = WHOLE if t > 0.4 else NOW
    glow = 0.35 * k
    c = cave_render(tg, cam, pil, pE=(glow,) * 4)
    pop(A['chip_belief'], c, 540, 250, t - 0.1, dur=0.3)
    for i, ty in enumerate(yug_times()):
        x, y = cam.project((PPOS[i][0], 1.75, PPOS[i][1]))
        pop(A[f'yug{i}'], c, min(max(x, 150), 930), y, tg - ty, dur=0.3, scale=0.9)
    return c


def s6(t, D):  # at the end of each yuga a pillar broke… now only one remains
    tg = B[6] + t
    t0 = cap_t('हर युग के अंत') + 0.35
    tone = cap_t('एक खंभा टूटा') + 1.1
    if tg < tone:
        cam = orbit(5.0, lerp(-60, -95, smooth(t / (tone - B[6]))), 2.05, ty=1.45, fov=60)
    else:
        u = smooth((tg - tone) / (B[7] - tone))
        cam = Camera((lerp(0.0, 2.6, u), lerp(2.05, 1.3, u), lerp(-5.0, -3.3, u)), (lerp(0, 1.25, u), 1.4, lerp(0, -1.25, u)), fov=52)
    pil = []
    for i in range(3):
        uu = (tg - (t0 + 0.55 * i)) / 0.7
        pil.append(('whole',) if uu < 0 else ('fall', clamp(uu)))
    pil.append(('whole',))
    kali = 0.3 + 0.2 * math.sin(t * 5) if tg > tone else 0.2
    c = cave_render(tg, cam, pil, pE=(0.2, 0.2, 0.2, kali))
    for i in range(4):
        x, y = cam.project((PPOS[i][0], 1.75, PPOS[i][1]))
        fade = 1.0 if i == 3 else 1 - clamp((tg - (t0 + 0.55 * i)) / 0.4)
        if fade > 0.02 and x > -100:
            A[f'yug{i}'].draw_center(c, min(max(x, 150), 930), y, scale=0.9, alpha=fade)
    for i in range(3):
        u = tg - (t0 + 0.55 * i + 0.7)
        if 0 < u < 1.0:
            x, y = cam.project((PPOS[i][0] * 1.4, WATER, PPOS[i][1]))
            ring2d(c, x, y, 60 + 240 * u, 1 - u)
    pop(A['t_one'], c, 540, 330, tg - tone, dur=0.3)
    return c


def s7(t, D):  # historians date these caves to about the 11th century
    tg = B[7] + t
    u = smooth(t / D)
    cam = Camera((lerp(-8.5, -5.5, u), lerp(4.2, 3.8, u), lerp(-3.5, -1.0, u)), (lerp(-1.5, 0.0, u), 3.0, 8.6), fov=58)
    hit = (t * 2.2) % 1
    arm = 70 + 60 * (1 - ease_out(hit))
    sc = person('#13a3a8', '#f2efe6', turban='#ff7a1a', arm_r=arm, arm_l=50, seed=500).xf(ry=180).xf(t=(-2.6, 2.0, 7.5))
    tool = box(0.08, 0.5, 0.08, '#5a3a2a').xf(rx=-arm + 90).xf(t=(-2.3, 2.0 + 1.44, 7.5 - 0.3))
    c = climb_render(cam, [sc, tool], mouths=(0.0, -5.0, 5.0))
    if hit < 0.25:
        x, y = cam.project((-2.5, 3.6, 8.55))
        look.add_flare  # sparks come from the particles pass; a small flash here
        dr = ImageDraw.Draw(c)
        for k in range(8):
            a = k * math.pi / 4 + t
            r = 20 + 120 * hit
            dr.line((x, y, x + r * math.cos(a), y + r * math.sin(a)), fill=(255, 220, 120, 255), width=5)
    pop(A['chip_hist'], c, 540, 250, t - 0.1, dur=0.3)
    pop(A['t_11'], c, 540, 400, t - (cap_t('लगभग 11वीं') - B[7]), dur=0.3)
    return c


def stream_mesh(t):
    def cf(cx, cy, cz, ny):
        k = (np.sin((cx + t * 7.0) * 1.6 + cz * 2.0) > 0.55)[:, None]
        return np.where(k, col3('#e8fbff')[None], col3('#1fb4c0')[None]) * np.ones((len(cx), 1))
    return P3.grid(-18, 18, -2.8, -0.6, 30, 3, lambda x, z: 0.32 + 0.06 * np.sin(x * 2.0 + t * 9), cf, seed=19, jit=0.2, E=0.25)


def s8(t, D):  # in the rains a strong stream blocks the way… nearly impossible to reach
    tg = B[8] + t
    tcut = cap_t('शिवलिंग तक') - B[8] - 0.15
    if t < tcut:
        u = smooth(t / tcut)
        s = min(3.0 + 1.0 * t, 4.6)
        x, y, z = path_pos(s)
        walking = s < 4.6
        man = person('#ff7a1a', '#ffd9a0', walk=s * 4.2 if walking else 0.0, arm_r=0 if walking else 100, seed=600).xf(t=(0.2, y, z))
        cam = Camera((lerp(4.2, 3.4, u), 3.0, lerp(-11.0, -10.0, u)), (0, 1.2, -0.5), fov=58)
        c = climb_render(cam, [man, stream_mesh(t)], sky='rain', fog=('#3a6a8a', 12, 50, 0.6),
                         light=dict(light=(-0.4, 0.8, -0.3), light_col=(0.7, 0.72, 0.78), ambient=(0.38, 0.36, 0.48)))
        rain(c, t)
        pop(A['chip_rain'], c, 540, 260, t - 0.05, dur=0.3)
    else:
        lt = t - tcut
        cam = orbit(4.2, -90 + 8 * lt, 1.6, ty=1.3)
        lev = lerp(WATER, 1.62, smooth(lt / 2.0))
        c = cave_render(tg, cam, NOW, level=lev, diya_k=0.45, key=0.6, gold=0.55)
        rain(c, t, n=120, a=90)
        pop(A['t_no'], c, 540, 330, lt - 0.3, dur=0.3)
    return c


def s9(t, D):  # CTA: how long will the fourth pillar stand?  Jai Bholenath, follow
    tg = B[9] + t
    cam = orbit(4.1, -90 + 10 * math.sin(t * 0.5), 1.6, ty=1.35)
    c = cave_render(tg, cam, NOW, pE=(0.15, 0.15, 0.15, 0.25 + 0.15 * math.sin(t * 5)))
    pop(A['q1'], c, 540, 280, t - 0.05, dur=0.3)
    pop(A['q2'], c, 540, 420, t - 0.3, dur=0.3)
    tb = line_t('cta', 1) - B[9]
    pop(A['c_jai'], c, 540, 1110, t - tb, dur=0.3)
    for key, x, dt in (('b_like', 250, 0.3), ('b_share', 540, 0.5), ('b_follow', 830, 0.7)):
        ts = tb + dt
        pulse = 1 + 0.06 * max(0.0, math.sin((t - ts) * 6)) * math.exp(-max(0.0, t - ts) * 0.6)
        pop(A[key], c, x, 1240, t - ts, dur=0.25, scale=pulse)
    return c


def cover_frame():
    cam = orbit(3.9, -80, 1.6, ty=1.4)
    c = cave_render(0.3, cam, [('whole',)] * 4, pE=(0.15,) * 4)
    A['t_end'].draw_center(c, 540, 320, scale=1.15)
    A['t_title'].draw_center(c, 540, 1500, scale=0.85)
    A['t_place'].draw_center(c, 540, 1650)
    return c


SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9]
assert len(SCENES) == len(B) - 1, (len(SCENES), B)


def scene_frame(k, t):
    D = B[k + 1] - B[k]
    return SCENES[k](max(0.0, t - B[k]), D)


def key_moments():
    tb = cap_t('चार खंभे थे') + 1.15
    return [(tb + 0.7, 540, 1000, 0.6), (cap_t('उस दिन कलियुग'), 540, 420, 1.15), (B[4] + 0.6, 540, 900, 0.9),
            (B[5] + 0.4, 540, 900, 0.8), (cap_t('एक खंभा टूटा') + 1.1, 700, 900, 0.9), (B[9] + 0.2, 540, 900, 0.6)]


KINDS = {0: ('sparks', 'smoke'), 1: ('smoke',), 2: ('petals',), 3: ('petals',), 4: ('sparks', 'smoke'),
         5: ('sparks',), 6: ('sparks', 'smoke'), 7: ('sparks',), 8: (), 9: ('petals', 'sparks')}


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

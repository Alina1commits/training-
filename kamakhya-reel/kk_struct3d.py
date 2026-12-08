"""LOW-POLY 3D Kamakhya temple (Nilachal style) for the Kamakhya reel (../look/poly3d.py), rendered as a sprite.
Nilachal type: a ribbed BEEHIVE dome (now gold-plated) over the sanctum, ringed by small beehive angashikharas,
and in front the long mandapas with Assamese do-chala (curved hut) roofs carrying five small domes (Pancharatna)."""
import functools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'look'))
sys.path.insert(1, os.path.join(HERE, '..', 'seetha-reel'))
import numpy as np
from PIL import Image

import poly3d as P3
from poly3d import box, merge, prism, sphere
import st_struct3d as _st
from st_struct3d import render_sprite

# redraw only the steps over the decals (the hall's own front wall would hide the door)
_st._front_faces = lambda m: m.V[m.F][:, :, 2].max(1) < -5.3

GOLD, GOLD2 = '#f2b632', '#d8902a'
STONE, STONE_D = '#c0704a', '#9a5236'      # warm reddish-brown stone (kept saturated, not muddy)
CREAM = '#f3dcb0'


def beehive(R, H, col_a, col_b, lon=24, lat=9, rib=0.06, seed=0):
    """ribbed beehive dome: surface of revolution r(u) = R (1 - u^1.7)^0.55, alternate meridians pushed out = ribs"""
    V, C, F = [], [], []
    for i in range(lat + 1):
        u = i / lat
        r = R * max(0.0, 1 - u ** 1.7) ** 0.55
        for j in range(lon):
            a = 2 * math.pi * j / lon
            rr = r * (1 + (rib if j % 2 == 0 else -rib))
            V.append([rr * math.cos(a), H * u, rr * math.sin(a)])
    for i in range(lat):
        for j in range(lon):
            a_, b_ = i * lon + j, i * lon + (j + 1) % lon
            c_, d_ = a_ + lon, b_ + lon
            F += [[a_, d_, b_], [a_, c_, d_]]
            col = P3.col3(col_a if j % 2 == 0 else col_b) * (1 + 0.05 * math.sin(i * 1.7 + j))
            C += [col, col]
    m = P3.Mesh(V, F, np.clip(np.array(C), 0, 255))
    m.F = P3._outward(m.V, m.F)
    return m


def kalash(y, s=1.0, seed=0):
    return [sphere(0.34 * s, '#ffd04a', lat=4, lon=10, seed=seed, squash=(1, 0.8, 1)).xf(t=(0, y + 0.25 * s, 0)),
            sphere(0.22 * s, '#ffd04a', lat=4, lon=10, seed=seed + 1).xf(t=(0, y + 0.72 * s, 0)),
            prism(0.05 * s, 0.01, 0.6 * s, '#ffe07a', n=6, seed=seed + 2).xf(t=(0, y + 0.9 * s, 0))]


def dochala(w, d, h, col, ridge, seed=0, n=8):
    """Assamese curved hut roof: a barrel vault along z whose cross-section droops at the eaves"""
    V, F = [], []
    xs = np.linspace(-w / 2, w / 2, n + 1)
    for z in (-d / 2, d / 2):
        for x in xs:
            u = abs(x) / (w / 2)
            V.append([x, h * (1 - u ** 1.6) - 0.15 * u, z])
    m = n + 1
    for k in range(n):
        F += [[k, k + 1, m + k + 1], [k, m + k + 1, m + k]]
    rng = np.random.default_rng(seed)
    C = [P3.col3(col if k % 2 == 0 else ridge) * (1 + rng.uniform(-0.05, 0.05)) for k in range(n) for _ in range(2)]
    gable = [[x, h * (1 - (abs(x) / (w / 2)) ** 1.6) - 0.15 * abs(x) / (w / 2)] for x in xs]
    for z in (-d / 2, d / 2):                                     # gable ends
        base = len(V)
        V += [[x, y, z] for x, y in gable] + [[0, -0.2, z]]
        for k in range(n):
            F.append([base + k, base + k + 1, base + m])
            C.append(P3.col3(STONE_D))
    M = P3.Mesh(V, F, np.array(C, np.float32))
    return M


@functools.lru_cache(None)
def temple_mesh():
    ms = [box(14.0, 0.6, 11.0, '#b8a089', seed=1, jit=0.03)]                                    # stone platform
    ms.append(box(13.0, 0.3, 10.0, '#d6c2a4', seed=2).xf(t=(0, 0.6, 0)))
    # sanctum block (back) with carved band
    ms.append(prism(3.3, 3.1, 3.4, STONE, n=8, seed=3).xf(t=(0, 0.9, 2.2)))
    ms.append(prism(3.55, 3.55, 0.35, CREAM, n=8, seed=4).xf(t=(0, 4.3, 2.2)))
    for k in range(8):                                                                          # pilasters
        a = 2 * math.pi * (k + 0.5) / 8
        ms.append(box(0.35, 3.3, 0.35, STONE_D, seed=10 + k).xf(t=(3.05 * math.cos(a), 0.9, 2.2 + 3.05 * math.sin(a))))
    # the big gold beehive + ring of small beehives
    ms.append(beehive(3.1, 6.4, GOLD, GOLD2, seed=5).xf(t=(0, 4.65, 2.2)))
    ms += [m.xf(t=(0, 4.65 + 6.4, 2.2)) for m in kalash(0, 1.4, seed=6)]
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        x, z = 3.0 * math.cos(a), 2.2 + 3.0 * math.sin(a)
        ms.append(prism(0.7, 0.7, 0.6, STONE, n=8, seed=20 + k).xf(t=(x, 4.65, z)))
        ms.append(beehive(0.72, 1.9, GOLD, GOLD2, lon=16, lat=6, seed=30 + k).xf(t=(x, 5.25, z)))
        ms += [m.xf(t=(x, 5.25 + 1.9, z)) for m in kalash(0, 0.45, seed=40 + k)]
    # mandapa in front: long hall, do-chala roof, five small domes (Pancharatna)
    ms.append(box(8.6, 3.0, 5.0, STONE, seed=50).xf(t=(0, 0.9, -2.7)))
    ms.append(box(9.0, 0.3, 5.4, CREAM, seed=51).xf(t=(0, 3.9, -2.7)))
    for y in (1.15, 2.5):
        ms.append(box(8.75, 0.16, 5.15, CREAM, seed=53 + int(y * 10)).xf(t=(0, y, -2.7)))
    ms.append(dochala(9.4, 5.6, 1.6, '#e0552e', '#b8401f', seed=52).xf(t=(0, 4.2, -2.7), ry=90, s=(0.62, 1, 1.68)))
    for k, (x, z) in enumerate(((-3.1, -4.6), (3.1, -4.6), (-3.1, -0.8), (3.1, -0.8), (0, -2.7))):
        y = 4.2 + (1.55 if x == 0 else 0.55)
        ms.append(beehive(0.62 if x else 0.85, 1.6 if x else 2.2, GOLD, GOLD2, lon=16, lat=6, seed=60 + k).xf(t=(x, y, z)))
        ms += [m.xf(t=(x, y + (1.6 if x else 2.2), z)) for m in kalash(0, 0.4 if x else 0.55, seed=70 + k)]
    # steps
    for k in range(4):
        ms.append(box(4.0, 0.22, 0.5, '#d6c2a4', seed=80 + k).xf(t=(0, 0.9 - 0.22 * (k + 1), -5.45 - 0.5 * k)))
    # red flag on the main kalash
    top = 4.65 + 6.4 + 1.4 * 1.5
    ms.append(prism(0.04, 0.04, 1.8, '#7a4a2a', n=5, seed=90).xf(t=(0, top, 2.2)))
    ms.append(P3.Mesh([[0, top + 1.8, 2.2], [0, top + 1.1, 2.2], [1.4, top + 1.5, 2.2]], [[0, 1, 2]], P3.col3('#ff2a2a'), E=0.4))
    # decals: doorway + red cloth banners on the mandapa front
    z = -5.21
    dec = [P3.Mesh([[-1.0, 0.9, z], [1.0, 0.9, z], [1.0, 3.2, z], [-1.0, 3.2, z]], [[0, 1, 2], [0, 2, 3]], P3.col3('#ffd04a')),
           P3.Mesh([[-0.75, 0.9, z - 0.02], [0.75, 0.9, z - 0.02], [0.75, 2.9, z - 0.02], [-0.75, 2.9, z - 0.02]], [[0, 1, 2], [0, 2, 3]],
                   P3.col3('#4a160e'))]
    for x in (-3.2, -2.0, 2.0, 3.2):
        dec.append(P3.Mesh([[x - 0.3, 1.6, z], [x + 0.3, 1.6, z], [x + 0.3, 3.6, z], [x - 0.3, 3.6, z]], [[0, 1, 2], [0, 2, 3]],
                           P3.col3('#d81e2e')))
    return merge(ms), dec


@functools.lru_cache(None)
def temple(view=0):
    m, dec = temple_mesh()
    if view == 0:      # three-quarter front
        return render_sprite(m, decals=dec, cam_pos=(-9, 8.5, -24), target=(0, 5.2, 0), fov=40, size=(1200, 1200))
    return render_sprite(m, decals=dec, cam_pos=(0, 6, -26), target=(0, 5.6, 0), fov=40, size=(1200, 1200))


if __name__ == '__main__':
    a, b = temple(0), temple(1)
    sh = Image.new('RGBA', (a.width + b.width + 60, max(a.height, b.height) + 40), (80, 150, 190, 255))
    sh.alpha_composite(a, (20, 20))
    sh.alpha_composite(b, (a.width + 40, 20))
    sh.convert('RGB').save(sys.argv[1])

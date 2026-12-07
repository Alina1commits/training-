"""LOW-POLY 3D structures for the Seetha Amman reel (../look/poly3d.py), rendered as transparent sprites that sit on
paper-cut backgrounds. Kovil = the small, brightly painted Tamil temple at Sita Eliya; ram_mandir = Ayodhya (pink stone)."""
import functools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'look'))
import numpy as np
from PIL import Image

import poly3d as P3
from poly3d import Camera, box, merge, prism, sphere


def tiered(levels, base_w, base_d, step, colours, y0, seed=0, shrink=0.78):
    """Dravidian-style stepped tower: boxes shrinking upward, each with a thin cornice band"""
    ms, y, w, d = [], y0, base_w, base_d
    for k in range(levels):
        c = colours[k % len(colours)]
        ms.append(box(w, step, d, c, seed=seed + k, jit=0.02).xf(t=(0, y, 0)))
        ms.append(box(w * 1.08, step * 0.16, d * 1.08, '#f6d36a', seed=seed + 20 + k, jit=0.01).xf(t=(0, y + step * 0.84, 0)))
        for sx in (-1, 1):  # little kudu niches / figures as bright facets on the front
            ms.append(box(w * 0.14, step * 0.5, 0.06, '#e4405a' if k % 2 else '#2fb3a8', seed=seed + 40 + k).xf(
                t=(sx * w * 0.28, y + step * 0.18, -d / 2 - 0.03)))
        y += step
        w *= shrink
        d *= shrink
    return ms, y, w


@functools.lru_cache(None)
def kovil_mesh():
    ms = [box(7.2, 0.45, 5.2, '#efe2c6', seed=1, jit=0.03)]                                   # plinth
    ms += [box(6.4, 2.2, 3.6, '#fbf2dc', seed=2, jit=0.02).xf(t=(0, 0.45, 0.6))]              # sanctum + hall walls
    ms += [box(6.8, 0.22, 4.0, '#e0402e', seed=3).xf(t=(0, 2.65, 0.6))]                        # red parapet
    for x in (-2.6, -1.3, 1.3, 2.6):                                                           # front pillars
        ms.append(prism(0.17, 0.15, 2.2, '#f4c64a', n=6, seed=100 + int(x * 10)).xf(t=(x, 0.45, -1.55)))
    ms.append(box(6.6, 0.25, 1.2, '#f39a2c', seed=6).xf(t=(0, 2.65, -1.55)))                   # porch roof
    z = -1.22                                                                                   # doorway (flat quad + gold frame)
    dec = []
    dec.append(P3.Mesh([[-0.85, 0.45, z - 0.01], [0.85, 0.45, z - 0.01], [0.85, 2.35, z - 0.01], [-0.85, 2.35, z - 0.01]],
                      [[0, 1, 2], [0, 2, 3]], P3.col3('#f6c23a')))
    dec.append(P3.Mesh([[-0.65, 0.45, z - 0.03], [0.65, 0.45, z - 0.03], [0.65, 2.1, z - 0.03], [-0.65, 2.1, z - 0.03]],
                      [[0, 1, 2], [0, 2, 3]], P3.col3('#5a1e14')))
    for k, x in enumerate(np.linspace(-2.9, 2.9, 14)):                                          # red-white kovil stripes
        if abs(x) > 0.9 and k % 2 == 0:
            dec.append(P3.Mesh([[x - 0.11, 0.75, -1.215], [x + 0.11, 0.75, -1.215], [x + 0.11, 2.25, -1.215], [x - 0.11, 2.25, -1.215]],
                               [[0, 1, 2], [0, 2, 3]], P3.col3('#d8322a')))
    tw, top, w = tiered(4, 3.0, 2.4, 0.85, ['#2fb3a8', '#f39a2c', '#e0402e', '#4a7bd8'], 2.87, seed=10, shrink=0.8)
    ms += [m.xf(t=(0, 0, 1.0)) for m in tw]
    ms.append(sphere(w * 0.72, '#f6c23a', lat=4, lon=8, seed=30, squash=(1, 0.75, 1)).xf(t=(0, top + 0.25, 1.0)))
    ms.append(prism(0.14, 0.02, 0.7, '#ffd34a', n=6, seed=31, E=0.25).xf(t=(0, top + 0.6, 1.0)))   # kalasam
    # little Hanuman shrine beside it, saffron
    ms.append(box(1.6, 1.4, 1.6, '#f07a22', seed=40, jit=0.02).xf(t=(-4.4, 0.0, -0.4)))
    hs, ht, hw = tiered(2, 1.4, 1.4, 0.5, ['#e0402e', '#f6c23a'], 1.4, seed=50)
    ms += [m.xf(t=(-4.4, 0, -0.4)) for m in hs]
    ms.append(prism(0.1, 0.01, 0.5, '#ffd34a', n=6, seed=51).xf(t=(-4.4, ht, -0.4)))
    return merge(ms), dec


@functools.lru_cache(None)
def mandir_mesh():
    """Ayodhya Ram temple, simplified: pink sandstone plinth, pillared mandapa, curved nagara shikhara"""
    pink, pink_d = '#f2a98a', '#e08a6c'
    ms = [box(9.0, 0.9, 6.0, pink_d, seed=1, jit=0.03)]
    ms += [box(8.0, 0.3, 5.4, pink, seed=2).xf(t=(0, 0.9, 0))]
    for x in np.linspace(-3.4, 3.4, 7):
        ms.append(prism(0.2, 0.18, 2.4, pink, n=6, seed=int(x * 10) + 100).xf(t=(x, 1.2, -2.2)))
    ms.append(box(8.2, 2.4, 3.6, pink, seed=3).xf(t=(0, 1.2, 0.6)))
    ms.append(box(8.6, 0.35, 5.0, pink_d, seed=4).xf(t=(0, 3.6, 0)))
    for k, (dx, h) in enumerate(((-2.8, 1.6), (0, 0), (2.8, 1.6))):        # three shikharas, the middle one tallest
        hh = 5.5 if dx == 0 else 3.0
        rings = 6
        sk = prism(1.5 if dx == 0 else 1.0, 0.25, hh, pink, n=8, seed=60 + k, rings=rings, jit=0.03)
        V = sk.V.copy()
        u = V[:, 1] / hh
        V[:, 0] *= 1 + 0.25 * np.sin(np.pi * u * 0.9)
        V[:, 2] *= 1 + 0.25 * np.sin(np.pi * u * 0.9)
        sk = P3.Mesh(V, sk.F, sk.C, sk.E)
        ms.append(sk.xf(t=(dx, 3.95, 0.6)))
        ms.append(sphere(0.32 if dx == 0 else 0.22, '#f6c23a', lat=3, lon=8, seed=70 + k, squash=(1, 0.6, 1)).xf(t=(dx, 3.95 + hh, 0.6)))
        ms.append(prism(0.06, 0.02, 0.6, '#ffd34a', n=5, seed=80 + k).xf(t=(dx, 4.1 + hh, 0.6)))
    ms.append(P3.Mesh([[0, 9.95 + 0.6, 0.6], [0, 9.95 + 1.3, 0.6], [1.1, 9.95 + 1.0, 0.6]], [[0, 1, 2]], P3.col3('#ff7a1a'), E=0.4))
    return merge(ms)


def render_sprite(mesh, cam_pos, target, fov=40, size=(1100, 1100), light=(-0.55, 0.75, -0.5), glow=True, ss=2, decals=None):
    """decals (door, stripes, painted details) are drawn in a second pass so the painter's sort can't hide them;
    the pillars in front are redrawn on top of them."""
    big = (size[0] * ss, size[1] * ss)
    cam = Camera(cam_pos, target, fov=fov, size=big)
    kw = dict(light=light, light_col=(1.0, 0.86, 0.66), ambient=(0.5, 0.44, 0.46), ss=1)
    img = P3.render(mesh, cam, bg='transparent', **kw)
    if decals is not None:
        for d_ in decals:
            img = P3.render(d_, cam, canvas=img, **kw)
        fr = P3.Mesh(mesh.V, mesh.F[_front_faces(mesh)], mesh.C[_front_faces(mesh)], mesh.E[_front_faces(mesh)])
        img = P3.render(fr, cam, canvas=img, **kw)
    img = img.convert('RGBA').resize(size, Image.LANCZOS)
    bb = img.getbbox()
    return img.crop(bb) if bb else img


def _front_faces(m, zmax=-1.3):
    return m.V[m.F][:, :, 2].max(1) < zmax          # everything entirely in front of the wall (pillars, porch, steps)


@functools.lru_cache(None)
def kovil(yaw=0):
    m, dec = kovil_mesh()
    return render_sprite(m, decals=dec, cam_pos=(-3.5, 5.0, -17), target=(-0.6, 2.8, 0.5), fov=38)


@functools.lru_cache(None)
def mandir():
    return render_sprite(mandir_mesh(), (-6, 6, -20), (0, 4.5, 0))


if __name__ == '__main__':
    a, b = kovil(), mandir()
    sh = Image.new('RGBA', (a.width + b.width + 60, max(a.height, b.height) + 40), (120, 180, 200, 255))
    sh.alpha_composite(a, (20, 20))
    sh.alpha_composite(b, (a.width + 40, 20))
    sh.convert('RGB').save(sys.argv[1])

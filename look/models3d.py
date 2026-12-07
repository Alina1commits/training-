"""Shared low-poly 3D models (free: numpy + Pillow via poly3d) and a sprite helper for compositing
3D characters onto 2D (paper-cut) backgrounds.

    img = sprite(shiva_mesh('fierce', blue=1, arm=True), size=(700, 1000), anchor=((0, 1.76, 0), (350, 330)))
"""
import math

import numpy as np
from PIL import Image

import poly3d as P3
from poly3d import Camera, box, col3, merge, prism, sphere

SKIN, SKIN_D, HAIR, NEEL = (78, 138, 214), (52, 104, 186), (40, 24, 30), (22, 40, 140)
CHAR_LIGHT = dict(light=(-0.45, 0.55, -1.0), light_col=(0.95, 0.82, 0.62), ambient=(0.48, 0.44, 0.52))


def mix(a, b, k):
    return tuple(a_ + (b_ - a_) * k for a_, b_ in zip(a, b))


def sprite(mesh, size, anchor, cam_dist=6.0, cam_h=0.0, fov=30, light=CHAR_LIGHT, ss=2, yaw=0.0):
    """render a mesh (facing -z) to a transparent RGBA sprite; anchor=(3D point, its pixel position)"""
    p3, (ax, ay) = anchor
    a = math.radians(yaw)
    pos = (p3[0] + cam_dist * math.sin(a), p3[1] + cam_h, p3[2] - cam_dist * math.cos(a))
    cam = Camera(pos, p3, fov=fov, size=size, center=(ax, ay))
    return P3.render(mesh, cam, bg='transparent', ss=ss, **light)


def limb(p0, p1, r0, r1, col, n=6, seed=0):
    """a prism from point p0 to p1"""
    p0, p1 = np.asarray(p0, np.float32), np.asarray(p1, np.float32)
    d = p1 - p0
    L = float(np.linalg.norm(d)) or 1e-3
    y = d / L
    a = np.array([0, 0, 1], np.float32) if abs(y[2]) < 0.9 else np.array([1, 0, 0], np.float32)
    x = np.cross(a, y)
    x /= np.linalg.norm(x)
    z = np.cross(x, y)
    m = prism(r0, r1, L, col, n=n, seed=seed)
    R = np.stack([x, y, z], 1)
    return P3.Mesh(m.V @ R.T + p0, m.F, m.C, m.E)


def eye(x, y, z, mood, op, look=0.0):
    parts = []
    if mood == 'pain':
        for sg in (-1, 1):
            parts.append(box(0.085, 0.02, 0.02, HAIR).xf(rz=sg * 24).xf(t=(x + sg * 0.035, y - 0.01, z)))
    elif mood == 'smile':
        for sg in (-1, 1):
            parts.append(box(0.085, 0.022, 0.02, HAIR).xf(rz=-sg * 28).xf(t=(x + sg * 0.035, y - 0.005, z)))
    elif op < 0.15:
        parts.append(box(0.14, 0.018, 0.02, HAIR).xf(t=(x, y - 0.008, z)))
    else:
        h = 0.075 * op
        parts.append(box(0.14, h, 0.02, '#faf8f0', E=0.15).xf(t=(x, y - h / 2, z)))
        parts.append(box(0.05, min(0.06, h * 0.9), 0.02, '#1e1614').xf(t=(x + look, y - min(0.06, h * 0.9) / 2, z - 0.012)))
        parts.append(box(0.16, 0.018, 0.02, HAIR).xf(t=(x, y + h / 2 - 0.006, z - 0.01)))
    return parts


def shiva_mesh(mood='calm', blue=0.0, blink=0.0, arm=False, bowl=False):
    """Shiva bust facing -z, face centre ~(0, 1.76, -0.3). mood: calm / drink / pain / fierce / smile."""
    P = []
    # body, tiger-skin cloth, hair falling behind
    P.append(prism(0.34, 0.44, 0.78, SKIN, n=8, seed=1).xf(t=(0, 0.48, 0), s=(1, 1, 0.65)))
    P.append(prism(0.44, 0.4, 0.3, '#d9962f', n=8, seed=2).xf(t=(0, 0.3, 0), s=(1, 1, 0.7)))
    for k in range(6):
        a = math.radians(200 + k * 28)
        P.append(box(0.04, 0.24, 0.03, '#2a160e').xf(t=(0.43 * math.cos(a), 0.32, 0.3 * math.sin(a))))
    P.append(box(0.62, 0.95, 0.26, HAIR, seed=3, jit=0.05).xf(t=(0, 0.85, 0.22)))
    # neck turning neel (blue-black) with the poison
    P.append(prism(0.14, 0.14, 0.3, mix(SKIN, NEEL, blue), n=7, seed=4).xf(t=(0, 1.26, -0.02)))
    # head, ears, earrings
    P.append(sphere(0.3, SKIN, lat=5, lon=10, seed=5, squash=(0.92, 1.08, 0.9)).xf(t=(0, 1.76, 0)))
    for sg in (-1, 1):
        P.append(sphere(0.07, SKIN_D, lat=3, lon=5, seed=6).xf(t=(sg * 0.28, 1.74, 0.02), s=(0.6, 1.2, 1)))
        P.append(sphere(0.045, '#e8b43c', lat=3, lon=5, seed=7, E=0.4).xf(t=(sg * 0.29, 1.6, 0.0)))
    # jata (hair) + bun + crescent moon
    P.append(sphere(0.34, HAIR, lat=4, lon=10, seed=8, squash=(1.0, 0.5, 1.0)).xf(t=(0, 2.0, 0.06)))
    P.append(sphere(0.2, HAIR, lat=4, lon=8, seed=9, squash=(1, 0.8, 1)).xf(t=(0, 2.22, 0.05)))
    P.append(sphere(0.12, HAIR, lat=3, lon=7, seed=10).xf(t=(0, 2.4, 0.05)))
    for k in range(6):
        a = math.radians(-70 + 28 * k)
        P.append(box(0.06, 0.045, 0.05, '#fff3c8', E=0.9).xf(rz=math.degrees(a)).xf(t=(0.2 + 0.085 * math.cos(a), 2.2 + 0.085 * math.sin(a), -0.2)))
    # face (crisp features on top)
    zf = -0.285
    for k in range(3):
        P.append(box(0.3, 0.02, 0.02, '#f6f2e6', E=0.2).xf(t=(0, 1.915 + 0.03 * k, zf + 0.03)))
    P.append(box(0.035, 0.06, 0.02, '#d02828', E=0.4).xf(t=(0, 1.86, zf + 0.01)))
    brows = {'calm': 0, 'drink': 4, 'pain': 16, 'fierce': -20, 'smile': 6}[mood]
    for sg in (-1, 1):
        P.append(box(0.15, 0.03, 0.02, HAIR).xf(rz=-sg * brows).xf(t=(sg * 0.115, 1.835 + (0.01 if mood == 'smile' else 0), zf)))
    op = (1 - blink) * (0.55 if mood == 'drink' else 1.0)
    for sg in (-1, 1):
        P += eye(sg * 0.115, 1.785, zf, mood, op, 0.02 if mood == 'fierce' else 0.0)
    P.append(box(0.04, 0.1, 0.04, SKIN_D).xf(t=(0, 1.66, zf - 0.01)))
    my = 1.6
    if mood == 'calm':
        for sg in (-1, 1):
            P.append(box(0.07, 0.02, 0.02, '#782828').xf(rz=sg * 10).xf(t=(sg * 0.03, my - 0.006, zf)))
    elif mood == 'smile':
        P.append(box(0.15, 0.05, 0.02, '#781e1e').xf(t=(0, my - 0.04, zf)))
        P.append(box(0.13, 0.018, 0.02, '#faf8f0').xf(t=(0, my - 0.012, zf - 0.008)))
        for sg in (-1, 1):
            P.append(box(0.06, 0.03, 0.02, '#d67896').xf(t=(sg * 0.17, 1.66, zf + 0.03)))
    elif mood == 'drink':
        P.append(box(0.05, 0.05, 0.02, '#5a1414').xf(t=(0, my - 0.03, zf)))
    elif mood == 'pain':
        P.append(box(0.17, 0.07, 0.02, '#641414').xf(t=(0, my - 0.05, zf)))
        for k in range(5):
            P.append(box(0.012, 0.06, 0.02, '#faf8f0').xf(t=(-0.06 + 0.03 * k, my - 0.045, zf - 0.008)))
        for sg in (-1, 1):
            P.append(sphere(0.025, '#bee6fa', lat=3, lon=5, E=0.4).xf(t=(sg * 0.25, 1.86, -0.18), s=(1, 1.5, 1)))
    else:   # fierce
        for sg in (-1, 1):
            P.append(box(0.07, 0.022, 0.02, '#6e1e1e').xf(rz=-sg * 14).xf(t=(sg * 0.03, my, zf)))
    # snake around the neck, rudraksha mala
    for k in range(9):
        a = math.pi * (0.05 + 0.9 * k / 8)
        P.append(sphere(0.06, '#2e7d48', lat=3, lon=6, seed=20 + k).xf(t=(-0.3 * math.cos(a), 1.3 - 0.02 * math.sin(a), -0.28 * math.sin(a))))
    P.append(sphere(0.07, '#2e7d48', lat=3, lon=6, seed=30).xf(t=(0.36, 1.4, -0.2), s=(1.3, 1, 1)))
    P.append(box(0.025, 0.025, 0.02, '#fadc5a', E=0.6).xf(t=(0.38, 1.43, -0.28)))
    for k in range(13):
        a = math.pi * k / 12
        P.append(sphere(0.03, '#78401e', lat=3, lon=5, seed=40 + k).xf(t=(-0.22 * math.cos(a), 1.2 - 0.28 * math.sin(a), -0.3)))
    # arms (shoulder -> hand)
    for sg in (-1, 1):
        sh = (sg * 0.44, 1.15, -0.02)
        if bowl:
            hd = (sg * 0.17, 1.4, -0.6)
        elif arm and sg == 1:
            hd = (0.85, 2.25, -0.12)
        else:
            hd = (sg * 0.5, 0.5, -0.3)
        P.append(limb(sh, hd, 0.09, 0.075, SKIN, seed=50 + sg))
        P.append(sphere(0.085, SKIN_D, lat=3, lon=6, seed=51).xf(t=hd))
    if bowl:
        P.append(prism(0.2, 0.13, 0.13, '#84542c', n=8, seed=60).xf(t=(0, 1.44, -0.62)))
        P.append(prism(0.19, 0.19, 0.01, '#50c85a', n=8, seed=61, E=0.6).xf(t=(0, 1.57, -0.62)))
    return merge(P)


def trishul_mesh():
    """golden trishul with a damru, standing along +y (base at 0, tip ~3.2)"""
    g = '#f0b83a'
    P = [prism(0.065, 0.065, 2.6, '#c98a2a', n=6, seed=70, E=0.1)]
    P.append(prism(0.1, 0.06, 0.6, g, n=6, seed=71, E=0.25).xf(t=(0, 2.6, 0)))
    for sg in (-1, 1):
        P.append(box(0.1, 0.45, 0.1, g, E=0.25).xf(t=(sg * 0.26, 2.75, 0)))
        P.append(prism(0.075, 0.0, 0.22, g, n=4, E=0.25).xf(t=(sg * 0.26, 3.2, 0)))
    P.append(box(0.62, 0.11, 0.11, g, E=0.25).xf(t=(0, 2.72, 0)))
    P.append(prism(0.09, 0.0, 0.34, g, n=4, E=0.25).xf(t=(0, 3.2, 0)))
    P.append(prism(0.18, 0.05, 0.15, '#b3261e', n=8, seed=72).xf(t=(0, 2.15, 0)))
    P.append(prism(0.05, 0.18, 0.15, '#b3261e', n=8, seed=73).xf(t=(0, 2.3, 0)))
    return merge(P)


def person(cloth, cloth2, skin='#c98a5a', walk=0.0, arm_l=0.0, arm_r=0.0, hair='#2a1418', seed=0, turban=None, eyes=True):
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
    parts.append(sphere(0.14, skin, lat=4, lon=7, seed=seed + 5).xf(t=(0, 1.66, 0)))
    if turban:
        parts.append(sphere(0.16, turban, lat=3, lon=7, seed=seed + 6, squash=(1, 0.7, 1)).xf(t=(0, 1.76, -0.01)))
    else:
        parts.append(sphere(0.15, hair, lat=3, lon=7, seed=seed + 6, squash=(1, 0.62, 1)).xf(t=(0, 1.73, -0.03)))
    if eyes:
        for x in (-0.05, 0.05):
            parts.append(box(0.035, 0.04, 0.02, '#1a0a0a').xf(t=(x, 1.66, 0.13)))
    return merge(parts)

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


# ---------------------------------------------------------------- Krishna (flute pose)
KBLUE = (58, 100, 196)
KBLUE_D = (40, 74, 160)
PITA = (246, 192, 40)
GOLD = (240, 184, 58)


def krishna_mesh(hi=True, blink=0.0, smile=1.0, look=0.0):
    """Krishna playing the flute, waist up, facing -z, face centre ~(0, 1.76, -0.27).
    hi=True builds rounded (many-sided) parts for raster3d's smooth/toon/painterly styles;
    hi=False keeps the faceted low-poly look for poly3d."""
    la, lo, ns, va = (14, 24, 20, 0.015) if hi else (5, 9, 7, 0.07)

    def S(r, c, t, sq=(1, 1, 1), E=0.0, seed=0, q=1.0):
        return sphere(r, c, lat=max(3, int(la * q)), lon=max(5, int(lo * q)), seed=seed, vary=va, E=E, squash=sq).xf(t=t)

    def Pr(r0, r1, h, c, t, sq=(1, 1, 1), E=0.0, seed=0, q=1.0):
        return prism(r0, r1, h, c, n=max(5, int(ns * q)), seed=seed, vary=va, E=E).xf(t=t, s=sq)

    def L(p0, p1, r0, r1, c, q=1.0):
        m = limb(p0, p1, r0, r1, c, n=max(5, int(ns * q * 0.7)))
        return P3.Mesh(m.V, m.F, np.tile(col3(c), (len(m.F), 1)), m.E)

    P = []
    # pitambar (yellow dhoti), red-gold waist sash, blue torso, yellow scarf
    P.append(Pr(0.5, 0.31, 1.0, PITA, (0, -0.4, 0), (1, 1, 0.7), q=1.2))
    P.append(Pr(0.335, 0.325, 0.1, (200, 40, 50), (0, 0.55, 0), (1, 1, 0.7), E=0.05))
    for x in (-0.12, 0.0, 0.12):                                                     # pleats
        P.append(box(0.05, 0.95, 0.03, (236, 170, 30), vary=0).xf(t=(x * 1.3, -0.38, -0.33 + abs(x) * 0.2)))
    P.append(Pr(0.3, 0.42, 0.72, KBLUE, (0, 0.6, 0), (1, 1, 0.6), seed=1))
    P.append(S(0.42, KBLUE, (0, 1.28, 0), (1, 0.32, 0.6), seed=2))
    P.append(S(0.37, KBLUE, (0, 1.02, 0.0), (1.08, 0.95, 0.6), seed=4))               # rounded chest
    for sg in (-1, 1):
        P.append(S(0.13, KBLUE, (sg * 0.4, 1.27, 0), seed=3))
    # neck, necklaces, vaijayanti mala
    P.append(Pr(0.12, 0.12, 0.25, KBLUE_D, (0, 1.3, 0)))
    for k in range(15):
        a = math.radians(200 + k * 140 / 14)
        P.append(S(0.03, GOLD, (0.2 * math.cos(a), 1.33 - 0.06 * math.sin(math.radians(k * 180 / 14)), 0.2 * math.sin(a) * 0.75 - 0.02), E=0.3, q=0.5))
    P.append(S(0.05, (220, 30, 60), (0, 1.24, -0.19), (1, 1.2, 0.6), E=0.3, q=0.6))
    flw = [(235, 50, 60), (250, 245, 235), (250, 190, 30), (235, 50, 60), (60, 160, 70)]
    for k in range(26):
        u = k / 25
        a = math.pi * u
        x = -0.27 * math.cos(a)
        y = 1.25 - 0.78 * math.sin(a)
        P.append(S(0.042, flw[k % 5], (x, y, -0.25 + 0.03 * math.sin(a)), q=0.6, seed=k))
    # head, ears, earrings
    P.append(S(0.3, KBLUE, (0, 1.76, 0), (0.9, 1.06, 0.9), seed=5))
    P.append(S(0.15, KBLUE, (0, 1.63, -0.12), (1.05, 0.8, 0.9), seed=6))           # cheeks / chin
    for sg in (-1, 1):
        P.append(S(0.06, KBLUE_D, (sg * 0.27, 1.74, 0.02), (0.6, 1.2, 1), q=0.6))
        P.append(S(0.05, GOLD, (sg * 0.29, 1.58, -0.01), (0.7, 1.3, 0.7), E=0.35, q=0.6))
        P.append(S(0.022, (40, 170, 120), (sg * 0.29, 1.52, -0.02), E=0.3, q=0.4))
    # hair: cap + curls down to the shoulders
    P.append(S(0.32, HAIR, (0, 1.84, 0.06), (0.95, 0.85, 0.95), seed=7))
    for k, (x, y, z) in enumerate([(-0.27, 1.6, 0.1), (0.27, 1.6, 0.1), (-0.3, 1.42, 0.12), (0.3, 1.42, 0.12),
                                   (-0.2, 1.5, 0.22), (0.2, 1.5, 0.22), (0, 1.55, 0.26), (-0.32, 1.28, 0.08), (0.32, 1.28, 0.08)]):
        P.append(S(0.11, HAIR, (x, y, z), seed=10 + k, q=0.7))
    P.append(S(0.29, HAIR, (0, 1.9, -0.02), (1.0, 0.42, 0.88), q=0.8))           # fringe under the crown
    # mukut (crown): band, petal points, gems, small top
    P.append(Pr(0.285, 0.3, 0.13, GOLD, (0, 1.96, 0.02), (1, 1, 0.92), E=0.25, seed=8))
    for k in range(9):
        a = math.radians(-90 + (k - 4) * 26)
        p = (0.27 * math.cos(a), 2.08, 0.02 + 0.25 * math.sin(a))
        P.append(S(0.07, GOLD, p, (0.8, 1.5, 0.35), E=0.25, q=0.6).xf(ry=0))
    P.append(S(0.2, GOLD, (0, 2.1, 0.04), (1, 0.55, 0.9), E=0.22, q=0.8))
    P.append(S(0.05, GOLD, (0, 2.22, 0.04), (1, 1.4, 1), E=0.3, q=0.6))
    for x, c in ((-0.15, (40, 170, 120)), (0, (220, 30, 60)), (0.15, (40, 170, 120))):
        P.append(S(0.035, c, (x, 2.02, -0.265), (1, 1.2, 0.6), E=0.35, q=0.6))
    P.append(S(0.03, (220, 30, 60), (0, 2.14, -0.27), E=0.35, q=0.5))
    fe = []                                                                          # peacock feather
    fe.append(L((0, 0, 0), (0, 0.5, 0), 0.012, 0.008, (210, 200, 160), q=0.4))
    for k in range(11):                                                              # soft green fringe
        a = math.radians(-75 + k * 15)
        fe.append(S(0.06, (36 + k * 3, 130, 70), (0.13 * math.sin(a), 0.5 + 0.2 * math.cos(a) - 0.05, 0.006), (0.7, 1.9, 0.12), q=0.6).xf(t=(0, 0, 0)))
    fe.append(S(0.16, (24, 140, 84), (0, 0.5, 0), (0.66, 1.05, 0.1)))
    fe.append(S(0.115, (232, 182, 40), (0, 0.52, -0.012), (0.62, 0.92, 0.1), E=0.15))
    fe.append(S(0.088, (26, 176, 196), (0, 0.525, -0.022), (0.62, 0.9, 0.1)))
    fe.append(S(0.056, (22, 34, 130), (0, 0.53, -0.032), (0.62, 0.9, 0.1)))
    P.append(merge(fe).xf(rz=-22).xf(t=(0.12, 2.05, 0.02)))
    # face: almond eyes, brows, nose, smile, U tilak
    op = 1 - blink
    for sg in (-1, 1):
        ex, ey, ez = sg * 0.1, 1.79, -0.245
        if op > 0.2:
            P.append(S(0.062, (250, 248, 240), (ex, ey, ez), (1.35, 0.62 * op, 0.32), E=0.12))
            P.append(S(0.04, (46, 28, 22), (ex + look, ey - 0.006, ez - 0.016), (1, 1.0 * min(1, op * 1.2), 0.3)))
            P.append(S(0.022, (10, 6, 6), (ex + look, ey - 0.006, ez - 0.022), (1, 1.0 * min(1, op * 1.2), 0.3), q=0.6))
            P.append(S(0.011, (255, 255, 255), (ex + look + 0.012, ey + 0.01, ez - 0.03), E=0.8, q=0.4))
        P.append(box(0.17, 0.011, 0.02, (20, 12, 16), vary=0).xf(t=(ex, ey + 0.036 * op, ez - 0.018)))
        P.append(box(0.06, 0.012, 0.02, (20, 12, 16), vary=0).xf(rz=sg * 24).xf(t=(ex + sg * 0.09, ey + 0.04 * op, ez - 0.006)))
        for u0, u1 in ((-0.07, 0.0), (0.0, 0.07)):                                     # arched brow
            a0 = (ex + sg * u0, 1.885 + 0.014 * (1 - (u0 / 0.07) ** 2), -0.262)
            a1 = (ex + sg * u1, 1.885 + 0.014 * (1 - (u1 / 0.07) ** 2), -0.262)
            P.append(L(a0, a1, 0.007, 0.005, HAIR, q=0.4))
    P.append(S(0.035, KBLUE_D, (0, 1.72, -0.285), (0.8, 1.1, 0.9), q=0.6))
    P.append(S(0.04, (196, 54, 82), (0, 1.645, -0.268), (1.35, 0.42, 0.45), q=0.7))
    for sg in (-1, 1):                                                               # smile corners
        P.append(S(0.016, (150, 40, 70), (sg * 0.055, 1.652 + 0.01 * smile, -0.262), (1.4, 0.7, 0.6), q=0.4))
    for sg in (-1, 1):
        P.append(box(0.016, 0.1, 0.01, (255, 250, 240), vary=0, E=0.2).xf(rz=sg * 12).xf(t=(sg * 0.022, 1.86, -0.275)))
    P.append(box(0.016, 0.07, 0.01, (220, 30, 50), vary=0, E=0.2).xf(t=(0, 1.88, -0.278)))
    # arms raised to the flute (his right = -x), bangles and armlets
    for sh, el, hd in (((-0.42, 1.24, 0.0), (-0.66, 1.0, -0.26), (-0.62, 1.55, -0.46)),
                       ((0.42, 1.24, 0.0), (0.3, 0.98, -0.46), (-0.2, 1.57, -0.44))):
        P.append(L(sh, el, 0.11, 0.085, KBLUE))
        P.append(L(el, hd, 0.085, 0.06, KBLUE))
        P.append(S(0.085, KBLUE, el, q=0.6))
        for p0, p1, u, r in ((sh, el, 0.35, 0.108), (el, hd, 0.8, 0.074), (el, hd, 0.7, 0.078)):
            a_ = np.array(p0) + (np.array(p1) - np.array(p0)) * u
            dv = (np.array(p1) - np.array(p0)) * 0.03
            P.append(L(tuple(a_ - dv), tuple(a_ + dv), r, r, GOLD).glow(0.3))
        P.append(S(0.072, KBLUE, hd, (1, 0.85, 1.1), q=0.7))
        fd = np.array((-1.0, -0.08, -0.11)) / 1.01                                  # fingers along the flute
        for j in range(4):
            fp = np.array((hd[0], 1.62 - 0.08 * (0.02 - hd[0]) / 1.0, -0.33 - 0.11 * (0.02 - hd[0]))) + fd * (j - 1.5) * 0.045
            P.append(S(0.027, KBLUE, tuple(fp + np.array((0, 0.022, -0.012))), (1, 1.25, 1), q=0.5))
    # flute: bamboo with red bands and a tassel
    f0, f1 = np.array((0.02, 1.62, -0.33)), np.array((-0.98, 1.54, -0.44))
    P.append(L(tuple(f0), tuple(f1), 0.026, 0.026, (196, 146, 70), q=0.6))
    for u in (0.03, 0.42, 0.57, 0.97):
        p = f0 + (f1 - f0) * u
        P.append(L(tuple(p - (f1 - f0) * 0.015), tuple(p + (f1 - f0) * 0.015), 0.031, 0.031, (210, 30, 40), q=0.6))
    for k in range(5):
        P.append(L(tuple(f1), (-1.0 + 0.02 * k, 1.3 - 0.02 * k, -0.44), 0.012, 0.006, (220, 30, 50), q=0.3))
        P.append(S(0.02, GOLD, (-1.0 + 0.02 * k, 1.3 - 0.02 * k, -0.44), E=0.3, q=0.3))
    return merge(P)


# ---------------------------------------------------------------- Radha / gopi (dancing)
def gopi_mesh(lehenga=(200, 30, 60), choli=(250, 150, 30), dupatta=(255, 120, 170), skin=(226, 160, 118),
              crown=False, dance=0.0, blink=0.0, hi=True):
    """a gopi (or Radha with crown=True), feet at y=0, facing -z, head centre ~(0, 1.95, 0). dance: phase (radians)."""
    la, lo, ns, va = (12, 20, 18, 0.015) if hi else (5, 8, 7, 0.07)
    skin_d = tuple(c * 0.82 for c in skin)

    def S(r, c, t, sq=(1, 1, 1), E=0.0, q=1.0):
        return sphere(r, c, lat=max(3, int(la * q)), lon=max(5, int(lo * q)), vary=va, E=E, squash=sq).xf(t=t)

    def L(p0, p1, r0, r1, c, q=1.0):
        m = limb(p0, p1, r0, r1, c, n=max(5, int(ns * q * 0.7)))
        return P3.Mesh(m.V, m.F, np.tile(col3(c), (len(m.F), 1)), m.E)

    sw = math.sin(dance)
    P = []
    P.append(prism(0.62 + 0.05 * sw, 0.3, 1.05, lehenga, n=ns, vary=va, rings=3).xf(t=(0, 0, 0), ry=dance * 20))
    P.append(prism(0.64 + 0.05 * sw, 0.6, 0.1, GOLD, n=ns, vary=va, E=0.2).xf(t=(0, 0.02, 0)))
    P.append(prism(0.31, 0.3, 0.08, GOLD, n=ns, vary=va, E=0.2).xf(t=(0, 1.02, 0), s=(1, 1, 0.7)))
    P.append(prism(0.28, 0.33, 0.55, choli, n=ns, vary=va).xf(t=(0, 1.07, 0), s=(1, 1, 0.66)))
    P.append(S(0.33, choli, (0, 1.6, 0), (1, 0.36, 0.64)))
    P.append(prism(0.1, 0.1, 0.22, skin_d, n=ns, vary=va).xf(t=(0, 1.62, 0)))
    for k in range(11):                                                              # necklace
        a = math.radians(205 + k * 13)
        P.append(S(0.024, GOLD, (0.17 * math.cos(a), 1.66 - 0.05 * math.sin(math.radians(k * 18)), 0.17 * math.sin(a) * 0.75 - 0.02), E=0.3, q=0.4))
    hy = 1.95
    P.append(S(0.26, skin, (0, hy, 0), (0.9, 1.06, 0.92)))
    P.append(S(0.27, HAIR, (0, hy + 0.05, 0.05), (0.95, 0.9, 0.95)))
    P.append(S(0.12, HAIR, (0, hy + 0.02, 0.27)))                                     # bun
    P.append(L((0, hy - 0.1, 0.25), (0.05 * sw, 1.1, 0.3), 0.07, 0.03, HAIR, q=0.6))  # braid
    P.append(S(0.29, dupatta, (0, hy + 0.08, 0.17), (0.98, 0.9, 0.8)))                # dupatta over the back of the head
    P.append(L((0.2, hy - 0.05, 0.15), (0.38, 1.0, 0.25), 0.1, 0.16, dupatta, q=0.8))
    for sg in (-1, 1):
        P.append(S(0.035, GOLD, (sg * 0.24, hy - 0.15, -0.02), (0.8, 1.4, 0.8), E=0.35, q=0.5))
    op = 1 - blink
    for sg in (-1, 1):
        ex, ey, ez = sg * 0.085, hy + 0.02, -0.215
        if op > 0.2:
            P.append(S(0.05, (250, 248, 240), (ex, ey, ez), (1.35, 0.62 * op, 0.32), E=0.12, q=0.7))
            P.append(S(0.032, (46, 28, 22), (ex, ey - 0.005, ez - 0.014), (1, min(1, op * 1.2), 0.3), q=0.6))
            P.append(S(0.009, (255, 255, 255), (ex + 0.01, ey + 0.008, ez - 0.026), E=0.8, q=0.4))
        P.append(box(0.14, 0.012, 0.02, (20, 12, 16), vary=0).xf(t=(ex, ey + 0.03 * op, ez - 0.016)))
        P.append(box(0.05, 0.01, 0.02, (20, 12, 16), vary=0).xf(rz=sg * 24).xf(t=(ex + sg * 0.075, ey + 0.036 * op, ez - 0.006)))
        P.append(L((ex - sg * 0.06, ey + 0.075, -0.225), (ex + sg * 0.06, ey + 0.08, -0.215), 0.006, 0.004, HAIR, q=0.4))
    P.append(S(0.028, skin_d, (0, hy - 0.05, -0.245), (0.8, 1.1, 0.9), q=0.5))
    P.append(S(0.034, (200, 40, 70), (0, hy - 0.125, -0.228), (1.35, 0.45, 0.45), q=0.6))
    P.append(S(0.016, (220, 20, 40), (0, hy + 0.12, -0.24), E=0.4, q=0.4))             # bindi
    if crown:
        P.append(prism(0.2, 0.22, 0.1, GOLD, n=ns, vary=va, E=0.25).xf(t=(0, hy + 0.2, 0.0)))
        for k in range(5):
            a = math.radians(-90 + (k - 2) * 30)
            P.append(S(0.05, GOLD, (0.2 * math.cos(a), hy + 0.32, 0.2 * math.sin(a)), (0.8, 1.5, 0.4), E=0.25, q=0.5))
        P.append(S(0.025, (220, 30, 60), (0, hy + 0.25, -0.2), E=0.35, q=0.4))
    # dancing arms: one up in a mudra, one out to the side, swapping with the phase
    for sg in (-1, 1):
        u = 0.5 + 0.5 * math.sin(dance + (0 if sg > 0 else math.pi))
        sh = (sg * 0.36, 1.58, 0)
        el = (sg * (0.62 - 0.1 * u), 1.4 + 0.45 * u, -0.1)
        hd = (sg * (0.72 - 0.38 * u), 1.35 + 0.95 * u, -0.18)
        P.append(L(sh, el, 0.08, 0.065, skin))
        P.append(L(el, hd, 0.065, 0.05, skin))
        P.append(S(0.065, skin, el, q=0.5))
        P.append(S(0.06, skin, hd, (0.8, 1.2, 0.6), q=0.6))
        a_ = np.array(el) + (np.array(hd) - np.array(el)) * 0.8
        dv = (np.array(hd) - np.array(el)) * 0.04
        P.append(L(tuple(a_ - dv), tuple(a_ + dv), 0.062, 0.062, (220, 30, 60)).glow(0.2))
    return merge(P)

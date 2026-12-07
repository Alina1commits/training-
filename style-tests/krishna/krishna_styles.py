"""Krishna in Nidhivan, one frame in four 3D styles (free: numpy + Pillow).
    python3 krishna_styles.py [scale]      -> lowpoly.png smooth.png toon.png painterly.png compare.png
"""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, '../../look')
import look
import models3d as M
import poly3d as P3
import raster3d as R
from poly3d import Camera, col3, grid, merge, prism, sphere

SC = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
W, H = int(1080 * SC), int(1920 * SC)


def sky_smooth():
    y = np.linspace(0, 1, H)[:, None, None]
    stops = [(0, (22, 70, 120)), (0.38, (34, 140, 160)), (0.62, (200, 70, 120)), (0.8, (246, 140, 60)), (1, (250, 190, 90))]
    out = np.zeros((H, 1, 3), np.float32)
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        k = np.clip((y - a) / (b - a), 0, 1)
        m = (y >= a) & (y <= b)
        out = np.where(m, np.asarray(ca) + (np.asarray(cb) - np.asarray(ca)) * k, out)
    img = np.repeat(out, W, 1)
    # moon glow
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot(xx - W * 0.78, yy - H * 0.16) / W
    img += (np.exp(-(d / 0.12) ** 2) * 90)[..., None] * np.float32([1, 0.95, 0.8])
    return Image.fromarray(np.uint8(np.clip(img, 0, 255)))


def tree(x, z, h, seed, hi):
    """twisted, low Nidhivan tree: bent trunk + branches + dark green canopy blobs"""
    rng = np.random.default_rng(seed)
    n = 14 if hi else 6
    P = []
    pts = [np.array((x, -0.5, z))]
    for k in range(4):
        pts.append(pts[-1] + np.array((rng.uniform(-0.35, 0.35), h / 4, rng.uniform(-0.2, 0.2))))
    for k in range(4):
        r0, r1 = 0.16 - k * 0.03, 0.13 - k * 0.03
        m = M.limb(tuple(pts[k]), tuple(pts[k + 1]), r0, r1, (92, 50, 40), n=n, seed=seed + k)
        P.append(m)
        P.append(sphere(r1, (110, 64, 44), lat=6 if hi else 3, lon=n, vary=0.02).xf(t=tuple(pts[k + 1])))
    for k in range(9):
        c = pts[-1] + np.array((rng.uniform(-0.9, 0.9), rng.uniform(-0.4, 0.35), rng.uniform(-0.5, 0.5)))
        col = (30 + rng.integers(0, 30), 110 + rng.integers(0, 40), 60 + rng.integers(0, 30))
        P.append(sphere(rng.uniform(0.35, 0.55), col, lat=10 if hi else 4, lon=16 if hi else 7, seed=seed + k, vary=0.02 if hi else 0.08,
                        squash=(1.2, 0.75, 1)).xf(t=tuple(c)))
    return merge(P)


def scene(hi):
    S = []
    S.append(grid(-8, 8, -4, 14, 24, 24, lambda X, Z: 0.08 * np.sin(X * 1.3) * np.cos(Z * 0.9) - 0.45,
                  lambda cx, cy, cz, ny: np.stack([70 + 10 * np.sin(cx * 2), 96 + 12 * np.cos(cz), 60 + 0 * cx], 1), jit=0.2 if not hi else 0.05))
    for x, z, h, s in ((-2.9, 3.6, 2.5, 1), (2.7, 4.2, 2.7, 2), (-0.9, 7.0, 2.4, 3), (1.6, 8.0, 2.5, 4), (-4.2, 7.5, 2.7, 5), (4.4, 7.4, 2.5, 6)):
        S.append(tree(x, z, h, s, hi))
    S.append(sphere(0.6, (255, 244, 210), lat=12 if hi else 4, lon=18 if hi else 7, E=1.4).xf(t=(4.2, 7.2, 16)))
    # diyas on the ground
    for x, z in ((-0.9, -0.9), (0.95, -0.7), (-1.6, 0.4), (1.7, 0.6)):
        S.append(prism(0.1, 0.06, 0.06, (190, 90, 40), n=12 if hi else 6).xf(t=(x, -0.42, z)))
        S.append(sphere(0.035, (255, 210, 120), lat=6, lon=8, E=2.0, squash=(1, 1.8, 1)).xf(t=(x, -0.31, z)))
    k = M.krishna_mesh(hi=hi, blink=0.08).xf(t=(0, 0.0, 0), ry=-8)
    return S + [k]


DIYAS = [((-0.9, -0.2, -0.9), (0.55, 0.32, 0.1), 1.2), ((0.95, -0.2, -0.7), (0.55, 0.32, 0.1), 1.2),
         ((-0.4, 2.2, -1.2), (0.25, 0.2, 0.3), 2.5)]
cam = Camera((0.3, 1.9, -3.5), (-0.12, 1.42, 0.6), fov=42, size=(W, H))
FOG = ((150, 90, 130), 5, 18, 0.45)


def label(img, txt):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(64 * SC))
    w = d.textlength(txt, font=f)
    d.rounded_rectangle((W / 2 - w / 2 - 30 * SC, H - 170 * SC, W / 2 + w / 2 + 30 * SC, H - 70 * SC), 20 * SC, fill=(20, 10, 20))
    d.text((W / 2 - w / 2, H - 160 * SC), txt, font=f, fill=(255, 214, 120))
    return img


def halo(img, mesh):
    m = P3.mask(mesh, cam)
    return P3.glow_behind(img.resize((1080, 1920)), m.resize((1080, 1920)), (255, 200, 90), spread=20, blur=26, strength=0.9).resize((W, H))


def run(style):
    hi = style != 'lowpoly'
    S = scene(hi)
    if style == 'lowpoly':
        bg = P3.sky((22, 70, 120), (200, 70, 120), (250, 190, 90), facets=int(130 * SC)).resize((W, H))
        img = P3.render(S, cam, bg=bg, points=DIYAS, fog=FOG, **R.KEY)
    else:
        img = R.shade(S, cam, style, bg=sky_smooth(), points=DIYAS, fog=FOG, seed=3)
    return img


if __name__ == '__main__':
    names = sys.argv[2:] or ['lowpoly', 'smooth', 'toon', 'painterly']
    for st in names:
        img = run(st)
        img = img.resize((1080, 1920), Image.LANCZOS)
        img = look.finish(img, 1.3, kinds=('sparks',), seed=4)
        img.save(f'{st}.png')
        print(st, 'done', flush=True)

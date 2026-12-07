"""Low-poly look for characters (free, PIL + numpy only).

lowpoly(img, cell=24, seed=0, shade=0.10) -> RGBA: the sprite re-drawn as flat-shaded triangles on a jittered grid.
Draw facial features (eyes, brows, mouth) on top afterwards so expressions stay crisp.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def lowpoly(img, cell=24, seed=0, shade=0.10, light=(-0.6, -0.8)):
    a = np.asarray(img.convert('RGBA'), np.float32)
    h, w = a.shape[:2]
    r = np.random.default_rng(seed)
    nx, ny = w // cell + 2, h // cell + 2
    gx = np.arange(nx)[None, :] * cell + r.uniform(-0.38, 0.38, (ny, nx)) * cell
    gy = np.arange(ny)[:, None] * cell + r.uniform(-0.38, 0.38, (ny, nx)) * cell
    gx[:, 0], gx[:, -1], gy[0, :], gy[-1, :] = 0, (nx - 1) * cell, 0, (ny - 1) * cell
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    wts = np.array([[0.6, 0.2, 0.2], [0.2, 0.6, 0.2], [0.2, 0.2, 0.6], [1 / 3, 1 / 3, 1 / 3]])
    lx, ly = light
    for j in range(ny - 1):
        for i in range(nx - 1):
            p00 = (gx[j, i], gy[j, i]); p10 = (gx[j, i + 1], gy[j, i + 1])
            p01 = (gx[j + 1, i], gy[j + 1, i]); p11 = (gx[j + 1, i + 1], gy[j + 1, i + 1])
            tris = ((p00, p10, p11), (p00, p11, p01)) if (i + j) % 2 else ((p00, p10, p01), (p10, p11, p01))
            for tri in tris:
                pts = np.array(tri)
                sp = wts @ pts
                xs = np.clip(sp[:, 0].astype(int), 0, w - 1)
                ys = np.clip(sp[:, 1].astype(int), 0, h - 1)
                px = a[ys, xs]
                if px[3, 3] < 128:      # centroid outside the sprite: leave transparent (faceted silhouette)
                    continue
                m = px[:, 3] > 64
                col = px[m, :3].mean(0)
                # facet shading: fake normal from the triangle's shape + a little randomness
                e1, e2 = pts[1] - pts[0], pts[2] - pts[0]
                nrm = np.array([e1[1] - e2[1], e2[0] - e1[0]])
                nrm = nrm / (np.linalg.norm(nrm) + 1e-6)
                k = 1 + shade * (nrm[0] * lx + nrm[1] * ly) * 0.6 + r.uniform(-shade, shade) * 0.6
                col = np.clip(col * k, 0, 255)
                d.polygon([tuple(p) for p in tri], fill=tuple(int(c) for c in col) + (255,))
    return out


def rim_light(img, color=(255, 196, 80), spread=14, blur=16, strength=1.0):
    """Golden rim/aura behind a sprite: returns sprite composited over its glowing, dilated silhouette."""
    al = img.getchannel('A')
    grown = al.filter(ImageFilter.MaxFilter(spread | 1)).filter(ImageFilter.GaussianBlur(blur))
    glow = Image.new('RGBA', img.size, color + (0,))
    glow.putalpha(grown.point(lambda v: int(min(255, v * strength))))
    out = Image.new('RGBA', img.size, (0, 0, 0, 0))
    out.alpha_composite(glow)
    out.alpha_composite(img)
    return out

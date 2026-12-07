"""Styled 3D renderer (free: numpy + Pillow only), a step up from poly3d's flat low-poly look.

Triangles are drawn as face-ids with PIL (painter's order), then every pixel gets barycentric
interpolated smooth normals, colours and depth, so the same meshes can be shaded as:

    'smooth'    soft 3D-cartoon: wrap light, specular, golden rim, contact shadow (fake AO)
    'toon'      cel-shaded: 3 light bands, hard highlight, ink outlines
    'painterly' storybook painting: the smooth render re-painted with brush strokes + paper grain

    img = shade(meshes, cam, 'toon', bg=sky_img, points=[((0, 1, -1), (1, .7, .3), 2)])

Meshes must have outward winding (poly3d primitives do). Hi-res primitives (more sphere lat/lon,
prism sides) look best; low-res ones still work.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from poly3d import col3, merge

KEY = dict(light=(-0.5, 0.65, -0.75), light_col=(1.0, 0.86, 0.66), ambient=(0.34, 0.33, 0.48))


def _norm(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


def _box(a, r, ax):
    if r < 1:
        return a
    c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(a.ndim)], mode='edge'), axis=ax, dtype=np.float64)
    n = a.shape[ax]
    hi = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=ax)
    lo = np.take(c, np.arange(0, n), axis=ax)
    return ((hi - lo) / (2 * r + 1)).astype(np.float32)


def _blur(a, r):
    """approximate gaussian blur of a float array (3 box passes)"""
    a = np.asarray(a, np.float32)
    k = max(0, int(round(r * 0.58)))
    for _ in range(3):
        a = _box(_box(a, k, 0), k, 1)
    return a


def zbuffer(X, Y, Z, on, W_, H_, chunk=6_000_000):
    """true per-pixel depth test; returns the face id per pixel (-1 = empty)"""
    zb = np.full(W_ * H_, np.inf, np.float32)
    ib = np.full(W_ * H_, -1, np.int32)
    idx = np.nonzero(on)[0]
    bx0 = np.clip(np.floor(X[idx].min(1)), 0, W_ - 1).astype(np.int64)
    bx1 = np.clip(np.ceil(X[idx].max(1)), 0, W_ - 1).astype(np.int64)
    by0 = np.clip(np.floor(Y[idx].min(1)), 0, H_ - 1).astype(np.int64)
    by1 = np.clip(np.ceil(Y[idx].max(1)), 0, H_ - 1).astype(np.int64)
    bw, bh = bx1 - bx0 + 1, by1 - by0 + 1
    cnt = bw * bh
    st = 0
    while st < len(idx):
        cs = np.cumsum(cnt[st:])
        en = st + max(1, int(np.searchsorted(cs, chunk)))
        sl = slice(st, en)
        n = cnt[sl]
        tot = int(n.sum())
        t = np.repeat(np.arange(st, en), n)
        k = np.arange(tot) - np.repeat(np.cumsum(n) - n, n)
        px = bx0[t] + k % bw[t]
        py = by0[t] + k // bw[t]
        f = idx[t]
        cx, cy = px + 0.5, py + 0.5
        x0, y0, x1, y1, x2, y2 = X[f, 0], Y[f, 0], X[f, 1], Y[f, 1], X[f, 2], Y[f, 2]
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        den = np.where(np.abs(den) < 1e-12, 1e-12, den)
        b0 = ((y1 - y2) * (cx - x2) + (x2 - x1) * (cy - y2)) / den
        b1 = ((y2 - y0) * (cx - x2) + (x0 - x2) * (cy - y2)) / den
        b2 = 1 - b0 - b1
        ins = (b0 >= -1e-4) & (b1 >= -1e-4) & (b2 >= -1e-4)
        d = 1 / (b0 / Z[f, 0] + b1 / Z[f, 1] + b2 / Z[f, 2])
        p = (py * W_ + px)[ins]
        d, f = d[ins].astype(np.float32), f[ins]
        ok = d < zb[p]
        p, d, f = p[ok], d[ok], f[ok]
        o = np.argsort(-d, kind='stable')      # far to near: the nearest write lands last
        p, d, f = p[o], d[o], f[o]
        zb[p] = d
        ib[p] = f
        st = en
    return ib.reshape(H_, W_)


def buffers(m, cam, ss=2, near=0.15):
    """rasterise: returns dict of per-pixel buffers (at ss scale)"""
    W_, H_ = cam.w * ss, cam.h * ss
    P = m.V[m.F]
    fn = _norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]))
    area = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
    # smooth vertex normals + vertex colours (area weighted); hard edge where a face bends > ~60 deg
    vn = np.zeros_like(m.V)
    vc = np.zeros_like(m.V)
    vw = np.zeros(len(m.V), np.float32)
    for k in range(3):
        np.add.at(vn, m.F[:, k], fn * area[:, None])
        np.add.at(vc, m.F[:, k], m.C * area[:, None])
        np.add.at(vw, m.F[:, k], area)
    vn = _norm(vn)
    vc = vc / (vw[:, None] + 1e-9)
    cn = vn[m.F]                                           # (F,3,3) corner normals
    hard = (cn * fn[:, None]).sum(-1) < 0.5
    cn[hard] = np.repeat(fn[:, None], 3, 1)[hard]
    cc = vc[m.F]
    sharp = (np.abs(cc - m.C[:, None]).max(-1) > 40)      # colour seams stay crisp
    cc[sharp] = np.repeat(m.C[:, None], 3, 1)[sharp]

    xc, yc, zc = cam.to_cam(m.V)
    zf = zc[m.F]
    keep = zf.min(1) > near
    sx = (cam.cx + cam.f * xc / np.maximum(zc, near)) * ss
    sy = (cam.cy - cam.f * yc / np.maximum(zc, near)) * ss
    X, Y = sx[m.F], sy[m.F]
    front = (fn * (cam.pos[None] - P.mean(1))).sum(1) > 0          # back-face culling (outward winding)
    on = keep & front & (X.max(1) > -5) & (X.min(1) < W_ + 5) & (Y.max(1) > -5) & (Y.min(1) < H_ + 5)
    ids = zbuffer(X, Y, zf, on, W_, H_)
    yy, xx = np.nonzero(ids >= 0)
    f = ids[yy, xx]
    px, py = xx + 0.5, yy + 0.5
    x0, y0, x1, y1, x2, y2 = X[f, 0], Y[f, 0], X[f, 1], Y[f, 1], X[f, 2], Y[f, 2]
    den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    den = np.where(np.abs(den) < 1e-9, 1e-9, den)
    b0 = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) / den
    b1 = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) / den
    b = np.clip(np.stack([b0, b1, 1 - b0 - b1], 1), 0, 1)
    iz = b / zf[f]                                         # perspective correct
    w = iz / iz.sum(1, keepdims=True)
    depth = 1 / iz.sum(1)
    n = _norm((cn[f] * w[..., None]).sum(1))
    col = (cc[f] * w[..., None]).sum(1)
    pos = (m.V[m.F[f]] * w[..., None]).sum(1)
    view = _norm(cam.pos[None] - pos)
    flip = (n * view).sum(1) < 0
    n[flip] *= -1
    out = dict(ids=ids, yy=yy, xx=xx, f=f, n=n, col=col, pos=pos, view=view, depth=depth, E=m.E[f], W=W_, H=H_)
    dimg = np.full((H_, W_), 1e4, np.float32)
    dimg[yy, xx] = depth
    out['dimg'] = dimg
    return out


def _light(B, light, light_col, ambient, points, wrap, bands=None):
    n, pos = B['n'], B['pos']
    L = _norm(np.asarray(light, np.float32))
    d = n @ L
    dif = np.clip((d + wrap) / (1 + wrap), 0, 1)
    if bands is not None:
        dif = np.select([dif > bands[1], dif > bands[0]], [1.0, 0.62], 0.25)
    sh = np.asarray(ambient, np.float32)[None] + dif[:, None] * np.asarray(light_col, np.float32)[None]
    for p, pc, rad in points:
        dv = np.asarray(p, np.float32)[None] - pos
        dist = np.linalg.norm(dv, axis=1) + 1e-6
        k = np.clip(((n * dv).sum(1) / dist + 0.3) / 1.3, 0, 1) / (1 + (dist / rad) ** 2)
        if bands is not None:
            k = np.where(k > 0.25, 0.9, np.where(k > 0.08, 0.4, 0.0))
        sh = sh + k[:, None] * np.asarray(pc, np.float32)[None]
    H_ = _norm(L[None] + B['view'])
    spec = np.clip((n * H_).sum(1), 0, 1)
    rim = 1 - np.clip((n * B['view']).sum(1), 0, 1)
    return sh, spec, rim


def _compose(B, rgb, bg, fog, ss):
    W_, H_ = B['W'], B['H']
    if fog is not None:
        fc, f0, f1, fmax = fog
        fk = np.clip((B['depth'] - f0) / (f1 - f0), 0, 1)[:, None] * fmax
        rgb = rgb * (1 - fk) + col3(fc)[None] * fk
    if isinstance(bg, Image.Image):
        canvas = np.asarray(bg.convert('RGB').resize((W_, H_), Image.BILINEAR), np.float32).copy()
    else:
        canvas = np.zeros((H_, W_, 3), np.float32) + np.asarray(bg or (20, 10, 20), np.float32)
    canvas[B['yy'], B['xx']] = rgb
    return canvas


def _ao(B, ss, radius=14, k=6.0):
    """screen-space contact shadow from the depth buffer"""
    d = B['dimg'].copy()
    far = d > 1e3
    d[far] = B['depth'].max() + 2 if len(B['depth']) else 10
    bl = _blur(d, radius * ss)
    occ = np.clip((d - bl) * k, 0, 1)
    occ[far] = 0
    return 1 - 0.55 * occ[B['yy'], B['xx']]


def _outlines(B, ss, width=2.2, dthr=0.035, nthr=0.55):
    """ink lines where depth jumps, normals bend, or materials meet"""
    W_, H_ = B['W'], B['H']
    d = B['dimg']
    N = np.zeros((H_, W_, 3), np.float32)
    N[B['yy'], B['xx']] = B['n']
    C = np.zeros((H_, W_, 3), np.float32)
    C[B['yy'], B['xx']] = B['col']
    edge = np.zeros((H_, W_), bool)
    for dy, dx in ((0, 1), (1, 0)):
        d2 = np.roll(d, (-dy, -dx), (0, 1))
        dm = np.minimum(d, d2)
        edge |= np.abs(d - d2) > dthr * dm + 0.02
        n2 = np.roll(N, (-dy, -dx), (0, 1))
        edge |= ((N * n2).sum(-1) < nthr) & (d < 1e3) & (d2 < 1e3)
        c2 = np.roll(C, (-dy, -dx), (0, 1))
        edge |= (np.abs(C - c2).sum(-1) > 150) & (d < 1e3) & (d2 < 1e3)
    im = Image.fromarray(np.uint8(edge) * 255, 'L')
    r = int(round(width * ss / 2)) * 2 + 1
    im = im.filter(ImageFilter.MaxFilter(r)).filter(ImageFilter.GaussianBlur(0.6 * ss))
    return np.asarray(im, np.float32) / 255


def shade(meshes, cam, style='smooth', bg=None, light=KEY['light'], light_col=KEY['light_col'],
          ambient=KEY['ambient'], points=(), fog=None, ss=2, rim_col=(255, 196, 90), ink=(40, 16, 30), seed=0):
    m = merge(meshes) if isinstance(meshes, (list, tuple)) else meshes
    B = buffers(m, cam, ss)
    alb = B['col']
    if style == 'toon':
        sh, spec, rim = _light(B, light, light_col, ambient, points, wrap=0.15, bands=(0.28, 0.62))
        rgb = alb * sh * 1.02
        rgb += (spec > 0.965)[:, None] * 70 * (B['E'] < 0.3)[:, None]
        rgb += (rim > 0.62)[:, None] * np.asarray(rim_col, np.float32)[None] * 0.32
        rgb += alb * B['E'][:, None]
        canvas = _compose(B, rgb, bg, fog, ss)
        ln = _outlines(B, ss)[..., None]
        canvas = canvas * (1 - ln * 0.92) + np.asarray(ink, np.float32) * ln * 0.92
    else:
        sh, spec, rim = _light(B, light, light_col, ambient, points, wrap=0.45)
        ao = _ao(B, ss)
        rgb = alb * sh * ao[:, None]
        rgb += (spec ** 36)[:, None] * 120 * (B['E'] < 0.3)[:, None]
        rgb += (rim ** 2.6)[:, None] * np.asarray(rim_col, np.float32)[None] * 0.55
        rgb += alb * B['E'][:, None]
        canvas = _compose(B, rgb, bg, fog, ss)
        if style == 'painterly':
            canvas = paint(canvas, ss, seed)
    img = Image.fromarray(np.uint8(np.clip(canvas, 0, 255)), 'RGB')
    return img.resize((cam.w, cam.h), Image.LANCZOS) if ss > 1 else img


def paint(canvas, ss, seed=0):
    """re-paint an image with brush strokes that follow its forms, on grainy paper"""
    rng = np.random.default_rng(seed)
    H_, W_ = canvas.shape[:2]
    src = np.clip(canvas, 0, 255)
    lum = src @ np.float32([0.3, 0.59, 0.11])
    sm = _blur(lum, 3 * ss)
    gy, gx = np.gradient(sm)
    base = Image.fromarray(np.uint8(_blur3(src, 3 * ss)), 'RGB')
    dr = ImageDraw.Draw(base, 'RGBA')
    for size, count, alpha in ((40, 1500, 190), (24, 4000, 205), (13, 9000, 220), (7, 9000, 230), (3.5, 14000, 235)):
        L, Wd = size * ss, size * ss * 0.38
        ys = rng.integers(0, H_, count)
        xs = rng.integers(0, W_, count)
        if size < 20:   # small strokes only where there is detail
            g = np.hypot(gx[ys, xs], gy[ys, xs])
            ok = g > np.percentile(g, 40 if size > 10 else (65 if size > 5 else 85))
            ys, xs = ys[ok], xs[ok]
        for y, x in zip(ys, xs):
            c = src[y, x] * rng.uniform(0.94, 1.06)
            ang = math.atan2(gy[y, x], gx[y, x]) + math.pi / 2 + rng.normal(0, 0.18)
            ca, sa = math.cos(ang), math.sin(ang)
            l = L * rng.uniform(0.7, 1.3)
            pts = []
            for u, v in ((-1, 0), (-0.6, 1), (0.6, 1), (1, 0), (0.6, -1), (-0.6, -1)):
                pts.append((x + ca * u * l / 2 - sa * v * Wd / 2, y + sa * u * l / 2 + ca * v * Wd / 2))
            dr.polygon(pts, fill=tuple(int(v) for v in np.clip(c, 0, 255)) + (alpha,))
    out = np.asarray(base, np.float32)
    det = np.hypot(*np.gradient(_blur(lum, 1.5 * ss)))                    # keep eyes / small details readable
    det = np.clip(_blur(det, 2 * ss) / (np.percentile(det, 99) + 1e-6), 0, 1)[..., None] * 0.55
    out = out * (1 - det) + src * det
    grain = _blur(rng.normal(0, 1, (H_, W_)).astype(np.float32), 1.2 * ss)
    fib = _blur(rng.normal(0, 1, (H_, W_)).astype(np.float32), 6 * ss)
    out *= (1 + 0.025 * grain / (grain.std() + 1e-6) + 0.03 * fib / (fib.std() + 1e-6))[..., None]
    return out


def _blur3(a, r):
    im = Image.fromarray(np.uint8(np.clip(a, 0, 255)), 'RGB')
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), np.float32)

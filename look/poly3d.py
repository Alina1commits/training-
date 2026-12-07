"""Tiny free low-poly 3D renderer (numpy + PIL only).

Flat-shaded triangles, a warm key light + ambient, coloured point lights (diyas), emissive faces,
distance fog, painter's-algorithm drawing with supersampling. Y is up; meshes are built from
jittered primitives so everything reads as faceted "low-poly model" art.

    cam = Camera((0, 1.6, -6), (0, 1, 0), fov=50)
    img = render([box(1, 2, 1, '#c84'), terrain(...)], cam, bg=sky_image)
    x, y = cam.project((0, 2, 0))
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920


def col3(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
    return np.array(c[:3], np.float32)


def rot(rx=0.0, ry=0.0, rz=0.0):
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]], np.float32)
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]], np.float32)
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]], np.float32)
    return Ry @ Rx @ Rz


class Mesh:
    def __init__(self, V, F, C, E=0.0):
        self.V = np.asarray(V, np.float32).reshape(-1, 3)
        self.F = np.asarray(F, np.int32).reshape(-1, 3)
        C = np.asarray(C, np.float32)
        self.C = np.tile(C, (len(self.F), 1)) if C.ndim == 1 else C
        self.E = np.full(len(self.F), E, np.float32) if np.isscalar(E) else np.asarray(E, np.float32)

    def xf(self, t=(0, 0, 0), s=1.0, rx=0.0, ry=0.0, rz=0.0):
        """scale, then rotate (degrees), then translate"""
        sv = np.array((s, s, s) if np.isscalar(s) else s, np.float32)
        V = (self.V * sv) @ rot(rx, ry, rz).T + np.asarray(t, np.float32)
        F = self.F[:, ::-1].copy() if np.prod(sv) < 0 else self.F  # mirrored: keep winding outward
        return Mesh(V, F, self.C, self.E)

    def recolor(self, col, k=1.0):
        return Mesh(self.V, self.F, self.C * (1 - k) + col3(col) * k, self.E)

    def glow(self, e):
        return Mesh(self.V, self.F, self.C, np.full(len(self.F), e, np.float32))


def merge(ms):
    ms = [m for m in ms if m is not None and len(m.F)]
    if not ms:
        return Mesh(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3)))
    V, F, C, E, off = [], [], [], [], 0
    for m in ms:
        V.append(m.V)
        F.append(m.F + off)
        C.append(m.C)
        E.append(m.E)
        off += len(m.V)
    return Mesh(np.concatenate(V), np.concatenate(F), np.concatenate(C), np.concatenate(E))


def _outward(V, F):
    """orient every face of a convex primitive away from its centre (for smooth normals in raster3d)"""
    V, F = np.asarray(V, np.float32), np.asarray(F, np.int32).copy()
    P = V[F]
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    bad = (n * (P.mean(1) - V.mean(0))).sum(1) < 0
    F[bad] = F[bad][:, [0, 2, 1]]
    return F


def _vary(n, col, rng, amt):
    c = col3(col)[None, :] * (1 + rng.uniform(-amt, amt, (n, 1)))
    return np.clip(c, 0, 255)


# ---------------------------------------------------------------- primitives
def box(w, h, d, col, seed=0, jit=0.0, vary=0.07, E=0.0):
    """box with its base on y=0, centred in x/z"""
    rng = np.random.default_rng(seed)
    x, z = w / 2, d / 2
    V = np.array([[-x, 0, -z], [x, 0, -z], [x, 0, z], [-x, 0, z], [-x, h, -z], [x, h, -z], [x, h, z], [-x, h, z]], np.float32)
    V += rng.uniform(-jit, jit, V.shape).astype(np.float32)
    F = [[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3],
         [3, 7, 4], [3, 4, 0]]
    return Mesh(V, _outward(V, F), _vary(12, col, rng, vary), E)


def prism(r0, r1, h, col, n=7, seed=0, jit=0.0, vary=0.07, caps=True, E=0.0, rings=1):
    """frustum / cylinder along y from 0 to h with n sides (low-poly), optional vertical rings"""
    rng = np.random.default_rng(seed)
    V, F = [], []
    for k in range(rings + 1):
        u = k / rings
        r = r0 + (r1 - r0) * u
        for i in range(n):
            a = 2 * math.pi * i / n
            rr = r * (1 + rng.uniform(-jit, jit))
            V.append([rr * math.cos(a), h * u, rr * math.sin(a)])
    for k in range(rings):
        for i in range(n):
            a0, a1 = k * n + i, k * n + (i + 1) % n
            b0, b1 = a0 + n, a1 + n
            F += [[a0, a1, b1], [a0, b1, b0]]
    if caps:
        cb = len(V)
        V.append([0, 0, 0])
        ct = len(V)
        V.append([0, h, 0])
        top = rings * n
        for i in range(n):
            F.append([cb, (i + 1) % n, i])
            F.append([ct, top + i, top + (i + 1) % n])
    return Mesh(V, _outward(V, F), _vary(len(F), col, rng, vary), E)


def sphere(r, col, lat=5, lon=8, seed=0, jit=0.0, vary=0.08, E=0.0, squash=(1, 1, 1)):
    rng = np.random.default_rng(seed)
    V = [[0, r, 0]]
    for i in range(1, lat):
        th = math.pi * i / lat
        for j in range(lon):
            ph = 2 * math.pi * j / lon + (0.5 * math.pi / lon if i % 2 else 0)
            rr = r * (1 + rng.uniform(-jit, jit))
            V.append([rr * math.sin(th) * math.cos(ph), rr * math.cos(th), rr * math.sin(th) * math.sin(ph)])
    V.append([0, -r, 0])
    F = []
    for j in range(lon):
        F.append([0, 1 + (j + 1) % lon, 1 + j])
    for i in range(lat - 2):
        for j in range(lon):
            a, b = 1 + i * lon + j, 1 + i * lon + (j + 1) % lon
            c, d = a + lon, b + lon
            F += [[a, b, d], [a, d, c]]
    last = len(V) - 1
    base = 1 + (lat - 2) * lon
    for j in range(lon):
        F.append([last, base + j, base + (j + 1) % lon])
    V = np.array(V, np.float32) * np.array(squash, np.float32)
    return Mesh(V, _outward(V, F), _vary(len(F), col, rng, vary), E)


def grid(x0, x1, z0, z1, nx, nz, hfun, colfun, seed=0, jit=0.35, E=0.0):
    """height-field terrain; hfun(x, z) -> y (vectorised), colfun(cx, cy, cz, ny) -> (M,3) colours"""
    rng = np.random.default_rng(seed)
    xs = np.linspace(x0, x1, nx + 1)
    zs = np.linspace(z0, z1, nz + 1)
    X, Z = np.meshgrid(xs, zs)
    dx, dz = (x1 - x0) / nx, (z1 - z0) / nz
    X = X + rng.uniform(-jit, jit, X.shape) * dx
    Z = Z + rng.uniform(-jit, jit, Z.shape) * dz
    Y = hfun(X, Z)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32)
    idx = np.arange((nx + 1) * (nz + 1)).reshape(nz + 1, nx + 1)
    a, b = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel()
    c, d = idx[1:, :-1].ravel(), idx[1:, 1:].ravel()
    F = np.concatenate([np.stack([a, c, b], 1), np.stack([b, c, d], 1)])
    P = V[F]
    cen = P.mean(1)
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    F[n[:, 1] < 0] = F[n[:, 1] < 0][:, [0, 2, 1]]  # normals up
    C = colfun(cen[:, 0], cen[:, 1], cen[:, 2], np.abs(n[:, 1]))
    C = np.clip(C * (1 + rng.uniform(-0.05, 0.05, (len(F), 1))), 0, 255)
    return Mesh(V, F, C, E)


# ---------------------------------------------------------------- camera + render
class Camera:
    def __init__(self, pos, target, fov=50.0, roll=0.0, size=None, center=None):
        self.w, self.h = size or (W, H)
        self.cx, self.cy = center or (self.w / 2, self.h / 2)
        self.pos = np.asarray(pos, np.float32)
        f = np.asarray(target, np.float32) - self.pos
        self.fwd = f / np.linalg.norm(f)
        up = np.array([math.sin(math.radians(roll)), math.cos(math.radians(roll)), 0], np.float32)
        r = np.cross(up, self.fwd)
        self.right = r / np.linalg.norm(r)
        self.up = np.cross(self.fwd, self.right)
        self.f = (self.h / 2) / math.tan(math.radians(fov) / 2)

    def to_cam(self, P):
        d = np.asarray(P, np.float32) - self.pos
        return d @ self.right, d @ self.up, d @ self.fwd

    def project(self, p):
        x, y, z = self.to_cam(np.asarray(p, np.float32)[None])
        z = max(float(z[0]), 0.05)
        return self.cx + self.f * float(x[0]) / z, self.cy - self.f * float(y[0]) / z


SUN = dict(light=(-0.5, 0.8, -0.45), light_col=(1.05, 0.86, 0.62), ambient=(0.42, 0.36, 0.40))


def render(meshes, cam, bg=None, light=SUN['light'], light_col=SUN['light_col'], ambient=SUN['ambient'],
           points=(), fog=None, ss=2, near=0.15, canvas=None):
    """points: [(pos, rgb multiplier, radius)], fog: (rgb, start, end, max)"""
    m = merge(meshes) if isinstance(meshes, (list, tuple)) else meshes
    W_, H_ = cam.w, cam.h
    if canvas is None:
        if bg == 'transparent':
            canvas = Image.new('RGBA', (W_ * ss, H_ * ss), (0, 0, 0, 0))
        elif bg is None:
            canvas = Image.new('RGB', (W_ * ss, H_ * ss), (20, 10, 20))
        else:
            canvas = bg.convert('RGB').resize((W_ * ss, H_ * ss), Image.BILINEAR)
    if not len(m.F):
        return canvas.resize((W_, H_), Image.LANCZOS) if ss > 1 else canvas
    P = m.V[m.F]
    cen = P.mean(1)
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    tocam = cam.pos[None] - cen
    n[(n * tocam).sum(1) < 0] *= -1
    L = np.asarray(light, np.float32)
    L /= np.linalg.norm(L)
    lam = np.clip(n @ L, 0, 1)
    shade = np.asarray(ambient, np.float32)[None] + lam[:, None] * np.asarray(light_col, np.float32)[None]
    for pos, pc, rad in points:
        d = np.asarray(pos, np.float32)[None] - cen
        dist = np.linalg.norm(d, axis=1) + 1e-6
        k = np.clip((n * d).sum(1) / dist, 0, 1) * 0.35 + 0.65 * np.clip((n * d).sum(1) / dist, 0, 1) ** 0.5
        k = k / (1 + (dist / rad) ** 2)
        shade = shade + k[:, None] * np.asarray(pc, np.float32)[None]
    col = m.C * shade + m.C * m.E[:, None]
    xc, yc, zc = cam.to_cam(m.V)
    zf = zc[m.F]
    keep = zf.max(1) > near
    zcl = np.maximum(zc, near)
    sx = (cam.cx + cam.f * xc / zcl) * ss
    sy = (cam.cy - cam.f * yc / zcl) * ss
    depth = zf.mean(1)
    if fog is not None:
        fc, f0, f1, fmax = fog
        fk = np.clip((depth - f0) / (f1 - f0), 0, 1)[:, None] * fmax
        col = col * (1 - fk) + col3(fc)[None] * fk
    col = np.clip(col, 0, 255).astype(np.uint8)
    X, Y = sx[m.F], sy[m.F]
    part = keep & (zf.min(1) < near)
    on = keep & (part | ((X.max(1) > -50) & (X.min(1) < W_ * ss + 50) & (Y.max(1) > -50) & (Y.min(1) < H_ * ss + 50)))
    order = np.argsort(-depth)
    dr = ImageDraw.Draw(canvas)
    for i in order:
        if not on[i]:
            continue
        c = tuple(int(v) for v in col[i])
        if part[i]:
            pts = _clip_near([(xc[j], yc[j], zc[j]) for j in m.F[i]], near)
            if len(pts) >= 3:
                dr.polygon([((cam.cx + cam.f * x / z) * ss, (cam.cy - cam.f * y / z) * ss) for x, y, z in pts], fill=c, outline=c)
            continue
        dr.polygon([(X[i, 0], Y[i, 0]), (X[i, 1], Y[i, 1]), (X[i, 2], Y[i, 2])], fill=c, outline=c)
    return canvas.resize((W_, H_), Image.LANCZOS) if ss > 1 else canvas


def _clip_near(P, near):
    """Sutherland-Hodgman clip of a camera-space polygon against z = near"""
    out = []
    for k in range(len(P)):
        a, b = P[k], P[(k + 1) % len(P)]
        ia, ib = a[2] >= near, b[2] >= near
        if ia:
            out.append(a)
        if ia != ib:
            u = (near - a[2]) / (b[2] - a[2])
            out.append(tuple(a[q] + (b[q] - a[q]) * u for q in range(3)))
    return out


def mask(mesh, cam, ss=1, near=0.15):
    """white silhouette of a mesh (for rim light / glow behind it)"""
    im = Image.new('L', (cam.w * ss, cam.h * ss), 0)
    if not len(mesh.F):
        return im
    xc, yc, zc = cam.to_cam(mesh.V)
    zcl = np.maximum(zc, near)
    sx = (cam.cx + cam.f * xc / zcl) * ss
    sy = (cam.cy - cam.f * yc / zcl) * ss
    dr = ImageDraw.Draw(im)
    for f in mesh.F:
        if zc[f].min() >= near:
            dr.polygon([(sx[j], sy[j]) for j in f], fill=255, outline=255)
        elif zc[f].max() > near:
            pts = _clip_near([(xc[j], yc[j], zc[j]) for j in f], near)
            if len(pts) >= 3:
                dr.polygon([((cam.cx + cam.f * x / z) * ss, (cam.cy - cam.f * y / z) * ss) for x, y, z in pts], fill=255)
    return im


def glow_behind(img, m, col=(255, 196, 80), spread=18, blur=22, strength=1.2):
    """golden rim light / aura around a silhouette mask m (L image), added outside the silhouette"""
    small = m.resize((W // 2, H // 2), Image.BILINEAR)
    g = small.filter(ImageFilter.MaxFilter(spread // 2 * 2 + 1)).filter(ImageFilter.GaussianBlur(blur / 2))
    g = np.asarray(g.resize((W, H), Image.BILINEAR), np.float32) / 255
    inside = np.asarray(m, np.float32) / 255
    k = (g * (1 - inside) * strength)[..., None]
    a = np.asarray(img.convert('RGB'), np.float32)
    a = a + k * np.asarray(col, np.float32)[None, None]
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)), 'RGB')


def sky(top, mid, bot, facets=140, seed=0):
    """low-poly faceted gradient sky"""
    t, m_, b = col3(top), col3(mid), col3(bot)
    y = np.linspace(0, 1, H)[:, None]
    g = np.where(y < 0.5, t + (m_ - t) * (y / 0.5), m_ + (b - m_) * ((y - 0.5) / 0.5))
    arr = np.repeat(g[:, None, :], W, 1)[:, :, 0, :] if g.ndim == 3 else np.repeat(g[:, None, :], W, 1)
    img = Image.fromarray(np.uint8(np.clip(arr, 0, 255)), 'RGB')
    # facet it: draw triangles of a jittered grid filled with the gradient colour at their centroid
    rng = np.random.default_rng(seed)
    out = Image.new('RGB', (W, H))
    dr = ImageDraw.Draw(out)
    nx, ny = W // facets + 2, H // facets + 2
    P = np.zeros((ny + 1, nx + 1, 2))
    for j in range(ny + 1):
        for i in range(nx + 1):
            jx = rng.uniform(-0.4, 0.4) if 0 < i < nx else 0
            jy = rng.uniform(-0.4, 0.4) if 0 < j < ny else 0
            P[j, i] = ((i + jx) * facets - facets / 2, (j + jy) * facets - facets / 2)
    src = np.asarray(img)
    for j in range(ny):
        for i in range(nx):
            a, b_, c, d = P[j, i], P[j, i + 1], P[j + 1, i], P[j + 1, i + 1]
            for tri in ((a, b_, d), (a, d, c)):
                cx, cy = np.mean([p[0] for p in tri]), np.mean([p[1] for p in tri])
                cc = src[int(np.clip(cy, 0, H - 1)), int(np.clip(cx, 0, W - 1))].astype(np.float32)
                cc = cc * (1 + rng.uniform(-0.035, 0.035))
                cc = tuple(int(v) for v in np.clip(cc, 0, 255))
                dr.polygon([tuple(p) for p in tri], fill=cc, outline=cc)
    return out

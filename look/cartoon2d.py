"""Stylized 2D cartoon drawing toolkit (free: numpy + Pillow).

Every shape is drawn as: bold dark outline -> flat fill -> soft shadow band on the side away from the light
(-> optional small highlight). Coordinates are in 1x pixels; drawing happens at ss x and is downsampled.

    p = Pen(600, 1200)
    p.ellipse((200, 100, 400, 300), (70, 120, 215))
    p.poly([(100, 500), (500, 500), (450, 900), (150, 900)], (250, 200, 40))
    p.line([(100, 300), (400, 320)], 18, (190, 140, 70))      # a thick coloured stroke with outline
    p.ink_line([(250, 200), (300, 190)], 4)                    # a plain ink stroke (brows, mouth)
    img = p.image()                                            # RGBA, 1x
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

INK = (40, 18, 34)


def col(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(v) for v in c[:3])


def shade_of(c, k=0.74):
    """shadow tone: darker, nudged toward violet so it stays colourful"""
    r, g, b = col(c)
    return (int(r * k * 0.97), int(g * k * 0.92), int(min(255, b * k * 1.08 + 10)))


def light_of(c, k=0.22):
    r, g, b = col(c)
    return (int(r + (255 - r) * k), int(g + (255 - g) * k), int(b + (255 - b) * k * 0.8))


def chaikin(pts, it=2, closed=True):
    P = np.asarray(pts, np.float32)
    for _ in range(it):
        Q = np.roll(P, -1, 0) if closed else P[1:]
        A = P if closed else P[:-1]
        new = np.empty((len(A) * 2, 2), np.float32)
        new[0::2] = A * 0.75 + Q * 0.25
        new[1::2] = A * 0.25 + Q * 0.75
        P = new if closed else np.vstack([P[:1], new, P[-1:]])
    return [tuple(p) for p in P]


def arc(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))
            for a in np.linspace(a0, a1, n)]


class Pen:
    def __init__(self, w, h, ss=2, light=(-0.7, -0.7)):
        self.w, self.h, self.ss = w, h, ss
        self.rgb = np.zeros((h * ss, w * ss, 3), np.float32)
        self.a = np.zeros((h * ss, w * ss), np.float32)
        lx, ly = light
        n = math.hypot(lx, ly)
        self.L = (lx / n, ly / n)

    # ------------------------------------------------ low level
    def _over(self, x0, y0, src_rgb, src_a):
        h, w = src_a.shape
        X0, Y0 = max(0, x0), max(0, y0)
        X1, Y1 = min(self.w * self.ss, x0 + w), min(self.h * self.ss, y0 + h)
        if X1 <= X0 or Y1 <= Y0:
            return
        sa = src_a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0][..., None]
        sr = src_rgb[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] if src_rgb.ndim == 3 else src_rgb
        da = self.a[Y0:Y1, X0:X1][..., None]
        out_a = sa + da * (1 - sa)
        self.rgb[Y0:Y1, X0:X1] = (sr * sa + self.rgb[Y0:Y1, X0:X1] * da * (1 - sa)) / np.maximum(out_a, 1e-6)
        self.a[Y0:Y1, X0:X1] = out_a[..., 0]

    def _mask(self, draw_fn, bbox, pad):
        s = self.ss
        x0, y0, x1, y1 = bbox
        X0, Y0 = int(math.floor(x0 * s)) - pad, int(math.floor(y0 * s)) - pad
        X1, Y1 = int(math.ceil(x1 * s)) + pad, int(math.ceil(y1 * s)) + pad
        im = Image.new('L', (X1 - X0, Y1 - Y0), 0)
        draw_fn(ImageDraw.Draw(im), lambda x, y: (x * s - X0, y * s - Y0), s)
        return X0, Y0, np.asarray(im, np.float32) / 255

    def shape(self, draw_fn, bbox, fill, ink=INK, w=5.0, shade=1.0, hl=0.0, size=None, alpha=1.0):
        """generic: draw_fn(draw, tf, s) paints the shape white on an L mask"""
        s = self.ss
        pad = int(w * s) + 4
        X0, Y0, m = self._mask(draw_fn, bbox, pad)
        if w > 0 and ink is not None:
            k = int(round(w * s)) * 2 + 1
            dil = np.asarray(Image.fromarray(np.uint8(m * 255)).filter(ImageFilter.MaxFilter(min(k, 31))), np.float32) / 255
            if k > 31:
                dil = np.asarray(Image.fromarray(np.uint8(dil * 255)).filter(ImageFilter.MaxFilter(k - 30 | 1)), np.float32) / 255
            self._over(X0, Y0, np.asarray(col(ink), np.float32), dil * alpha)
        fc = np.asarray(col(fill), np.float32)
        layer = np.zeros(m.shape + (3,), np.float32) + fc
        if shade > 0:
            sz = size or max(4.0, 0.16 * min(bbox[2] - bbox[0], bbox[3] - bbox[1]))
            dx, dy = int(round(-self.L[0] * sz * s)), int(round(-self.L[1] * sz * s))
            far = np.roll(m, (-dy, -dx), (0, 1))
            band = np.clip(m - far, 0, 1)
            band = np.asarray(Image.fromarray(np.uint8(band * 255)).filter(ImageFilter.GaussianBlur(1.2 * s)), np.float32) / 255 * m
            layer = layer * (1 - band[..., None] * shade) + np.asarray(shade_of(fill), np.float32) * band[..., None] * shade
        if hl > 0:
            sz = max(3.0, 0.1 * min(bbox[2] - bbox[0], bbox[3] - bbox[1]))
            dx, dy = int(round(self.L[0] * sz * s)), int(round(self.L[1] * sz * s))
            near = np.roll(m, (-dy, -dx), (0, 1))
            band = np.clip(m - near, 0, 1)
            inner = np.roll(m, (dy // 3, dx // 3), (0, 1))
            band = band * inner
            band = np.asarray(Image.fromarray(np.uint8(band * 255)).filter(ImageFilter.GaussianBlur(1.5 * s)), np.float32) / 255 * m
            layer = layer * (1 - band[..., None] * hl) + np.asarray(light_of(fill, 0.45), np.float32) * band[..., None] * hl
        self._over(X0, Y0, layer, m * alpha)

    # ------------------------------------------------ primitives
    def poly(self, pts, fill, smooth=0, **kw):
        P = chaikin(pts, smooth) if smooth else [tuple(p) for p in pts]
        xs, ys = [p[0] for p in P], [p[1] for p in P]

        def fn(d, tf, s):
            d.polygon([tf(x, y) for x, y in P], fill=255)
        self.shape(fn, (min(xs), min(ys), max(xs), max(ys)), fill, **kw)

    def ellipse(self, box, fill, **kw):
        x0, y0, x1, y1 = box

        def fn(d, tf, s):
            d.ellipse(tf(x0, y0) + tf(x1, y1), fill=255)
        self.shape(fn, box, fill, **kw)

    def circle(self, x, y, r, fill, **kw):
        self.ellipse((x - r, y - r, x + r, y + r), fill, **kw)

    def line(self, pts, width, fill, **kw):
        """thick coloured stroke (arms, flute, trunks) with round ends, outlined"""
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        r = width / 2

        def fn(d, tf, s):
            P = [tf(x, y) for x, y in pts]
            d.line(P, fill=255, width=int(width * s), joint='curve')
            for p in (P[0], P[-1]):
                d.ellipse((p[0] - r * s, p[1] - r * s, p[0] + r * s, p[1] + r * s), fill=255)
        kw.setdefault('size', max(2.0, width * 0.22))
        self.shape(fn, (min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r), fill, **kw)

    def ink_line(self, pts, width=4, color=INK, alpha=1.0):
        """a plain drawn line (brows, mouth, folds) with round caps"""
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        r = width / 2

        def fn(d, tf, s):
            P = [tf(x, y) for x, y in pts]
            d.line(P, fill=255, width=max(1, int(width * s)), joint='curve')
            for p in (P[0], P[-1]):
                d.ellipse((p[0] - r * s, p[1] - r * s, p[0] + r * s, p[1] + r * s), fill=255)
        self.shape(fn, (min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r), color, ink=None, w=0, shade=0, alpha=alpha)

    def glow(self, x, y, r, c, k=0.8):
        """soft radial glow (diya light) painted additively-ish over what is there"""
        s = self.ss
        X0, Y0 = int((x - r) * s), int((y - r) * s)
        n = int(2 * r * s)
        yy, xx = np.mgrid[0:n, 0:n]
        d = np.hypot(xx - n / 2, yy - n / 2) / (n / 2)
        a = np.clip(1 - d, 0, 1) ** 2 * k
        self._over(X0, Y0, np.asarray(col(c), np.float32), a)

    def image(self):
        arr = np.dstack([np.clip(self.rgb, 0, 255), np.clip(self.a * 255, 0, 255)]).astype(np.uint8)
        im = Image.fromarray(arr, 'RGBA')
        return im.resize((self.w, self.h), Image.LANCZOS) if self.ss > 1 else im


def eye(p, x, y, rx=24, ry=30, look=(0, 0), blink=0.0, lash=True, iris=(60, 34, 24)):
    """big simple cartoon eye"""
    if blink > 0.5:
        p.ink_line(arc(x, y - 2, rx, ry * 0.35, 10, 170, 10), 5)
        return
    p.ellipse((x - rx, y - ry, x + rx, y + ry), (252, 250, 244), w=3.5, shade=0.35)
    ix, iy = x + look[0] * rx * 0.35, y + 4 + look[1] * ry * 0.3
    p.ellipse((ix - rx * 0.62, iy - ry * 0.62, ix + rx * 0.62, iy + ry * 0.62), iris, w=0, shade=0.3)
    p.ellipse((ix - rx * 0.32, iy - ry * 0.32, ix + rx * 0.32, iy + ry * 0.32), (18, 10, 12), w=0, shade=0)
    p.ellipse((ix - rx * 0.4, iy - ry * 0.45, ix - rx * 0.05, iy - ry * 0.1), (255, 255, 255), w=0, shade=0)
    if lash:
        p.ink_line(arc(x, y + 2, rx * 1.08, ry * 1.05, 195, 345, 14), 5.5)

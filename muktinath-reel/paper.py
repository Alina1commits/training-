"""Paper-cut rendering toolkit: cut-paper layers with grain and drop shadows."""
import functools
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FONT_SANS = '/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf'
FONT_SERIF = '/usr/share/fonts/truetype/noto/NotoSerifDevanagari-Bold.ttf'


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_back(x):
    x = clamp(x)
    c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- grain
GS = 2048
_g = np.random.default_rng(3)
_blot = Image.fromarray(np.uint8(np.clip(128 + _g.normal(0, 1, (256, 256)) * 45, 0, 255))).resize((GS, GS), Image.BICUBIC)
GRAIN = (1 + (np.asarray(_blot, np.float32) - 128) / 128 * 0.045
         + _g.normal(0, 1, (GS, GS)).astype(np.float32) * 0.022)
# a few paper fibres
_fib = Image.new('L', (GS, GS), 0)
_fd = ImageDraw.Draw(_fib)
for _ in range(900):
    x, y = _g.uniform(0, GS, 2)
    a = _g.uniform(0, math.pi)
    l = _g.uniform(8, 30)
    _fd.line([(x, y), (x + l * math.cos(a), y + l * math.sin(a))], fill=int(_g.uniform(40, 90)), width=1)
GRAIN += np.asarray(_fib.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255 * 0.06
del _blot, _fib, _fd


def grain_for(w, h, seed):
    r = np.random.default_rng(seed)
    ox, oy = r.integers(0, GS, 2)
    ys = (np.arange(h) + oy) % GS
    xs = (np.arange(w) + ox) % GS
    return GRAIN[np.ix_(ys, xs)]


# ---------------------------------------------------------------- shapes
def rough(pts, step=18, amp=0.9, seed=0, closed=True):
    r = np.random.default_rng(seed)
    out = []
    n = len(pts)
    rng_n = n if closed else n - 1
    for i in range(rng_n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        k = max(1, int(L / step))
        nx, ny = (-(y1 - y0) / (L + 1e-9), (x1 - x0) / (L + 1e-9))
        for j in range(k):
            t = j / k
            d = r.normal(0, amp) if j else 0
            out.append((x0 + (x1 - x0) * t + nx * d, y0 + (y1 - y0) * t + ny * d))
    if not closed:
        out.append(pts[-1])
    return out


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def circle_pts(cx, cy, r, n=48, ry=None):
    ry = r if ry is None else ry
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def rot_pts(pts, cx, cy, ang):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def draw_shape(d, sh, ss, ox, oy):
    kind = sh[0]
    fill = 255
    if kind == 'poly':
        pts = sh[1]
        if len(sh) > 2:
            fill = sh[2]
        d.polygon([((x + ox) * ss, (y + oy) * ss) for x, y in pts], fill=fill)
    elif kind == 'ellipse':
        x0, y0, x1, y1 = sh[1]
        if len(sh) > 2:
            fill = sh[2]
        d.ellipse([(x0 + ox) * ss, (y0 + oy) * ss, (x1 + ox) * ss, (y1 + oy) * ss], fill=fill)
    elif kind == 'line':
        pts, w = sh[1], sh[2]
        if len(sh) > 3:
            fill = sh[3]
        d.line([((x + ox) * ss, (y + oy) * ss) for x, y in pts], fill=fill, width=max(1, int(w * ss)), joint='curve')
        r = w * ss / 2
        for x, y in (pts[0], pts[-1]):
            d.ellipse([(x + ox) * ss - r, (y + oy) * ss - r, (x + ox) * ss + r, (y + oy) * ss + r], fill=fill)
    elif kind == 'mask':  # pre-made L mask pasted at x,y
        m, x, y = sh[1], sh[2], sh[3]
        if ss != 1:
            m = m.resize((m.width * ss, m.height * ss), Image.LANCZOS)
        d._image.paste(255, (int((x + ox) * ss), int((y + oy) * ss)), m)


class Layer:
    def __init__(self, img, pad):
        self.img = img
        self.pad = pad

    def draw(self, canvas, x, y, scale=1.0, alpha=1.0):
        img = self.img
        pad = self.pad
        if scale != 1.0:
            nw, nh = max(1, int(img.width * scale)), max(1, int(img.height * scale))
            img = img.resize((nw, nh), Image.BICUBIC)
            pad = pad * scale
        if alpha < 1.0:
            img = img.copy()
            img.putalpha(img.getchannel('A').point(lambda v: int(v * alpha)))
        paste(canvas, img, x - pad, y - pad)

    def draw_center(self, canvas, cx, cy, scale=1.0, alpha=1.0):
        """Draw with the content (unpadded) centre at cx,cy."""
        w = (self.img.width - 2 * self.pad) * scale
        h = (self.img.height - 2 * self.pad) * scale
        self.draw(canvas, cx - w / 2, cy - h / 2, scale, alpha)

    @property
    def w(self):
        return self.img.width - 2 * self.pad

    @property
    def h(self):
        return self.img.height - 2 * self.pad


def paste(canvas, img, x, y):
    x = int(round(x))
    y = int(round(y))
    sx, sy = max(0, -x), max(0, -y)
    dx, dy = max(0, x), max(0, y)
    w = min(img.width - sx, canvas.width - dx)
    h = min(img.height - sy, canvas.height - dy)
    if w <= 0 or h <= 0:
        return
    canvas.alpha_composite(img, (dx, dy), (sx, sy, sx + w, sy + h))


SHADOW = (7, 10, 8, 0.45)


def make_layer(w, h, items, pad=40, ss=2, seed=0, shadow=SHADOW, grain=True):
    """items: list of dicts {color, shapes, shadow?, grain?, alpha?}. Each item is one piece of paper."""
    W2, H2 = int(w + 2 * pad), int(h + 2 * pad)
    out = Image.new('RGBA', (W2, H2), (0, 0, 0, 0))
    for k, it in enumerate(items):
        m = Image.new('L', (W2 * ss, H2 * ss), 0)
        d = ImageDraw.Draw(m)
        for sh in it['shapes']:
            if sh[0] == 'mask':
                mm, mx, my = sh[1], sh[2], sh[3]
                if ss != 1:
                    mm = mm.resize((mm.width * ss, mm.height * ss), Image.LANCZOS)
                m.paste(255, (int((mx + pad) * ss), int((my + pad) * ss)), mm)
            else:
                draw_shape(d, sh, ss, pad, pad)
        if ss != 1:
            m = m.resize((W2, H2), Image.LANCZOS)
        a = it.get('alpha', 1.0)
        if a < 1:
            m = m.point(lambda v: int(v * a))
        sd = it.get('shadow', shadow)
        if sd:
            dx, dy, bl, op = sd
            s = shift(m, dx, dy).filter(ImageFilter.GaussianBlur(bl))
            s = s.point(lambda v: int(v * op))
            sl = Image.new('RGBA', (W2, H2), (25, 12, 5, 0))
            sl.putalpha(s)
            out = Image.alpha_composite(out, sl)
        col = hexc(it['color']) if isinstance(it['color'], str) else it['color']
        if it.get('grain', grain):
            g = grain_for(W2, H2, seed * 131 + k * 7 + 1)
            rgb = np.empty((H2, W2, 3), np.float32)
            rgb[:] = col
            rgb *= g[..., None]
            ci = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)), 'RGB').convert('RGBA')
        else:
            ci = Image.new('RGBA', (W2, H2), col + (255,))
        ci.putalpha(m)
        out = Image.alpha_composite(out, ci)
    return Layer(out, pad)


def shift(m, dx, dy):
    out = Image.new('L', m.size, 0)
    out.paste(m, (dx, dy))
    return out


def add_shadow(img, sd=SHADOW, pad=0):
    """Give an RGBA image (e.g. rotated piece) a fresh drop shadow."""
    if pad:
        big = Image.new('RGBA', (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
        big.paste(img, (pad, pad))
        img = big
    dx, dy, bl, op = sd
    a = img.getchannel('A')
    s = shift(a, dx, dy).filter(ImageFilter.GaussianBlur(bl)).point(lambda v: int(v * op))
    sl = Image.new('RGBA', img.size, (25, 12, 5, 0))
    sl.putalpha(s)
    return Image.alpha_composite(sl, img)


# ---------------------------------------------------------------- text
@functools.lru_cache(None)
def font(path, size):
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


def text_mask(text, path, size):
    f = font(path, size)
    l, t, r, b = f.getbbox(text)
    m = Image.new('L', (r - l + 8, b - t + 8), 0)
    ImageDraw.Draw(m).text((4 - l, 4 - t), text, font=f, fill=255)
    return m


def text_lines_mask(lines, path, size, spacing=1.25, align='center'):
    masks = [text_mask(t, path, size) for t in lines]
    lh = int(size * spacing)
    w = max(m.width for m in masks)
    h = lh * (len(masks) - 1) + masks[-1].height
    out = Image.new('L', (w, h), 0)
    for i, m in enumerate(masks):
        x = (w - m.width) // 2 if align == 'center' else 0
        out.paste(m, (x, i * lh))
    return out


@functools.lru_cache(None)
def paper_text(text, size=120, color='#e8892b', path=FONT_SERIF, shadow=SHADOW, outline=None, seed=5):
    """Cut-paper letters (optionally sitting on a contrasting backing cut)."""
    m = text_mask(text, path, size)
    items = []
    if outline:
        ocol, ow = outline
        back = m.filter(ImageFilter.MaxFilter(ow * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 100 else 0)
        items.append({'color': ocol, 'shapes': [('mask', back, 0, 0)]})
    items.append({'color': color, 'shapes': [('mask', m, 0, 0)],
                  'shadow': (3, 4, 3, 0.35) if outline else shadow})
    return make_layer(m.width, m.height, items, pad=30, ss=1, seed=seed)


@functools.lru_cache(None)
def chip(text, size=56, bg='#f6ecd6', fg='#6b1d10', path=FONT_SANS, seed=11, padx=34, pady=18, tilt=0.0, max_w=None):
    """Text on a cut paper strip; returns RGBA Layer."""
    lines = [text]
    if max_w:
        f = font(path, size)
        if f.getlength(text) > max_w:
            words = text.split(' ')
            best = None
            for i in range(1, len(words)):
                a, b = ' '.join(words[:i]), ' '.join(words[i:])
                wmax = max(f.getlength(a), f.getlength(b))
                if best is None or wmax < best[0]:
                    best = (wmax, [a, b])
            lines = best[1]
    m = text_lines_mask(lines, path, size, spacing=1.32)
    w, h = m.width + 2 * padx, m.height + 2 * pady
    strip = rough(rect(0, 0, w, h), step=22, amp=1.6, seed=seed)
    items = [{'color': bg, 'shapes': [('poly', strip)]},
             {'color': fg, 'shapes': [('mask', m, padx, pady)], 'shadow': None, 'grain': False}]
    lay = make_layer(w, h, items, pad=30, ss=1, seed=seed)
    if tilt:
        img = lay.img.rotate(tilt, resample=Image.BICUBIC, expand=True)
        lay = Layer(img, lay.pad + (img.width - lay.img.width) / 2)
    return lay


# ---------------------------------------------------------------- landscape
def ridge_pts(w, base, amp, seed, n0=6, iters=5, rough_k=0.28, x0=-60):
    r = np.random.default_rng(seed)
    xs = np.linspace(x0, w - x0, n0)
    ys = [base - amp * (r.uniform(0.55, 1.0) if i % 2 else r.uniform(0.05, 0.45)) for i in range(n0)]
    pts = list(zip(xs, ys))
    disp = amp * rough_k
    for _ in range(iters):
        new = []
        for i in range(len(pts) - 1):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
            new.append((ax, ay))
            new.append(((ax + bx) / 2 + r.normal(0, (bx - ax) * 0.06), (ay + by) / 2 + r.normal(0, disp)))
        new.append(pts[-1])
        pts = new
        disp *= 0.5
    return pts


def mountain_items(w, h, base, amp, color, seed, snow=None, snowline=None, shade=None):
    pts = ridge_pts(w, base, amp, seed)
    items = [{'color': color, 'shapes': [('poly', pts + [(w + 60, h + 60), (-60, h + 60)])]}]
    if shade:
        # shaded flank: from each local peak, a facet down to the right
        sh = []
        for i in range(1, len(pts) - 1):
            if pts[i][1] < pts[i - 1][1] and pts[i][1] < pts[i + 1][1] and pts[i][1] < base - amp * 0.35:
                px, py = pts[i]
                j = i
                while j + 1 < len(pts) and pts[j + 1][1] >= pts[j][1] - 2:
                    j += 1
                vx, vy = pts[j]
                facet = pts[i:j + 1] + [(px + (vy - py) * 0.15, vy + 40), (px - 6, py + (vy - py) * 0.6)]
                sh.append(('poly', facet))
        if sh:
            items.append({'color': shade, 'shapes': sh, 'shadow': None})
    if snow:
        r = np.random.default_rng(seed + 99)
        top, bot = [], []
        ths = np.array([max(0.0, snowline - y) for x, y in pts])
        ths = np.convolve(ths, np.ones(7) / 7, mode='same')
        for k, (x, y) in enumerate(pts):
            th = min(ths[k] * 0.5, 150)
            if th > 4 and k % 4 == 0:
                th *= 1.45
            top.append((x, y - 1))
            bot.append((x, y + th))
        items.append({'color': snow, 'shapes': [('poly', top + bot[::-1])], 'shadow': (2, 4, 3, 0.25)})
    return items


def sky_bands(colors, ys, w=W, h=H, seed=0, amp=14):
    r = np.random.default_rng(seed)
    items = [{'color': colors[0], 'shapes': [('poly', rect(-40, -40, w + 40, h + 40))], 'shadow': None}]
    for c, y in zip(colors[1:], ys):
        pts = []
        ph = r.uniform(0, 6)
        for x in np.linspace(-40, w + 40, 30):
            pts.append((x, y + amp * math.sin(x / 140 + ph) + r.normal(0, 2)))
        items.append({'color': c, 'shapes': [('poly', pts + [(w + 40, h + 40), (-40, h + 40)])],
                      'shadow': (0, -6, 7, 0.22)})
    return make_layer(w, h, items, pad=0, ss=1, seed=seed, shadow=None)


def cloud_shapes(cx, cy, s, seed):
    r = np.random.default_rng(seed)
    shapes = []
    n = 5
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * 46 * s + r.uniform(-8, 8) * s
        rr = (34 + 30 * math.sin(math.pi * (i + 0.5) / n) + r.uniform(-6, 6)) * s
        shapes.append(('ellipse', (x - rr, cy - rr, x + rr, cy + rr * 0.7)))
    shapes.append(('poly', rect(cx - 125 * s, cy - 6 * s, cx + 125 * s, cy + 22 * s)))
    return shapes


def poplar(x, ground, hgt, seed, col='#6f8a3c', trunk='#5b3a24'):
    r = np.random.default_rng(seed)
    wdt = hgt * r.uniform(0.2, 0.26)
    crown = []
    n = 24
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = 1 + r.uniform(-0.06, 0.06)
        crown.append((x + math.sin(a) * wdt / 2 * rr, ground - hgt * 0.55 - math.cos(a) * hgt * 0.45 * rr))
    return ([('poly', rect(x - 5, ground - hgt * 0.25, x + 5, ground))], [('poly', crown)])


FLAG_COLS = ['#2f63a8', '#f2efe6', '#c0392b', '#2e8b57', '#e7b62f']


def flags_layer(p0, p1, sag, t, n=14, seed=0, fw=46, fh=60, wind=1.0):
    x0 = min(p0[0], p1[0]) - 60
    y0 = min(p0[1], p1[1]) - 40
    x1 = max(p0[0], p1[0]) + 60
    y1 = max(p0[1], p1[1]) + sag + fh + 60
    ox, oy = -x0, -y0
    pts = []
    for i in range(41):
        u = i / 40
        pts.append((lerp(p0[0], p1[0], u) + ox, lerp(p0[1], p1[1], u) + sag * 4 * u * (1 - u) + oy))
    items = [{'color': '#3b2a1e', 'shapes': [('line', pts, 3)], 'shadow': (4, 6, 3, 0.35), 'grain': False}]
    groups = {c: [] for c in FLAG_COLS}
    for i in range(n):
        u = (i + 0.7) / (n + 0.4)
        sx = lerp(p0[0], p1[0], u) + ox
        sy = lerp(p0[1], p1[1], u) + sag * 4 * u * (1 - u) + oy
        f = wind * (12 * math.sin(t * 7.0 + i * 0.9) + 6 * math.sin(t * 11.3 + i * 2.1))
        lift = abs(f) * 0.3
        poly = [(sx - fw / 2, sy), (sx + fw / 2, sy), (sx + fw / 2 + f, sy + fh - lift), (sx - fw / 2 + f * 0.8, sy + fh - lift * 1.2)]
        groups[FLAG_COLS[(i + seed) % 5]].append(('poly', poly))
    for c, shp in groups.items():
        if shp:
            items.append({'color': c, 'shapes': shp, 'shadow': (4, 6, 3, 0.3)})
    lay = make_layer(x1 - x0, y1 - y0, items, pad=10, ss=1, seed=seed)
    return lay, x0, y0

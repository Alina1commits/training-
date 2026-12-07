"""2D cartoon characters and props for the Gosaikunda reel (look/cartoon2d.py), drawn to sit on the paper-cut sets.

shiva(mood, blue, blink, arm, bowl) -> 700x1000 RGBA, face centre at (350, 330), golden aura behind
trishul()                           -> 300x640 RGBA, grip at the centre
pilgrim(k, phase, wet)              -> 328x608 RGBA, feet at the bottom centre (wet: seen from behind, hands joined above)
"""
import functools
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'look'))
import numpy as np
from PIL import Image

from cartoon2d import INK, Pen, arc, chaikin, eye

SKIN = (92, 156, 232)          # Shiva blue
NEEL = (34, 52, 150)           # poisoned throat
HAIR = (46, 28, 44)
GOLD = (248, 196, 60)
ASH = (250, 248, 240)
TIGER = (246, 150, 36)
SNAKE = (40, 170, 96)
RUDRA = (150, 74, 44)


def _mix(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def _aura(w, h, cx, cy):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    aura = np.clip(1.15 - rr / 300, 0, 1) ** 1.4
    ring = np.exp(-((rr - 250) / 9) ** 2) * 0.85
    al = np.clip(aura * 190 + ring * 255, 0, 255)
    halo = np.zeros((h, w, 4), np.uint8)
    halo[..., 0], halo[..., 1], halo[..., 2], halo[..., 3] = 255, 206, 96, al.astype(np.uint8)
    return Image.fromarray(halo, 'RGBA')


def _shiva_face(p, cx, cy, r, mood, blink, neck_col):
    # ears + earrings
    for sg in (-1, 1):
        p.ellipse((cx + sg * r * 0.97 - 17, cy - 6, cx + sg * r * 0.97 + 17, cy + 38), SKIN, w=4.5)
        p.ellipse((cx + sg * r - 15, cy + 40, cx + sg * r + 15, cy + 84), GOLD, w=3.5, shade=0.35, hl=0.6)
    p.ellipse((cx - r, cy - r * 1.04, cx + r, cy + r * 1.06), SKIN, w=5.5, shade=0.5, size=r * 0.2)
    ey = cy + r * 0.1
    # eyes by mood
    closed = blink > 0.5 or mood == 'serene'
    for sg in (-1, 1):
        ex = cx + sg * r * 0.4
        if mood == 'pain':            # squeezed shut: > <
            p.ink_line([(ex - sg * r * 0.2, ey - r * 0.12), (ex + sg * r * 0.12, ey), (ex - sg * r * 0.2, ey + r * 0.12)], 6)
        elif closed:
            p.ink_line(arc(ex, ey - 4, r * 0.24, r * 0.12, 15, 165, 12), 5.5)
        elif mood == 'drink':          # half-closed lids
            eye(p, ex, ey, rx=r * 0.24, ry=r * 0.28, look=(0, 0.3), lash=False)
            p.poly(arc(ex, ey, r * 0.27, r * 0.31, 180, 360, 16) + [(ex + r * 0.27, ey + 3), (ex - r * 0.27, ey + 3)],
                   SKIN, w=4.5, shade=0)
        else:
            eye(p, ex, ey, rx=r * 0.24, ry=r * 0.29 if mood != 'fierce' else r * 0.25, look=(0, 0.1), lash=False)
            p.ink_line(arc(ex, ey + 2, r * 0.26, r * 0.31, 195, 345, 14), 5.5)
    # brows
    tilt = {'calm': 0, 'serene': 0, 'drink': -6, 'pain': -22, 'fierce': 26, 'smile': 0}[mood]
    for sg in (-1, 1):
        bx, by = cx + sg * r * 0.4, ey - r * 0.42 - (6 if mood == 'smile' else 0)
        a = math.radians(tilt) * sg
        dx, dy = r * 0.22 * math.cos(a), r * 0.22 * math.sin(a)
        p.ink_line([(bx - dx, by + dy), (bx, by - 5), (bx + dx, by - dy)], 9 if mood == 'fierce' else 7)
    # tripundra (three ash lines) + third eye
    for k in range(3):
        y = cy - r * 0.78 + k * 15
        p.ink_line([(cx - r * 0.5, y + 4), (cx, y), (cx + r * 0.5, y + 4)], 6, ASH)
    p.ellipse((cx - 9, cy - r * 0.56, cx + 9, cy - r * 0.3), (214, 40, 52), w=3, shade=0)
    # nose
    p.ink_line([(cx - 2, ey + r * 0.22), (cx + 8, ey + r * 0.36), (cx - 4, ey + r * 0.4)], 4)
    # mouth by mood
    my = cy + r * 0.66
    if mood in ('calm', 'serene'):
        p.ink_line(arc(cx, my - 12, r * 0.18, r * 0.1, 20, 160, 12), 5)
    elif mood == 'smile':
        p.poly(arc(cx, my - 12, r * 0.26, r * 0.22, 0, 180, 16), (176, 42, 64), w=4, shade=0.2)
        p.poly(arc(cx, my - 12, r * 0.2, r * 0.07, 0, 180, 10), ASH, w=0, shade=0)
        for sg in (-1, 1):
            p.ellipse((cx + sg * r * 0.6 - 22, ey + r * 0.4, cx + sg * r * 0.6 + 22, ey + r * 0.55), (255, 140, 180),
                      ink=None, w=0, shade=0, alpha=0.5)
    elif mood == 'drink':
        p.ellipse((cx - 14, my - 16, cx + 14, my + 10), (120, 30, 48), w=4, shade=0)
    elif mood == 'pain':
        p.poly([(cx - r * 0.24, my - 14), (cx + r * 0.24, my - 14), (cx + r * 0.18, my + 10), (cx - r * 0.18, my + 10)],
               (120, 30, 48), w=4.5, shade=0)
        p.ink_line([(cx - r * 0.2, my - 6), (cx + r * 0.2, my - 6)], 6, ASH)
        for sg in (-1, 1):  # sweat drops
            x, y = cx + sg * r * 0.9, cy - r * 0.5
            p.poly([(x, y - 18), (x + 11, y + 6), (x, y + 14), (x - 11, y + 6)], (190, 236, 252), w=3, shade=0.2, smooth=1)
    else:   # fierce: gritted
        p.poly([(cx - r * 0.22, my - 12), (cx + r * 0.22, my - 12), (cx + r * 0.2, my + 4), (cx - r * 0.2, my + 4)],
               ASH, w=4.5, shade=0)
        p.ink_line([(cx - r * 0.2, my - 4), (cx + r * 0.2, my - 4)], 3)


@functools.lru_cache(maxsize=256)
def shiva(mood='calm', blue=0.0, blink=0.0, arm=False, bowl=False):
    w, h = 700, 1000
    cx, cy, r = 350, 330, 134
    p = Pen(w, h)
    neck = _mix(SKIN, NEEL, blue)
    # jata falling behind the shoulders
    p.poly(chaikin([(cx - 150, cy - 70), (cx + 150, cy - 70), (cx + 205, cy + 260), (cx + 160, cy + 380),
                    (cx - 160, cy + 380), (cx - 205, cy + 260)], 2), HAIR, w=5.5, shade=0.4)
    # body: shoulders + chest, tiger skin at the bottom
    p.poly(chaikin([(cx - 215, 610), (cx - 150, 520), (cx + 150, 520), (cx + 215, 610), (cx + 175, 760),
                    (cx + 160, 1010), (cx - 160, 1010), (cx - 175, 760)], 2), SKIN, w=5.5, shade=0.5, hl=0.25)
    for sg in (-1, 1):   # chest line + navel
        p.ink_line(arc(cx + sg * 62, 690, 60, 26, 20 if sg < 0 else 160, 110 if sg < 0 else 70, 8), 3.5, (52, 104, 190))
    p.ink_line([(cx - 4, 830), (cx + 4, 838)], 4, (52, 104, 190))
    p.line([(cx - 120, 540), (cx + 150, 880)], 7, ASH, w=2.5, shade=0)                 # janeu (sacred thread)
    p.poly([(cx - 172, 880), (cx + 172, 880), (cx + 190, 1010), (cx - 190, 1010)], TIGER, w=5, shade=0.35)
    for k in range(7):
        x = cx - 150 + k * 48
        p.poly([(x, 890), (x + 18, 890), (x + 4, 960)], (60, 30, 20), w=0, shade=0)
    # arms at the sides (cropped by the sprite) or raised
    if arm:
        p.line([(cx + 185, 580), (cx + 300, 470), (cx + 315, 300)], 70, SKIN, w=5.5, shade=0.5)
        p.ellipse((cx + 275, 250, cx + 355, 330), SKIN, w=5, shade=0.4)                   # fist (trishul goes here)
        p.ellipse((cx + 268, 440, cx + 330, 470), RUDRA, w=3.5, shade=0.3)                 # rudraksha armlet
    else:
        p.line([(cx + 200, 600), (cx + 236, 1000)], 70, SKIN, w=5.5, shade=0.5)
    if not bowl:
        p.line([(cx - 200, 600), (cx - 236, 1000)], 70, SKIN, w=5.5, shade=0.5)
    # neck (turns neel), glow of the poison handled by the scene
    p.poly([(cx - 44, cy + 90), (cx + 44, cy + 90), (cx + 50, 530), (cx - 50, 530)], neck, w=5, shade=0.25)
    # rudraksha mala
    for k in range(17):
        a = math.radians(15 + k * 150 / 16)
        p.circle(cx + 118 * math.cos(a), 560 + 190 * math.sin(a), 11, RUDRA, w=2.5, shade=0.35)
    # snake around the neck, head rising at his right shoulder
    p.line(arc(cx, 535, 130, 50, 190, 350, 20), 30, SNAKE, w=4.5, shade=0.4)
    p.line([(cx + 128, 540), (cx + 160, 470), (cx + 150, 420)], 28, SNAKE, w=4.5, shade=0.4)
    p.ellipse((cx + 118, 380, cx + 190, 430), SNAKE, w=4.5, shade=0.35)
    p.circle(cx + 165, 398, 5, INK, w=0, shade=0)
    p.ink_line([(cx + 186, 416), (cx + 204, 420), (cx + 212, 412)], 3, (214, 40, 52))
    # face
    _shiva_face(p, cx, cy, r, mood, blink, neck)
    # jata bun, hair band, crescent moon, Ganga spout
    p.poly(chaikin([(cx - r - 10, cy - 20), (cx - r + 5, cy - r - 30), (cx + r - 5, cy - r - 30), (cx + r + 10, cy - 20),
                    (cx + r * 0.5, cy - r * 0.72), (cx - r * 0.5, cy - r * 0.72)], 2), HAIR, w=5, shade=0.3)
    p.ellipse((cx - 95, cy - r - 120, cx + 95, cy - r + 10), HAIR, w=5, shade=0.4)
    p.ellipse((cx - 62, cy - r - 205, cx + 62, cy - r - 80), HAIR, w=5, shade=0.4)
    p.poly([(cx - 90, cy - r - 20), (cx + 90, cy - r - 20), (cx + 86, cy - r + 2), (cx - 86, cy - r + 2)], GOLD, w=4,
           shade=0.3, hl=0.5)
    moon = arc(cx + 70, cy - r - 120, 50, 50, -60, 160, 18) + arc(cx + 86, cy - r - 132, 40, 40, 160, -60, 18)
    p.poly(moon, (255, 246, 206), w=4, shade=0.25, hl=0.5)
    p.line([(cx - 30, cy - r - 200), (cx - 54, cy - r - 250), (cx - 44, cy - r - 290)], 14, (120, 214, 240), w=3, shade=0.2)
    # bowl of poison held to the lips
    if bowl:
        for sg in (-1, 1):
            p.line([(cx + sg * 210, 590), (cx + sg * 170, 700), (cx + sg * 95, 470)], 70, SKIN, w=5.5, shade=0.5)
        p.poly(arc(cx, 440, 120, 70, 0, 180, 20), (176, 112, 56), w=5, shade=0.4, hl=0.3)
        p.ellipse((cx - 120, 422, cx + 120, 458), (70, 196, 86), w=4.5, shade=0.2, hl=0.6)
        for sg in (-1, 1):
            p.ellipse((cx + sg * 110 - 34, 440, cx + sg * 110 + 34, 500), SKIN, w=4.5, shade=0.3)
    out = _aura(w, h, cx, cy - 50)
    out.alpha_composite(p.image())
    return out


@functools.lru_cache(None)
def trishul():
    w, h = 300, 640
    p = Pen(w, h)
    cx = 150
    p.line([(cx, 120), (cx, 630)], 26, (196, 150, 70), w=4.5, shade=0.4, hl=0.4)       # staff
    p.poly([(cx - 22, 300), (cx + 22, 300), (cx + 22, 380), (cx - 22, 380)], (160, 40, 44), w=4, shade=0.3)   # grip cloth
    # damru tied below the prongs
    p.line([(cx + 12, 200), (cx + 40, 214)], 6, (214, 40, 52), w=2, shade=0)
    p.poly([(cx + 40, 176), (cx + 80, 206), (cx + 40, 236)], (226, 130, 60), w=4, shade=0.3)
    p.poly([(cx + 120, 176), (cx + 80, 206), (cx + 120, 236)], (226, 130, 60), w=4, shade=0.3)
    p.ellipse((cx + 32, 174, cx + 48, 238), (250, 230, 190), w=3.5, shade=0)
    p.ellipse((cx + 112, 174, cx + 128, 238), (250, 230, 190), w=3.5, shade=0)
    # prongs
    for sg in (-1, 1):
        p.poly(chaikin([(cx + sg * 20, 150), (cx + sg * 112, 140), (cx + sg * 132, 60), (cx + sg * 118, 4),
                        (cx + sg * 100, 70), (cx + sg * 80, 104), (cx + sg * 20, 112)], 1), (232, 234, 246), w=5, shade=0.45, hl=0.6)
    p.poly([(cx - 22, 150), (cx + 22, 150), (cx + 18, 50), (cx, 0), (cx - 18, 50)], (232, 234, 246), w=5, shade=0.45, hl=0.6)
    p.poly([(cx - 100, 140), (cx + 100, 140), (cx + 78, 172), (cx - 78, 172)], GOLD, w=5, shade=0.4, hl=0.5)
    p.circle(cx, 156, 18, (214, 40, 52), w=3, shade=0.3, hl=0.6)
    return p.image()


PCOL = [((255, 122, 26), (255, 226, 170), None), ((206, 30, 96), (250, 240, 214), (255, 176, 0)),
        ((19, 163, 168), (246, 242, 230), (224, 32, 42))]
PSKIN = (226, 160, 116)


@functools.lru_cache(maxsize=96)
def pilgrim(k=0, phase=0, wet=False):
    w, h = 328, 608
    p = Pen(w, h)
    top_c, low_c, cap_c = PCOL[k % 3]
    cx = 164
    if wet:   # seen from behind, standing in the lake, hands joined above the head
        p.poly(chaikin([(cx - 70, 250), (cx + 70, 250), (cx + 80, 560), (cx - 80, 560)], 1), top_c, w=5, shade=0.45)
        for sg in (-1, 1):
            p.line([(cx + sg * 64, 270), (cx + sg * 80, 170), (cx + sg * 14, 40)], 30, PSKIN, w=4.5, shade=0.4)
        p.ellipse((cx - 24, 10, cx + 24, 70), PSKIN, w=4, shade=0.3)
        p.circle(cx, 190, 56, (40, 26, 30) if cap_c is None else cap_c, w=5, shade=0.4)
        p.line([(cx - 40, 246), (cx + 40, 246)], 16, PSKIN, w=4, shade=0.2)
        return p.image()
    s = math.sin(phase * math.pi / 4)
    # legs (walking to the right)
    for sg, col in ((-1, low_c), (1, low_c)):
        a = math.radians(18 * s * sg)
        hip = (cx, 380)
        foot = (cx + 150 * math.sin(a), 380 + 190 * math.cos(a))
        p.line([hip, foot], 38, col, w=4.5, shade=0.4)
        p.ellipse((foot[0] - 12, foot[1] - 8, foot[0] + 38, foot[1] + 16), (110, 60, 40), w=4, shade=0.2)
    # back arm swinging, body, front arm with a walking stick
    p.line([(cx - 10, 230), (cx - 10 - 50 * s, 360)], 30, PSKIN, w=4.5, shade=0.4)
    p.poly(chaikin([(cx - 58, 210), (cx + 50, 210), (cx + 64, 410), (cx - 70, 410)], 1), top_c, w=5, shade=0.45, hl=0.3)
    p.poly(chaikin([(cx - 52, 200), (cx - 92, 214), (cx - 100, 330), (cx - 60, 344)], 2), (200, 120, 60), w=4.5, shade=0.35)    # backpack
    p.line([(cx + 82, 150), (cx + 96, 600)], 10, (150, 96, 50), w=3.5, shade=0.2)                                  # stick
    p.line([(cx + 10, 230), (cx + 60 + 20 * s, 320), (cx + 88, 300)], 30, PSKIN, w=4.5, shade=0.4)
    # head (profile, facing right), cap / topi
    p.ellipse((cx - 50, 90, cx + 56, 210), PSKIN, w=5, shade=0.4)
    p.circle(cx + 26, 146, 7, INK, w=0, shade=0)
    p.ink_line([(cx + 30, 182), (cx + 44, 180)], 4)
    if cap_c is None:
        p.poly(chaikin([(cx - 54, 140), (cx - 40, 84), (cx + 40, 80), (cx + 58, 124), (cx + 10, 112)], 1), (40, 26, 30),
               w=4.5, shade=0.3)
    else:
        p.poly([(cx - 56, 126), (cx + 56, 126), (cx + 46, 74), (cx - 46, 74)], cap_c, w=4.5, shade=0.35, hl=0.4)
    return p.image()


if __name__ == '__main__':
    out = Image.new('RGBA', (1700, 1100), (60, 120, 150, 255))
    for i, (m, kw) in enumerate([('calm', {}), ('drink', {'bowl': True}), ('pain', {'blue': 1.0}),
                                 ('fierce', {'arm': True, 'blue': 1.0}), ('smile', {'blue': 1.0})]):
        sp = shiva(m, **kw).resize((340, 486))
        out.alpha_composite(sp, (i * 340, 0))
    out.alpha_composite(trishul().resize((150, 320)), (20, 640))
    for j in range(3):
        out.alpha_composite(pilgrim(j, j * 2), (220 + j * 340, 490))
    out.alpha_composite(pilgrim(1, 0, True), (1250, 490))
    out.save(sys.argv[1] if len(sys.argv) > 1 else 'chars.png')

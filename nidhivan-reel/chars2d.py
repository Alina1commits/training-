"""2D cartoon characters for the Nidhivan reel (look/cartoon2d.py). All return RGBA sprites (cached).
Anchor convention: sprite's bottom-centre = feet on the ground."""
import functools
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'look'))
import numpy as np

from cartoon2d import INK, Pen, arc, chaikin, eye

GOLD, GOLD_D = (246, 192, 56), (214, 150, 40)
KB = (74, 124, 222)          # Krishna blue
HAIR = (44, 26, 40)
PITA = (252, 204, 48)
RED = (214, 38, 60)


def crown(p, cx, top, w, h, feather=True):
    if feather:                                   # peacock feather, tilted
        fx, fy = cx + w * 0.32, top - h * 0.55
        p.line([(cx + w * 0.12, top + h * 0.5), (fx, fy + 40)], 6, (226, 214, 170), w=3)
        P = arc(fx, fy, 46, 74, 0, 360, 30)
        p.poly(P, (34, 150, 88), w=4, shade=0.6)
        p.ellipse((fx - 30, fy - 44, fx + 30, fy + 40), (240, 190, 50), w=0, shade=0.3)
        p.ellipse((fx - 21, fy - 30, fx + 21, fy + 30), (32, 182, 204), w=0, shade=0.3)
        p.ellipse((fx - 12, fy - 17, fx + 12, fy + 17), (26, 38, 140), w=0, shade=0)
    pts = [(cx - w / 2, top + h), (cx - w / 2 + 6, top + h * 0.35), (cx - w * 0.3, top + h * 0.5), (cx - w * 0.16, top),
           (cx, top + h * 0.35), (cx + w * 0.16, top), (cx + w * 0.3, top + h * 0.5), (cx + w / 2 - 6, top + h * 0.35),
           (cx + w / 2, top + h)]
    p.poly(pts, GOLD, w=5, shade=0.5, hl=0.6)
    p.poly([(cx - w / 2 - 4, top + h - 14), (cx + w / 2 + 4, top + h - 14), (cx + w / 2 + 2, top + h + 12),
            (cx - w / 2 - 2, top + h + 12)], GOLD_D, w=4, shade=0.3)
    for k, c in ((-0.28, (30, 170, 120)), (0, RED), (0.28, (30, 170, 120))):
        p.ellipse((cx + w * k - 11, top + h - 10, cx + w * k + 11, top + h + 10), c, w=3, shade=0.3, hl=0.7)


def face(p, cx, cy, r, skin, blink=0.0, look=(0, 0), mouth='smile', blush=True, tilak=True, bindi=False):
    for sg in (-1, 1):                                                               # ears
        p.ellipse((cx + sg * r * 0.98 - 16, cy - 8, cx + sg * r * 0.98 + 16, cy + 34), skin, w=4.5)
    p.ellipse((cx - r, cy - r * 1.02, cx + r, cy + r * 1.05), skin, w=5.5, shade=0.55, size=r * 0.22)
    ey = cy + r * 0.08
    for sg in (-1, 1):
        eye(p, cx + sg * r * 0.4, ey, rx=r * 0.25, ry=r * 0.3, look=look, blink=blink)
        p.ink_line(arc(cx + sg * r * 0.4, ey - r * 0.28, r * 0.25, r * 0.12, 200, 340, 10), 5)
    p.ink_line([(cx - 2, ey + r * 0.22), (cx + 6, ey + r * 0.34), (cx - 4, ey + r * 0.38)], 3.5)
    if blush:
        for sg in (-1, 1):
            p.ellipse((cx + sg * r * 0.62 - 20, ey + r * 0.38, cx + sg * r * 0.62 + 20, ey + r * 0.52), (255, 130, 150),
                      ink=None, w=0, shade=0, alpha=0.45)
    my = cy + r * 0.66
    if mouth == 'smile':
        p.poly(arc(cx, my - 8, r * 0.22, r * 0.17, 0, 180, 14), (190, 48, 72), w=3.5, shade=0.2)
    elif mouth == 'o':
        p.ellipse((cx - 10, my - 10, cx + 10, my + 12), (150, 40, 60), w=3.5, shade=0)
    else:
        p.ink_line(arc(cx, my - 10, r * 0.16, r * 0.1, 20, 160, 10), 4)
    if tilak:
        p.ink_line([(cx - 9, cy - r * 0.32), (cx - 13, cy - r * 0.72)], 5, (255, 250, 240))
        p.ink_line([(cx + 9, cy - r * 0.32), (cx + 13, cy - r * 0.72)], 5, (255, 250, 240))
        p.ink_line([(cx, cy - r * 0.36), (cx, cy - r * 0.66)], 5, RED)
    if bindi:
        p.circle(cx, cy - r * 0.42, 7, RED, w=2, shade=0)


@functools.lru_cache(None)
def krishna(blink=0, flute=True, sway=0):
    """Krishna playing the flute; sprite 720x1340, feet at bottom centre"""
    W_, H_ = 720, 1340
    p = Pen(W_, H_)
    cx = 380
    hy = 330
    r = 112
    # hair falling behind the shoulders
    p.poly(chaikin([(cx - 135, hy - 60), (cx + 135, hy - 60), (cx + 175, hy + 200), (cx + 120, hy + 260),
                    (cx - 120, hy + 260), (cx - 175, hy + 200)], 2), HAIR, w=5, shade=0.4)
    # dhoti (pitambar) flaring to the feet, red sash
    for sg in (-1, 1):
        p.ellipse((cx + sg * 55 - 34, 1270, cx + sg * 55 + 34, 1316), KB, w=4.5)
    p.poly([(cx - 125, 730), (cx + 125, 730), (cx + 175, 1290), (cx - 175, 1290)], PITA, w=5.5, shade=0.5, smooth=1)
    for x in (-60, 0, 60):
        p.ink_line([(cx + x * 0.6, 780), (cx + x * 1.2, 1270)], 3.5, (214, 150, 40))
    p.poly([(cx - 165, 1240), (cx + 165, 1240), (cx + 176, 1292), (cx - 176, 1292)], RED, w=4, shade=0.2)
    # torso
    p.poly(chaikin([(cx - 150, 500), (cx + 150, 500), (cx + 128, 760), (cx - 128, 760)], 2), KB, w=5.5, shade=0.5, hl=0.3)
    p.poly([(cx - 132, 690), (cx + 132, 690), (cx + 136, 745), (cx - 136, 745)], RED, w=4.5, shade=0.3)
    p.poly([(cx - 132, 690), (cx + 132, 690), (cx + 134, 708), (cx - 134, 708)], GOLD, w=0, shade=0)
    # yellow scarf across the chest
    p.poly([(cx - 150, 505), (cx - 95, 500), (cx + 140, 700), (cx + 95, 712)], (255, 150, 40), w=4.5, shade=0.4)
    # neck + necklace + vaijayanti mala
    p.poly([(cx - 34, hy + 90), (cx + 34, hy + 90), (cx + 40, 520), (cx - 40, 520)], (60, 104, 196), w=4.5, shade=0.2)
    for k in range(13):
        a = math.radians(20 + k * 140 / 12)
        p.circle(cx + 62 * math.cos(a), 505 + 34 * math.sin(a), 9, GOLD, w=2.5, shade=0.3)
    flw = [RED, (255, 250, 240), (255, 196, 40), RED, (50, 160, 80)]
    for k in range(22):
        u = k / 21
        a = math.pi * u
        p.circle(cx - 98 * math.cos(a), 520 + 210 * math.sin(a), 15, flw[k % 5], w=3, shade=0.35)
    # arms raised to the flute (his right = viewer's left)
    p.line([(cx - 140, 525), (cx - 215, 640), (cx - 205, 410)], 46, KB, w=5, shade=0.5)
    p.line([(cx + 140, 525), (cx + 120, 650), (cx - 60, 425)], 46, KB, w=5, shade=0.5)
    for (x, y) in ((cx - 210, 470), (cx + 10, 470)):
        p.ellipse((x - 26, y - 12, x + 26, y + 12), GOLD, w=3.5, shade=0.3, hl=0.5)
    for (x, y) in ((cx - 188, 560), (cx + 128, 580)):
        p.ellipse((x - 28, y - 10, x + 28, y + 10), GOLD, w=3.5, shade=0.3)
    # head, hair cap, crown
    face(p, cx, hy, r, KB, blink=blink, look=(-0.4, 0.1), mouth='o' if flute else 'smile')
    p.poly(chaikin([(cx - r - 8, hy - 10), (cx - r + 10, hy - r - 20), (cx + r - 10, hy - r - 20), (cx + r + 8, hy - 10),
                    (cx + r * 0.6, hy - r * 0.62), (cx, hy - r * 0.5), (cx - r * 0.6, hy - r * 0.62)], 2), HAIR, w=5, shade=0.3)
    for sg in (-1, 1):                                                               # makara earrings
        p.ellipse((cx + sg * r - 12, hy + 40, cx + sg * r + 12, hy + 80), GOLD, w=3, shade=0.3, hl=0.6)
    crown(p, cx, hy - r - 72, 200, 110)
    # flute: from the mouth to his right
    if flute:
        fl = [(cx + 10, hy + r * 0.62), (cx - 330, hy + 92)]
        p.line(fl, 22, (206, 150, 72), w=4.5, shade=0.4)
        for u in (0.08, 0.45, 0.6, 0.95):
            x, y = fl[0][0] + (fl[1][0] - fl[0][0]) * u, fl[0][1] + (fl[1][1] - fl[0][1]) * u
            p.ellipse((x - 7, y - 13, x + 7, y + 13), RED, w=2.5, shade=0)
        for u in (0.25, 0.32, 0.39):
            x, y = fl[0][0] + (fl[1][0] - fl[0][0]) * u, fl[0][1] + (fl[1][1] - fl[0][1]) * u
            p.circle(x, y - 1, 3.5, INK, w=0, shade=0)
        p.line([(cx - 330, hy + 92), (cx - 345, hy + 170)], 7, RED, w=2.5, shade=0)
    # hands on the flute (fingers as small bumps)
    for hx in (cx - 205, cx - 60):
        p.ellipse((hx - 34, hy + 62, hx + 34, hy + 112), KB, w=4.5, shade=0.4)
        for k in range(4):
            p.ellipse((hx - 30 + k * 16, hy + 60, hx - 16 + k * 16, hy + 84), KB, w=3, shade=0.2)
    return p.image()


GOPI_COLS = [((40, 170, 120), (255, 160, 40), (255, 120, 170)), ((24, 150, 160), (240, 64, 96), (255, 206, 70)),
             ((246, 128, 24), (44, 124, 210), (255, 230, 130)), ((136, 44, 156), (255, 196, 46), (44, 204, 190)),
             ((34, 130, 76), (234, 44, 76), (255, 156, 64)), ((226, 56, 116), (34, 166, 146), (252, 222, 96))]
SKIN = (236, 170, 128)


@functools.lru_cache(None)
def gopi(k=0, pose=0, blink=0, radha=False):
    """dancing gopi (Radha with radha=True); 8 arm poses; sprite 600x1180"""
    W_, H_ = 600, 1180
    p = Pen(W_, H_)
    leh, choli, dup = ((210, 22, 54), (255, 184, 34), (255, 96, 140)) if radha else GOPI_COLS[k % 6]
    cx, hy, r = 300, 300, 96
    ph = pose * math.pi / 4
    sw = math.sin(ph)
    # braid + dupatta behind
    p.line([(cx + 40, hy + 20), (cx + 70 + 20 * sw, hy + 260), (cx + 60 + 30 * sw, hy + 420)], 30, HAIR, w=4.5, shade=0.3)
    p.poly(chaikin([(cx - 120, hy - 40), (cx + 120, hy - 40), (cx + 190, hy + 330), (cx + 150, hy + 420),
                    (cx - 150, hy + 420), (cx - 190, hy + 330)], 2), dup, w=5, shade=0.45)
    # lehenga swirling
    fl = 40 * sw
    p.poly(chaikin([(cx - 95, 640), (cx + 95, 640), (cx + 235 + fl, 1110), (cx + 120, 1150), (cx, 1135),
                    (cx - 120, 1150), (cx - 235 + fl, 1110)], 2), leh, w=5.5, shade=0.5)
    p.poly(chaikin([(cx - 228 + fl, 1080), (cx + 228 + fl, 1080), (cx + 236 + fl, 1112), (cx + 120, 1152), (cx, 1137),
                    (cx - 120, 1152), (cx - 236 + fl, 1112)], 1), GOLD, w=4, shade=0.3)
    for x in (-110, -40, 40, 110):
        p.ink_line([(cx + x * 0.5, 690), (cx + x * 1.6 + fl * 0.5, 1070)], 3.5, (0, 0, 0), alpha=0.25)
    for sg in (-1, 1):
        p.ellipse((cx + sg * 45 - 28, 1138, cx + sg * 45 + 28, 1172), SKIN, w=4)
    # choli + waist
    p.poly(chaikin([(cx - 115, 470), (cx + 115, 470), (cx + 100, 600), (cx - 100, 600)], 2), choli, w=5, shade=0.45)
    p.poly([(cx - 92, 600), (cx + 92, 600), (cx + 98, 650), (cx - 98, 650)], SKIN, w=4.5, shade=0.3)
    p.poly([(cx - 100, 636), (cx + 100, 636), (cx + 104, 662), (cx - 104, 662)], GOLD, w=3.5, shade=0.2)
    p.poly([(cx - 30, hy + 80), (cx + 30, hy + 80), (cx + 34, 480), (cx - 34, 480)], SKIN, w=4.5, shade=0.25)
    for j in range(9):
        a = math.radians(30 + j * 15)
        p.circle(cx + 46 * math.cos(a), 470 + 26 * math.sin(a), 7, GOLD, w=2, shade=0.2)
    # arms in a dance pose
    for sg in (-1, 1):
        u = 0.5 + 0.5 * math.sin(ph + (0 if sg > 0 else math.pi))
        sh = (cx + sg * 105, 490)
        el = (cx + sg * (190 - 30 * u), 560 - 140 * u)
        hd = (cx + sg * (215 - 120 * u), 600 - 320 * u)
        p.line([sh, el, hd], 34, SKIN, w=4.5, shade=0.45)
        p.ellipse((hd[0] - 22, hd[1] - 30, hd[0] + 22, hd[1] + 22), SKIN, w=4, shade=0.3)
        bx, by = el[0] + (hd[0] - el[0]) * 0.75, el[1] + (hd[1] - el[1]) * 0.75
        p.ellipse((bx - 22, by - 9, bx + 22, by + 9), RED, w=3, shade=0.2)
    face(p, cx, hy, r, SKIN, blink=blink, look=(0, 0), mouth='smile', tilak=False, bindi=True)
    # hair + dupatta edge over the head
    p.poly(chaikin([(cx - r - 6, hy + 10), (cx - r + 6, hy - r - 16), (cx + r - 6, hy - r - 16), (cx + r + 6, hy + 10),
                    (cx + r * 0.55, hy - r * 0.55), (cx, hy - r * 0.42), (cx - r * 0.55, hy - r * 0.55)], 2), HAIR, w=5, shade=0.3)
    p.poly(chaikin([(cx - r - 22, hy + 40), (cx - r - 10, hy - r - 30), (cx, hy - r - 50), (cx + r + 10, hy - r - 30),
                    (cx + r + 22, hy + 40), (cx + r + 2, hy - r * 0.5), (cx, hy - r - 18), (cx - r - 2, hy - r * 0.5)], 2),
           dup, w=5, shade=0.4)
    for sg in (-1, 1):
        p.ellipse((cx + sg * r - 10, hy + 34, cx + sg * r + 10, hy + 62), GOLD, w=3, shade=0.3)
    if radha:
        crown(p, cx, hy - r - 44, 150, 70, feather=False)
    return p.image()


@functools.lru_cache(None)
def haridas(blink=0):
    """old sage seated with a tanpura; sprite 760x820, base at bottom centre"""
    p = Pen(760, 820)
    cx, hy, r = 360, 230, 92
    robe, skin, white = (250, 146, 40), (214, 150, 108), (248, 246, 240)
    p.line([(560, 760), (585, 60)], 26, (176, 104, 52), w=5, shade=0.4)                # tanpura neck
    for k in range(4):
        p.ellipse((568 + k * 6 - 10, 70 + k * 30, 568 + k * 6 + 10, 84 + k * 30), (250, 240, 220), w=2.5, shade=0)
    p.poly(chaikin([(cx - 290, 800), (cx + 300, 800), (cx + 240, 610), (cx - 230, 610)], 2), robe, w=5.5, shade=0.5)
    p.poly(chaikin([(cx - 130, 360), (cx + 130, 360), (cx + 170, 660), (cx - 170, 660)], 2), robe, w=5.5, shade=0.5)
    p.poly([(cx - 110, 370), (cx - 70, 362), (cx + 150, 600), (cx + 110, 620)], (255, 236, 200), w=4, shade=0.3)
    p.circle(585, 690, 115, (200, 120, 60), w=5.5, shade=0.5, hl=0.4)                    # tanpura gourd
    p.line([(cx - 120, 400), (cx - 190, 560), (cx - 40, 640)], 44, robe, w=5, shade=0.4)
    p.line([(cx + 120, 400), (cx + 200, 520), (560, 430)], 44, robe, w=5, shade=0.4)
    p.ellipse((cx - 70, 610, cx - 10, 660), skin, w=4, shade=0.3)
    p.ellipse((535, 405, 590, 455), skin, w=4, shade=0.3)
    face(p, cx, hy, r, skin, blink=blink, look=(0.3, 0.2), mouth='line', blush=False)
    p.poly(chaikin([(cx - 80, hy + 40), (cx + 80, hy + 40), (cx + 60, hy + 200), (cx, hy + 250), (cx - 60, hy + 200)], 2),
           white, w=5, shade=0.35)                                                   # beard
    p.poly(chaikin([(cx - 50, hy + 44), (cx + 50, hy + 44), (cx + 36, hy + 62), (cx - 36, hy + 62)], 1), white, w=3.5, shade=0.2)
    p.poly(chaikin([(cx - r - 6, hy - 10), (cx - r + 10, hy - r - 10), (cx + r - 10, hy - r - 10), (cx + r + 6, hy - 10),
                    (cx + r * 0.5, hy - r * 0.62), (cx - r * 0.5, hy - r * 0.62)], 2), white, w=5, shade=0.3)
    p.circle(cx, hy - r - 18, 30, white, w=4.5, shade=0.3)
    return p.image()


@functools.lru_cache(None)
def bihari(glow=1):
    """the small dark Banke Bihari idol in tribhanga with flute, on a lotus pedestal; sprite 420x700"""
    p = Pen(420, 700)
    cx = 210
    dark = (44, 52, 96)
    p.poly(chaikin([(cx - 170, 690), (cx + 170, 690), (cx + 130, 600), (cx - 130, 600)], 1), (236, 90, 130), w=5, shade=0.4)
    for k in range(7):
        x = cx - 150 + k * 50
        p.poly(chaikin([(x - 26, 620), (x, 560), (x + 26, 620)], 1), (255, 140, 170), w=4, shade=0.3)
    p.poly([(cx - 70, 380), (cx + 70, 380), (cx + 100, 600), (cx - 100, 600)], PITA, w=5, shade=0.45, smooth=1)
    p.poly(chaikin([(cx - 70, 240), (cx + 70, 240), (cx + 60, 390), (cx - 60, 390)], 1), dark, w=5, shade=0.4)
    for k in range(9):
        p.circle(cx - 50 * math.cos(math.pi * k / 8), 260 + 110 * math.sin(math.pi * k / 8), 9, [RED, (255, 250, 240), GOLD][k % 3], w=2.5, shade=0.2)
    p.line([(cx - 70, 260), (cx - 110, 320), (cx - 70, 200)], 30, dark, w=4.5, shade=0.4)
    p.line([(cx + 70, 260), (cx + 60, 330), (cx - 20, 205)], 30, dark, w=4.5, shade=0.4)
    face(p, cx, 150, 62, dark, blink=0, look=(-0.3, 0.1), mouth='o', blush=False)
    p.line([(cx + 5, 195), (cx - 170, 215)], 14, (206, 150, 72), w=3.5, shade=0.3)
    crown(p, cx, 150 - 62 - 53, 120, 66)
    return p.image()


@functools.lru_cache(None)
def monkey(pose=0):
    """hopping monkey facing right; 4 poses; sprite 300x300"""
    p = Pen(300, 300)
    br, fc = (150, 92, 56), (236, 190, 150)
    j = [0, 22, 36, 18][pose % 4]
    y = 170 - j
    p.line([(80, y + 20), (30, y - 40), (50, y - 90)], 14, br, w=4, shade=0.3)              # tail
    for x, a in ((110, -1), (170, 1)):
        p.line([(x, y + 40), (x + a * 14 * (pose % 2), 260 - j * 0.3)], 22, br, w=4, shade=0.3)
    p.ellipse((70, y - 30, 200, y + 70), br, w=5, shade=0.45)
    p.circle(215, y - 40, 52, br, w=5, shade=0.45)
    p.ellipse((205, y - 50, 262, y + 2), fc, w=4, shade=0.25)
    for sg in (-1, 1):
        p.circle(222 + sg * 12 + 10, y - 36, 6, INK, w=0, shade=0)
    p.ink_line(arc(240, y - 16, 12, 6, 10, 170, 8), 3)
    p.circle(178, y - 70, 16, fc, w=3.5, shade=0.2)
    p.line([(170, y + 10), (240 + 10 * (pose % 2), y + 30)], 18, br, w=4, shade=0.3)
    return p.image()


@functools.lru_cache(None)
def bird(pose=0, c=(252, 250, 244)):
    """small flying bird (heron-like), 3 wing poses; sprite 220x160"""
    p = Pen(220, 160)
    a = [-40, 0, 35][pose % 3]
    for sg, sh in ((1, 0.7), (-1, 1.0)):
        p.poly([(110, 80), (40, 80 + a * sh), (90, 95)], c, w=3.5, shade=0.3)
    p.ellipse((70, 70, 160, 100), c, w=3.5, shade=0.3)
    p.circle(165, 72, 16, c, w=3.5, shade=0.2)
    p.poly([(178, 68), (205, 74), (178, 78)], (250, 160, 40), w=2.5, shade=0)
    p.circle(168, 68, 3, INK, w=0, shade=0)
    return p.image()

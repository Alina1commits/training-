"""2D cartoon characters and props for the Kamakhya reel (look/cartoon2d.py), placed on paper-cut sets.
Respectful staging (user's note on the other chat's version): Sati is shown at peace, eyes closed, in Shiva's arms;
the Sudarshan chakra never touches her body on screen: her form dissolves into points of light (the scene does that).
All sprites are RGBA; anchor is the bottom centre unless noted."""
import functools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'look'))
sys.path.insert(1, os.path.join(HERE, '..', 'nidhivan-reel'))

import numpy as np
from PIL import Image

from cartoon2d import INK, Pen, arc, chaikin, eye  # noqa: F401
from chars2d import crown, face

GOLD, GOLD_D = (246, 192, 56), (214, 150, 40)
RED, RED_D = (214, 30, 52), (170, 20, 44)
SKIN = (234, 170, 124)
SHIVA = (92, 156, 232)
VISHNU = (64, 112, 214)
HAIR = (40, 24, 30)
ASH = (250, 248, 240)
TIGER = (246, 150, 36)
SNAKE = (40, 170, 96)
RUDRA = (150, 74, 44)
JABA = (230, 24, 40)          # red hibiscus, Kamakhya's flower
MUGA = (240, 214, 150)        # Assamese muga-silk cream
MARIGOLD = (255, 160, 20)


def brows(p, cx, ey, r, tilt, wd=7):
    """tilt > 0 angry, < 0 sad (inner ends up)"""
    for sg in (-1, 1):
        a = math.radians(tilt) * sg
        x, y = cx + sg * r * 0.4, ey - r * 0.4
        dx, dy = r * 0.2 * math.cos(a), r * 0.2 * math.sin(a)
        p.ink_line([(x - dx, y + dy), (x + dx, y - dy)], wd)


def aura(w, h, cx, cy, R=300, col=(255, 206, 96), ring=True):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    al = np.clip(1.15 - rr / R, 0, 1) ** 1.4 * 190
    if ring:
        al = al + np.exp(-((rr - R * 0.83) / 9) ** 2) * 220
    halo = np.zeros((h, w, 4), np.uint8)
    halo[..., :3] = col
    halo[..., 3] = np.clip(al, 0, 255).astype(np.uint8)
    return Image.fromarray(halo, 'RGBA')


def hibiscus(p, x, y, r=22):
    for k in range(5):
        a = math.radians(k * 72 - 90)
        p.ellipse((x + r * 0.7 * math.cos(a) - r * 0.6, y + r * 0.7 * math.sin(a) - r * 0.6,
                   x + r * 0.7 * math.cos(a) + r * 0.6, y + r * 0.7 * math.sin(a) + r * 0.6), JABA, w=2.5, shade=0.3)
    p.circle(x, y, r * 0.25, (255, 214, 60), w=2, shade=0)


# ------------------------------------------------------------------ Sati (lying peacefully, for Shiva's arms)
@functools.lru_cache(None)
def sati_lying():
    """Sati drawn upright (head at top) then turned so her head rests on the viewer's left; eyes closed, at peace"""
    W_, H_ = 360, 980
    p = Pen(W_, H_)
    cx, hy, r = 180, 120, 82
    # hair falling (towards the ground once turned)
    p.poly(chaikin([(cx - r, hy - 10), (cx - r - 70, hy + 40), (cx - r - 90, hy + 200), (cx - r - 20, hy + 230), (cx - r + 20, hy + 60)], 2),
           HAIR, w=4.5, shade=0.3)
    # saree body (red with gold border), feet
    p.poly(chaikin([(cx - 90, 250), (cx + 90, 250), (cx + 110, 520), (cx + 96, 900), (cx - 96, 900), (cx - 110, 520)], 2),
           RED, w=5, shade=0.45, hl=0.2)
    p.poly(chaikin([(cx - 100, 860), (cx + 100, 860), (cx + 98, 905), (cx - 98, 905)], 1), GOLD, w=4, shade=0.3)
    for k in range(4):
        p.ink_line([(cx - 60 + k * 40, 560), (cx - 70 + k * 46, 860)], 3, (0, 0, 0), alpha=0.2)
    for sg in (-1, 1):
        p.ellipse((cx + sg * 36 - 26, 900, cx + sg * 36 + 26, 960), SKIN, w=4, shade=0.3)
    # pallu across the chest (gold edged)
    p.poly(chaikin([(cx - 95, 260), (cx - 30, 250), (cx + 110, 470), (cx + 60, 500)], 1), (240, 60, 70), w=4.5, shade=0.35)
    p.line([(cx - 30, 252), (cx + 110, 472)], 9, GOLD, w=2.5, shade=0)
    # hands folded on the chest holding a hibiscus
    p.line([(cx - 92, 290), (cx - 100, 400), (cx - 10, 420)], 30, SKIN, w=4, shade=0.4)
    p.line([(cx + 92, 290), (cx + 100, 400), (cx + 10, 420)], 30, SKIN, w=4, shade=0.4)
    p.ellipse((cx - 30, 395, cx + 30, 445), SKIN, w=4, shade=0.3)
    hibiscus(p, cx, 380, 26)
    for sg in (-1, 1):
        p.ellipse((cx + sg * 98 - 20, 352, cx + sg * 98 + 20, 366), GOLD, w=2.5, shade=0.2)
    # neck, necklace
    p.poly([(cx - 26, hy + 70), (cx + 26, hy + 70), (cx + 30, 262), (cx - 30, 262)], SKIN, w=4, shade=0.2)
    for j in range(7):
        a = math.radians(35 + j * 18.3)
        p.circle(cx + 40 * math.cos(a), 250 + 22 * math.sin(a), 6, GOLD, w=2, shade=0.2)
    # face: eyes closed, a faint peaceful smile, bindi, sindoor
    face(p, cx, hy, r, SKIN, blink=1, mouth='flat', tilak=False, bindi=True, blush=True)
    p.poly(chaikin([(cx - r - 4, hy + 10), (cx - r + 6, hy - r - 12), (cx + r - 6, hy - r - 12), (cx + r + 4, hy + 10),
                    (cx + r * 0.55, hy - r * 0.55), (cx, hy - r * 0.45), (cx - r * 0.55, hy - r * 0.55)], 2), HAIR, w=4.5, shade=0.3)
    p.ink_line([(cx, hy - r * 0.5), (cx, hy - r * 0.95)], 6, RED)                                     # sindoor parting
    for sg in (-1, 1):
        p.ellipse((cx + sg * r - 8, hy + 26, cx + sg * r + 8, hy + 50), GOLD, w=2.5, shade=0.3)
    p.poly(chaikin([(cx - 70, hy - r - 6), (cx + 70, hy - r - 6), (cx + 48, hy - r - 40), (cx - 48, hy - r - 40)], 1), GOLD,
           w=3.5, shade=0.3, hl=0.5)                                                                     # small crown
    im = p.image()
    return im.rotate(84, resample=Image.BICUBIC, expand=True)


# ------------------------------------------------------------------ Shiva, grieving, carrying Sati
def _grief_face(p, cx, cy, r, blink, look_up=False):
    for sg in (-1, 1):
        p.ellipse((cx + sg * r * 0.97 - 17, cy - 6, cx + sg * r * 0.97 + 17, cy + 38), SHIVA, w=4.5)
        p.ellipse((cx + sg * r - 15, cy + 40, cx + sg * r + 15, cy + 84), GOLD, w=3.5, shade=0.35, hl=0.6)
    p.ellipse((cx - r, cy - r * 1.04, cx + r, cy + r * 1.06), SHIVA, w=5.5, shade=0.5, size=r * 0.2)
    ey = cy + r * 0.12
    for sg in (-1, 1):
        ex = cx + sg * r * 0.4
        if blink > 0.5:
            p.ink_line(arc(ex, ey + 4, r * 0.22, r * 0.12, 200, 340, 12), 5.5)
        else:   # sad eyes looking down, heavy upper lids
            eye(p, ex, ey, rx=r * 0.23, ry=r * 0.27, look=(0, 0.6), lash=False)
            p.poly(arc(ex, ey, r * 0.26, r * 0.3, 180, 360, 16) + [(ex + r * 0.26, ey - 2), (ex - r * 0.26, ey - 2)],
                   SHIVA, w=4.5, shade=0)
        # tear trail
        p.poly([(ex + sg * 8, ey + r * 0.3), (ex + sg * 8 + 9, ey + r * 0.5), (ex + sg * 8, ey + r * 0.6),
                (ex + sg * 8 - 9, ey + r * 0.5)], (190, 236, 252), w=3, shade=0.2, smooth=1)
    brows(p, cx, ey, r, -20, 8)
    for k in range(3):
        y = cy - r * 0.8 + k * 15
        p.ink_line([(cx - r * 0.5, y + 4), (cx, y), (cx + r * 0.5, y + 4)], 6, ASH)
    p.ellipse((cx - 9, cy - r * 0.58, cx + 9, cy - r * 0.32), (214, 40, 52), w=3, shade=0)
    p.ink_line([(cx - 2, ey + r * 0.22), (cx + 8, ey + r * 0.36), (cx - 4, ey + r * 0.4)], 4)
    my = cy + r * 0.7
    p.ink_line(arc(cx, my + 8, r * 0.2, r * 0.1, 200, 340, 12), 5.5)                                   # down-turned mouth


@functools.lru_cache(maxsize=32)
def shiva_carry(blink=0):
    """Shiva walking in grief with Sati in his arms, 980x1240 (cropped at the waist line at the bottom)"""
    W_, H_ = 980, 1240
    p = Pen(W_, H_)
    cx, cy, r = 490, 300, 124
    # jata flying behind (he wanders the worlds)
    p.poly(chaikin([(cx - 150, cy - 70), (cx + 150, cy - 70), (cx + 320, cy + 80), (cx + 380, cy + 200), (cx + 200, cy + 330),
                    (cx - 160, cy + 360), (cx - 210, cy + 240)], 2), HAIR, w=5.5, shade=0.4)
    # body
    p.poly(chaikin([(cx - 215, 600), (cx - 150, 510), (cx + 150, 510), (cx + 215, 600), (cx + 180, 760),
                    (cx + 170, 1250), (cx - 170, 1250), (cx - 180, 760)], 2), SHIVA, w=5.5, shade=0.5, hl=0.25)
    p.poly([(cx - 182, 1040), (cx + 182, 1040), (cx + 196, 1250), (cx - 196, 1250)], TIGER, w=5, shade=0.35)
    for k in range(7):
        x = cx - 150 + k * 48
        p.poly([(x, 1052), (x + 18, 1052), (x + 4, 1120)], (60, 30, 20), w=0, shade=0)
    p.poly([(cx - 44, cy + 90), (cx + 44, cy + 90), (cx + 50, 520), (cx - 50, 520)], (52, 80, 176), w=5, shade=0.25)
    for k in range(17):
        a = math.radians(15 + k * 150 / 16)
        p.circle(cx + 118 * math.cos(a), 552 + 150 * math.sin(a), 11, RUDRA, w=2.5, shade=0.35)
    p.line(arc(cx, 525, 130, 50, 190, 350, 20), 28, SNAKE, w=4.5, shade=0.4)
    # upper arms down to the elbows, forearms forward under Sati
    for sg in (-1, 1):
        p.line([(cx + sg * 200, 590), (cx + sg * 280, 720), (cx + sg * 220, 800)], 70, SHIVA, w=5.5, shade=0.5)
        p.ellipse((cx + sg * 250 - 34, 650, cx + sg * 250 + 34, 682), RUDRA, w=3.5, shade=0.3)
    # Sati across his arms
    s = sati_lying()
    s = s.resize((int(s.width * 0.93), int(s.height * 0.93)), Image.LANCZOS)
    sx, sy = cx - s.width // 2 + 10, 560
    body = p.image()
    body.alpha_composite(s, (sx, sy))
    # hands over her (second pen layer)
    q = Pen(W_, H_)
    for sg, hx, hy_ in ((-1, cx - 150, 810), (1, cx + 220, 810)):
        q.ellipse((hx - 44, hy_ - 36, hx + 44, hy_ + 36), SHIVA, w=5, shade=0.4)
        for k in range(3):
            q.ellipse((hx - 36 + k * 24, hy_ - 52, hx - 14 + k * 24, hy_ - 18), SHIVA, w=3.5, shade=0.2)
    # face (head bowed towards her)
    _grief_face(q, cx, cy, r, blink)
    q.poly(chaikin([(cx - r - 10, cy - 20), (cx - r + 5, cy - r - 30), (cx + r - 5, cy - r - 30), (cx + r + 10, cy - 20),
                    (cx + r * 0.5, cy - r * 0.72), (cx - r * 0.5, cy - r * 0.72)], 2), HAIR, w=5, shade=0.3)
    q.ellipse((cx - 95, cy - r - 120, cx + 95, cy - r + 10), HAIR, w=5, shade=0.4)
    q.ellipse((cx - 62, cy - r - 200, cx + 62, cy - r - 80), HAIR, w=5, shade=0.4)
    q.poly([(cx - 90, cy - r - 20), (cx + 90, cy - r - 20), (cx + 86, cy - r + 2), (cx - 86, cy - r + 2)], GOLD, w=4,
           shade=0.3, hl=0.5)
    moon = arc(cx + 70, cy - r - 120, 50, 50, -60, 160, 18) + arc(cx + 86, cy - r - 132, 40, 40, 160, -60, 18)
    q.poly(moon, (255, 246, 206), w=4, shade=0.25, hl=0.5)
    body.alpha_composite(q.image())
    out = aura(W_, H_, cx, cy + 60, R=360, col=(150, 190, 255))
    out.alpha_composite(body)
    return out


# ------------------------------------------------------------------ Vishnu with the Sudarshan chakra
@functools.lru_cache(maxsize=16)
def vishnu(blink=0):
    """Vishnu, four arms; the upper right hand is raised (the scene draws the spinning chakra at CHAKRA_AT). 900x1300"""
    W_, H_ = 900, 1300
    p = Pen(W_, H_)
    cx, hy, r = 450, 330, 112
    PITA = (252, 204, 48)
    # back arms: conch (viewer's right, his left) and the raised hand for the chakra (viewer's left)
    p.line([(cx - 150, 540), (cx - 290, 470), (cx - 300, 300)], 44, VISHNU, w=5, shade=0.5)
    p.ellipse((cx - 335, 240, cx - 265, 310), VISHNU, w=4.5, shade=0.35)
    p.line([(cx + 150, 540), (cx + 290, 470), (cx + 300, 330)], 44, VISHNU, w=5, shade=0.5)
    p.poly(chaikin([(cx + 260, 300), (cx + 340, 270), (cx + 370, 330), (cx + 330, 380), (cx + 270, 360)], 2), (252, 248, 236),
           w=4.5, shade=0.35, hl=0.5)                                                                     # shankha
    p.ink_line(arc(cx + 318, 326, 26, 20, 200, 470, 18), 3, (200, 170, 140))
    # pitambar + sash
    for sg in (-1, 1):
        p.ellipse((cx + sg * 55 - 34, 1230, cx + sg * 55 + 34, 1280), VISHNU, w=4.5)
    p.poly([(cx - 125, 730), (cx + 125, 730), (cx + 175, 1250), (cx - 175, 1250)], PITA, w=5.5, shade=0.5, smooth=1)
    for x in (-60, 0, 60):
        p.ink_line([(cx + x * 0.6, 780), (cx + x * 1.2, 1230)], 3.5, GOLD_D)
    p.poly([(cx - 165, 1200), (cx + 165, 1200), (cx + 176, 1252), (cx - 176, 1252)], RED, w=4, shade=0.2)
    # torso
    p.poly(chaikin([(cx - 150, 500), (cx + 150, 500), (cx + 128, 760), (cx - 128, 760)], 2), VISHNU, w=5.5, shade=0.5, hl=0.3)
    p.poly([(cx - 132, 690), (cx + 132, 690), (cx + 136, 745), (cx - 136, 745)], RED, w=4.5, shade=0.3)
    p.poly([(cx - 132, 690), (cx + 132, 690), (cx + 134, 708), (cx - 134, 708)], GOLD, w=0, shade=0)
    p.poly([(cx - 34, hy + 90), (cx + 34, hy + 90), (cx + 40, 520), (cx - 40, 520)], (50, 92, 190), w=4.5, shade=0.2)
    for k in range(13):
        a = math.radians(20 + k * 140 / 12)
        p.circle(cx + 62 * math.cos(a), 505 + 34 * math.sin(a), 9, GOLD, w=2.5, shade=0.3)
    flw = [RED, (255, 250, 240), MARIGOLD, RED, (50, 160, 80)]
    for k in range(22):
        a = math.pi * k / 21
        p.circle(cx - 98 * math.cos(a), 520 + 210 * math.sin(a), 15, flw[k % 5], w=3, shade=0.35)
    # front arms: abhaya (blessing) hand + lotus
    p.line([(cx - 140, 525), (cx - 200, 650), (cx - 150, 600)], 46, VISHNU, w=5, shade=0.5)
    p.poly(chaikin([(cx - 180, 520), (cx - 120, 520), (cx - 116, 600), (cx - 184, 600)], 2), VISHNU, w=4.5, shade=0.3)
    p.line([(cx + 140, 525), (cx + 200, 660), (cx + 170, 760)], 46, VISHNU, w=5, shade=0.5)
    for k in range(5):
        a = math.radians(-160 + k * 35)
        p.ellipse((cx + 180 + 32 * math.cos(a) - 18, 790 + 32 * math.sin(a) - 26, cx + 180 + 32 * math.cos(a) + 18,
                   790 + 32 * math.sin(a) + 26), (255, 150, 180), w=3, shade=0.3)
    p.ellipse((cx + 150, 770, cx + 210, 810), VISHNU, w=4, shade=0.3)
    for (x, y) in ((cx - 190, 600), (cx + 195, 640), (cx - 290, 400), (cx + 290, 420)):
        p.ellipse((x - 26, y - 10, x + 26, y + 10), GOLD, w=3.5, shade=0.3, hl=0.5)
    # head: determined look up at the chakra
    face(p, cx, hy, r, VISHNU, blink=blink, look=(-0.6, -0.6), mouth='flat', blush=False, tilak=True)
    brows(p, cx, hy + r * 0.08, r, 10)
    p.poly(chaikin([(cx - r - 8, hy - 10), (cx - r + 10, hy - r - 20), (cx + r - 10, hy - r - 20), (cx + r + 8, hy - 10),
                    (cx + r * 0.6, hy - r * 0.62), (cx, hy - r * 0.5), (cx - r * 0.6, hy - r * 0.62)], 2), HAIR, w=5, shade=0.3)
    for sg in (-1, 1):
        p.ellipse((cx + sg * r - 12, hy + 40, cx + sg * r + 12, hy + 80), GOLD, w=3, shade=0.3, hl=0.6)
    crown(p, cx, hy - r - 110, 210, 150, feather=False)
    out = aura(W_, H_, cx, hy + 40, R=330)
    out.alpha_composite(p.image())
    return out


CHAKRA_AT = (450 - 300, 205)      # where vishnu()'s raised finger holds the chakra (sprite coords)


@functools.lru_cache(maxsize=64)
def chakra(step=0):
    """Sudarshan chakra, 300x300, centred; step 0..7 rotates it"""
    p = Pen(300, 300)
    c = 150
    p.glow(c, c, 150, (255, 210, 100), 0.9)
    rot = step * 45 / 8
    pts = []
    for k in range(24):
        a = math.radians(rot + k * 15)
        rr = 128 if k % 2 == 0 else 96
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    p.poly(pts, GOLD, w=4, shade=0.35, hl=0.6)
    p.circle(c, c, 82, (255, 220, 90), w=4, shade=0.3)
    for k in range(8):
        a = math.radians(rot * 2 + k * 45)
        p.line([(c, c), (c + 76 * math.cos(a), c + 76 * math.sin(a))], 10, (255, 130, 40), w=2.5, shade=0)
    p.circle(c, c, 26, RED, w=3.5, shade=0.3, hl=0.6)
    return p.image()


# ------------------------------------------------------------------ Maa Kamakhya (divine presence, hook + end)
@functools.lru_cache(maxsize=16)
def devi(blink=0, smile=True):
    """Maa Kamakhya as a radiant goddess bust (shown in visions only: the temple has no idol), 900x1100"""
    W_, H_ = 900, 1100
    p = Pen(W_, H_)
    cx, hy, r = 450, 360, 126
    p.poly(chaikin([(cx - r - 20, hy - 20), (cx + r + 20, hy - 20), (cx + r + 70, hy + 400), (cx - r - 70, hy + 400)], 2),
           HAIR, w=5, shade=0.3)
    # red silk + gold
    p.poly(chaikin([(cx - 260, 1110), (cx - 230, 650), (cx - 140, 540), (cx + 140, 540), (cx + 230, 650), (cx + 260, 1110)], 2),
           RED, w=6, shade=0.45, hl=0.25)
    p.poly(chaikin([(cx - 240, 560), (cx - 120, 540), (cx + 230, 1000), (cx + 130, 1100)], 1), (236, 56, 72), w=5, shade=0.35)
    p.line([(cx - 120, 542), (cx + 230, 1000)], 14, GOLD, w=3, shade=0.2, hl=0.5)
    p.poly([(cx - 34, hy + 96), (cx + 34, hy + 96), (cx + 38, 560), (cx - 38, 560)], SKIN, w=4.5, shade=0.25)
    for j in range(13):
        a = math.radians(25 + j * 130 / 12)
        p.circle(cx + 74 * math.cos(a), 540 + 50 * math.sin(a), 10, GOLD, w=2.5, shade=0.25, hl=0.5)
    for j in range(17):                                                               # hibiscus garland
        a = math.radians(10 + j * 160 / 16)
        hibiscus(p, cx + 150 * math.cos(a), 560 + 300 * math.sin(a), 20)
    # hands: abhaya (blessing) and varada with a lotus
    p.line([(cx - 200, 620), (cx - 260, 800), (cx - 200, 760)], 46, SKIN, w=5, shade=0.45)
    p.poly(chaikin([(cx - 232, 660), (cx - 170, 660), (cx - 166, 750), (cx - 236, 750)], 2), SKIN, w=4.5, shade=0.3)
    p.circle(cx - 200, 712, 9, RED, w=0, shade=0)
    p.line([(cx + 200, 620), (cx + 260, 820), (cx + 220, 900)], 46, SKIN, w=5, shade=0.45)
    for k in range(6):
        a = math.radians(-170 + k * 32)
        p.ellipse((cx + 225 + 40 * math.cos(a) - 20, 900 + 40 * math.sin(a) - 30, cx + 225 + 40 * math.cos(a) + 20,
                   900 + 40 * math.sin(a) + 30), (255, 140, 170), w=3, shade=0.3)
    for (x, y) in ((cx - 245, 770), (cx + 255, 800)):
        p.ellipse((x - 28, y - 11, x + 28, y + 11), GOLD, w=3.5, shade=0.3, hl=0.5)
    face(p, cx, hy, r, SKIN, blink=blink, look=(0, 0), mouth='smile' if smile else 'flat', tilak=False, bindi=False)
    brows(p, cx, hy + r * 0.08, r, 0, 6)
    p.circle(cx, hy - r * 0.42, 12, RED, w=2.5, shade=0)                                    # big red bindi
    p.ellipse((cx - 7, hy - r * 0.36 - 40, cx + 7, hy - r * 0.36 - 18), (255, 200, 60), w=2, shade=0)  # third-eye mark
    p.poly(chaikin([(cx - r - 4, hy + 10), (cx - r + 6, hy - r - 14), (cx + r - 6, hy - r - 14), (cx + r + 4, hy + 10),
                    (cx + r * 0.55, hy - r * 0.55), (cx, hy - r * 0.45), (cx - r * 0.55, hy - r * 0.55)], 2), HAIR, w=5, shade=0.3)
    p.ink_line([(cx, hy - r * 0.5), (cx, hy - r * 0.98)], 7, RED)
    for sg in (-1, 1):
        p.ellipse((cx + sg * r - 14, hy + 36, cx + sg * r + 14, hy + 80), GOLD, w=3, shade=0.3, hl=0.6)
        hibiscus(p, cx + sg * (r + 20), hy - r * 0.3, 22)
    crown(p, cx, hy - r - 118, 250, 150, feather=False)
    out = aura(W_, H_, cx, hy + 20, R=380)
    out.alpha_composite(p.image())
    return out


# ------------------------------------------------------------------ devotees, priest, props
DCOL = [('w', MUGA, RED), ('m', (250, 246, 236), RED), ('w', (252, 236, 200), (30, 120, 90)), ('m', (250, 246, 236), (214, 120, 20)),
        ('w', (250, 214, 120), RED)]


@functools.lru_cache(maxsize=64)
def devotee(k=0, blink=0, joy=False):
    """Assamese devotee, hands joined: women in mekhela chador, men in dhoti with a gamosa. 420x900"""
    W_, H_ = 420, 900
    p = Pen(W_, H_)
    kind, cloth, edge = DCOL[k % len(DCOL)]
    cx, hy, r = 210, 170, 82
    skin = ((222, 160, 116), (204, 140, 100), (236, 178, 134))[k % 3]
    if kind == 'w':
        p.poly(chaikin([(cx - r - 6, hy), (cx + r + 6, hy), (cx + r + 20, hy + 260), (cx - r - 20, hy + 260)], 2), HAIR, w=4.5, shade=0.3)
        p.poly(chaikin([(cx - 100, 300), (cx + 100, 300), (cx + 130, 880), (cx - 130, 880)], 2), cloth, w=5, shade=0.45)
        for y in (520, 800):                                                  # woven red motifs of the mekhela
            p.poly([(cx - 120, y), (cx + 120, y), (cx + 124, y + 34), (cx - 124, y + 34)], edge, w=3, shade=0.2)
            for j in range(6):
                x = cx - 100 + j * 40
                p.poly([(x, y + 6), (x + 12, y + 17), (x, y + 28), (x - 12, y + 17)], GOLD, w=0, shade=0)
        p.poly(chaikin([(cx - 104, 300), (cx - 30, 290), (cx + 120, 520), (cx + 70, 560)], 1), cloth, w=4.5, shade=0.35)
        p.line([(cx - 30, 292), (cx + 120, 522)], 12, edge, w=2.5, shade=0)
    else:
        p.poly(chaikin([(cx - 100, 300), (cx + 100, 300), (cx + 110, 560), (cx - 110, 560)], 2), skin, w=5, shade=0.45)
        p.poly(chaikin([(cx - 110, 540), (cx + 110, 540), (cx + 120, 880), (cx - 120, 880)], 2), cloth, w=5, shade=0.4)
        p.ink_line([(cx, 560), (cx - 10, 870)], 3, (0, 0, 0), alpha=0.25)
        p.poly(chaikin([(cx - 104, 300), (cx - 50, 296), (cx - 10, 420), (cx - 70, 440)], 1), (252, 250, 244), w=4, shade=0.3)
        p.poly(chaikin([(cx + 104, 300), (cx + 50, 296), (cx + 10, 420), (cx + 70, 440)], 1), (252, 250, 244), w=4, shade=0.3)
        for sg in (-1, 1):
            p.line([(cx + sg * 60, 420), (cx + sg * 20, 436)], 8, edge, w=2, shade=0)
    p.poly([(cx - 24, hy + 70), (cx + 24, hy + 70), (cx + 28, 310), (cx - 28, 310)], skin, w=4, shade=0.2)
    # hands joined in pranam
    for sg in (-1, 1):
        p.line([(cx + sg * 95, 320), (cx + sg * 110, 450), (cx + sg * 14, 420)], 32, skin if kind == 'm' else cloth, w=4, shade=0.4)
    p.poly([(cx - 22, 430), (cx, 340), (cx + 22, 430)], skin, w=4, shade=0.3)
    face(p, cx, hy, r, skin, blink=blink, mouth='smile' if joy else 'flat', tilak=(kind == 'm'), bindi=(kind == 'w'))
    if kind == 'w':
        p.poly(chaikin([(cx - r - 4, hy + 10), (cx - r + 6, hy - r - 12), (cx + r - 6, hy - r - 12), (cx + r + 4, hy + 10),
                        (cx + r * 0.55, hy - r * 0.55), (cx, hy - r * 0.45), (cx - r * 0.55, hy - r * 0.55)], 2), HAIR, w=4.5, shade=0.3)
        p.ink_line([(cx, hy - r * 0.5), (cx, hy - r * 0.95)], 6, RED)
        p.ellipse((cx + r - 30, hy - r * 0.8, cx + r + 10, hy - r * 0.4), JABA, w=3, shade=0.3)
    else:
        p.poly(chaikin([(cx - r - 2, hy - 6), (cx - r + 10, hy - r - 6), (cx + r - 10, hy - r - 6), (cx + r + 2, hy - 6),
                        (cx, hy - r * 0.6)], 2), HAIR, w=4.5, shade=0.3)
    return p.image()


@functools.lru_cache(maxsize=16)
def priest(blink=0, give=1):
    """temple priest in a dhoti with a red tilak, holding out the red cloth (angabastra) with both hands. 560x980"""
    W_, H_ = 560, 980
    p = Pen(W_, H_)
    cx, hy, r = 280, 190, 90
    skin = (210, 146, 104)
    p.poly(chaikin([(cx - 120, 320), (cx + 120, 320), (cx + 130, 600), (cx - 130, 600)], 2), skin, w=5, shade=0.45)
    p.poly(chaikin([(cx - 130, 580), (cx + 130, 580), (cx + 140, 970), (cx - 140, 970)], 2), (250, 244, 228), w=5, shade=0.4)
    p.poly(chaikin([(cx - 134, 930), (cx + 134, 930), (cx + 140, 972), (cx - 140, 972)], 1), RED, w=4, shade=0.2)
    p.poly(chaikin([(cx - 124, 320), (cx - 60, 316), (cx + 120, 560), (cx + 70, 590)], 1), (230, 60, 40), w=4.5, shade=0.35)  # red shawl
    p.ink_line([(cx - 90, 330), (cx + 110, 590)], 4, ASH)                                                              # janeu
    for k in range(15):
        a = math.radians(20 + k * 140 / 14)
        p.circle(cx + 70 * math.cos(a), 330 + 90 * math.sin(a), 8, RUDRA, w=2, shade=0.3)
    p.poly([(cx - 28, hy + 76), (cx + 28, hy + 76), (cx + 32, 330), (cx - 32, 330)], skin, w=4, shade=0.2)
    if give:
        for sg in (-1, 1):
            p.line([(cx + sg * 115, 350), (cx + sg * 140, 470), (cx + sg * 70, 520)], 38, skin, w=4.5, shade=0.4)
        cl = cloth()
        img = p.image()
        img.alpha_composite(cl.resize((300, int(cl.height * 300 / cl.width))), (cx - 150, 470))
        q = Pen(W_, H_)
        for sg in (-1, 1):
            q.ellipse((cx + sg * 80 - 30, 490, cx + sg * 80 + 30, 540), skin, w=4, shade=0.3)
    else:
        img = None
        q = p
        for sg in (-1, 1):
            q.line([(cx + sg * 115, 350), (cx + sg * 150, 500), (cx + sg * 130, 600)], 38, skin, w=4.5, shade=0.4)
    face(q, cx, hy, r, skin, blink=blink, mouth='smile', blush=False, tilak=False)
    q.ink_line([(cx, hy - r * 0.3), (cx, hy - r * 0.85)], 14, RED)                                                 # long red tilak
    q.poly(chaikin([(cx - r, hy - 20), (cx - r + 10, hy - r - 2), (cx + r - 10, hy - r - 2), (cx + r, hy - 20), (cx, hy - r * 0.75)], 2),
           (40, 30, 30), w=4, shade=0.3)
    if img is None:
        return q.image()
    img.alpha_composite(q.image())
    return img


@functools.lru_cache(None)
def cloth():
    """folded red angabastra with a gold border, 420x200"""
    p = Pen(420, 200)
    p.glow(210, 100, 200, (255, 160, 120), 0.4)
    p.poly(chaikin([(20, 60), (400, 40), (410, 150), (30, 175)], 1), RED, w=5, shade=0.45, hl=0.35)
    p.line([(26, 150), (406, 128)], 16, GOLD, w=3, shade=0.2, hl=0.5)
    for k in range(5):
        p.ink_line([(70 + k * 70, 60), (80 + k * 68, 150)], 3, (0, 0, 0), alpha=0.18)
    return p.image()


@functools.lru_cache(maxsize=8)
def shila(red=0.0):
    """the sanctum stone (no idol): a dark rock covered in red silk and hibiscus, spring water flowing around it.
    red 0..1 tints the water (belief, Ambubachi). 900x560"""
    p = Pen(900, 560)
    water = tuple(int(a + (b - a) * red) for a, b in zip((90, 196, 232), (210, 40, 60)))
    p.poly(chaikin([(20, 420), (880, 420), (890, 520), (10, 540)], 2), (110, 96, 92), w=5, shade=0.5)          # stone floor
    p.poly(chaikin([(60, 450), (840, 440), (820, 510), (80, 515)], 2), water, w=4, shade=0.2, hl=0.6)          # water channel
    p.poly(chaikin([(180, 450), (240, 300), (380, 230), (520, 230), (660, 300), (720, 450)], 2), (84, 70, 70), w=5.5,
           shade=0.55, hl=0.3)                                                                                   # the rock
    p.poly(chaikin([(250, 380), (330, 262), (450, 236), (570, 262), (650, 380), (560, 420), (340, 420)], 2), RED, w=5,
           shade=0.4, hl=0.35)                                                                                   # red silk over it
    p.line(chaikin([(260, 384), (340, 300), (450, 280), (560, 300), (640, 384)], 2, closed=False), 12, GOLD, w=2.5, shade=0)
    for x, y in ((330, 300), (450, 262), (570, 300), (390, 360), (510, 360), (450, 320)):
        hibiscus(p, x, y, 24)
    for k in range(14):                                                                     # marigold garland on the edge
        u = k / 13
        p.circle(230 + 440 * u, 430 - 34 * math.sin(math.pi * u), 13, MARIGOLD, w=2.5, shade=0.3)
    for x in (120, 780):                                                                    # diyas
        p.poly(chaikin([(x - 44, 400), (x + 44, 400), (x + 30, 436), (x - 30, 436)], 1), (200, 110, 50), w=4, shade=0.3)
        p.poly([(x - 10, 398), (x, 350), (x + 10, 398)], (255, 210, 80), w=2.5, shade=0, smooth=1)
        p.glow(x, 370, 80, (255, 200, 90), 0.9)
    for k in range(6):                                                                      # ripples / glints
        p.ink_line([(110 + k * 120, 474 + (k % 2) * 14), (160 + k * 120, 474 + (k % 2) * 14)], 4, (240, 250, 255), alpha=0.7)
    return p.image()


@functools.lru_cache(None)
def diya():
    p = Pen(160, 140)
    p.glow(80, 50, 80, (255, 200, 90), 1.0)
    p.poly(chaikin([(20, 90), (140, 90), (110, 130), (50, 130)], 1), (200, 110, 50), w=4, shade=0.3)
    p.poly([(68, 90), (80, 30), (92, 90)], (255, 210, 80), w=2.5, shade=0, smooth=1)
    return p.image()


if __name__ == '__main__':
    ims = [shiva_carry(), vishnu(), devi(), devotee(0), devotee(1), devotee(2, joy=True), priest(), shila(), shila(1.0)]
    sh = Image.new('RGBA', (sum(i.width for i in ims) - 40 * len(ims), 1320), (60, 50, 90, 255))
    x = 0
    for im in ims:
        sh.alpha_composite(im, (x, 1320 - im.height))
        x += im.width - 40
    sh.alpha_composite(chakra(), (980 - 40 + CHAKRA_AT[0] - 150, 1320 - 1300 + CHAKRA_AT[1] - 150))
    sh.convert('RGB').resize((sh.width // 3, sh.height // 3)).save(sys.argv[1])

"""2D cartoon characters and props for the Tanot Mata redo (look/cartoon2d.py), placed on paper-cut desert sets.
All sprites are RGBA; anchor is the bottom centre unless noted."""
import functools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'look'))
sys.path.insert(1, os.path.join(HERE, '..', 'nidhivan-reel'))

from cartoon2d import INK, Pen, arc, chaikin, eye  # noqa: F401
from chars2d import crown, face

GOLD, GOLD_D = (246, 192, 56), (214, 150, 40)
SKIN = (206, 140, 96)
SKIN2 = (226, 164, 118)
OLIVE, OLIVE_D = (104, 128, 62), (78, 98, 44)
RED = (214, 38, 60)
SAFFRON = (250, 140, 30)
HAIR = (40, 26, 22)


def _brows(p, cx, ey, r, tilt=0):
    for sg in (-1, 1):
        a = math.radians(tilt) * sg
        x = cx + sg * r * 0.4
        y = ey - r * 0.36
        p.ink_line([(x - 20 * math.cos(a), y + 20 * math.sin(a)), (x + 20 * math.cos(a), y - 20 * math.sin(a))], 7)


@functools.lru_cache(None)
def jawan(pose=0, k=0, blink=0):
    """BSF jawan, 520x1180. pose 0 stand, 1 salute (right hand to brow), 2 aarti (thali with diya held in front)"""
    W_, H_ = 520, 1180
    p = Pen(W_, H_)
    cx, hy, r = 260, 250, 92
    skin = (SKIN, SKIN2)[k % 2]
    # legs + boots
    for sg in (-1, 1):
        p.line([(cx + sg * 42, 700), (cx + sg * 52, 1100)], 66, OLIVE_D, w=5, shade=0.45)
        p.ellipse((cx + sg * 52 - 48, 1090, cx + sg * 52 + 52, 1160), (44, 34, 28), w=4.5, shade=0.3, hl=0.3)
    # shirt
    p.poly(chaikin([(cx - 125, 400), (cx + 125, 400), (cx + 120, 730), (cx - 120, 730)], 2), OLIVE, w=5.5, shade=0.5, hl=0.2)
    for sg in (-1, 1):   # pockets + shoulder flashes
        p.poly([(cx + sg * 30, 470), (cx + sg * 90, 470), (cx + sg * 90, 540), (cx + sg * 30, 540)], OLIVE_D, w=3.5, shade=0)
        p.poly([(cx + sg * 80, 404), (cx + sg * 125, 404), (cx + sg * 125, 424), (cx + sg * 80, 424)], (40, 60, 140), w=3, shade=0)
    p.ink_line([(cx, 420), (cx, 700)], 4, OLIVE_D)
    p.poly([(cx - 122, 690), (cx + 122, 690), (cx + 124, 724), (cx - 124, 724)], (70, 54, 34), w=4, shade=0.2)   # belt
    p.poly([(cx - 20, 692), (cx + 20, 692), (cx + 20, 722), (cx - 20, 722)], GOLD, w=3, shade=0.2, hl=0.5)
    # arms
    if pose == 1:
        p.line([(cx - 110, 430), (cx - 150, 560), (cx - 130, 690)], 48, OLIVE, w=5, shade=0.45)
        p.ellipse((cx - 158, 670, cx - 104, 724), skin, w=4, shade=0.3)
        p.line([(cx + 110, 430), (cx + 190, 330), (cx + 80, hy - 40)], 48, OLIVE, w=5, shade=0.45)
        p.poly([(cx + 40, hy - 80), (cx + 110, hy - 70), (cx + 112, hy - 30), (cx + 44, hy - 36)], skin, w=4, shade=0.3)
    elif pose == 2:
        for sg in (-1, 1):
            p.line([(cx + sg * 110, 430), (cx + sg * 150, 560), (cx + sg * 80, 600)], 48, OLIVE, w=5, shade=0.45)
            p.ellipse((cx + sg * 80 - 26, 576, cx + sg * 80 + 26, 626), skin, w=4, shade=0.3)
        p.poly([(cx - 130, 590), (cx + 130, 590), (cx + 100, 616), (cx - 100, 616)], GOLD, w=4.5, shade=0.4, hl=0.6)  # thali
        p.ellipse((cx - 34, 566, cx + 34, 596), (190, 110, 50), w=3.5, shade=0.3)                                # diya
        for x in (-80, 80):
            p.circle(cx + x, 584, 10, RED, w=2.5, shade=0.2)                                                       # flowers
    else:
        for sg in (-1, 1):
            p.line([(cx + sg * 110, 430), (cx + sg * 145, 570), (cx + sg * 130, 700)], 48, OLIVE, w=5, shade=0.45)
            p.ellipse((cx + sg * 130 - 27, 680, cx + sg * 130 + 27, 732), skin, w=4, shade=0.3)
    # neck + head
    p.poly([(cx - 30, hy + 70), (cx + 30, hy + 70), (cx + 34, 410), (cx - 34, 410)], skin, w=4.5, shade=0.2)
    face(p, cx, hy, r, skin, blink=blink, mouth='smile', blush=False, tilak=(pose == 2))
    _brows(p, cx, hy + r * 0.08, r, tilt=-4)
    ey = hy + r * 0.08
    p.poly(chaikin([(cx - 50, ey + 52), (cx, ey + 40), (cx + 50, ey + 52), (cx + 28, ey + 62), (cx, ey + 54),
                    (cx - 28, ey + 62)], 1), HAIR, w=3.5, shade=0.2)                          # moustache
    # beret (BSF): dark, slouched to one side, with gold badge
    p.poly(chaikin([(cx - r - 8, hy - 28), (cx - r + 4, hy - r - 10), (cx - 10, hy - r - 44), (cx + r + 50, hy - r + 4),
                    (cx + r + 40, hy - 40), (cx + r - 4, hy - 30)], 2), (34, 40, 70), w=5, shade=0.4, hl=0.2)
    p.poly([(cx - r - 6, hy - 40), (cx + r + 6, hy - 40), (cx + r + 6, hy - 22), (cx - r - 6, hy - 22)], (24, 26, 40), w=3.5, shade=0)
    p.circle(cx - r * 0.45, hy - r * 0.62, 14, GOLD, w=3, shade=0.2, hl=0.6)
    return p.image()


@functools.lru_cache(None)
def goddess(blink=0, arm=0):
    """Tanot Mata (a form of Hinglaj Mata): red chunri, gold crown, trishul, protective raised palm. 760x1300.
    arm 0 = palm raised (abhaya), 1 = palm pushed forward (shield)."""
    W_, H_ = 760, 1300
    p = Pen(W_, H_)
    cx, hy, r = 380, 340, 128
    p.glow(cx, hy + 60, 330, (255, 200, 90), 0.75)
    p.poly(chaikin([(cx - r - 30, hy + 260), (cx - r - 20, hy - r), (cx + r + 20, hy - r), (cx + r + 30, hy + 260)], 2), HAIR, w=5, shade=0.3)
    # trishul behind her left shoulder
    tx = cx + 230
    p.line([(tx, 120), (tx, 1180)], 18, GOLD_D, w=4, shade=0.3, hl=0.4)
    p.poly([(tx - 70, 150), (tx - 60, 60), (tx - 40, 140), (tx - 9, 150), (tx, 30), (tx + 9, 150), (tx + 40, 140),
            (tx + 60, 60), (tx + 70, 150), (tx, 210)], GOLD, w=4.5, shade=0.4, hl=0.6)
    p.poly([(tx - 30, 220), (tx + 30, 220), (tx + 22, 300), (tx - 22, 300)], RED, w=3.5, shade=0.3)          # flag cloth
    # red saree / lehenga
    p.poly(chaikin([(cx - 140, 620), (cx + 140, 620), (cx + 250, 1240), (cx, 1270), (cx - 250, 1240)], 2), RED, w=6,
           shade=0.5, hl=0.2)
    p.poly(chaikin([(cx - 245, 1190), (cx + 245, 1190), (cx + 252, 1240), (cx, 1272), (cx - 252, 1240)], 1), GOLD, w=4.5, shade=0.3)
    for x in (-120, 0, 120):
        p.circle(cx + x * 1.2, 1000, 12, GOLD, w=2.5, shade=0.2)
    # blouse + torso
    p.poly(chaikin([(cx - 140, 470), (cx + 140, 470), (cx + 125, 640), (cx - 125, 640)], 2), (255, 170, 30), w=5.5, shade=0.45)
    p.poly([(cx - 34, hy + 100), (cx + 34, hy + 100), (cx + 38, 486), (cx - 38, 486)], SKIN2, w=4.5, shade=0.25)
    for j in range(11):   # gold necklace
        a = math.radians(20 + j * 14)
        p.circle(cx + 70 * math.cos(a), 480 + 40 * math.sin(a), 9, GOLD, w=2.5, shade=0.2, hl=0.5)
    # arms: left holds the trishul, right raised palm
    p.line([(cx + 130, 500), (cx + 210, 620), (tx - 10, 560)], 40, SKIN2, w=4.5, shade=0.45)
    p.ellipse((tx - 34, 530, tx + 10, 590), SKIN2, w=4, shade=0.3)
    if arm == 0:
        p.line([(cx - 130, 500), (cx - 230, 600), (cx - 250, 470)], 40, SKIN2, w=4.5, shade=0.45)
        p.poly(chaikin([(cx - 290, 470), (cx - 285, 380), (cx - 250, 370), (cx - 215, 385), (cx - 210, 470)], 1), SKIN2, w=4.5, shade=0.3)
        p.circle(cx - 250, 430, 13, RED, w=2, shade=0)                                       # alta mark on palm
    else:
        p.line([(cx - 130, 500), (cx - 250, 560), (cx - 330, 500)], 40, SKIN2, w=4.5, shade=0.45)
        p.poly(chaikin([(cx - 380, 520), (cx - 370, 430), (cx - 330, 420), (cx - 300, 440), (cx - 300, 520)], 1), SKIN2, w=4.5, shade=0.3)
    for sg, x in ((-1, cx - 220), (1, cx + 205)):
        p.ellipse((x - 26, 560, x + 26, 578), GOLD, w=3, shade=0.2)
    # face, hair, chunri over head, crown
    face(p, cx, hy, r, SKIN2, blink=blink, mouth='smile', tilak=False, bindi=True)
    _brows(p, cx, hy + r * 0.08, r, tilt=-2)
    p.circle(cx + r * 0.42, hy + r * 0.36, 8, GOLD, w=2, shade=0)                          # nose ring
    p.poly(chaikin([(cx - r - 50, hy + 300), (cx - r - 30, hy - r - 20), (cx, hy - r - 60), (cx + r + 30, hy - r - 20),
                    (cx + r + 50, hy + 300), (cx + r + 6, hy + 40), (cx + r - 10, hy - r * 0.6), (cx, hy - r - 22),
                    (cx - r + 10, hy - r * 0.6), (cx - r - 6, hy + 40)], 2), (200, 20, 50), w=5.5, shade=0.45)
    for j in range(14):
        a = math.radians(190 + j * 11.5)
        p.circle(cx + (r + 38) * math.cos(a), hy - 20 + (r + 30) * math.sin(a), 7, GOLD, w=2, shade=0)
    crown(p, cx, hy - r - 110, 210, 92, feather=False)
    for sg in (-1, 1):
        p.ellipse((cx + sg * r - 12, hy + 40, cx + sg * r + 12, hy + 74), GOLD, w=3, shade=0.3)
    return p.image()


@functools.lru_cache(None)
def king(blink=0):
    """Bhati king Tanu Rao: saffron safa with plume, white angarkha, sword, big moustache. 600x1180"""
    W_, H_ = 600, 1180
    p = Pen(W_, H_)
    cx, hy, r = 300, 260, 100
    for sg in (-1, 1):
        p.line([(cx + sg * 40, 760), (cx + sg * 50, 1110)], 58, (250, 246, 236), w=5, shade=0.4)
        p.poly(chaikin([(cx + sg * 50 - 44, 1100), (cx + sg * 50 + 60 * sg, 1110), (cx + sg * 50 + 50, 1160),
                        (cx + sg * 50 - 50, 1160)], 1), (170, 40, 40), w=4.5, shade=0.3)          # mojari
    p.poly(chaikin([(cx - 130, 420), (cx + 130, 420), (cx + 190, 900), (cx - 190, 900)], 2), (250, 246, 236), w=5.5, shade=0.5)
    p.poly(chaikin([(cx - 135, 640), (cx + 135, 640), (cx + 140, 690), (cx - 140, 690)], 1), RED, w=4.5, shade=0.3)   # kamarbandh
    p.poly(chaikin([(cx + 100, 650), (cx + 140, 640), (cx + 300, 980), (cx + 280, 1000)], 1), (150, 150, 170), w=4, shade=0.4, hl=0.6)  # sword
    p.poly([(cx + 80, 630), (cx + 150, 610), (cx + 158, 640), (cx + 88, 660)], GOLD, w=3.5, shade=0.3)
    for j in range(9):
        a = math.radians(30 + j * 15)
        p.circle(cx + 56 * math.cos(a), 440 + 34 * math.sin(a), 9, (250, 250, 250), w=2.5, shade=0.2, hl=0.4)  # pearls
    for sg in (-1, 1):
        p.line([(cx + sg * 115, 450), (cx + sg * 175, 600), (cx + sg * 120, 680)], 46, (250, 246, 236), w=5, shade=0.45)
        p.ellipse((cx + sg * 120 - 26, 656, cx + sg * 120 + 26, 708), SKIN, w=4, shade=0.3)
    p.poly([(cx - 32, hy + 80), (cx + 32, hy + 80), (cx + 36, 430), (cx - 36, 430)], SKIN, w=4.5, shade=0.25)
    face(p, cx, hy, r, SKIN, blink=blink, mouth='flat', blush=False, tilak=True)
    _brows(p, cx, hy + r * 0.08, r, tilt=6)
    ey = hy + r * 0.08
    p.poly(chaikin([(cx - 80, ey + 40), (cx, ey + 46), (cx + 80, ey + 40), (cx + 96, ey + 10), (cx + 64, ey + 62), (cx, ey + 60),
                    (cx - 64, ey + 62), (cx - 96, ey + 10)], 1), HAIR, w=4, shade=0.2)              # curled moustache
    # safa (turban) with tail and plume
    p.poly(chaikin([(cx - r - 14, hy - 20), (cx - r - 6, hy - r - 30), (cx + r + 6, hy - r - 50), (cx + r + 20, hy - 30),
                    (cx + r - 10, hy - 10), (cx - r + 10, hy - 6)], 2), SAFFRON, w=5.5, shade=0.5, hl=0.25)
    for k in range(3):
        p.ink_line(arc(cx, hy - 30 - k * 34, r * 0.95, 26, 190, 350, 12), 4, (200, 90, 20))
    p.poly(chaikin([(cx - r, hy - 20), (cx - r - 60, hy + 160), (cx - r - 30, hy + 170), (cx - r + 10, hy)], 1), SAFFRON, w=4.5, shade=0.4)
    p.ellipse((cx + 10, hy - r - 50, cx + 50, hy - r - 10), RED, w=3.5, shade=0.2, hl=0.6)        # jewel
    p.poly(chaikin([(cx + 28, hy - r - 30), (cx + 70, hy - r - 140), (cx + 92, hy - r - 130), (cx + 44, hy - r - 26)], 1),
           (250, 250, 240), w=3.5, shade=0.3)                                                        # plume
    return p.image()


@functools.lru_cache(None)
def shell(dud=True):
    """artillery shell, nose UP, 140x420 (anchor centre). dud: dull green with a red band; else brass."""
    p = Pen(140, 420)
    body = (128, 134, 74) if dud else (222, 170, 70)
    p.poly(chaikin([(30, 400), (110, 400), (110, 170), (96, 90), (70, 20), (44, 90), (30, 170)], 1), body, w=5, shade=0.5, hl=0.35)
    p.poly([(28, 360), (112, 360), (112, 384), (28, 384)], (180, 130, 60), w=3.5, shade=0.2)
    p.poly([(32, 170), (108, 170), (108, 190), (32, 190)], RED, w=3.5, shade=0.2)
    return p.image()


@functools.lru_cache(None)
def tank():
    """cartoon Indian army tank facing left, 760x380"""
    p = Pen(760, 380)
    olive = (112, 122, 62)
    p.poly(chaikin([(40, 250), (720, 250), (680, 360), (80, 360)], 1), (64, 66, 46), w=5.5, shade=0.3)
    for x in range(120, 660, 90):
        p.circle(x, 310, 38, (88, 90, 64), w=4, shade=0.4, hl=0.2)
    p.poly(chaikin([(30, 160), (730, 160), (710, 260), (50, 260)], 1), olive, w=5.5, shade=0.45, hl=0.2)
    p.poly(chaikin([(230, 160), (280, 70), (500, 70), (540, 160)], 1), olive, w=5, shade=0.45, hl=0.25)
    p.line([(250, 110), (-10, 96)], 26, (90, 100, 50), w=4.5, shade=0.3)
    for k, c in enumerate(((255, 153, 51), (255, 255, 255), (19, 136, 8))):   # small tricolour on the turret
        p.poly([(450, 70 - 60 + k * 14), (510, 70 - 60 + k * 14), (510, 84 - 60 + k * 14), (450, 84 - 60 + k * 14)], c, w=0, shade=0)
    p.line([(450, 10), (450, 72)], 5, (60, 50, 40), w=2)
    return p.image()


if __name__ == '__main__':
    from PIL import Image
    out = sys.argv[1]
    sh = Image.new('RGBA', (3000, 1400), (240, 200, 140, 255))
    x = 0
    for im in (jawan(0), jawan(1, 1), jawan(2), goddess(), king(), shell(), tank()):
        s = 1300 / max(im.height, 1300) if im.height > 1300 else 1
        im = im.resize((int(im.width * s), int(im.height * s)))
        sh.alpha_composite(im, (x, 1400 - im.height))
        x += im.width - 40
    sh.convert('RGB').resize((1500, 700)).save(out)

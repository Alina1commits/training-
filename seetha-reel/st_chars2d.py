"""2D cartoon characters and props for the Seetha Amman reel (look/cartoon2d.py). Anchor: bottom centre."""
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
SKIN = (232, 172, 128)
RED = (214, 38, 60)
HAIR = (40, 24, 30)


def brows(p, cx, ey, r, tilt):
    """tilt > 0: angry (inner ends low); tilt < 0: sad/worried (inner ends high)"""
    for sg in (-1, 1):
        a = math.radians(tilt) * sg
        x, y = cx + sg * r * 0.4, ey - r * 0.38
        p.ink_line([(x - 20 * math.cos(a), y + 20 * math.sin(a)), (x + 20 * math.cos(a), y - 20 * math.sin(a))], 6.5)


@functools.lru_cache(None)
def sita(mood='sad', blink=0, arm=0):
    """Sita seated (Ashok Vatika), 760x1000. mood: sad / hope / joy / calm. arm 0 = hands in lap, 1 = hand out (ring)"""
    W_, H_ = 760, 1000
    p = Pen(W_, H_)
    cx, hy, r = 380, 300, 118
    saree, border = (250, 196, 40), (214, 38, 60)
    # long hair down the back
    p.poly(chaikin([(cx - r - 10, hy), (cx + r + 10, hy), (cx + r + 30, hy + 420), (cx - r - 30, hy + 420)], 2), HAIR, w=5, shade=0.3)
    # seated legs / saree pleats spread on the ground
    p.poly(chaikin([(cx - 150, 640), (cx + 150, 640), (cx + 330, 940), (cx + 300, 985), (cx - 300, 985), (cx - 330, 940)], 2),
           saree, w=6, shade=0.5)
    p.poly(chaikin([(cx - 320, 950), (cx + 320, 950), (cx + 305, 988), (cx - 305, 988)], 1), border, w=4.5, shade=0.3)
    for x in (-160, -60, 60, 160):
        p.ink_line([(cx + x * 0.5, 680), (cx + x * 1.6, 950)], 3.5, (0, 0, 0), alpha=0.22)
    # torso + pallu over the shoulder
    p.poly(chaikin([(cx - 125, 450), (cx + 125, 450), (cx + 140, 660), (cx - 140, 660)], 2), (214, 38, 60), w=5.5, shade=0.45)
    p.poly(chaikin([(cx - 120, 440), (cx - 40, 430), (cx + 140, 640), (cx + 90, 670)], 1), saree, w=5, shade=0.4)
    p.poly([(cx - 30, hy + 90), (cx + 30, hy + 90), (cx + 34, 460), (cx - 34, 460)], SKIN, w=4.5, shade=0.25)
    for j in range(9):
        a = math.radians(30 + j * 15)
        p.circle(cx + 46 * math.cos(a), 455 + 26 * math.sin(a), 7, GOLD, w=2, shade=0.2)
    # arms
    if arm == 1:
        p.line([(cx + 110, 480), (cx + 200, 600), (cx + 300, 560)], 34, SKIN, w=4.5, shade=0.45)
        p.ellipse((cx + 280, 530, cx + 330, 585), SKIN, w=4, shade=0.3)
    else:
        p.line([(cx + 110, 480), (cx + 150, 620), (cx + 40, 700)], 34, SKIN, w=4.5, shade=0.45)
        p.ellipse((cx + 10, 680, cx + 64, 726), SKIN, w=4, shade=0.3)
    p.line([(cx - 110, 480), (cx - 150, 620), (cx - 40, 700)], 34, SKIN, w=4.5, shade=0.45)
    p.ellipse((cx - 64, 680, cx - 10, 726), SKIN, w=4, shade=0.3)
    for sg in (-1, 1):
        p.ellipse((cx + sg * 120 - 24, 600, cx + sg * 120 + 24, 616), RED, w=3, shade=0.2)          # bangles
    mouth = {'sad': 'flat', 'calm': 'flat', 'hope': 'smile', 'joy': 'smile'}[mood]
    look = (0, 0.35) if mood == 'sad' else (0.3, -0.1) if mood == 'hope' else (0, 0)
    face(p, cx, hy, r, SKIN, blink=blink, look=look, mouth=mouth, tilak=False, bindi=True)
    brows(p, cx, hy + r * 0.08, r, {'sad': -16, 'calm': 0, 'hope': -6, 'joy': 0}[mood])
    if mood == 'sad':
        my = hy + r * 0.66
        p.ellipse((cx - r * 0.3, my - 22, cx + r * 0.3, my + 10), SKIN, ink=None, w=0, shade=0)
        p.ink_line(arc(cx, my + 4, r * 0.18, r * 0.1, 200, 340, 12), 5)
    if mood == 'sad':   # a tear
        p.poly([(cx - r * 0.4, hy + r * 0.42), (cx - r * 0.4 + 10, hy + r * 0.62), (cx - r * 0.4, hy + r * 0.7),
                (cx - r * 0.4 - 10, hy + r * 0.62)], (170, 226, 250), w=3, shade=0.2, smooth=1)
    # hair parting, pallu edge over the head, earrings
    p.poly(chaikin([(cx - r - 4, hy + 10), (cx - r + 6, hy - r - 14), (cx + r - 6, hy - r - 14), (cx + r + 4, hy + 10),
                    (cx + r * 0.55, hy - r * 0.55), (cx, hy - r * 0.45), (cx - r * 0.55, hy - r * 0.55)], 2), HAIR, w=5, shade=0.3)
    p.poly(chaikin([(cx - r - 26, hy + 60), (cx - r - 12, hy - r - 26), (cx, hy - r - 50), (cx + r + 12, hy - r - 26),
                    (cx + r + 26, hy + 60), (cx + r + 4, hy - r * 0.5), (cx, hy - r - 18), (cx - r - 4, hy - r * 0.5)], 2),
           saree, w=5, shade=0.4)
    for sg in (-1, 1):
        p.ellipse((cx + sg * r - 10, hy + 34, cx + sg * r + 10, hy + 62), GOLD, w=3, shade=0.3)
    p.circle(cx, hy - r * 0.62, 9, RED, w=2, shade=0)                                                  # sindoor-like tikka
    return p.image()


@functools.lru_cache(None)
def hanuman(pose=0, blink=0):
    """Hanuman, 760x1180. pose 0 = kneeling, offering the ring; 1 = leaping (arms up); 2 = standing with gada"""
    W_, H_ = 840, 1180
    p = Pen(W_, H_)
    fur, face_c, red = (236, 110, 40), (250, 196, 140), (214, 38, 60)
    cx, hy, r = 380, 300, 120
    # tail curling up behind
    p.line([(cx + 60, 760), (cx + 260, 820), (cx + 330, 640), (cx + 280, 470), (cx + 330, 400)], 34, fur, w=4.5, shade=0.4)
    p.circle(cx + 330, 395, 24, fur, w=4, shade=0.3)
    if pose == 1:   # leaping: legs tucked, arms up
        for sg in (-1, 1):
            p.line([(cx + sg * 60, 760), (cx + sg * 180, 860), (cx + sg * 100, 960)], 92, fur, w=5, shade=0.45)
    else:
        if pose == 0:   # kneeling: left thigh forward, right knee on the ground
            p.line([(cx + 70, 780), (cx + 200, 1000), (cx + 330, 1120)], 96, fur, w=5, shade=0.45)
            p.line([(cx - 70, 780), (cx - 230, 860), (cx - 230, 1110)], 96, fur, w=5, shade=0.45)
            feet = (cx - 230, cx + 330)
        else:
            p.line([(cx - 70, 780), (cx - 110, 960), (cx - 90, 1110)], 96, fur, w=5, shade=0.45)
            p.line([(cx + 70, 780), (cx + 110, 960), (cx + 90, 1110)], 96, fur, w=5, shade=0.45)
            feet = (cx - 90, cx + 90)
        for x in feet:
            p.ellipse((x - 62, 1100, x + 62, 1165), fur, w=4.5, shade=0.35)
    p.poly(chaikin([(cx - 120, 700), (cx + 120, 700), (cx + 150, 830), (cx - 150, 830)], 2), red, w=5, shade=0.4)   # dhoti
    p.poly(chaikin([(cx - 175, 430), (cx + 175, 430), (cx + 140, 730), (cx - 140, 730)], 2), fur, w=5.5, shade=0.5, hl=0.2)
    p.poly(chaikin([(cx - 70, 470), (cx + 70, 470), (cx + 60, 690), (cx - 60, 690)], 2), face_c, w=4, shade=0.3)  # chest
    p.ink_line([(cx - 120, 450), (cx + 120, 700)], 6, (255, 255, 255))                                            # janeu
    for j in range(9):
        a = math.radians(30 + j * 15)
        p.circle(cx + 60 * math.cos(a), 455 + 30 * math.sin(a), 8, GOLD, w=2, shade=0.2, hl=0.5)
    if pose == 0:   # both hands forward holding the ring
        for sg in (-1, 1):
            p.line([(cx + sg * 150, 480), (cx + sg * 190, 600), (cx + 40 * sg - 120, 560)], 66, fur, w=4.5, shade=0.45)
        p.ellipse((cx - 190, 520, cx - 110, 590), face_c, w=4, shade=0.3)
        p.circle(cx - 150, 515, 20, GOLD, w=4, shade=0.2, hl=0.7)
        p.circle(cx - 150, 515, 9, (255, 255, 255), w=0, shade=0)
        p.glow(cx - 150, 515, 70, (255, 220, 120), 0.7)
    elif pose == 1:
        for sg in (-1, 1):
            p.line([(cx + sg * 150, 480), (cx + sg * 230, 340), (cx + sg * 250, 180)], 66, fur, w=4.5, shade=0.45)
            p.ellipse((cx + sg * 250 - 34, 140, cx + sg * 250 + 34, 200), face_c, w=4, shade=0.3)
    else:
        p.line([(cx - 120, 480), (cx - 160, 620), (cx - 120, 740)], 66, fur, w=4.5, shade=0.45)
        p.line([(cx + 120, 480), (cx + 200, 560), (cx + 230, 460)], 66, fur, w=4.5, shade=0.45)
        p.line([(cx + 230, 470), (cx + 230, 120)], 18, GOLD_D, w=4, shade=0.3)
        p.ellipse((cx + 160, 40, cx + 300, 180), GOLD, w=5, shade=0.45, hl=0.6)                                 # gada
    # head: round fur face, pale muzzle, crown
    for sg in (-1, 1):
        p.ellipse((cx + sg * r - 26, hy - 10, cx + sg * r + 26, hy + 50), face_c, w=4.5, shade=0.3)
    p.ellipse((cx - r, hy - r, cx + r, hy + r), fur, w=5.5, shade=0.5)
    p.ellipse((cx - r * 0.78, hy - r * 0.55, cx + r * 0.78, hy + r * 0.95), face_c, w=4, shade=0.35)
    ey = hy - r * 0.05
    for sg in (-1, 1):
        eye(p, cx + sg * r * 0.36, ey, rx=r * 0.2, ry=r * 0.25, blink=blink, lash=False)
    brows(p, cx, ey + 6, r, -4)
    p.ellipse((cx - r * 0.5, hy + r * 0.25, cx + r * 0.5, hy + r * 0.85), (252, 214, 170), w=4, shade=0.3)         # muzzle
    p.ellipse((cx - 14, hy + r * 0.28, cx + 14, hy + r * 0.42), (90, 40, 30), w=3, shade=0)
    p.poly(arc(cx, hy + r * 0.55, r * 0.26, r * 0.16, 0, 180, 14), (190, 48, 72), w=3.5, shade=0.2)
    p.ink_line([(cx, hy - r * 0.55), (cx, hy - r * 0.25)], 8, red)                                               # tilak
    crown(p, cx, hy - r - 70, 190, 84, feather=False)
    return p.image()


@functools.lru_cache(None)
def ravana(blink=0):
    """Ravana with ten heads (big centre head + 4 small heads each side), 1000x1200, menacing grin"""
    W_, H_ = 1000, 1200
    p = Pen(W_, H_)
    cx, hy, r = 500, 330, 112
    skin, robe, robe2 = (120, 140, 200), (90, 30, 110), (40, 120, 110)
    for sg in (-1, 1):
        p.line([(cx + sg * 60, 780), (cx + sg * 80, 1120)], 70, robe, w=5, shade=0.45)
        p.ellipse((cx + sg * 80 - 55, 1100, cx + sg * 80 + 60, 1170), GOLD_D, w=4.5, shade=0.3)
    p.poly(chaikin([(cx - 170, 470), (cx + 170, 470), (cx + 210, 820), (cx - 210, 820)], 2), robe, w=6, shade=0.5, hl=0.15)
    p.poly(chaikin([(cx - 175, 470), (cx + 175, 470), (cx + 150, 560), (cx - 150, 560)], 2), GOLD, w=4.5, shade=0.4, hl=0.5)
    p.poly(chaikin([(cx - 200, 760), (cx + 200, 760), (cx + 205, 800), (cx - 205, 800)], 1), robe2, w=4.5, shade=0.3)
    for sg in (-1, 1):
        p.line([(cx + sg * 160, 500), (cx + sg * 240, 660), (cx + sg * 170, 760)], 54, skin, w=5, shade=0.45)
        p.ellipse((cx + sg * 170 - 34, 730, cx + sg * 170 + 34, 790), skin, w=4, shade=0.3)
    p.line([(cx + 170, 780), (cx + 300, 300)], 14, (180, 180, 196), w=4, shade=0.3, hl=0.6)                    # sword
    # side heads (4 each side, getting smaller), drawn behind the main head
    for sg in (-1, 1):
        for k in range(4):
            x = cx + sg * (170 + 92 * k)
            y = hy + 30 + 10 * k
            rr = r * (0.8 - 0.06 * k)
            p.ellipse((x - rr, y - rr, x + rr, y + rr), skin, w=4.5, shade=0.45)
            for s2 in (-1, 1):
                p.circle(x + s2 * rr * 0.38, y, rr * 0.13, (255, 255, 255), w=2.5, shade=0)
                p.circle(x + s2 * rr * 0.38, y, rr * 0.06, (30, 10, 10), w=0, shade=0)
            p.ink_line(arc(x, y + rr * 0.55, rr * 0.3, rr * 0.16, 200, 340, 10), 4)               # scowl
            for s2 in (-1, 1):
                p.ink_line([(x + s2 * rr * 0.15, y - rr * 0.22), (x + s2 * rr * 0.6, y - rr * 0.38)], 4.5)
            p.poly([(x - rr * 0.6, y - rr * 0.7), (x + rr * 0.6, y - rr * 0.7), (x + rr * 0.4, y - rr * 1.2),
                    (x, y - rr * 0.95), (x - rr * 0.4, y - rr * 1.2)], GOLD, w=3.5, shade=0.3, hl=0.5)
    p.poly([(cx - 34, hy + 80), (cx + 34, hy + 80), (cx + 38, 480), (cx - 38, 480)], skin, w=4.5, shade=0.25)
    p.ellipse((cx - r, hy - r, cx + r, hy + r * 1.05), skin, w=5.5, shade=0.5)
    ey = hy + r * 0.08
    for sg in (-1, 1):
        eye(p, cx + sg * r * 0.4, ey, rx=r * 0.22, ry=r * 0.2, blink=blink, lash=False, iris=(160, 20, 20))
    brows(p, cx, ey, r, 24)
    p.poly(chaikin([(cx - 90, ey + 48), (cx, ey + 36), (cx + 90, ey + 48), (cx + 110, ey + 10), (cx + 70, ey + 64),
                    (cx, ey + 56), (cx - 70, ey + 64), (cx - 110, ey + 10)], 1), (30, 20, 40), w=4, shade=0.2)       # moustache
    p.poly(arc(cx, ey + 74, r * 0.3, r * 0.14, 0, 180, 14), (255, 250, 240), w=3.5, shade=0.1)                    # grin
    crown(p, cx, hy - r - 110, 220, 110, feather=False)
    return p.image()


@functools.lru_cache(None)
def stone(glow=1):
    """the Sita Eliya stone for Ayodhya: grey-blue river stone on a saffron cloth, 520x360"""
    p = Pen(520, 360)
    if glow:
        p.glow(260, 170, 230, (255, 200, 110), 0.35)
    p.poly(chaikin([(40, 300), (480, 300), (500, 350), (20, 350)], 1), (250, 140, 30), w=4.5, shade=0.3)
    p.poly(chaikin([(90, 300), (110, 180), (200, 110), (330, 110), (420, 170), (440, 300)], 2), (150, 160, 178), w=5.5,
           shade=0.55, hl=0.45)
    p.ink_line([(210, 200), (260, 190), (300, 210)], 3, (0, 0, 0), alpha=0.25)
    for x in (230, 320):
        p.circle(x, 270, 12, RED, w=2.5, shade=0.2)          # kumkum dots
    return p.image()


@functools.lru_cache(None)
def idol(k=0):
    """small dark stone idol found in the stream, 220x380"""
    p = Pen(220, 380)
    c = [(86, 80, 96), (96, 88, 80), (80, 86, 96)][k % 3]
    p.poly(chaikin([(40, 370), (180, 370), (170, 300), (50, 300)], 1), c, w=4.5, shade=0.4)
    p.poly(chaikin([(60, 300), (160, 300), (150, 140), (70, 140)], 2), c, w=4.5, shade=0.45, hl=0.3)
    p.ellipse((70, 60, 150, 150), c, w=4.5, shade=0.45, hl=0.3)
    p.poly([(70, 70), (150, 70), (140, 30), (110, 48), (80, 30)], GOLD_D, w=3.5, shade=0.3)
    p.circle(110, 100, 6, RED, w=2, shade=0)
    p.glow(110, 200, 110, (255, 220, 140), 0.5)
    return p.image()


if __name__ == '__main__':
    from PIL import Image
    ims = [sita('sad'), sita('hope', arm=1), hanuman(0), hanuman(1), hanuman(2), ravana(), stone(), idol()]
    sh = Image.new('RGBA', (sum(i.width for i in ims) - 40 * len(ims), 1240), (150, 200, 140, 255))
    x = 0
    for im in ims:
        sh.alpha_composite(im, (x, 1240 - im.height))
        x += im.width - 40
    sh.convert('RGB').resize((sh.width // 3, sh.height // 3)).save(sys.argv[1])

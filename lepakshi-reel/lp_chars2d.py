"""2D cartoon characters and carved props for the Lepakshi remake (look/cartoon2d.py), placed on paper-cut sets.
All sprites are RGBA; unless noted, the anchor is the bottom centre (feet / base on the ground)."""
import functools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'look'))
sys.path.insert(1, os.path.join(HERE, '..', 'nidhivan-reel'))
from PIL import Image

from cartoon2d import INK, Pen, arc, chaikin, eye
from chars2d import crown, face, gopi  # noqa: F401  (gopi re-exported for devotees)

GOLD, GOLD_D = (246, 192, 56), (214, 150, 40)
SKIN = (222, 156, 112)
PINK = (244, 196, 166)
KHAKI, KHAKI_D = (206, 176, 112), (170, 140, 84)
STONE, STONE_D, STONE_L = (214, 172, 112), (176, 132, 82), (236, 204, 150)   # warm granite
KB = (74, 124, 222)
RED = (214, 38, 60)


@functools.lru_cache(None)
def hand(grip=0):
    """a devotee's arm reaching in from the right edge, hand closed on the cloth; 460x220, grip point at (40, 110)"""
    p = Pen(460, 220)
    p.line([(470, 150), (300, 130), (110, 112)], 64, SKIN, w=5, shade=0.45)
    p.line([(440, 160), (350, 148)], 72, (214, 40, 92), w=5, shade=0.35)                 # sleeve
    for k in range(3):
        p.ellipse((330 + k * 22, 120, 352 + k * 22, 176), GOLD, w=3, shade=0.3, hl=0.5)  # bangles
    p.ellipse((30, 70, 130, 150), SKIN, w=5, shade=0.4)                                   # fist
    for k in range(4):
        p.ellipse((26 + k * 20, 112 - 4 * grip, 52 + k * 20, 152 - 4 * grip), SKIN, w=3.5, shade=0.2)
    return p.image()


@functools.lru_cache(None)
def engineer(pose=0, blink=0):
    """British-era engineer, 600x1120; pose 0 = heaving on an iron bar (to his left), 1 = jumps back, shocked"""
    W_, H_ = 600, 1120
    p = Pen(W_, H_)
    cx, hy, r = 300, 250, 92
    lean = 26 if pose == 0 else -18
    # legs, boots
    for sg in (-1, 1):
        p.line([(cx + sg * 40, 700), (cx + sg * 60 - (40 if pose == 0 and sg < 0 else 0), 1060)], 60, KHAKI, w=5, shade=0.45)
        bx = cx + sg * 60 - (40 if pose == 0 and sg < 0 else 0)
        p.ellipse((bx - 46, 1040, bx + 50, 1100), (70, 44, 30), w=4.5, shade=0.3, hl=0.3)
    # jacket
    p.poly(chaikin([(cx - 120 + lean, 400), (cx + 120 + lean, 400), (cx + 130, 740), (cx - 130, 740)], 2), KHAKI, w=5.5,
           shade=0.5, hl=0.25)
    p.ink_line([(cx + lean * 0.5, 420), (cx, 730)], 4, KHAKI_D)
    for k in range(4):
        p.circle(cx + 14 + lean * 0.4 * (1 - k / 4), 460 + k * 70, 7, GOLD, w=2.5, shade=0.2)
    p.poly([(cx - 128, 690), (cx + 128, 690), (cx + 132, 720), (cx - 132, 720)], (110, 70, 40), w=4, shade=0.2)   # belt
    # arms
    if pose == 0:
        for dy in (0, 50):
            p.line([(cx + 90 + lean, 440 + dy), (cx - 60, 560 + dy), (cx - 150, 520 + dy)], 46, KHAKI, w=5, shade=0.45)
            p.ellipse((cx - 186, 494 + dy, cx - 124, 548 + dy), PINK, w=4, shade=0.3)
    else:
        for sg in (-1, 1):
            p.line([(cx + sg * 110 + lean, 440), (cx + sg * 190, 320), (cx + sg * 210, 180)], 46, KHAKI, w=5, shade=0.45)
            p.ellipse((cx + sg * 210 - 32, 136, cx + sg * 210 + 32, 196), PINK, w=4, shade=0.3)
    # head: pink face, moustache, pith helmet
    hx = cx + lean
    p.poly([(hx - 30, hy + 70), (hx + 30, hy + 70), (hx + 34, 410), (hx - 34, 410)], PINK, w=4.5, shade=0.2)
    p.ellipse((hx - r, hy - r, hx + r, hy + r * 1.05), PINK, w=5.5, shade=0.5)
    ey = hy + 6
    for sg in (-1, 1):
        if blink:
            p.ink_line(arc(hx + sg * 36, ey, 20, 10, 15, 165, 10), 5)
        else:
            eye(p, hx + sg * 36, ey, rx=19 if pose == 0 else 23, ry=23 if pose == 0 else 30, look=(-0.6, 0) if pose == 0 else (0, -0.2), lash=False)
        t = -14 if pose == 0 else 18
        a = math.radians(t) * sg
        p.ink_line([(hx + sg * 36 - 22 * math.cos(a), ey - 34 + 22 * math.sin(a)), (hx + sg * 36 + 22 * math.cos(a), ey - 34 - 22 * math.sin(a))], 6)
    p.ellipse((hx - 14, ey + 18, hx + 14, ey + 44), (236, 150, 130), w=3.5, shade=0.2)                     # nose
    p.poly(chaikin([(hx - 52, ey + 58), (hx, ey + 44), (hx + 52, ey + 58), (hx + 30, ey + 66), (hx, ey + 58), (hx - 30, ey + 66)], 1),
           (150, 90, 50), w=3.5, shade=0.2)                                                                  # moustache
    if pose == 1:
        p.ellipse((hx - 16, ey + 70, hx + 16, ey + 104), (120, 30, 48), w=4, shade=0)
    else:
        p.ink_line([(hx - 18, ey + 78), (hx + 18, ey + 74)], 5)
    p.poly(arc(hx, hy - 40, r * 1.05, r * 0.95, 180, 360, 20), (248, 242, 222), w=5, shade=0.4, hl=0.4)     # helmet
    p.poly([(hx - r * 1.35, hy - 44), (hx + r * 1.35, hy - 44), (hx + r * 1.2, hy - 24), (hx - r * 1.2, hy - 24)],
           (248, 242, 222), w=4.5, shade=0.3)
    p.poly([(hx - r, hy - 62), (hx + r, hy - 62), (hx + r, hy - 46), (hx - r, hy - 46)], (150, 110, 60), w=0, shade=0)
    if pose == 1:   # sweat drops + shock lines
        for sg in (-1, 1):
            x = hx + sg * 130
            p.poly([(x, hy - 60), (x + 12, hy - 34), (x, hy - 24), (x - 12, hy - 34)], (190, 236, 252), w=3, shade=0.2, smooth=1)
            p.ink_line([(hx + sg * 150, hy - 150), (hx + sg * 190, hy - 190)], 6)
    return p.image()


@functools.lru_cache(None)
def iron_bar():
    p = Pen(420, 60)
    p.line([(20, 40), (400, 22)], 18, (90, 96, 110), w=4, shade=0.4, hl=0.5)
    return p.image()


@functools.lru_cache(None)
def sculptor(k=0, up=0, blink=0):
    """one of the two brothers, 560x1060, kneeling by a stone, hammer up (up=1) or down; k=0 Virupanna, 1 Viranna"""
    W_, H_ = 560, 1060
    p = Pen(W_, H_)
    cx, hy, r = 260, 300, 100
    dhoti, tur, ang = [((250, 240, 220), (214, 40, 60), (240, 140, 40)), ((250, 240, 220), (30, 150, 140), (130, 60, 160))][k]
    # kneeling legs + dhoti
    p.poly(chaikin([(cx - 120, 700), (cx + 110, 700), (cx + 220, 960), (cx + 200, 1040), (cx - 150, 1040), (cx - 160, 900)], 2),
           dhoti, w=5.5, shade=0.45)
    p.ellipse((cx + 150, 1000, cx + 260, 1050), SKIN, w=4.5, shade=0.3)
    p.poly([(cx - 130, 680), (cx + 120, 680), (cx + 124, 716), (cx - 134, 716)], ang, w=4.5, shade=0.3)       # waist sash
    # torso (bare) + angavastram across
    p.poly(chaikin([(cx - 120, 440), (cx + 120, 440), (cx + 110, 700), (cx - 115, 700)], 2), SKIN, w=5.5, shade=0.5, hl=0.25)
    p.poly([(cx - 120, 450), (cx - 70, 440), (cx + 120, 640), (cx + 90, 668)], ang, w=4.5, shade=0.35)
    for j in range(9):
        a = math.radians(25 + j * 130 / 8)
        p.circle(cx + 70 * math.cos(a), 450 + 50 * math.sin(a), 8, GOLD, w=2.5, shade=0.3)
    # chisel arm (front, low) and hammer arm (up/down)
    p.line([(cx + 100, 470), (cx + 200, 600), (cx + 280, 640)], 44, SKIN, w=5, shade=0.45)
    p.line([(cx + 290, 610), (cx + 330, 700)], 14, (120, 124, 136), w=3.5, shade=0.3, hl=0.4)                # chisel
    hx_, hy_ = (cx + 120, 260) if up else (cx + 250, 560)
    p.line([(cx - 90, 470), (cx + 40, 420 if up else 560), (hx_, hy_)], 44, SKIN, w=5, shade=0.45)
    p.line([(hx_ - 10, hy_ + 20), (hx_ + 40, hy_ - 70)], 14, (150, 96, 50), w=3.5, shade=0.2)                 # handle
    p.poly([(hx_ + 10, hy_ - 100), (hx_ + 80, hy_ - 60), (hx_ + 60, hy_ - 26), (hx_ - 10, hy_ - 66)], (110, 116, 130), w=4,
           shade=0.35, hl=0.5)
    p.ellipse((hx_ - 28, hy_ - 24, hx_ + 28, hy_ + 28), SKIN, w=4, shade=0.3)
    # head with turban + moustache
    p.poly([(cx - 30, hy + 70), (cx + 30, hy + 70), (cx + 36, 450), (cx - 36, 450)], SKIN, w=4.5, shade=0.2)
    face(p, cx, hy, r, SKIN, blink=blink, look=(0.5, 0.3), mouth='flat', blush=False, tilak=False)
    p.circle(cx, hy - r * 0.42, 8, RED, w=2, shade=0)
    p.poly(chaikin([(cx - 46, hy + 56), (cx, hy + 46), (cx + 46, hy + 56), (cx + 22, hy + 64), (cx, hy + 58), (cx - 22, hy + 64)], 1),
           (50, 30, 34), w=3, shade=0)
    p.poly(chaikin([(cx - r - 10, hy - 20), (cx - r, hy - r - 10), (cx - 20, hy - r - 50), (cx + r - 10, hy - r - 20),
                    (cx + r + 12, hy - 20)], 2), tur, w=5, shade=0.45, hl=0.4)
    for j in range(3):
        p.ink_line(arc(cx, hy - 20, r * (0.95 - j * 0.0), r * (0.5 + j * 0.25), 200, 340, 12), 3.5, (255, 255, 255), alpha=0.5)
    return p.image()


@functools.lru_cache(None)
def jatayu(rise=0.0, blink=0):
    """the great vulture: rise 0 = fallen, wounded (wing drooped); 1 = lifting his head and wings. 760x560, base bottom"""
    W_, H_ = 760, 560
    p = Pen(W_, H_)
    cx, cy = 400, 380
    BR, BR_D, CREAM = (150, 86, 44), (110, 60, 32), (246, 232, 204)
    wa = -12 + 70 * rise
    def wing(sg, col):
        rx, ry = cx + sg * 30, cy - 50
        ang = math.radians(-20 + 95 * rise)                 # 0 = spread low along the ground, up when rising
        L = 330
        tx, ty = rx + sg * L * math.cos(ang), ry - L * math.sin(ang)
        nx, ny = -math.sin(ang), -math.cos(ang)             # normal pointing to the trailing edge
        lead = [(rx + (tx - rx) * u - nx * 0 + sg * 0, ry + (ty - ry) * u - 40 * math.sin(math.pi * u)) for u in (0, 0.35, 0.7, 1.0)]
        dx_, dy_ = (tx - rx) / L, (ty - ry) / L
        px_, py_ = -dy_, dx_
        if py_ < 0:
            px_, py_ = -px_, -py_
        trail = []
        for j in range(6):                                   # scalloped feather tips back toward the body
            u = 1 - j / 6
            bx, by = rx + (tx - rx) * u, ry + (ty - ry) * u
            d = 90 + 60 * math.sin(math.pi * u)
            trail.append((bx + px_ * d, by + py_ * d))
            trail.append((bx + px_ * d * 0.72 - dx_ * 22, by + py_ * d * 0.72 - dy_ * 22))
        pts = lead + trail + [(rx, ry + 70)]
        p.poly(chaikin(pts, 1), col, w=5, shade=0.45, hl=0.2)
        for j in range(4):                                   # feather lines
            u = 0.3 + j * 0.18
            bx, by = rx + (tx - rx) * u, ry + (ty - ry) * u
            p.ink_line([(bx + px_ * 10, by + py_ * 10), (bx + px_ * (70 + 30 * math.sin(math.pi * u)), by + py_ * (70 + 30 * math.sin(math.pi * u)))], 3.5, BR_D if col != BR_D else (80, 44, 24))
    wing(1, BR_D)
    wing(-1, BR)
    p.ellipse((cx - 170, cy - 110, cx + 170, cy + 120), BR, w=5.5, shade=0.5, hl=0.25)                 # body
    p.poly([(cx + 130, cy), (cx + 280, cy + 70), (cx + 250, cy + 110), (cx + 120, cy + 80)], BR_D, w=5, shade=0.3)   # tail
    for j in range(3):    # wounds
        p.line([(cx - 40 + j * 50, cy - 10), (cx - 20 + j * 50, cy + 40)], 8, RED, w=2.5, shade=0)
    hy = cy - 120 - 120 * rise
    hx = cx - 170 - 40 * rise
    p.line([(cx - 120, cy - 40), ((cx - 120 + hx) / 2, (cy - 40 + hy) / 2 - 20), (hx, hy + 30)], 56, CREAM, w=5, shade=0.4)  # neck
    p.ellipse((hx - 70, hy - 60, hx + 70, hy + 62), CREAM, w=5, shade=0.45)
    p.poly([(hx - 60, hy - 4), (hx - 150, hy + 22), (hx - 120, hy + 40), (hx - 60, hy + 34)], (246, 186, 40), w=4.5, shade=0.3, hl=0.5)
    if blink or rise < 0.2:
        p.ink_line(arc(hx - 16, hy - 8, 20, 10, 15, 165, 10), 5.5)
    else:
        eye(p, hx - 16, hy - 10, rx=20, ry=24, look=(-0.6, -0.2), lash=False)
    p.ink_line([(hx - 40, hy - 40), (hx + 6, hy - 46)], 6)
    p.poly([(hx + 20, hy - 60), (hx + 70, hy - 90), (hx + 60, hy - 40)], GOLD, w=3.5, shade=0.3)          # small crest
    return p.image()


@functools.lru_cache(None)
def rama(blink=0):
    """Shri Ram, blessing hand raised, bow on his shoulder; 680x1340, feet at the bottom"""
    W_, H_ = 680, 1340
    p = Pen(W_, H_)
    cx, hy, r = 340, 330, 110
    PITA = (252, 204, 48)
    p.line([(cx + 170, 300), (cx + 230, 760), (cx + 150, 1200)], 14, (150, 90, 40), w=4, shade=0.3)       # bow
    p.ink_line([(cx + 170, 300), (cx + 150, 1200)], 3, (250, 240, 220))
    for sg in (-1, 1):
        p.ellipse((cx + sg * 55 - 34, 1270, cx + sg * 55 + 34, 1316), KB, w=4.5)
    p.poly([(cx - 125, 730), (cx + 125, 730), (cx + 170, 1290), (cx - 170, 1290)], PITA, w=5.5, shade=0.5, smooth=1)
    p.poly([(cx - 160, 1240), (cx + 160, 1240), (cx + 172, 1292), (cx - 172, 1292)], RED, w=4, shade=0.2)
    p.poly(chaikin([(cx - 150, 500), (cx + 150, 500), (cx + 128, 760), (cx - 128, 760)], 2), KB, w=5.5, shade=0.5, hl=0.3)
    p.poly([(cx - 132, 690), (cx + 132, 690), (cx + 136, 745), (cx - 136, 745)], RED, w=4.5, shade=0.3)
    p.poly([(cx - 150, 505), (cx - 95, 500), (cx + 140, 700), (cx + 95, 712)], (255, 150, 40), w=4.5, shade=0.4)
    p.line([(cx + 110, 490), (cx + 160, 560)], 40, (140, 70, 40), w=4, shade=0.3)                          # quiver strap
    p.poly([(cx - 34, hy + 90), (cx + 34, hy + 90), (cx + 40, 520), (cx - 40, 520)], (60, 104, 196), w=4.5, shade=0.2)
    for k in range(13):
        a = math.radians(20 + k * 140 / 12)
        p.circle(cx + 62 * math.cos(a), 505 + 34 * math.sin(a), 9, GOLD, w=2.5, shade=0.3)
    p.line([(cx + 140, 525), (cx + 150, 700), (cx + 120, 760)], 46, KB, w=5, shade=0.5)                      # arm down
    p.line([(cx - 140, 525), (cx - 250, 560), (cx - 280, 420)], 46, KB, w=5, shade=0.5)                      # blessing arm
    p.ellipse((cx - 318, 340, cx - 242, 430), KB, w=4.5, shade=0.35)                                          # open palm
    for k in range(4):
        p.ellipse((cx - 316 + k * 18, 316, cx - 298 + k * 18, 356), KB, w=3, shade=0.2)
    face(p, cx, hy, r, KB, blink=blink, look=(-0.4, 0.25), mouth='smile')
    p.poly(chaikin([(cx - r - 8, hy - 10), (cx - r + 10, hy - r - 20), (cx + r - 10, hy - r - 20), (cx + r + 8, hy - 10),
                    (cx + r * 0.6, hy - r * 0.62), (cx, hy - r * 0.5), (cx - r * 0.6, hy - r * 0.62)], 2), (44, 26, 40), w=5, shade=0.3)
    for sg in (-1, 1):
        p.ellipse((cx + sg * r - 12, hy + 40, cx + sg * r + 12, hy + 80), GOLD, w=3, shade=0.3, hl=0.6)
    crown(p, cx, hy - r - 92, 190, 130, feather=False)
    return p.image()


@functools.lru_cache(None)
def naga_lingam():
    """the monolithic seven-hooded serpent over a black Shivling; 820x1000, base bottom centre"""
    W_, H_ = 820, 1000
    p = Pen(W_, H_)
    cx = 410
    p.poly([(cx - 300, 900), (cx + 300, 900), (cx + 320, 990), (cx - 320, 990)], STONE_D, w=5, shade=0.3)      # plinth
    # coils (three rings) around the base
    for j, (y, rx) in enumerate(((860, 280), (790, 250), (720, 220))):
        p.ellipse((cx - rx, y - 52, cx + rx, y + 52), STONE, w=5.5, shade=0.5, hl=0.35)
        for k in range(9):
            x = cx - rx * 0.8 + k * rx * 0.2
            p.ink_line(arc(x, y - 8, 14, 9, 200, 340, 6), 3, STONE_D)
    # the body rising behind the lingam
    p.poly(chaikin([(cx - 70, 700), (cx + 70, 700), (cx + 60, 330), (cx - 60, 330)], 1), STONE, w=5.5, shade=0.5)
    # hood: seven heads fanned out
    for k in range(7):
        a = math.radians(-90 + (k - 3) * 22)
        hx, hy = cx + 230 * math.cos(a), 330 + 230 * math.sin(a) + 120
        p.line([(cx, 360), (hx, hy + 40)], 70, STONE, w=5, shade=0.45)
    p.poly(arc(cx, 380, 290, 250, 180, 360, 30) + [(cx + 240, 440), (cx - 240, 440)], (186, 140, 86), w=5.5, shade=0.45, hl=0.3)
    for k in range(7):
        a = math.radians(-90 + (k - 3) * 22)
        hx, hy = cx + 236 * math.cos(a), 360 + 236 * math.sin(a) + 20
        rot = a + math.pi / 2
        head = [(hx + 40 * math.sin(q) * math.cos(rot) - 56 * (math.cos(q) * 0.5 + 0.2) * math.sin(rot) * 0 , 0) for q in ()]
        P = []
        for q in range(16):                                 # teardrop head pointing outward
            th = 2 * math.pi * q / 16
            rr = 1.0 + 0.45 * math.cos(th)
            lx, ly = 34 * math.sin(th), -48 * math.cos(th) * rr
            P.append((hx + lx * math.cos(rot) - ly * math.sin(rot), hy + lx * math.sin(rot) + ly * math.cos(rot)))
        p.poly(P, (196, 152, 96), w=5, shade=0.45, hl=0.4)
        for sg in (-1, 1):
            ex, ey = hx + sg * 13 * math.cos(rot) + 14 * math.sin(rot), hy + sg * 13 * math.sin(rot) - 14 * math.cos(rot)
            p.ellipse((ex - 5, ey - 4, ex + 5, ey + 4), (240, 190, 40), w=2, shade=0)
        del head
    for k in range(5):     # hood scale marks
        p.ink_line(arc(cx, 380, 80 + 36 * k, 60 + 30 * k, 200, 340, 18), 3.5, STONE_D, alpha=0.7)
    # Shivling (black, polished) with ash lines and a flower garland
    p.poly([(cx - 150, 690), (cx + 150, 690), (cx + 180, 730), (cx - 180, 730)], (60, 52, 66), w=5, shade=0.3, hl=0.3)
    p.poly(arc(cx, 520, 100, 110, 180, 360, 20) + [(cx + 100, 700), (cx - 100, 700)], (46, 40, 56), w=5.5, shade=0.4, hl=0.6)
    for k in range(3):
        p.ink_line([(cx - 70, 520 + k * 22), (cx + 70, 520 + k * 22)], 7, (250, 248, 240))
    p.circle(cx, 586, 10, RED, w=2, shade=0)
    flw = [(255, 160, 30), (255, 220, 60), RED]
    for k in range(15):
        a = math.pi * k / 14
        p.circle(cx - 108 * math.cos(a), 640 + 50 * math.sin(a), 15, flw[k % 3], w=3, shade=0.3)
    return p.image()


@functools.lru_cache(None)
def nandi(blink=0):
    """the monolithic seated Nandi, facing left, cartoon granite; 1000x680, base bottom"""
    W_, H_ = 1000, 680
    p = Pen(W_, H_)
    p.poly([(40, 600), (960, 600), (980, 670), (20, 670)], STONE_D, w=5, shade=0.3)                         # plinth
    p.poly([(820, 420), (930, 470), (918, 530), (830, 506)], STONE, w=5, shade=0.4)                           # tail
    p.ellipse((220, 250, 880, 610), STONE, w=6, shade=0.55, hl=0.3)                                           # body
    p.poly(chaikin([(470, 270), (540, 150), (640, 160), (690, 280)], 1), STONE, w=5.5, shade=0.5)             # hump
    p.poly([(250, 520), (470, 520), (480, 610), (230, 610)], STONE, w=5, shade=0.4)                           # folded leg
    p.ellipse((230, 580, 300, 615), STONE_D, w=4, shade=0.2)
    # head + neck
    p.poly(chaikin([(340, 300), (230, 210), (140, 210), (90, 260), (70, 360), (100, 440), (190, 470), (330, 440)], 2), STONE,
           w=5.5, shade=0.5, hl=0.3)
    p.poly(chaikin([(60, 360), (130, 340), (150, 420), (110, 450), (60, 440)], 2), (196, 150, 100), w=4.5, shade=0.3)   # muzzle
    p.ellipse((70, 392, 84, 404), (90, 60, 50), w=0, shade=0)
    for (pts) in (((150, 226), (120, 196), (112, 160)), ((206, 222), (240, 196), (256, 162))):                # short curved horns
        p.line(list(pts), 24, STONE_L, w=4.5, shade=0.3)
    p.poly([(240, 250), (320, 236), (290, 290)], STONE_D, w=4, shade=0.2)                                     # ear
    if blink:
        p.ink_line(arc(170, 300, 22, 10, 15, 165, 10), 5)
    else:
        eye(p, 170, 296, rx=22, ry=26, look=(-0.4, 0.1), lash=True)
    # garland + bell + saddle cloth
    flw = [(255, 160, 30), RED, (255, 220, 60)]
    for k in range(13):
        u = k / 12
        p.circle(330 + 40 * math.sin(u * math.pi) - 60 * u, 300 + 200 * u, 16, flw[k % 3], w=3, shade=0.3)
    p.poly([(250, 470), (300, 470), (310, 520), (240, 520)], GOLD, w=4, shade=0.3, hl=0.6)
    p.poly(chaikin([(470, 300), (720, 300), (740, 470), (460, 470)], 1), RED, w=5, shade=0.35)
    p.poly([(470, 440), (740, 440), (742, 470), (462, 470)], GOLD, w=0, shade=0)
    for k in range(6):
        p.circle(500 + k * 44, 380, 10, GOLD, w=2.5, shade=0.2, hl=0.5)
    return p.image()


if __name__ == '__main__':
    out = Image.new('RGBA', (2200, 1500), (120, 60, 70, 255))
    x = 0
    for img, h in ((hand(), 160), (engineer(0), 600), (engineer(1), 600), (sculptor(0, 1), 560), (sculptor(1, 0), 560)):
        im = img.resize((int(img.width * h / img.height), h))
        out.alpha_composite(im, (x, 20))
        x += im.width + 20
    x = 0
    for img, h in ((jatayu(0), 300), (jatayu(1), 300), (rama(), 680), (naga_lingam(), 600), (nandi(), 380)):
        im = img.resize((int(img.width * h / img.height), h))
        out.alpha_composite(im, (x, 760))
        x += im.width + 20
    out.save(sys.argv[1] if len(sys.argv) > 1 else 'chars.png')

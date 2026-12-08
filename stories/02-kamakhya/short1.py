"""Short 1: कामाख्या | वो देवी जो रजस्वला होती हैं (9:16, bright 2D cartoon style, voice hf_beta)

Run:  python3 short1.py              -> out/short1.mp4
      python3 short1.py --stills     -> out/short1-stills.jpg (one frame per scene) + out/short1-hook.jpg
      python3 short1.py --preview 8  -> only the first 8 seconds
      python3 short1.py --thumb      -> out/short1-thumbnail.jpg (1080x1920)
"""
import math
import os
import random
import sys

os.environ.setdefault("VOICE", "hf_beta")  # female narrator chosen by the user for this Short

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
sys.path.insert(0, HERE)

from PIL import Image  # noqa: E402

import paper as P  # noqa: E402
P.FONTS["latin"] = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
import toon as T  # noqa: E402
from engine import Film, Item, Scene, build_audio, kf, narrate, paste  # noqa: E402

W, H = 1080, 1920
WORK = os.path.join(HERE, "work", "short1")
OUT = os.path.join(HERE, "out")

HOOK_EN = "THE GODDESS WHO BLEEDS"
HOOK_HI = "वो देवी जो रजस्वला होती हैं"

LINES = [
    "एक देवी... जो हर साल रजस्वला होती हैं।",                                    # 0 hook (spoken in Hindi only)
    "असम के गुवाहाटी में, नीलाचल पर्वत पर है... माँ कामाख्या का धाम।",            # 1
    "कथा है, जब सती ने दक्ष के यज्ञ में देह त्याग दी...",                          # 2
    "तो शोक में डूबे महादेव, सती का शरीर लेकर घूमने लगे।",            # 3
    "सृष्टि को बचाने, विष्णु जी ने सुदर्शन चक्र चलाया।",                # 4
    "सती के अंग जहाँ-जहाँ गिरे, वहाँ शक्तिपीठ बने।",                              # 5
    "मान्यता है, नीलाचल पर गिरा... माँ का योनि भाग, सृष्टि का स्रोत।",     # 6
    "इसीलिए यहाँ कोई मूर्ति नहीं है।",                                             # 7
    "गर्भगृह में बस एक शिला है... जिस पर सदा जल बहता है।",          # 8
    "हर साल जून में, अंबुबाची मेले में... मंदिर तीन दिन बंद रहता है।",          # 9
    "लोक मान्यता है, इन दिनों माँ रजस्वला होती हैं... और जल लाल हो जाता है।",  # 10
    "चौथे दिन द्वार खुलते हैं, और प्रसाद में मिलता है लाल वस्त्र।",       # 11
    "यहाँ इसे लज्जा नहीं... शक्ति माना जाता है।",            # 12
    "जय माँ कामाख्या!",                                                             # 13
]
GROUPS = [[0], [1], [2], [3], [4], [5], [6], [7, 8], [9], [10], [11], [12], [13]]

LIGHT_RED = ((255, 236, 206), (244, 124, 126))  # hook / goddess background (user: lighter than her red sari)


# ---------------------------------------------------------------- helpers

def place(bg, spr, x, y, anchor=(0.5, 0.5)):
    paste(bg, spr.img, int(x - spr.pad - spr.w * anchor[0]), int(y - spr.pad - spr.h * anchor[1]))
    return bg


def spin(spr, speed, x, y, scale=1.0, alpha=1.0):
    return Item(spr, anchor=(0.5, 0.5), x=x, y=y, scale=scale, alpha=alpha, track=lambda t: dict(rot=speed * t))


_G = {}


def goddess_items(x, y, scale, t_blink=(1.7, 3.9, 6.3), halo=True, alpha=None, bob=True):
    """The smiling Devi with a big halo; blinks now and then; anchor = sprite centre."""
    if not _G:
        _G["open"], _G["closed"], _G["halo"] = T.goddess("open"), T.goddess("closed"), T.halo(380)
    head_dy = (390 - 600) * scale  # head centre relative to the sprite centre
    out = []

    def tr(t, closed=False):
        a = 1.0 if alpha is None else alpha(t)
        blink = any(b <= t < b + 0.14 for b in t_blink)
        a = a * (1.0 if blink == closed else 0.0)
        return dict(y=y + (6 * math.sin(t * 1.6) if bob else 0), alpha=a)
    if halo:
        out.append(Item(_G["halo"], anchor=(0.5, 0.5), x=x, scale=scale, track=lambda t: dict(
            y=y + head_dy - 40 * scale + (6 * math.sin(t * 1.6) if bob else 0), rot=4 * t,
            alpha=1.0 if alpha is None else alpha(t))))
    out.append(Item(_G["open"], anchor=(0.5, 0.5), x=x, scale=scale, track=lambda t: tr(t)))
    out.append(Item(_G["closed"], anchor=(0.5, 0.5), x=x, scale=scale, track=lambda t: tr(t, True)))
    return out


def label(text, size=56, ink=(110, 20, 20), paper=(255, 244, 214), border=(236, 140, 40)):
    return P.text_card(text, size=size, kind="sans", ink=ink, paper=paper, border=border, padx=30, pady=14, seed=hash(text) % 100)


def drop_in(spr, t_in, x, y, rot=-2):
    return Item(spr, anchor=(0.5, 0.5), wobble=0.6, track=lambda t: dict(
        x=x, y=kf(t, [(t_in, y - 260), (t_in + 0.45, y + 12), (t_in + 0.6, y)]),
        alpha=kf(t, [(t_in, 0), (t_in + 0.15, 1)]), rot=kf(t, [(t_in, rot * 4), (t_in + 0.6, rot)])))


def hook_texts(t_in=0.0):
    en = P.text_plain(HOOK_EN, size=60, kind="latin", fill=(255, 214, 70), stroke=7, stroke_fill=(90, 10, 30),
                      glow_col=(255, 120, 60))
    hi = P.text_card(HOOK_HI, size=66, kind="sans", ink=(255, 246, 220), paper=(176, 18, 52), border=(255, 196, 54), padx=34,
                     pady=16, seed=8)
    return [
        Item(en, anchor=(0.5, 0.5), x=W / 2, track=lambda t: dict(y=230, scale=kf(t, [(t_in, 0.6), (t_in + 0.25, 1.06), (t_in + 0.4, 1.0)]),
                                                                    alpha=kf(t, [(t_in, 0), (t_in + 0.12, 1)]))),
        Item(hi, anchor=(0.5, 0.5), x=W / 2, wobble=0.5, track=lambda t: dict(
            y=kf(t, [(t_in + 0.2, 220), (t_in + 0.55, 372), (t_in + 0.65, 362)]), alpha=kf(t, [(t_in + 0.2, 0), (t_in + 0.35, 1)]))),
    ]


def sky(top, bottom, mid=None, seed=1):
    return P.sky(W, H, top, bottom, mid=mid, seed=seed)


_C = {}


def C(name, fn):
    if name not in _C:
        _C[name] = fn()
    return _C[name]


def nilachal_bg(dusk=False):
    if dusk:
        bg = sky((70, 40, 130), (255, 170, 110), mid=(220, 100, 140), seed=21)
    else:
        bg = sky((80, 170, 240), (255, 214, 170), mid=(160, 210, 245), seed=22)
    place(bg, P.sun(70, (255, 236, 150)), 830, 420)
    place(bg, T.thick(P.mountains(1400, 600, 5, (130, 150, 210) if not dusk else (120, 90, 170), seed=23, lo=0.25, hi=0.5, snow=False), 4), 540, 1010)
    place(bg, C("hill_far", lambda: T.hill(1300, 420, (90, 190, 110), seed=24, peak=0.3)), 260, 1260)
    return bg


def cave_bg(seed=31):
    bg = T.radial(W, H, (255, 176, 96), (46, 18, 22), cx=0.5, cy=0.68, r=0.75, seed=seed)
    rng = random.Random(seed)
    for k in range(9):  # rock wall shapes
        x = rng.uniform(-100, W + 100)
        y = rng.choice([rng.uniform(-100, 500), rng.uniform(1600, 2000)])
        place(bg, T.thick(P.build(420, 320, [P.cut(P.ell(210, 160, 200, 150), (70, 40, 36))], seed=k, shadow=False), 4), x, y)
    return bg


def people(n=6, seed=50):
    robes = [(255, 150, 0), (230, 30, 60), (40, 160, 200), (250, 210, 40), (150, 60, 170), (40, 170, 100)]
    return [T.outline_spr(P.person(robe=robes[k % 6], skin=(206, 146, 104), seed=seed + k, sash=(255, 230, 140)), 5) for k in range(n)]


# ---------------------------------------------------------------- scenes

def build_scenes(segs, total):
    starts = [segs[g[0]]["start"] for g in GROUPS]
    starts[0] = 0.0
    ends = starts[1:] + [total]
    rel = lambda g, i: segs[i]["start"] - starts[g]  # noqa: E731
    sub = lambda i, k: segs[i]["chunks"][min(k, len(segs[i]["chunks"]) - 1)][1]  # noqa: E731
    dur = lambda g: ends[g] - starts[g]  # noqa: E731
    scenes = []
    big_rays = C("rays", lambda: T.rays(2600, 2600, (255, 236, 160), n=20, alpha=130))

    # A: hook - goddess with halo on light red, bilingual hook text (in the first 2 s)
    d = dur(0)
    bg = T.radial(W, H, *LIGHT_RED, cy=0.5, r=0.95, seed=1)
    items = [spin(big_rays, 6, W / 2, 1050)] + goddess_items(W / 2, 1290, 1.02, t_blink=(1.6,)) + hook_texts(0.0)
    s = Scene(d, bg, items, camera=lambda t, d=d: (1 + 0.05 * t / d, W / 2, 1000), captions=False, fade_in=0)
    scenes.append(s)

    # B: Assam, Guwahati - Nilachal hill above the Brahmaputra, temple on top
    d = dur(1)
    bg = nilachal_bg()
    m = sub(1, 1) - starts[1]
    items = [
        Item(C("cloud", T.cloud), track=lambda t: dict(x=200 + 20 * t, y=520), alpha=0.95),
        Item(C("hill", lambda: T.hill(1250, 640, (60, 170, 80), seed=25)), x=540, y=1640),
        Item(C("temple", T.temple), x=540, y=1080, scale=0.62),
        Item(C("river", lambda: T.river(1300, 420)), x=540, y=1990),
        drop_in(label("असम | गुवाहाटी", 60), 0.2, W / 2, 470),
        drop_in(label("नीलाचल पर्वत", 52, paper=(230, 255, 220)), max(0.6, m - 0.3), 540, 820, rot=3),
    ]
    scenes.append(Scene(d, bg, items, caption_y=1500))

    # C: Daksha's yajna - fire, Sati (eyes closed, peaceful) dissolves into light
    d = dur(2)
    bg = T.radial(W, H, (255, 190, 90), (80, 16, 40), cy=0.62, r=0.85, seed=41)
    fl = C("flame", T.flame)
    f0 = d * 0.55
    items = [Item(C("orb_sun", lambda: T.soft_light(420, (255, 220, 150), 230)), anchor=(0.5, 0.5), x=540, track=lambda t: dict(
        y=700, scale=kf(t, [(f0, 0.3), (d, 1.6)]), alpha=kf(t, [(f0 - 0.2, 0), (f0 + 0.3, 1), (d, 0.7)])))]
    fade = lambda t: kf(t, [(0, 1), (f0, 1), (d - 0.2, 0)])  # noqa: E731
    items += goddess_items(540, 760, 0.5, t_blink=(), alpha=fade, bob=False)[:1]  # halo only
    items.append(Item(C("sati_closed", lambda: T.goddess("closed")), anchor=(0.5, 0.5), x=540, y=760, scale=0.5,
                      track=lambda t: dict(alpha=fade(t))))
    for k, (x, sc) in enumerate([(380, 0.8), (540, 1.1), (700, 0.85)]):
        items.append(Item(fl, x=x, y=1440, scale=sc * 0.8, track=lambda t, k=k, sc=sc: dict(
            scale=sc * 0.8 * (1 + 0.06 * math.sin(t * 9 + k * 2)), rot=3 * math.sin(t * 5 + k))))
    items.append(Item(C("kund", T.kund), x=540, y=1560, scale=1.1))
    s = Scene(d, bg, items, caption_y=1720, camera=lambda t, d=d: (1.0 if t < d / 2 else 1.15, W / 2, 960 if t < d / 2 else 1000))
    s.shots = False  # two framings of our own (wide, then closer) so Sati is never cut off
    scenes.append(s)

    # D: Mahadev carries Sati across the universe (glowing silhouette, stars)
    d = dur(3)
    bg = P.stars(sky((14, 14, 60), (110, 50, 150), mid=(50, 30, 110), seed=51), n=260, region=(0, 0, 1, 1))
    place(bg, P.moon(80, sky_col=(30, 20, 80)), 840, 360)
    for k, (x, y, r, c) in enumerate([(200, 380, 40, (255, 170, 90)), (900, 1250, 28, (140, 220, 255))]):
        place(bg, T.orb(r, c), x, y)
    md = C("mahadev", T.mahadev_carry)
    items = [Item(md, x=540, y=1460, scale=1.05, bob=8, bob_speed=3, track=lambda t, d=d: dict(
        x=kf(t, [(0, 360), (d, 700)], e=lambda u: u), rot=-2))]
    scenes.append(Scene(d, bg, items, caption_y=1680))

    # E: Vishnu's Sudarshan chakra
    d = dur(4)
    bg = T.radial(W, H, (255, 240, 170), (220, 70, 40), cy=0.45, r=0.85, seed=61)
    items = [spin(big_rays, -10, W / 2, 860), spin(C("chakra", T.chakra), 120, W / 2, 860),
             drop_in(label("सुदर्शन चक्र", 60), 0.4, W / 2, 360)]
    s = Scene(d, bg, items, camera=lambda t, d=d: (kf(t, [(0, 1.0), (d, 1.12)]), W / 2, 900))
    s.shots = False
    scenes.append(s)

    # F: glowing parts of Sati fall across the land - Shakti Peeths
    d = dur(5)
    bg = sky((40, 30, 110), (255, 170, 120), mid=(170, 70, 140), seed=71)
    place(bg, T.thick(P.mountains(1400, 700, 6, (110, 80, 160), seed=72, lo=0.2, hi=0.45, snow=False), 4), 540, 1150)
    place(bg, C("hill_a", lambda: T.hill(900, 520, (70, 160, 90), seed=73, peak=0.4)), 260, 1560)
    place(bg, C("hill_b", lambda: T.hill(900, 560, (50, 140, 80), seed=74, peak=0.6)), 860, 1640)
    items = []
    rng = random.Random(75)
    for k in range(9):
        x0, x1 = rng.uniform(100, 980), rng.uniform(80, 1000)
        y1 = rng.uniform(1250, 1600)
        t0 = 0.2 + k * (d - 1.2) / 9
        o = C("orb", lambda: T.orb(26))
        items.append(Item(o, anchor=(0.5, 0.5), track=lambda t, x0=x0, x1=x1, y1=y1, t0=t0: dict(
            x=kf(t, [(t0, x0), (t0 + 0.8, x1)]), y=kf(t, [(t0, -60), (t0 + 0.8, y1)], e=lambda u: u * u),
            alpha=kf(t, [(t0 - 0.01, 0), (t0, 1)]))))
        items.append(Item(C("glow_s", lambda: T.soft_light(90, (255, 220, 130), 220)), anchor=(0.5, 0.5), x=x1, y=y1,
                          track=lambda t, t0=t0: dict(alpha=kf(t, [(t0 + 0.75, 0), (t0 + 0.95, 1)]),
                                                     scale=kf(t, [(t0 + 0.75, 0.3), (t0 + 1.1, 1.0)]))))
    items.append(drop_in(label("शक्तिपीठ", 62), d * 0.45, W / 2, 560))
    scenes.append(Scene(d, bg, items, caption_y=1760))

    # G: one light falls on Nilachal - burst of light
    d = dur(6)
    bg = nilachal_bg(dusk=True)
    hit = d * 0.35
    items = [
        Item(C("hill", None), x=540, y=1640),
        Item(C("temple_ghost", lambda: T.temple()), x=540, y=1080, scale=0.62, track=lambda t: dict(alpha=kf(t, [(hit, 0), (d * 0.8, 1)]))),
        Item(big_rays, anchor=(0.5, 0.5), x=540, y=1000, track=lambda t: dict(alpha=kf(t, [(hit, 0), (hit + 0.4, 1)]), rot=6 * t)),
        Item(C("burst", lambda: T.soft_light(400, (255, 230, 150), 255)), anchor=(0.5, 0.5), x=540, y=1000,
             track=lambda t: dict(scale=kf(t, [(hit, 0.1), (hit + 0.5, 1.3), (d, 1.0)]), alpha=kf(t, [(hit - 0.01, 0), (hit, 1), (d, 0.6)]))),
        Item(C("orb_big", lambda: T.orb(40)), anchor=(0.5, 0.5), x=540, track=lambda t: dict(
            y=kf(t, [(0, -80), (hit, 1000)], e=lambda u: u * u), alpha=kf(t, [(hit, 1), (hit + 0.1, 0)]))),
        Item(C("river", None), x=540, y=1990),
    ]
    scenes.append(Scene(d, bg, items, caption_y=1500))

    # H: no idol - the cave, the sacred rock, the spring
    d = dur(7)
    bg = cave_bg()
    m8 = rel(7, 8)
    dy = C("diya", lambda: T.outline_spr(P.diya(), 4))
    items = [
        Item(C("shila0", lambda: T.shila(0.0)), x=540, y=1420, scale=1.08),
        Item(C("water0", lambda: T.water_line(260, 0.0)), anchor=(0.5, 1.0), x=545, y=1330, track=lambda t: dict(
            alpha=kf(t, [(m8, 0.2), (m8 + 1, 1)]), scale=1 + 0.03 * math.sin(t * 6))),
        Item(dy, x=150, y=1380, scale=1.6), Item(dy, x=930, y=1380, scale=1.6),
        Item(dy, x=300, y=1480, scale=1.3), Item(dy, x=780, y=1480, scale=1.3),
        drop_in(label("कोई मूर्ति नहीं", 62), 0.3, W / 2, 600),
        drop_in(label("गर्भगृह | शिला + जलधारा", 50, paper=(220, 245, 255)), m8 + 0.2, W / 2, 760, rot=2),
    ]
    scenes.append(Scene(d, bg, items, caption_y=1700))

    # I: Ambubachi Mela - rain, temple doors shut for three days
    d = dur(8)
    bg = sky((60, 80, 120), (150, 170, 190), seed=81)
    rn = C("rain", lambda: T.rain(W, H))
    cl = C("cloud_d", lambda: T.cloud(520, (120, 130, 160)))
    items = [
        Item(C("doors0", lambda: T.doors(0.0)), x=540, y=1640, scale=1.08),
        Item(C("cloth", T.red_cloth), anchor=(0.5, 0.5), x=540, y=1160, scale=0.9, wobble=2),
        Item(cl, track=lambda t: dict(x=260 + 15 * t, y=420)), Item(cl, track=lambda t: dict(x=880 - 12 * t, y=560)),
        Item(rn, anchor=(0, 0), x=0, track=lambda t: dict(y=-H + (t * 1400) % H), alpha=0.8),
        Item(rn, anchor=(0, 0), x=0, track=lambda t: dict(y=(t * 1400) % H), alpha=0.8),
        drop_in(label("अंबुबाची मेला | जून", 60), 0.2, W / 2, 600),
        drop_in(label("3 दिन मंदिर बंद", 56, paper=(255, 225, 225)), rel(8, 9) + 1.4, W / 2, 740, rot=2),
    ]
    scenes.append(Scene(d, bg, items, caption_y=1760))

    # J: folk belief - the spring turns red (gentle, symbolic)
    d = dur(9)
    bg = cave_bg(33)
    red_at = sub(10, 1) - starts[9]
    items = [
        Item(C("shila0", None), x=540, y=1420, scale=1.08),
        Item(C("shila1", lambda: T.shila(1.0)), x=540, y=1420, scale=1.08, track=lambda t: dict(alpha=kf(t, [(red_at - 0.3, 0), (red_at + 1.2, 1)]))),
        Item(C("water1", lambda: T.water_line(260, 1.0)), anchor=(0.5, 1.0), x=545, y=1330, track=lambda t: dict(
            alpha=kf(t, [(red_at - 0.3, 0), (red_at + 1.2, 1)]))),
        Item(C("glow_r", lambda: T.soft_light(360, (255, 90, 90), 160)), anchor=(0.5, 0.5), x=540, y=1260,
             track=lambda t: dict(alpha=kf(t, [(red_at, 0), (red_at + 1.4, 1)]), scale=1 + 0.05 * math.sin(t * 3))),
        drop_in(label("लोक मान्यता", 60, paper=(255, 236, 200)), 0.2, W / 2, 600),
    ]
    scenes.append(Scene(d, bg, items, caption_y=1700))

    # K: 4th day - doors open, light, the smiling Devi, devotees receive red cloth
    d = dur(10)
    bg = sky((255, 200, 120), (255, 236, 190), seed=91)
    op = 0.6
    ppl = C("people", people)
    items = [Item(C("doors1", lambda: T.doors(1.0)), x=540, y=1640, scale=1.08, track=lambda t: dict(alpha=kf(t, [(op, 0), (op + 0.4, 1)]))),
             Item(C("doors0", None), x=540, y=1640, scale=1.08, track=lambda t: dict(alpha=kf(t, [(op, 1), (op + 0.4, 0)]))),
             Item(big_rays, anchor=(0.5, 0.5), x=540, y=1050, track=lambda t: dict(alpha=kf(t, [(op, 0), (op + 0.6, 1)]), rot=5 * t))]
    items += goddess_items(540, 1040, 0.56, t_blink=(2.4,), alpha=lambda t: kf(t, [(op + 0.2, 0), (op + 0.9, 1)]))
    for k in range(6):
        x = 120 + k * 168
        items.append(Item(ppl[k], x=x, y=1900, scale=1.25, bob=5, bob_speed=4, phase=k))
    cloth = C("cloth", None)
    for k in range(3):
        t0 = d * 0.45 + k * 0.5
        items.append(Item(cloth, anchor=(0.5, 0.5), scale=0.45, track=lambda t, k=k, t0=t0: dict(
            x=kf(t, [(t0, 540), (t0 + 1.0, 260 + k * 280)]), y=kf(t, [(t0, 1300), (t0 + 1.0, 1520)]),
            alpha=kf(t, [(t0, 0), (t0 + 0.2, 1)]), rot=kf(t, [(t0, 0), (t0 + 1, 20 - k * 20)]))))
    items.append(drop_in(label("चौथा दिन | प्रसाद: लाल वस्त्र", 50), d * 0.4, W / 2, 420))
    s = Scene(d, bg, items, caption_y=1720, camera=lambda t, d=d: (
        (1.0, W / 2, H / 2) if t < d / 3 else (1.2, W / 2, 1000) if t < 2 * d / 3 else (1.12, W / 2, 1300)))
    s.shots = False  # wide / goddess / devotees, cut every ~2 s
    scenes.append(s)

    # L: not shame... Shakti
    d = dur(11)
    bg = T.radial(W, H, *LIGHT_RED, cy=0.5, r=0.95, seed=2)
    k2 = sub(12, 1) - starts[11]
    items = [spin(big_rays, 6, W / 2, 1100)] + goddess_items(W / 2, 1300, 0.92, t_blink=(1.2, 3.6))
    items.append(drop_in(P.text_card("लज्जा नहीं...", size=70, kind="sans", ink=(110, 20, 20), seed=12), 0.3, W / 2, 230))
    items.append(Item(P.text_plain("शक्ति", size=150, kind="sans", fill=(255, 214, 70), stroke=8, stroke_fill=(120, 10, 40)),
                      anchor=(0.5, 0.5), x=W / 2, track=lambda t: dict(y=410, scale=kf(t, [(k2, 0.3), (k2 + 0.3, 1.12), (k2 + 0.45, 1)]),
                                                                       alpha=kf(t, [(k2, 0), (k2 + 0.15, 1)]))))
    scenes.append(Scene(d, bg, items, caption_y=1540))

    # M: end card
    d = dur(12)
    bg = T.radial(W, H, (255, 220, 150), (200, 40, 70), cy=0.45, r=0.95, seed=3)
    items = [spin(big_rays, 8, W / 2, 900)] + goddess_items(W / 2, 1150, 0.86, t_blink=(1.0,))
    items.append(Item(P.text_plain("जय माँ कामाख्या", size=110, kind="sans", fill=(255, 226, 90), stroke=7, stroke_fill=(120, 10, 40)),
                      anchor=(0.5, 0.5), x=W / 2, track=lambda t: dict(y=230, scale=kf(t, [(0, 0.4), (0.35, 1.08), (0.5, 1)]),
                                                                       alpha=kf(t, [(0, 0), (0.2, 1)]))))
    items.append(drop_in(P.text_card("सब्सक्राइब करें\nसनातन धर्म कथाएँ", size=62, kind="sans", ink=(255, 244, 220), paper=(150, 16, 46),
                                     border=(255, 196, 54), seed=14), 0.5, W / 2, 1700))
    scenes.append(Scene(d, bg, items, captions=False))

    # sound: quiet bell at the start, soft whooshes on cuts, shimmer on divine moments (engine keeps them very low)
    sfx = [(0.1, "bell", 0.5)]
    sfx += [(s - 0.3, "whoosh", 0.3) for s in starts[1:]]
    sfx += [(starts[4] + 0.1, "boom", 0.4), (starts[6] + dur(6) * 0.35, "shimmer", 0.6), (starts[10] + 0.6, "bell", 0.5),
            (starts[11] + sub(12, 1) - starts[11], "shimmer", 0.6), (starts[12] + 0.1, "bell", 0.6)]
    return scenes, sfx


# ---------------------------------------------------------------- run

def main():
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    if "--thumb" in sys.argv:
        return thumbnail()
    voice, segs = narrate(LINES, WORK)
    total = len(voice) / 44100
    scenes, sfx = build_scenes(segs, total)
    caps = [c for s in segs for c in s["chunks"]]
    film = Film(W, H, scenes, captions=caps, caption_y=1470, caption_size=60)
    if "--stills" in sys.argv:
        return stills(film)
    preview = float(sys.argv[sys.argv.index("--preview") + 1]) if "--preview" in sys.argv else None
    audio, _ = build_audio(voice, sfx, WORK, music_gain=0.06, sfx_scale=0.05)
    out = os.path.join(OUT, "short1-preview.mp4" if preview else "short1.mp4")
    film.render(audio, out, WORK, preview=preview)
    if not preview:
        from engine import finish
        finish(os.path.join(WORK, "segs.txt"), audio, out, W, H, WORK)  # watermark + loudness
    print("done", out, round(film.dur, 1), "s")


def stills(film):
    """One frame from the middle of each scene on a contact sheet, plus the hook frame at 1 s."""
    import numpy as np
    frames = []
    for s in film.scenes:
        t = s.start + s.dur * (0.7 if s is not film.scenes[0] else 0.5)
        frames.append(Image.fromarray(film.frame(int(t * 30))))
    Image.fromarray(film.frame(30)).save(os.path.join(OUT, "short1-hook.jpg"), quality=90)
    tw, th = 360, 640
    cols = 5
    rows = math.ceil(len(frames) / cols)
    sheet = Image.new("RGB", (cols * (tw + 12) + 12, rows * (th + 60) + 12), (30, 20, 30))
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    f = P.font("latin", 30)
    for i, fr in enumerate(frames):
        x, y = 12 + (i % cols) * (tw + 12), 12 + (i // cols) * (th + 60)
        sheet.paste(fr.resize((tw, th)), (x, y))
        d.text((x + 6, y + th + 8), f"{i + 1}. {round(film.scenes[i].start, 1)}s", font=f, fill=(255, 230, 200))
    p = os.path.join(OUT, "short1-stills.jpg")
    sheet.save(p, quality=88)
    print("stills", p, round(film.dur, 1), "s")


def thumbnail():
    """Shorts thumbnail 1080x1920: goddess + bilingual hook."""
    bg = T.radial(W, H, *LIGHT_RED, cy=0.5, r=0.95, seed=1)
    items = [spin(T.rays(2600, 2600, (255, 236, 160), n=20, alpha=130), 0, W / 2, 1050)] + goddess_items(W / 2, 1290, 1.02, t_blink=()) + hook_texts(-1)
    items.append(Item(label("माँ कामाख्या | असम", 58), anchor=(0.5, 0.5), x=W / 2, y=1820))
    sc = Scene(5, bg, items, captions=False)
    img = sc.render(2.0, W, H).convert("RGB")
    p = os.path.join(OUT, "short1-thumbnail.jpg")
    img.save(p, quality=92)
    print("thumb", p)


if __name__ == "__main__":
    main()

"""Short 3: वैकुंठ द्वार से गुज़रने पर क्या होता है? (Tirumala traditions)

Run:  python3 short3.py --stills | python3 short3.py
"""
import math

from common import (A, C, H, P, W, Item, Scene, chunk_mark, end_card, falling, hook_card, kf, rays, spr, tag,
                    timing)
from short1 import Anim, floor, run, temple_bg

LINES = [
    "वैकुंठ द्वार से गुज़रने पर... क्या होता है?",  # 0 hook
    "तिरुमला में इस दिन को, मुक्कोटि एकादशी भी कहते हैं।",  # 1
    "मान्यता है, इस दिन दर्शन का पुण्य... तीन करोड़ एकादशियों के बराबर है।",  # 2
    "भक्त व्रत रखते हैं, और रात भर जागकर, गोविंदा का नाम जपते हैं।",  # 3
    "एकादशी की भोर में, गर्भगृह के पास का... वैकुंठ द्वार खुलता है।",  # 4
    "भक्त परिक्रमा करते हुए, धीरे-धीरे इस द्वार से गुज़रते हैं।",  # 5
    "उसी दिन, मलयप्पा स्वामी, श्रीदेवी और भूदेवी के साथ, स्वर्ण रथ पर दर्शन देते हैं।",  # 6
    "और अगले दिन, द्वादशी को, स्वामी पुष्करिणी में चक्र स्नान होता है।",  # 7
    "लोक मान्यता है, उस दिन पुष्करिणी में... सभी तीर्थों का जल आ मिलता है।",  # 8
    "पर भक्तों के लिए, सबसे बड़ा सुख है... बालाजी के दर्शन।",  # 9
    "इस साल, बीस से उनतीस दिसंबर तक... गोविंदा गोविंदा!",  # 10
    "ॐ नमो वेंकटेशाय!",  # 11
]


def build(segs, total):
    starts, ends = timing(segs, total, len(LINES))
    dur = lambda g: ends[g] - starts[g]  # noqa: E731
    sfx = [(0.15, "bell", 0.5)] + [(s - 0.3, "whoosh", 0.3) for s in starts[1:]]
    scenes = []
    frames = spr("door_frames", lambda: [A.door(u=k / 15, light=min(1, k / 10)) for k in range(16)])
    pil = spr("pil", lambda: A.pillar(1100))
    balaji = spr("balaji", lambda: C.deity("balaji"))
    man, woman, priest = (spr(k, lambda k=k: C.devotee(k)) for k in ("man", "woman", "priest"))
    lit = spr("lit", lambda: A.diya(True))
    warm = ((240, 160, 80), (250, 210, 140), (190, 120, 70))

    # 0 hook: the glowing door
    d = dur(0)
    items = [Item(rays(), anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=950, rot=t * 10)),
             Item(pil, x=90, y=1420), Item(pil, x=990, y=1420),
             Item(frames[6], x=540, y=1420, scale=1.1, wobble=0.3),
             hook_card("वैकुंठ द्वार से गुज़रने पर...\nक्या होता है?")]
    scenes.append(Scene(d, temple_bg(*warm, seed=30), items, captions=False,
                        camera=lambda t: (1 + 0.03 * max(t, 0), 540, 960), fade_in=0.0))

    # 1 Tirumala: Mukkoti Ekadashi
    d = dur(1)
    bg = P.sky(W, H, (90, 170, 240), (200, 235, 255), seed=31)
    items = [Item(A.cloud_c(380), track=lambda t: dict(x=200 + 20 * t, y=420)),
             Item(spr("hills", lambda: A.hills7(W + 40, 1000)), x=540, y=1940),
             Item(spr("gop", lambda: A.gopuram(560)), x=330, y=1180, scale=0.8),
             Item(spr("vim", lambda: A.vimana(380)), x=650, y=1190, wobble=0.3),
             Item(tag("मुक्कोटि एकादशी", 78, 5), anchor=(0.5, 0.5), wobble=0.5,
                  track=lambda t: dict(x=540, y=kf(t, [(0, 200), (0.4, 330)]), scale=kf(t, [(0, 0.6), (0.4, 1.0)])))]
    scenes.append(Scene(d, bg, items))

    # 2 belief: merit of three crore Ekadashis (counter rolls up)
    d = dur(2)
    m = chunk_mark(segs, starts, 2, -1, 1)
    nums = spr("nums", lambda: [P.text_plain(s, size=200, fill=(255, 255, 255), stroke=10, stroke_fill=C.INK,
                                             glow_col=(255, 150, 40)) for s in ("1", "100", "1 लाख", "1 करोड़", "3 करोड़")])
    bg = P.stars(P.sky(W, H, (60, 20, 80), (230, 120, 80), seed=32), n=90)
    items = [Anim(nums, lambda t: (t - m) / 1.4, x=540, y=820, anchor=(0.5, 0.5)),
             Item(tag("मान्यता", 66, 3), anchor=(0.5, 0.5), x=540, y=330, wobble=0.5),
             Item(P.text_card("एकादशियों का पुण्य", size=70, seed=11), anchor=(0.5, 0.5), x=540, y=1100,
                                  track=lambda t: dict(alpha=kf(t, [(m + 1.2, 0), (m + 1.5, 1)])))]
    items += [Item(lit, x=x, y=1420, scale=1.0) for x in (140, 340, 740, 940)]
    sc = Scene(d, bg, items, camera=lambda t: (1 + 0.03 * max(t, 0), 540, 900))
    sc.shots = False  # the counter must stay whole in frame
    scenes.append(sc)
    sfx.append((starts[2] + m + 1.3, "shimmer", 0.5))

    # 3 night vigil: fasting, chanting Govinda
    d = dur(3)
    bg = P.stars(P.sky(W, H, (14, 18, 60), (60, 50, 120), seed=33), n=160)
    floor(bg, (70, 55, 80), 1380, 34)
    gov = spr("gov", lambda: P.text_plain("गोविंदा", size=80, fill=(255, 220, 90)))
    items = [Item(A.ekadashi_moon(100), x=820, y=380, anchor=(0.5, 0.5)),
             Item(woman, x=250, y=1420, scale=0.9), Item(priest, x=540, y=1400, scale=0.9), Item(man, x=830, y=1420, scale=0.9),
             Item(lit, x=150, y=1450), Item(lit, x=930, y=1450)]
    for k in range(5):
        t0 = 0.3 + k * 0.7
        x0 = (250, 540, 830, 400, 700)[k]
        items.append(Item(gov, anchor=(0.5, 0.5), track=lambda t, t0=t0, x0=x0: dict(
            x=x0 + 20 * math.sin(t * 2), y=kf(t, [(t0, 760), (t0 + 2.0, 380)]),
            alpha=kf(t, [(t0, 0), (t0 + 0.3, 1), (t0 + 1.6, 1), (t0 + 2.0, 0)]))))
    scenes.append(Scene(d, bg, items, caption_y=1600))

    # 4 at Ekadashi dawn the door opens
    d = dur(4)
    m = chunk_mark(segs, starts, 4, -1, 1)
    bg = P.sky(W, H, (90, 80, 160), (255, 170, 110), mid=(240, 130, 130), seed=35)
    floor(bg, (150, 100, 80), 1380, 36)
    items = [Item(P.sun(90), x=540, y=520, anchor=(0.5, 0.5), track=lambda t: dict(y=kf(t, [(0, 600), (d, 480)]))),
             Item(rays(), anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=900, rot=t * 8, alpha=kf(t, [(m, 0), (m + 1.0, 0.9)]))),
             Item(pil, x=90, y=1420), Item(pil, x=990, y=1420),
             Anim(frames, lambda t: (t - m) / 1.4, x=540, y=1420, scale=1.1)]
    scenes.append(Scene(d, bg, items))
    sfx.append((starts[4] + m, "shimmer", 0.6))

    # 5 devotees walk through in a line (pradakshina)
    d = dur(5)
    items = [Item(rays(), anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=900, rot=t * 9, alpha=0.9)),
             Item(pil, x=90, y=1420), Item(pil, x=990, y=1420),
             Item(frames[-1], x=540, y=1420, scale=1.1)]
    line = [woman, man, priest, woman, man]
    for k, who in enumerate(line):
        t0 = k * 0.7
        items.append(Item(who, bob=6, bob_speed=7, phase=k, track=lambda t, t0=t0: dict(
            x=kf(t, [(t0, -150), (t0 + 2.4, 540)], e=lambda u: u), y=kf(t, [(t0, 1880), (t0 + 2.4, 1320)], e=lambda u: u),
            scale=kf(t, [(t0, 0.85), (t0 + 2.4, 0.35)], e=lambda u: u), alpha=kf(t, [(t0 + 2.0, 1), (t0 + 2.4, 0)]))))
    scenes.append(Scene(d, temple_bg(*warm, seed=37), items, caption_y=300))

    # 6 golden chariot with Malayappa Swamy, Sridevi and Bhudevi
    d = dur(6)
    bg = P.sky(W, H, (110, 190, 245), (230, 245, 255), seed=38)
    floor(bg, (200, 170, 120), 1600, 39)
    cx = lambda t: kf(t, [(0, 1500), (d * 0.45, 540)], e=lambda u: 1 - (1 - u) ** 2)  # noqa: E731
    ch = spr("chariot", A.chariot)
    sri, bhu = spr("sri", lambda: A.goddess("sridevi")), spr("bhu", lambda: A.goddess("bhudevi"))
    S = 0.95
    items = [Item(ch, y=1720, scale=S, track=lambda t: dict(x=cx(t))),
             Item(sri, y=1720 - 300 * S, scale=0.62, track=lambda t: dict(x=cx(t) - 230 * S)),
             Item(bhu, y=1720 - 300 * S, scale=0.62, track=lambda t: dict(x=cx(t) + 230 * S)),
             Item(balaji, y=1720 - 300 * S, scale=0.5, track=lambda t: dict(x=cx(t))),
             Item(spr("rail", A.chariot_rail), anchor=(0.5, 1.0), y=1720 - 300 * S + 30, scale=S, track=lambda t: dict(x=cx(t))),
             ] + falling(12, 0.5, 4)
    sc = Scene(d, bg, items, caption_y=330)
    scenes.append(sc)

    # 7 Dwadashi: Chakra Snanam in Swami Pushkarini
    d = dur(7)
    m = d * 0.55
    bg = P.sky(W, H, (120, 200, 250), (230, 245, 255), seed=40)
    floor(bg, (200, 180, 140), 900, 41)
    tank = spr("tank", A.pushkarini)
    chak = spr("chakra", A.chakra_big)
    splash = spr("flash_w", lambda: A.flash(200, (200, 235, 255)))
    items = [Item(tank, x=540, y=1420),
             Item(chak, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=kf(t, [(0.2, 200), (m, 1000)]), rot=(t * 120) % 360,
                                                                 scale=kf(t, [(0.2, 0.9), (m, 0.6)]), alpha=kf(t, [(m, 1), (m + 0.3, 0)]))),
             Item(splash, anchor=(0.5, 0.5), x=540, y=1010, track=lambda t: dict(scale=kf(t, [(m, 0.1), (m + 0.3, 1.0), (m + 0.6, 0.4)]),
                                                                                alpha=kf(t, [(m, 0), (m + 0.1, 1), (m + 0.6, 0)]))),
             Item(tag("चक्र स्नान", 70, 8), anchor=(0.5, 0.5), x=540, y=330, wobble=0.5)]
    scenes.append(Scene(d, bg, items))
    sfx.append((starts[7] + m, "shimmer", 0.5))

    # 8 belief: all holy waters join the tank
    d = dur(8)
    dot = spr("gdot", lambda: P.glow(P.dot(24, (255, 240, 170)), (255, 220, 120), radius=26, strength=1.8))
    items = [Item(tank, x=540, y=1420), Item(tag("लोक मान्यता"), anchor=(0.5, 0.5), x=540, y=330, wobble=0.5)]
    for k in range(18):
        a = 2 * math.pi * k / 18
        sx, sy = 540 + 700 * math.cos(a), 700 + 500 * math.sin(a) - 300
        t0 = (k % 6) * 0.4
        items.append(Item(dot, anchor=(0.5, 0.5), track=lambda t, sx=sx, sy=sy, t0=t0: dict(
            x=kf(t, [(t0, sx), (t0 + 1.6, 540)]), y=kf(t, [(t0, sy), (t0 + 1.6, 1030)]),
            alpha=kf(t, [(t0, 0), (t0 + 0.2, 1), (t0 + 1.4, 1), (t0 + 1.6, 0)]))))
    bg = P.sky(W, H, (60, 120, 200), (200, 230, 255), seed=42)
    floor(bg, (200, 180, 140), 900, 43)
    scenes.append(Scene(d, bg, items))

    # 9 the greatest joy: darshan of Balaji
    d = dur(9)
    items = [Item(rays(), anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=760, rot=t * 9, scale=1.2)),
             Item(balaji, x=540, y=1300, track=lambda t: dict(scale=kf(t, [(0, 0.85), (d, 0.98)]))),
             Item(woman, x=150, y=1430, scale=0.7), Item(man, x=930, y=1430, scale=0.7)] + falling(14, 0, 5)
    sc = Scene(d, P.sky(W, H, (255, 190, 60), (255, 240, 200), seed=44), items,
               camera=lambda t: (1 + 0.025 * max(t, 0), 540, 1000))
    sc.shots = False
    scenes.append(sc)
    sfx.append((starts[9] + 0.2, "shimmer", 0.5))

    # 10 this year 20-29 December; Govinda Govinda
    d = dur(10)
    m = chunk_mark(segs, starts, 10, -1, 1)
    cal = spr("cal", lambda: A.calendar("दिसंबर", "20-29", "2026", w=600, color=(200, 40, 50)))
    gg = P.text_plain("गोविंदा गोविंदा!", size=110, fill=(255, 220, 90))
    items = [Item(cal, anchor=(0.5, 0.5), wobble=0.8, track=lambda t: dict(x=540, y=760, scale=kf(t, [(0, 0.4), (0.4, 1.05), (0.55, 1.0)]))),
             Item(gg, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=1230, alpha=kf(t, [(m, 0), (m + 0.2, 1)]),
                                                               scale=kf(t, [(m, 1.5), (m + 0.3, 1.0)]))),
             Item(lit, x=170, y=1440, scale=1.2), Item(lit, x=910, y=1440, scale=1.2)] + falling(14, 0.3, 6)
    scenes.append(Scene(d, P.sky(W, H, (120, 30, 60), (240, 120, 80), seed=45), items))

    # 11 end card
    scenes.append(end_card(dur(11), "सब्सक्राइब करें"))
    sfx.append((starts[11] + 0.2, "bell", 0.6))
    return scenes, sfx


if __name__ == "__main__":
    run("short3", LINES, build)

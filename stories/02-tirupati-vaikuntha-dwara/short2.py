"""Short 2: वैकुंठ के द्वार इसी दिन क्यों खुलते हैं? (Madhu-Kaitabha, लोक मान्यता)

Run:  python3 short2.py --stills | python3 short2.py
"""
import math

from common import (A, C, H, P, W, Item, Scene, chunk_mark, end_card, falling, hook_card, kf, rays, spr, tag,
                    timing)
from short1 import Anim, floor, run, temple_bg

LINES = [
    "वैकुंठ के द्वार... इसी एक दिन क्यों खुलते हैं?",  # 0 hook
    "इसकी कथा जुड़ी है... दो असुरों से, मधु और कैटभ।",  # 1
    "सृष्टि के आरंभ में, उन्होंने ब्रह्मा जी से वेद चुरा लिए।",  # 2
    "तब भगवान विष्णु, वैकुंठ के उत्तर द्वार से निकले।",  # 3
    "भयंकर युद्ध हुआ... और भगवान वेद वापस ले आए।",  # 4
    "हारकर असुरों ने भगवान से... एक वरदान माँगा।",  # 5
    "प्रभु, जिस द्वार से आप निकले, वह इस दिन सबके लिए खुले।",  # 6
    "और जो भी उससे गुज़रे... उसे आपका धाम मिले।",  # 7
    "लोक मान्यता है, भगवान ने यह वरदान दे दिया।",  # 8
    "इसीलिए वैकुंठ एकादशी पर, मंदिरों में उत्तर द्वार खोला जाता है।",  # 9
    "कथाएँ ग्रंथों में अलग-अलग हैं... पर भाव एक ही है, भगवान की करुणा।",  # 10
    "ॐ नमो वेंकटेशाय!",  # 11
]


def heaven_bg(seed=9):
    return P.sky(W, H, (255, 170, 190), (255, 235, 180), mid=(255, 205, 170), seed=seed)


def storm_bg(seed=20):
    bg = P.sky(W, H, (30, 20, 50), (110, 50, 70), seed=seed)
    return bg


def build(segs, total):
    starts, ends = timing(segs, total, len(LINES))
    dur = lambda g: ends[g] - starts[g]  # noqa: E731
    sfx = [(0.15, "bell", 0.5)] + [(s - 0.3, "whoosh", 0.3) for s in starts[1:]]
    scenes = []
    gates = spr("gates", lambda: [A.heaven_gate(k / 11) for k in range(12)])
    vishnu = spr("vishnu", lambda: C.deity("vishnu"))
    madhu, kait = spr("madhu", lambda: A.asura("madhu")), spr("kait", lambda: A.asura("kaitabha"))
    madhu_p, kait_p = spr("madhu_p", lambda: A.asura("madhu", "pray")), spr("kait_p", lambda: A.asura("kaitabha", "pray"))
    brahma = spr("brahma", A.brahma)
    veda, veda_g = spr("veda", A.vedas), spr("veda_g", lambda: A.vedas(True))
    cloud = spr("cl", lambda: A.cloud_c(460, 2))
    flash = spr("flash", A.flash)
    chak = spr("chakra", A.chakra_big)

    # 0 hook: shut gates of Vaikuntha in the clouds
    d = dur(0)
    items = [Item(gates[0], x=540, y=1380), Item(cloud, track=lambda t: dict(x=170 + 10 * t, y=1450)),
             Item(cloud, track=lambda t: dict(x=930 - 10 * t, y=1440)), Item(spr("cl4", lambda: A.cloud_c(560, 4)), x=540, y=1470),
             hook_card("वैकुंठ के द्वार...\nइसी एक दिन क्यों खुलते हैं?")]
    scenes.append(Scene(d, heaven_bg(), items, captions=False, camera=lambda t: (1 + 0.03 * max(t, 0), 540, 960), fade_in=0.0))

    # 1 two asuras appear in a storm
    d = dur(1)
    m = chunk_mark(segs, starts, 1, 1)
    l1, l2 = P.text_card("मधु", size=70, seed=1), P.text_card("कैटभ", size=70, seed=2)
    items = [Item(madhu, x=300, y=1400, wobble=1.5, track=lambda t: dict(scale=kf(t, [(0.1, 0.2), (0.6, 1.0)]),
                                                                          alpha=kf(t, [(0.1, 0), (0.3, 1)]))),
             Item(kait, x=790, y=1400, wobble=1.5, phase=2, track=lambda t: dict(scale=kf(t, [(0.5, 0.2), (1.0, 1.0)]),
                                                                                    alpha=kf(t, [(0.5, 0), (0.7, 1)]))),
             Item(l1, anchor=(0.5, 0.5), x=300, y=500, track=lambda t: dict(alpha=kf(t, [(m + 0.4, 0), (m + 0.6, 1)]))),
             Item(l2, anchor=(0.5, 0.5), x=790, y=500, track=lambda t: dict(alpha=kf(t, [(m + 0.7, 0), (m + 0.9, 1)])))]
    sc = Scene(d, storm_bg(), items, camera=lambda t: (1 + 0.03 * max(t, 0), 540, 1000))
    sc.shots = False  # asuras grow in, then the names pop
    scenes.append(sc)
    sfx.append((starts[1] + 0.2, "boom", 0.3))

    # 2 they steal the Vedas from Brahma
    d = dur(2)
    bg = heaven_bg(21)
    run_x = lambda t: kf(t, [(d * 0.35, 520), (d * 0.95, 1350)], e=lambda u: u * u)  # noqa: E731
    items = [Item(cloud, x=260, y=1440), Item(brahma, x=330, y=1350, scale=0.9),
             Item(veda, anchor=(0.5, 0.5), track=lambda t: dict(x=kf(t, [(0, 230), (d * 0.35, 560)]) if t < d * 0.35 else run_x(t),
                                                                 y=kf(t, [(0, 1180), (d * 0.35, 760)]))),
             Item(kait, bob=8, bob_speed=9, track=lambda t: dict(x=kf(t, [(0, 1300), (d * 0.3, 760)]) if t < d * 0.35 else run_x(t) + 200,
                                                                   y=1440, scale=0.85))]
    scenes.append(Scene(d, bg, items))

    # 3 Vishnu comes out of the northern gate
    d = dur(3)
    m = chunk_mark(segs, starts, 3, 0, 1) + 0.6
    north = P.text_card("उत्तर द्वार", size=70, seed=8)
    items = [Item(rays(), anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=880, rot=t * 8, alpha=kf(t, [(0.2, 0), (1.2, 0.9)]))),
             Anim(gates, lambda t: (t - 0.2) / 1.0, x=540, y=1380),
             Item(vishnu, x=540, y=1400, track=lambda t: dict(alpha=kf(t, [(0.8, 0), (1.4, 1)]), scale=kf(t, [(0.8, 0.7), (d, 1.0)]),
                                                              y=kf(t, [(0.8, 1360), (d, 1420)]))),
             Item(spr("cl4", lambda: A.cloud_c(560, 4)), x=540, y=1470),
             Item(north, anchor=(0.5, 0.5), x=540, y=330, track=lambda t: dict(alpha=kf(t, [(m, 0), (m + 0.3, 1)])))]
    sc = Scene(d, heaven_bg(), items, camera=lambda t: (1 + 0.02 * max(t, 0), 540, 960))
    sc.shots = False
    scenes.append(sc)
    sfx.append((starts[3] + 0.3, "shimmer", 0.5))

    # 4 the battle; the Vedas come back
    d = dur(4)
    m = chunk_mark(segs, starts, 4, -1, 1)
    items = [Item(madhu, x=230, y=1420, scale=0.8, wobble=4, track=lambda t: dict(x=230 + 10 * math.sin(t * 9))),
             Item(kait, x=850, y=1420, scale=0.8, wobble=4, phase=1, track=lambda t: dict(x=850 + 10 * math.sin(t * 8 + 1))),
             Item(chak, anchor=(0.5, 0.5), track=lambda t: dict(x=540 + 330 * math.cos(t * 3), y=760 + 200 * math.sin(t * 6),
                                                                 rot=(t * 400) % 360, scale=0.8))]
    for k, (fx, fy) in enumerate(((300, 700), (780, 650), (540, 900), (250, 1000), (850, 950))):
        t0 = 0.4 + k * 0.45
        items.append(Item(flash, anchor=(0.5, 0.5), x=fx, y=fy, track=lambda t, t0=t0: dict(
            scale=kf(t, [(t0, 0.1), (t0 + 0.15, 0.6), (t0 + 0.35, 0.2)]), alpha=kf(t, [(t0, 0), (t0 + 0.1, 1), (t0 + 0.35, 0)]),
            rot=t * 60)))
    items.append(Item(veda_g, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=kf(t, [(m, 1000), (m + 0.8, 560)]),
                                                                      alpha=kf(t, [(m, 0), (m + 0.3, 1)]), scale=1.3)))
    scenes.append(Scene(d, storm_bg(22), items))
    sfx += [(starts[4] + 0.4, "boom", 0.4), (starts[4] + 1.3, "boom", 0.3), (starts[4] + m, "shimmer", 0.5)]

    # 5 the defeated asuras ask a boon
    d = dur(5)
    items = [Item(rays(), anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=700, rot=t * 6, alpha=0.7)),
             Item(vishnu, x=540, y=1150, scale=0.75),
             Item(madhu_p, x=240, y=1440, scale=0.75, track=lambda t: dict(x=kf(t, [(0, 120), (1.0, 240)]))),
             Item(kait_p, x=840, y=1440, scale=0.75, track=lambda t: dict(x=kf(t, [(0, 960), (1.0, 840)])))]
    sc = Scene(d, heaven_bg(23), items, camera=lambda t: (1 + 0.035 * max(t, 0), 540, 1050))
    sc.shots = False
    scenes.append(sc)

    # 6 "let the gate open for all on this day"
    d = dur(6)
    half = spr("gate_half", lambda: A.heaven_gate(0.45))
    quote = P.text_card("\"यह द्वार\nसबके लिए खुले\"", size=74, seed=9)
    items = [Item(rays(), anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=950, rot=-t * 8, alpha=0.9)),
             Item(half, x=540, y=1380), Item(spr("cl4", lambda: A.cloud_c(560, 4)), x=540, y=1470),
             Item(madhu_p, x=170, y=1500, scale=0.55), Item(kait_p, x=910, y=1500, scale=0.55),
             Item(quote, anchor=(0.5, 0.5), wobble=0.8, track=lambda t: dict(x=540, y=kf(t, [(0, 200), (0.4, 330)])))]
    scenes.append(Scene(d, heaven_bg(24), items))

    # 7 whoever passes through reaches His abode: devotees walk into light
    d = dur(7)
    open_door = spr("door_open", lambda: A.door(u=1.0, light=1.0))
    man, woman, priest = (spr(k, lambda k=k: C.devotee(k)) for k in ("man", "woman", "priest"))
    items = [Item(rays(), anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=900, rot=t * 9, alpha=0.95)),
             Item(open_door, x=540, y=1400, scale=1.05)]
    for k, (who, x0, t0) in enumerate(((priest, 180, 0.0), (woman, 900, 0.5), (man, 300, 1.0))):
        items.append(Item(who, bob=6, bob_speed=7, phase=k, track=lambda t, x0=x0, t0=t0: dict(
            x=kf(t, [(t0, x0), (t0 + 2.5, 540)]), y=kf(t, [(t0, 1900), (t0 + 2.5, 1300)]),
            scale=kf(t, [(t0, 0.95), (t0 + 2.5, 0.35)]), alpha=kf(t, [(t0 + 2.0, 1), (t0 + 2.5, 0)]))))
    scenes.append(Scene(d, temple_bg((240, 160, 80), (250, 210, 140), (190, 120, 70), seed=25), items, caption_y=300))

    # 8 belief: the Lord granted the boon
    d = dur(8)
    items = [Item(rays(), anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=860, rot=t * 8)),
             Item(vishnu, x=540, y=1420, track=lambda t: dict(scale=kf(t, [(0, 0.95), (d, 1.08)]))),
             Item(tag("लोक मान्यता"), anchor=(0.5, 0.5), wobble=0.6, track=lambda t: dict(x=540, y=kf(t, [(0, 240), (0.4, 330)])))] \
        + falling(12, 0.2, 3)
    sc = Scene(d, heaven_bg(26), items, camera=lambda t: (1 + 0.025 * max(t, 0), 540, 1000))
    sc.shots = False
    scenes.append(sc)
    sfx.append((starts[8] + 0.2, "shimmer", 0.5))

    # 9 so temples open the northern gate on Vaikuntha Ekadashi
    d = dur(9)
    frames = spr("door_frames", lambda: [A.door(u=k / 15, light=min(1, k / 10)) for k in range(16)])
    pil = spr("pil", lambda: A.pillar(1100))
    bg = P.stars(P.sky(W, H, (14, 18, 60), (60, 50, 120), seed=27), n=140)
    floor(bg, (70, 55, 80), 1380, 28)
    lit = spr("lit", lambda: A.diya(True))
    items = [Item(rays(), anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=900, rot=t * 8, alpha=kf(t, [(0.5, 0), (1.8, 0.8)]))),
             Item(pil, x=90, y=1420), Item(pil, x=990, y=1420),
             Anim(frames, lambda t: (t - 0.3) / 1.6, x=540, y=1420, scale=1.05),
             Item(lit, x=200, y=1440, scale=1.4), Item(lit, x=880, y=1440, scale=1.4),
             Item(tag("वैकुंठ एकादशी", 66, 7), anchor=(0.5, 0.5), x=540, y=300, wobble=0.5)]
    scenes.append(Scene(d, bg, items))
    sfx.append((starts[9] + 0.4, "shimmer", 0.5))

    # 10 versions differ, the feeling is one: compassion
    d = dur(10)
    m = chunk_mark(segs, starts, 10, -1, 1)
    bg = P.map_bg(W, H, seed=29)
    t1 = P.text_card("ग्रंथ अलग", size=96, seed=10)
    t2 = P.text_plain("भाव एक: करुणा", size=110, fill=(255, 220, 90))
    items = [Item(veda, anchor=(0.5, 0.5), x=250, y=760, rot=-8, scale=1.3, wobble=1.0),
             Item(veda, anchor=(0.5, 0.5), x=540, y=700, scale=1.3, wobble=1.0, phase=1),
             Item(veda, anchor=(0.5, 0.5), x=830, y=760, rot=8, scale=1.3, wobble=1.0, phase=2),
             Item(t1, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=kf(t, [(0, 200), (0.4, 380)]))),
             Item(t2, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=1120, alpha=kf(t, [(m, 0), (m + 0.3, 1)]),
                                                               scale=kf(t, [(m, 1.5), (m + 0.3, 1.0)])))]
    sc = Scene(d, bg, items, camera=lambda t: (1 + 0.03 * max(t, 0), 540, 800))
    sc.shots = False  # keep both text cards whole
    scenes.append(sc)

    # 11 end card
    scenes.append(end_card(dur(11)))
    sfx.append((starts[11] + 0.2, "bell", 0.6))
    return scenes, sfx


if __name__ == "__main__":
    run("short2", LINES, build)

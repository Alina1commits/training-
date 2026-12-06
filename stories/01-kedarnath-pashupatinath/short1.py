"""Short 1: भीम ने महादेव को कैसे पहचाना? (9:16, paper-cut style)

Run:  python3 short1.py            -> out/short1.mp4
      python3 short1.py --preview 8 -> only the first 8 seconds (quick check)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))

import paper as P  # noqa: E402
from engine import Film, Item, Scene, build_audio, kf, narrate, smooth  # noqa: E402

W, H = 1080, 1920
WORK = os.path.join(HERE, "work", "short1")
OUT = os.path.join(HERE, "out")

LINES = [
    "क्या आप जानते हैं, भीम ने भगवान शिव को सैकड़ों पशुओं के बीच कैसे पहचाना?",  # 0 hook
    "महाभारत युद्ध के बाद, पांडव पाप से मुक्ति के लिए महादेव को खोज रहे थे।",  # 1
    "पर महादेव उनसे छिप रहे थे।",  # 2
    "उन्होंने बैल का रूप धारण किया, और हिमालय में पशुओं के एक झुंड में जा मिले।",  # 3
    "तब भीम ने अपना विशाल रूप बनाया, और दो पहाड़ियों पर पैर फैलाकर खड़े हो गए।",  # 4
    "सारे पशु उनके पैरों के नीचे से निकल गए।",  # 5
    "पर एक बैल... रुक गया।",  # 6
    "वही थे महादेव!",  # 7
    "आगे क्या हुआ? पूरी कथा देखें, हमारे चैनल पर।",  # 8
    "हर हर महादेव!",  # 9
]
# scenes: which narration lines each one covers
GROUPS = [[0], [1], [2], [3], [4, 5, 6, 7], [8, 9]]


def place(bg, spr, x, y, anchor=(0, 0)):
    px = int(x - spr.pad - spr.w * anchor[0])
    py = int(y - spr.pad - spr.h * anchor[1])
    from engine import paste
    paste(bg, spr.img, px, py)
    return bg


def meadow_bg(seed=0, top=(52, 72, 130), mid=(232, 152, 128), bottom=(250, 204, 150), sun_xy=(780, 640)):
    bg = P.sky(W, H, top, bottom, mid=mid, seed=seed + 3)
    place(bg, P.sun(70), *sun_xy, anchor=(0.5, 0.5))
    place(bg, P.mountains(1400, 700, 4, (150, 150, 190), seed=seed + 1, lo=0.1, hi=0.3), -160, 560)
    place(bg, P.mountains(1400, 720, 5, (100, 108, 152), seed=seed + 2, lo=0.25, hi=0.45, snow_col=(232, 232, 240)), -160, 740)
    place(bg, P.hill(W + 40, 900, (98, 138, 72), seed=seed + 4, base=0.12, amp=0.06), -20, 1180)
    place(bg, P.hill(W + 40, 600, (128, 165, 82), seed=seed + 5, base=0.08, amp=0.04, waves=1.3), -20, 1460)
    return bg


def build_scenes(segs, total):
    starts = [segs[g[0]]["start"] for g in GROUPS]
    starts[0] = 0.0
    ends = starts[1:] + [total]
    rel = lambda g, i: segs[i]["start"] - starts[g]  # noqa: E731
    scenes = []

    brown = [(150, 95, 60), (120, 80, 55), (175, 130, 85), (95, 70, 55), (160, 110, 70), (135, 100, 80)]
    cows = [P.cow(brown[k], bull=(k % 3 == 0), seed=k) for k in range(6)]
    white_bull = P.cow((246, 242, 232), bull=True, seed=50, horn=(230, 200, 120))
    holy_bull = P.glow(white_bull, (255, 214, 110), radius=46, strength=2.0)
    tri = P.glow(P.trishul(), (255, 220, 140), radius=50, strength=1.6)
    cloud_a, cloud_b = P.cloud(320, seed=7), P.cloud(240, seed=9)

    # ---- A: hook - Himalayan meadow, grazing herd, question card
    d = ends[0] - starts[0]
    bg = meadow_bg(0)
    items = [
        Item(cloud_a, track=lambda t: dict(x=200 + 14 * t, y=330), alpha=0.95),
        Item(cloud_b, track=lambda t: dict(x=860 - 10 * t, y=470), alpha=0.9),
    ]
    spots = [(950, 1400, 0.55, 0), (180, 1580, 0.85, 1), (520, 1620, 0.95, 2), (840, 1600, 0.9, 3),
             (320, 1800, 1.15, 4), (760, 1840, 1.2, 5)]
    for x, y, s, k in spots:
        spr = cows[k] if k % 2 else P.flip(cows[k])
        items.append(Item(spr, x=x, y=y, scale=s, wobble=1.2, phase=k))
    card = P.text_card("भीम ने महादेव को\nकैसे पहचाना?", size=86, seed=3)
    items.append(Item(card, anchor=(0.5, 0.5), track=lambda t: dict(
        y=kf(t, [(0, -260), (0.7, 360), (0.85, 330)]), x=W / 2, rot=kf(t, [(0, -8), (0.85, -2)])), wobble=0.8))
    scenes.append(Scene(d, bg, items, camera=lambda t, d=d: (1 + 0.07 * t / d, W / 2, 1050), fade_in=0))

    # ---- B: after the war - red sky, battlefield silhouettes, Pandavas walking
    d = ends[1] - starts[1]
    bg = P.sky(W, H, (40, 10, 22), (240, 122, 52), mid=(150, 42, 32), seed=11)
    place(bg, P.sun(170, (255, 150, 90)), 540, 1180, anchor=(0.5, 0.5))
    place(bg, P.battlefield(1300, 640), -110, 1290)
    walkers = []
    heights = [1.05, 1.2, 1.0, 0.95, 0.9]
    for k in range(5):
        p = P.tint(P.person(gada=(k == 1), seed=60 + k), (24, 12, 16))
        walkers.append(Item(p, scale=heights[k], bob=7, bob_speed=7, phase=k * 0.8,
                            track=lambda t, k=k, d=d: dict(x=kf(t, [(0, -140 - k * 125), (d, 1060 - k * 125)], e=lambda u: u), y=1720)))
    scenes.append(Scene(d, bg, walkers, camera=lambda t, d=d: (1.1, kf(t, [(0, 470), (d, 610)]), 1250)))

    # ---- C: Mahadev hides - dusk Himalaya, trishul light sinks behind peaks
    d = ends[2] - starts[2]
    bg = P.sky(W, H, (24, 24, 62), (196, 112, 132), seed=12)
    place(bg, P.mountains(1400, 760, 4, (110, 96, 140), seed=21, lo=0.05, hi=0.25, snow_col=(220, 210, 235)), -160, 520)
    front = P.mountains(1400, 1100, 3, (62, 56, 98), seed=22, lo=0.12, hi=0.3, snow_col=(200, 190, 220))
    ridge = P.hill(W + 40, 500, (34, 30, 56), seed=23, base=0.1, amp=0.05)
    items = [
        Item(tri, anchor=(0.5, 0.5), track=lambda t, d=d: dict(x=540, y=kf(t, [(0, 820), (d * 0.85, 1250)]),
                                                                    alpha=kf(t, [(0, 1), (d * 0.7, 0.9), (d, 0.3)]), scale=0.85)),
        Item(front, x=540, y=1920, anchor=(0.5, 1.0)),
        Item(cloud_a, track=lambda t: dict(x=-120 + 90 * t, y=900), alpha=0.75),
        Item(ridge, x=540, y=1920, anchor=(0.5, 1.0)),
    ]
    for k in range(5):
        items.append(Item(P.tint(P.person(seed=70 + k), (20, 16, 34)), x=380 + k * 70, y=1500, scale=0.42))
    scenes.append(Scene(d, bg, items, camera=lambda t, d=d: (kf(t, [(0, 1.0), (d, 1.08)]), W / 2, 1100)))

    # ---- D: Shiva becomes a bull and joins the herd
    d = ends[3] - starts[3]
    bg = meadow_bg(30, sun_xy=(260, 600))
    orb = P.sun(46, (255, 236, 170))
    f0, f1 = d * 0.32, d * 0.42
    items = []
    for k, (x, s) in enumerate([(780, 0.9), (930, 0.95), (860, 1.1), (1010, 1.05)]):
        items.append(Item(P.flip(cows[k]), x=x, y=1640 + (k % 2) * 140, scale=s, wobble=1.1, phase=k))
    bull_track = lambda t, d=d: dict(  # noqa: E731
        x=kf(t, [(0, 330), (d * 0.5, 330), (d * 0.95, 640)]), y=1700,
        moving=1 if d * 0.5 < t < d * 0.95 else 0)
    items.append(Item(holy_bull, bob=6, bob_speed=7, track=lambda t, d=d: dict(
        bull_track(t), alpha=kf(t, [(f0, 0), (f1, 1), (d * 0.6, 1), (d * 0.9, 0)]))))
    items.append(Item(white_bull, bob=6, bob_speed=7, track=lambda t, d=d: dict(
        bull_track(t), alpha=kf(t, [(d * 0.55, 0), (d * 0.85, 1)]))))
    items.append(Item(orb, anchor=(0.5, 0.5), track=lambda t: dict(
        x=kf(t, [(0, 560), (f0, 330)]), y=kf(t, [(0, 260), (f0, 1610)]),
        scale=kf(t, [(0, 0.8), (f0, 1.0), (f1, 4.0)]), alpha=kf(t, [(0, 0), (0.3, 1), (f0, 1), (f1, 0)]))))
    scenes.append(Scene(d, bg, items, camera=lambda t, d=d: (kf(t, [(0, 1.0), (d, 1.12)]), kf(t, [(0, 540), (d, 600)]), 1250), caption_y=1080))

    # ---- E: giant Bhima across two hills, the herd passes, one bull stops
    g = 4
    d = ends[g] - starts[g]
    m4, m5, m6, m7 = (rel(g, i) for i in (4, 5, 6, 7))
    stop_t = segs[6]["chunks"][1][1] - starts[g] if len(segs[6]["chunks"]) > 1 else m6 + 1.5
    bg = P.sky(W, H, (88, 140, 204), (246, 216, 172), seed=13)
    place(bg, P.mountains(1400, 760, 4, (150, 155, 196), seed=31, lo=0.08, hi=0.3), -160, 560)
    place(bg, P.hill(W + 40, 700, (120, 160, 80), seed=32, base=0.05, amp=0.02), -20, 1290)
    hill_l = P.mound(620, 800, (88, 128, 64), seed=33, peak=0.5)
    hill_r = P.mound(620, 800, (98, 138, 70), seed=34, peak=0.5)
    bhima = P.giant_bhima()
    flash = P.sun(120, (255, 240, 200))
    grow0, grow1 = m4 + 0.2, m4 + (m5 - m4) * 0.6
    items = [
        Item(flash, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=1150, scale=kf(t, [(grow0, 0.2), (grow1, 3.5)]),
                                                            alpha=kf(t, [(grow0 - 0.01, 0), (grow0, 0.9), (grow1, 0.0)]))),
        Item(bhima, anchor=(0.5, 1430 / 1450), wobble=0.4, track=lambda t: dict(
            x=540, y=1180, scale=kf(t, [(grow0, 0.08), (grow1, 0.8)]), alpha=kf(t, [(grow0, 0), (grow0 + 0.3, 1)]))),
        Item(hill_l, x=256, y=1172, anchor=(0.5, 0)),
        Item(hill_r, x=824, y=1172, anchor=(0.5, 0)),
    ]
    for k in range(5):
        t0 = m5 - 0.2 + k * 0.42
        items.append(Item(cows[k], scale=0.8, bob=6, bob_speed=8, phase=k, track=lambda t, t0=t0: dict(
            x=kf(t, [(t0, -180), (t0 + 2.8, 1280)], e=lambda u: u), y=1800)))
    bull_x = lambda t: kf(t, [(m6 - 0.3, -200), (stop_t, 540)], e=lambda u: 1 - (1 - u) ** 2)  # noqa: E731
    items.append(Item(white_bull, scale=0.95, bob=6, bob_speed=8, track=lambda t: dict(
        x=bull_x(t), y=1810, moving=1 if t < stop_t - 0.1 else 0)))
    items.append(Item(holy_bull, scale=0.95, track=lambda t: dict(x=bull_x(t), y=1810, alpha=kf(t, [(m7, 0), (m7 + 0.5, 1)]))))
    items.append(Item(tri, anchor=(0.5, 1.0), track=lambda t: dict(
        x=540, y=kf(t, [(m7, 1700), (m7 + 0.8, 1590)]), scale=0.55, alpha=kf(t, [(m7 + 0.1, 0), (m7 + 0.7, 1)]))))

    def cam_e(t):
        z = kf(t, [(0, 1.0), (stop_t - 0.6, 1.0), (stop_t + 0.4, 1.3), (d, 1.38)])
        cy = kf(t, [(0, 960), (stop_t - 0.6, 960), (stop_t + 0.4, 1450), (d, 1450)])
        return z, 540, cy
    scenes.append(Scene(d, bg, items, camera=cam_e, caption_y=1000))
    e_marks = dict(grow=starts[g] + grow0, boom=starts[g] + m7, stop=starts[g] + stop_t)

    # ---- F: end card - night Himalaya, call to watch the full katha
    g = 5
    d = ends[g] - starts[g]
    m8, m9 = rel(g, 8), rel(g, 9)
    bg = P.stars(P.sky(W, H, (10, 10, 36), (70, 44, 96), seed=14), n=160)
    place(bg, P.moon(70, sky_col=(14, 14, 42)), 820, 380, anchor=(0.5, 0.5))
    place(bg, P.mountains(1400, 760, 4, (44, 38, 80), seed=41, lo=0.1, hi=0.3, snow_col=(150, 150, 190)), -160, 1060)
    place(bg, P.hill(W + 40, 500, (22, 18, 42), seed=42, base=0.1, amp=0.05), -20, 1500)
    c1 = P.text_card("पूरी कथा देखें", size=92, seed=5)
    c2 = P.text_card("सनातन धर्म कथाएँ", size=70, ink=(250, 230, 190), paper=(120, 30, 30), border=(230, 170, 60), seed=6)
    har = P.text_plain("हर हर महादेव", size=124)
    items = [
        Item(c1, anchor=(0.5, 0.5), wobble=0.7, track=lambda t: dict(x=540, y=kf(t, [(m8, -200), (m8 + 0.6, 720)]), rot=kf(t, [(m8, 8), (m8 + 0.6, 2)]))),
        Item(c2, anchor=(0.5, 0.5), wobble=0.7, phase=2, track=lambda t: dict(x=540, y=kf(t, [(m8 + 0.4, -200), (m8 + 1.0, 930)]), rot=kf(t, [(m8 + 0.4, -8), (m8 + 1, -2)]))),
        Item(tri, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=1330, scale=0.75, alpha=kf(t, [(m9 - 0.3, 0), (m9 + 0.4, 0.55)]))),
        Item(har, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=1330, scale=kf(t, [(m9, 0.4), (m9 + 0.35, 1.08), (m9 + 0.55, 1.0)]), alpha=kf(t, [(m9, 0), (m9 + 0.2, 1)]))),
    ]
    scenes.append(Scene(d, bg, items, captions=False))
    f_marks = dict(m8=starts[g] + m8, m9=starts[g] + m9)

    sfx = [(0.15, "bell", 0.5)]
    sfx += [(s - 0.35, "whoosh", 0.35) for s in starts[1:]]
    sfx += [(starts[3] + (ends[3] - starts[3]) * 0.33, "shimmer", 0.6), (e_marks["grow"], "boom", 0.35),
            (e_marks["grow"], "shimmer", 0.5), (e_marks["boom"], "boom", 0.8), (e_marks["boom"] + 0.1, "shimmer", 0.7),
            (f_marks["m9"], "bell", 0.6)]
    return scenes, sfx


def main():
    preview = None
    if "--preview" in sys.argv:
        preview = float(sys.argv[sys.argv.index("--preview") + 1])
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    voice, segs = narrate(LINES, WORK)
    total = len(voice) / 44100
    scenes, sfx = build_scenes(segs, total)
    audio, dur = build_audio(voice, sfx, WORK, sfx_scale=0.12)
    if "--audio-only" in sys.argv:
        import subprocess
        out = os.path.join(OUT, "short1.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(WORK, "segs.txt"), "-i", audio,
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", out], check=True)
        print("done", out)
        return
    caps = [c for s in segs for c in s["chunks"]]
    film = Film(W, H, scenes, captions=caps, caption_y=1470, caption_size=62)
    out = os.path.join(OUT, "short1-preview.mp4" if preview else "short1.mp4")
    film.render(audio, out, WORK, preview=preview)
    print("done", out, round(film.dur, 1), "s")


if __name__ == "__main__":
    main()

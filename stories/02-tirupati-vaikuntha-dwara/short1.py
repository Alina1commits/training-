"""Short 1: तिरुपति बालाजी का वो दरवाज़ा... जो साल भर बंद रहता है! (9:16, bold-outline 2D on paper-cut)

Run:  python3 short1.py --stills   -> out/short1-stills.jpg (estimated timing, no voice needed)
      python3 short1.py            -> out/short1.mp4 (voice: Kokoro hf_beta)
      python3 short1.py --preview 8 -> first 8 seconds only
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
sys.path.insert(0, HERE)

from PIL import Image  # noqa: E402

import art as A  # noqa: E402
import cartoon as C  # noqa: E402
import paper as P  # noqa: E402
from engine import Film, Item, Scene, build_audio, kf, narrate, paste  # noqa: E402

W, H = 1080, 1920
WORK = os.path.join(HERE, "work", "short1")
OUT = os.path.join(HERE, "out")
VOICE = "hf_beta"

LINES = [
    "तिरुपति बालाजी का वो दरवाज़ा... जो साल भर बंद रहता है!",  # 0 hook
    "तिरुमला की सात पहाड़ियों पर, भगवान वेंकटेश्वर का मंदिर है।",  # 1
    "यहाँ गर्भगृह के चारों ओर, एक खास मार्ग है... वैकुंठ द्वार।",  # 2
    "साल के ज़्यादातर दिन, यह द्वार बंद रहता है।",  # 3
    "यह खुलता है... केवल वैकुंठ एकादशी पर।",  # 4
    "लोक मान्यता है, कि इस दिन... स्वयं वैकुंठ के द्वार खुलते हैं।",  # 5
    "और जो भक्त इस द्वार से गुज़रता है, उस पर भगवान की विशेष कृपा होती है।",  # 6
    "पहले यह द्वार, साल में सिर्फ़ दो दिन खुलता था।",  # 7
    "पर 2020 से, श्रीरंगम की परंपरा पर, यह दस दिन खुला रहता है।",  # 8
    "इस साल... बीस से उनतीस दिसंबर तक।",  # 9
    "पर इसी दिन वैकुंठ के द्वार क्यों खुलते हैं? इसकी कथा... अगले भाग में।",  # 10
    "ॐ नमो वेंकटेशाय!",  # 11
]
GROUPS = [[i] for i in range(12)]


class Anim(Item):
    """An item whose sprite steps through pre-drawn frames (door opening etc.)."""

    def __init__(self, frames, ufn, **kw):
        super().__init__(frames[0], **kw)
        self.frames, self.ufn = frames, ufn

    def state(self, t):
        k = int(round(min(1, max(0, self.ufn(t))) * (len(self.frames) - 1)))
        if self.frames[k] is not self.spr:
            self.spr, self._cache = self.frames[k], {}
        return super().state(t)


def place(bg, spr, x, y, anchor=(0.5, 1.0)):
    paste(bg, spr.img, int(x - spr.pad - spr.w * anchor[0]), int(y - spr.pad - spr.h * anchor[1]))
    return bg


def floor(bg, color, y, seed=1):
    place(bg, P.hill(W + 60, H - y + 80, color, seed=seed, base=0.02, amp=0.01), -30, y - 40, anchor=(0, 0))
    return bg


def temple_bg(top, bottom, floor_col, seed=0):
    bg = P.sky(W, H, top, bottom, seed=seed)
    return floor(bg, floor_col, 1380, seed + 1)


# ---------------------------------------------------------------- scenes

def build_scenes(segs, total):
    starts = [segs[g[0]]["start"] for g in GROUPS]
    starts[0] = 0.0
    ends = starts[1:] + [total]
    dur = lambda g: ends[g] - starts[g]  # noqa: E731
    scenes, sfx = [], [(0.15, "bell", 0.5)]
    sfx += [(s - 0.3, "whoosh", 0.3) for s in starts[1:]]

    door_frames = [A.door(u=k / 15, light=min(1, k / 10)) for k in range(16)]
    shut, glowing = A.door(), A.door(u=0.02, light=0.35)
    pil = A.pillar(1100)
    balaji, vishnu = C.deity("balaji"), C.deity("vishnu")
    man, woman, priest = C.devotee("man"), C.devotee("woman"), C.devotee("priest")
    rays = P.rays(1500, 1500, (255, 226, 130), n=16)
    petals = [A.petal(c) for c in ((255, 120, 150), (255, 170, 40), (255, 230, 90))]

    def falling(n, t0=0.0, seed=0):
        out = []
        for k in range(n):
            x0 = (k * 397 + seed * 131) % W
            sp = 160 + (k * 53) % 120
            out.append(Item(petals[k % 3], anchor=(0.5, 0.5), track=lambda t, x0=x0, sp=sp, k=k: dict(
                x=x0 + 40 * math.sin(t * 1.5 + k), y=-60 + ((t - t0) * sp + k * 170) % (H + 120),
                rot=(t * 90 + k * 40) % 360, alpha=1 if t >= t0 else 0)))
        return out

    # ---- 0 hook: the shut door at night, hook text big
    d = dur(0)
    bg = temple_bg((30, 20, 60), (90, 50, 90), (120, 90, 80))
    items = [Item(pil, x=90, y=1420), Item(pil, x=990, y=1420),
             Item(shut, x=540, y=1420, scale=1.15, wobble=0.25)]
    card = P.text_card("तिरुपति बालाजी का\nवो दरवाज़ा...", size=84, seed=3)
    card2 = P.text_plain("जो साल भर बंद रहता है!", size=78, fill=(255, 220, 90))
    items += [Item(card, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=kf(t, [(0, 230), (0.35, 300)]),
                                                                  scale=kf(t, [(0, 0.6), (0.35, 1.0)]))),
              Item(card2, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=1590, alpha=kf(t, [(0.9, 0), (1.2, 1)]),
                                                                   scale=kf(t, [(0.9, 1.4), (1.2, 1.0)])))]
    sc = Scene(d, bg, items, captions=False, camera=lambda t: (1 + 0.03 * max(t, 0), 540, 960), fade_in=0.0)
    scenes.append(sc)

    # ---- 1 Seven Hills and the temple
    d = dur(1)
    bg = P.sky(W, H, (90, 170, 240), (200, 235, 255), seed=4)
    place(bg, P.sun(90), 860, 330, anchor=(0.5, 0.5))
    items = [Item(A.cloud_c(380), track=lambda t: dict(x=200 + 20 * t, y=420)),
             Item(A.cloud_c(300, 1), track=lambda t: dict(x=860 - 15 * t, y=560)),
             Item(A.hills7(W + 40, 1000), x=540, y=1940),
             Item(A.gopuram(560), x=330, y=1180, scale=0.8),
             Item(A.vimana(380), x=650, y=1190, wobble=0.3)]
    for x, y, k in ((120, 1330, "palm"), (960, 1360, "round"), (820, 1250, "palm"), (230, 1250, "round")):
        items.append(Item(A.tree(k, seed=x, h=300), x=x, y=y, scale=0.8, wobble=0.6, phase=x))
    scenes.append(Scene(d, bg, items))

    # ---- 2 inside: the passage around the sanctum, priest with aarti
    g, d = 2, dur(2)
    m = segs[2]["chunks"][-1][1] - starts[2]
    bg = temple_bg((240, 160, 80), (250, 210, 140), (190, 120, 70), seed=5)
    lab = P.text_card("वैकुंठ द्वार", size=80, seed=8)
    items = [Item(pil, x=100, y=1420), Item(pil, x=980, y=1420), Item(pil, x=300, y=1300, scale=0.7),
             Item(pil, x=780, y=1300, scale=0.7),
             Item(shut, x=540, y=1260, scale=0.75),
             Item(priest, scale=0.85, bob=5, bob_speed=7, track=lambda t: dict(x=kf(t, [(0, 1180), (d * 0.8, 700)]), y=1400)),
             Item(lab, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=440, alpha=kf(t, [(m - 0.1, 0), (m + 0.2, 1)]),
                                                                scale=kf(t, [(m - 0.1, 1.5), (m + 0.2, 1.0)])))]
    scenes.append(Scene(d, bg, items))

    # ---- 3 shut most of the year: calendar pages flip
    d = dur(3)
    bg = temple_bg((60, 40, 90), (130, 80, 110), (120, 90, 80), seed=6)
    months = ["जनवरी", "मार्च", "मई", "जुलाई", "सितंबर", "नवंबर"]
    cals = [A.calendar(mo, "बंद", w=420, color=(120, 120, 140)) for mo in months]
    items = [Item(pil, x=90, y=1420), Item(pil, x=990, y=1420), Item(shut, x=540, y=1420, scale=1.1),
             Anim(cals, lambda t: t / max(d * 0.85, 0.1), x=540, y=560, anchor=(0.5, 0.5), scale=0.75, wobble=1.0)]
    scenes.append(Scene(d, bg, items))

    # ---- 4 Ekadashi night: moon, lamps lit, door edges glow
    d = dur(4)
    m = segs[4]["chunks"][-1][1] - starts[4]
    bg = P.stars(P.sky(W, H, (14, 18, 60), (60, 50, 120), seed=7), n=140)
    floor(bg, (70, 55, 80), 1380, 8)
    moon = A.ekadashi_moon(110)
    lit, unlit = A.diya(True), A.diya(False)
    items = [Item(moon, x=800, y=380, anchor=(0.5, 0.5), wobble=0.5),
             Item(shut, x=540, y=1400, scale=1.0, track=lambda t: dict(alpha=kf(t, [(m, 1), (m + 0.6, 0)]))),
             Item(glowing, x=540, y=1400, scale=1.0, track=lambda t: dict(alpha=kf(t, [(m, 0), (m + 0.6, 1)]))),
             Item(unlit, x=180, y=1440, scale=1.5), Item(unlit, x=900, y=1440, scale=1.5),
             Item(lit, x=180, y=1440, scale=1.5, track=lambda t: dict(alpha=kf(t, [(m, 0), (m + 0.3, 1)]))),
             Item(lit, x=900, y=1440, scale=1.5, track=lambda t: dict(alpha=kf(t, [(m + 0.2, 0), (m + 0.5, 1)])))]
    scenes.append(Scene(d, bg, items))
    sfx.append((starts[4] + m, "shimmer", 0.4))

    # ---- 5 belief: the gates of Vaikuntha open (Vishnu with halo)
    d = dur(5)
    m = segs[5]["chunks"][-1][1] - starts[5]
    bg = P.sky(W, H, (255, 170, 190), (255, 235, 180), mid=(255, 205, 170), seed=9)
    gates = [A.heaven_gate(k / 11) for k in range(12)]
    tag = P.text_card("लोक मान्यता", size=70, paper=(120, 30, 30), ink=(255, 235, 190), border=(230, 170, 60), seed=4)
    items = [Item(A.cloud_c(460, 2), track=lambda t: dict(x=170 + 10 * t, y=1450)),
             Item(A.cloud_c(460, 3), track=lambda t: dict(x=930 - 10 * t, y=1440)),
             Item(rays, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=880, rot=t * 8, alpha=kf(t, [(m, 0), (m + 0.8, 0.9)]))),
             Anim(gates, lambda t: (t - m) / 1.2, x=540, y=1380),
             Item(vishnu, x=540, y=1400, scale=0.95, track=lambda t: dict(alpha=kf(t, [(m, 0), (m + 0.8, 1)]),
                                                                          y=kf(t, [(m, 1440), (m + 0.8, 1400)]))),
             Item(A.cloud_c(560, 4), x=540, y=1460),
             Item(tag, anchor=(0.5, 0.5), wobble=0.6, track=lambda t: dict(x=540, y=kf(t, [(0, 240), (0.4, 360)])))]
    sc = Scene(d, bg, items, camera=lambda t: (1 + 0.02 * max(t, 0), 540, 960))
    sc.shots = False  # choreographed: gates open behind Vishnu
    scenes.append(sc)
    sfx.append((starts[5] + m, "shimmer", 0.5))

    # ---- 6 the door opens, devotees walk into the light
    d = dur(6)
    bg = temple_bg((240, 160, 80), (250, 210, 140), (190, 120, 70), seed=10)
    items = [Item(rays, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=900, rot=-t * 10, alpha=kf(t, [(0.3, 0), (1.5, 0.95)]))),
             Item(pil, x=90, y=1420), Item(pil, x=990, y=1420),
             Anim(door_frames, lambda t: (t - 0.2) / 1.6, x=540, y=1420, scale=1.1),
             Item(woman, bob=6, bob_speed=7, track=lambda t: dict(x=kf(t, [(0.6, 180), (d, 440)]), y=kf(t, [(0.6, 1900), (d, 1560)]),
                                                                    scale=kf(t, [(0.6, 1.0), (d, 0.7)]))),
             Item(man, bob=6, bob_speed=7, phase=1, track=lambda t: dict(x=kf(t, [(0.9, 900), (d, 640)]), y=kf(t, [(0.9, 1920), (d, 1580)]),
                                                                           scale=kf(t, [(0.9, 1.0), (d, 0.7)])))]
    sc = Scene(d, bg, items, caption_y=300)
    scenes.append(sc)
    sfx.append((starts[6] + 0.3, "shimmer", 0.6))

    # ---- 7 earlier: only 2 days
    d = dur(7)
    bg = P.sky(W, H, (255, 200, 120), (255, 236, 190), seed=11)
    two = P.text_plain("2 दिन", size=300, fill=(255, 255, 255), stroke=10, stroke_fill=C.INK, glow_col=(255, 150, 40))
    ek = A.calendar("एकादशी", "1", w=360, color=(220, 90, 40))
    dw = A.calendar("द्वादशी", "2", w=360, color=(220, 90, 40))
    items = [Item(two, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=620, scale=kf(t, [(0, 0.3), (0.35, 1.08), (0.5, 1.0)]))),
             Item(ek, x=330, y=1330, wobble=1.0, track=lambda t: dict(alpha=kf(t, [(0.5, 0), (0.8, 1)]))),
             Item(dw, x=750, y=1330, wobble=1.0, phase=2, track=lambda t: dict(alpha=kf(t, [(0.8, 0), (1.1, 1)])))]
    scenes.append(Scene(d, bg, items))

    # ---- 8 since 2020: 10 days, Srirangam tradition (paper map)
    d = dur(8)
    m = segs[8]["chunks"][-1][1] - starts[8]
    bg = P.map_bg(W, H, seed=12)
    place(bg, A.south_map(860, 1000), 540, 330, anchor=(0.5, 0))
    pin = P.pin()
    l1 = P.text_card("तिरुमला", size=54, seed=1)
    l2 = P.text_card("श्रीरंगम", size=54, seed=2)
    ten = P.text_plain("10 दिन", size=220, fill=(255, 255, 255), stroke=10, stroke_fill=C.INK, glow_col=(255, 150, 40))
    y2020 = P.text_card("2020 से", size=72, paper=(120, 30, 30), ink=(255, 235, 190), border=(230, 170, 60), seed=6)
    items = [Item(pin, x=600, y=690, scale=1.4), Item(l1, x=600, y=600, anchor=(0.5, 1.0)),
             Item(pin, x=520, y=1000, scale=1.4, track=lambda t: dict(alpha=kf(t, [(0.8, 0), (1.0, 1)]),
                                                                       y=kf(t, [(0.8, 940), (1.0, 1000)]))),
             Item(l2, x=330, y=1050, anchor=(0.5, 0.5), track=lambda t: dict(alpha=kf(t, [(1.0, 0), (1.2, 1)]))),
             Item(y2020, anchor=(0.5, 0.5), x=540, y=230, wobble=0.6),
             Item(ten, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=1250, alpha=kf(t, [(m - 0.1, 0), (m + 0.1, 1)]),
                                                                scale=kf(t, [(m - 0.1, 0.3), (m + 0.25, 1.08), (m + 0.4, 1.0)])))]
    scenes.append(Scene(d, bg, items))

    # ---- 9 this year: 20-29 December
    d = dur(9)
    bg = P.sky(W, H, (120, 30, 60), (240, 120, 80), seed=13)
    cal = A.calendar("दिसंबर", "20-29", "2026", w=600, color=(200, 40, 50))
    items = [Item(cal, anchor=(0.5, 0.5), wobble=0.8, track=lambda t: dict(x=540, y=800, scale=kf(t, [(0, 0.4), (0.4, 1.05), (0.55, 1.0)]))),
             Item(A.diya(True), x=200, y=1380, scale=1.2), Item(A.diya(True), x=880, y=1380, scale=1.2)] + falling(14, 0.3, 1)
    scenes.append(Scene(d, bg, items))

    # ---- 10 Balaji revealed with halo; "why?" teaser
    d = dur(10)
    m = segs[10]["chunks"][0][2] - starts[10] - 0.4
    bg = P.sky(W, H, (255, 190, 60), (255, 240, 200), seed=14)
    why = P.text_plain("क्यों?", size=200, fill=(255, 255, 255), stroke=10, stroke_fill=C.INK, glow_col=(220, 60, 40))
    items = [Item(rays, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=760, rot=t * 9, scale=1.2)),
             Item(balaji, x=540, y=1420, scale=1.05, track=lambda t: dict(scale=kf(t, [(0, 0.9), (d, 1.08)]))),
             Item(why, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=330, alpha=kf(t, [(m, 0), (m + 0.2, 1)]),
                                                                scale=kf(t, [(m, 1.6), (m + 0.25, 1.0)])))] + falling(16, 0, 2)
    sc = Scene(d, bg, items, camera=lambda t: (1 + 0.025 * max(t, 0), 540, 1000))
    sc.shots = False  # slow push-in on Balaji, "क्यों?" stays in frame
    scenes.append(sc)
    sfx.append((starts[10] + 0.1, "shimmer", 0.5))

    # ---- 11 end card
    g, d = 11, dur(11)
    bg = P.sky(W, H, (40, 20, 70), (200, 90, 80), seed=15)
    place(bg, A.hills7(W + 40, 700), 540, 1940)
    c1 = P.text_card("अगला भाग देखें", size=88, seed=5)
    c2 = P.text_card("सनातन धर्म कथाएँ", size=70, ink=(250, 230, 190), paper=(120, 30, 30), border=(230, 170, 60), seed=6)
    om = P.text_plain("ॐ नमो वेंकटेशाय", size=104)
    items = [Item(A.vimana(380), x=540, y=1500, scale=0.9),
             Item(c1, anchor=(0.5, 0.5), wobble=0.7, track=lambda t: dict(x=540, y=kf(t, [(0, -200), (0.5, 420)]))),
             Item(c2, anchor=(0.5, 0.5), wobble=0.7, phase=2, track=lambda t: dict(x=540, y=kf(t, [(0.3, -200), (0.8, 620)]))),
             Item(om, anchor=(0.5, 0.5), track=lambda t: dict(x=540, y=830, alpha=kf(t, [(0.2, 0), (0.5, 1)]),
                                                               scale=kf(t, [(0.2, 0.5), (0.55, 1.06), (0.7, 1.0)])))]
    scenes.append(Scene(d, bg, items, captions=False))
    sfx.append((starts[11] + 0.2, "bell", 0.6))
    return scenes, sfx


# ---------------------------------------------------------------- run (shared by short1..3)

def fake_segs(lines):
    """Estimated timing (about 13 characters a second) for stills before the voice exists."""
    t, segs = 0.4, []
    for line in lines:
        seg = dict(text=line, start=t, chunks=[])
        for piece in [p.strip() for p in line.split("...") if p.strip()]:
            d = len(piece.replace(" ", "")) / 13
            seg["chunks"].append((piece, t, t + d))
            t += d + 0.55
        seg["end"] = t
        segs.append(seg)
        t += 0.3
    return segs, t + 1.4


def stills(segs, total, build, name):
    scenes, _ = build(segs, total)
    film = Film(W, H, scenes, captions=[c for s in segs for c in s["chunks"]], caption_y=1470, caption_size=60)
    tw, th = 270, 480
    shots = [int((s.start + s.dur * u) * 30) for s in scenes for u in (0.3, 0.85)]
    cols = 8
    sheet = Image.new("RGB", (cols * tw, math.ceil(len(shots) / cols) * th), (30, 30, 30))
    for k, i in enumerate(shots):
        im = Image.fromarray(film.frame(i)).resize((tw, th), Image.LANCZOS)
        sheet.paste(im, ((k % cols) * tw, (k // cols) * th))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"{name}-stills.jpg")
    sheet.save(path, quality=88)
    print("stills", path)


def run(name, lines, build):
    if "--stills" in sys.argv:
        stills(*fake_segs(lines), build, name)
        return
    preview = float(sys.argv[sys.argv.index("--preview") + 1]) if "--preview" in sys.argv else None
    work = os.path.join(HERE, "work", name)
    os.makedirs(work, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    voice, segs = narrate(lines, work, voice=VOICE, speed=1.05)
    total = len(voice) / 44100
    scenes, sfx = build(segs, total)
    audio, dur = build_audio(voice, sfx, work, music_gain=0.06, sfx_scale=0.05)
    film = Film(W, H, scenes, captions=[c for s in segs for c in s["chunks"]], caption_y=1470, caption_size=60)
    out = os.path.join(OUT, f"{name}-preview.mp4" if preview else f"{name}.mp4")
    film.render(audio, out, work, preview=preview)
    if not preview:
        from engine import finish
        finish(os.path.join(work, "segs.txt"), audio, out, W, H, work)  # watermark + loudnorm
    print("done", out, round(film.dur, 1), "s")


if __name__ == "__main__":
    run("short1", LINES, build_scenes)

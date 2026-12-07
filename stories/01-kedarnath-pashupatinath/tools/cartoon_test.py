"""Character test sheet for the 2D cartoon cast on paper-cut backgrounds."""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "engine"))
import cartoon as C  # noqa: E402
import paper as P  # noqa: E402

OUT = os.path.join(HERE, "..", "out", "cartoon-test")
os.makedirs(OUT, exist_ok=True)


def put(c, spr, x, base, scale=1.0, anchor_y=1.0):
    img = spr.img
    if scale != 1:
        img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    ax = (spr.pad + spr.w * 0.5) * scale
    ay = (spr.pad + spr.h * anchor_y) * scale
    c.alpha_composite(img, (int(x - ax), int(base - ay)))


def label(c, text, x, y, size=34):
    t = P.text_card(text, size=size, kind="sans", ink=(70, 15, 10), paper=(250, 240, 214), maxw=600, padx=18, pady=8,
                    border=(214, 130, 40))
    c.alpha_composite(t.img, (int(x - t.img.width / 2), int(y)))


def lineup():
    W, H = 1920, 1080
    c = P.sky(W, H, (120, 170, 230), (250, 225, 190), mid=(190, 205, 235))
    m = P.mountains(W, 600, 6, (130, 140, 190), seed=3)
    c.alpha_composite(m.img, (-m.pad, 260 - m.pad))
    h = P.hill(W, 500, (110, 170, 90), seed=5, base=0.2)
    c.alpha_composite(h.img, (-h.pad, 640 - h.pad))
    base = 930
    cast = [("yudhishthira", "युधिष्ठिर"), ("bhima", "भीम"), ("arjuna", "अर्जुन"), ("nakula", "नकुल"), ("sahadeva", "सहदेव")]
    for k, (n, hi) in enumerate(cast):
        x = 150 + k * 185
        put(c, C.pandava(n), x, base, 0.7 if n == "bhima" else 0.62)
        label(c, hi, x, base + 18, 28)
    put(c, C.mahadev(), 1150, base, 0.78)
    label(c, "महादेव", 1150, base + 18, 30)
    put(c, C.bull(), 1520, base, 0.8)
    label(c, "बैल रूप", 1520, base + 18, 28)
    put(c, C.cow(0), 1800, base - 10, 0.55)
    put(c, C.cow(1), 1760, base + 20, 0.55)
    label(c, "गायें", 1790, base + 30, 28)
    c.convert("RGB").save(os.path.join(OUT, "1-cast.jpg"), quality=90)


def short_frame(name, build):
    W, H = 1080, 1920
    c = build(W, H)
    cap = P.text_card(CAPS[name], size=60, kind="sans", ink=(70, 15, 10), paper=(250, 240, 214), maxw=int(W * 0.78),
                      padx=34, pady=18, border=(214, 130, 40))
    c.alpha_composite(cap.img, (int(W / 2 - cap.img.width / 2), int(1470 - cap.img.height / 2)))
    badge = P.text_card(BADGE[name], size=54, kind="sans", ink=(255, 240, 210), paper=(170, 35, 30), maxw=400, padx=26,
                        pady=10, border=(240, 190, 60))
    c.alpha_composite(badge.img, (W - badge.img.width - 30, 40))
    import engine as E
    wm = Image.open(E.watermark_png(os.path.join(OUT, "wm.png"), W, H))
    c.alpha_composite(wm.convert("RGBA"), (int(min(W, H) * 0.035), int(min(W, H) * 0.035)))
    c.convert("RGB").save(os.path.join(OUT, name), quality=90)


CAPS = {"2-bhaag3-bhima.jpg": "पर एक बैल... वहीं रुक गया।", "3-bhaag4-blessing.jpg": "महादेव प्रसन्न हुए, और उन्हें पाप से मुक्त कर दिया।",
        "4-bhaag1-hook.jpg": "आज हम आपको उन दो मंदिरों की कथा सुनाएँगे..."}
BADGE = {"2-bhaag3-bhima.jpg": "भाग 3", "3-bhaag4-blessing.jpg": "भाग 4", "4-bhaag1-hook.jpg": "भाग 1"}


def bhima_scene(W, H):
    c = P.sky(W, H, (250, 170, 90), (250, 225, 180), mid=(250, 200, 140))
    m = P.mountains(W, 900, 3, (150, 130, 170), seed=8)
    c.alpha_composite(m.img, (-m.pad, 700 - m.pad))
    g = P.hill(W, 700, (120, 165, 85), seed=3, base=0.15, amp=0.03)
    c.alpha_composite(g.img, (-g.pad, 1300 - g.pad))
    for x in (130, 950):
        mo = P.mound(420, 360, (95, 140, 70), seed=int(x), peak=0.5, top=0.1)
        c.alpha_composite(mo.img, (int(x - 210 - mo.pad), 1080 - mo.pad))
    put(c, C.giant_bhima(), W / 2, 1150, 1.25)
    put(c, C.cow(1), 230, 1330, 0.55)
    put(c, C.cow(2), 860, 1350, 0.55)
    put(c, C.bull(), W / 2, 1360, 0.7)
    return c


def blessing_scene(W, H):
    c = P.sky(W, H, (60, 50, 110), (240, 200, 150), mid=(150, 110, 170))
    r = P.rays(900, (255, 230, 160)) if hasattr(P, "rays") else None
    if r is not None:
        img = r.img if hasattr(r, "img") else r
        c.alpha_composite(img, (int(W / 2 - img.width / 2), int(700 - img.height / 2)))
    m = P.mountains(W, 900, 3, (120, 120, 170), seed=4)
    c.alpha_composite(m.img, (-m.pad, 760 - m.pad))
    g = P.hill(W, 700, (230, 232, 238), seed=6, base=0.12, amp=0.02)
    c.alpha_composite(g.img, (-g.pad, 1250 - g.pad))
    t = P.kedar_temple()
    put(c, t, 830, 1300, 0.6)
    put(c, C.mahadev(prop="bless", eyes="calm"), W / 2 - 60, 1180, 1.0)
    for k, n in enumerate(["yudhishthira", "bhima", "arjuna", "nakula", "sahadeva"]):
        put(c, C.pandava(n, prop="pray", mood="smile"), 120 + k * 210, 1400 + (k % 2) * 20, 0.62)
    return c


def hook_scene(W, H):
    c = P.sky(W, H, (40, 30, 70), (230, 150, 90), mid=(130, 70, 110))
    m = P.mountains(W, 900, 3, (110, 100, 150), seed=2)
    c.alpha_composite(m.img, (-m.pad, 820 - m.pad))
    put(c, P.kedar_temple(), 280, 1250, 0.5)
    put(c, P.pashupati_temple(), 800, 1250, 0.5)
    put(c, C.mahadev(), W / 2, 1180, 0.85)
    t = P.text_plain("महादेव का सिर और धड़?", size=96)
    c.alpha_composite(t.img, (int(W / 2 - t.img.width / 2), 330))
    return c


if __name__ == "__main__":
    lineup()
    short_frame("4-bhaag1-hook.jpg", hook_scene)
    short_frame("2-bhaag3-bhima.jpg", bhima_scene)
    short_frame("3-bhaag4-blessing.jpg", blessing_scene)

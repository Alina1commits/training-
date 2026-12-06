"""Thumbnail for the long video: महादेव का सिर और धड़? (1920x1080, free paper-cut art)."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "engine"))
import paper as P
import scenes as SC
from engine import draw_item, Item
from PIL import Image, ImageDraw

W, H = 1920, 1080
sc = SC.split(W, H, 4.0, [], link_at=0.0)
img = sc.render(3.5, W, H)

# red brush stroke banner (rough paper cut), like the channel's style
rng = random.Random(5)
top = [(160 + i * 80, 40 + rng.uniform(-18, 18)) for i in range(21)]
bot = [(1760 - i * 80, 300 + rng.uniform(-18, 18)) for i in range(21)]
brush = P.build(1920, 360, [P.cut(top + [(1800, 170)] + bot + [(120, 170)], (205, 22, 22), rough=6),
                            P.cut([(300, 290), (1620, 270), (1600, 300), (320, 318)], (255, 220, 40), rough=2)], seed=9, sh_alpha=0.5)
draw_item(img, Item(brush, x=W / 2, y=0, anchor=(0.5, 0.0)), 0)
pin = P.glow(P.pin((235, 30, 30)), (255, 230, 120), 18, 1.6)
draw_item(img, Item(pin, x=250, y=250, scale=1.35), 0)

# headline with two yellow key words
d = ImageDraw.Draw(img)
f = P.font("sans", 118)
parts = [("महादेव का ", (255, 255, 255)), ("सिर", (255, 222, 40)), (" और ", (255, 255, 255)), ("धड़", (255, 222, 40)), ("?", (255, 255, 255))]
total = sum(f.getlength(t) for t, _ in parts)
x = (W - total) / 2 + 60
for t, col in parts:
    d.text((x, 62), t, font=f, fill=col, stroke_width=8, stroke_fill=(70, 8, 8))
    x += f.getlength(t)

# labels under each temple
for text, cx, rot in (("धड़ – केदारनाथ", W * 0.25, -2), ("सिर – पशुपतिनाथ", W * 0.75, 2)):
    c = P.text_card(text, size=66, seed=hash(text) % 50)
    draw_item(img, Item(c, x=cx, y=H - 95, anchor=(0.5, 0.5), rot=rot), 0)
img = img.convert("RGB")
out = os.path.join(HERE, "..", "out")
img.save(os.path.join(out, "main-thumbnail-1080.png"))
img.resize((1280, 720), Image.LANCZOS).save(os.path.join(out, "main-thumbnail.jpg"), quality=92)
print("ok")

#!/usr/bin/env python3
"""Hindi + English .srt from the caption timings."""
import json
import hp_timeline as TL

caps = TL.captions()
EN = ["Have you ever seen a temple…", "that has no roof at all?",
      "The story begins,", "with the demon Raktabija.", "The legend says,", "from every drop of his blood,",
      "a new demon was born.", "Then Goddess Durga,", "took the form of 64 yoginis…",
      "and the yoginis drank his blood,", "before it could touch the ground!",
      "The temple of those very 64 yoginis —", "is in Hirapur, Odisha,", "near Bhubaneswar.",
      "It is believed,", "Queen Hiradevi built it in the 9th century.",
      "A round wall, open sky above,", "and yoginis of black stone inside.",
      "Only about 25 feet across —", "one of the smallest yogini temples in India.",
      "Of the 64,", "which yogini's name do you know?", "Comment, and follow!"]
assert len(EN) == len(caps), (len(EN), len(caps), [c[2] for c in caps])


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/ChausathYogini_Hirapur_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

#!/usr/bin/env python3
"""Hindi + English .srt from the caption timings."""
import json
import tn2_timeline as TL

caps = TL.captions()
EN = ["1965…", "about 3000 shells rained down here…", "But it is believed,",
      "not one shell that fell near the temple exploded!", "Tanot Mata!", "Even today, many unexploded shells,", "are kept here in a museum.",
      "About 120 km from Jaisalmer,", "near the Pakistan border.", "And the priests here are…", "BSF jawans!",
      "Since the war,", "the Border Security Force has looked after the temple.",
      "It is believed,", "about 1200 years ago,", "Bhati king Tanu Rao built this temple.",
      "Tanot Mata,", "is believed to be a form of Hinglaj Mata.",
      "In 1971,", "the nearby battle of Longewala was won,", "and a victory pillar was built here.",
      "Will you do the aarti with the jawans?", "Write Jai Tanot Mata,", "and follow!"]
assert len(EN) == len(caps), (len(EN), len(caps), [c[2] for c in caps])


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/TanotMata_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

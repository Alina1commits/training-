#!/usr/bin/env python3
"""Hindi + English .srt from the caption timings."""
import json
import tn_timeline as TL

caps = TL.captions()
EN = ["3,000 shells…", "yet nothing happened to the temple!",
      "In Rajasthan, about 120 km from Jaisalmer,", "near the Pakistan border —", "the temple of Tanot Mata.",
      "Legend says,", "about 1,200 years ago, the Bhati king Tanu Rao built this temple.",
      "Tanot Mata is believed to be a form of Hinglaj Mata.",
      "Then came the war of 1965.", "It is said,", "the enemy fired about three thousand shells at this area.",
      "Hundreds of shells fell around the temple…", "but it is believed,", "not a single shell exploded!",
      "Even today, many unexploded shells", "are kept in the temple museum.",
      "After the war,", "the Border Security Force — the BSF —", "took over the care of the temple.",
      "Even today, the puja and aarti here", "are performed by BSF jawans themselves.",
      "In 1971,", "India won the nearby Battle of Longewala,", "and a victory pillar was built in the temple complex.",
      "Tanot Mata —", "the goddess of the soldiers standing at the border.",
      "Would you like to visit Tanot Mata?", "Write in the comments —", "Jai Tanot Mata!",
      "If you liked the video, hit like,", "share it,", "and do follow!"]
assert len(EN) == len(caps), (len(EN), len(caps), [c[2] for c in caps])


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/TanotMata_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

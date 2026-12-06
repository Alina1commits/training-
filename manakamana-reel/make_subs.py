#!/usr/bin/env python3
"""Hindi + English .srt from the caption timings."""
import json
import mk_timeline as TL

caps = TL.captions()
EN = ["A steep 3-hour climb…", "now in just 10 minutes!",
      "This is Nepal's Manakamana temple —", "on a hilltop in Gorkha.",
      "In the past, devotees from the valley below", "climbed up on foot.",
      "Then in 1998 came —", "Nepal's first cable car.",
      "But the real story of this temple…", "goes back to the 17th century.",
      "The story goes,", "the secret of the queen's divine powers,", "was known only to her devotee Lakhan Thapa.",
      "The queen became sati, but made a promise —", "I will return.",
      "Then a farmer's plough struck a stone…", "and milk and blood began to flow!",
      "This temple was built right there —", "and even today the priests", "are Thapa's descendants.",
      "Would you go on foot or by cable car?", "Comment,", "and do follow!"]
assert len(EN) == len(caps), (len(EN), len(caps), [c[2] for c in caps])


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/Manakamana_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

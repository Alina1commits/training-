#!/usr/bin/env python3
"""Hindi + English .srt from the caption timings."""
import json
import bj_timeline as TL

caps = TL.captions()
EN = ["Bijli Mahadev!", "It is believed,", "here, about every 12 years…", "lightning from the sky,", "strikes right on the Shivling!",
      "And the Shivling,", "breaks into pieces.", "Then the priest,", "joins the pieces with butter and sattu…",
      "and the Shivling,", "becomes whole again!", "But why does this happen?",
      "The legend says,", "the demon Kulant, as a giant python,", "wanted to drown the whole valley.",
      "Mahadev slew him,", "and his body became the mountains.",
      "It is believed,", "to save the valley,", "Mahadev takes the lightning strike on himself.",
      "This is Bijli Mahadev of Kullu —", "at about 2,460 metres.",
      "Do you call it faith,", "or science?", "Comment, and follow!"]
assert len(EN) == len(caps), (len(EN), len(caps), [c[2] for c in caps])


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/BijliMahadev_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

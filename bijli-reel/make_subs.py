#!/usr/bin/env python3
"""Hindi + English .srt from the caption timings."""
import json
import bj_timeline as TL

caps = TL.captions()
EN = ["Lightning falls from the sky…", "and the Shivling breaks into pieces!",
      "In Kullu, Himachal Pradesh,", "at a height of about 2,460 metres —", "the temple of Bijli Mahadev.",
      "Legend says,", "a demon named Kulant,", "came as a giant python,",
      "and wanted to block the Beas river and drown the whole valley.",
      "Then Lord Shiva killed him.", "It is said,", "his body became the mountains —", "and that is how Kullu got its name.",
      "Near the temple, about 60 feet tall,", "stands a wooden staff.",
      "It is believed,", "about every 12 years,", "lightning strikes here from the sky,",
      "and the Shivling shatters.",
      "Then the priests join the pieces with butter and sattu…", "and the Shivling becomes whole again!",
      "It is believed,", "to protect the valley,", "Mahadev takes the lightning strike upon himself.",
      "Bijli Mahadev — where faith,", "is greater than lightning.",
      "Have you been to Bijli Mahadev?", "Write in the comments —", "Jai Bijli Mahadev!",
      "If you liked the video, hit like,", "share it,", "and do follow!"]
assert len(EN) == len(caps), (len(EN), len(caps), [c[2] for c in caps])


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/BijliMahadev_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

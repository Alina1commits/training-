#!/usr/bin/env python3
"""Hindi + English .srt from the caption timings."""
import json
import mk_timeline as TL

caps = TL.captions()
EN = ["A temple in Nepal…", "where, it is believed,", "every wish comes true!",
      "In Gorkha district of Nepal,", "on top of a hill —", "the temple of Goddess Manakamana.",
      "Manakamana means —", "the goddess who fulfils the wishes of the heart.",
      "The story goes, in the 17th century,", "the queen of King Ram Shah of Gorkha had divine powers.",
      "Only her devotee Lakhan Thapa knew this secret.", "After the king died,", "the queen became sati —",
      "but promised that she would return.",
      "Some time later,", "a farmer's plough struck a stone…", "and milk and blood began to flow from it!",
      "Lakhan Thapa built a temple right there —", "and even today the priests here", "are his descendants.",
      "In the past, to reach here,", "devotees from the valley below", "made a steep climb of about 3 hours.",
      "Then, in 1998,", "Nepal's first commercial cable car started here.",
      "A journey of about 2.8 kilometres —", "now in only about 10 minutes!",
      "Manakamana — where devotion", "passes above the clouds.",
      "Have you been to Manakamana?", "Write in the comments —", "Jai Maa Manakamana!",
      "If you liked the video, hit like,", "share it,", "and do follow!"]
assert len(EN) == len(caps), (len(EN), len(caps), [c[2] for c in caps])


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/Manakamana_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

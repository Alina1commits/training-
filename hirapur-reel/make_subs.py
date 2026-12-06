#!/usr/bin/env python3
"""Hindi + English .srt from the caption timings."""
import json
import hp_timeline as TL

caps = TL.captions()
EN = ["A temple…", "that has no roof at all!", "And inside — 64 yoginis!",
      "In Odisha,", "about 20 kilometres from Bhubaneswar,", "in Hirapur village —", "is the Chausath Yogini Temple.",
      "It is believed,", "that in the 9th century,", "Queen Hiradevi of the Bhauma-Kara dynasty built it.",
      "This temple is round,", "and completely open on top —", "right under the sky.",
      "In the inner wall,", "there are yogini statues carved in black stone.",
      "The story goes —", "from every drop of the demon Raktabija's blood,", "a new demon was born.",
      "Then Goddess Durga", "took the form of 64 yoginis…", "and the yoginis drank his blood,", "before it could even touch the ground!",
      "In 1953,", "Kedarnath Mahapatra brought this temple", "to the world's attention.",
      "It is one of the smallest yogini temples in India —", "only about 25 feet across.",
      "Hirapur — where Shakti", "dwells under the open sky.",
      "Have you been to Hirapur?", "Write in the comments —", "Jai Chausath Yogini Maa!",
      "If you liked the video, hit like,", "share it,", "and do follow!"]
assert len(EN) == len(caps), (len(EN), len(caps), [c[2] for c in caps])


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/ChausathYogini_Hirapur_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

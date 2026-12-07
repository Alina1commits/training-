#!/usr/bin/env python3
"""Hindi + English .srt from the caption timings."""
import json
import gk_timeline as TL

caps = TL.captions()
EN = ["Did you know… a lake,", "that Shiva made with his trishul?", "This is Gosaikunda!",
      "The legend says,", "the halahal poison from the churning of the ocean,", "Shiva drank it.",
      "His throat turned blue,", "and the burning grew.", "Seeking coolness,", "Shiva struck the Himalaya with his trishul…",
      "and a stream of water burst out!", "It is said,", "entering this icy water,", "Shiva calmed the poison's burning.",
      "That became Gosaikunda lake —", "in Rasuwa, Nepal,", "at about 4,380 metres.",
      "For about six months a year,", "this lake stays frozen…", "and from it flows,", "the Trishuli river!",
      "Every year on Janai Purnima,", "thousands of devotees from Nepal and India,", "walk for days,", "to take a dip here.",
      "And it is believed,", "this lake's water,", "reaches the pond of Kumbheshwar temple in Patan!",
      "Will you climb this high,", "and take a dip here?", "Write Har Har Mahadev,", "and follow!"]
assert len(EN) == len(caps), (len(EN), len(caps), [c[2] for c in caps])


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/Gosaikunda_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

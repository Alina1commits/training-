#!/usr/bin/env python3
"""Hindi + English .srt from the caption timings."""
import st_timeline as TL

caps = TL.captions()
EN = ["In a Ram temple of Ayodhya…", "a stone from Sri Lanka?", "This is the Seetha Amman temple, Sri Lanka!",
      "It is believed, this is Ashok Vatika…", "where Ravana held Mother Sita captive.",
      "In the hills of Nuwara Eliya,", "among the tea gardens.",
      "It is said, right here Hanuman gave Mother Sita,", "Shri Ram's ring.",
      "In this stream flowing by the temple,", "Mother Sita used to bathe.",
      "And these round marks on the rock…", "are believed to be Hanuman's footprints!",
      "The soil here is black… it is said,", "from the fire Hanuman lit.",
      "About 100 years ago,", "three idols were found in this very stream.",
      "And in 2021,", "a stone from this very stream,", "was taken to Ayodhya!",
      "Will you go to see Ashok Vatika?", "Write Jai Sita Mata,", "and follow!"]
assert len(EN) == len(caps), (len(EN), len(caps), [c[2] for c in caps])


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/SeethaAmman_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

#!/usr/bin/env python3
"""Hindi + English .srt from the caption timings."""
import json
import lp_timeline as TL

caps = TL.captions()
EN = ["A pillar…", "that never touches the ground!",
      "A small village in Andhra Pradesh —", "Lepakshi.",
      "Legend says,", "wounded while fighting Ravana, Jatayu fell right here.",
      "Seeing him, Shri Ram said —", "Le Pakshi! Meaning, rise, O bird.",
      "In the 16th century,", "in the Vijayanagara era,",
      "the brothers Virupanna and Viranna built the Veerabhadra temple here.",
      "The temple hall has seventy stone pillars.",
      "But one of these pillars…", "never touches the ground.",
      "People pass a cloth under it —", "it is believed,", "this brings good luck.",
      "And near the temple,", "a giant Nandi carved from a single stone —", "about twenty-seven feet long!",
      "It is counted among the largest Nandis in India.",
      "Lepakshi —", "where even stones hang in the air.",
      "Have you been to Lepakshi?", "Write in the comments —", "Jai Veerabhadra!",
      "If you liked the video, hit like,", "share it,", "and do follow!"]
assert len(EN) == len(caps), (len(EN), len(caps), [c[2] for c in caps])


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/Lepakshi_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

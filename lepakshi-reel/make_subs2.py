#!/usr/bin/env python3
"""Hindi + English .srt for the Lepakshi remake (Kokoro voice)."""
import lp2_timeline as TL

caps = TL.captions()
EN = ["This cloth…", "under a stone pillar,", "is passing right through!",
      "This is the Veerabhadra temple of Lepakshi!",
      "Of its 70 pillars, one", "doesn't fully touch the ground.",
      "People pass a cloth under it…", "it is believed,", "this brings good luck.",
      "It is said,", "in British times an engineer tried to move it…", "and the pillar shifted a little!",
      "This temple, in the 16th century,", "was built by the brothers Virupanna and Viranna.",
      "It is believed,", "wounded fighting Ravana, Jatayu fell right here…",
      "and Shri Ram said, Le Pakshi!", "Meaning, rise, O bird.",
      "Nearby, carved from a single stone,", "a seven-hooded serpent", "shades the Shivling.",
      "And a Nandi from a single stone,", "about 27 feet long!",
      "Will you too,", "pass a cloth under this pillar?",
      "Write Jai Veerabhadra,", "and follow!"]
assert len(EN) == len(caps), (len(EN), len(caps))


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/Lepakshi_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

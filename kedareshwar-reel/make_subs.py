#!/usr/bin/env python3
"""Hindi + English .srt from the caption timings."""
import kd_timeline as TL

caps = TL.captions()
EN = ["The end of Kali Yuga?", "Kedareshwar Cave!", "Here, around the Shivling,", "there were four pillars… three have broken.",
      "And it is believed…", "the day the fourth one breaks,", "that day Kali Yuga will end!",
      "This cave is,", "on Harishchandragad fort in Maharashtra,", "at a height of about 1,400 metres.",
      "After hours of climbing…", "a dark cave in the rock.", "Inside,", "a Shivling of about 5 feet…",
      "stands in waist-deep, ice-cold water.", "It is believed,", "these four pillars are the four yugas —",
      "Satya, Treta, Dwapara,", "and Kali.", "At the end of each yuga,", "a pillar broke… now only one is left.",
      "Historians date these caves,", "to about the 11th century.", "And in the rains?",
      "a strong stream blocks the way…", "reaching the Shivling becomes almost impossible!",
      "How long will the fourth pillar stand?", "Write Jai Bholenath, and follow!"]
assert len(EN) == len(caps), (len(EN), len(caps), [c[2] for c in caps])


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/Kedareshwar_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

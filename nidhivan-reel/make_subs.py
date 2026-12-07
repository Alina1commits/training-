#!/usr/bin/env python3
"""Hindi + English .srt from the caption timings."""
import nv_timeline as TL

caps = TL.captions()
EN = ["Could you…", "stay here for one night?", "This is Nidhivan, Vrindavan!", "After the evening aarti,",
      "the gates here are closed…", "no one stays inside at night.", "In the Rang Mahal,",
      "every night a sandalwood bed is made…", "water, a datun twig,", "paan and sweets are placed there.",
      "And it is believed…", "in the morning the bed is found disturbed,", "and the paan eaten!",
      "It is said that at night Shri Krishna,", "with Radha and the gopis,", "performs the raas here.",
      "These short, tangled tulsi trees,", "grow in pairs…", "it is believed, at night they become the gopis.",
      "It is believed,", "that right here, through Swami Haridas's devotion,", "Banke Bihari ji appeared.",
      "And it is said,", "as dusk falls, even monkeys and birds,", "leave this forest!",
      "So… would you stay one night in Nidhivan?", "Write Radhe Radhe, and follow!"]
assert len(EN) == len(caps), (len(EN), len(caps), [c[2] for c in caps])


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/Nidhivan_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

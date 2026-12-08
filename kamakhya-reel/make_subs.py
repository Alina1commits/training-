#!/usr/bin/env python3
"""Hindi + English .srt from the caption timings."""
import kk_timeline as TL

caps = TL.captions()
EN = ["A goddess… who bleeds every year!", "This is Maa Kamakhya's abode, Assam!",
      "In Guwahati, on Nilachal hill,", "on the banks of the Brahmaputra.",
      "The legend: after Sati gave up her body,", "Shiva, lost in grief,", "wandered carrying her body.",
      "Then, by Vishnu's Sudarshan chakra,", "Sati's body was divided into many parts.",
      "Wherever the parts fell,", "Shakti Peeths arose.",
      "It is believed the yoni part of the Mother fell here…", "so there is no idol here.",
      "In the cave there is a stone,", "over which a natural spring", "flows forever.",
      "Every year in June, at the Ambubachi Mela,", "the temple stays closed for 3 days.",
      "Folk belief says,", "in these days the Mother menstruates…", "and even the Brahmaputra's water turns red!",
      "On the fourth day the doors open,", "and the prasad is… a red cloth!",
      "Here, menstruation is not a shame…", "it is seen as Shakti (divine power).",
      "Will you go to the Ambubachi Mela?", "Write Jai Maa Kamakhya in the comments,",
      "and for more such stories,", "follow!"]
assert len(EN) == len(caps), (len(EN), len(caps), [c[2] for c in caps])


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/Kamakhya_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

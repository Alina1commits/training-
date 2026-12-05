#!/usr/bin/env python3
"""Hindi + English .srt from the caption timings."""
import json
import timeline as TL

caps = TL.captions()
EN = ["One night…", "and millions of gods turned to stone?",
      "Hidden in the dense jungles of Tripura is a hill.", "Its name — Unakoti.",
      "Unakoti means — one less", "than a crore.",
      "Legend says, one night Lord Shiva,", "was travelling to Kashi with a crore gods and goddesses.",
      "They stopped here for the night, and Shiva said —", "be up before sunrise, all of you.",
      "But in the morning…", "no one but Shiva woke up.",
      "Angry, Shiva laid a curse —", "and all the gods turned to stone.",
      "Another story says —", "a sculptor named Kallu Kumhar,", "vowed to carve a crore idols in a single night.",
      "But as dawn broke…", "he was just one idol short.",
      "Even today, giant faces carved into the rocks can be seen here.",
      "The biggest is —", "Unakotishwara Kal Bhairava.", "About thirty feet tall.",
      "It is believed,", "these carvings date from the 7th to 9th century.",
      "Jungle, waterfalls,", "and gods asleep in stone…", "Unakoti —", "where every rock is a story.",
      "Had you heard of Unakoti before?", "Write in the comments —", "Har Har Mahadev!",
      "And for more hidden sacred places,", "follow the channel."]
assert len(EN) == len(caps), (len(EN), len(caps), [c[2] for c in caps])


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in caps]), ('en', EN)):
    with open(f'upload/Unakoti_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, (c, txt) in enumerate(zip(caps, texts), 1):
            f.write(f'{i}\n{ts(c[0])} --> {ts(c[1])}\n{txt}\n\n')
print('ok', len(caps))

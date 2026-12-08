#!/usr/bin/env python3
"""Kamakhya narration: Kokoro hf_beta (Apache 2.0, OK for monetization) with an emotion mood on every line.
On-screen hook is bilingual (THE GODDESS WHO BLEEDS / वो देवी, जो रजस्वला होती हैं); the SPOKEN hook is Hindi only."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'voices'))
import kokoro_tts

LINES = [
    ('एक देवी… जो हर साल रजस्वला होती हैं!', 'mystery'),
    ('ये है माँ कामाख्या का धाम, असम!', 'excite'),
    ('गुवाहाटी में, नीलाचल पहाड़ी पर, ब्रह्मपुत्र के किनारे।', 'neutral'),
    ('कथा है, सती के देह त्याग के बाद, शोक में डूबे शिव, उनका शरीर लेकर घूमने लगे।', 'devotion'),
    ('तब विष्णु जी के सुदर्शन चक्र से, सती का शरीर कई भागों में बँट गया।', 'surprise'),
    ('जहाँ-जहाँ अंग गिरे, वहाँ शक्तिपीठ बने।', 'neutral'),
    ('मान्यता है, यहाँ माँ का योनि भाग गिरा… इसलिए यहाँ कोई मूर्ति नहीं है।', 'mystery'),
    ('गुफा में एक शिला है, जिस पर प्राकृतिक जलधारा, सदा बहती रहती है।', 'devotion'),
    ('हर साल जून में, अंबुबाची मेले में, मंदिर तीन दिन बंद रहता है।', 'neutral'),
    ('लोक मान्यता है, इन दिनों माँ रजस्वला होती हैं… और ब्रह्मपुत्र का जल भी लाल हो जाता है!', 'mystery'),
    ('चौथे दिन द्वार खुलते हैं, और प्रसाद में मिलता है… लाल वस्त्र!', 'excite'),
    ('यहाँ रजस्वला होना लज्जा नहीं… शक्ति माना जाता है।', 'devotion'),
    ('क्या आप अंबुबाची मेले में जाएँगे?', 'question'),
    ('कमेंट में लिखिए, जय माँ कामाख्या, और ऐसी ही कथाओं के लिए, फ़ॉलो कीजिए!', 'excite'),
]

if __name__ == '__main__':
    out = []
    for i, (text, mood) in enumerate(LINES):
        fn = f'audio/line_{i:02d}.wav'
        d = kokoro_tts.synth_line(text, os.path.join(HERE, fn), 'female', mood=mood)
        out.append({'file': fn, 'text': text, 'mood': mood, 'dur': round(d, 3)})
        print(i, round(d, 2), mood, text)
    json.dump(out, open(os.path.join(HERE, 'audio/lines.json'), 'w'), ensure_ascii=False, indent=1)
    print('total', round(sum(x['dur'] for x in out), 2))

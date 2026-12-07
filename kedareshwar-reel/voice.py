#!/usr/bin/env python3
"""Free, commercial-use Hindi narration: Kokoro hm_omega (male), see ../voices/kokoro_tts.py."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voices'))
import kokoro_tts

LINES = {
    'hook': ['कलियुग का अंत?', 'केदारेश्वर गुफा!',
             'यहाँ शिवलिंग के चारों ओर, चार खंभे थे… तीन टूट चुके हैं।',
             'और मान्यता है… जिस दिन चौथा टूटेगा, उस दिन कलियुग का अंत होगा!'],
    'main': [
        'ये गुफा है, महाराष्ट्र के हरिश्चंद्रगढ़ किले पर, लगभग चौदह सौ मीटर की ऊँचाई पर।',
        'घंटों की चढ़ाई के बाद… चट्टान में एक अँधेरी गुफा।',
        'अंदर, लगभग पाँच फ़ुट का शिवलिंग… कमर तक बर्फ़ जैसे ठंडे पानी में खड़ा है।',
        'माना जाता है, ये चार खंभे चार युग हैं — सतयुग, त्रेता, द्वापर, और कलियुग।',
        'हर युग के अंत पर, एक खंभा टूटा… अब बस एक बचा है।',
        'इतिहासकार इन गुफाओं को, लगभग ग्यारहवीं सदी का मानते हैं।',
        'और बारिश में? तेज़ धारा रास्ता रोक देती है… शिवलिंग तक पहुँचना लगभग नामुमकिन!',
    ],
    'cta': ['चौथा खंभा कब तक खड़ा रहेगा?', 'जय भोलेनाथ लिखिए, फ़ॉलो कीजिए!'],
}

out = {}
for part, lines in LINES.items():
    out[part] = []
    for i, text in enumerate(lines):
        fn = f'audio/{part}_{i:02d}.wav'
        dur = kokoro_tts.synth(text, fn, 'male')
        out[part].append({'file': fn, 'text': text, 'dur': round(dur, 3)})
        print(part, i, round(dur, 2), text)
json.dump(out, open('audio/lines.json', 'w'), ensure_ascii=False, indent=1)

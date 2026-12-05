#!/usr/bin/env python3
"""Free Hindi narration with Piper. Male voice: hi_IN-pratham-medium at length-scale 0.88."""
import json
import subprocess
import wave

MODEL = 'build/models/hi_IN-pratham-medium.onnx'
SPEED = '0.88'
LINES = {
    'hook': ['एक खंभा…', 'जो ज़मीन को छूता ही नहीं!'],
    'main': [
        'आंध्र प्रदेश का एक छोटा सा गाँव — लेपाक्षी।',
        'मान्यता है, रावण से लड़ते हुए घायल जटायु यहीं गिरे थे।',
        'श्रीराम ने उन्हें देखकर कहा — ले पक्षी! यानी, उठो पक्षी।',
        'सोलहवीं सदी में, विजयनगर काल में, विरूपण्णा और विरण्णा भाइयों ने यहाँ वीरभद्र मंदिर बनवाया।',
        'मंदिर के मंडप में सत्तर पत्थर के खंभे हैं।',
        'पर इनमें से एक खंभा… ज़मीन को छूता ही नहीं।',
        'लोग इसके नीचे से कपड़ा निकालते हैं — मान्यता है, इससे सौभाग्य आता है।',
        'और मंदिर के पास, एक ही पत्थर से बना विशाल नंदी — लगभग सत्ताईस फ़ुट लंबा!',
        'इसे भारत के सबसे बड़े नंदी में गिना जाता है।',
        'लेपाक्षी — जहाँ पत्थर भी हवा में ठहर जाते हैं।',
    ],
    'cta': ['क्या आप लेपाक्षी गए हैं?', 'कमेंट में लिखिए —', 'जय वीरभद्र!',
            'वीडियो अच्छा लगा तो लाइक कीजिए,', 'शेयर कीजिए,', 'और फ़ॉलो ज़रूर कीजिए!'],
}

out = {}
for part, lines in LINES.items():
    out[part] = []
    for i, text in enumerate(lines):
        fn = f'audio/{part}_{i:02d}.wav'
        subprocess.run(['python3', '-m', 'piper', '-m', MODEL, '--length-scale', SPEED, '--sentence-silence', '0.15',
                        '-f', fn], input=text.encode(), check=True, capture_output=True)
        with wave.open(fn) as w:
            dur = w.getnframes() / w.getframerate()
        out[part].append({'file': fn, 'text': text, 'dur': round(dur, 3)})
        print(part, i, round(dur, 2), text)
json.dump(out, open('audio/lines.json', 'w'), ensure_ascii=False, indent=1)

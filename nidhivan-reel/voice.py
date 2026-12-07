#!/usr/bin/env python3
"""Free, commercial-use Hindi narration: Kokoro hf_beta (female), see ../voices/kokoro_tts.py."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voices'))
import kokoro_tts

LINES = {
    'hook': ['क्या आप यहाँ… एक रात रुक सकते हैं?', 'ये है निधिवन, वृंदावन!'],
    'main': [
        'शाम की आरती के बाद, यहाँ के दरवाज़े बंद हो जाते हैं… रात को कोई अंदर नहीं रुकता।',
        'रंग महल में, हर रात चंदन का पलंग सजता है… पानी, दातुन, पान और मिठाई रखी जाती है।',
        'और मान्यता है… सुबह पलंग बिखरा मिलता है, और पान खाया हुआ!',
        'कहते हैं, रात को श्रीकृष्ण, राधा और गोपियों के साथ, यहाँ रास रचाते हैं।',
        'ये छोटे, उलझे तुलसी के पेड़, जोड़ों में उगते हैं… मान्यता है, रात को यही गोपियाँ बन जाते हैं।',
        'माना जाता है, यहीं स्वामी हरिदास की भक्ति से, बाँके बिहारी जी प्रकट हुए।',
        'और कहते हैं, शाम होते ही बंदर और पंछी भी, ये वन छोड़ देते हैं!',
    ],
    'cta': ['तो… क्या आप निधिवन में एक रात रुकेंगे?', 'राधे राधे लिखिए, फ़ॉलो कीजिए!'],
}

out = {}
for part, lines in LINES.items():
    out[part] = []
    for i, text in enumerate(lines):
        fn = f'audio/{part}_{i:02d}.wav'
        dur = kokoro_tts.synth(text, fn, 'female')
        out[part].append({'file': fn, 'text': text, 'dur': round(dur, 3)})
        print(part, i, round(dur, 2), text)
json.dump(out, open('audio/lines.json', 'w'), ensure_ascii=False, indent=1)

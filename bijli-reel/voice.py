#!/usr/bin/env python3
"""Free, commercial-use Hindi narration: Kokoro hf_beta (female), see ../voices/kokoro_tts.py."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voices'))
import kokoro_tts

LINES = {
    'hook': ['बिजली महादेव!', 'मान्यता है, यहाँ लगभग हर बारह साल…', 'आसमान से बिजली, सीधे शिवलिंग पर गिरती है!'],
    'main': [
        'और शिवलिंग, टुकड़े-टुकड़े हो जाता है।',
        'फिर पुजारी, मक्खन और सत्तू से टुकड़ों को जोड़ते हैं…',
        'और शिवलिंग फिर से, पहले जैसा हो जाता है!',
        'पर ऐसा क्यों होता है?',
        'कथा है, दैत्य कुलांत अजगर बनकर, पूरी घाटी डुबोना चाहता था।',
        'महादेव ने उसका वध किया, और उसका शरीर पहाड़ बन गया।',
        'मान्यता है, घाटी को बचाने के लिए, महादेव बिजली का वार अपने ऊपर ले लेते हैं।',
        'ये है कुल्लू का बिजली महादेव — लगभग दो हज़ार चार सौ साठ मीटर की ऊँचाई पर।',
    ],
    'cta': ['आप इसे आस्था मानते हैं, या विज्ञान?', 'कमेंट कीजिए, और फ़ॉलो कीजिए!'],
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

#!/usr/bin/env python3
"""Free, commercial-use Hindi narration: Kokoro hm_omega (male), see ../voices/kokoro_tts.py."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voices'))
import kokoro_tts

LINES = {
    'hook': ['क्या आपने कभी ऐसा मंदिर देखा है…', 'जिसकी कोई छत ही नहीं?'],
    'main': [
        'इसकी कहानी शुरू होती है, दैत्य रक्तबीज से।',
        'कथा है, उसके खून की हर बूँद से, एक नया दैत्य पैदा हो जाता था।',
        'तब देवी दुर्गा ने, चौंसठ योगिनियों का रूप लिया…',
        'और योगिनियों ने उसका खून, ज़मीन पर गिरने से पहले ही पी लिया!',
        'उन्हीं चौंसठ योगिनियों का मंदिर है — ओडिशा के हीरापुर में, भुवनेश्वर के पास।',
        'माना जाता है, नौवीं सदी में रानी हीरादेवी ने इसे बनवाया।',
        'गोल दीवार, ऊपर खुला आसमान, और अंदर काले पत्थर की योगिनियाँ।',
        'सिर्फ़ लगभग पच्चीस फ़ुट चौड़ा — भारत के सबसे छोटे योगिनी मंदिरों में से एक।',
    ],
    'cta': ['चौंसठ में से, आप किस योगिनी का नाम जानते हैं?', 'कमेंट कीजिए, और फ़ॉलो कीजिए!'],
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

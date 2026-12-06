#!/usr/bin/env python3
"""Free, commercial-use Hindi narration: Kokoro hm_omega (male), see ../voices/kokoro_tts.py."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voices'))
import kokoro_tts

LINES = {
    'hook': ['तनोट माता!', 'उन्नीस सौ पैंसठ… यहाँ लगभग तीन हज़ार गोले बरसे…', 'पर मान्यता है, मंदिर के पास गिरा एक भी गोला नहीं फटा!'],
    'main': [
        'आज भी कई बिना फटे गोले, यहाँ संग्रहालय में रखे हैं।',
        'जैसलमेर से लगभग एक सौ बीस किलोमीटर दूर, पाकिस्तान सीमा के पास।',
        'और यहाँ के पुजारी हैं… बी एस एफ के जवान!',
        'युद्ध के बाद से, सीमा सुरक्षा बल ही मंदिर की देखभाल करता है।',
        'मान्यता है, लगभग बारह सौ साल पहले, भाटी राजा तनु राव ने ये मंदिर बनवाया।',
        'तनोट माता को, हिंगलाज माता का रूप माना जाता है।',
        'उन्नीस सौ इकहत्तर में, पास ही लोंगेवाला की लड़ाई जीती गई, और यहाँ विजय स्तंभ बना।',
    ],
    'cta': ['जवानों के साथ आरती करेंगे?', 'जय तनोट माता लिखिए, और फ़ॉलो कीजिए!'],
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

#!/usr/bin/env python3
"""Free, commercial-use Hindi narration: Kokoro hf_beta (female), see ../voices/kokoro_tts.py."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voices'))
import kokoro_tts

LINES = {
    'hook': ['क्या आप जानते हैं… एक झील, जिसे शिव ने अपने त्रिशूल से बनाया था?', 'ये है गोसाइँकुण्ड!'],
    'main': [
        'कथा है, समुद्र मंथन से निकला हलाहल विष, शिव ने पी लिया।',
        'उनका कंठ नीला हो गया, और जलन बढ़ने लगी।',
        'ठंडक की तलाश में, शिव ने हिमालय पर त्रिशूल मारा… और पानी की धार फूट पड़ी!',
        'कहते हैं, इसी बर्फ़ीले जल में उतरकर, शिव ने विष की जलन शांत की।',
        'वही बनी गोसाइँकुण्ड झील — नेपाल के रसुवा में, लगभग चार हज़ार तीन सौ अस्सी मीटर की ऊँचाई पर।',
        'साल में लगभग छह महीने, ये झील जमी रहती है… और इसी से निकलती है, त्रिशूली नदी!',
        'हर साल जनै पूर्णिमा पर, नेपाल और भारत से हज़ारों श्रद्धालु, कई दिन पैदल चलकर, यहाँ डुबकी लगाने आते हैं।',
        'और मान्यता है, इसी झील का पानी, पाटन के कुंभेश्वर मंदिर के कुंड तक पहुँचता है!',
    ],
    'cta': ['क्या आप इतनी ऊँचाई चढ़कर, यहाँ डुबकी लगाएँगे?', 'हर हर महादेव लिखिए, और फ़ॉलो कीजिए!'],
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

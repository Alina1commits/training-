#!/usr/bin/env python3
"""Free Hindi narration with Piper. Male voice: hi_IN-pratham-medium at length-scale 0.88."""
import json
import subprocess
import wave

MODEL = 'build/models/hi_IN-pratham-medium.onnx'
SPEED = '0.88'
LINES = {
    'hook': ['तीन हज़ार गोले…', 'पर मंदिर को कुछ नहीं हुआ!'],
    'main': [
        'राजस्थान में जैसलमेर से लगभग एक सौ बीस किलोमीटर दूर, पाकिस्तान सीमा के पास — तनोट माता का मंदिर।',
        'मान्यता है, लगभग बारह सौ साल पहले भाटी राजा तनु राव ने यह मंदिर बनवाया।',
        'तनोट माता को हिंगलाज माता का रूप माना जाता है।',
        'फिर आया उन्नीस सौ पैंसठ का युद्ध।',
        'कहा जाता है, दुश्मन ने इस इलाके पर लगभग तीन हज़ार गोले दागे।',
        'सैकड़ों गोले मंदिर के आसपास आकर गिरे…',
        'पर मान्यता है, एक भी गोला नहीं फटा!',
        'आज भी कई बिना फटे गोले, मंदिर के संग्रहालय में रखे हैं।',
        'युद्ध के बाद, सीमा सुरक्षा बल — बी एस एफ — ने मंदिर की देखभाल संभाल ली।',
        'आज भी यहाँ पूजा और आरती, बी एस एफ के जवान ही करते हैं।',
        'उन्नीस सौ इकहत्तर में, पास ही लोंगेवाला की लड़ाई में भारत की जीत हुई,',
        'और मंदिर परिसर में विजय स्तंभ बनाया गया।',
        'तनोट माता — सरहद पर खड़े जवानों की देवी।',
    ],
    'cta': ['क्या आप तनोट माता के दर्शन करना चाहेंगे?', 'कमेंट में लिखिए —', 'जय तनोट माता!',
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

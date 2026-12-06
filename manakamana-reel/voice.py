#!/usr/bin/env python3
"""Free Hindi narration with Piper. Male voice: hi_IN-pratham-medium at length-scale 0.88."""
import json
import subprocess
import wave

MODEL = 'build/models/hi_IN-pratham-medium.onnx'
SPEED = '0.88'
LINES = {
    'hook': ['नेपाल का एक मंदिर…', 'जहाँ माना जाता है, हर मनोकामना पूरी होती है!'],
    'main': [
        'नेपाल के गोरखा ज़िले में, पहाड़ की चोटी पर — मनकामना देवी का मंदिर।',
        'मनकामना यानी — मन की कामना पूरी करने वाली देवी।',
        'कथा है, सत्रहवीं सदी में, गोरखा के राजा राम शाह की रानी के पास दिव्य शक्तियाँ थीं।',
        'यह रहस्य सिर्फ़ उनके भक्त लखन थापा जानते थे।',
        'राजा की मृत्यु के बाद, रानी सती हो गईं — पर वचन दे गईं, कि वे लौटेंगी।',
        'कुछ समय बाद, एक किसान का हल एक पत्थर से टकराया… और उससे दूध और खून बहने लगा!',
        'लखन थापा ने वहीं मंदिर बनवाया — और आज भी यहाँ के पुजारी, उन्हीं के वंशज होते हैं।',
        'पहले यहाँ पहुँचने के लिए, भक्त नीचे घाटी से, लगभग तीन घंटे की खड़ी चढ़ाई करते थे।',
        'फिर, उन्नीस सौ अट्ठानवे में, यहाँ नेपाल की पहली व्यावसायिक केबल कार शुरू हुई।',
        'लगभग पौने तीन किलोमीटर का सफ़र — अब सिर्फ़ लगभग दस मिनट में!',
        'मनकामना — जहाँ भक्ति, बादलों के ऊपर से गुज़रती है।',
    ],
    'cta': ['क्या आप मनकामना गए हैं?', 'कमेंट में लिखिए —', 'जय माँ मनकामना!',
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

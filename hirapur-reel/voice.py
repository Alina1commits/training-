#!/usr/bin/env python3
"""Free Hindi narration with Piper. Male voice: hi_IN-pratham-medium at length-scale 0.88."""
import json
import subprocess
import wave

MODEL = 'build/models/hi_IN-pratham-medium.onnx'
SPEED = '0.88'
LINES = {
    'hook': ['एक मंदिर… जिसकी कोई छत ही नहीं!', 'और अंदर — चौंसठ योगिनियाँ!'],
    'main': [
        'ओडिशा में, भुवनेश्वर से लगभग बीस किलोमीटर दूर, हीरापुर गाँव में है — चौंसठ योगिनी मंदिर।',
        'माना जाता है, इसे नौवीं सदी में, भौम-कर वंश की रानी हीरादेवी ने बनवाया था।',
        'यह मंदिर गोल है, और ऊपर से पूरी तरह खुला — सीधे आसमान के नीचे।',
        'अंदर की दीवार में, काले पत्थर से तराशी गई योगिनियों की मूर्तियाँ हैं।',
        'कथा है — दैत्य रक्तबीज के खून की हर बूँद से, एक नया दैत्य पैदा हो जाता था।',
        'तब देवी दुर्गा ने, चौंसठ योगिनियों का रूप लिया…',
        'और योगिनियों ने उसका खून, ज़मीन पर गिरने से पहले ही पी लिया!',
        'उन्नीस सौ तिरपन में, केदारनाथ महापात्र इस मंदिर को, दुनिया के सामने लाए।',
        'यह भारत के सबसे छोटे योगिनी मंदिरों में से एक है — सिर्फ़ लगभग पच्चीस फ़ुट चौड़ा।',
        'हीरापुर — जहाँ शक्ति, खुले आसमान के नीचे विराजती है।',
    ],
    'cta': ['क्या आप हीरापुर गए हैं?', 'कमेंट में लिखिए —', 'जय चौंसठ योगिनी माँ!',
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

#!/usr/bin/env python3
"""Free Hindi narration with Piper. Female voice: hi_IN-priyamvada-medium at length-scale 0.85."""
import json
import subprocess
import wave

MODEL = 'build/models/hi_IN-priyamvada-medium.onnx'
SPEED = '0.85'
LINES = {
    'hook': ['आसमान से बिजली गिरती है…', 'और शिवलिंग टुकड़े-टुकड़े हो जाता है!'],
    'main': [
        'हिमाचल प्रदेश के कुल्लू में, लगभग दो हज़ार चार सौ साठ मीटर की ऊँचाई पर — बिजली महादेव का मंदिर।',
        'मान्यता है, कुलांत नाम का एक दैत्य, विशाल अजगर बनकर आया,',
        'और ब्यास नदी को रोककर पूरी घाटी डुबोना चाहता था।',
        'तब भगवान शिव ने उसका वध किया।',
        'कहा जाता है, उसका शरीर पहाड़ बन गया — और इसी से नाम पड़ा, कुल्लू।',
        'मंदिर के पास लगभग साठ फ़ुट ऊँचा, लकड़ी का एक स्तंभ है।',
        'मान्यता है, लगभग हर बारह साल में, यहाँ आसमान से बिजली गिरती है,',
        'और शिवलिंग टूटकर बिखर जाता है।',
        'तब पुजारी मक्खन और सत्तू से टुकड़ों को जोड़ते हैं…',
        'और शिवलिंग फिर से पहले जैसा हो जाता है!',
        'मान्यता है, घाटी को बचाने के लिए, महादेव बिजली का वार अपने ऊपर ले लेते हैं।',
        'बिजली महादेव — जहाँ आस्था, बिजली से भी बड़ी है।',
    ],
    'cta': ['क्या आप बिजली महादेव गए हैं?', 'कमेंट में लिखिए —', 'जय बिजली महादेव!',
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

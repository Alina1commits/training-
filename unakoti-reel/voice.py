#!/usr/bin/env python3
"""Free Hindi narration with Piper (voice: hi_IN-priyamvada-medium). One wav per line + timing json."""
import json
import subprocess
import wave

MODEL = 'build/models/hi_IN-priyamvada-medium.onnx'
LINES = {
    'hook': ['एक रात…', 'और करोड़ों देवता बन गए पत्थर?'],
    'main': [
        'त्रिपुरा के घने जंगलों में छिपी है एक पहाड़ी।',
        'नाम है — उनाकोटी।',
        'उनाकोटी यानी — एक करोड़ में, एक कम।',
        'मान्यता है, एक रात भगवान शिव, करोड़ देवी-देवताओं के साथ काशी जा रहे थे।',
        'रात यहीं रुके, और शिव ने कहा — सूर्योदय से पहले, सब उठ जाना।',
        'पर सुबह… शिव के सिवा कोई नहीं जागा।',
        'क्रोधित शिव ने श्राप दिया — और सभी देवता पत्थर बन गए।',
        'एक और कथा कहती है — कल्लू कुम्हार नाम के शिल्पकार ने, एक ही रात में करोड़ मूर्तियाँ गढ़ने की ठानी।',
        'पर सुबह होते-होते… बस एक मूर्ति कम रह गई।',
        'आज भी यहाँ चट्टानों पर उकेरे गए विशाल चेहरे दिखते हैं।',
        'सबसे बड़ा है — उनाकोटीश्वर काल भैरव। लगभग तीस फ़ुट ऊँचा।',
        'माना जाता है, ये नक्काशियाँ सातवीं से नौवीं सदी की हैं।',
        'जंगल, झरने, और पत्थर में सोए देवता…',
        'उनाकोटी — जहाँ हर चट्टान एक कहानी है।',
    ],
    'cta': ['क्या आपने उनाकोटी का नाम पहले सुना था?', 'कमेंट में लिखिए —', 'हर हर महादेव!',
            'और ऐसे ही अनसुने पवित्र धामों के लिए,', 'चैनल को फ़ॉलो करें।'],
}

out = {}
for part, lines in LINES.items():
    out[part] = []
    for i, text in enumerate(lines):
        fn = f'audio/{part}_{i:02d}.wav'
        subprocess.run(['python3', '-m', 'piper', '-m', MODEL, '-f', fn], input=text.encode(), check=True,
                       capture_output=True)
        with wave.open(fn) as w:
            dur = w.getnframes() / w.getframerate()
        out[part].append({'file': fn, 'text': text, 'dur': round(dur, 3)})
        print(part, i, round(dur, 2), text)
json.dump(out, open('audio/lines.json', 'w'), ensure_ascii=False, indent=1)

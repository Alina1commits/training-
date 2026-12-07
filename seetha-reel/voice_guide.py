#!/usr/bin/env python3
"""TEMPORARY guide narration (Kokoro hf_beta + emotion moods) so the animation can be timed before the user's own
recording arrives. The final reel uses the user's voice (audio_user/, same lines.json format)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'voices'))
import kokoro_tts

# (text, mood) — the same script the user is recording
LINES = [
    ('अयोध्या के राम मंदिर में… श्रीलंका का एक पत्थर?', 'question'),
    ('ये है सीता अम्मन मंदिर, श्रीलंका!', 'excite'),
    ('मान्यता है, यही है अशोक वाटिका… जहाँ रावण ने माता सीता को क़ैद रखा।', 'mystery'),
    ('नुवारा एलिया की पहाड़ियों में, चाय के बागानों के बीच।', 'neutral'),
    ('कहते हैं, यहीं हनुमान जी ने सीता माता को, श्रीराम की अंगूठी दी।', 'surprise'),
    ('मंदिर के पास बहती इस धारा में, सीता माता स्नान करती थीं।', 'devotion'),
    ('और पत्थर पर ये गोल निशान… हनुमान जी के पैरों के निशान माने जाते हैं!', 'surprise'),
    ('यहाँ की मिट्टी काली है… कहते हैं, हनुमान जी की लगाई आग से।', 'mystery'),
    ('लगभग सौ साल पहले, इसी धारा में तीन मूर्तियाँ मिलीं।', 'neutral'),
    ('और दो हज़ार इक्कीस में, इसी धारा का एक पत्थर, अयोध्या ले जाया गया!', 'excite'),
    ('क्या आप अशोक वाटिका देखने जाएँगे?', 'question'),
    ('जय सीता माता लिखिए, और फ़ॉलो कीजिए!', 'excite'),
]

if __name__ == '__main__':
    out = []
    for i, (text, mood) in enumerate(LINES):
        fn = f'audio_guide/line_{i:02d}.wav'
        d = kokoro_tts.synth_line(text, os.path.join(HERE, fn), 'female', mood=mood)
        out.append({'file': fn, 'text': text, 'mood': mood, 'dur': round(d, 3)})
        print(i, round(d, 2), mood, text)
    json.dump(out, open(os.path.join(HERE, 'audio_guide/lines.json'), 'w'), ensure_ascii=False, indent=1)
    print('total', round(sum(x['dur'] for x in out), 2))

#!/usr/bin/env python3
"""Lepakshi remake (2D + paper-cut): free, commercial-use Hindi narration, Kokoro hm_omega (male), ../voices/kokoro_tts.py."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voices'))
import kokoro_tts

LINES = {
    'hook': ['ये कपड़ा… पत्थर के खंभे के नीचे से, आर-पार निकल रहा है!', 'ये है लेपाक्षी का वीरभद्र मंदिर!'],
    'main': [
        'यहाँ के सत्तर खंभों में से एक, ज़मीन को पूरा छूता ही नहीं।',
        'लोग इसके नीचे से कपड़ा निकालते हैं… मान्यता है, इससे सौभाग्य आता है।',
        'कहते हैं, अंग्रेज़ों के ज़माने में एक इंजीनियर ने इसे हिलाया… और खंभा थोड़ा खिसक गया!',
        'ये मंदिर सोलहवीं सदी में, विरूपण्णा और विरण्णा भाइयों ने बनवाया।',
        'मान्यता है, रावण से लड़कर घायल जटायु यहीं गिरे… और श्रीराम ने कहा, ले पक्षी! यानी, उठो पक्षी।',
        'पास ही, एक ही पत्थर से बना, सात फनों वाला नाग, शिवलिंग पर छाया किए है।',
        'और एक ही पत्थर का नंदी, लगभग सत्ताईस फ़ुट लंबा!',
    ],
    'cta': ['क्या आप भी, इस खंभे के नीचे से कपड़ा निकालेंगे?', 'जय वीरभद्र लिखिए, और फ़ॉलो कीजिए!'],
}

out = {}
for part, lines in LINES.items():
    out[part] = []
    for i, text in enumerate(lines):
        fn = f'audio2/{part}_{i:02d}.wav'
        dur = kokoro_tts.synth(text, fn, 'male')
        out[part].append({'file': fn, 'text': text, 'dur': round(dur, 3)})
        print(part, i, round(dur, 2), text)
json.dump(out, open('audio2/lines.json', 'w'), ensure_ascii=False, indent=1)

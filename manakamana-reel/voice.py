#!/usr/bin/env python3
"""Free, commercial-use Hindi narration: Kokoro hf_beta (female), see ../voices/kokoro_tts.py."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voices'))
import kokoro_tts

LINES = {
    'hook': ['तीन घंटे की खड़ी चढ़ाई…', 'अब सिर्फ़ दस मिनट में!'],
    'main': [
        'ये है नेपाल का मनकामना मंदिर — गोरखा की पहाड़ी पर।',
        'पहले भक्त नीचे घाटी से, पैदल चढ़कर आते थे।',
        'फिर उन्नीस सौ अट्ठानवे में आई — नेपाल की पहली केबल कार।',
        'पर इस मंदिर की असली कहानी… सत्रहवीं सदी की है।',
        'कथा है, रानी की दिव्य शक्तियों का रहस्य, सिर्फ़ उनके भक्त लखन थापा जानते थे।',
        'रानी सती हुईं, पर वचन दे गईं — मैं लौटूँगी।',
        'फिर एक किसान का हल पत्थर से टकराया… और बहने लगा दूध और खून!',
        'वहीं बना यह मंदिर — और आज भी पुजारी, थापा के वंशज हैं।',
    ],
    'cta': ['आप पैदल जाएँगे या केबल कार से?', 'कमेंट कीजिए, और फ़ॉलो ज़रूर कीजिए!'],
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

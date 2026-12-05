#!/usr/bin/env python3
"""Write Hindi / English / Nepali .srt tracks from the caption timings in render.py."""
import render

EN = [
    "Fire burning beside water?", "In this Himalayan temple…", "it's true!",
    "High in Nepal's Himalayas,", "more than 3,700 metres up,", "there is a temple", "whose very name means —",
    "liberation.", "This is Muktinath.", "In Mustang district,", "at the foot of the Thorong La pass.",
    "For Hindus, it is Lord Vishnu's abode —", "one of the 108 Divya Desams.",
    "And for Buddhists, it is Chumig Gyatsa —", "the place of a hundred springs.",
    "All around the temple,", "icy water pours from 108 cow-head spouts.", "Pilgrims pass beneath every single one.",
    "Nearby is the Jwala Mai temple,", "where a natural flame has burned beside water for centuries.",
    "Fire, water and earth —", "all in one place.",
    "Below, in the Kali Gandaki river, lie shaligram stones —", "revered as a form of Vishnu himself.",
    "It is said", "every pilgrim who comes here", "takes one step towards moksha.", "Muktinath —",
    "where the journey itself is a prayer.",
    "Have you ever been to Muktinath?", "Write in the comments —", "Jai Muktinath!",
    "And for more stories of sacred places,", "follow the channel.",
]
NE = [
    "पानीसँगै बल्ने आगो?", "हिमालयको यो मन्दिरमा…", "यो साँचो हो!",
    "नेपालको हिमालयमा,", "३,७०० मिटरभन्दा माथि,", "एउटा यस्तो मन्दिर छ,", "जसको नाम नै हो —",
    "मुक्ति।", "यो हो मुक्तिनाथ।", "मुस्ताङ जिल्लामा,", "थोरोङ-ला भञ्ज्याङको फेदमा।",
    "हिन्दूहरूका लागि यो भगवान विष्णुको धाम हो —", "१०८ दिव्य देशमहरूमध्ये एक।",
    "र बौद्धहरूका लागि यो छुमिग ग्यात्सा हो —", "अर्थात् सय पानीका मुहानहरूको ठाउँ।",
    "मन्दिरको चारैतिर,", "१०८ गोमुख धाराबाट हिउँजस्तो चिसो पानी झर्छ।", "श्रद्धालुहरू हरेक धाराको मुनिबाट गुज्रन्छन्।",
    "नजिकै छ ज्वाला माई मन्दिर,", "जहाँ पानीको छेउमा प्राकृतिक ज्वाला शताब्दीयौँदेखि बलिरहेको छ।",
    "आगो, पानी र माटो —", "तीनै एउटै ठाउँमा।",
    "तल बग्ने काली गण्डकी नदीमा पाइन्छन् शालिग्राम —", "जसलाई स्वयं विष्णुको रूप मानिन्छ।",
    "भनिन्छ,", "यहाँ आउने हरेक यात्री", "मोक्षतर्फ एक पाइला अघि बढ्छ।", "मुक्तिनाथ —",
    "जहाँ यात्रा नै प्रार्थना हो।",
    "के तपाईं कहिल्यै मुक्तिनाथ जानुभएको छ?", "कमेन्टमा लेख्नुहोस् —", "जय मुक्तिनाथ!",
    "र यस्तै पवित्र धामका कथाहरूका लागि,", "च्यानललाई फलो गर्नुहोस्।",
]
assert len(EN) == len(NE) == len(render.CAPS), (len(EN), len(NE), len(render.CAPS))


def ts(x):
    ms = int(round(x * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


for code, texts in (('hi', [c[2] for c in render.CAPS]), ('en', EN), ('ne', NE)):
    with open(f'upload/Muktinath_Reel.{code}.srt', 'w', encoding='utf-8') as f:
        for i, ((s, e, _), txt) in enumerate(zip(render.CAPS, texts), 1):
            f.write(f'{i}\n{ts(s)} --> {ts(e)}\n{txt}\n\n')
print('ok', len(EN))

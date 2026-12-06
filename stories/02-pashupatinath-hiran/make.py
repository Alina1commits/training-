"""Build the main video and 4 Shorts for story 02, Pashupatinath and the deer (free and offline).

python3 make.py main            # full 16:9 video  -> out/main.mp4 (+ chapters in out/main.json)
python3 make.py short1          # 9:16 Short       -> out/short1.mp4
python3 make.py short1 --stills # quick contact sheet of every scene, no video
Voice: Kokoro hf_beta (female), chosen by the user for this story.
"""
import json
import os
import sys

os.environ.setdefault("VOICE", "hf_beta")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "..", "engine"))

import scenes as SC  # noqa: E402
from engine import FPS, Film, build_audio, finish, narrate  # noqa: E402

MAIN_LINES = [
    "नेपाल की राजधानी काठमांडू में, बागमती नदी के तट पर, महादेव को एक अनोखे नाम से पूजा जाता है... पशुपतिनाथ।",  # 0
    "पर क्या आप जानते हैं, इस नाम के पीछे, एक हिरण की कथा छिपी है?",
    "पिछली कथा में हमने सुना, कि लोक मान्यता के अनुसार, पशुपतिनाथ में महादेव का शीश पूजा जाता है।",
    "आज सुनिए, पशुपतिनाथ की अपनी कथा... जब महादेव स्वयं, एक हिरण बन गए।",
    "यह कथा मिलती है, नेपाल महात्म्य में, जिसे स्कंद पुराण का एक भाग माना जाता है।",
    "एक बार महादेव, कैलाश और काशी, दोनों को छोड़कर, एकांत की खोज में निकल पड़े।",  # 5
    "माता पार्वती भी, उनके साथ चलीं।",
    "चलते-चलते वे पहुँचे, हिमालय की गोद में, एक सुंदर घाटी में।",
    "वहाँ बागमती नदी के किनारे, एक घना वन था... श्लेष्मांतक वन।",
    "शाल और ताल के ऊँचे वृक्ष, पक्षियों का मधुर स्वर, और नदी का शांत जल।",
    "इस वन की सुंदरता देखकर, महादेव का मन वहीं रम गया।",  # 10
    "तब महादेव ने एक लीला रची।",
    "उन्होंने एक सुंदर हिरण का रूप धारण किया, और माता पार्वती बनीं, एक हिरणी।",
    "दोनों उस वन में, आनंद से विचरने लगे।",
    "किसी को पता नहीं था, कि ये साधारण हिरण नहीं, स्वयं शिव और शक्ति हैं।",
    "लोक मान्यता है, कि जहाँ वे विचरे, वह स्थान आज भी कहलाता है, मृगस्थली। यानी, हिरणों का स्थान।",  # 15
    "उधर कैलाश सूना पड़ गया।",
    "समय बीतता गया, पर महादेव नहीं लौटे।",
    "देवता चिंतित हो उठे। महादेव के बिना, सृष्टि का संतुलन कैसे चलेगा?",
    "तब ब्रह्मा, विष्णु और इंद्र, महादेव की खोज में निकल पड़े।",
    "वे खोजते-खोजते, उसी वन में आ पहुँचे।",  # 20
    "वहाँ हिरणों के बीच, एक हिरण सबसे अलग था। उसके चारों ओर, एक दिव्य तेज था।",
    "देवता समझ गए। यही हैं महादेव!",
    "उन्होंने प्रार्थना की, प्रभु, अपने रूप में लौट आइए, और कैलाश चलिए।",
    "पर हिरण ने, उनकी बात नहीं मानी।",
    "तब देवताओं ने, हिरण को पकड़ने का प्रयास किया।",  # 25
    "उन्होंने उसका सींग पकड़ लिया।",
    "पर हिरण ने, एक ऊँची छलाँग लगाई... और बागमती नदी के पार चला गया।",
    "और वह सींग, देवताओं के हाथ में ही, टूट गया।",
    "नेपाल महात्म्य के अनुसार, सींग के चार टुकड़े हुए। कुछ परंपराओं में, तीन टुकड़े बताए जाते हैं।",
    "तब महादेव, अपने दिव्य रूप में प्रकट हुए।",  # 30
    "उन्होंने कहा, मैं इस वन में, एक पशु के रूप में रहा हूँ।",
    "इसलिए यहाँ, मैं पशुपति के नाम से जाना जाऊँगा।",
    "पशुपति, यानी, सभी जीवों के स्वामी।",
    "महादेव ने देवताओं से कहा, कि सींग के इन टुकड़ों को, शिवलिंग के रूप में स्थापित करें।",
    "लोक मान्यता है, कि इन्हीं टुकड़ों से, काठमांडू घाटी में कई पवित्र शिवलिंग बने।",  # 35
    "गोकर्ण की परंपरा में कहा जाता है, कि सींग का एक भाग, बागमती तट पर, गोकर्णेश्वर में पूजा जाता है।",
    "और सबसे पवित्र स्थान बना, पशुपतिनाथ।",
    "पर कथा यहीं समाप्त नहीं होती।",
    "युग बीते, और वह शिवलिंग, धरती में दब गया। लोग उसे भूल गए।",
    "तब एक और लोक कथा जुड़ती है।",  # 40
    "कहते हैं, एक गाय, रोज़ एक टीले पर जाकर खड़ी होती, और उसके थनों से, अपने-आप दूध बहने लगता।",
    "कुछ कथाओं में, यह गाय स्वयं कामधेनु बताई जाती है।",
    "यह देखकर, एक ग्वाले को आश्चर्य हुआ। उसने उस जगह को खोदा।",
    "और धरती के भीतर से, प्रकट हुआ, एक तेजस्वी शिवलिंग।",
    "उसी स्थान पर, पशुपतिनाथ की पूजा फिर से आरंभ हुई।",  # 45
    "आज वहीं, बागमती के तट पर, भव्य पशुपतिनाथ मंदिर खड़ा है।",
    "इतिहास में, इस मंदिर का उल्लेख, लगभग पंद्रह सौ वर्ष से भी पहले से मिलता है।",
    "यह यूनेस्को की विश्व धरोहर, काठमांडू घाटी का भी एक भाग है।",
    "और लाखों भक्तों के लिए, पशुपतिनाथ, नेपाल के रक्षक देवता हैं।",
    "यह कथा हमें सिखाती है, कि महादेव हर जीव में बसते हैं।",  # 50
    "जो पशु-पक्षियों से, और हर प्राणी से प्रेम करता है, वह स्वयं पशुपति की पूजा करता है।",
    "हर हर महादेव!",
    "ऐसी ही और कथाओं के लिए, सनातन धर्म कथाएँ को सब्सक्राइब करें।",
]

# (builder, line indices, options, chapter title or None). Options: ("t", i) = start of line i in the scene,
# ("c", text) = when that text is spoken.
MAIN_PLAN = [
    (SC.pashupati, [0], dict(label="पशुपतिनाथ | काठमांडू"), "परिचय"),
    (SC.hook_deer, [1], dict(), None),
    (SC.split, [2], dict(labels=("केदारनाथ | शरीर", "पशुपतिनाथ | शीश"), labels_at=("c", "लोक मान्यता")), None),
    (SC.title_card, [3], dict(sub="जब महादेव बने हिरण", sub_at=("c", "जब महादेव")), None),
    (SC.scroll2, [4], dict(text="नेपाल महात्म्य", sub="स्कंद पुराण"), "कैलाश से विदा"),
    (SC.kailash, [5], dict(leave_at=("c", "एकांत")), None),
    (SC.walk_down, [6], dict(), None),
    (SC.map_journey, [7], dict(), "श्लेष्मांतक वन"),
    (SC.forest, [8], dict(label="श्लेष्मांतक वन", label_sub="श्लेष्मांतक", grazing=True), None),
    (SC.forest, [9], dict(n_birds=6), None),
    (SC.forest, [10], dict(couple=True), None),
    (SC.transform, [11, 12], dict(deer_at=("c", "हिरण का रूप"), doe_at=("c", "एक हिरणी")), "महादेव का हिरण रूप"),
    (SC.deer_play, [13], dict(), None),
    (SC.deer_play, [14], dict(herd=True), None),
    (SC.deer_play, [15], dict(herd=True, card_text="मृगस्थली = हिरणों का स्थान", card_sub="मृगस्थली", badge="लोक मान्यता"), None),
    (SC.kailash, [16, 17], dict(empty=True), "देवताओं की चिंता"),
    (SC.gods_gather, [18], dict(names=False, worry=True), None),
    (SC.gods_gather, [19], dict(walk_at=("c", "निकल")), None),
    (SC.gods_forest, [20], dict(arrive=0.2), "देवताओं की खोज"),
    (SC.gods_forest, [21, 22], dict(glow_at=("c", "दिव्य"), tri_at=("c", "यही"))),
    (SC.gods_forest, [23, 24], dict(glow_at=-10, bow_at=0.3, turn_at=("t", 1))),
    (SC.chase, [25, 26], dict(run_at=0.2, grab_at=("t", 1)), "टूटा सींग"),
    (SC.chase, [27, 28], dict(leap_at=("c", "छलाँग"), break_at=("t", 1))),
    (SC.horn_count, [29], dict(four_sub="चार टुकड़े", three_sub="कुछ परंपराओं")),
    (SC.shiva_divine, [30], dict(appear_at=0.5), "पशुपतिनाथ नाम का रहस्य"),
    (SC.shiva_divine, [31], dict(appear_at=-5, gods=True)),
    (SC.shiva_divine, [32], dict(appear_at=-5, word="पशुपति", word_sub="पशुपति")),
    (SC.animals, [33], dict(card_text="पशुपति = सभी जीवों के स्वामी", card_sub="सभी जीवों")),
    (SC.pieces_to_linga, [34], dict(at=("c", "शिवलिंग"))),
    (SC.map_valley, [35], dict(), "सींग के टुकड़े"),
    (SC.map_valley, [36, 37], dict(many_at=-5, gok_sub="गोकर्णेश्वर", pashu_sub="पशुपतिनाथ", badge=None)),
    (SC.scroll2, [38], dict(text="युग बीते", sub="एक और लोक कथा"), "कामधेनु और ग्वाला"),
    (SC.buried, [39], dict(sink_at=0.6)),
    (SC.cow_scene, [40, 41], dict(walk_at=0.3, milk_at=("c", "दूध"), label="लोक कथा")),
    (SC.cow_scene, [42], dict(milk_at=-5, kama_at=("c", "कामधेनु"))),
    (SC.cow_scene, [43], dict(milk_at=-5, herd_at=0.0, dig_at=("c", "उसने"))),
    (SC.cow_scene, [44], dict(herd_at=-20, dig_at=-6, reveal_at=("c", "प्रकट"))),
    (SC.linga_puja, [45], dict()),
    (SC.pashupati, [46], dict(label="पशुपतिनाथ मंदिर | बागमती तट"), "आज का पशुपतिनाथ"),
    (SC.scroll2, [47], dict(text="लगभग 400 ई.", sub="से उल्लेख")),
    (SC.pashupati, [48], dict(label="यूनेस्को विश्व धरोहर | काठमांडू घाटी")),
    (SC.linga_puja, [49], dict(devotees=True, label="नेपाल के रक्षक देवता", label_at=("c", "रक्षक"))),
    (SC.animals, [50, 51], dict(mood="dusk", shiva=False, card_text="महादेव हर जीव में", card_sub="हर जीव"), "कथा का संदेश"),
    (SC.moral_end, [52, 53], dict()),
]

SHORT1_LINES = [
    "क्या आप जानते हैं, एक बार महादेव स्वयं, एक हिरण बन गए थे?",
    "नेपाल महात्म्य के अनुसार, महादेव कैलाश छोड़कर, बागमती नदी के किनारे, एक सुंदर वन में आ पहुँचे।",
    "वन की सुंदरता देखकर, उनका मन वहीं रम गया।",
    "उन्होंने हिरण का रूप लिया, और माता पार्वती बनीं हिरणी।",
    "दोनों आनंद से वन में विचरने लगे, और कैलाश सूना पड़ गया।",
    "किसी को पता नहीं था, कि ये साधारण हिरण नहीं, स्वयं शिव और शक्ति हैं।",
    "लोक मान्यता है, कि वह स्थान आज भी कहलाता है, मृगस्थली।",
    "फिर देवता उन्हें खोजने आए... और आगे जो हुआ, उसी से मिला, पशुपतिनाथ का नाम।",
    "पूरी कथा देखें, हमारे चैनल पर।",
    "हर हर महादेव!",
]
SHORT1_PLAN = [
    (SC.hook_deer, [0], dict(hook="महादेव बने\nहिरण?"), None),
    (SC.map_journey, [1], dict(), None),
    (SC.forest, [2], dict(couple=True), None),
    (SC.transform, [3], dict(deer_at=0.3, doe_at=("c", "माता पार्वती")), None),
    (SC.deer_play, [4], dict(), None),
    (SC.deer_play, [5], dict(herd=True), None),
    (SC.deer_play, [6], dict(herd=True, card_text="मृगस्थली", card_sub="मृगस्थली", badge="लोक मान्यता"), None),
    (SC.gods_forest, [7], dict(arrive=0.2, glow_at=("c", "आगे जो")), None),
    (SC.end_card, [8, 9], dict(), None),
]

SHORT2_LINES = [
    "एक हिरण का सींग टूटा, और बन गए पवित्र शिवलिंग! कैसे?",
    "महादेव, हिरण के रूप में, नेपाल के एक वन में छिपे थे।",
    "ब्रह्मा, विष्णु और इंद्र ने उन्हें पहचान लिया, और उनका सींग पकड़ लिया।",
    "पर हिरण ने ऊँची छलाँग लगाई, और बागमती नदी के पार चला गया।",
    "सींग, देवताओं के हाथ में ही टूट गया।",
    "नेपाल महात्म्य के अनुसार, सींग के चार टुकड़े हुए।",
    "महादेव ने कहा, इन टुकड़ों को शिवलिंग के रूप में स्थापित करो।",
    "और यहीं महादेव कहलाए, पशुपति, यानी सभी जीवों के स्वामी।",
    "लोक मान्यता है, कि इन्हीं से बने, काठमांडू घाटी के पवित्र शिवलिंग।",
    "पूरी कथा देखें, हमारे चैनल पर।",
    "हर हर महादेव!",
]
SHORT2_PLAN = [
    (SC.horn_count, [0], dict(hook="टूटा सींग\nबना शिवलिंग?"), None),
    (SC.deer_play, [1], dict(herd=True), None),
    (SC.chase, [2], dict(run_at=0.2, grab_at=("c", "सींग")), None),
    (SC.chase, [3, 4], dict(leap_at=0.4, break_at=("t", 1)), None),
    (SC.horn_count, [5], dict(four_sub="चार टुकड़े"), None),
    (SC.pieces_to_linga, [6], dict(at=("c", "शिवलिंग")), None),
    (SC.shiva_divine, [7], dict(appear_at=0.3, word="पशुपति", word_sub="पशुपति"), None),
    (SC.map_valley, [8], dict(), None),
    (SC.end_card, [9, 10], dict(), None),
]

SHORT3_LINES = [
    "एक गाय रोज़ एक टीले पर दूध बहाती थी... और वहीं मिला, पशुपतिनाथ का शिवलिंग!",
    "लोक कथा है, कि महादेव के हिरण रूप के सींग से बना शिवलिंग, युगों बाद धरती में दब गया।",
    "लोग उसे भूल गए।",
    "पर महादेव की लीला, अभी बाकी थी।",
    "फिर एक गाय, रोज़ उसी जगह खड़ी होती, और अपने-आप दूध बहने लगता।",
    "कुछ कथाओं में, यह गाय कामधेनु थी।",
    "एक ग्वाले ने वह जगह खोदी, और धरती से प्रकट हुआ, एक तेजस्वी शिवलिंग।",
    "उसी स्थान पर, पशुपतिनाथ की पूजा फिर से आरंभ हुई।",
    "वहीं आज, पशुपतिनाथ मंदिर है, नेपाल के सबसे पवित्र शिव धामों में से एक।",
    "पूरी कथा देखें, हमारे चैनल पर।",
    "हर हर महादेव!",
]
SHORT3_PLAN = [
    (SC.cow_scene, [0], dict(milk_at=0.0, hook="गाय के दूध से\nमिला शिवलिंग?"), None),
    (SC.buried, [1, 2, 3], dict(sink_at=("c", "युगों")), None),
    (SC.cow_scene, [4], dict(walk_at=0.0, milk_at=("c", "दूध")), None),
    (SC.cow_scene, [5], dict(milk_at=-5, kama_at=("c", "कामधेनु")), None),
    (SC.cow_scene, [6], dict(herd_at=-10, dig_at=-1.2, reveal_at=("c", "प्रकट")), None),
    (SC.linga_puja, [7], dict(), None),
    (SC.pashupati, [8], dict(label="पशुपतिनाथ | काठमांडू"), None),
    (SC.end_card, [9, 10], dict(), None),
]

SHORT4_LINES = [
    "महादेव को नेपाल में पशुपतिनाथ क्यों कहते हैं?",
    "पशुपति, यानी, सभी जीवों के स्वामी।",
    "और इस नाम के पीछे है, एक हिरण की कथा।",
    "महादेव ने बागमती के वन में, हिरण का रूप धारण किया था, और माता पार्वती बनीं, एक हिरणी।",
    "ब्रह्मा, विष्णु और इंद्र, उन्हें खोजते हुए, उस वन में आ पहुँचे।",
    "जब देवता उन्हें लेने आए, तो महादेव ने कहा, मैं यहाँ एक पशु बनकर रहा हूँ, इसलिए यहाँ मैं, पशुपति कहलाऊँगा।",
    "यह कथा सिखाती है, कि महादेव हर जीव में बसते हैं।",
    "आप अपने घर के किस पशु-पक्षी से सबसे ज़्यादा प्रेम करते हैं? कमेंट में बताइए।",
    "पूरी कथा देखें, हमारे चैनल पर।",
    "हर हर महादेव!",
]
SHORT4_PLAN = [
    (SC.pashupati, [0], dict(label=None, hook="पशुपतिनाथ\nनाम क्यों?"), None),
    (SC.animals, [1], dict(card_text="पशुपति = सभी जीवों के स्वामी", card_sub="सभी"), None),
    (SC.hook_deer, [2], dict(), None),
    (SC.transform, [3], dict(deer_at=("c", "हिरण का रूप"), doe_at=("c", "और माता")), None),
    (SC.gods_forest, [4], dict(arrive=0.2, glow_at=("c", "उस वन")), None),
    (SC.shiva_divine, [5], dict(appear_at=("c", "तो महादेव"), gods=True, word="पशुपति", word_sub="पशुपति कहलाऊँगा"), None),
    (SC.animals, [6], dict(mood="dusk", shiva=False, card_text="महादेव हर जीव में", card_sub="हर जीव"), None),
    (SC.end_card, [7, 8, 9], dict(top="कमेंट में बताइए", top_sub="कमेंट"), None),
]

VIDEOS = {"main": dict(W=1920, H=1080, lines=MAIN_LINES, plan=MAIN_PLAN, caption_y=1000, caption_size=42)}
for _n, (_l, _p) in {"short1": (SHORT1_LINES, SHORT1_PLAN), "short2": (SHORT2_LINES, SHORT2_PLAN),
                     "short3": (SHORT3_LINES, SHORT3_PLAN), "short4": (SHORT4_LINES, SHORT4_PLAN)}.items():
    VIDEOS[_n] = dict(W=1080, H=1920, lines=_l, plan=_p, caption_y=1470, caption_size=60)


def resolve(v, S):
    if isinstance(v, tuple) and len(v) == 2 and v[0] in ("t", "c"):
        return SC.st(S, v[1]) if v[0] == "t" else SC.ctime(S, v[1], 0.0)
    return v


def assemble(name):
    cfg = VIDEOS[name]
    W, H = cfg["W"], cfg["H"]
    work = os.path.join(HERE, "work", name)
    os.makedirs(work, exist_ok=True)
    voice, segs = narrate(cfg["lines"], work)
    total = len(voice) / 44100
    plan = [p if len(p) == 4 else p + (None,) for p in cfg["plan"]]
    starts = [0.0] + [segs[p[1][0]]["start"] for p in plan[1:]]
    ends = starts[1:] + [total]
    scenes, sfx, chapters = [], [(0.15, "bell", 0.45)], []
    for k, (fn, idx, opts, chap) in enumerate(plan):
        s0, d = starts[k], ends[k] - starts[k]
        S = [dict(text=segs[i]["text"], start=segs[i]["start"] - s0, end=segs[i]["end"] - s0,
                  chunks=[(c[0], c[1] - s0, c[2] - s0) for c in segs[i]["chunks"]]) for i in idx]
        sc = fn(W, H, d, S, **{key: resolve(val, S) for key, val in opts.items()})
        if k == 0:
            sc.fade_in = 0
        if H > W and sc.caption_y is None and fn.__module__ == "scenes" and fn.__name__ not in ("title_card", "scroll2"):
            sc.caption_y = H * 0.86  # 9:16: keep the caption below animals and people standing on the ground
        scenes.append(sc)
        sfx += [(s0 + t, n, g) for t, n, g in sc.sfx]
        if k:
            sfx.append((s0 - 0.35, "whoosh", 0.3))
        if chap:
            chapters.append((s0, chap))
    caps = [c for s in segs for c in s["chunks"]]
    film = Film(W, H, scenes, captions=caps, caption_y=cfg["caption_y"], caption_size=cfg["caption_size"])
    return film, voice, sfx, chapters, work


def stills(name, frac=0.7):
    from PIL import Image
    film, *_ = assemble(name)
    W, H = film.W, film.H
    tw = 480 if W > H else 270
    th = int(tw * H / W)
    cols = 5 if W > H else 7
    rows = (len(film.scenes) + cols - 1) // cols
    sheet = Image.new("RGB", (tw * cols, th * rows))
    for k, s in enumerate(film.scenes):
        t = s.start + s.dur * frac
        im = Image.fromarray(film.frame(int(t * FPS))).resize((tw, th))
        sheet.paste(im, ((k % cols) * tw, (k // cols) * th))
    out = os.path.join(HERE, "work", f"{name}-stills.png")
    sheet.save(out)
    print(out, round(film.dur, 1), "s")


def fmt(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


SFX_SCALE = 0.05  # bells and effects kept very low so the narration is always clear


def main():
    name = sys.argv[1]
    if "--stills" in sys.argv:
        return stills(name)
    film, voice, sfx, chapters, work = assemble(name)
    audio, _ = build_audio(voice, sfx, work, sfx_scale=SFX_SCALE)
    out_dir = os.path.join(HERE, "out")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{name}.mp4")
    film.render(audio, out, work)
    finish(os.path.join(work, "segs.txt"), audio, out, film.W, film.H, work)  # watermark + loudnorm
    info = dict(duration=round(film.dur, 1), chapters=[(fmt(t), c) for t, c in chapters])
    with open(os.path.join(out_dir, f"{name}.json"), "w") as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    print("done", out, info)


if __name__ == "__main__":
    main()

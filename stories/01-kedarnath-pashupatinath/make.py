"""Build the main video and Shorts 2-4 for story 01 (free and offline).

python3 make.py main            # full 16:9 video  -> out/main.mp4 (+ thumbnail, chapters)
python3 make.py short2          # 9:16 Shorts      -> out/short2.mp4
python3 make.py short2 --stills # quick contact sheet of every scene, no video
"""
import json
import subprocess
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))

import scenes as SC  # noqa: E402
from engine import FPS, Film, build_audio, finish, narrate  # noqa: E402

MAIN_LINES = [
    "हिमालय की बर्फ़ीली चोटियों में एक मंदिर है, जहाँ शिवलिंग गोल नहीं, बल्कि एक बैल की पीठ के कूबड़ जैसा है।",  # 0
    "और वहाँ से सैकड़ों किलोमीटर दूर, नेपाल की राजधानी काठमांडू में, एक और मंदिर है... जिसके बारे में मान्यता है, कि वहाँ महादेव का शीश प्रकट हुआ था।",
    "केदारनाथ और पशुपतिनाथ।",
    "दो धाम, दो देश... पर कथा एक।",
    "आइए, सुनते हैं यह अद्भुत कथा।",
    "बात है द्वापर युग की।",  # 5
    "कुरुक्षेत्र का महायुद्ध समाप्त हो चुका था।",
    "पांडव विजयी थे, लेकिन उनके मन में शांति नहीं थी।",
    "इस युद्ध में उनके अपने भाई, गुरु और सगे-संबंधी मारे गए थे।",
    "यह पाप, उन्हें भीतर ही भीतर जला रहा था।",
    "तब उन्हें मार्ग दिखाया गया।",  # 10
    "कहा गया, कि इस पाप से मुक्ति केवल एक ही दे सकते हैं... देवों के देव, महादेव।",
    "पांडवों ने राज-पाट छोड़ा, और निकल पड़े भगवान शिव की खोज में।",
    "सबसे पहले वे पहुँचे शिव की नगरी, काशी।",
    "पर महादेव वहाँ नहीं मिले।",
    "कहते हैं, भगवान शिव पांडवों से रुष्ट थे।",  # 15
    "वे इतनी आसानी से उन्हें दर्शन नहीं देना चाहते थे।",
    "इसलिए वे काशी छोड़कर हिमालय की ओर चले गए, और एक स्थान पर छिप गए।",
    "वह स्थान आज कहलाता है, गुप्तकाशी।",
    "यानी, छिपी हुई काशी।",
    "पर पांडव भी हार मानने वाले नहीं थे।",  # 20
    "वे उनके पीछे-पीछे, हिमालय की ऊँची पहाड़ियों तक आ पहुँचे।",
    "तब महादेव ने एक लीला रची।",
    "उन्होंने एक बैल का रूप धारण किया, और पहाड़ों पर चर रहे पशुओं के एक झुंड में जा मिले।",
    "अब इतने सारे पशुओं में, महादेव को कैसे पहचाना जाए?",
    "तब बलशाली भीम को एक उपाय सूझा।",  # 25
    "उन्होंने अपना विशाल रूप बनाया, और दो पहाड़ियों पर अपने दोनों पैर फैलाकर खड़े हो गए।",
    "एक-एक करके सारे पशु, भीम के पैरों के नीचे से निकल गए।",
    "पर एक बैल... वहीं रुक गया।",
    "वह आगे नहीं बढ़ा।",
    "भीम समझ गए।",  # 30
    "यही हैं महादेव!",
    "भीम उस बैल की ओर झपटे।",
    "पर बैल धरती में समाने लगा।",
    "भीम ने पूरी शक्ति से उसे पकड़ लिया।",
    "उनके हाथ में आया, बैल की पीठ का कूबड़।",  # 35
    "बैल का बाकी शरीर धरती में समा गया, पर कूबड़, वहीं रह गया।",
    "पांडवों की यह अटूट भक्ति और दृढ़ संकल्प देखकर, भगवान शिव प्रसन्न हो गए।",
    "उन्होंने पांडवों को दर्शन दिए, और उन्हें पाप से मुक्त कर दिया।",
    "और जिस स्थान पर कूबड़ रह गया था, वही आज का केदारनाथ धाम है।",
    "इसीलिए केदारनाथ का शिवलिंग, बाकी शिवलिंगों जैसा गोल नहीं, बल्कि त्रिकोण आकार का है, ठीक बैल की पीठ के कूबड़ की तरह।",  # 40
    "यह बारह ज्योतिर्लिंगों में से एक है।",
    "पर कथा यहीं समाप्त नहीं होती।",
    "मान्यता है, कि महादेव के उस बैल रूप के अन्य अंग, हिमालय में अलग-अलग स्थानों पर प्रकट हुए।",
    "तुंगनाथ में, भुजाएँ।",
    "रुद्रनाथ में, मुख।",  # 45
    "मध्यमहेश्वर में, नाभि।",
    "और कल्पेश्वर में, जटाएँ।",
    "केदारनाथ सहित, ये पाँचों धाम, पंच केदार कहलाते हैं।",
    "और शीश?",
    "लोक मान्यता है, कि महादेव का शीश, हिमालय के पार, नेपाल में प्रकट हुआ।",  # 50
    "काठमांडू में, पवित्र बागमती नदी के तट पर, भगवान पशुपतिनाथ विराजमान हैं।",
    "पशुपति, यानी सभी जीवों के स्वामी।",
    "बहुत से भक्त मानते हैं, कि यहीं महादेव का शीश पूजा जाता है।",
    "कुछ मान्यताओं में, यह स्थान नेपाल के भक्तपुर क्षेत्र में भी बताया जाता है।",
    "वैसे, पशुपतिनाथ की अपनी भी एक प्राचीन और सुंदर कथा है... जब महादेव ने स्वयं, एक हिरण का रूप धारण किया था।",  # 55
    "वह कथा, हम आपको अगले वीडियो में सुनाएँगे।",
    "इसीलिए कहा जाता है, केदारनाथ में महादेव का शरीर है, और पशुपतिनाथ में उनका शीश।",
    "दोनों मिलकर, एक पूर्ण स्वरूप बनाते हैं।",
    "यही कारण है, कि बहुत से भक्त मानते हैं, केदारनाथ की यात्रा, पशुपतिनाथ के दर्शन के बिना अधूरी है।",
    "यह कथा हमें सिखाती है, कि सच्चा पश्चाताप और अटूट भक्ति हो, तो महादेव स्वयं मार्ग दिखाते हैं।",  # 60
    "वे कितना भी छिप जाएँ, सच्चे भक्त से दूर नहीं रह सकते।",
    "हर हर महादेव!",
    "ऐसी ही और कथाओं के लिए, सनातन धर्म कथाएँ को सब्सक्राइब करें।",
]

# (builder, line indices, options, chapter title or None). Options: ("t", i) = start of line i in the scene,
# ("c", text) = when that text is spoken.
MAIN_PLAN = [
    (SC.kedarnath, [0], dict(label="केदारनाथ धाम"), "परिचय"),
    (SC.pashupati, [1], dict(), None),
    (SC.split, [2, 3, 4], dict(title="केदारनाथ और पशुपतिनाथ", sub="दो धाम | दो देश | एक कथा", sub_at=("t", 1)), None),
    (SC.scroll, [5], dict(), "महाभारत युद्ध के बाद"),
    (SC.battlefield, [6, 7, 8, 9], dict(), None),
    (SC.mahadev_glow, [10, 11], dict(), "महादेव की खोज"),
    (SC.palace_leave, [12], dict(), None),
    (SC.kashi, [13, 14], dict(), "काशी से गुप्तकाशी"),
    (SC.map_kashi, [15, 16, 17, 18, 19], dict(), None),
    (SC.pandavas_climb, [20, 21], dict(), "महादेव का बैल रूप"),
    (SC.bull_join, [22, 23], dict(orb_at=0.3, become_at=("c", "बैल का रूप")), None),
    (SC.bhima, list(range(24, 32)), dict(grow_i=2, pass_i=3, bull_i=4, reveal_i=7), "भीम ने महादेव को कैसे पहचाना"),
    (SC.hump, list(range(32, 37)), dict(leap=("t", 0), sink=("t", 1), remain=("t", 4)), "केदारनाथ का रहस्य"),
    (SC.blessing, [37, 38], dict(appear_at=("t", 1)), None),
    (SC.kedarnath, [39], dict(label="केदारनाथ धाम", label_at=0.4), None),
    (SC.lingam, [40, 41], dict(tri_sub="त्रिकोण", badge_sub="बारह"), None),
    (SC.panch_map, list(range(42, 49)), dict(kedar_at=0.6, title_sub="पंच केदार"), "पंच केदार"),
    (SC.map_nepal, [49, 50], dict(), "पशुपतिनाथ और महादेव का शीश"),
    (SC.pashupati, [51, 52, 53, 54], dict(note_sub="भक्तपुर", note="कुछ मान्यताएँ: भक्तपुर, नेपाल"), None),
    (SC.deer_teaser, [55, 56], dict(next_sub="अगले वीडियो"), None),
    (SC.split, [57, 58, 59], dict(labels=("केदारनाथ | शरीर", "पशुपतिनाथ | शीश"), labels_at=("c", "शरीर"), link_at=("t", 1)), "दोनों धामों का रिश्ता"),
    (SC.moral_end, [60, 61, 62, 63], dict(), "कथा का संदेश"),
]

SHORT2_LINES = [
    "केदारनाथ का शिवलिंग गोल नहीं, बल्कि त्रिकोण आकार का क्यों है?",
    "इसके पीछे है एक अद्भुत कथा।",
    "महाभारत के बाद, पांडवों से बचने के लिए, भगवान शिव ने बैल का रूप लिया।",
    "भीम ने उन्हें पहचान लिया।",
    "और जैसे ही बैल धरती में समाने लगा, भीम ने उसकी पीठ का कूबड़ पकड़ लिया।",
    "बैल धरती में समा गया, पर कूबड़ वहीं रह गया।",
    "पांडवों की भक्ति से प्रसन्न होकर, महादेव ने उन्हें पाप से मुक्त किया।",
    "और वही कूबड़, आज केदारनाथ में पूजा जाता है।",
    "पूरी कथा देखें, हमारे चैनल पर।",
    "हर हर महादेव!",
]
SHORT2_PLAN = [
    (SC.lingam, [0, 1], dict(tri_sub="त्रिकोण", hook="केदारनाथ का शिवलिंग\nत्रिकोण क्यों?"), None),
    (SC.bull_join, [2], dict(orb_at=0.0, become_at=("c", "भगवान शिव")), None),
    (SC.hump, [3, 4, 5], dict(leap=("t", 0), sink=("c", "और जैसे ही"), remain=("t", 2)), None),
    (SC.blessing, [6], dict(appear_at=0.4), None),
    (SC.kedarnath, [7], dict(label="केदारनाथ धाम", label_at=0.3), None),
    (SC.end_card, [8, 9], dict(), None),
]

SHORT3_LINES = [
    "केदारनाथ में महादेव की पीठ है, तो उनका शीश कहाँ है?",
    "लोक मान्यता कहती है, नेपाल में!",
    "महाभारत के बाद, भगवान शिव ने बैल का रूप लिया, और धरती में समा गए।",
    "केदारनाथ में रह गया, उनकी पीठ का कूबड़।",
    "और मान्यता है, कि उनका शीश, हिमालय के पार, काठमांडू में प्रकट हुआ, जहाँ आज भगवान पशुपतिनाथ विराजमान हैं।",
    "इसीलिए बहुत से भक्त कहते हैं, केदारनाथ की यात्रा, पशुपतिनाथ के दर्शन के बिना अधूरी है।",
    "और पशुपतिनाथ की अपनी हिरण वाली कथा?",
    "वह जल्द ही, हमारे चैनल पर।",
    "हर हर महादेव!",
]
SHORT3_PLAN = [
    (SC.split, [0, 1], dict(hook="महादेव का शीश\nनेपाल में?"), None),
    (SC.hump, [2], dict(leap=0.0, sink=("c", "और धरती"), remain=None), None),
    (SC.kedarnath, [3], dict(label="केदारनाथ | कूबड़", label_at=0.3), None),
    (SC.map_nepal, [4], dict(), None),
    (SC.pashupati, [5], dict(label="पशुपतिनाथ | शीश"), None),
    (SC.deer_teaser, [6, 7], dict(next_sub="जल्द", next_text="पशुपतिनाथ और हिरण की कथा"), None),
    (SC.end_card, [8], dict(top=None), None),
]

SHORT4_LINES = [
    "हिमालय में हैं पाँच धाम, जहाँ महादेव के पाँच अंग पूजे जाते हैं।",
    "जानिए, पंच केदार।",
    "महाभारत के बाद, बैल रूप में धरती में समाए महादेव के अंग, अलग-अलग स्थानों पर प्रकट हुए।",
    "केदारनाथ में, पीठ का कूबड़।",
    "तुंगनाथ में, भुजाएँ।",
    "रुद्रनाथ में, मुख।",
    "मध्यमहेश्वर में, नाभि।",
    "और कल्पेश्वर में, जटाएँ।",
    "और लोक मान्यता है, कि शीश प्रकट हुआ, नेपाल के पशुपतिनाथ में।",
    "आप इनमें से किस धाम के दर्शन कर चुके हैं? कमेंट में बताइए।",
    "हर हर महादेव!",
]
SHORT4_PLAN = [
    (SC.kedarnath, [0, 1], dict(hook="पंच केदार\n5 अंग | 5 धाम"), None),
    (SC.hump, [2], dict(leap=0.0, sink=0.9, remain=None), None),
    (SC.panch_map, [3, 4, 5, 6, 7], dict(kedar_at=("t", 0)), None),
    (SC.pashupati, [8], dict(label="पशुपतिनाथ | शीश"), None),
    (SC.end_card, [9, 10], dict(top="कमेंट में बताइए", top_sub="कमेंट"), None),
]

VIDEOS = {
    "main": dict(W=1920, H=1080, lines=MAIN_LINES, plan=MAIN_PLAN, caption_y=1000, caption_size=42),
    "short2": dict(W=1080, H=1920, lines=SHORT2_LINES, plan=SHORT2_PLAN, caption_y=1470, caption_size=60),
    "short3": dict(W=1080, H=1920, lines=SHORT3_LINES, plan=SHORT3_PLAN, caption_y=1470, caption_size=60),
    "short4": dict(W=1080, H=1920, lines=SHORT4_LINES, plan=SHORT4_PLAN, caption_y=1470, caption_size=60),
}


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
    plan = cfg["plan"]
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
        scenes.append(sc)
        sfx += [(s0 + t, n, g) for t, n, g in sc.sfx]
        if k:
            sfx.append((s0 - 0.35, "whoosh", 0.3))
        if chap:
            chapters.append((s0, chap))
    caps = [c for s in segs for c in s["chunks"]]
    film = Film(W, H, scenes, captions=caps, caption_y=cfg["caption_y"], caption_size=cfg["caption_size"])
    return film, voice, sfx, chapters, work


def stills(name):
    from PIL import Image
    film, *_ = assemble(name)
    W, H = film.W, film.H
    tw = 480 if W > H else 270
    th = int(tw * H / W)
    cols = 4 if W > H else 6
    rows = (len(film.scenes) + cols - 1) // cols
    sheet = Image.new("RGB", (tw * cols, th * rows))
    for k, s in enumerate(film.scenes):
        t = s.start + s.dur * 0.7
        im = Image.fromarray(film.frame(int(t * FPS))).resize((tw, th))
        sheet.paste(im, ((k % cols) * tw, (k // cols) * th))
    out = os.path.join(HERE, "work", f"{name}-stills.png")
    sheet.save(out)
    print(out)


def fmt(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def thumbnail(film, out):
    from PIL import Image, ImageDraw
    import paper as P
    s = [sc for sc in film.scenes if getattr(sc, "items", None)][20] if len(film.scenes) > 20 else film.scenes[2]
    img = Image.fromarray(film.frame(int((s.start + s.dur * 0.8) * FPS))).resize((1280, 720)).convert("RGBA")
    shade = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    ImageDraw.Draw(shade).rectangle((0, 0, 1280, 250), fill=(20, 8, 8, 150))
    img.alpha_composite(shade)
    d = ImageDraw.Draw(img)
    f1, f2 = P.font("sans", 92), P.font("sans", 64)
    for text, f, y, col in (("केदारनाथ ↔ पशुपतिनाथ".replace("↔", "और"), f1, 20, (255, 214, 90)), ("शरीर यहाँ… शीश नेपाल में?", f2, 150, (255, 255, 255))):
        w = f.getlength(text)
        d.text(((1280 - w) / 2, y), text, font=f, fill=col, stroke_width=6, stroke_fill=(60, 10, 10))
    img.convert("RGB").save(out, quality=92)


SFX_SCALE = 0.05  # bells and effects kept very low so the narration is always clear


def audio_only(name):
    """Rebuild the sound (quiet effects) and add the watermark on the already rendered picture."""
    from engine import finish
    film, voice, sfx, chapters, work = assemble(name)
    audio, _ = build_audio(voice, sfx, work, sfx_scale=SFX_SCALE)
    out = os.path.join(HERE, "out", f"{name}.mp4")
    finish(os.path.join(work, "segs.txt"), audio, out, film.W, film.H, work)
    print("done", out)


def main():
    name = sys.argv[1]
    if "--audio-only" in sys.argv:
        return audio_only(name)
    if "--stills" in sys.argv:
        return stills(name)
    film, voice, sfx, chapters, work = assemble(name)
    audio, _ = build_audio(voice, sfx, work, sfx_scale=SFX_SCALE)
    out_dir = os.path.join(HERE, "out")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{name}.mp4")
    film.render(audio, out, work)
    if name == "main":
        import shutil
        shutil.copy(out, os.path.join(work, "main-raw.mp4"))  # no watermark, for the thumbnail version
    finish(os.path.join(work, "segs.txt"), audio, out, film.W, film.H, work)  # watermark + loudnorm
    info = dict(duration=round(film.dur, 1), chapters=[(fmt(t), c) for t, c in chapters])
    if name == "main":
        thumbnail(film, os.path.join(out_dir, "main-thumbnail.jpg"))
    with open(os.path.join(out_dir, f"{name}.json"), "w") as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    if name == "main" and "--with-thumbnail" in sys.argv:  # only when the user asks for it
        with_thumbnail(out_dir, work)
    print("done", out, info)


def with_thumbnail(out_dir, work):
    """main-with-thumbnail.mp4: the user's thumbnail for 0-7 s (fades out from 6.5 s), no watermark."""
    thumb = os.path.join(out_dir, "user-thumbnail-1080.png")
    if not os.path.exists(thumb):
        return
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(work, "main-raw.mp4"), "-loop", "1", "-t", "7", "-i", thumb,
                    "-i", os.path.join(out_dir, "main.mp4"), "-filter_complex",
                    "[1:v]format=rgba,fade=t=out:st=6.5:d=0.5:alpha=1[t];[0:v][t]overlay=0:0:eof_action=pass[v]",
                    "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy",
                    "-movflags", "+faststart", os.path.join(out_dir, "main-with-thumbnail.mp4")], check=True)


if __name__ == "__main__":
    main()

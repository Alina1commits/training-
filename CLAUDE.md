# Sacred-places reel series: standing rules

**Talk to the user in English (user's rule):** write all chat messages in plain English. Hindi only inside the reel itself and the copy-paste upload blocks; when quoting a Hindi line in chat, give the English meaning (or romanised Hindi) instead.

**Keep this file current (user's rule):** whenever the user gives feedback or a new preference, add or update the rule here (and in `.claude/skills/new-shorts/SKILL.md` if it affects how a reel is made) straight away, then commit and push.

This repo holds a YouTube/Instagram reel series about temples and sacred places, one folder per episode
(`muktinath-reel/`, `unakoti-reel/`, …). Follow these rules for every new episode unless the user says otherwise.

## Voice (the user only says "male" or "female")
- **From episode 8 on, the voice must be licensed for COMMERCIAL use** (the channel will be monetized). Use Kokoro-82M (Apache 2.0; ONNX build via `pip install kokoro-onnx`, model + voices from `huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX`, kept in `voices/kokoro/`, gitignored). **The user chose: male → `hm_omega`, female → `hf_beta`** (speed 1.2), via `voices/kokoro_tts.py` (`synth(text, wav, gender)`). Description credit: `Voice: Kokoro TTS (hm_omega / hf_beta), Apache 2.0`. Indic Parler-TTS (ai4bharat, Apache 2.0) is the alternative once its licence file is checked.
- Do NOT use for new reels: Piper pratham/priyamvada (CC BY-NC-SA), Meta MMS (NC), Coqui XTTS, edge-tts. The Piper notes below apply to the already-posted episodes 2–6 only; the user decided to leave those as they are.
- Hirapur (ep 7) is to be re-voiced with the chosen commercial voice before posting; Lepakshi is already posted, leave it.
- **female** → Piper `hi_IN-priyamvada-medium`, `--length-scale 0.85`
- **male** → Piper `hi_IN-pratham-medium`, `--length-scale 0.88`
- Use `--sentence-silence 0.15`. Keep the gaps between lines tight: about **0.15–0.4 s**, at most 0.6 s at a big story beat. The user finds long pauses laggy.
- Models are at `https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/<name>/medium/hi_IN-<name>-medium.onnx` (+ `.onnx.json`). Keep them in the episode's `build/models/` (gitignored).
- Licence: both voices are CC BY-NC-SA 4.0 (AI4Bharat dataset). Put this credit line in every description:
  `Voice: Piper TTS (<voice>), dataset AI4Bharat, CC BY-NC-SA 4.0`

## Everything free
- Do not use vidIQ, ManyMotions, Composio, Firecrawl or any paid or credit-based service.
- Picture, music and sound effects are made in code (`muktinath-reel/paper.py` and `render.py` toolkit).
- Research uses the built-in web search only.

## Variety (the user's standing rule: series, not template)
YouTube demonetizes mass-produced, template-looking channels. For every new episode choose these yourself, from the research,
so that **no two consecutive episodes share the same** hook type, story order, music/sound palette, ending question, or length:
- **Hook type**: shocking fact / question ("क्या आप जानते हैं…?") / mystery ("यहाँ हर 12 साल…") / challenge / myth-vs-fact, etc. Punchy first second: something moves from frame 0.
- **Story order**: legend first / place first / modern fact first / history first / ends on a twist.
- **Music & sound**: fit the place (bells, dhol, damru, conch, sea, wind, rain, crowd, birds…); not the same drone bed every time.
- **Ending question**: specific to the temple ("आप पैदल जाएँगे या केबल कार से?"), never the generic one twice in a row.
- **Length**: 35–55 s, chosen by how much story the temple has. Short stories → ~35 s.
- **Pacing**: something moves or changes every 2–3 s.
- **CTA**: about 4 s total (one line, e.g. "कमेंट में लिखिए जय …, और फ़ॉलो कीजिए!") with the like/share/follow buttons.
- Keep the brand constant: paper-cut style, captions, watermark, a short sign-off.
- Log each episode's choices in the table below and check the previous row before choosing.

| Ep | Temple | Hook type | Story order | Music / sound | Ending question | Length |
|---|---|---|---|---|---|---|
| 5 | Bijli Mahadev | shocking event (lightning breaks the Shivling) | event → place → legend → ritual | tanpura, damru, rain, thunder | "क्या आप बिजली महादेव गए हैं?" | 72 s |
| 6 | Manakamana | belief claim ("हर मनोकामना पूरी होती है") | place → legend → old trek → cable car | tanpura, madal, bells, cable-car hum | "क्या आप मनकामना गए हैं?" | 72 s |
| 6R | Manakamana (remake, female hf_beta) | contrast fact ("3 घंटे की चढ़ाई… अब 10 मिनट!") | modern fact → twist ("असली कहानी… 17वीं सदी") → legend → temple | pentatonic pluck tune, madal, wind, cable-car hum, gong | "आप पैदल जाएँगे या केबल कार से?" | 40 s |
| 7 | Chausath Yogini, Hirapur | shocking fact ("छत ही नहीं!") | place → history → architecture → legend → rediscovery | tanpura, dhol, crickets | "क्या आप हीरापुर गए हैं?" | 71 s |
| 7R | Chausath Yogini, Hirapur (remake, male hm_omega) | question ("क्या आपने कभी ऐसा मंदिर देखा है… जिसकी कोई छत ही नहीं?") | legend first (Raktabija → Durga → 64 yoginis) → place → history → architecture → size | shankh (conch), dhol builds, ghanta bells, crickets, bell hum | "64 में से आप किस योगिनी का नाम जानते हैं?" | 48 s |
| 5R | Bijli Mahadev (remake, female hf_beta) | name first ("बिजली महादेव!") + mystery ("मान्यता है, यहाँ लगभग हर 12 साल… बिजली") | event → ritual (butter) → "पर ऐसा क्यों?" → legend → place last | thunder, rain, damru rolls, storm sub-drone (no tanpura) | "आप इसे आस्था मानते हैं, या विज्ञान?" | 41 s |
| 4R | Tanot Mata (remake, male hm_omega) | name first + shocking fact ("1965… 3000 गोले… एक भी नहीं फटा!") | modern fact (war) → museum → place → twist (BSF priests) → history (Tanu Rao, Hinglaj) → 1971 | desert wind, nagara war drums, shell whistles + thuds, bugle calls, aarti bell (no tanpura) | "जवानों के साथ आरती करेंगे?" | 49 s |
| 8 | Gosaikunda (Nepal, female hf_beta; redone as HYBRID: 3D low-poly characters on paper-cut) | hook first ("क्या आप जानते हैं… एक झील, जिसे शिव ने त्रिशूल से बनाया?") → "ये है गोसाइँकुण्ड!"; was name first + question ("क्या आप जानते हैं… शिव ने त्रिशूल से बनाया?") | legend first (halahal → neel throat → trishul strike) → place → impact (10,000+ from Nepal + India) → twist (Kumbheshwar link) | Om drone, icy wind, water, bells, heartbeat, damru flourish, steam hiss, ice creaks, river flow | "क्या आप इतनी ऊँचाई चढ़कर, यहाँ डुबकी लगाएँगे?" | 52.9 s (2D redo; was 42.6 s) |
| 9 | Kedareshwar Cave (Harishchandragad, male hm_omega, FULL LOW-POLY 3D) | HOOK FIRST ("कलियुग का अंत?") → "ये है केदारेश्वर गुफा!" + mystery ("चार खंभे थे… तीन टूट चुके… चौथा टूटेगा तो कलियुग का अंत") | mystery → place (fort, 1,400 m) → climb → darshan (icy water) → legend (4 yugas) → history (11th c.) → twist (monsoon: impossible to reach) | cave drips with echo, bansuri in Bhairav, pakhawaj pulses, stone cracks + splashes, birds, chisel, rain + stream + thunder (no Om drone, no wind bed) | "चौथा खंभा कब तक खड़ा रहेगा?" | 53 s |
| 10 | Nidhivan, Vrindavan (female hf_beta, STYLIZED 2D CARTOON) | challenge question ("क्या आप यहाँ… एक रात रुक सकते हैं?") → "ये है निधिवन, वृंदावन!" | ritual first (gates close after aarti) → Rang Mahal bed + offerings → morning twist → legend (raas) → tulsi pairs become gopis → history (Swami Haridas, Banke Bihari) → twist (monkeys and birds leave) | ghungroo, manjira, dholak keherwa, harmonium pad, flute in Yaman, crickets, owl, leaves, gate bell + door thud (no tanpura, no pakhawaj) | "तो… क्या आप निधिवन में एक रात रुकेंगे?" | 44.2 s |
| 3R | Lepakshi (remake, male hm_omega, NEW STANDARD 2D cartoon + paper-cut) | visual hook ("ये कपड़ा… पत्थर के खंभे के नीचे से, आर-पार!") → "ये है लेपाक्षी का वीरभद्र मंदिर!" | ritual first (cloth under the pillar) → 70 pillars → luck → twist (British engineer shifts it) → history (brothers) → legend (Jatayu) → Naga → Nandi | veena pluck in Mohanam, mridangam, nadaswaram reed, temple bells, stone scrape, chisel, wing flaps (no tanpura) | "क्या आप भी, इस खंभे के नीचे से कपड़ा निकालेंगे?" | 50.9 s |

## Look: bright and glowing (user's rule, applies to EVERY reel; the user found the old look dull)
- **Two styles mixed (user's rule): LOW-POLY for every character** (deities, demons, people, animals: faceted triangles, flat-shaded, with crisp eyes/brows/mouth on top so expressions read), **PAPER-CUT for every background** (skies, mountains, temples, ground, props, with torn edges and drop shadows). Use `look/lowpoly.py` (`lowpoly(sprite)`) to facet any character sprite.
- **"NEW RULE" = this style (user, Dec 2026): when the user says "new rule" or "new style", it means 2D cartoon people/props + paper-cut backgrounds + bright vivid colours (`vivid=True`) + glow where needed.**
- **STANDARD STYLE (user's choice, Dec 2026, replaces all earlier style rules for NEW reels): 2D CARTOON CHARACTERS + PAPER-CUT BACKGROUNDS.** Every character and every prop that used to be 3D (deities, people, animals, trishul, bowls…) is a 2D cartoon drawing (`look/cartoon2d.py` Pen: bold dark outlines, flat colours with one soft shadow tone, big simple expressive eyes, simplified proportions); skies, mountains, lakes, temples and ground stay PAPER-CUT (`paper.py`: torn edges, drop shadows). **Colour: HIGH saturation but easy on the eyes** (rich saffron/gold/red/turquoise, no neon, no white glare: soft highlight roll-off; use `look.finish(..., vivid=True)`). **Glow and light where the scene needs it** (diyas, deity aura/rim light, divine moments, water sparkle, flashes), not everywhere. Gosaikunda was redone in this style first (delivered, 52.9 s).
- (older) **full LOW-POLY 3D model animation (user liked it on Kedareshwar Cave, Dec 2026):** characters AND backgrounds are low-poly 3D models (faceted, flat-shaded triangles, warm light, diya point lights, fog/depth, a 3D camera moving through every scene, 30 fps) made in code with the free `look/poly3d.py` (numpy + Pillow only). Expressive characters (e.g. Shiva) are 3D low-poly too, with crisp eyes/brows/mouth. All other rules (look, voice, variety, format, captions, CTA, title card, watermark) stay the same; captions, chips and the title card keep the paper-strip brand. This replaces the older "paper-cut backgrounds + low-poly characters" mix for new reels. Gosaikunda is being redone in this style.
- **Hybrid option (user's choice for Gosaikunda, Dec 2026): 3D low-poly CHARACTERS on PAPER-CUT backgrounds.** Shiva, pilgrims and props like the trishul are 3D low-poly models (`look/poly3d.py`, rendered as transparent sprites with a golden rim light), composited onto the paper-cut skies, mountains and lakes. Use this when the user asks for "low poly + paper cut".
- **Style options shown to the user (Dec 2026, Krishna test in `style-tests/krishna/`):** low-poly, smooth 3D, toon/cel with ink outlines, painted storybook, all free via `look/raster3d.py` (`shade(meshes, cam, style)`, true z-buffer, smooth normals) and `look/models3d.py` `krishna_mesh(hi=True)`. The user first picked toon 3D for Nidhivan, then **switched Nidhivan to the STYLIZED 2D CARTOON style** (female voice). Render cost: ~4 s a frame for smooth/toon at 1x (no supersampling), run 3–4 frames in parallel. **Plan (user, Dec 2026): make Nidhivan now in this toolkit; AFTER it, try Blender (free, on the user's Windows laptop via Remote Control, or in the cloud if install is allowed). Don't start Blender until the user says so.** **Blender status (Dec 2026):** Blender 4.0.2 installed in the cloud container (`apt-get install blender`, free; reinstall in a new container). Headless Cycles CPU works (set `scene.cycles.use_denoising = False`: this build has no denoiser, so use more samples); Eevee does NOT work here (no GPU/libEGL). Waiting for the user to OK a test scene.
- **Style option: STYLIZED 2D CARTOON (user's spec, Dec 2026; use when the user asks for it):** 2D cartoon characters with simplified human proportions built from simple shapes; minimal faces with large simple eyes and clear expressions; flat colours with subtle shading (one soft shadow tone + a light tone); bold, dark hand-drawn outlines (slightly uneven line weight); backgrounds are illustrated temple architecture with depth and perspective (layered planes, vanishing-point floors and pillars); lighting from soft glowing diya lights (warm radial glows + bloom). All other rules (look, palette, voice, variety, hook-first format, captions, CTA, title card, watermark) still apply. Drawn in code with Pillow (vector shapes + outline strokes), so it renders fast like the paper-cut reels.
- Vertical 1080×1920. **The first frame is bright and colourful, with the deity or temple glowing in the centre.**
- **Palette: saffron, gold, deep red and turquoise, high saturation.** No dull or muddy colours (no grey-brown shores, no grey-blue mountains: warm them up).
- **Soft glow (bloom)** around diyas, the deity's face, the shikhara and gold details.
- **Rim light behind the deity** so it stands out from the background (golden halo/aura around the silhouette).
- **Warm golden-hour light** in the main scenes, with **drifting light particles**: diya sparks, petals, incense smoke.
- **Key moments** (darshan reveal, legend's climax) get a **light flare or a burst of colour**.
- **Text large and high-contrast: white or gold with a dark outline.**
- **Not too bright (user's feedback on Gosaikunda):** keep the defaults in `look/look.py` (exposure 0.9, saturation 1.05, bloom 0.32, flares at 0.75): colourful but a little toned down, no white glare.
- Implementation: the shared `look/look.py` (bloom + saturation/warm grade, particles, flares, rim light); call it in every reel's `frame()` before the captions are drawn.

## Format of each reel
- 1080×1920, paper-cut stop-motion look (15 fps drawings on a 30 fps master), torn-paper wipes between scenes.
- **Hindi voice + Hindi captions burned into the video**, timed to the pauses in the speech, cream paper strip, centre y≈1390.
- Hook in the first 3 s, with big text on screen from frame 0.
- **Opening format for EVERY reel (user's rule, Dec 2026): HOOK FIRST, THEN THE INTRO.** The first spoken line is the hook (a short punchy question or shocking line, e.g. "कलियुग का अंत?"), shown big on screen from frame 0. The second line introduces the temple: "ये है <temple name>!" (e.g. "ये है केदारेश्वर गुफा!"), with the name shown big on screen. Then the story. This replaces the older "name first" rule.
- Ending (keep it to ~4 s, see Variety): a temple-specific question, then a comment prompt ("कमेंट में लिखिए — जय …"), then like, share and **follow** (episode 3 said "वीडियो अच्छा लगा तो लाइक कीजिए, शेयर कीजिए, और फ़ॉलो ज़रूर कीजिए!"), with like / share / follow buttons popping in on screen (from episode 3 on; Unakoti doesn't have it).
- **Thumbnail first frame:** the user supplies a thumbnail image per temple. Wait for it before building a reel. For the remaining remakes (Tanot, Unakoti, Lepakshi, Stambheshwar) the user has NO thumbnail: make a paper-cut title card (`<x>.py cover upload/cover_1080x1920.png`, copy to `upload/thumbnail_source.png`) and use it as the first frame. Put it at the start of the reel, held 0.5 s, with `thumbnails/first_frame.py REEL_DIR IMAGE <Name>_Reel_Hindi.mp4`. That script also shifts the .srt files by 0.5 s and does the two-pass loudnorm; run `make_subs.py` first. Keep the image as `upload/thumbnail_source.*`.
- **Watermark + copyright:** as the very last step, burn the channel watermark into the delivered mp4 with `thumbnails/watermark.py OUT.mp4 OUT.mp4` (top-left, semi-transparent; audio copied, so loudness is unchanged). Put the © notice (Hindi + English, see `hirapur-reel/upload/UPLOAD_KIT.md`) after the voice credit in the description, and a short © line in the Instagram caption.
- **Nepal temples (user's rule):** research how many people visit every year and how many come from India, and show it (voice + on-screen number) to show the temple's impact on Hindus across both countries. Use only sourced numbers (Nepali news, NTB, official), say "लगभग"/"हज़ारों" when sources differ, and list them in the kit.
- Present legends as legends ("मान्यता है…", "माना जाता है…"). Check dates and sizes against sources and list them in the upload kit.
- Deliverables in the episode folder: `<Name>_Reel_Hindi.mp4`, and in `upload/`: cover_1080x1920.png, hi + en .srt, and UPLOAD_KIT.md (titles mixing Hindi with English keywords, description, hashtags, tags, pinned comment, Instagram caption).
- **Facebook (user posts every reel to Facebook too, Dec 2026):** add each new reel to `facebook/FACEBOOK_KIT.md` (caption with 5–7 hashtags at the end incl. one Hindi hashtag + #Reels, voice credit, © line, and a first comment) and paste it in chat as copy blocks with the other upload text.
- When giving the user the upload text, also paste it in chat as separate copy blocks, one per field: YouTube title (one, ending in #shorts), YouTube description, Hashtags, Tags, Pinned comment, Instagram caption. The user finds that easiest to copy.
- Check before delivering: the file decodes in full, loudness is −14 LUFS with true peak −1.5 dBTP, and frames from every scene in the delivered file look right. Tell the user you cannot hear the audio.

## Remake of the posted reels (user's request)
Redo every posted reel except Budhanilkantha with the Kokoro voices and the Variety rules, one at a time; the user re-uploads them.
Done: Manakamana, Hirapur, Bijli, Tanot, Lepakshi (no user thumbnails: paper-cut title card used as first frame). Next: Unakoti, Stambheshwar (from scratch; made in another chat). Muktinath: the user said keep it, do not remake. Thumbnails needed from the user for all remaining.

## Episodes done
1. Muktinath (Nepal): vidIQ voice "Raju" (made before the free-only rule)
2. Unakoti (Tripura): Priyamvada at normal speed, older longer pauses
3. Lepakshi (Andhra Pradesh): male, Pratham 0.88, 56.6 s. Loudness: use two-pass loudnorm (one pass left true peak at -1.34); **remade (Dec 2026)** in the new standard style with Kokoro hm_omega, 50.9 s (`voice2.py`, `lp2_timeline.py`, `lp_chars2d.py`, `lepakshi2d.py`, `audio_mix2.py`, `make_subs2.py`), title-card first frame
4. Tanot Mata (Jaisalmer): male, Pratham 0.88, 68.5 s; **remade** with Kokoro hm_omega, 48.7 s, war-first, BSF twist, title-card first frame
5. Bijli Mahadev (Kullu): female, Priyamvada 0.85, 72.4 s; **remade** with Kokoro hf_beta, 40.8 s, mystery hook, title-card first frame
6. Manakamana (Gorkha, Nepal): first made with Pratham (72.4 s); **remade** with Kokoro hf_beta, 39.7 s, new structure + camera moves (`camera()` in manakamana.py: slow push/pull on every scene)
8. Gosaikunda (Rasuwa, Nepal): female hf_beta. **Redone again (Dec 2026) in the NEW STANDARD style: 2D cartoon Shiva/trishul/pilgrims (`gosaikunda-reel/gk_chars2d.py`) on paper-cut backgrounds, `vivid=True` colour, 52.9 s (user found 42.6 s too short): added 'Shiva cools the poison in the icy lake' and 'frozen ~6 months, source of the Trishuli river' scenes.** Before that: 42.6 s. **Redone (Dec 2026) in the hybrid style: 3D low-poly Shiva (`look/models3d.py`: `shiva_mesh()` moods, blinking, neel throat), 3D trishul and pilgrims as sprites on the paper-cut scenes, hook-first opening.** Earlier version: **New look: expressive Shiva character** (`shiva_img()` in gosaikunda.py: moods calm / drink / pain / fierce / smile, blinking, throat turning blue) on paper-cut backgrounds. Title-card first frame until the user sends a thumbnail.
9. Kedareshwar Cave (Harishchandragad, Maharashtra): male hm_omega, 53.0 s, hook-first opening, **first full low-poly 3D model reel** (`look/poly3d.py`: jittered primitives, flat shading, diya point lights, fog, near-plane clipping, `glow_behind()` rim light; 30 fps for smooth 3D camera). Title-card first frame until the user sends a thumbnail. Waiting for the user's verdict on the style.
7. Chausath Yogini, Hirapur (Odisha): male, re-voiced with Kokoro hm_omega (commercial-use), 71.2 s, thumbnail first frame + watermark; **remade** 48.1 s, legend-first, question hook, conch/dhol/bells, camera moves

10. Nidhivan (Vrindavan, UP): female hf_beta, 44.2 s, hook-first, **first STYLIZED 2D CARTOON reel** (`look/cartoon2d.py` Pen: outline → flat fill → soft shadow band; `nidhivan-reel/chars2d.py` Krishna / Radha / gopis / Haridas / Banke Bihari / monkey / bird; `sets2d.py` grove, gate, Rang Mahal in perspective; parallax layers, 15 fps poses; renders in ~5 min). A toon 3D version was started and dropped. Title-card first frame until the user sends a thumbnail.

**WORK QUEUE (user, Dec 2026), in order:** 1) Lepakshi remake: DONE (Dec 2026, 50.9 s). 2) Tanot Mata redo in the new standard style: 2D cartoon people (soldiers, goddess, priests) on paper-cut backgrounds, bright vivid colours (`vivid=True`); keep the Kokoro voice/script unless the user says otherwise. 3) Kamakhya (new episode). Any reel redone later also follows the new standard style.

**NEXT episode (user's pick, Dec 2026): Kamakhya, Assam** (after the Gosaikunda 2D redo). User's notes: there is no idol (the yoni-shaped stone is worshipped); the temple closes for 3 days a year (Ambubachi Mela) because the goddess is believed to menstruate (real ritual); the Brahmaputra turning red is belief/folklore, present it as मान्यता. Verify all with sources.

Ideas suggested to the user: Ramappa, Masroor, Bhojeshwar, Jatoli. Stambheshwar was made in another chat, so skip it.

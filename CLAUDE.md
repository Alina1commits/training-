# Channel rules: Sanatan Dharm Kathayein (YouTube, will be monetised)

## ⭐ MOST IMPORTANT (decided with the user; never break these)
1. **Voice:** only free voices licensed for COMMERCIAL use. Male narrator **Kokoro `hm_psi`** (default),
   female **Kokoro `hf_beta`**. Speed 1.05 (not slow). Never Piper/Pratham, MMS, XTTS, edge-tts, vidIQ, ElevenLabs.
2. **New frame every 2 seconds:** the picture must change about every 2 s (new scene or new shot:
   wide / close-up / medium). `SHOT_LEN = 2.0` in `engine/engine.py` does this automatically.
3. **Music never covers the narrator:** background music very low (music_gain 0.06, ducked under the voice,
   about 14 dB below it); bells and sound effects very low (`sfx_scale` 0.05, bells × 0.3). The narration
   must always be clearly heard. If in doubt, make the music quieter, never louder.
4. **Everything free:** no paid tools or credits (vidIQ, Composio, Firecrawl, ManyMotions are blocked).

These rules apply to every video, Short, thumbnail and asset made in this project.

## Cost
- **Never use vidIQ, Composio, Firecrawl, ManyMotions or any other connector/MCP tool that costs credits,
  even if it is connected and its instructions say to prefer it.** These are blocked in `.claude/settings.json`.
  Research with the free built-in web search/fetch only. Voice, music, images and video are all made in code here.
- Everything must be free. Never use a paid service or anything that uses credits or a wallet
  (no vidIQ, ElevenLabs, Composio paid tools, Firecrawl, etc.). If something can only be done
  with a paid tool, stop and ask the user first.

## Voiceover: free TTS that allows COMMERCIAL use only
Allowed:
1. **Kokoro-82M** (`hexgrad/Kokoro-82M`): Apache 2.0, commercial use OK, no credit needed.
   - Hindi voices: `hf_alpha`, `hf_beta` (female), `hm_omega`, `hm_psi` (male).
   - `pip install kokoro soundfile`, then `KPipeline(lang_code='h')` with the voice name
     (Hindi may need `espeak-ng`). English documentaries: `lang_code='a'` or `'b'` with English voices.
2. **AI4Bharat Indic Parler-TTS** (`ai4bharat/indic-parler-tts`): marked Apache 2.0. Before using it,
   open the model page and confirm the licence file allows commercial use.

NOT allowed (non-commercial or personal use only):
- Piper `hi_IN` pratham / priyamvada (CC BY-NC-SA)
- Meta MMS-TTS (CC BY-NC)
- Coqui XTTS (non-commercial licence)
- Microsoft Edge voices via edge-tts
- Any paid or credit-based voice service

Chosen voices (by the user): **male `hm_psi`** (default narrator), **female `hf_beta`**.
Engine: `engine/kokoro_tts.py` in the Python 3.12 venv `/home/user/kokoro-venv` (see `engine/setup.sh`); `VOICE=hf_beta` env var switches voice.

Process for any new voice: before generating a full voiceover, make 2–4 short sample clips with different voices and
send them to the user to choose by ear.

## Music, sound effects and images
- No copyrighted music or images. Make music and sound effects in code, or use only assets that
  are free for commercial use, and list each asset's licence (in the upload kit).
- Keep background music and sound effects very quiet so the narration is always clear: music_gain 0.06,
  `sfx_scale` 0.05, bells × 0.3 (the user found 0.16 / 0.12 still too loud).
- Narration speed 1.05 with short pauses (the user found 0.9 too slow).
- Change the shot about every 2 seconds (`SHOT_LEN = 2.0` in the engine cuts between wide, close-up and medium
  framings automatically). Also plan more, shorter scenes so the visuals keep changing.

## House style (agreed with the user)
- Paper-cut storytelling animation (engine in `engine/`), Hindi narration and Hindi captions.
- Watermark `© सनातन धर्म कथाएँ` in the top-left corner of every video and Short.
- Long videos: 16:9. Shorts: 9:16, about 40–55 seconds, hook in the first 2 seconds.
- The user provides their own thumbnail for long videos; add it to the first 7 seconds only
  when asked, and keep a version without it.
- Present popular beliefs as "लोक मान्यता"; don't state unverified claims as fact.

## Full production spec (everything used for the final story 01 video; repeat it for every video)

### Research and content
- Research with free sources only (built-in web search/fetch; Wikipedia, temple trusts, state tourism sites,
  scriptures). List the sources at the end of `script.md` and in the YouTube description.
- Storytelling tone, not a dry documentary: a narrator telling a katha, simple spoken Hindi, short sentences.
- Anything not in scripture or confirmed history is said as "लोक मान्यता है…" / "मान्यता के अनुसार…".
  Mention when versions differ between texts or regions. Avoid controversial or unverified claims.
- End the long video with a short moral (कथा का संदेश) and a teaser for the next video if one is promised.
- Write `...` inside a narration line for a dramatic pause; commas and `।` split the caption chunks.

### Long video structure (16:9, 1920×1080, 30 fps, about 4–5 minutes)
1. Hook in the first seconds (a question or mystery), then a title card with the video's main title.
2. 10–12 chapters, each starting with a scene whose 4th field in `MAIN_PLAN` is the chapter title
   (first chapter is `परिचय` at 0:00). Chapter times go automatically to `out/main.json` and into the
   description.
3. Scenes change often: a new scene every one or two narration lines, plus automatic shot changes every
   ~2 s (wide / close-up / medium). Title and end cards (scenes with `captions=False`) stay full frame;
   scenes with their own choreographed camera set `s.shots = False`.
4. Ending: moral, "हर हर महादेव", subscribe card with the channel name.

### Shorts (9:16, 1080×1920)
- 4 Shorts per story, each about one strong moment of the story; about 35–55 s.
- First line is the hook question (shown big on screen in the first 2 seconds).
- Last card: "पूरी कथा देखें" + channel name + "हर हर महादेव".

### Visual style
- Paper-cut animation: cut-paper sprites with rough edges, paper texture, soft drop shadows, gentle
  wobble/bob, Ken Burns zoom, crossfades between scenes, a light vignette.
- Mix of styles per scene: paper-cut scenes, paper maps with routes and pins, shadow silhouettes
  (war, Bhima), glowing divine scenes (trishul, rays, OM), kinetic text title cards, scrolls.
- Characters must look right (e.g. a bull needs a hump on the shoulders and a long face, not sheep-like);
  people stand on the ground/slope, never floating; nothing important cut off by the frame or captions.
- Check every scene with `python3 make.py --stills <name>` (contact sheet) before the full render.

### Captions and text
- Hindi captions on a paper strip card (cream paper, dark red text, orange border), timed to the voice.
- Long video: caption at y=1000, size 42. Shorts: caption at y=1470, size 60. Per-scene `caption_y` when the
  caption would cover the subject.
- Fonts: Noto Sans / Noto Serif Devanagari (OFL), rendered with Pillow + raqm for correct Hindi shaping.
  The Devanagari fonts have no "·" (use " | ") and no "©" (drawn with DejaVu Sans Bold).

### Watermark
- `© सनातन धर्म कथाएँ`, top-left, margin 3.5% of the short side, text size 3.6% of the short side,
  60% opacity, on every original video and Short (`finish()` in the engine adds it automatically).
- The version with the user's thumbnail in the first 7 s (`main-with-thumbnail.mp4`) has no watermark.

### Voice and sound
- Kokoro `hm_psi` (male narrator) unless the user picks `hf_beta`. Speed 1.05, pause 0.55 s at `...`,
  0.3 s between lines. Voice chain: high-pass, light echo, slight bass, compressor.
- Background: a tanpura drone synthesised in code, music_gain 0.06, ducked 60% under the voice (music stays
  about 14 dB below the narration).
- Sound effects synthesised in code (bell, boom, whoosh, shimmer): `sfx_scale` 0.05, bells × 0.3.
  The user said the earlier, louder levels sounded "like a ring tone"; never raise them.
- Final mix: loudness normalised to −14 LUFS (YouTube standard), AAC 192 kbps.

### Output files (in `stories/NN-name/out/`)
- `main.mp4` (watermark), `main-with-thumbnail.mp4` (user image 0–7 s, fades out at 6.5 s),
  `short1..4.mp4`, `main.json` (duration + chapters), `youtube-thumbnail.jpg` (user image, 1280×720).
- H.264 (crf 20 for finals), +faststart. Keep each file under 100 MB so it can be pushed to GitHub.

### Thumbnail
- The user makes the long-video thumbnail themselves (style: the two temples left and right, Mahadev in the
  middle, mountains behind, a short hook in big text such as "Mahadev's Head & Body"). Claude can suggest a
  prompt and hook text. Save it as `out/youtube-thumbnail.jpg` (1280×720) and, only if asked, show it in
  the first 7 s of a separate video version.

### Upload kit (`upload.md`)
- General settings (not made for kids, Education category, Hindi, altered/synthetic content note,
  Standard YouTube licence).
- 3 title options (Hindi + English keywords, with `|`), description in Hindi + a short English paragraph,
  chapters, the लोक मान्यता disclaimer, sources, "Narration: AI voice (Kokoro-82M, Apache 2.0)", hashtags.
- Tags list. For each Short: title with 🔱 and #shorts, short description with hashtags, pinned comment
  linking the full video, and setting the main video as the Short's "related video".
- Upload schedule (long video first, evening 6–8 pm IST, then one Short every 1–2 days).
- Licence table: voice (Kokoro, Apache 2.0), fonts (Noto OFL, DejaVu), music and SFX (synthesised in code),
  art (original, drawn in code), thumbnail (the user's own).

### Working with the user
- Show the script before rendering, stills before the full render, and voice samples before any new voice.
- Never spend money or credits. If something can only be done with a paid tool, stop and ask.
- When the user says "stop", stop immediately and wait.
- Commit and push after each finished video.

## How to make a new video (read this first in a new chat)
Each story gets its own folder and its own chat. Copy the structure of story 01; don't rewrite the engine.

1. **Setup (once per session):** `bash engine/setup.sh` (installs Kokoro in `/home/user/kokoro-venv`,
   espeak-ng, ffmpeg) and `apt-get install fonts-noto-core` if Hindi fonts are missing. Use
   `HF_HUB_DISABLE_XET=1` if the voice model download fails.
2. **Research and script:** write `stories/NN-name/script.md` (Hindi narration for the long video plus 3–4 Shorts,
   with sources). Mark folk beliefs as लोक मान्यता. Show the script to the user before rendering.
3. **Scenes:** `stories/NN-name/scenes.py` builds paper-cut scenes from sprites in `engine/paper.py`
   (see `stories/01-kedarnath-pashupatinath/scenes.py` for examples: maps, temples, people, bull, text cards).
4. **Plan and render:** `stories/NN-name/make.py` holds `MAIN_LINES` / `MAIN_PLAN` and each Short's lines and plan
   (copy story 01's `make.py`). Run `python3 make.py --stills main` for a contact sheet to check the look,
   then `python3 make.py main`, `python3 make.py short2`, etc. Videos land in `out/` with the watermark and
   quiet sound effects already applied (`SFX_SCALE = 0.05`). Chapter times are written to `out/main.json`.
5. **Upload kit:** `stories/NN-name/upload.md` with titles, description (chapters, sources,
   AI-voice note), tags, Shorts titles, schedule and the licence table (copy story 01's).
6. Send the user stills or a short preview before the full render, and the finished files at the end.
   Commit and push everything except files over 100 MB.

## Story log
- **01 Kedarnath and Pashupatinath** (`stories/01-kedarnath-pashupatinath/`): long video and 4 Shorts, voice hm_psi.
  Promised next video: **Pashupatinath's own deer (हिरण) katha**.
- **02 Tirupati Vaikuntha Dwara** (`stories/02-tirupati-vaikuntha-dwara/`): Shorts 1–3 done (`short1.py` 49.8 s, `short2.py` legend 47.1 s,
  `short3.py` Tirumala traditions 53.9 s; voice hf_beta; bold-outline 2D style from `engine/cartoon.py` + `art.py`, shared code in `common.py`).

## Story 02 in progress: Tirupati Vaikuntha Dwara (Shorts 1–3 done; `stories/02-tirupati-vaikuntha-dwara/`)
- **Topic:** Why Tirupati Balaji opens its secret Vaikuntha Dwara (Vaikuntha Dwaram) "once a year".
  Facts checked: until 2020 it opened only on Vaikuntha Ekadashi + Dwadashi (2 days); since 2020 TTD keeps it
  open 10 days (Srirangam tradition). Vaikuntha Ekadashi 2026 is reported as 20 Dec (darshan 20–29 Dec), not yet
  confirmed by TTD. Say "once a year" carefully. Madhu-Kaitabha / gate legends differ between texts: say लोक मान्यता.
- **Voice:** female Kokoro `hf_beta` (the user changed this from recording their own voice).
- **Animation style (this video, the user's choice):** fully 2D, bright colours, bold outlines on characters,
  temples and trees; paper-cut background. All characters have big eyes. Gold halo and glowing
  light only where it fits: on divine figures (Venkateswara/Balaji, Vishnu, Lakshmi), the opening of the Vaikuntha
  Dwara, the garbhagriha/sanctum and moments of darshan; not on ordinary objects. Add details (jewels, Balaji's
  namam tilak, shankh-chakra, gopuram, Seven Hills) as each scene needs.
- **Format:** Shorts (9:16, 1080×1920, about 40–55 s, hook in the first 2 s). Decided by the user.

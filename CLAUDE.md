# Channel rules: Sanatan Dharm Kathayein (YouTube, will be monetised)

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
- Change the shot every 2–3 seconds (`SHOT_LEN = 2.6` in the engine cuts between wide, close-up and medium
  framings automatically). Also plan more, shorter scenes so the visuals keep changing.

## House style (agreed with the user)
- Paper-cut storytelling animation (engine in `engine/`), Hindi narration and Hindi captions.
- Watermark `© सनातन धर्म कथाएँ` in the top-left corner of every video and Short.
- Long videos: 16:9. Shorts: 9:16, about 40–55 seconds, hook in the first 2 seconds.
- The user provides their own thumbnail for long videos; add it to the first 7 seconds only
  when asked, and keep a version without it.
- Present popular beliefs as "लोक मान्यता"; don't state unverified claims as fact.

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

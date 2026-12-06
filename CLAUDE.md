# Channel rules: Sanatan Dharm Kathayein (YouTube, will be monetised)

These rules apply to every video, Short, thumbnail and asset made in this project.

## Cost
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
- Keep bells and sound effects very quiet (`sfx_scale` about 0.12) so the narration is always clear.

## House style (agreed with the user)
- Paper-cut storytelling animation (engine in `engine/`), Hindi narration and Hindi captions.
- Watermark `© सनातन धर्म कथाएँ` in the top-left corner of every video and Short.
- Long videos: 16:9. Shorts: 9:16, about 40–55 seconds, hook in the first 2 seconds.
- The user provides their own thumbnail for long videos; add it to the first 7 seconds only
  when asked, and keep a version without it.
- Present popular beliefs as "लोक मान्यता"; don't state unverified claims as fact.

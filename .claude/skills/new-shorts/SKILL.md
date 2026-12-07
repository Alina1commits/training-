---
name: new-shorts
description: Make a new temple Short for the "Dharma Darpan Kathayein" channel end to end — research, Hindi script, paper-cut animation, free commercial-use voice, music, captions, thumbnail first frame, watermark, checks and the upload kit. Use when the user says /new-shorts, "make new short", "new reel", or names a temple to make next.
---

# /new-shorts — make the next temple Short

The user gives a temple (and "male" or "female"). Everything else you decide yourself, following `CLAUDE.md`
(the series rules — read it first, every time) and the steps below. Work in a new folder `<temple>-reel/`,
copying the structure of the latest episode (currently `hirapur-reel/`: `voice.py`, `<x>_timeline.py`,
`<x>.py` scenes, `audio_mix.py`, `make_subs.py`, `upload/`, `README.md`).

## 0. Ask only what you must
- Voice: if the user did not say male/female, ask. male → Kokoro `hm_omega`, female → Kokoro `hf_beta`
  (`voices/kokoro_tts.py`, free, Apache 2.0, safe for monetization). Never Piper / MMS / XTTS / edge-tts / paid tools.
- Thumbnail: the user supplies a thumbnail image for every temple. If they have not sent it, ask for it and
  **do not render the final reel until it arrives** (research, script and voice can go ahead).

## 1. Research (built-in web search only; no Firecrawl, vidIQ, Composio or other paid tools)
- Location, dates, sizes, builder, legends, rituals, one surprising modern fact.
- Cross-check numbers against 2+ sources; note disagreements. Present legends as legends ("मान्यता है…", "कथा है…").
- Keep the source URLs for the upload kit.

## 2. Choose the variety (see CLAUDE.md "Variety" table)
- Read the last row of the episode log. Pick a **different** hook type, story order, music/sound palette,
  ending question and length than the previous episode.
- Length 35–55 s, chosen by how much story the temple has. Something changes on screen every 2–3 s.
- CTA about 4 s: one temple-specific question + "कमेंट में लिखिए जय …, और फ़ॉलो कीजिए!" with like/share/follow buttons.

## 3. Script and voice
- Use `kokoro_tts.synth_line(text, wav, gender, mood)` for every line and give each line the right emotion (question / surprise / excite / mystery / fear / devotion / neutral; auto from ? ! … if not set). The user wants every sentence to carry its emotion, and question lines must rise at the end; never cut the ending.
- Hindi lines in `voice.py`, generated with `kokoro_tts.synth(text, wav, gender)`. Numbers spoken as words;
  captions show digits via `CAP_FIX` in the timeline.
- Tight gaps between lines (0.15–0.4 s, max 0.6 s at a big beat). Check the total length against the target.

## 4. Picture
- **Follow the "Look: bright and glowing" rules in CLAUDE.md on every reel:** bright, colourful first frame with the
  deity/temple glowing in the centre; saffron / gold / deep red / turquoise, high saturation, nothing dull or muddy;
  bloom around diyas, the deity's face, the shikhara and gold; rim light behind the deity; warm golden-hour light with
  drifting sparks, petals and incense smoke; a flare or burst of colour at the key moments (darshan reveal, legend
  climax); big white or gold text with a dark outline. Use `look/look.py` (keep its default softer brightness: the user said full brightness is too much; see "Not too bright" in CLAUDE.md) in `frame()` before the captions.
- **Two styles:** characters are LOW-POLY (`look/lowpoly.py`, faceted and flat-shaded, crisp facial features on top),
  backgrounds are PAPER-CUT (the `paper.py` toolkit). Characters are expressive (blink, show emotion), like `shiva_img()`
  in `gosaikunda-reel/gosaikunda.py`.
- 1080×1920 paper-cut stop-motion (15 fps drawings on a 30 fps master), torn-paper wipes, using the toolkit
  (`muktinath-reel/paper.py`, `render.py`, and helpers from `unakoti-reel`, `lepakshi-reel`, `hirapur-reel`).
- Draw new pieces for this temple's real look and story; do not reuse the last episode's scene list.
- Big hook text from frame 0, captions on the cream strip at y≈1390, keep the top-left corner clear for the watermark.
- Render stills of every scene and look at them before the full render; fix overlaps (chips vs captions, titles).

## 5. Sound
- `audio_mix.py`: music and effects made in code that fit the place, ducked under the voice. No outside music.

## 6. Finish (in this order)
1. Full render → `build/picture.mp4`; mix → `build/mix_raw.wav`; `python3 make_subs.py` (EN list must match caption count).
2. `python3 ../thumbnails/first_frame.py . upload/thumbnail_source.<ext> <Name>_Reel_Hindi.mp4`
   (0.5 s thumbnail first frame, two-pass loudnorm, shifts the .srt files).
3. `python3 ../thumbnails/watermark.py <Name>_Reel_Hindi.mp4 <Name>_Reel_Hindi.mp4`.
4. Check: full decode, −14 LUFS and true peak ≤ −1.5 dBTP, and a contact sheet of frames from every scene of the
   delivered file. Say that you cannot hear the audio.
5. `upload/`: cover_1080x1920.png, thumbnail, hi + en .srt, `UPLOAD_KIT.md` (title mixing Hindi + English keywords
   ending in #shorts, description with hashtags at the end + voice credit `Voice: Kokoro TTS (<voice>), Apache 2.0`
   + the © notice, tags, pinned comment teasing the next video, Instagram caption with a short © line, sources).
6. Add the episode to CLAUDE.md (Episodes done + Variety log row). Commit and push to the session's branch.
7. Send the mp4, thumbnail and .srt files, then paste the upload text in chat as **separate copy blocks**:
   YouTube title, YouTube description, Hashtags, Tags, Pinned comment, Instagram caption.
   Remind: Travel & Events, "not made for kids", pick the first frame as thumbnail, set the Related video.


## Keep the rules current
Keep CLAUDE.md current: any feedback the user gives during a reel becomes a rule in CLAUDE.md (and here if it changes the steps), committed and pushed right away.


## Standard style (user's choice, Dec 2026)
Build every new reel as full low-poly 3D model animation with `look/poly3d.py` (see kedareshwar-reel/kedareshwar.py for the pattern: sets, characters, `Camera`, `render`, `glow_behind`, then `look.finish` and captions). 30 fps, a moving 3D camera in every scene.


## Opening format (user's rule)
HOOK FIRST, THEN THE INTRO: line 1 = the hook (spoken + big text from frame 0), line 2 = "ये है <temple name>!" (name big on screen), then the story. Never start with the bare name.


## Style options (user's choices, Dec 2026)
- Full low-poly 3D (`look/poly3d.py`), hybrid 3D characters on paper-cut, toon/smooth 3D (`look/raster3d.py`, ~4 s a frame), and **stylized 2D cartoon** (`look/cartoon2d.py`; pattern in `nidhivan-reel/nidhivan2d.py`, `chars2d.py`, `sets2d.py`). The user liked 2D cartoon best for Nidhivan; ask which style if the user has not said.


## Standard style (user's choice, Dec 2026, latest: overrides the low-poly 3D section above)
2D CARTOON characters and props (`look/cartoon2d.py`) on PAPER-CUT backgrounds (`paper.py`). High saturation that is still easy on the eyes (`look.finish(..., vivid=True)`), glow and light only where the scene needs it. Pattern: `gosaikunda-reel/gk_chars2d.py`.

## User's own narration (when the user records the voice)
Clean it to a professional studio sound: high-pass ~80 Hz, gentle denoise, de-ess, smooth compression, warmth + air EQ,
even loudness per line. Remove every breath in the pauses and before word onsets; duck breaths inside a line.
Split on pauses, keep the last take of repeated lines, tighten gaps to 0.2–0.4 s, then time captions and scenes to it.
Offer 2–3 tone versions to pick from. No TTS credit in the description.

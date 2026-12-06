# Sacred-places reel series: standing rules

This repo holds a YouTube/Instagram reel series about temples and sacred places, one folder per episode
(`muktinath-reel/`, `unakoti-reel/`, …). Follow these rules for every new episode unless the user says otherwise.

## Voice (the user only says "male" or "female")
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

## Format of each reel
- 1080×1920, paper-cut stop-motion look (15 fps drawings on a 30 fps master), torn-paper wipes between scenes.
- **Hindi voice + Hindi captions burned into the video**, timed to the pauses in the speech, cream paper strip, centre y≈1390.
- Hook in the first 3 s, with big text on screen from frame 0.
- Ending: a question to the viewer, then a comment prompt ("कमेंट में लिखिए — जय …"), then like, share and **follow** (episode 3 said "वीडियो अच्छा लगा तो लाइक कीजिए, शेयर कीजिए, और फ़ॉलो ज़रूर कीजिए!"), with like / share / follow buttons popping in on screen (from episode 3 on; Unakoti doesn't have it).
- **Thumbnail first frame:** the user supplies a thumbnail image per temple. Wait for it before building a reel. Put it at the start of the reel, held 0.5 s, with `thumbnails/first_frame.py REEL_DIR IMAGE <Name>_Reel_Hindi.mp4`. That script also shifts the .srt files by 0.5 s and does the two-pass loudnorm; run `make_subs.py` first. Keep the image as `upload/thumbnail_source.*`.
- **Watermark + copyright:** as the very last step, burn the channel watermark into the delivered mp4 with `thumbnails/watermark.py OUT.mp4 OUT.mp4` (top-left, semi-transparent; audio copied, so loudness is unchanged). Put the © notice (Hindi + English, see `hirapur-reel/upload/UPLOAD_KIT.md`) after the voice credit in the description, and a short © line in the Instagram caption.
- Aim for 60–75 s.
- Present legends as legends ("मान्यता है…", "माना जाता है…"). Check dates and sizes against sources and list them in the upload kit.
- Deliverables in the episode folder: `<Name>_Reel_Hindi.mp4`, and in `upload/`: cover_1080x1920.png, hi + en .srt, and UPLOAD_KIT.md (titles mixing Hindi with English keywords, description, hashtags, tags, pinned comment, Instagram caption).
- When giving the user the upload text, also paste it in chat as separate copy blocks, one per field: YouTube title (one, ending in #shorts), YouTube description, Hashtags, Tags, Pinned comment, Instagram caption. The user finds that easiest to copy.
- Check before delivering: the file decodes in full, loudness is −14 LUFS with true peak −1.5 dBTP, and frames from every scene in the delivered file look right. Tell the user you cannot hear the audio.

## Episodes done
1. Muktinath (Nepal): vidIQ voice "Raju" (made before the free-only rule)
2. Unakoti (Tripura): Priyamvada at normal speed, older longer pauses
3. Lepakshi (Andhra Pradesh): male, Pratham 0.88, 56.6 s. Loudness: use two-pass loudnorm (one pass left true peak at -1.34)
4. Tanot Mata (Jaisalmer): male, Pratham 0.88, 68.5 s
5. Bijli Mahadev (Kullu): female, Priyamvada 0.85, 72.4 s
6. Manakamana (Gorkha, Nepal): male, Pratham 0.88, 71.9 s (legend, old 3-hour trek, 1998 cable car); user thumbnail added as first frame (72.4 s)
7. Chausath Yogini, Hirapur (Odisha): male, Pratham 0.88, 67.5 s with the user's thumbnail as first frame

Ideas suggested to the user: Ramappa, Masroor, Bhojeshwar, Jatoli. Stambheshwar was made in another chat, so skip it.

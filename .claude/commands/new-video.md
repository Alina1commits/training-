---
description: Make the next Sanatan Dharm Kathayein video (topic, what to make, voice)
argument-hint: <topic>, [long video + 4 shorts], [voice hm_psi | hf_beta]
---
Read CLAUDE.md and follow every rule in it (free tools only, Kokoro voice, watermark, quiet sound effects,
लोक मान्यता, paper-cut style, licences in the upload kit).

Make the next video for the channel: **$ARGUMENTS**

Defaults if not said above: long video (16:9) + 4 Shorts (9:16), voice hm_psi.

Steps:
1. Run `bash engine/setup.sh` if Kokoro is not installed yet.
2. Research the story from reliable sources and write `stories/NN-<name>/script.md` (next free number NN).
   Show me the script and wait for my OK before rendering.
3. Build scenes and `make.py` by copying the structure of `stories/01-kedarnath-pashupatinath/`.
4. Send me stills (`--stills`) to check the look, then render everything.
5. Write `upload.md` (titles, description with chapters and sources, tags, Shorts titles, schedule, licence table).
6. Send me the finished videos, add the story to the Story log in CLAUDE.md, then commit and push.

# बिजली महादेव: paper-cut reel (episode 5)

A 72.4 s vertical reel (1080×1920) about Bijli Mahadev, Kullu, where lightning is said to break the Shivling. Female Hindi voice, Hindi captions burned in, same paper-cut style as `../muktinath-reel`. **Everything is free.** The voice is Piper `hi_IN-priyamvada-medium` at `--length-scale 0.85` (open source, runs locally); picture, music and sound effects are made in code.

| File | What it is |
|---|---|
| `BijliMahadev_Reel_Hindi.mp4` | The finished reel |
| `upload/` | Cover, Hindi and English subtitles, upload kit (titles, description, tags, pinned comment) |
| `voice.py` | The Hindi script. Generates one wav per line with Piper. |
| `bj_timeline.py` | Places the lines in time, splits captions at the speech pauses, sets scene bounds |
| `bijli.py` | The scenes (reuses `../muktinath-reel` and `../unakoti-reel` and `../lepakshi-reel` helpers) |
| `audio_mix.py` | Tanpura, damru, rain, thunder timed to each bolt, serpent hiss, stone cracks, bells, button pops; ducked under the voice |

## Rebuild
```
pip install piper-tts numpy pillow
# voice model → build/models/hi_IN-priyamvada-medium.onnx (+ .onnx.json)
#   from https://huggingface.co/rhasspy/piper-voices/tree/main/hi/hi_IN/priyamvada/medium
python3 voice.py
python3 bijli.py frames build/picture.mp4
python3 audio_mix.py build/mix_raw.wav
ffmpeg -i build/picture.mp4 -i build/mix_raw.wav -map 0:v -map 1:a -c:v copy \
  -af loudnorm (two-pass, see CLAUDE.md) -c:a aac -b:a 192k -shortest BijliMahadev_Reel_Hindi.mp4
python3 make_subs.py && python3 bijli.py cover upload/cover_1080x1920.png
```
To change a line, edit it in `voice.py` and rerun everything; the captions and scene timing follow automatically.

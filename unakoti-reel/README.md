# उनाकोटी: paper-cut reel (episode 2)

An 87.6 s vertical reel (1080×1920) about Unakoti, Tripura. Hindi voice, Hindi captions burned in, same paper-cut style as `../muktinath-reel`. **Everything is free.** The voice is Piper `hi_IN-priyamvada-medium` (open source, runs locally); picture, music and sound effects are made in code.

| File | What it is |
|---|---|
| `Unakoti_Reel_Hindi.mp4` | The finished reel |
| `upload/` | Cover, Hindi and English subtitles, upload kit (titles, description, tags, pinned comment) |
| `voice.py` | The Hindi script. Generates one wav per line with Piper. |
| `timeline.py` | Places the lines in time, splits captions at the speech pauses, sets scene bounds |
| `unakoti.py` | The scenes (reuses `../muktinath-reel/paper.py` and `render.py`) |
| `audio_mix.py` | Tanpura, drum, crickets, birds, thunder, chisel; ducked under the voice |

## Rebuild
```
pip install piper-tts numpy pillow
# voice model → build/models/hi_IN-priyamvada-medium.onnx (+ .onnx.json)
#   from https://huggingface.co/rhasspy/piper-voices/tree/main/hi/hi_IN/priyamvada/medium
python3 voice.py
python3 unakoti.py frames build/picture.mp4
python3 audio_mix.py build/mix_raw.wav
ffmpeg -i build/picture.mp4 -i build/mix_raw.wav -map 0:v -map 1:a -c:v copy \
  -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -shortest Unakoti_Reel_Hindi.mp4
python3 make_subs.py && python3 unakoti.py cover upload/cover_1080x1920.png
```
To change a line, edit it in `voice.py` and rerun everything; the captions and scene timing follow automatically.

# चौंसठ योगिनी, हीरापुर: paper-cut reel (episode 7)

A 67.5 s vertical reel (1080×1920) about the Chausath Yogini Temple, Hirapur (Odisha): the roofless circular temple, Queen Hiradevi, the Raktabija legend and the 1953 rediscovery. The first 0.5 s is the user's thumbnail image. Male Hindi voice, Hindi captions burned in, same paper-cut style as `../muktinath-reel`. **Everything is free.** The voice is Piper `hi_IN-pratham-medium` at `--length-scale 0.88` (open source, runs locally); picture, music and sound effects are made in code.

| File | What it is |
|---|---|
| `ChausathYogini_Hirapur_Reel_Hindi.mp4` | The finished reel |
| `upload/` | Cover, Hindi and English subtitles, upload kit (titles, description, tags, pinned comment) |
| `voice.py` | The Hindi script. Generates one wav per line with Piper. |
| `hp_timeline.py` | Places the lines in time, splits captions at the speech pauses, sets scene bounds |
| `hirapur.py` | The scenes (reuses `../muktinath-reel` and `../unakoti-reel` and `../lepakshi-reel` helpers) |
| `audio_mix.py` | Drone, dhol through the legend, crickets, wind and birds, demon thuds, Durga bell, footsteps, button pops; ducked under the voice |

## Rebuild
```
pip install piper-tts numpy pillow
# voice model → build/models/hi_IN-pratham-medium.onnx (+ .onnx.json)
#   from https://huggingface.co/rhasspy/piper-voices/tree/main/hi/hi_IN/pratham/medium
python3 voice.py
python3 hirapur.py frames build/picture.mp4
python3 audio_mix.py build/mix_raw.wav
python3 make_subs.py && python3 hirapur.py cover upload/cover_1080x1920.png
python3 ../thumbnails/first_frame.py . upload/thumbnail_source.webp ChausathYogini_Hirapur_Reel_Hindi.mp4   # thumbnail first frame, two-pass loudnorm, shifts .srt
```
To change a line, edit it in `voice.py` and rerun everything; the captions and scene timing follow automatically.

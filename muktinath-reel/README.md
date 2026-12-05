# मुक्तिनाथ — paper-cut reel (Hindi)

A 62.8 s vertical reel (1080×1920, 30 fps) about Muktinath Temple in Mustang, Nepal. It has a paper-cut stop-motion look, a Hindi voiceover and Hindi captions burned into the picture.

| File | What it is |
|---|---|
| `Muktinath_Reel_Hindi.mp4` | The finished reel (H.264 + AAC, −14 LUFS, true peak −1.5 dBTP) |
| `Muktinath_Reel_Hindi.srt` | The Hindi captions as a separate file, for uploading as YouTube subtitles |
| `audio/voiceover.mp3` | The Hindi narration (voice "Raju" from vidIQ/ElevenLabs) |
| `render.py` | The scenes, caption timings and timeline. Picture is drawn in code. |
| `paper.py` | Paper-cut toolkit: cut-paper layers, grain, shadows, Devanagari text. Reusable for the rest of the series. |
| `audio.py` | Synthesised tanpura drone, bells and ambiences, mixed and ducked under the voice |

## Scenes
1. Himalayan dawn: "मुक्ति"
2. The temple is revealed (Mustang, Thorong La)
3. Vishnu's dham: chakra, lotus, 108 Divya Desams
4. Buddhist name "Chumig Gyatsa" (hundred waters): stupa, prayer wheels
5. A pilgrim walks under the 108 cow-head (gaumukh) water spouts
6. Jwala Mai: a flame burning beside water
7. Fire, water and earth in one place
8. Kali Gandaki river: a stone opens to show a shaligram (ammonite fossil)
9. A pilgrim climbs to the temple at dusk: "जहाँ यात्रा ही प्रार्थना है"
10. Series end card: "अगली कड़ी में… एक और पवित्र धाम"

## Rebuild
```
pip install numpy pillow          # Pillow needs libraqm for Hindi text shaping
apt-get install fonts-noto-core   # Noto Sans/Serif Devanagari
python3 render.py frames build/picture.mp4
python3 audio.py audio/voiceover.mp3 build/mix_raw.wav
ffmpeg -i build/picture.mp4 -i build/mix_raw.wav -map 0:v -map 1:a -c:v copy \
  -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -shortest Muktinath_Reel_Hindi.mp4
python3 render.py still OUTDIR 12.5 30      # check single frames
```
To change caption text or timing, edit `CAPS_VO` in `render.py`. To change scene lengths, edit `BOUNDS`.

## Facts used (sources)
- About 3,710 m high, at the foot of the Thorong La pass in Mustang; sacred to both Hindus and Buddhists: [Wikipedia](https://en.wikipedia.org/wiki/Muktinath), [Nepal Tourism Board](https://ntb.gov.np/muktinath--mustang)
- 108 water spouts and two ponds: [Wikipedia](https://en.wikipedia.org/wiki/Muktinath)
- Jwala Mai's eternal flame: [Divine Kailash](https://www.divinekailash.com/?p=842)
- Shaligram stones from the Kali Gandaki: [Sacred Sites](https://sacredsites.com/asia/nepal/muktinath_temple.html)

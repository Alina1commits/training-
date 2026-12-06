#!/usr/bin/env python3
"""Put the user's thumbnail image at the start of a reel (held HOLD s) so it can be picked as the Shorts thumbnail.

usage: first_frame.py REEL_DIR IMAGE OUT_NAME.mp4
Needs REEL_DIR/build/picture.mp4 and REEL_DIR/build/mix_raw.wav (the un-normalised mix).
Also writes REEL_DIR/upload/thumbnail_1080x1920.png and shifts the .srt files in upload/ by HOLD.
"""
import glob
import json
import os
import re
import subprocess
import sys

HOLD = 0.5


def run(*a):
    subprocess.run(a, check=True)


def main():
    reel, img, out_name = sys.argv[1:4]
    b = os.path.join(reel, 'build')
    up = os.path.join(reel, 'upload')
    os.makedirs(up, exist_ok=True)
    vf = 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1'
    thumb = os.path.join(up, 'thumbnail_1080x1920.png')
    run('ffmpeg', '-y', '-v', 'error', '-i', img, '-vf', vf, '-frames:v', '1', thumb)
    pic_ff = os.path.join(b, 'picture_ff.mp4')
    run('ffmpeg', '-y', '-v', 'error', '-loop', '1', '-framerate', '30', '-t', str(HOLD), '-i', thumb,
        '-i', os.path.join(b, 'picture.mp4'),
        '-filter_complex', '[0:v]format=yuv420p,setsar=1,fps=30[a];[1:v]format=yuv420p,setsar=1,fps=30[b];[a][b]concat=n=2:v=1:a=0[v]',
        '-map', '[v]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', pic_ff)
    mix_ff = os.path.join(b, 'mix_ff.wav')
    ms = int(HOLD * 1000)
    run('ffmpeg', '-y', '-v', 'error', '-i', os.path.join(b, 'mix_raw.wav'), '-af', f'adelay={ms}:all=1', mix_ff)
    # two-pass loudnorm (-14 LUFS, true peak under -1.5)
    err = subprocess.run(['ffmpeg', '-hide_banner', '-i', mix_ff, '-af', 'loudnorm=I=-14:TP=-2:LRA=11:print_format=json',
                          '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(err[err.rindex('{'):err.rindex('}') + 1])
    af = (f"loudnorm=I=-14:TP=-2:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    out = os.path.join(reel, out_name)
    run('ffmpeg', '-y', '-v', 'error', '-i', pic_ff, '-i', mix_ff, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', af,
        '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out)
    # shift subtitles
    def sh(m):
        h, mi, s, ms_ = map(int, m.groups())
        t = h * 3600000 + mi * 60000 + s * 1000 + ms_ + ms
        return f'{t // 3600000:02d}:{t // 60000 % 60:02d}:{t // 1000 % 60:02d},{t % 1000:03d}'
    for f in glob.glob(os.path.join(up, '*.srt')):
        txt = open(f, encoding='utf-8').read()
        open(f, 'w', encoding='utf-8').write(re.sub(r'(\d\d):(\d\d):(\d\d),(\d\d\d)', sh, txt))
    print('ok', out)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Burn the channel watermark into a finished reel (top-left, semi-transparent, whole video).

usage: watermark.py IN.mp4 OUT.mp4     (OUT may equal IN; audio is copied untouched, so loudness stays the same)
"""
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DEVA = '/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf'
LATIN = '/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
LINE1, LINE2 = 'धर्म दर्पण कथाएँ', '© Dharma Darpan Kathayein'
X, Y, OPACITY = 30, 100, 0.62


def mark_png(path):
    f1, f2 = ImageFont.truetype(DEVA, 34), ImageFont.truetype(LATIN, 20)
    w = max(f1.getbbox(LINE1)[2], f2.getbbox(LINE2)[2]) + 40
    im = Image.new('RGBA', (w, 92), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    for d, fill in ((ImageDraw.Draw(sh), (0, 0, 0, 200)), (ImageDraw.Draw(im), (255, 248, 230, 255))):
        d.text((12, 4), LINE1, font=f1, fill=fill, stroke_width=1 if fill[0] else 4, stroke_fill=fill)
        d.text((14, 56), LINE2, font=f2, fill=fill, stroke_width=0 if fill[0] else 4, stroke_fill=fill)
    out = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)), im)
    a = out.split()[3].point(lambda v: int(v * OPACITY))
    out.putalpha(a)
    out.save(path)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    tmp = tempfile.mkdtemp()
    png = os.path.join(tmp, 'wm.png')
    mark_png(png)
    out = os.path.join(tmp, 'out.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-i', png, '-filter_complex', f'[0:v][1:v]overlay={X}:{Y}[v]',
                    '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
                    '-c:a', 'copy', '-movflags', '+faststart', out], check=True)
    shutil.move(out, dst)
    shutil.rmtree(tmp)
    print('ok', dst)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Make the 9:16 vertical version of a finished 16:9 film.

The picture (without its burned-in subtitle band) sits in the middle of the frame over a blurred copy of itself.
A title header goes above it, and larger subtitles go below it, built from the film's SRT.

usage: vertical.py film.mp4 subtitles.srt out.mp4 [--sub "subtitle line"]
"""
import os, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); FONTS = os.path.join(HERE, '..', 'fonts')
W, H, VY, VH = 1080, 1920, 600, 545          # picture band: 1920x968 crop scaled to 1080x545, placed at y=600
args = [a for a in sys.argv[1:] if not a.startswith('--')]
film, srt, out = args[:3]
sub = sys.argv[sys.argv.index('--sub') + 1] if '--sub' in sys.argv else 'ชายผู้เคยอยู่บนจุดสูงสุดของอำนาจ'
tmp = tempfile.mkdtemp()

def F(n, s): return ImageFont.truetype(os.path.join(FONTS, n), s)

im = Image.new('RGBA', (W, H), (14, 16, 24, 110)); d = ImageDraw.Draw(im)
d.text((W / 2, 300), 'บิ๊กจิ๋ว', font=F('Kanit-Bold.ttf', 120), fill=(246, 226, 170), anchor='mm', stroke_width=4, stroke_fill=(20, 18, 26))
d.text((W / 2, 430), sub, font=F('Kanit-SemiBold.ttf', 52), fill=(250, 244, 230), anchor='mm', stroke_width=3, stroke_fill=(20, 18, 26))
d.text((W / 2, 510), 'สารคดีชีวิต · พลเอกชวลิต ยงใจยุทธ', font=F('Kanit-SemiBold.ttf', 34), fill=(214, 190, 140), anchor='mm')
d.rectangle((0, VY - 4, W, VY - 1), fill=(201, 164, 90)); d.rectangle((0, VY + VH + 1, W, VY + VH + 4), fill=(201, 164, 90))
im.save(os.path.join(tmp, 'header.png'))

def t2a(t):
    h, m, s = t.replace(',', '.').split(':'); s = float(s); return f'{int(h)}:{int(m):02d}:{s:05.2f}'
def wrap(txt):
    if len(txt) <= 26 or ' ' not in txt: return txt
    sp = [i for i, c in enumerate(txt) if c == ' ']; i = min(sp, key=lambda k: abs(k - len(txt) / 2))
    return txt[:i] + r'\N' + txt[i + 1:]
ev = []
for blk in re.split(r'\n\s*\n', open(srt, encoding='utf-8').read().strip()):
    L = blk.strip().split('\n')
    if len(L) < 3: continue
    a, b = [x.strip() for x in L[1].split('-->')]
    ev.append(f'Dialogue: 0,{t2a(a)},{t2a(b)},Sub,,0,0,0,,{wrap(" ".join(L[2:]).replace(chr(160), " "))}')
ass = os.path.join(tmp, 'subs.ass')
open(ass, 'w', encoding='utf-8').write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Kanit SemiBold,54,&H00FFFFFF,&H00FFFFFF,&H00181410,&H80000000,0,0,0,0,100,100,0,0,1,5,2,8,50,50,1215,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(ev) + '\n')
fc = ("[0:v]split[a][b];[a]scale=-2:480,crop=270:480,boxblur=12:2,scale=1080:1920,eq=brightness=-0.1:saturation=0.7[bg];"
      "[b]crop=1920:968:0:0,scale=1080:545[fg];[bg][1:v]overlay=0:0:shortest=1[bh];[bh][fg]overlay=0:600,"
      f"subtitles={ass}:fontsdir={FONTS},format=yuv420p[v]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', film, '-loop', '1', '-i', os.path.join(tmp, 'header.png'), '-filter_complex', fc,
                '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-r', '30', '-movflags', '+faststart', out], check=True)
print('vertical', out)

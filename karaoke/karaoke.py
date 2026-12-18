"""Karaoke subtitles (ASS) for a phone video: each sung line sweeps from white to yellow word by word (\\kf),
with the next line shown dimmed underneath, at the bottom of a vertical 720x1280 frame.

    python3 -I karaoke.py LYRICS.txt SPANS.txt OUT.ass
LYRICS.txt: one line per sung phrase (words separated by spaces; a line may hold '|' to split it in two
            on screen). SPANS.txt: "start end" seconds per phrase, in the same order (from the vocal stem).
If there are more lyric lines than spans, the extra lines are ignored; fewer lines leave spans empty.
"""
import sys

lyr_path, span_path, out = sys.argv[1:4]
lines = [l.strip() for l in open(lyr_path, encoding='utf-8') if l.strip()]
spans = [tuple(map(float, l.split()[:2])) for l in open(span_path) if l.strip()]

def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'

head = """[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sing,Kanit,50,&H0000D5FF,&H00FFFFFF,&H00401010,&H96000000,-1,0,0,0,100,100,0,0,1,4,2,2,30,30,130,222
Style: Next,Kanit,38,&H00E0E0E0,&H00E0E0E0,&H00301010,&H96000000,0,0,0,0,100,100,0,0,1,3,1,2,30,30,40,222
Style: Bar,Kanit,30,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,3,10,0,8,20,20,40,222

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
n = min(len(lines), len(spans))
for i in range(n):
    a, b = spans[i]
    text = lines[i]
    words = [w for w in text.replace('|', ' | ').split(' ') if w]
    sung = [w for w in words if w != '|']
    # time per word ~ its length, so long words take longer
    total = sum(len(w) for w in sung) or 1
    cs = max(1, int((b - a) * 100))
    k = ''
    for w in words:
        if w == '|':
            k += '\\N'; continue
        d = max(1, round(cs * len(w) / total))
        k += f'{{\\kf{d}}}{w} '
    show0 = a - 0.6 if i == 0 or a - 0.6 > spans[i - 1][1] else spans[i - 1][1]
    end = spans[i + 1][0] - 0.05 if i + 1 < n else b + 1.5
    end = min(end, b + 2.5) if i + 1 < n and spans[i + 1][0] - b > 2.5 else end
    # the current line sweeps; lead-in of (a - show0) seconds before the sweep starts
    lead = max(0, int((a - show0) * 100))
    ev.append(f'Dialogue: 0,{ts(show0)},{ts(end)},Sing,,0,0,0,,{{\\fad(150,100)}}{{\\k{lead}}}{k.strip()}')
    if i + 1 < n and spans[i + 1][0] - b < 4:
        ev.append(f'Dialogue: 1,{ts(show0)},{ts(end)},Next,,0,0,0,,{{\\fad(150,100)}}{lines[i + 1].replace("|", " ")}')
open(out, 'w', encoding='utf-8').write(head + '\n'.join(ev) + '\n')
print('wrote', out, n, 'lines')

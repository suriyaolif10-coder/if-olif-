"""Big karaoke lyrics (ASS) in the classic Thai karaoke-VCD look: each sung phrase split over two lines, the first
half at the left, the second lower and to the right; big bold Kanit with a thick navy outline; each word turns
from white to blue as it is sung (\\kf), timed to the sung phrases.

    python3 -I karaoke.py LYRICS.txt SPANS.txt OUT.ass [WIDTH HEIGHT]
LYRICS.txt: one line per sung phrase (words separated by spaces). SPANS.txt: "start end" seconds per phrase,
in the same order (found on the separated vocal track). Extra lyric lines beyond the spans are ignored.
"""
import sys, unicodedata

lyr_path, span_path, out = sys.argv[1:4]
W, H = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (720, 1280)
lines = [l.strip() for l in open(lyr_path, encoding='utf-8') if l.strip()]
spans = [tuple(map(float, l.split()[:2])) for l in open(span_path) if l.strip()]
n = min(len(lines), len(spans))

def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'

def cells(s):  # visible width in "letters": Thai vowel/tone marks above/below take no width
    return sum(0 if unicodedata.category(c) == 'Mn' else 1 for c in s)

BIG = round(W * 0.12)  # ~86 px on a 720-wide frame
def size_for(text):  # shrink only if a half-line would not fit in 90% of the width
    return min(BIG, int(W * 0.90 / max(cells(text) * 0.52, 1)))

# unsung = white fill (Secondary), sung = blue fill (Primary), thick navy outline, soft shadow
head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: K,Kanit,{BIG},&H00FF7A1E,&H00FFFFFF,&H00501E0A,&H64000000,-1,0,0,0,100,100,0,0,1,6,3,2,20,20,40,222

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def halves(words):  # split a sung phrase into two screen lines of about equal width, at a space
    if len(words) < 2 or cells(''.join(words)) <= 9: return [words]
    tot = sum(cells(w) for w in words); acc = 0; best = (1e9, 1)
    for k in range(1, len(words)):
        acc += cells(words[k - 1]); best = min(best, (abs(acc - tot / 2) - (2 if not words[k - 1].strip() else 0), k))
    return [words[:best[1]], words[best[1]:]]

ev = []
y1, y2 = round(H * 0.80), round(H * 0.91)  # baselines of the upper (left) and lower (right) line
for i in range(n):  # one sung phrase per screen: first half upper-left, second half lower-right
    a, b = spans[i]
    show = a - 1.0
    if i > 0: show = max(show, spans[i - 1][1] + 0.15)
    end = b + 0.5
    if i + 1 < n: end = min(end, spans[i + 1][0] - 1.0 if spans[i + 1][0] - 1.0 > b else b + 0.1)
    toks = [w for w in lines[i].split('\t') if w] if '\t' in lines[i] else [w for w in lines[i].replace(' ', ' \t \t').split('\t') if w]
    parts = halves(toks)
    tot = sum(cells(w) for part in parts for w in part) or 1
    t = a
    for slot, part in enumerate(parts):
        dur = (b - a) * sum(cells(w) for w in part) / tot
        lead = max(0, int((t - show) * 100))
        part = [w for w in part]
        while part and not part[0].strip(): part.pop(0)
        while part and not part[-1].strip(): part.pop()
        body = ''.join(f'{{\\kf{max(1, round(dur * 100 * cells(w) / max(1, sum(cells(x) for x in part))))}}}{w}' if w.strip() else w for w in part)
        text = ''.join(part).strip()
        pos = f'\\an1\\pos({round(W * 0.04)},{y1})' if slot == 0 else f'\\an3\\pos({round(W * 0.96)},{y2})'
        if len(parts) == 1: pos = f'\\an2\\pos({W // 2},{round((y1 + y2) / 2)})'
        ev.append(f'Dialogue: {slot},{ts(show)},{ts(end)},K,,0,0,0,,{{{pos}\\fs{size_for(text)}\\fad(200,150)}}{{\\k{lead}}}{body}')
        t += dur
open(out, 'w', encoding='utf-8').write(head + '\n'.join(ev) + '\n')
print('wrote', out, n, 'lines')

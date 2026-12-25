"""Shared timing: narration lines snapped to real pauses, with breathing gaps added between sections."""
import json, os, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); NAR = f'{HERE}/audio/narration.mp3'
LINES = open(f'{HERE}/script.txt').read().strip().split('\n')
AL = json.load(open(f'{HERE}/audio/align.json'))
out = subprocess.run(['ffmpeg','-hide_banner','-i',NAR,'-af','silencedetect=n=-35dB:d=0.18','-f','null','-'],capture_output=True,text=True).stderr
SIL = [(float(e)-float(d), float(e)) for e, d in re.findall(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)', out)]
raw = [0.0]
for a in AL[1:]:
    c = [e for _, e in SIL if e > raw[-1] + .8 and abs(e - a['start']) < .75]
    raw.append(min(c, key=lambda e: abs(e - a['start'])) if c else a['start'])
RAWDUR = 134.4
HEAD = 0.6; GAPS = {6: 3.0, 15: 1.0, 23: 1.0, 32: 1.0}; TAIL = 5.5     # seconds added before line N
def cut(i):                                              # middle of the pause before line i
    s = [x for x in SIL if abs(x[1] - raw[i]) < .01]
    return (s[0][0] + s[0][1]) / 2 if s else raw[i] - .05
def shift(i): return HEAD + sum(g for k, g in GAPS.items() if k <= i)
START = [raw[i] + shift(i) for i in range(len(raw))]
END = [(raw[i+1] if i + 1 < len(raw) else RAWDUR) + shift(i) for i in range(len(raw))]
DUR = RAWDUR + shift(99) + TAIL
if __name__ == '__main__':
    for i, l in enumerate(LINES): print(i, round(raw[i],2), AL[i]['start'], round(START[i],2), l)
    print(DUR)

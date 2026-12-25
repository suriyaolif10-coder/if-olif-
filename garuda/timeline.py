"""Shared timing for the Isan narration (audio/isan.json); pauses are added before the lines in GAPS."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); NAR = f'{HERE}/audio/isan.wav'
LINES = open(f'{HERE}/script_isan.txt').read().strip().split('\n')
_j = json.load(open(f'{HERE}/audio/isan.json')); raw = _j['start']; RAWDUR = _j['dur']
HEAD = 0.6; GAPS = {6: 3.0, 15: .7, 23: .7, 32: .7}; TAIL = 5.0
def cut(i): return raw[i] - .12
def shift(i): return HEAD + sum(g for k, g in GAPS.items() if k <= i)
START = [raw[i] + shift(i) for i in range(len(raw))]
END = [(raw[i+1] if i + 1 < len(raw) else RAWDUR) + shift(i) for i in range(len(raw))]
DUR = RAWDUR + shift(99) + TAIL
if __name__ == '__main__':
    for i, l in enumerate(LINES): print(i, round(START[i], 2), round(END[i]-START[i], 2), l)
    print(DUR)

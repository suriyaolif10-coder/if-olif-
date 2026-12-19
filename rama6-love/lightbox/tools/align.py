"""align.py: phrase timings for every take. Pauses (silencedetect) give speech segments; the script's space-separated
chunks are matched to segments by DP on character share vs duration share. → lightbox/align/<S>.json"""
import json, re, subprocess, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/..'
lines = json.load(open(f'{ROOT}/lines_v2.json'))
out = f'{ROOT}/lightbox/align'; os.makedirs(out, exist_ok=True)
def segs(wav):
    e = subprocess.run(['ffmpeg', '-i', wav, '-af', 'silencedetect=n=-38dB:d=0.2', '-f', 'null', '-'], capture_output=True, text=True).stderr
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav], capture_output=True, text=True).stdout)
    S = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', e)]; E = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', e)]
    res, prev = [], 0.0
    for a, b in list(zip(S, E)) + [(dur, dur)]:
        if a - prev > .12: res.append([round(prev, 2), round(a, 2)])
        prev = b
    return res, dur
for key in sys.argv[1:] or lines:
    wav = f'{ROOT}/voice2/raw/{key}.wav'; sg, dur = segs(wav)
    chunks = lines[key]['text'].split(); n, m = len(chunks), len(sg)
    cl = [len(c) for c in chunks]; tot = sum(cl); sd = [b - a for a, b in sg]; tsd = sum(sd)
    # DP: assign chunk ranges to segments; segments may also merge (several segments to one chunk group) — allow both via
    # mapping each chunk boundary i (0..n) to a segment boundary j (0..m), monotone.
    INF = 1e18; cc = [0]; [cc.append(cc[-1] + x) for x in cl]; ss = [0]; [ss.append(ss[-1] + x) for x in sd]
    D = [[INF] * (m + 1) for _ in range(n + 1)]; P = [[None] * (m + 1) for _ in range(n + 1)]; D[0][0] = 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            for pi in range(max(0, i - 4), i):
                for pj in range(max(0, j - 4), j):
                    if D[pi][pj] >= INF: continue
                    c = ((cc[i] - cc[pi]) / tot - (ss[j] - ss[pj]) / tsd) ** 2 + .0004 * ((i - pi - 1) + (j - pj - 1))
                    if D[pi][pj] + c < D[i][j]: D[i][j] = D[pi][pj] + c; P[i][j] = (pi, pj)
    i, j, groups = n, m, []
    while i > 0: pi, pj = P[i][j]; groups.append({'text': ' '.join(chunks[pi:i]), 't0': sg[pj][0], 't1': sg[j - 1][1]}); i, j = pi, pj
    groups.reverse()
    json.dump({'dur': round(dur, 2), 'phrases': groups}, open(f'{out}/{key}.json', 'w'), ensure_ascii=False, indent=1)
    print(key, round(dur, 1)); [print(f"  {g['t0']:6.2f}-{g['t1']:6.2f} {g['text']}") for g in groups]

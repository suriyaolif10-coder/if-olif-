// build_film.mjs — join out/S01…S10.mp4 into the full film (re-encoded small enough to keep), and write the Thai SRT.
import fs from 'fs'; import path from 'path'; import { execFileSync } from 'child_process'; import { fileURLToPath } from 'url';
import { makePlan } from './plans.js';
const DIR = path.dirname(fileURLToPath(import.meta.url));
const SC = ['S01', 'S02', 'S03', 'S04', 'S05', 'S06', 'S07', 'S08', 'S09', 'S10'];
const ts = s => { const ms = Math.round(s * 1000), h = ms / 3600000 | 0, m = (ms / 60000 | 0) % 60, sec = (ms / 1000 | 0) % 60; return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')},${String(ms % 1000).padStart(3, '0')}`; };
let off = 0, n = 1, srt = '';
for (const S of SC) {
  const TL = makePlan(S, JSON.parse(fs.readFileSync(path.join(DIR, `align/${S}.json`))));
  const real = +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path.join(DIR, `out/${S}.mp4`)]).toString();
  for (const c of TL.cues) srt += `${n++}\n${ts(off + c.t0)} --> ${ts(off + c.t1)}\n${c.th}\n\n`;
  off += real;
}
fs.writeFileSync(path.join(DIR, 'subtitles_th.srt'), srt);
fs.writeFileSync(path.join(DIR, 'out/list.txt'), SC.map(S => `file '${path.join(DIR, 'out', S + '.mp4')}'`).join('\n'));
execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', path.join(DIR, 'out/list.txt'), '-c:v', 'libx264', '-crf', process.env.CRF || '25', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', path.join(DIR, 'rama6-love-sepia-full.mp4')]);
console.log(`film ${off.toFixed(1)} s, ${n - 1} subtitles`);

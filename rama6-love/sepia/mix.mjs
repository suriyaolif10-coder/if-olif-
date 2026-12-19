// mix.mjs <S01..S10> — the voice + a gentle score + foley for one scene, all placed from the plan (plans.js)
// and the shots' sticker times (scenes.js). → out/mix_<S>.wav at −14 LUFS.
import { createRequire } from 'module'; import path from 'path'; import fs from 'fs'; import { fileURLToPath } from 'url';
import { makePlan } from './plans.js';
import * as SC from './src/scenes.js';
const require = createRequire(import.meta.url), DIR = path.dirname(fileURLToPath(import.meta.url));
const ENG = path.join(DIR, '../film/engine/audio');
const { SR, Bus, reverb, pingpong, rng } = require(ENG + '/dsp'); const I = require(ENG + '/instruments'); const MIX = require(ENG + '/mix');

const S = process.argv[2] || 'S01';
const A = JSON.parse(fs.readFileSync(path.join(DIR, `align/${S}.json`)));
const TL = makePlan(S, A), H = TL.HIT, DUR = TL.DUR, N = Math.ceil(DUR * SR);
const bus = () => new Bus(N);
const piano = bus(), box = bus(), zith = bus(), str = bus(), pad = bus(), gong = bus(), fx = bus(), amb = bus(), verb = bus(), dly = bus();
const mono = n => new Float32Array(Math.ceil(n * SR));
const bell = (m, d = 2.4) => I.bell(440 * Math.pow(2, (m - 69) / 12), d, 1.6, 2.0);

// chords: 'Dm' → [D3, F3, A3, D4] (midi)
const NOTE = { C: 0, 'C#': 1, Db: 1, D: 2, 'D#': 3, Eb: 3, E: 4, F: 5, 'F#': 6, Gb: 6, G: 7, 'G#': 8, Ab: 8, A: 9, 'A#': 10, Bb: 10, B: 11 };
function chord(name) { const m = name.match(/^([A-G][b#]?)(m?)$/); const r = 48 + NOTE[m[1]], minor = !!m[2]; return [r, r + (minor ? 3 : 4), r + 7, r + 12]; }

// ——— the score: a pad under every section, plus the section's lead instrument ———
const secs = TL.music.map(([a, b, c, ins]) => [Math.max(0, a), Math.min(DUR, b), c, ins]);
secs.forEach(([t0, t1, cn, ins], si) => {
  if (t1 - t0 < .4) return;
  const ns = chord(cn), len = t1 - t0;
  for (const n of ns.slice(1)) { const { L, R } = I.padNote(n, len + .6, { cutoff: 1200, attack: .9, release: 1.2 }); pad.addStereo(L, R, t0, .04); }
  { const x = I.epiano(ns[0] - 12, 3, { index: .4, decay: 4 }); piano.addMono(x, t0 + .05, .2); verb.addMono(x, t0 + .05, .1); }
  const r = rng(11 + si * 7);
  if (ins === 'strings') for (const n of ns.slice(1)) { const { L, R } = I.strings(n + 12, len + .5, { attack: 1.3, release: 1.4, bright: .5, seed: n }); str.addStereo(L, R, t0, .04); verb.addStereo(L, R, t0, .025); }
  const step = ins === 'box' ? .62 : ins === 'zither' ? .9 : ins === 'piano' ? 1.1 : 1.8;
  const pat = [3, 1, 2, 1, 3, 2, 0, 2];
  let k = 0;
  for (let t = t0 + .3; t < t1 - .4; t += step * (k % 4 === 3 ? 1.5 : 1)) {
    const m = ns[pat[k % pat.length]] + 24 - (ins === 'piano' ? 12 : 0) + (Math.abs(r()) < .15 ? 2 : 0); k++;
    if (ins === 'box') { const x = I.musicBox(m, { decay: 1.7, seed: 30 + k }); box.addMono(x, t, .1, k % 2 ? .25 : -.25); verb.addMono(x, t, .09); dly.addMono(x, t, .03); }
    else if (ins === 'zither') { const x = I.guitar(m, 1.6, { bright: .3, seed: k }); zith.addMono(x, t, .13, k % 2 ? .25 : -.2); verb.addMono(x, t, .1); dly.addMono(x, t, .03); }
    else if (ins === 'piano') { const x = I.epiano(m, 3, { index: .5, decay: 3.4 }); piano.addMono(x, t, .14, (k % 3 - 1) * .2); verb.addMono(x, t, .08); }
    else if (ins === 'strings' && k % 2 === 0) { const x = I.guitar(m, 1.8, { bright: .2, seed: 50 + k }); zith.addMono(x, t, .08, .2); verb.addMono(x, t, .08); }
  }
});

// ——— foley from the plan ———
function crickets(len, seed) { const o = mono(len), r = rng(seed); for (let c = 0; c < 3; c++) { const f = 4200 + c * 650, per = .9 + c * .37; for (let t0 = Math.abs(r()) * per; t0 < len; t0 += per * (.85 + Math.abs(r()) * .3)) for (let k = 0; k < 3; k++) { const s0 = Math.round((t0 + k * .045) * SR), L = Math.round(.03 * SR); for (let i = 0; i < L && s0 + i < o.length; i++) o[s0 + i] += Math.sin(2 * Math.PI * f * i / SR) * Math.sin(Math.PI * i / L) * .5; } } return o; }
function noiseBed(len, seed, lp = .02) { const o = mono(len), r = rng(seed); let y = 0, z = 0; for (let i = 0; i < o.length; i++) { y += lp * (r() - y); z += lp * .5 * (y - z); o[i] = z * 6; } return o; }
amb.addMono(noiseBed(DUR, 5, .03), 0, .22);
const SFX = {
  click: t => fx.addMono(I.tvClick(), t, .1),
  paper: (t, i) => fx.addMono(I.paperFwip(.7, 3 + i), t, .045, (i % 3 - 1) * .3),
  bell: t => { const x = bell(81); gong.addMono(x, t, .07); verb.addMono(x, t, .08); },
  tick: (t, i) => fx.addMono(I.woodTick(1.5 + (i % 3) * .3), t, .06),
  snap: t => { fx.addMono(I.noiseSweep(.45, 5000, 900, { pink: true, seed: 21 }), t, .16); fx.addMono(I.thud(260, .04, 2), t + .02, .1); },
  gong: t => { const g = I.bell(110, 4.5, 1.8, 2.76); gong.addMono(g, t, .18); verb.addMono(g, t, .2); fx.addMono(I.subBoom(2.2, 52, 26), t, .14); },
  whoosh: (t, i) => fx.addMono(I.noiseSweep(1.0, 500, 2400, { pink: true, seed: 13 + i }), t, .06),
  thud: (t, i) => fx.addMono(I.thud(180, .06, 5 + i), t, .14),
  crickets: t => { amb.addMono(crickets(Math.min(14, DUR - t), 3), t, .045, -.3); amb.addMono(crickets(Math.min(14, DUR - t), 9), t, .035, .35); },
  petal: (t, i) => { const x = I.musicBox(93 + (i % 3) * 2, { decay: 1.6, seed: 60 + i }); box.addMono(x, t, .05, .2); verb.addMono(x, t, .08); },
  off: t => { fx.addMono(I.tvClick(), t, .08); fx.addMono(I.noiseSweep(.35, 2500, 300, { pink: true, seed: 8 }), t, .05); },
  door: t => { fx.addMono(I.noiseSweep(1.4, 200, 900, { pink: true, seed: 31 }), t, .08); fx.addMono(I.thud(140, .08, 7), t + 1.2, .08); },
  shimmer: t => [86, 90, 93, 98].forEach((m, i) => { const x = I.musicBox(m, { decay: 1.8, seed: i }); box.addMono(x, t + i * .3, .07, i % 2 ? .3 : -.3); verb.addMono(x, t + i * .3, .1); }),
  steps: t => { for (let k = 0; k < 5; k++) fx.addMono(I.woodTick(.9 + (k % 2) * .2), t + k * .42, .035, k % 2 ? .2 : -.2); },
  candle: t => { fx.addMono(I.noiseSweep(.35, 2500, 300, { pink: true, seed: 8 }), t - .1, .12, -.2); fx.addMono(I.noiseSweep(1.8, 6000, 2500, { pink: true, seed: 9, shape: x => Math.pow(1 - x, 2) }), t + .1, .02, -.2); },
};
TL.sfx.forEach(([k, t], i) => { if (t != null && t >= 0 && t < DUR && SFX[k]) SFX[k](t, i); });
// a soft pop under every sticker (from the shots), and the paper rustle on desk inserts
const plan = TL.SHOTS.map(([id, start]) => ({ id, start })); plan.forEach((s, i) => { s.end = i + 1 < plan.length ? plan[i + 1].start : DUR; });
const P = i => TL.P[Math.min(i, TL.P.length - 1)], Pe = i => TL.Pe[Math.min(i, TL.Pe.length - 1)];
let pops = 0;
for (const p of plan) { const sh = SC[p.id]({ H, T0: p.start, T1: p.end, DUR, P, Pe, scene: S }); for (const st of sh.stk || []) if (st.at >= p.start - .1 && st.at < p.end) { const x = I.woodTick(st.big ? 1.1 : 1.6); fx.addMono(x, st.at, st.big ? .07 : .05, (pops % 3 - 1) * .25); const b = I.musicBox(st.big ? 84 : 91, { decay: .5, seed: 70 + pops }); box.addMono(b, st.at + .01, .03); pops++; } }

// ——— the voice ———
const voice = MIX.loadAudio(path.join(DIR, `../voice2/raw/${S}.wav`), { at: TL.VO_AT, gain: 1, length: DUR });
(function comp(b) { let env = 0; const th = .12, ratio = 3, a = Math.exp(-1 / (SR * .005)), r = Math.exp(-1 / (SR * .12)); for (let i = 0; i < b.n; i++) { const x = Math.max(Math.abs(b.L[i]), Math.abs(b.R[i])); env = x > env ? a * env + (1 - a) * x : r * env + (1 - r) * x; const g = env > th ? Math.pow(env / th, 1 / ratio - 1) : 1; b.L[i] *= g * 1.5; b.R[i] *= g * 1.5; } })(voice);
// silences: the music stops dead (deaths, the window going dark), then a gong
if (TL.silence) { const [cA, cB] = TL.silence; for (const b of [piano, box, zith, pad, str]) for (let i = 0; i < N; i++) { const t = i / SR; if (t > cA && t < cB) { const g = t < cA + .12 ? 1 - (t - cA) / .12 : t > cB - .4 ? (t - (cB - .4)) / .4 : 0; b.L[i] *= g; b.R[i] *= g; } } }
MIX.duck([piano, box, zith, str, pad, verb, dly], voice, { depth: 0.5, attack: 0.06, release: 0.5 });
const stems = { voice, piano, box, zith, str, pad, gong, fx, amb, verb: reverb(verb, { room: 0.88, damp: 0.42 }), dly: pingpong(dly, 0.58, 0.3, 2800) };
const mix = MIX.mixdown(stems, { voice: 1, piano: 1, box: 1, zith: 1, str: 1.4, pad: 1.5, gong: 1, fx: 1, amb: 1, verb: 1, dly: 1 }, {});
MIX.highpass(mix, 30); MIX.fadeOut(mix, DUR - Math.max(1.2, TL.fadeOut), DUR);
const M = MIX.master(mix, 0.7, 0.7, { lufs: -14 });
fs.mkdirSync(path.join(DIR, 'out'), { recursive: true });
MIX.writeWav(path.join(DIR, `out/mix_${S}.wav`), mix);
console.log(`${S}: wrote out/mix_${S}.wav (${DUR}s, ${M.lufs.toFixed(1)} LUFS, ${pops} sticker pops)`);

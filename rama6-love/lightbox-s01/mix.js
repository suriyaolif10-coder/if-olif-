// S01 mix: voice (Sulafat) + a score in the lightbox palette (felt piano, music box, celesta, plucked zither, soft strings,
// one small gong) + paper-and-light foley, all placed from timeline.json. → out/mix.wav
const path = require('path');
const ENG = path.join(__dirname, '../film/engine/audio');
const { SR, Bus, reverb, pingpong, rng } = require(ENG + '/dsp');
const I = require(ENG + '/instruments');
const MIX = require(ENG + '/mix');
const TL = require('./timeline.json');
const H = TL.HIT, DUR = TL.DUR, N = Math.ceil(DUR * SR);
const shot = id => TL.SHOTS.find(s => s[0] === id)[1];
const T_ROOM = shot('room'), T_KING = shot('king'), T_TITLE = shot('title'), CO = H.candleOut;
const bus = () => new Bus(N);
const piano = bus(), box = bus(), cel = bus(), zith = bus(), str = bus(), pad = bus(), gong = bus(), fx = bus(), amb = bus(), verb = bus(), dly = bus();
const mono = n => new Float32Array(Math.ceil(n * SR));

// ——— ambience: night crickets (shot 1, carried over the curtain wipe), room tone, night wind under the King ———
function crickets(len, seed) {
  const o = mono(len), r = rng(seed);
  for (let c = 0; c < 3; c++) { const f = 4200 + c * 650, per = .9 + c * .37, off = Math.abs(r()) * per;
    for (let t0 = off; t0 < len; t0 += per * (0.85 + Math.abs(r()) * .3)) for (let k = 0; k < 3; k++) { const s0 = Math.round((t0 + k * .045) * SR), L = Math.round(.03 * SR);
      for (let i = 0; i < L && s0 + i < o.length; i++) o[s0 + i] += Math.sin(2 * Math.PI * f * i / SR) * Math.sin(Math.PI * i / L) * .5; } }
  return o;
}
function noiseBed(len, seed, lp = .02) { const o = mono(len), r = rng(seed); let y = 0, z = 0; for (let i = 0; i < o.length; i++) { y += lp * (r() - y); z += lp * .5 * (y - z); o[i] = z * 6; } return o; }
amb.addMono(crickets(T_ROOM + 1.6, 3), 0, .05, -.3); amb.addMono(crickets(T_ROOM + 1.6, 9), 0, .04, .35);
amb.addMono(noiseBed(DUR, 5, .03), T_ROOM - .5, .25);                                  // room tone
amb.addMono(noiseBed(T_TITLE - T_KING + 1, 7, .06), T_KING - .3, .3, .2);              // night wind
// fade the ambience in/out by gating with a simple envelope
(function () { const e = t => { if (t < 1.2) return t / 1.2; if (t > CO - .1 && t < CO + 1.4) return .25; return 1; }; for (let i = 0; i < N; i++) { const g = e(i / SR); amb.L[i] *= g; amb.R[i] *= g; } })();

// ——— shot 1 (night): low felt piano D, the lamp switches on → celesta shimmer ———
for (const [t, m] of [[.35, 38], [.35, 50], [3.4, 57], [5.0, 62], [6.4, 60]]) { const x = I.epiano(m, 3, { index: .6, decay: 3.2 }); piano.addMono(x, t, .32, -.05); verb.addMono(x, t, .2); }
fx.addMono(I.tvClick(), 1.35, .12);                                                    // the switch
fx.addMono(I.noiseSweep(1.6, 900, 7000, { pink: true }), 1.45, .05);                   // rising shimmer as the layers light
[86, 90, 93, 98, 102].forEach((m, i) => { const x = I.musicBox(m, { decay: 1.8, seed: i }); cel.addMono(x, 1.5 + i * .35, .09, i % 2 ? .3 : -.3); verb.addMono(x, 1.5 + i * .35, .1); });
fx.addMono(I.paperFwip(.8, 2), H.date + .2, .05);                                      // the date strip grows
for (const [d, m] of [[2.6, 74], [2.95, 81]]) { const x = I.bell(I.mtof ? I.mtof(m) : 440 * Math.pow(2, (m - 69) / 12), 2.4, 1.6, 2.0); cel.addMono(x, d, .06); }
// ——— shot 2 (the birth room): curtains, music-box lullaby in Bb, felt piano ———
fx.addMono(I.noiseSweep(1.4, 400, 1800, { pink: true }), T_ROOM + .1, .07, -.4); fx.addMono(I.noiseSweep(1.4, 420, 1900, { pink: true, seed: 4 }), T_ROOM + .15, .07, .4);
const lull = [77, 74, 72, 70, 72, 74, 70, 65, 67, 70, 72, 70, 69, 70];
lull.forEach((m, i) => { const t = H.birth + .2 + i * .58; if (t > CO - .3) return; const x = I.musicBox(m, { decay: 1.7, seed: 10 + i }); box.addMono(x, t, .16, i % 2 ? .25 : -.25); verb.addMono(x, t, .12); dly.addMono(x, t, .04); });
for (const [t, ns] of [[H.birth, [46, 58, 62, 65]], [H.birth + 4.6, [43, 55, 58, 62]], [H.two - .1, [41, 53, 57, 60]]]) {
  for (const m of ns) { const x = I.epiano(m, 3, { index: .5, decay: 3.6 }); piano.addMono(x, t, .14, (m % 3 - 1) * .2); verb.addMono(x, t, .08); }
}
for (const [t0, t1, ns] of [[H.birth, H.birth + 4.8, [58, 62, 65, 69]], [H.birth + 4.6, CO, [55, 58, 62, 67]]]) for (const n of ns) { const { L, R } = I.padNote(n, t1 - t0 + .3, { cutoff: 1300, attack: .8, release: 1.0 }); pad.addStereo(L, R, t0, .045); }
// candle crackle while it burns
(function () { const r = rng(17); for (let t = T_ROOM + .5; t < CO - .3; t += .35 + Math.abs(r()) * .9) fx.addMono(I.woodTick(2.2 + r()), t, .02 + Math.abs(r()) * .015, -.35); })();
// ——— the turn: the candle dies, the music stops dead, near-silence, then one small gong ———
fx.addMono(I.noiseSweep(.35, 2500, 300, { pink: true, seed: 8 }), CO - .2, .1, -.35);   // "pff"
fx.addMono(I.noiseSweep(1.8, 6000, 2500, { pink: true, seed: 9, shape: x => Math.pow(1 - x, 2) }), CO, .02, -.3);   // smoke hiss
fx.addMono(I.paperFwip(.7, 5), H.two + .2, .045); fx.addMono(I.paperFwip(.75, 6), H.two + .7, .04);
{ const g = I.bell(110, 4.5, 1.8, 2.76); gong.addMono(g, CO + 1.55, .2); verb.addMono(g, CO + 1.55, .22); }
fx.addMono(I.subBoom(2.4, 52, 26), CO + 1.55, .18);
// a plucked zither answers the voice in the cold room, then strings enter before the King (a J-cut)
[[CO + 2.6, 62], [CO + 3.4, 57], [CO + 4.0, 60], [CO + 4.9, 58]].forEach(([t, m], i) => { const x = I.guitar(m + 12, 1.6, { bright: .3, seed: i + 3 }); zith.addMono(x, t, .16, .25); verb.addMono(x, t, .14); dly.addMono(x, t, .04); });
const chords = [[T_KING - 1.2, T_KING + 3.6, [50, 57, 62, 65]], [T_KING + 3.6, H.bowHead, [46, 53, 58, 62]], [H.bowHead, T_TITLE + .2, [43, 50, 55, 58]], [T_TITLE + .2, H.story + .5, [41, 48, 53, 57]], [H.story + .5, DUR, [45, 52, 57, 61]]];
for (const [t0, t1, ns] of chords) for (const n of ns.slice(1)) { const { L, R } = I.strings(n + 12, t1 - t0 + .4, { attack: 1.4, release: 1.4, bright: .55, seed: n }); str.addStereo(L, R, t0, .045); verb.addStereo(L, R, t0, .03); }
for (const [t0, t1, ns] of chords) { const x = I.epiano(ns[0], 3, { index: .4, decay: 4 }); piano.addMono(x, t0 + .05, .2); }
// the King: zither line, sparse
[[H.king + .6, 69], [H.king + 1.8, 67], [H.king + 2.6, 65], [H.king + 4.4, 62], [H.bowHead + .2, 62], [H.bowHead + 1.1, 58], [H.bowHead + 1.9, 57]].forEach(([t, m], i) => { const x = I.guitar(m + 12, 1.8, { bright: .3, seed: 20 + i }); zith.addMono(x, t, .14, -.15); verb.addMono(x, t, .14); dly.addMono(x, t, .035); });
// ——— the title: near-silence before it, then a low gong and a swell; the seal taps; the new sheet slides in ———
{ const g = I.bell(98, 5, 1.6, 2.76); gong.addMono(g, H.end + .15, .26); verb.addMono(g, H.end + .15, .3); fx.addMono(I.timpani(38, { decay: 2.2 }), H.end + .15, .22); }
fx.addMono(I.paperFwip(.8, 11), H.end + .25, .05); fx.addMono(I.paperFwip(.85, 12), H.end + 1.05, .04);
fx.addMono(I.thud(320, .05, 3), H.end + 1.92, .14); fx.addMono(I.woodTick(1.2), H.end + 1.93, .08);   // the seal
fx.addMono(I.noiseSweep(1.0, 500, 2400, { pink: true, seed: 13 }), H.story + .4, .05);               // the title slides up
fx.addMono(I.noiseSweep(.8, 2200, 600, { pink: true, seed: 14 }), H.years - .2, .07);                 // the 2463 sheet drops
fx.addMono(I.thud(180, .06, 5), H.years + .45, .14); fx.addMono(I.woodTick(.9), H.years + .46, .06);
[81, 76, 74, 69].forEach((m, i) => { const x = I.musicBox(m, { decay: 2.2, seed: 40 + i }); cel.addMono(x, H.years + .7 + i * .5, .1, i % 2 ? .3 : -.3); verb.addMono(x, H.years + .7 + i * .5, .12); });

// ——— the voice: compressed, forward ———
const voice = MIX.loadAudio(path.join(__dirname, '../voice2/raw/S01.wav'), { at: TL.VO_AT, gain: 1, length: DUR });
(function comp(b) { let env = 0; const th = .12, ratio = 3, a = Math.exp(-1 / (SR * .005)), r = Math.exp(-1 / (SR * .12)); for (let i = 0; i < b.n; i++) { const x = Math.max(Math.abs(b.L[i]), Math.abs(b.R[i])); env = x > env ? a * env + (1 - a) * x : r * env + (1 - r) * x; const g = env > th ? Math.pow(env / th, 1 / ratio - 1) : 1; b.L[i] *= g * 1.6; b.R[i] *= g * 1.6; } })(voice);
// the music stops dead on the candle: gate every music bus to zero for the silence
(function () { const cutA = CO - .05, cutB = CO + 1.5; for (const b of [piano, box, cel, pad, str]) for (let i = 0; i < N; i++) { const t = i / SR; if (t > cutA && t < cutB) { const g = t < cutA + .12 ? 1 - (t - cutA) / .12 : 0; b.L[i] *= g; b.R[i] *= g; } } })();
MIX.duck([piano, box, cel, zith, str, pad, verb, dly], voice, { depth: 0.5, attack: 0.06, release: 0.5 });
const stems = { voice, piano, box, cel, zith, str, pad, gong, fx, amb, verb: reverb(verb, { room: 0.9, damp: 0.42 }), dly: pingpong(dly, 0.58, 0.3, 2800) };
const GAIN = { voice: 1.0, piano: 1.0, box: 1.0, cel: 1.0, zith: 1.0, str: 1.5, pad: 1.6, gong: 1.0, fx: 1.0, amb: 1.0, verb: 1, dly: 1 };
const mix = MIX.mixdown(stems, GAIN, {});
MIX.highpass(mix, 30);
MIX.fadeOut(mix, DUR - 1.6, DUR);
const M = MIX.master(mix, 0.7, 0.7, { lufs: -14 });
MIX.writeWav(path.join(__dirname, 'out/mix.wav'), mix);
console.log(`wrote out/mix.wav (${DUR}s, ${M.lufs.toFixed(1)} LUFS)`);

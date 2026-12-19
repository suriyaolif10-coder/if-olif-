// S01 soundtrack — sad, mysterious documentary bed: night drone, warm music-box at the birth,
// a cold fall at "สองวันต่อมา", strings under the King, a low hit on the title, a rewind into 2463.
const path = require('path');
const { SR, Bus, reverb, pingpong } = require('./engine/audio/dsp');
const I = require('./engine/audio/instruments');
const MIX = require('./engine/audio/mix');
const sc = require('./score');
const { DURATION, ev } = sc;

const N = Math.ceil(DURATION * SR);
const bus = () => new Bus(N);
const pad = bus(), low = bus(), keys = bus(), str = bus(), fx = bus(), verb = bus(), dly = bus();

// chord plan (midi notes) per section — D minor world, a brief warm lift for the birth
const sections = [
  { t0: 0, t1: ev.birth, notes: [50, 57, 62, 64], bass: 38 },               // Dm(add9) night
  { t0: ev.birth, t1: (ev.birth + ev.two) / 2, notes: [58, 62, 65, 69], bass: 46 }, // Bbmaj7 warm
  { t0: (ev.birth + ev.two) / 2, t1: ev.two, notes: [53, 57, 60, 65], bass: 41 },   // F
  { t0: ev.two, t1: ev.king, notes: [55, 58, 62, 63], bass: 43 },           // Gm(b6) cold
  { t0: ev.king, t1: (ev.king + ev.end) / 2, notes: [50, 57, 62, 65], bass: 38 },   // Dm
  { t0: (ev.king + ev.end) / 2, t1: ev.end, notes: [46, 53, 58, 62], bass: 34 },    // Bb
  { t0: ev.end, t1: ev.flip, notes: [43, 50, 55, 58], bass: 31 },           // Gm low
  { t0: ev.flip, t1: DURATION, notes: [45, 52, 57, 61], bass: 33 },         // A (unresolved, to S02)
];
for (const c of sections) {
  const d = c.t1 - c.t0 + 0.6;
  for (const n of c.notes) { const { L, R } = I.padNote(n, d, { cutoff: c.t0 >= ev.two ? 900 : 1300, attack: 0.9, release: 1.6 }); pad.addStereo(L, R, c.t0, 0.07); }
  low.addMono(I.bass(c.bass + 12, d, { bright: 0.1, sub: 1 }), c.t0, 0.3);
}
// strings enter under the King
for (const c of sections.filter((c) => c.t0 >= ev.king - 0.01)) {
  const d = c.t1 - c.t0 + 0.6;
  for (const n of c.notes.slice(1)) { const { L, R } = I.strings(n + 12, d, { attack: 1.4, release: 1.4, bright: 0.6, seed: n }); str.addStereo(L, R, c.t0, 0.05); verb.addStereo(L, R, c.t0, 0.04); }
}
// music-box lullaby over the cradle — stops dead at "สองวันต่อมา"
const lull = [74, 72, 70, 69, 70, 72, 69, 65, 67, 69, 70, 69];
lull.forEach((m, i) => {
  const t = ev.birth + 0.4 + i * 0.62; if (t > ev.two - 0.3) return;
  const x = I.musicBox(m, { decay: 1.6, seed: i }); keys.addMono(x, t, 0.16, (i % 2 ? 0.2 : -0.2)); verb.addMono(x, t, 0.12); dly.addMono(x, t, 0.05);
});
// sparse low piano-like notes under the night and the King
for (const [t, m] of [[0.6, 62], [3.0, 57], [ev.king + 0.4, 62], [ev.king + 2.4, 60], [ev.king + 4.4, 57], [ev.king + 6.6, 58]]) {
  const x = I.epiano(m, 2.2, { decay: 2.4, index: 1.0 }); keys.addMono(x, t, 0.22, 0.05); verb.addMono(x, t, 0.18);
}
// bells: a temple bell under the date, a single cold bell when the candle dies
for (const [t, f, g] of [[ev.date + 0.2, 293.7, 0.16], [ev.two + 0.15, 220, 0.2], [ev.end + 0.1, 146.8, 0.22]]) {
  const b = I.bell(f, 3.8, 2.2, 1.41); fx.addMono(b, t, g); verb.addMono(b, t, g * 1.4);
}
fx.addMono(I.subBoom(2.6, 58, 26), ev.two, 0.35);
fx.addMono(I.timpani(38, { decay: 2.0 }), ev.end, 0.4);
fx.addMono(I.subBoom(3.0, 55, 24), ev.end, 0.45);
// rewind into 2463: rising air + page flips
fx.addMono(I.noiseSweep(1.8, 300, 6000, { pink: true }), ev.flip - 0.4, 0.08);
for (let k = 0; k < 6; k++) fx.addMono(I.paperFwip(0.5, k + 3), ev.flip + 0.15 + k * 0.28, 0.07);

const voice = MIX.loadAudio(path.join(__dirname, '../voice/raw/S01.wav'), { at: sc.VO_AT, gain: 1, length: DURATION });
MIX.duck([pad, low, keys, str, verb, dly], voice, { depth: 0.5, attack: 0.08, release: 0.6 });
const stems = { voice, pad, low, keys, str, fx, verb: reverb(verb, { room: 0.92, damp: 0.45 }), dly: pingpong(dly, 0.68, 0.3, 2800) };
const GAIN = { voice: 1.0, pad: 2.0, low: 0.8, keys: 1.0, str: 1.4, fx: 0.8, verb: 1, dly: 1 };
const out = path.join(__dirname, 'out');
const mix = MIX.mixdown(stems, GAIN, { stemDir: process.env.STEMS ? out : null });
MIX.highpass(mix, 25);
MIX.fadeOut(mix, DURATION - 2.2, DURATION);
const M = MIX.master(mix, 0.7, 0.7, { lufs: -16 });
MIX.writeWav(path.join(out, 'music.wav'), mix);
console.log(`wrote out/music.wav (${DURATION}s, ${M.lufs.toFixed(1)} LUFS)`);

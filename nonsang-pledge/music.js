// Uplifting civic-PR music bed, 104 BPM in C, built from the repo's synth engine.
//   node music.js OUT.wav DURATION
const path = require('path');
const E = path.join(__dirname, '..', 'luang-pu-khao-history', 'engine');
const { SR, Bus, reverb, pingpong } = require(path.join(E, 'audio/dsp'));
const I = require(path.join(E, 'audio/instruments'));
const MIX = require(path.join(E, 'audio/mix'));
const Genre = require(path.join(E, 'audio/genres'));
const { m, makeClock, makeChords, placeBar } = require(path.join(E, 'music'));

const OUT = process.argv[2] || 'music.wav';
const DUR = parseFloat(process.argv[3] || '58.1');
const clock = makeClock({ bpm: 104, offset: 0 });
const { T, BEAT } = clock;
const BARS = Math.ceil(DUR / (BEAT * 4));
const PROG = ['C', 'G', 'Am', 'F'];
const { chordAt, chords } = makeChords(clock, {
  C: { notes: ['E3', 'G3', 'C4', 'E4'], bass: 'C2' },
  G: { notes: ['D3', 'G3', 'B3', 'D4'], bass: 'G1' },
  Am: { notes: ['E3', 'A3', 'C4', 'E4'], bass: 'A1' },
  F: { notes: ['F3', 'A3', 'C4', 'F4'], bass: 'F1' },
}, Array.from({ length: BARS }, (_, b) => [b, 0, 4, PROG[b % 4]]));

const N = Math.ceil(DUR * SR);
const bus = () => new Bus(N);
const drums = bus(), bass = bus(), pad = bus(), keys = bus(), lead = bus(), verb = bus(), dly = bus();

Genre.play('orchestral', { clock, from: 0, to: BARS, chordAt, buses: { drums, bass, pad, keys }, gain: 0.8 });
// light pulse that starts at the first signing shot and grows
const K = I.kick({ punch: 0.8 }), CL = I.clap(), HH = I.hat(false, 3);
clock.eachStep(2, BARS - 1, 8, (t, b, s) => {
  if (t > DUR - 2.5) return;
  if (s === 0 || s === 4) drums.addMono(K, t, 0.5);
  if (s === 2 || s === 6) drums.addMono(CL, t, 0.25);
  drums.addMono(HH, t, s % 2 ? 0.06 : 0.1, 0.3);
});
// a hopeful pluck melody, one phrase every two bars
const PH = [
  [['E5', 0, 2], ['G5', 2, 2], ['A5', 4, 2], ['G5', 6, 2]],
  [['E5', 0, 2], ['D5', 2, 2], ['C5', 4, 4]],
  [['C5', 0, 2], ['E5', 2, 2], ['F5', 4, 2], ['E5', 6, 2]],
  [['D5', 0, 3], ['C5', 3, 1], ['D5', 4, 4]],
];
for (let b = 0; b < BARS - 1; b++) for (const n of placeBar(clock, PH[b % 4], b)) {
  const x = I.pluck(n.midi, { decay: 0.35, cutoff: 3500 });
  lead.addMono(x, n.t, 0.35, 0.1); dly.addMono(x, n.t, 0.12);
}
// final held chord
for (const n of ['C3', 'E3', 'G3', 'C4', 'E4', 'G4']) { const { L, R } = I.padNote(m(n), 4.5, { cutoff: 2400, attack: 0.05, release: 2 }); pad.addStereo(L, R, T(BARS - 2), 0.08); }

const stems = { drums, bass, pad, keys, lead, verb: reverb(verb, { room: 0.8 }), dly: pingpong(dly, BEAT * 0.75, 0.3, 3500) };
const mix = MIX.mixdown(stems, { drums: 0.5, bass: 0.6, pad: 1.8, keys: 0.9, lead: 1.0, verb: 1, dly: 1 });
MIX.highpass(mix, 25);
MIX.fadeOut(mix, DUR - 3, DUR);
const M = MIX.master(mix, 0.7, 0.7, { lufs: -16 });
MIX.writeWav(OUT, mix);
console.log(`wrote ${OUT} (${DUR}s, ${M.lufs.toFixed(1)} LUFS)`);

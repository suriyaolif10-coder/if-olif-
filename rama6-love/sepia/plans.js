// plans.js (sepia storybook version): one timeline per scene, computed from the voice alignment (align/<S>.json), read by the page and by mix.cjs.
// P(i) = film time the i-th phrase starts, Pe(i) = when it ends. paper: phrases whose words appear as paper (no subtitle).
const SPEC = {
  S01: ({ P, Pe }) => ({
    HIT: { date: P(0) + .1, only: P(1) + 5.6, birth: Pe(1) - 2.4, two: P(2) + .2, candleOut: Pe(3) - .7, king: P(4) + .6, twodays: P(5) + 1.8, end: P(6) + .3, story: P(7) + .4 },
    SHOTS: [['s01night', 0], ['s01crib', P(1) + 4.6, 'dissolve'], ['s01calendar', P(2) - .3], ['s01candle', P(3) - .2], ['s01king', P(4) - .3, 'dissolve'], ['s01book', P(6) - .3, 'dissolve']],
    paper: [],
    music: [[0, P(2), 'D', 'box'], [P(2), P(4), 'Dm', 'strings'], [P(4), P(6), 'Bb', 'piano'], [P(6), 99, 'Gm', 'strings']],
    sfx: t => [['click', .3], ['paper', t.date], ['paper', t.only], ['bell', t.birth], ['paper', t.two], ['candle', t.candleOut], ['gong', t.candleOut + 1.2], ['paper', t.twodays], ['paper', t.end], ['whoosh', t.story]],
    silence: t => [t.candleOut - .05, t.candleOut + 1.3],
  }),
  S02: ({ P, Pe }) => ({
    HIT: { w1: P(2) + .5, w2: P(3), w3: P(4) + .2, forty: P(6) + .6, heir: P(10), lamp1: P(11) + 1.6, lamps: P(12) + .3 },
    SHOTS: [['s02desk', 0], ['s02books', P(2) - .3], ['s02alone', P(5) - .3, 'dissolve'], ['s02watch', P(7) - .3], ['s02heir', P(8) - .3, 'dissolve'], ['s02five', P(11) - .3, 'dissolve']],
    paper: [],
    music: [[0, P(5), 'Bb', 'piano'], [P(5), P(8), 'Gm', 'box'], [P(8), P(11), 'Eb', 'strings'], [P(11), 99, 'F', 'zither']],
    sfx: t => [['click', .6], ['paper', t.w1], ['paper', t.w2], ['paper', t.w3], ['paper', t.forty], ['paper', t.heir], ['bell', t.lamp1], ...[0, 1, 2, 3].map(i => ['tick', t.lamps + i * .55])],
  }),
  S03: ({ P, Pe }) => ({
    HIT: { card: .4, name: P(1) + .2, title: P(2) + 1.2, engage: P(3), months: P(4) + .6, snap: Pe(4) - 1.3, apart: P(6), curtain: Pe(7) - 1.8, heart: P(9) + .4 },
    SHOTS: [['s03sil', 0], ['s03letter', P(4) - .3], ['s03apart', P(5) - .3], ['s03dais', P(7) - .3, 'dissolve'], ['s03window', P(8) - .3, 'dissolve']],
    paper: [],
    music: [[0, P(3), 'Dm', 'box'], [P(3), P(7), 'Bb', 'zither'], [P(7), P(8), 'Gm', 'strings'], [P(8), 99, 'A', 'piano']],
    sfx: t => [['click', .3], ['paper', t.card], ['paper', t.name], ['paper', t.title], ['paper', t.engage], ['paper', t.months], ['snap', t.snap], ['gong', t.snap + .1], ['whoosh', t.curtain], ['thud', t.curtain + 1.3], ['bell', t.heart]],
  }),
  S04: ({ P, Pe }) => ({
    HIT: { card: .4, name: P(0) + .4, title: P(3) + .1, walk: P(4), tilt: P(6) + .4, petal1: P(9) + .8, petal2: P(10) + .1, petal3: P(10) + 1.6 },
    SHOTS: [['s04sil', 0], ['s04walk', P(4) - .3, 'dissolve'], ['s04throne', P(6) - .3], ['s04garland', P(9) - .3, 'dissolve']],
    paper: [],
    music: [[0, P(4), 'F', 'box'], [P(4), P(6), 'Bb', 'zither'], [P(6), P(9), 'Gm', 'strings'], [P(9), 99, 'Dm', 'box']],
    sfx: t => [['click', .3], ['paper', t.card], ['paper', t.name], ['paper', t.title], ['crickets', t.walk], ['petal', t.petal1], ['petal', t.petal2], ['petal', t.petal3]],
  }),
  S05: ({ P, Pe }) => ({
    tail: 3.0,
    HIT: { apart: P(1), out1: P(2) + .3, villa: P(4) + 1.2, years: P(6) + .2, date: P(6) + 1.6, dark: Pe(7) + .2 },
    SHOTS: [['s05apart', 0], ['s05villa', P(3) - .3, 'dissolve'], ['s05years', P(5) - .3, 'dissolve']],
    paper: [],
    music: [[0, P(3), 'Dm', 'zither'], [P(3), P(5), 'Bb', 'box'], [P(5), 99, 'Gm', 'strings']],
    sfx: t => [['crickets', 0], ['tick', t.out1], ['tick', t.out1 + 1], ['paper', t.villa], ['paper', t.years], ['paper', t.date], ['off', t.dark], ['gong', t.dark + 1.4]],
    silence: t => [t.dark - .05, t.dark + 1.35],
  }),
  S06: ({ P, Pe }) => ({
    HIT: { card: .4, name: P(1) + .2, father: P(2) + .3, date: P(3) + 2.2, title: P(5), stay: P(6), door: P(10) + .6 },
    SHOTS: [['s06sil', 0], ['s06wedding', P(3) - .3], ['s06beside', P(6) - .3, 'dissolve'], ['s06crib', P(8) - .3, 'dissolve']],
    paper: [],
    music: [[0, P(3), 'Eb', 'box'], [P(3), P(6), 'Bb', 'zither'], [P(6), P(8), 'Gm', 'piano'], [P(8), 99, 'Cm', 'strings']],
    sfx: t => [['click', .3], ['paper', t.card], ['paper', t.name], ['paper', t.father], ['paper', t.date], ['paper', t.title], ['bell', t.title + .2], ['door', t.door]],
  }),
  S07: ({ P, Pe }) => ({
    HIT: { card: .4, name: P(0) + .3, title: P(3), hope: P(4) + .5, crown: P(6) - .2, queen: P(6) + .6, queen2: P(7), fail: P(9) + .3, uncrown: P(11) + .2, leave: P(12) + .2, walk: P(13) },
    SHOTS: [['s07sil', 0], ['s07news', P(4) - .3], ['s07decree', P(6) - .3], ['s07loss', P(8) - .3], ['s07strip', P(10) - .3], ['s07corridor', P(13) - .3, 'dissolve']],
    paper: [],
    music: [[0, P(4), 'Cm', 'box'], [P(4), P(8), 'Eb', 'strings'], [P(8), P(13), 'Cm', 'zither'], [P(13), 99, 'Ab', 'piano']],
    sfx: t => [['click', .3], ['paper', t.card], ['paper', t.name], ['paper', t.title], ['shimmer', t.hope], ['bell', t.crown + .8], ['paper', t.queen], ['paper', t.queen2], ['off', t.fail], ['whoosh', t.uncrown], ['steps', t.leave], ['steps', t.walk + .5]],
    silence: t => [t.fail - .05, t.fail + 1.2],
  }),
  S08: ({ P, Pe }) => ({
    HIT: { card: .4, name: P(0) + 1.0, stage: P(1), year: P(1) + 1.6, title: P(2) + 3.6, hope: P(4) + .3 },
    SHOTS: [['s08sil', 0], ['s08theatre', P(1) - .3, 'dissolve'], ['s08decree', P(2) + 3.0], ['s08hope', P(3) - .3, 'dissolve']],
    paper: [],
    music: [[0, P(1), 'F', 'box'], [P(1), P(3), 'Bb', 'zither'], [P(3), 99, 'F', 'strings']],
    sfx: t => [['click', .3], ['paper', t.card], ['paper', t.name], ['whoosh', t.stage + .3], ['paper', t.year], ['paper', t.title], ['shimmer', t.hope], ['bell', t.hope + .6]],
  }),
  S09: ({ P, Pe }) => ({
    HIT: { date: .3, name: P(1) + 1.2, two: P(1) + 5.2, cal: P(2), candleOut: Pe(3) - 1.1, gone: P(3) + 1.4, mother: P(4), grow1: P(5) + 1.5, grow2: P(6) + 1.0, look: P(6) + 3.0 },
    SHOTS: [['s09night', 0], ['s09crib', P(1) - .2], ['s09calendar', P(1) + 4.8], ['s09candle', P(3) - .2], ['s09mother', P(4) - .3, 'dissolve'], ['s09grow', P(5) - .3, 'dissolve']],
    paper: [],
    music: [[0, P(1), 'Dm', 'piano'], [P(1), P(2) - .9, 'Bb', 'box'], [P(2) + .6, P(4), 'Dm', 'strings'], [P(4), P(5), 'Bb', 'zither'], [P(5), 99, 'Gm', 'box']],
    sfx: t => [['click', 1.35], ['paper', t.date + .9], ['paper', t.name], ['paper', t.two + .2], ['candle', t.candleOut], ['gong', t.candleOut + 1.5], ['paper', t.two + .7]],
    silence: t => [t.candleOut - .05, t.candleOut + 1.45],
  }),
  S10: ({ P, Pe }) => ({
    tail: 5.5,
    HIT: { show: P(0), k1: P(2), f1: P(3) + 1.4, k2: P(4), f2: P(6) + .2, k3: P(7), f3: P(8), k4: P(10), f4: P(11) + 1.6, k5: P(12), f5: P(13) + .3, king: P(14) + 1.4, pull: P(15), meet: P(18), off: Pe(19) + .6, ttl: Pe(19) + 1.7 },
    SHOTS: [['s10book', 0], ['s10five', P(15) - .3, 'dissolve'], ['s10photos', P(16) - .3, 'dissolve'], ['s10end', P(17) - .3, 'dissolve']],
    paper: [],
    music: [[0, P(2), 'Dm', 'piano'], [P(2), P(7), 'Bb', 'box'], [P(7), P(12), 'Gm', 'zither'], [P(12), P(15), 'Eb', 'box'], [P(15), P(17), 'Gm', 'strings'], [P(17), 99, 'D', 'strings']],
    sfx: t => [['tick', t.k1], ['off', t.f1], ['tick', t.k2], ['tick', t.k3], ['tick', t.k4], ['off', t.f4], ['tick', t.k5], ['bell', t.f5], ['off', t.king], ['gong', t.king + .2], ['steps', t.meet - .6], ['off', t.off], ['gong', t.ttl], ['paper', t.ttl + .1]],
    silence: t => [t.off - .05, t.ttl - .1],
    fadeOut: 2.2,
  }),
};

export function makePlan(S, A) {
  const VO = 1.0, ph = A.phrases;
  const P = i => +(VO + ph[Math.min(i, ph.length - 1)].t0).toFixed(2), Pe = i => +(VO + ph[Math.min(i, ph.length - 1)].t1).toFixed(2);
  const sp = SPEC[S]({ P, Pe });
  const DUR = +(VO + A.dur + (sp.tail ?? 2.2)).toFixed(2);
  // subtitles: one cue per phrase (long ones split at the space nearest the middle), held ≥ max(1.8 s, speech + .6 s) without overlapping
  const raw = [];
  ph.forEach((p, i) => {
    if (sp.paper.includes(i)) return;
    const a = VO + p.t0, b = VO + p.t1, words = p.text.split(' ');
    if (p.text.length > 44 && words.length > 1) {
      let best = 1, bd = 1e9, acc = 0; for (let k = 1; k < words.length; k++) { acc += words[k - 1].length + 1; const d = Math.abs(acc - p.text.length / 2); if (d < bd) { bd = d; best = k; } }
      const t1 = words.slice(0, best).join(' '), t2 = words.slice(best).join(' '), m = a + (b - a) * t1.length / p.text.length;
      raw.push({ t0: a, e: m, th: t1 }, { t0: m + .05, e: b, th: t2 });
    } else raw.push({ t0: a, e: b, th: p.text });
  });
  const cues = raw.map((c, i) => { const nx = i + 1 < raw.length ? raw[i + 1].t0 - .08 : DUR - .3; const want = Math.max(c.t0 + 1.8, c.e + .6); return { t0: +(c.t0 - .1).toFixed(2), t1: +Math.min(nx, want).toFixed(2), th: c.th }; });
  const HIT = sp.HIT;
  return { scene: S, DUR, VO_AT: VO, HIT, SHOTS: sp.SHOTS, cues, music: sp.music, sfx: sp.sfx(HIT), silence: sp.silence ? sp.silence(HIT) : null, fadeIn: .5, fadeOut: sp.fadeOut ?? .6, voice: `voice2/raw/${S}.wav`, P: ph.map(p => +(VO + p.t0).toFixed(2)), Pe: ph.map(p => +(VO + p.t1).toFixed(2)) };
}

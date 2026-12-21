// plans.js — one timeline per scene of "บิ๊กจิ๋ว", computed from the voice alignment (align/<S>.json); read by the page
// (src/main.js) and by mix.mjs. P(i) = film time the i-th phrase starts, Pe(i) = when it ends.
const SPEC = {
  S01: ({ P, Pe }) => ({
    HIT: { fog: P(0), fam: P(1) + .4, peak: P(3) + 2.6, cap: P(5) + 1.4, walk: P(6), name: P(8), surname: P(9), nick: P(11) },
    SHOTS: [['s01fog', 0], ['s01family', P(1) - .3, 'dissolve'], ['s01stairs', P(2) - .3, 'dissolve'], ['s01cap', P(4) - .2], ['s01walk', P(6) - .3, 'dissolve'], ['s01name', P(7) - .2, 'dissolve']],
    music: [[0, P(4), 'Dm', 'strings'], [P(4), P(7), 'Bb', 'piano'], [P(7), 99, 'Dm', 'brass']],
    sfx: t => [['wind', 0], ['drum', t.peak], ['thud', t.cap], ['steps', t.walk], ['gong', t.name - .1], ['hit', t.nick]],
  }),
  S02: ({ P, Pe }) => ({
    HIT: { date: P(0) + .3, year: P(1) + .2, fam: P(2) + .3, crma: P(3) + 4.8, one: P(4), march: P(5) + .2, s1: P(8), s2: P(9), s3: P(10) },
    SHOTS: [['s02date', 0], ['s02house', P(2) - .3, 'dissolve'], ['s02academy', P(3) + 4.3], ['s02march', P(5) - .3, 'dissolve'], ['s02skills', P(7) - .3]],
    music: [[0, P(2), 'F', 'box'], [P(2), P(3) + 4.3, 'Dm', 'piano'], [P(3) + 4.3, P(7), 'Bb', 'march'], [P(7), 99, 'F', 'march']],
    sfx: t => [['paper', t.date], ['paper', t.year], ['bell', t.crma], ['hit', t.one], ['steps', t.march], ['pop', t.s1], ['pop', t.s2], ['pop', t.s3]],
  }),
  S03: ({ P, Pe }) => ({
    HIT: { era: P(3), sec: P(4) + .4, pins: P(5) + .4, force: P(7) + .3, dev: P(8) + .6, isan: P(9) + 2.6, green: P(10) + .2 },
    SHOTS: [['s03map', 0], ['s03era', P(2) - .3], ['s03hills', P(4) - .3, 'dissolve'], ['s03scale', P(6) - .3, 'dissolve'], ['s03isan', P(9) - .3, 'dissolve']],
    music: [[0, P(2), 'Gm', 'strings'], [P(2), P(6), 'Dm', 'drone'], [P(6), P(9), 'Bb', 'piano'], [P(9), 99, 'F', 'zither']],
    sfx: t => [['paper', t.era], ['wind', t.sec - .5], ['pin', t.pins], ['pin', t.pins + .35], ['pin', t.pins + .7], ['thud', t.force], ['pop', t.dev], ['water', t.green]],
  }),
  S04: ({ P, Pe }) => ({
    tail: 3.0,
    HIT: { year: P(0) + 1.2, chief: P(0) + 3.6, peak: P(1) + .4, but: P(1) + 4.4 },
    SHOTS: [['s04parade', 0], ['s04peak', P(1) - .3, 'dissolve']],
    music: [[0, P(1), 'Bb', 'brass'], [P(1), P(1) + 4.4, 'F', 'brass'], [P(1) + 4.4, 99, 'Dm', 'drone']],
    sfx: t => [['drum', .3], ['hit', t.year], ['bell', t.chief], ['wind', t.peak], ['thunder', t.but]],
  }),
  S05: ({ P, Pe }) => ({
    HIT: { year: P(0) + 1.0, sign: P(0) + 2.6, gate: P(1) + .6, party: P(1) + 5.6, rally: P(2) + .5, name: P(3) + .3 },
    SHOTS: [['s05letter', 0], ['s05gate', P(1) - .3, 'dissolve'], ['s05party', P(1) + 5.2], ['s05rally', P(2) - .3, 'dissolve'], ['s05papers', P(3) - .3]],
    music: [[0, P(1), 'Dm', 'piano'], [P(1), P(1) + 5.2, 'Bb', 'strings'], [P(1) + 5.2, 99, 'F', 'march']],
    sfx: t => [['paper', t.year], ['pen', t.sign], ['steps', t.gate], ['hit', t.party], ['crowd', t.rally], ['paper', t.name], ['paper', t.name + .5], ['paper', t.name + 1]],
  }),
  S06: ({ P, Pe }) => ({
    HIT: { year: P(0) + 2.2, win: P(0) + 4.8, pm: P(1) + 3.4, peak: P(2) + .5 },
    SHOTS: [['s06ballot', 0], ['s06podium', P(1) - .3, 'dissolve'], ['s06peak', P(2) - .3, 'dissolve']],
    music: [[0, P(1), 'F', 'march'], [P(1), P(2), 'Bb', 'brass'], [P(2), 99, 'F', 'strings']],
    sfx: t => [['paper', .6], ['paper', 1.6], ['hit', t.year], ['crowd', t.win], ['bell', t.pm], ['wind', t.peak]],
  }),
  S07: ({ P, Pe }) => ({
    HIT: { dark: P(1) + .6, year: P(2) + .1, tom: P(3) + .3, drop: P(4) + .4, shake: P(5), bank: P(6) + .4, job: P(7) + .2, conf: P(8) + .4, press: P(9) + .4, crit: P(10) + .2, date: P(12) + .2, resign: P(13) + 1.0 },
    SHOTS: [['s07storm', 0], ['s07chart', P(2) - .3], ['s07shake', P(5) - .3], ['s07street', P(6) - .3, 'dissolve'], ['s07desk', P(9) - .3, 'dissolve'], ['s07date', P(11) - .2, 'dissolve'], ['s07resign', P(13) - .3]],
    music: [[0, P(2), 'Dm', 'drone'], [P(2), P(6), 'Cm', 'pulse'], [P(6), P(9), 'Gm', 'drone'], [P(9), P(11), 'Cm', 'pulse'], [P(11), 99, 'Dm', 'strings']],
    sfx: t => [['thunder', t.dark], ['hit', t.year], ['drop', t.drop], ['thunder', t.shake + .2], ['shutter', t.bank], ['shutter', t.bank + .6], ['paper', t.press], ['paper', t.crit], ['paper', t.crit + .4], ['paper', t.crit + .8], ['paper', t.date], ['pen', t.resign], ['gong', t.resign + 1.4]],
    silence: t => [t.resign - .1, t.resign + 1.3],
  }),
  S08: ({ P, Pe }) => ({
    tail: 6.0,
    HIT: { left: P(0) + .2, right: P(1) + .3, name: P(2) + .3, up: P(3) + 1.0, top: P(3) + 3.2, down: P(3) + 4.0, book: P(5), ask: P(8), end: P(9), nick: P(10), last: P(11) + .5, ttl: Pe(11) + 1.0 },
    SHOTS: [['s08two', 0], ['s08arc', P(3) - .3, 'dissolve'], ['s08book', P(4) - .3, 'dissolve'], ['s08cross', P(7) - .3, 'dissolve'], ['s08end', P(9) - .3, 'dissolve']],
    music: [[0, P(3), 'Dm', 'strings'], [P(3), P(4), 'Bb', 'piano'], [P(4), P(7), 'Gm', 'piano'], [P(7), P(9), 'Eb', 'strings'], [P(9), 99, 'Dm', 'brass']],
    sfx: t => [['steps', t.up], ['bell', t.top], ['paper', t.book], ['wind', t.ask - 1], ['gong', t.nick], ['hit', t.ttl]],
    fadeOut: 2.6,
  }),
};

// split a subtitle into pieces of at most `max` characters at spaces, as evenly as possible
function pieces(text, max = 40) {
  const W = text.replace(/ ๆ/g, '\u00a0ๆ').split(' ');
  if (text.length <= max || W.length < 2) return [text];
  const n = Math.ceil(text.length / max);
  // a break before word k is bad when it strands a number or splits "ปี พ.ศ. 2529"-style units
  const bad = k => /^[0-9“"ๆ]/.test(W[k]) || /^(พ\.ศ\.|ปี|วันที่|คนที่|รุ่นที่)$/.test(W[k - 1]) || /(ปี|ที่)$/.test(W[k - 1]);
  let best = null;
  const rec = (start, left, cuts) => {
    if (left === 1) { const all = [...cuts, W.length]; let prev = 0, worst = 0, pen = 0; for (const c of all) { worst = Math.max(worst, W.slice(prev, c).join(' ').length); prev = c; } for (const c of cuts) if (bad(c)) pen += 30; const sc = worst + pen; if (!best || sc < best.sc) best = { sc, all }; return; }
    for (let k = start + 1; k <= W.length - left + 1; k++) rec(k, left - 1, [...cuts, k]);
  };
  rec(0, Math.min(n, W.length), []);
  let prev = 0; return best.all.map(c => { const q = W.slice(prev, c).join(' '); prev = c; return q; });
}

export function makePlan(S, A) {
  const VO = 1.0, ph = A.phrases;
  const P = i => +(VO + ph[Math.min(i, ph.length - 1)].t0).toFixed(2), Pe = i => +(VO + ph[Math.min(i, ph.length - 1)].t1).toFixed(2);
  const sp = SPEC[S]({ P, Pe });
  const DUR = +(VO + A.dur + (sp.tail ?? 2.2)).toFixed(2);
  const raw = [];
  ph.forEach(p => {
    const a = VO + p.t0, b = VO + p.t1, parts = pieces(p.text), tot = parts.reduce((s, q) => s + q.length, 0);
    let t = a; parts.forEach(q => { const e = t + (b - a) * q.length / tot; raw.push({ t0: t, e, th: q }); t = e + .03; });
  });
  const cues = raw.map((c, i) => { const nx = i + 1 < raw.length ? raw[i + 1].t0 - .08 : DUR - .3; const want = Math.max(c.t0 + 1.4, c.e + .5); return { t0: +(c.t0 - .1).toFixed(2), t1: +Math.min(nx, want).toFixed(2), th: c.th }; });
  const HIT = sp.HIT;
  return { scene: S, DUR, VO_AT: VO, HIT, SHOTS: sp.SHOTS, cues, music: sp.music, sfx: sp.sfx(HIT), silence: sp.silence ? sp.silence(HIT) : null, fadeIn: .5, fadeOut: sp.fadeOut ?? .6, P: ph.map(p => +(VO + p.t0).toFixed(2)), Pe: ph.map(p => +(VO + p.t1).toFixed(2)) };
}

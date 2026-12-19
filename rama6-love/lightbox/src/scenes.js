// scenes: S02–S10 shots (and S01's, re-exported). Each export: build(E) → shot. E = { H: hits, T0, T1, DUR }.
// Respect rule: people are cut-paper silhouettes from behind; no faces. Symbols carry the story.
import * as THREE from 'three';
import { sheet } from './paper.js';
import { lerp, clamp, ss, seg, eio, eo, mulberry, TAU } from './lib.js';
import { PAPER, tint, cut, flick, glowDisc, strip, kanok, kanokRow, hall, hallWindows, archPath, tree, palm, semaWall, cradle, kingBody, kingHead } from './kit.js';
import { womanBack, girlBack, lantern, lanternBody, umbrella9, throne, desk, deskGlow, proscenium, curtains, villa, villaGlow, garland, petal, crown, trayConch, portrait, lotus, thread } from './motifs.js';
import { set } from './builders.js';
import * as S01 from './s01.js';
export { night, room, king, title } from './s01.js';

// ——— ladders and lights ———
const WARM = ['#e3b277', '#c08450', '#94562e', '#5a3420', '#1e0e08'], COLD = ['#5a76b0', '#3c5288', '#2a3c70', '#1a2650', '#060a1a'], NIGHT = ['#6a86c2', '#3f5a92', '#22305c', '#0b1230'];
const NIGHTSKY = [[0, '#040820'], [.5, '#0c1838'], [1, '#22386a']];
const LW = (p = [0, -.02, -.1]) => ({ light: p, lightR: .2, lightCol: '#ffcf86', key: 1.2, keyCol: '#ffe2b8', amb: .25, ambCol: '#8a6a50', floor: .35, keyPos: [-.04, .3, .3], keyTarget: [0, -.03, -.09], keyAngle: 1.0 });
const LC = (p = [0, .04, -.12]) => ({ light: p, lightR: .16, lightCol: '#9fb6e8', key: .9, keyCol: '#b8c8ff', amb: .2, ambCol: '#4a5c98', floor: .28, keyPos: [.04, .3, .3], keyTarget: [0, -.03, -.09], keyAngle: 1.0 });
const L2C = p => ({ lightCol: '#86a2e0', keyCol: '#b8c8ff', key: .8, ambCol: '#3a4a88', lightR: .15, ...(p ? { light: p } : {}) });
const L2W = p => ({ lightCol: '#ffcf86', keyCol: '#ffe2b8', key: 1.2, ambCol: '#8a6a50', lightR: .2, ...(p ? { light: p } : {}) });
const FLOOR = -.128;

// ——— layer factories ———
const FIG = { king: x => { kingBody(x); x.translate(0, .1335); kingHead(x); }, woman: x => womanBack(x), womanBaby: x => womanBack(x, { baby: true }), girl: x => girlBack(x) };
function fig(kind, name, pos, tintHex, o = {}) { return { name, z: pos[2], w: .1, h: .2, ay: -.095, ppm: 9000, trans: o.trans ?? .05, tint: tintHex, tint2: o.tint2, pos, scale: o.scale, shadow: o.shadow, draw: x => { x.translate(0, -.095); FIG[kind](x); } }; }
function lanternL(name, pos, s, tintHex = '#2a1a10', o = {}) { return { name, z: pos[2], w: s * 1.2, h: s * 4.4, ppm: 12000, trans: .1, glow: o.glow ?? 2.8, glowCol: o.col || '#ffbe68', tint: tintHex, tint2: o.tint2, pos, shadow: o.shadow ?? true, draw: x => { x.translate(0, -s * .8); lantern(x, s); }, glowDraw: g => { g.translate(0, -s * .8); lanternBody(g, s); g.fill(); } }; }
function windowsWall(W, o = {}) {
  return { name: 'wall', z: -.132, trans: .8, ppm: 3000, tint: o.tint || WARM[0], tint2: o.tint2, draw: x => { x.fillRect(-.5, -.3, 1, .6); cut(x, () => { for (const w of W) { archPath(x, w.x, w.y, w.w, w.h); x.fill(); } });
    x.lineWidth = .003; for (const w of W) { x.beginPath(); x.moveTo(w.x, w.y); x.lineTo(w.x, w.y + w.h * .96); x.moveTo(w.x - w.w / 2, w.y + w.h * .42); x.lineTo(w.x + w.w / 2, w.y + w.h * .42); x.stroke(); }
    o.extra?.(x); } };
}
const band = (o = {}) => ({ name: 'pat', z: -.12, trans: .6, ppm: 3000, tint: o.tint || WARM[1], tint2: o.tint2, draw: x => { x.fillRect(-.5, .118, 1, .01); kanokRow(x, -.5, .5, .128, .02); x.fillRect(-.5, -.115, 1, .008); kanokRow(x, -.5, .5, -.115, .014, true); o.extra?.(x); } });
const floorL = (o = {}) => ({ name: 'front', z: -.035, trans: .05, ppm: 2800, tint: o.tint || WARM[4], tint2: o.tint2, draw: x => { x.fillRect(-.5, -.3, 1, .168); o.extra?.(x); } });
const drape = (sx, o = {}) => x => { x.beginPath(); x.moveTo(sx * .5, .3); x.lineTo(sx * .3, .3); x.quadraticCurveTo(sx * .34, .1, sx * .38, -.13); x.lineTo(sx * .5, -.13); x.closePath(); x.fill(); };
const T = (s, size = .014, dy = -.001) => [[s, size, dy]];
const glowK = (m, k) => { m.material.userData.u.uGlowLit.value = k; };
const cam2 = (E, a, b) => [[E.T0, a], [E.T1 + .6, b]];
const sky = (stops = NIGHTSKY, stars = 240) => ({ stops, stars });

// ——— the name card: the woman at a lit arch, her name in paper, five small lanterns (hers lit) ———
function card(E, o) {
  const H = E.H, CW = .56, CH = .33;
  const lamps = [0, 1, 2, 3, 4].map(i => lanternL('l' + i, [-.12 + i * .06, .112, -.07], .013, '#2a1608'));
  return set(E, {
    light: { ...LW([.1, .0, -.12]), lightR: .22 },
    layers: [
      { name: 'back', w: CW, h: CH, z: -.145, trans: .9, ppm: 2600, tint: o.back, draw: x => { x.fillRect(-CW / 2, -CH / 2, CW, CH); } },
      { name: 'border', w: CW, h: CH, z: -.125, trans: .6, ppm: 3200, tint: '#b0704a', draw: x => { x.fillRect(-CW / 2, -CH / 2, CW, CH); cut(x, () => { x.beginPath(); x.roundRect(-CW / 2 + .03, -CH / 2 + .03, CW - .06, CH - .06, .01); x.fill(); }); kanokRow(x, -CW / 2 + .03, CW / 2 - .03, -CH / 2 + .03, .016); } },
      { name: 'arch', w: CW, h: CH, z: -.105, trans: .35, ppm: 3200, tint: '#6a3424', draw: x => { x.fillRect(-CW / 2, -CH / 2, CW, CH);
        cut(x, () => { x.beginPath(); x.moveTo(.0, -CH / 2); x.lineTo(.0, .0); x.quadraticCurveTo(.0, .07, .06, .085); x.quadraticCurveTo(.09, .09, .11, .12); x.quadraticCurveTo(.13, .09, .16, .085); x.quadraticCurveTo(.22, .07, .22, .0); x.lineTo(.22, -CH / 2); x.closePath(); x.fill(); x.fillRect(-.25, -.14, .23, .26); }); } },
      fig('woman', 'her', [.11, -.13, -.09], '#24120a', { scale: 1.12 }),
      { name: 'front', w: CW, h: CH, z: -.055, trans: .05, ppm: 2800, tint: '#1e0e08', draw: x => { x.fillRect(-CW / 2, -CH / 2, CW, .035); for (const sx of [-1, 1]) { x.beginPath(); x.moveTo(sx * CW / 2, CH / 2); x.lineTo(sx * .17, CH / 2); x.quadraticCurveTo(sx * .23, .12, sx * CW / 2, .06); x.closePath(); x.fill(); } } },
      ...lamps,
    ],
    strips: [
      { name: 'head', w: .11, h: .026, x: -.215, y: .066, z: -.075, lines: T(`หญิงคนที่ ${o.n}`, .012), bg: '#e9d9b8', fg: '#3a2210', rule: '#a08050', glow: .15, at: H.card, dur: .8 },
      { name: 'name', w: .2, h: .034, x: -.215, y: .026, z: -.075, lines: T(o.name, o.nameSize ?? .0135), at: H.name, dur: 1.1 },
      ...(o.title ? [{ name: 'title', w: .2, h: o.title.length > 1 ? .044 : .03, x: -.215, y: o.title.length > 1 ? -.018 : -.012, z: -.075, lines: o.title.length > 1 ? [[o.title[0], .0105, .0095], [o.title[1], .0122, -.009]] : T(o.title[0], .012), at: o.titleAt ?? H.title, dur: 1.1, glow: 1.3 }] : []),
    ],
    cam: cam2(E, [0, 0, .44, 0, 0, -.09], [0, -.003, .41, 0, -.006, -.09]),
    focus: -.09, aper: 6,
    update(t, R) { lamps.forEach((l, i) => glowK(R['l' + i], (i === o.n - 1 ? ss(seg(t, H.card + .2, H.card + .8)) * flick(t + i) : i < o.n - 1 ? .35 : 0))); },
  });
}
export const s03card = E => card(E, { n: 1, back: '#efc4a8', name: 'หม่อมเจ้าวรรณวิมล วรวรรณ', title: ['พระวรกัญญาปทาน', 'พระองค์เจ้าวัลลภาเทวี'] });
export const s04card = E => card(E, { n: 2, back: '#e6d8a8', name: 'หม่อมเจ้าวรรณพิมล วรวรรณ', title: ['พระนางเธอลักษมีลาวัณ'] });
export const s06card = E => card(E, { n: 3, back: '#f0c890', name: 'คุณเปรื่อง สุจริตกุล', title: ['ธิดาเจ้าพระยาสุธรรมมนตรี'], titleAt: E.H.father });
export const s07card = E => card(E, { n: 4, back: '#d8c0e0', name: 'คุณประไพ สุจริตกุล', title: ['พระอินทราณี'] });
export const s08card = E => card(E, { n: 5, back: '#f2b890', name: 'คุณเครือแก้ว อภัยวงศ์' });

// ═════════════ S02 · the King of letters and the stage; the years pass; the throne waits for an heir; five lanterns ═════════════
function study(E, o = {}) {
  const H = E.H, DX = .065;
  const lampPos = [DX + .042, FLOOR + .082, -.09];
  return set(E, {
    light: LW([lampPos[0], lampPos[1], -.1]), sky: sky(), moon: { r: .013, x: -.02, y: .06, z: -.15 },
    layers: [
      windowsWall([{ x: -.05, y: -.07, w: .1, h: .17 }]),
      band({ extra: x => { for (const cx of [-.25, .2]) { x.lineWidth = .0018; x.beginPath(); x.moveTo(cx - .05, .118); x.quadraticCurveTo(cx, .085, cx + .05, .118); x.stroke(); } } }),
      { name: 'shelf', z: -.11, trans: .45, ppm: 3200, tint: WARM[2], draw: x => {
        x.fillRect(-.33, FLOOR, .012, .2); x.fillRect(-.17, FLOOR, .012, .2); const R = mulberry(7);
        for (let r = 0; r < 4; r++) { const y = FLOOR + .01 + r * .048; x.fillRect(-.33, y, .17, .004); for (let u = -.325; u < -.165;) { const w = .005 + R() * .005, h = .025 + R() * .015; x.fillRect(u, y + .004, w, h); u += w + .0012; } }
        x.save(); x.translate(.24, FLOOR + .07); x.fillRect(-.05, -.07, .1, .07); proscenium(x, .1, .08); x.restore(); } },
      { name: 'desk', z: -.095, trans: .2, ppm: 7000, glow: 2.4, glowCol: '#ffc070', tint: WARM[3], w: .2, h: .14, pos: [DX, FLOOR + .07, -.095], draw: x => { x.translate(0, -.07); desk(x, .12); }, glowDraw: g => { g.translate(0, -.07); deskGlow(g, .12); } },
      fig('king', 'king', [-.045, FLOOR, -.075], '#1a0e08'),
      ...(o.woman ? [fig('woman', 'her', [.13, FLOOR - .01, -.06], '#170b06', { scale: 1.08 })] : []),
      floorL({ extra: x => { x.beginPath(); x.moveTo(-.5, .3); x.lineTo(-.3, .3); x.quadraticCurveTo(-.36, .2, -.5, .14); x.closePath(); x.fill(); } }),
    ],
    glows: [{ name: 'halo', r: .05, col: '#ffb860', pos: lampPos, k: .8 }, ...(o.woman ? [{ name: 'hand', r: .035, col: '#ffc070', pos: [.152, FLOOR + .085, -.058], k: .7 }] : [])],
    strips: o.strips || [],
    cool: o.cool, light2: o.cool ? L2C([-.05, .04, -.13]) : undefined,
    cam: cam2(E, [0, 0, .5, 0, -.01, -.1], [.01, -.005, .44, .01, -.015, -.1]),
    focus: -.08,
    update(t, R) { R.halo.userData.set(.8 * flick(t)); glowK(R.desk, flick(t + .3)); if (R.hand) R.hand.userData.set(.7 * flick(t + 1.7)); },
  });
}
export const s02study = E => study(E, { strips: [
  { name: 'w1', w: .1, h: .028, x: -.215, y: .098, z: -.06, lines: T('วรรณกรรม', .013), at: E.H.w1, dur: .8 },
  { name: 'w2', w: .07, h: .028, x: -.108, y: .098, z: -.06, lines: T('ศิลปะ', .013), at: E.H.w2, dur: .6 },
  { name: 'w3', w: .09, h: .028, x: -.031, y: .098, z: -.06, lines: T('การละคร', .013), at: E.H.w3, dur: .7 }] });

function throneHall(E, o = {}) {
  return set(E, {
    light: LW([0, .04, -.12]), light2: L2C([0, .06, -.13]), sky: sky(), moon: { r: .012, x: .2, y: .06, z: -.15 },
    layers: [
      windowsWall([{ x: -.2, y: -.08, w: .07, h: .19 }, { x: .2, y: -.08, w: .07, h: .19 }], { tint2: COLD[0], extra: x => { x.lineWidth = .002; x.beginPath(); x.arc(0, -.02, .1, Math.PI, 0, true); x.stroke(); } }),
      band({ tint2: COLD[1] }),
      { name: 'cols', z: -.112, trans: .45, ppm: 3000, tint: WARM[2], tint2: COLD[2], draw: x => { for (const cx of [-.29, -.11, .11, .29]) { x.fillRect(cx - .01, FLOOR, .02, .24); for (let k = 0; k < 3; k++) { kanok(x, cx - .003, .11 + k * .006, .012 - k * .002, -1); kanok(x, cx + .003, .11 + k * .006, .012 - k * .002, 1); } } } },
      { name: 'throne', z: -.095, trans: .25, ppm: 6000, tint: WARM[3], tint2: COLD[3], w: .3, h: .3, pos: [0, FLOOR, -.095], ay: -.15, draw: x => { x.translate(0, -.15); throne(x, .17); } },
      ...(o.extraLayers || []),
      floorL({ tint2: COLD[4], extra: x => { x.beginPath(); x.moveTo(-.04, -.132); x.lineTo(.04, -.132); x.lineTo(.14, -.3); x.lineTo(-.14, -.3); x.fill(); } }),
    ],
    strips: o.strips || [],
    cool: o.cool, cam: o.cam || cam2(E, [0, 0, .5, 0, -.005, -.1], [0, -.004, .45, 0, -.008, -.1]), focus: -.095,
    update(t, R) { R.sky.material.color.setScalar(lerp(1.4, .8, clamp(o.cool ? o.cool(t) : 0))); },
  });
}
export const s02years = E => throneHall(E, { cool: t => .5 - .5 * Math.cos(TAU * (t - E.T0) / 3.4), strips: [{ name: 'forty', w: .2, h: .03, x: -.1, y: .098, z: -.06, lines: T('พระชนมายุใกล้ 40 พรรษา', .0125), at: E.H.forty, dur: 1 }] });

export function s02heir(E) {
  const H = E.H;
  return set(E, {
    light: LC([0, .1, -.12]),
    layers: [
      { name: 'wall', z: -.132, trans: .75, ppm: 3000, tint: COLD[0], draw: x => { x.fillRect(-.5, -.3, 1, .7); x.lineWidth = .003; x.beginPath(); x.moveTo(-.16, -.13); x.lineTo(-.16, .15); x.quadraticCurveTo(-.16, .24, 0, .29); x.quadraticCurveTo(.16, .24, .16, .15); x.lineTo(.16, -.13); x.stroke(); kanokRow(x, -.5, .5, .32, .02, true); } },
      { name: 'umb', z: -.105, trans: .45, ppm: 4200, tint: COLD[1], w: .4, h: .4, pos: [0, FLOOR, -.105], ay: -.2, draw: x => { x.translate(0, -.2); umbrella9(x, .36); } },
      { name: 'crad', z: -.085, trans: .3, ppm: 7000, tint: COLD[3], w: .2, h: .16, pos: [0, FLOOR, -.085], ay: -.07, draw: x => { x.translate(0, -.07); cradle(x, .1, false); } },
      floorL({ tint: COLD[4], extra: x => { for (const sx of [-1, 1]) drape(sx)(x); } }),
    ],
    glows: [{ name: 'pool', r: .1, col: '#a8c0f0', pos: [0, FLOOR + .03, -.08], k: .45 }],
    strips: [{ name: 'heir', w: .16, h: .03, x: -.22, y: .02, z: -.06, lines: T('สืบสายพระราชวงศ์', .0125), at: H.heir, dur: 1 }],
    cam: cam2(E, [0, .09, .5, 0, .13, -.1], [0, .0, .5, 0, -.02, -.1]), focus: -.095, grade: () => ({ sat: .9 }),
  });
}
function gallery(E, o) {
  const N = o.lx.length;
  return set(E, {
    light: { ...LC([0, .05, -.13]), lightCol: '#7f96cc', key: .55, amb: .14 }, sky: sky(),
    layers: [
      { name: 'arches', z: -.132, w: 1.4, trans: .6, ppm: 2400, tint: '#2c3f74', draw: x => { x.fillRect(-.7, -.3, 1.4, .6); cut(x, () => { for (let u = -.66; u < .7; u += .12) { archPath(x, u, -.06, .07, .16); x.fill(); } }); } },
      { name: 'cols', z: -.115, w: 1.4, trans: .35, ppm: 2400, tint: '#1c2a58', draw: x => { for (let u = -.72; u < .72; u += .12) x.fillRect(u - .008, FLOOR, .016, .26); x.fillRect(-.7, .12, 1.4, .02); kanokRow(x, -.7, .7, .14, .016); } },
      ...o.lx.map((lx, i) => lanternL('L' + i, [lx, o.ly?.[i] ?? .035, i % 2 ? -.088 : -.1], o.s?.[i] ?? .026, '#120a06')),
      ...(o.extraLayers || []),
      { name: 'front', z: -.04, w: 1.4, trans: .05, ppm: 2400, tint: '#04060f', draw: x => { x.fillRect(-.7, -.3, 1.4, .17); for (let u = -.66; u < .7; u += .24) { x.beginPath(); x.moveTo(u - .05, -.132); x.quadraticCurveTo(u, -.122, u + .05, -.132); x.fill(); } } },
    ],
    glows: o.lx.map((lx, i) => ({ name: 'G' + i, r: .055 * (o.s?.[i] ?? .026) / .026, col: '#ffb860', pos: [lx, (o.ly?.[i] ?? .035) - .003, (i % 2 ? -.088 : -.1) + .002], k: 0 })),
    strips: o.strips || [], camEase: o.camEase, cam: o.cam, focus: -.095,
    update(t, R, S, U) { let sum = 0; for (let i = 0; i < N; i++) { const k = o.k(i, t); glowK(R['L' + i], k * flick(t + i * 1.3)); R['G' + i].userData.set(.8 * k * flick(t + i * 1.3)); sum += k; }
      U.uLightCol.value.set('#7f96cc').lerp(new THREE.Color('#ffc880'), clamp(sum / N)); o.update?.(t, R, S, U); },
  });
}
export const s02lanterns = E => gallery(E, { lx: [-.2, -.1, 0, .1, .2], k: (i, t) => ss(seg(t, i === 0 ? E.H.lamp1 : E.H.lamps + (i - 1) * .55, (i === 0 ? E.H.lamp1 : E.H.lamps + (i - 1) * .55) + .5)),
  cam: cam2(E, [-.06, 0, .5, -.06, -.005, -.1], [.04, 0, .5, .04, -.005, -.1]) });

// ═════════════ S03 · the first woman: engagement, the thread, the dais left empty, the heart elsewhere ═════════════
export function s03thread(E) {
  const H = E.H, TY = FLOOR + .06;
  const half = (name, sx) => ({ name, z: -.07, w: .13, h: .04, ax: -sx * .065, ppm: 9000, trans: .35, tint: '#c89a50', shadow: false, pos: [sx * -.1, TY, -.07],
    draw: x => { x.lineWidth = .0014; x.lineCap = 'round'; x.beginPath(); x.moveTo(-sx * .065, 0); x.quadraticCurveTo(-sx * .01, -.009, sx * .036, -.006); x.stroke(); } });
  return set(E, {
    light: LW([0, .02, -.11]), light2: L2C([0, .03, -.12]), sky: sky(), moon: { r: .012, x: .0, y: .06, z: -.15 },
    layers: [
      windowsWall([{ x: -.13, y: -.07, w: .08, h: .16 }, { x: .13, y: -.07, w: .08, h: .16 }], { tint2: COLD[0] }),
      band({ tint2: COLD[1] }),
      fig('king', 'king', [-.1, FLOOR, -.08], '#1a0e08', { tint2: '#060a1a' }),
      fig('woman', 'her', [.1, FLOOR, -.08], '#1a0e08', { tint2: '#060a1a' }),
      half('tl', 1), half('tr', -1),
      floorL({ tint2: COLD[4] }),
    ],
    strips: [
      { name: 'eng', w: .12, h: .028, x: -.06, y: .1, z: -.06, lines: T('ประกาศหมั้น', .013), at: H.engage, dur: .8, out: H.snap - .3 },
      { name: 'mon', w: .1, h: .024, x: -.05, y: .07, z: -.06, lines: T('ราว 8 เดือน', .011), at: H.months, dur: .8, out: H.snap - .3 },
      { name: 'off', w: .11, h: .03, x: -.055, y: .1, z: -.06, lines: T('ถอนหมั้น', .014), fg: '#f0a080', at: H.snap + .15, dur: .7 },
    ],
    cool: t => ss(seg(t, H.snap, H.snap + 2.2)),
    cam: cam2(E, [0, 0, .5, 0, -.01, -.1], [0, 0, .46, 0, -.012, -.1]), focus: -.08,
    update(t, R) {
      const sn = eo(seg(t, H.snap, H.snap + .7));
      R.tl.rotation.z = -1.15 * sn; R.tr.rotation.z = 1.15 * sn;
      const ap = eio(seg(t, H.apart, H.apart + 2.5)); R.king.position.x = -.1 - .05 * ap; R.her.position.x = .1 + .05 * ap;
      R.tl.position.x = -.1 - .05 * ap; R.tr.position.x = .1 + .05 * ap;
    },
  });
}
export function s03dais(E) {
  const H = E.H;
  const curt = sx => ({ name: 'c' + (sx > 0 ? 'r' : 'l'), z: .05, w: .22, h: .32, ppm: 2200, trans: .12, tint: '#3a1a12', shadow: false, recv: false, pos: [sx * .34, 0, .05], draw: x => { x.fillRect(-.11, -.16, .22, .32); cut(x, () => { x.lineWidth = .0012; for (let i = -4; i <= 4; i++) { x.beginPath(); x.moveTo(i * .022, -.16); x.quadraticCurveTo(i * .022 + .006, 0, i * .022, .16); x.stroke(); } }); } });
  return set(E, {
    light: LW([0, .0, -.11]), light2: L2C([0, .02, -.12]),
    layers: [
      windowsWall([], { tint2: COLD[0], extra: x => { x.lineWidth = .002; for (let i = -3; i <= 3; i++) x.strokeRect(i * .1 - .04, -.1, .08, .18); } }),
      band({ tint2: COLD[1], extra: x => { for (const sx of [-1, 1]) { x.save(); x.translate(sx * .08, .118); garland(x, .1); x.restore(); } } }),
      { name: 'dais', z: -.095, trans: .25, ppm: 5000, tint: WARM[3], tint2: COLD[3], draw: x => { x.fillRect(-.16, FLOOR, .32, .02); x.fillRect(-.13, FLOOR + .02, .26, .012);
        for (const sx of [-1, 1]) { x.beginPath(); x.roundRect(sx * .065 - .035, FLOOR + .032, .07, .016, .006); x.fill(); x.fillRect(sx * .14 - .002, FLOOR + .02, .004, .06); x.fillRect(sx * .14 - .006, FLOOR + .08, .012, .004); x.fillRect(sx * .14 - .0025, FLOOR + .084, .005, .018); }
        x.save(); x.translate(0, FLOOR + .032); trayConch(x, .07); x.restore(); } },
      floorL({ tint2: COLD[4] }),
      curt(-1), curt(1),
    ],
    cool: t => ss(seg(t, E.T0 + 1, E.T1)),
    cam: cam2(E, [0, 0, .47, 0, -.03, -.1], [0, 0, .43, 0, -.04, -.1]), focus: -.095,
    update(t, R) { const c = eio(seg(t, H.curtain, H.curtain + 1.3)); R.cl.position.x = -lerp(.34, .11, c); R.cr.position.x = lerp(.34, .11, c); },
  });
}
function kingWindow(E, o = {}) {
  const WX = o.wx ?? -.04;
  return set(E, {
    light: LC([WX, .06, -.13]), sky: sky(),
    moon: { r: .014, x: WX + .03, y: .085, z: -.152 },
    layers: [
      { name: 'farpal', z: -.145, trans: .8, ppm: 3000, tint: '#4a64a0', glow: 3, glowCol: '#ffbe68', draw: x => { x.fillRect(-.5, -.3, 1, .26); x.save(); x.translate(WX + .01, -.04); x.scale(.5, .5); hall(x, 0, 0, .17, .22, { win: 5 }); x.restore(); },
        glowDraw: g => { g.save(); g.translate(WX + .01, -.04); g.scale(.5, .5); hallWindows(g, 0, 0, .17, .22, { win: 5, hot: 2, dim: 0 }); g.restore(); } },
      windowsWall([{ x: WX, y: -.085, w: .13, h: .22 }], { tint: COLD[0] }),
      { name: 'cols', z: -.115, trans: .45, ppm: 3000, tint: COLD[2], draw: x => { for (const cx of [WX - .14, WX + .14]) x.fillRect(cx - .011, FLOOR, .022, .26); } },
      ...(o.noKing ? [] : [fig('king', 'king', [WX + .005, FLOOR, -.07], '#060a1a')]),
      ...(o.layers || []),
      floorL({ tint: COLD[4], extra: x => { for (const sx of [-1, 1]) drape(sx)(x); } }),
    ],
    cam: cam2(E, [WX, 0, .48, WX, -.01, -.1], [WX, .0, .42, WX, -.004, -.1]), focus: -.075,
    update(t, R) { glowK(R.farpal, o.hot != null ? ss(seg(t, o.hot, o.hot + .8)) * flick(t) : 0); o.update?.(t, R); },
    grade: () => ({ sat: .92 }),
  });
}
export const s03window = E => kingWindow(E, { hot: E.H.heart });

// ═════════════ S04 · the second woman: a garden at night, walking together; the throne looms; petals fall ═════════════
function garden(E, o) {
  const cold = !!o.cold;
  return set(E, {
    light: { ...LC([.12, .07, -.13]), lightCol: cold ? '#8aa0d8' : '#b8c8f0' }, sky: sky(), moon: { r: .02, x: .12, y: .075, z: -.15 },
    layers: [
      { name: 'far', z: -.13, w: 1.1, trans: .85, ppm: 2400, tint: NIGHT[0], draw: x => { x.fillRect(-.55, -.3, 1.1, .26); const R = mulberry(5); for (let u = -.55; u < .55; u += .02 + R() * .02) { x.beginPath(); x.arc(u, -.04, .012 + R() * .016, 0, TAU); x.fill(); } } },
      { name: 'sala', z: -.115, w: 1.1, trans: .5, ppm: 3200, tint: NIGHT[1], glow: 2.4, glowCol: '#ffbe68', draw: x => { x.fillRect(-.55, -.3, 1.1, .21); hall(x, .2, -.09, .1, .12, { win: 3, tiers: 2 }); tree(x, -.25, -.09, .05, 4); palm(x, -.1, -.09, .12, .15); },
        glowDraw: g => hallWindows(g, .2, -.09, .1, .12, { win: 3, hot: 1, dim: .4 }) },
      { name: 'pond', z: -.1, w: 1.1, trans: .3, ppm: 3400, tint: NIGHT[2], draw: x => { x.fillRect(-.55, -.3, 1.1, .185); lotus(x, -.5, .5, -.115, .02, 3); } },
      ...o.figs,
      { name: 'branch', z: -.06, w: 1.1, trans: .08, ppm: 2400, tint: '#0a1028', draw: x => { x.lineWidth = .007; x.lineCap = 'round'; x.beginPath(); x.moveTo(-.55, .18); x.quadraticCurveTo(-.35, .13, -.15, .15); x.stroke(); const R = mulberry(9); for (let i = 0; i < 22; i++) { x.beginPath(); x.ellipse(-.52 + i * .017, .16 - .01 * Math.sin(i), .009, .004, .4 + i * .3, 0, TAU); x.fill(); } } },
      lanternL('h1', [-.3, .09, -.062], .016, '#120a06'), lanternL('h2', [-.2, .1, -.062], .014, '#120a06'),
      { name: 'grass', z: -.04, w: 1.1, trans: .06, ppm: 2400, tint: NIGHT[3], draw: x => { x.beginPath(); x.moveTo(-.55, -.3); for (let u = -.55; u <= .55; u += .005) x.lineTo(u, -.135 + .006 * Math.sin(u * 40) + .01 * Math.sin(u * 9)); x.lineTo(.55, -.3); x.closePath(); x.fill(); } },
    ],
    glows: [...[0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => ({ name: 'ff' + i, r: .006, col: '#d8f070', pos: [0, 0, -.07], k: 0 })), { name: 'hg1', r: .03, col: '#ffb860', pos: [-.3, .09, -.06], k: 0 }, { name: 'hg2', r: .028, col: '#ffb860', pos: [-.2, .1, -.06], k: 0 }],
    cam: o.cam, camEase: o.camEase, focus: -.085,
    update(t, R) {
      for (let i = 0; i < 9; i++) { const ph = i * 1.7; R['ff' + i].position.set(-.3 + i * .07 + .02 * Math.sin(t * .4 + ph), -.06 + .04 * Math.sin(t * .3 + ph * 1.3), -.07 - (i % 3) * .01); R['ff' + i].userData.set((cold ? .25 : .9) * (.5 + .5 * Math.sin(t * 1.6 + ph))); }
      for (const [n, g] of [['h1', 'hg1'], ['h2', 'hg2']]) { const k = o.hang ? o.hang(n, t) : 1; glowK(R[n], k * flick(t + (n === 'h1' ? 0 : 2))); R[g].userData.set(.7 * k * flick(t)); }
      o.update?.(t, R);
    },
  });
}
export const s04garden = E => garden(E, {
  figs: [fig('king', 'king', [-.05, FLOOR + .005, -.082], '#060a1a', { scale: .92 }), fig('woman', 'her', [-.02, FLOOR + .005, -.082], '#060a1a', { scale: .92 })],
  cam: cam2(E, [-.04, 0, .5, -.04, -.01, -.1], [.04, 0, .47, .04, -.01, -.1]),
  update(t, R) { const w = (t - E.T0) * .011; R.king.position.x = -.05 + w; R.her.position.x = -.02 + w; R.king.position.y = FLOOR + .005 + .0012 * Math.abs(Math.sin(t * 3.2)); R.her.position.y = FLOOR + .005 + .0012 * Math.abs(Math.sin(t * 3.2 + 1.3)); },
});
export function s04looming(E) {
  return set(E, {
    light: { ...LC([0, .25, -.13]), lightCol: '#a8b8e0' }, sky: { stops: [[0, '#0a1430'], [1, '#2a3e70']], stars: 200, h: 1.1 }, moon: { r: .018, x: .2, y: .33, z: -.15 },
    layers: [
      { name: 'throne', z: -.115, w: .9, h: 1.0, trans: .4, ppm: 2400, tint: '#2a3c70', pos: [0, -.12, -.115], ay: -.5, draw: x => { x.translate(0, -.5); x.save(); x.translate(-.12, 0); umbrella9(x, .62); x.restore(); throne(x, .42); x.save(); x.translate(.12, 0); umbrella9(x, .62); x.restore(); x.fillRect(-.45, -.01, .9, .02); } },
      { name: 'pond', z: -.09, w: 1.0, trans: .25, ppm: 3000, tint: NIGHT[2], draw: x => { x.fillRect(-.5, -.3, 1, .16); lotus(x, -.5, .5, -.14, .015, 6); } },
      fig('king', 'king', [-.012, -.14, -.075], '#060a1a', { scale: .5 }), fig('woman', 'her', [.008, -.14, -.075], '#060a1a', { scale: .5 }),
      { name: 'grass', z: -.045, w: 1.0, trans: .05, ppm: 2400, tint: NIGHT[3], draw: x => { x.beginPath(); x.moveTo(-.5, -.3); for (let u = -.5; u <= .5; u += .005) x.lineTo(u, -.16 + .006 * Math.sin(u * 40)); x.lineTo(.5, -.3); x.closePath(); x.fill(); } },
    ],
    cam: cam2(E, [0, -.08, .5, 0, -.1, -.1], [0, .12, .58, 0, .16, -.1]), focus: t => lerp(-.075, -.115, eio(seg(t, E.T0 + 1, E.T1))),
  });
}
export function s04garland(E) {
  const H = E.H, G = [0, .095, -.08];
  const pet = (i, x0) => ({ name: 'p' + i, z: -.078, w: .012, h: .008, ppm: 16000, trans: .3, tint: '#e8e0c0', shadow: false, pos: [x0, G[1] - .05, -.078], draw: x => petal(x, .01) });
  const at = [H.petal1, H.petal2, H.petal3];
  return set(E, {
    light: LW([0, .03, -.12]), light2: L2C([0, .05, -.13]), sky: sky(), moon: { r: .012, x: .02, y: .07, z: -.15 },
    layers: [
      windowsWall([{ x: 0, y: -.08, w: .13, h: .2 }], { tint2: COLD[0] }), band({ tint2: COLD[1] }),
      { name: 'gar', z: -.08, w: .06, h: .16, ppm: 9000, trans: .3, tint: '#d8d0b0', tint2: '#8a96b8', pos: G, ay: .07, draw: x => { x.translate(0, .07); garland(x, .14); } },
      pet(0, -.006), pet(1, .004), pet(2, -.001),
      floorL({ tint2: COLD[4], extra: x => { for (const sx of [-1, 1]) drape(sx)(x); } }),
    ],
    cool: t => ss(seg(t, E.T0 + .5, E.T1)),
    cam: cam2(E, [0, .02, .44, 0, .02, -.1], [0, .03, .4, 0, .02, -.1]), focus: -.08,
    update(t, R) { at.forEach((a, i) => { const f = seg(t, a, a + 3.2), p = R['p' + i]; p.visible = f < 1; p.position.set([-.006, .004, -.001][i] + .012 * Math.sin(f * 7 + i) * f, G[1] - .05 - .2 * ss(f), -.078); p.rotation.z = f * (4 + i) * (i % 2 ? 1 : -1); }); R.gar.rotation.z = .02 * Math.sin(t * .8); },
  });
}

// ═════════════ S05 · apart; the villa far from the court; 29 August 2504 — a window goes dark ═════════════
export const s05apart = E => garden(E, { cold: true,
  figs: [fig('king', 'king', [-.07, FLOOR + .005, -.082], '#060a1a', { scale: .92 }), fig('woman', 'her', [.03, FLOOR + .005, -.082], '#060a1a', { scale: .92 })],
  hang: (n, t) => 1 - ss(seg(t, n === 'h1' ? E.H.out1 : E.H.out1 + 1, (n === 'h1' ? E.H.out1 : E.H.out1 + 1) + .3)),
  cam: cam2(E, [0, 0, .46, 0, -.01, -.1], [0, 0, .52, 0, -.01, -.1]),
  update(t, R) { const a = eio(seg(t, E.H.apart, E.H.apart + 4)); R.king.position.x = -.07 - .08 * a; R.her.position.x = .03 + .1 * a; },
});
function villaShot(E, o) {
  const H = E.H, VX = o.vx ?? .07, VS = o.vs ?? .16;
  return set(E, {
    light: o.light || LC([VX, .05, -.12]), light2: o.light2, sky: sky(),
    moon: { r: .013, x: -.18, y: .08, z: -.15 },
    layers: [
      { name: 'far', z: -.135, w: 1, trans: .85, ppm: 2400, tint: NIGHT[0], glow: 2, draw: x => { x.fillRect(-.5, -.3, 1, .25); x.save(); x.translate(-.26, -.05); x.scale(.32, .32); hall(x, 0, 0, .17, .22, { win: 5, spire: true }); x.restore(); },
        glowDraw: g => { g.save(); g.translate(-.26, -.05); g.scale(.32, .32); hallWindows(g, 0, 0, .17, .22, { win: 5, dim: .5 }); g.restore(); } },
      { name: 'trees', z: -.12, w: 1, trans: .5, ppm: 3000, tint: NIGHT[1], draw: x => { x.fillRect(-.5, -.3, 1, .19); tree(x, -.08, -.11, .05, 3); tree(x, .26, -.11, .06, 8); palm(x, -.16, -.11, .13, .12); } },
      { name: 'villa', z: -.1, w: .3, h: .3, trans: .25, ppm: 6000, tint: NIGHT[2], glow: 2.6, glowCol: '#ffbe68', pos: [VX, -.115, -.1], ay: -.15, draw: x => { x.translate(0, -.15); villa(x, VS); }, glowDraw: g => { g.translate(0, -.15); villaGlow(g, VS, o.hot || [.6, .3, .6, .3, .4, .8, 1, .4]); } },
      { name: 'wall', z: -.07, w: 1, trans: .08, ppm: 2400, tint: NIGHT[3], draw: x => { semaWall(x, -.5, .5, -.13, .012); x.fillRect(VX - .045, -.13, .006, .06); x.fillRect(VX + .039, -.13, .006, .06); } },
    ],
    strips: o.strips || [], cool: o.cool, cam: o.cam, focus: -.1,
    update(t, R, S, U) { o.update?.(t, R, S, U); },
  });
}
export const s05villa = E => villaShot(E, { light: LW([.07, .03, -.12]), light2: L2C([.07, .05, -.12]), cool: t => .5 - .5 * Math.cos(TAU * (t - E.T0) / 3.1),
  strips: [{ name: 'vn', w: .15, h: .03, x: -.215, y: .1, z: -.06, lines: T('วังลักษมีวิลาศ', .0135), at: E.H.villa, dur: 1 }],
  cam: cam2(E, [-.02, 0, .52, -.02, -.01, -.1], [.02, 0, .48, .02, -.01, -.1]),
  update(t, R) { glowK(R.villa, .6 + .4 * (.5 + .5 * Math.cos(TAU * (t - E.T0) / 3.1))); glowK(R.far, .5); } });
export const s05night = E => villaShot(E, { vx: .02, vs: .2, hot: [0, 0, 0, 0, 0, 0, 1, 0],
  strips: [{ name: 'yr', w: .14, h: .028, x: -.215, y: .1, z: -.06, lines: T('หลายสิบปีต่อมา', .0125), at: E.H.years, dur: .9 }, { name: 'dt', w: .14, h: .022, x: -.215, y: .072, z: -.06, lines: T('29 สิงหาคม 2504', .0105), at: E.H.date, dur: .9 }],
  cam: cam2(E, [.02, .01, .44, .02, .0, -.1], [.02, .01, .4, .02, .005, -.1]),
  update(t, R, S, U) { const d = ss(seg(t, E.H.dark, E.H.dark + .12)); glowK(R.villa, 1.2 * (1 - d)); glowK(R.far, .3 * (1 - d)); U.uLit.value = 1 - .55 * d; S.key.intensity = .9 * (1 - .6 * d); } });

// ═════════════ S06 · the third woman: the wedding, beside him to the end, the waiting cradle ═════════════
export function s06wedding(E) {
  const H = E.H, cand = [[-.12, FLOOR + .1], [.12, FLOOR + .1]];
  return set(E, {
    light: LW([0, -.01, -.1]),
    layers: [
      windowsWall([], { extra: x => { x.lineWidth = .002; for (let i = -3; i <= 3; i++) x.strokeRect(i * .1 - .04, -.1, .08, .18); } }),
      band({ extra: x => { for (const sx of [-1, 0, 1]) { x.save(); x.translate(sx * .12, .118); garland(x, .09); x.restore(); } } }),
      { name: 'table', z: -.095, trans: .25, ppm: 5000, tint: WARM[3], draw: x => { x.fillRect(-.17, FLOOR, .34, .02); x.fillRect(-.15, FLOOR + .02, .3, .012); x.save(); x.translate(0, FLOOR + .032); trayConch(x, .1); x.restore();
        for (const [cx] of cand) { x.fillRect(cx - .002, FLOOR + .02, .004, .065); x.fillRect(cx - .007, FLOOR + .085, .014, .004); x.fillRect(cx - .0025, FLOOR + .089, .005, .012); } } },
      floorL(),
    ],
    glows: cand.map(([cx, cy], i) => ({ name: 'c' + i, r: .04, col: '#ffb860', pos: [cx, cy + .006, -.09], k: .8 })),
    strips: [{ name: 'dt', w: .15, h: .028, x: -.215, y: .1, z: -.06, lines: T('27 ตุลาคม 2464', .0125), at: H.date, dur: .9 }, { name: 'nm', w: .15, h: .034, x: -.215, y: .066, z: -.06, lines: T('พระสุจริตสุดา', .0145), at: H.title, dur: 1, glow: 1.7 }],
    cam: cam2(E, [0, 0, .46, 0, -.03, -.1], [0, 0, .42, 0, -.035, -.1]), focus: -.095,
    update(t, R) { R.c0.userData.set(.8 * flick(t)); R.c1.userData.set(.8 * flick(t + 2)); },
  });
}
export const s06beside = E => study(E, { woman: true, cool: t => .5 - .5 * Math.cos(TAU * (t - E.T0) / 3.6) });
function nursery(E, o) {
  const H = E.H, DX = .17;
  return set(E, {
    light: o.light || LC([-.05, .04, -.12]), light2: o.light2, sky: sky(), moon: { r: .012, x: -.13, y: .07, z: -.152 },
    layers: [
      { name: 'doorlight', z: -.145, w: .1, h: .2, trans: .5, ppm: 4000, tint: '#ffd9a0', glow: 3, glowCol: '#ffc070', pos: [DX, -.05, -.145], draw: x => x.fillRect(-.05, -.1, .1, .2), glowDraw: g => g.fillRect(-.05, -.1, .1, .2) },
      windowsWall([{ x: -.13, y: -.06, w: .08, h: .16 }], { tint: o.wall || COLD[0], tint2: o.wall2, extra: x => cut(x, () => x.fillRect(DX - .035, FLOOR, .07, .16)) }),
      band({ tint: o.pat || COLD[1], tint2: o.pat2 }),
      { name: 'crad', z: -.09, w: .2, h: .16, trans: .3, ppm: 7000, tint: o.crad || COLD[3], tint2: o.crad2, pos: [o.cx ?? -.02, FLOOR, -.09], ay: -.07, draw: x => { x.translate(0, -.07); cradle(x, .11, !!o.baby); } },
      ...(o.layers || []),
      floorL({ tint: o.front || COLD[4], tint2: o.front2 }),
    ],
    glows: [{ name: 'pool', r: .1, col: o.poolCol || '#a8c0f0', pos: [o.cx ?? -.02, FLOOR + .04, -.085], k: 0 }, ...(o.glows || [])],
    strips: o.strips || [], cool: o.cool, cam: o.cam || cam2(E, [0, 0, .48, 0, -.02, -.1], [0, 0, .44, -.01, -.025, -.1]), focus: -.09,
    update(t, R, S, U) { glowK(R.doorlight, o.door != null ? ss(seg(t, o.door, o.door + 1.4)) : 0); o.update?.(t, R, S, U); },
  });
}
export const s06waiting = E => nursery(E, { door: E.H.door, update(t, R) { R.pool.userData.set(.25); } });

// ═════════════ S07 · the fourth woman: hope, the crown, the loss, walking away ═════════════
const crownL = () => ({ name: 'crown', z: -.075, w: .05, h: .07, ppm: 12000, trans: .3, glow: .8, glowCol: '#ffd080', tint: '#c89a50', shadow: false, pos: [-.02, .3, -.075], ay: -.03, draw: x => { x.translate(0, -.03); crown(x, .05); }, glowDraw: g => { g.translate(0, -.03); crown(g, .05); } });
const nurseryLamps = () => [lanternL('n0', [-.2, .085, -.1], .016, '#140a06'), lanternL('n1', [.06, .095, -.1], .016, '#140a06'), lanternL('n2', [.27, .085, -.1], .016, '#140a06')];
export const s07hope = E => nursery(E, {
  light: LC([-.02, .0, -.11]), light2: L2W([-.02, .0, -.11]),
  wall: COLD[0], wall2: WARM[0], pat: COLD[1], pat2: WARM[1], crad: COLD[3], crad2: WARM[3], front: COLD[4], front2: WARM[4], poolCol: '#ffc880',
  cool: t => ss(seg(t, E.H.hope, E.H.hope + 2.2)), layers: [crownL(), ...nurseryLamps()],
  strips: [{ name: 'q1', w: .26, h: .03, x: -.235, y: .115, z: -.06, lines: T('สมเด็จพระนางเจ้าอินทรศักดิศจี', .0125), at: E.H.queen, dur: 1.1 }, { name: 'q2', w: .13, h: .026, x: -.235, y: .085, z: -.06, lines: T('พระบรมราชินี', .012), at: E.H.queen2, dur: .8 }],
  update(t, R) { const h = ss(seg(t, E.H.hope, E.H.hope + 2)); R.pool.userData.set(.6 * h); [0, 1, 2].forEach(i => glowK(R['n' + i], ss(seg(t, E.H.hope + .5 + i * .5, E.H.hope + 1 + i * .5)) * flick(t + i)));
    const c = eo(seg(t, E.H.crown, E.H.crown + 2)); R.crown.position.y = lerp(.3, .045, c) + .002 * Math.sin(t * 1.5); glowK(R.crown, .8 * c); },
});
export const s07loss = E => nursery(E, {
  light: LW([-.02, .0, -.11]), light2: L2C([-.05, .04, -.12]),
  wall: WARM[0], wall2: COLD[0], pat: WARM[1], pat2: COLD[1], crad: WARM[3], crad2: COLD[3], front: WARM[4], front2: COLD[4], poolCol: '#ffc880',
  cool: t => ss(seg(t, E.H.fail, E.H.fail + .25)), layers: [crownL(), ...nurseryLamps(), fig('woman', 'her', [.13, FLOOR, -.07], '#1a0e08', { tint2: '#060a1a' })],
  update(t, R) { const f = ss(seg(t, E.H.fail, E.H.fail + .2)); R.pool.userData.set(.6 * (1 - f)); [0, 1, 2].forEach(i => glowK(R['n' + i], (1 - f) * flick(t + i)));
    const u = eio(seg(t, E.H.uncrown, E.H.uncrown + 1.8)); R.crown.position.y = lerp(.045, .3, u); glowK(R.crown, .8 * (1 - f) + .2);
    const w = seg(t, E.H.leave, E.H.leave + 3.2); R.her.position.x = .13 + .22 * w; R.her.position.y = FLOOR + .0012 * Math.abs(Math.sin(t * 3)); },
});
export const s07corridor = E => gallery(E, { lx: [-.18, -.06, .06, .18], ly: [.05, .05, .05, .05], s: [.022, .022, .022, .022],
  k: (i, t) => 1 - ss(seg(t, E.H.walk + 1.2 + i * 1.1, E.H.walk + 1.5 + i * 1.1)),
  extraLayers: [fig('woman', 'her', [-.04, FLOOR, -.06], '#03050f')],
  cam: cam2(E, [-.02, 0, .46, -.02, -.01, -.1], [.03, 0, .5, .03, -.01, -.1]),
  update(t, R) { const w = seg(t, E.T0, E.T1); R.her.position.set(-.04 + .14 * w, FLOOR + .03 * w + .001 * Math.abs(Math.sin(t * 3)), -.06 - .05 * w); R.her.scale.setScalar(1 - .35 * w); } });

// ═════════════ S08 · the fifth woman: the stage; the title; the hope comes true ═════════════
export function s08theatre(E) {
  const H = E.H;
  const half = sx => ({ name: sx < 0 ? 'cL' : 'cR', z: -.108, w: .2, h: .36, trans: .3, ppm: 3000, tint: '#8a2418', shadow: false, pos: [sx * .1, .02, -.108], draw: x => { x.fillRect(-.1, -.18, .2, .36); cut(x, () => { x.lineWidth = .001; for (let i = -4; i <= 4; i++) { x.beginPath(); x.moveTo(i * .021, -.18); x.quadraticCurveTo(i * .021 + .005, 0, i * .021, .18); x.stroke(); } }); } });
  return set(E, {
    light: { ...LW([0, .0, -.12]), lightR: .16 },
    layers: [
      { name: 'backdrop', z: -.135, trans: .85, ppm: 2600, tint: '#f0c080', draw: x => { x.fillRect(-.5, -.3, 1, .6); tree(x, -.15, -.075, .04, 2); tree(x, .17, -.075, .05, 6); } },
      fig('woman', 'dancer', [0, -.075, -.122], '#3a1408', { scale: .8, shadow: false }),
      { name: 'stagefloor', z: -.118, trans: .3, ppm: 3000, tint: '#6a2a14', draw: x => { x.fillRect(-.5, -.3, 1, .225); } },
      half(-1), half(1),
      { name: 'pros', z: -.1, trans: .25, ppm: 3000, tint: '#4a1610', draw: x => { x.fillRect(-.5, .2, 1, .1); x.fillRect(-.5, -.3, .19, .6); x.fillRect(.31, -.3, .19, .6); x.fillRect(-.5, -.3, 1, .225); kanokRow(x, -.31, .31, .2, .018, true); } },
      fig('king', 'king', [-.1, -.2, -.05], '#080404', { scale: 1.2 }),
      { name: 'seats', z: -.045, trans: .04, ppm: 2400, tint: '#060303', draw: x => { x.fillRect(-.5, -.3, 1, .12); for (let u = -.45; u < .46; u += .07) { if (Math.abs(u + .1) < .05) continue; x.beginPath(); x.roundRect(u - .022, -.18, .044, .05, .01); x.fill(); } } },
    ],
    strips: [{ name: 'yr', w: .1, h: .028, x: -.21, y: .1, z: -.06, lines: T('พ.ศ. 2467', .013), at: H.year, dur: .7, out: H.title - .7 }, { name: 'ttl', w: .3, h: .032, x: -.15, y: .13, z: -.06, lines: T('พระนางเจ้าสุวัทนา พระวรราชเทวี', .0128), at: H.title, dur: 1.2, glow: 1.6 }],
    cam: cam2(E, [-.04, 0, .44, -.02, -.01, -.1], [0, .005, .4, 0, -.005, -.1]), focus: t => lerp(-.05, -.12, ss(seg(t, E.T0 + .5, E.T0 + 2.5))),
    update(t, R) {
      const o = eio(seg(t, H.stage, H.stage + 1.6));
      R.cL.position.x = -lerp(.1, .34, o); R.cR.position.x = lerp(.1, .34, o);
      R.dancer.rotation.z = .06 * Math.sin(t * 1.3); R.dancer.position.x = .015 * Math.sin(t * .65);
    },
  });
}
export const s08hope = E => nursery(E, {
  light: LW([-.06, .0, -.11]), wall: WARM[0], pat: WARM[1], crad: WARM[3], front: WARM[4], baby: true, cx: .02, poolCol: '#ffc880',
  layers: [{ name: 'stand', z: -.072, w: .06, h: .12, trans: .1, ppm: 8000, tint: '#3a2214', pos: [-.13, FLOOR + .06, -.072], draw: x => { x.translate(0, -.06); x.beginPath(); x.moveTo(-.016, 0); x.lineTo(-.005, .006); x.lineTo(-.003, .05); x.lineTo(-.011, .056); x.lineTo(.011, .056); x.lineTo(.003, .05); x.lineTo(.005, .006); x.lineTo(.016, 0); x.closePath(); x.fill(); x.fillRect(-.0045, .056, .009, .028); } },
    ...[0, 1, 2, 3, 4].map(i => lanternL('t' + i, [-.12 + i * .06, .105, -.1], .013, '#2a1608'))],
  glows: [{ name: 'flame', r: .05, col: '#ffb860', pos: [-.13, FLOOR + .095, -.07], k: .8 }],
  cam: cam2(E, [0, 0, .48, 0, -.02, -.1], [.01, 0, .42, .01, -.03, -.1]),
  update(t, R) { R.pool.userData.set(.55 * ss(seg(t, E.H.hope, E.H.hope + 1.5))); R.flame.userData.set(.85 * flick(t)); [0, 1, 2, 3, 4].forEach(i => glowK(R['t' + i], ss(seg(t, E.H.hope + .3 + i * .35, E.H.hope + .7 + i * .35)) * flick(t + i))); },
});

// ═════════════ S09 · born on the 24th; the 26th; the empty window; mother and child; the girl grows up ═════════════
export const s09night = E => S01.night(E);
export function s09room(E) {
  const r = S01.room(E);
  const nm = strip(r.S, r.S.U, { w: .2, h: .028, x: -.19, y: .088, z: -.06, lines: T('สมเด็จเจ้าฟ้าเพชรรัตนราชสุดา', .0115) });
  const up = r.update; r.update = t => { up(t); nm.userData.reveal(eio(seg(t, E.H.name, E.H.name + 1.1)) * (1 - eio(seg(t, E.H.two - .6, E.H.two)))); };
  return r;
}
export const s09window = E => kingWindow(E, { noKing: true, layers: [{ name: 'crad', z: -.1, w: .2, h: .16, trans: .3, ppm: 7000, tint: COLD[3], pos: [.14, FLOOR, -.1], ay: -.07, draw: x => { x.translate(0, -.07); cradle(x, .09); } }] });
export const s09mother = E => kingWindow(E, { noKing: true, wx: -.02, layers: [fig('womanBaby', 'her', [-.015, FLOOR, -.07], '#060a1a')] });
export function s09grow(E) {
  const H = E.H, PX = .1;
  return set(E, {
    light: LW([PX, .03, -.12]),
    layers: [
      windowsWall([{ x: -.2, y: -.07, w: .08, h: .16 }]), band(),
      { name: 'por', z: -.115, w: .1, h: .12, trans: .3, ppm: 7000, tint: '#3a2214', glow: .5, glowCol: '#ffd080', pos: [PX, .03, -.115], draw: x => portrait(x, .09), glowDraw: g => { g.lineWidth = .004; g.beginPath(); g.ellipse(0, 0, .027, .036, 0, 0, TAU); g.stroke(); } },
      fig('girl', 'g1', [-.01, FLOOR, -.08], '#1a0e08', { scale: .75 }), fig('girl', 'g2', [-.01, FLOOR, -.08], '#1a0e08', { scale: 1.05 }), fig('woman', 'g3', [-.01, FLOOR, -.08], '#1a0e08', { scale: 1.0 }),
      floorL(),
    ],
    cam: cam2(E, [.02, 0, .46, .03, -.01, -.1], [.03, 0, .43, .04, -.005, -.1]), focus: -.085,
    update(t, R, S, U) {
      const st = t < H.grow1 ? 0 : t < H.grow2 ? 1 : 2; R.g1.visible = st === 0; R.g2.visible = st === 1; R.g3.visible = st === 2;
      const dip = Math.max(1 - Math.abs(t - H.grow1) / .35, 1 - Math.abs(t - H.grow2) / .35, 0); U.uLit.value = 1 - .6 * ss(dip); S.key.intensity = 1.2 * (1 - .5 * ss(dip));
      glowK(R.por, ss(seg(t, H.look, H.look + 2)) * .9);
    },
  });
}

// ═════════════ S10 · five lanterns, five lives; under the throne; two people meet, and the lamp goes out ═════════════
export function s10five(E) {
  const H = E.H, LX = [-.24, -.12, 0, .12, .24];
  const names = ['วัลลภาเทวี', 'ลักษมีลาวัณ', 'สุจริตสุดา', 'อินทรศักดิศจี', 'สุวัทนา'];
  const K = [H.k1, H.k2, H.k3, H.k4, H.k5];
  const kFor = (i, t) => {
    const on = ss(seg(t, K[i] - .2, K[i] + .4)), base = .45 + .55 * on;
    if (i === 0) return base * (1 - ss(seg(t, H.f1, H.f1 + .25))) * (t > H.f1 - .5 && t < H.f1 ? .6 + .4 * Math.sin(t * 50) : 1);
    if (i === 1) return base * (1 - .65 * ss(seg(t, H.f2, H.f2 + 1.2)));
    if (i === 3) return base * (1 - .7 * ss(seg(t, H.f4, H.f4 + 1.5)));
    if (i === 4) return base * (1 + .35 * ss(seg(t, H.f5, H.f5 + .8)));
    return base;
  };
  return gallery(E, { lx: LX, ly: [.03, .03, .03, .03, .03],
    extraLayers: [lanternL('KL', [0, .11, -.112], .03, '#120a06'), { name: 'baby', z: -.088, w: .1, h: .08, trans: .3, ppm: 8000, tint: '#1c1208', pos: [LX[4], -.12, -.088], ay: -.04, draw: x => { x.translate(0, -.04); cradle(x, .05); } }],
    strips: names.map((n, i) => ({ name: 'n' + i, w: .07, h: .02, x: LX[i] - .035, y: -.035, z: -.075, lines: T(n, .0085), at: K[i] - .1, dur: .6 })),
    k: (i, t) => kFor(i, t), camEase: false,
    cam: [[0, [0, .02, .6, 0, .02, -.1]], [H.k1 - .6, [-.2, .0, .42, -.2, .0, -.1]], [H.k2 - .5, [-.11, .0, .42, -.11, .0, -.1]], [H.k3 - .5, [0, .0, .42, 0, .0, -.1]], [H.k4 - .5, [.11, 0, .42, .11, 0, -.1]], [H.k5 - .5, [.2, 0, .42, .2, 0, -.1]], [H.king - .3, [.12, .02, .5, .12, .02, -.1]], [E.T1 + .5, [0, .03, .6, 0, .03, -.1]]],
    update(t, R) {
      R.L3.rotation.z = .12 * Math.sin(t * 2.2) * ss(seg(t, H.f4 - .5, H.f4 + .5));
      const kl = 1 - ss(seg(t, H.king, H.king + .3)); glowK(R.KL, 1.2 * kl * flick(t + 9));
      const b = eo(seg(t, H.f5, H.f5 + 1)); R.baby.position.y = lerp(-.2, -.12, b);
    },
  });
}
export function s10throne(E) {
  return set(E, {
    light: { ...LW([0, .15, -.13]), lightR: .3 },
    layers: [
      { name: 'back', z: -.14, w: 1.2, h: 1.2, trans: .85, ppm: 1800, tint: '#e8b070', draw: x => x.fillRect(-.6, -.6, 1.2, 1.2) },
      { name: 'throne', z: -.115, w: 1, h: 1, trans: .3, ppm: 2400, tint: '#4a2414', pos: [0, -.14, -.115], ay: -.5, draw: x => { x.translate(0, -.5); for (const sx of [-.2, .2]) { x.save(); x.translate(sx, 0); umbrella9(x, .55); x.restore(); } throne(x, .4); x.fillRect(-.5, -.02, 1, .03); } },
      { name: 'row', z: -.08, w: .6, h: .1, trans: .1, ppm: 6000, tint: '#120a06', glow: 2.8, pos: [0, -.12, -.08], draw: x => { x.fillRect(-.3, -.05, .6, .012); for (let i = 0; i < 5; i++) { x.save(); x.translate(-.12 + i * .06, -.005); lantern(x, .012); x.restore(); } }, glowDraw: g => { for (let i = 0; i < 5; i++) { g.save(); g.translate(-.12 + i * .06, -.005); lanternBody(g, .012); g.fill(); g.restore(); } } },
      { name: 'front', z: -.045, w: 1.2, trans: .04, ppm: 2000, tint: '#140806', draw: x => { x.fillRect(-.6, -.6, 1.2, .43); for (const sx of [-1, 1]) { x.beginPath(); x.moveTo(sx * .6, .6); x.lineTo(sx * .3, .6); x.quadraticCurveTo(sx * .36, .2, sx * .42, -.17); x.lineTo(sx * .6, -.17); x.closePath(); x.fill(); } } },
    ],
    cam: cam2(E, [0, -.09, .42, 0, -.1, -.1], [0, .1, .62, 0, .13, -.1]), focus: t => lerp(-.08, -.115, eio(seg(t, E.T0 + .5, E.T1))),
    update(t, R) { glowK(R.row, [1, .3, .8, .3, 1.3].reduce((a, b) => a + b) / 5 * flick(t)); },
  });
}
export function s10end(E) {
  const H = E.H, CW = .56, CH = .33;
  const r = set(E, {
    light: { ...LW([0, .02, -.12]), lightR: .22 },
    layers: [
      { name: 'back', w: CW, h: CH, z: -.145, trans: .9, ppm: 2600, tint: '#f0c890', draw: x => x.fillRect(-CW / 2, -CH / 2, CW, CH) },
      { name: 'border', w: CW, h: CH, z: -.125, trans: .6, ppm: 3200, tint: '#b0704a', draw: x => { x.fillRect(-CW / 2, -CH / 2, CW, CH); cut(x, () => { x.beginPath(); x.roundRect(-CW / 2 + .03, -CH / 2 + .03, CW - .06, CH - .06, .01); x.fill(); }); kanokRow(x, -CW / 2 + .03, CW / 2 - .03, CH / 2 - .03, .016, true); kanokRow(x, -CW / 2 + .03, CW / 2 - .03, -CH / 2 + .03, .016); } },
      { name: 'arch', w: CW, h: CH, z: -.105, trans: .35, ppm: 3200, tint: '#6a3424', draw: x => { x.fillRect(-CW / 2, -CH / 2, CW, CH); cut(x, () => { x.beginPath(); x.moveTo(-.2, -CH / 2); x.lineTo(-.2, .02); x.quadraticCurveTo(-.2, .1, -.12, .115); x.quadraticCurveTo(-.03, .12, 0, .15); x.quadraticCurveTo(.03, .12, .12, .115); x.quadraticCurveTo(.2, .1, .2, .02); x.lineTo(.2, -CH / 2); x.closePath(); x.fill(); }); } },
      fig('king', 'king', [-.14, -.13, -.085], '#1a0e08'), fig('woman', 'her', [.14, -.13, -.085], '#1a0e08'),
      { name: 'front', w: CW, h: CH, z: -.055, trans: .05, ppm: 2800, tint: '#1e0e08', draw: x => { x.fillRect(-CW / 2, -CH / 2, CW, .035); for (const sx of [-1, 1]) { x.beginPath(); x.moveTo(sx * CW / 2, CH / 2); x.lineTo(sx * .12, CH / 2); x.quadraticCurveTo(sx * .2, .12, sx * CW / 2, .05); x.closePath(); x.fill(); } } },
      { name: 'frame', w: .66, h: .43, z: .004, trans: 0, ppm: 1600, shadow: false, finish: { rim: .25 }, draw: x => { x.fillStyle = '#3a2416'; x.fillRect(-.33, -.215, .66, .43); cut(x, () => x.fillRect(-CW / 2, -CH / 2, CW, CH)); } },
    ],
    strips: [{ name: 'ttl', w: .32, h: .056, x: -.16, y: .0, z: .03, lines: T('รักโศกของรัชกาลที่ 6', .024), glow: 2.2, at: H.ttl, dur: 2.2 }],
    camEase: false,
    cam: [[E.T0, [0, 0, .44, 0, -.01, -.09]], [H.meet + 1.4, [0, 0, .44, 0, -.01, -.09]], [H.off - .3, [0, .04, 1.0, 0, -.02, -.08]], [E.DUR, [0, .04, 1.05, 0, -.02, -.08]]],
    focus: t => t < H.meet + 1.5 ? -.085 : lerp(-.085, -.02, ss(seg(t, H.meet + 1.5, H.off))), aper: 7,
    update(t, R, S, U) {
      const m = eio(seg(t, H.meet - 1.2, H.meet + 1.3)); R.king.position.x = lerp(-.14, -.026, m); R.her.position.x = lerp(.14, .026, m);
      const bob = (1 - Math.abs(2 * m - 1)) * .0012; R.king.position.y = -.13 + bob * Math.abs(Math.sin(t * 3)); R.her.position.y = -.13 + bob * Math.abs(Math.sin(t * 3 + 1));
      const off = ss(seg(t, H.off, H.off + .1)); U.uLit.value = 1 - off; S.key.intensity = 1.2 * (1 - .97 * off); S.amb.intensity = .25 * (1 - .9 * off);
      R.spill.userData.set(.55 * ss(seg(t, H.meet + 1.5, H.off - .3)) * (1 - off)); R.spill2.userData.set(.25 * ss(seg(t, H.meet + 1.5, H.off - .3)) * (1 - off));
      R.ttl.position.z = S.cam.position.z - .5;
    },
    grade: () => ({ vig: .45 }),
  });
  const { S } = r;
  const lining = new THREE.MeshStandardMaterial({ color: '#0b0806', roughness: 1 });
  for (const [w, h, px, py, rx, ry] of [[CW, .15, 0, CH / 2, Math.PI / 2, 0], [CW, .15, 0, -CH / 2, -Math.PI / 2, 0], [.15, CH, -CW / 2, 0, 0, Math.PI / 2], [.15, CH, CW / 2, 0, 0, -Math.PI / 2]]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), lining); p.position.set(px, py, -.073); p.rotation.set(rx, ry, 0); p.receiveShadow = true; S.add(p); }
  const table = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.4), new THREE.MeshStandardMaterial({ color: '#2a1810', roughness: .85 })); table.rotation.x = -Math.PI / 2; table.position.set(0, -.216, .3); table.receiveShadow = true; S.add(table);
  const spill = glowDisc(.45, '#ffb060'); spill.rotation.x = -Math.PI / 2; spill.position.set(0, -.2155, .2); spill.scale.set(1.4, .8, 1); S.add(spill); r.R.spill = spill;
  const spill2 = glowDisc(.6, '#ff9840'); spill2.position.set(0, 0, -.16); S.add(spill2); r.R.spill2 = spill2;
  return r;
}

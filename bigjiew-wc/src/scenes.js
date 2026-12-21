// scenes.js — every shot of "บิ๊กจิ๋ว : ชายผู้เคยอยู่บนจุดสูงสุดของอำนาจ" in the sepia storybook style.
// A shot: { bg(x) once, draw(x,t) each frame in world coords, fx(x,t) in screen coords, cam:[[t,[cx,cy,zoom]]...], stk:[stickers] }
// Respect: a real, living public figure — he is only ever a dark silhouette with no face; crowds are seen from behind;
// no real logos, newspapers or photographs are imitated (the party sign, headlines and charts are plain drawn text).
import { lerp, clamp, ss, seg, eio, eo, back, TAU } from './lib.js';
import { INK, PAL, line, shape, rect, ell, ellPts, rectPts, hatch, mottle, grain, seed, rnd } from './ink.js';
import { desk, paperSheet, tree, palm, ground } from './sets.js';
import { person, formation, crowd } from './figs.js';

// ——— helpers ———
const st = (text, at, x, y, o = {}) => ({ text, at, x, y, rot: o.rot ?? (((text.length * 7) % 5) - 2) * .006, ...o });
const big = (text, at, o = {}) => ({ text, at, big: true, rot: 0, anchor: o.x != null ? 'c' : 'r', ...o, x: o.x ?? 1860, y: o.y ?? 100 });
const push = (E, a = [960, 540, 1], b = [960, 530, 1.07]) => [[E.T0, a], [E.T1 + .4, b]];
const FONTB = 'KanitB', FONTS = 'KanitS';
function txt(x, s, px, py, size, o = {}) { x.save(); x.font = `${size}px ${o.bold === false ? FONTS : FONTB}`; x.fillStyle = o.col || INK; x.textAlign = o.align || 'center'; x.textBaseline = 'middle'; if (o.rot) { x.translate(px, py); x.rotate(o.rot); px = 0; py = 0; } x.globalAlpha = o.alpha ?? 1; x.fillText(s, px, py); x.restore(); }
function darken(x, k, col = '#2a3140') { if (k <= 0) return; x.save(); x.globalCompositeOperation = 'multiply'; x.globalAlpha = clamp(k); x.fillStyle = col; x.fillRect(0, 0, 1920, 1080); x.restore(); }
function warmth(x, k) { if (k <= 0) return; x.save(); x.globalCompositeOperation = 'soft-light'; x.globalAlpha = clamp(k); x.fillStyle = '#d9a35a'; x.fillRect(0, 0, 1920, 1080); x.restore(); }
function glowAt(x, px, py, r, k, col = '255,214,140') { if (k <= 0) return; x.save(); x.globalCompositeOperation = 'screen'; const g = x.createRadialGradient(px, py, 0, px, py, r); g.addColorStop(0, `rgba(${col},${.5 * k})`); g.addColorStop(1, `rgba(${col},0)`); x.fillStyle = g; x.fillRect(px - r, py - r, 2 * r, 2 * r); x.restore(); }
function vignette(x, k) { x.save(); const g = x.createRadialGradient(960, 540, 300, 960, 540, 1100); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(10,8,6,${k})`); x.fillStyle = g; x.fillRect(0, 0, 1920, 1080); x.restore(); }
function deskInsert(E, o) { return { bg: x => { desk(x, { seed: o.seed ?? 5 }); o.props?.(x); }, draw: o.draw, fx: o.fx, cam: o.cam || push(E, [960, 540, 1.02], [960, 535, 1.08]), stk: o.stk, shake: o.shake }; }
function write(x, s, px, py, size, k, o = {}) { if (k <= 0) return; x.save(); x.font = `${size}px ${FONTS}`; const w = x.measureText(s).width; x.beginPath(); x.rect(px - 4, py - size, (w + 8) * clamp(k), size * 2); x.clip(); x.fillStyle = o.col || '#2c3a5c'; x.textAlign = 'left'; x.textBaseline = 'middle'; x.translate(px, py); x.rotate(o.rot ?? -.01); x.fillText(s, 0, 0); x.restore(); }

// ——— sets ———
function sky(x, mode = 'day', h = 1080) {   // wet-in-wet sky: graded wash, then soft blooms of a second pigment
  const C = { day: ['#7fa8cf', '#e9eef0', '#f6d9b0'], dusk: ['#4c4f86', '#e3906a', '#f2c97e'], storm: ['#2f3a4c', '#5d6876', '#8a8a86'], dawn: ['#6f88b5', '#e8b9a0', '#f6dca8'], night: ['#1f2a44', '#34466a', '#55607c'], fog: ['#9fb3bf', '#d7dcd6', '#ece4d0'] }[mode];
  const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, C[0]); g.addColorStop(.62, C[1]); g.addColorStop(1, C[2]); x.fillStyle = g; x.fillRect(-20, -20, 1960, h + 20);
  const bl = mode === 'storm' || mode === 'night' ? '20,26,40' : mode === 'dusk' ? '200,110,120' : '70,110,160';
  for (let i = 0; i < 14; i++) { const cx = rnd(0, 1920), cy = rnd(-40, h * .5), r = rnd(120, 320); const q = x.createRadialGradient(cx, cy, r * .2, cx, cy, r);
    q.addColorStop(0, `rgba(${bl},${rnd(.08, .18)})`); q.addColorStop(.85, `rgba(${bl},${rnd(.04, .1)})`); q.addColorStop(1, `rgba(${bl},0)`); x.fillStyle = q; x.fillRect(cx - r, cy - r, 2 * r, 2 * r); }
  for (let i = 0; i < 7; i++) { const cy = rnd(70, h * .42), cx = rnd(0, 1920), w = rnd(260, 560); cloud(x, cx, cy, w, mode === 'storm' ? 'rgba(40,44,56,.42)' : mode === 'night' ? 'rgba(110,125,160,.22)' : 'rgba(255,253,246,.42)'); }
}
function cloud(x, cx, cy, w, col) {   // a cloud as several overlapping wet puffs (each keeps its own pooled rim)
  const n = 3 + (rnd() * 3 | 0); for (let k = 0; k < n; k++) { const u = (k / (n - 1) - .5) * w * .8, r = w * rnd(.16, .26);
    const P = ellPts(cx + u, cy - Math.cos(u / w * 3) * r * .4 + rnd(-6, 6), r * rnd(1.1, 1.6), r * rnd(.45, .7), 22).map(([a, b]) => [a + rnd(-5, 5), b + rnd(-4, 4)]); shape(x, P, col, { ink: false }); }
}
function hills(x, y, col, s = 1, amp = 60) {
  const P = [[-40, 1100], [-40, y]]; for (let u = -40; u <= 1960; u += 60) P.push([u, y - amp * (.5 + .5 * Math.sin(u * .004 * s + s * 3)) - rnd(0, amp * .2)]); P.push([1960, 1100]);
  shape(x, P, col, { w: 2.6 }); hatch(x, P, { gap: 10, alpha: .12, ang: .4 });
}
function skyline(x, base, o = {}) {
  seed(o.seed ?? 12); let u = -20;
  while (u < 1960) { const w = rnd(70, 170), h = rnd(140, o.tall ?? 460); const col = o.col || ['#8a9bb0', '#b9a58a', '#7b8798'][(u | 0) % 3];
    rect(x, u, base - h, w, h, col, { w: 2.2 });
    for (let wy = base - h + 24; wy < base - 30; wy += 34) for (let wx = u + 12; wx < u + w - 18; wx += 26) { const lit = o.lit ? o.lit(wx, wy) : rnd() < .35; rect(x, wx, wy, 12, 16, lit ? PAL.glow : '#4a4740', { w: 1, double: false }); }
    if (rnd() < .3) line(x, [[u + w / 2, base - h], [u + w / 2, base - h - 50]], { w: 2 });
    u += w + rnd(4, 20); }
}
function flag(x, cx, base, h, t, k = 1) {
  line(x, [[cx, base], [cx, base - h]], { w: 4 }); ell(x, cx, base - h - 6, 7, 7, PAL.gold, { w: 2 });
  const W = 210 * k, H = 130 * k, y0 = base - h + 6, stripes = ['#8a4a3c', '#f4efe2', '#3e4a66', '#3e4a66', '#f4efe2', '#8a4a3c'];
  const pt = (u, v) => [cx + u * W, y0 + v * H + Math.sin(u * 5 - t * 4) * 10 * u];
  for (let i = 0; i < 6; i++) { const P = []; for (let u = 0; u <= 1.001; u += .1) P.push(pt(u, i / 6)); for (let u = 1; u >= -.001; u -= .1) P.push(pt(u, (i + 1) / 6)); shape(x, P, stripes[i], { ink: false }); }
  const O = []; for (let u = 0; u <= 1.001; u += .1) O.push(pt(u, 0)); for (let u = 1; u >= -.001; u -= .1) O.push(pt(u, 1)); line(x, O, { w: 2.2, close: true, double: false });
}
function academy(x, cx, base, w) {
  const h = 230; rect(x, cx - w / 2, base - h, w, h, '#cfc7ad', { w: 3 });
  for (let f = 0; f < 2; f++) for (let i = 0; i < 14; i++) { const wx = cx - w / 2 + 30 + i * (w - 60) / 14; shape(x, [[wx, base - 30 - f * 105], [wx, base - 85 - f * 105], [wx + 18, base - 98 - f * 105], [wx + 36, base - 85 - f * 105], [wx + 36, base - 30 - f * 105]], '#59606a', { w: 2 }); }
  rect(x, cx - 130, base - h - 150, 260, 150 + h, '#d8d0b6', { w: 3 }); shape(x, [[cx - 150, base - h - 150], [cx, base - h - 250], [cx + 150, base - h - 150]], PAL.wood, { w: 3 });
  ell(x, cx, base - h - 90, 44, 44, '#f4efe2', { w: 2.6 }); line(x, [[cx, base - h - 90], [cx, base - h - 120]], { w: 3 }); line(x, [[cx, base - h - 90], [cx + 22, base - h - 90]], { w: 3 });
  shape(x, [[cx - 60, base], [cx - 60, base - 120], [cx, base - 160], [cx + 60, base - 120], [cx + 60, base]], '#3e3a34', { w: 2.6 });
  shape(x, [[cx - w / 2 - 20, base - h], [cx - w / 2 + 40, base - h - 50], [cx + w / 2 - 40, base - h - 50], [cx + w / 2 + 20, base - h]], PAL.woodD, { w: 3 }); hatch(x, rectPts(cx - w / 2, base - h, w, h), { gap: 10, alpha: .1 });
}
function woodHouse(x, cx, base, w) {
  const h = w * .45, fl = base - 110;
  for (let i = 0; i < 5; i++) line(x, [[cx - w / 2 + 20 + i * (w - 40) / 4, base], [cx - w / 2 + 20 + i * (w - 40) / 4, fl]], { w: 6 });
  rect(x, cx - w / 2, fl - h, w, h, PAL.woodL, { w: 3 }); grain(x, cx - w / 2, fl - h, w, h, { gap: 16, alpha: .3 });
  shape(x, [[cx - w * .62, fl - h + 10], [cx, fl - h - w * .4], [cx + w * .62, fl - h + 10]], PAL.woodD, { w: 3 }); hatch(x, [[cx - w * .62, fl - h + 10], [cx, fl - h - w * .4], [cx + w * .62, fl - h + 10]], { gap: 8, alpha: .2 });
  for (const sx of [-.28, .28]) rect(x, cx + sx * w - 40, fl - h + 50, 80, 100, '#4a5160', { w: 2.4 });
  shape(x, [[cx + w / 2, fl], [cx + w / 2 + 140, base], [cx + w / 2 + 170, base], [cx + w / 2 + 30, fl]], PAL.wood, { w: 2.4 });
}
function domeHall(x, cx, base, w, o = {}) {   // a generic columned hall with a dome (no real building copied)
  const h = 300; rect(x, cx - w / 2, base - 40, w, 40, PAL.wall2, { w: 3 }); rect(x, cx - w / 2 + 30, base - h, w - 60, h - 40, '#d6cfb6', { w: 3 });
  for (let i = 0; i < 9; i++) { const px = cx - w / 2 + 70 + i * (w - 140) / 8; rect(x, px - 14, base - h + 40, 28, h - 80, '#e8e2cf', { w: 2 }); }
  shape(x, [[cx - w / 2 + 10, base - h], [cx, base - h - 90], [cx + w / 2 - 10, base - h]], '#cbc3a8', { w: 3 });
  rect(x, cx - 150, base - h - 160, 300, 90, '#d6cfb6', { w: 3 }); shape(x, ellPts(cx, base - h - 160, 150, 150, 30, Math.PI, TAU), o.dome || '#9a9580', { w: 3 }); hatch(x, ellPts(cx, base - h - 160, 150, 150, 30, Math.PI, TAU), { gap: 9, alpha: .18 });
  line(x, [[cx, base - h - 310], [cx, base - h - 360]], { w: 3 }); hatch(x, rectPts(cx - w / 2 + 30, base - h, w - 60, h - 40), { gap: 11, alpha: .1 });
}
function mountain(x, cx, base, w, h, col = '#6f6b5f') {
  const P = [[cx - w / 2, base], [cx - w * .18, base - h * .55], [cx - w * .06, base - h * .5], [cx, base - h], [cx + w * .08, base - h * .62], [cx + w * .2, base - h * .58], [cx + w / 2, base]];
  shape(x, P, col, { w: 3 }); shape(x, [[cx, base - h], [cx + w * .08, base - h * .62], [cx + w * .2, base - h * .58], [cx + w / 2, base], [cx + w * .05, base]], 'rgba(40,50,80,.28)', { ink: false });
  shape(x, [[cx - w * .06, base - h * .5], [cx, base - h], [cx + w * .08, base - h * .62], [cx + w * .02, base - h * .7]], '#e6e0cc', { w: 2 });
}
function calendar(x, cx, cy, day, month, year, flip = 0, next) {
  const w = 380, h = 470;
  x.fillStyle = 'rgba(30,20,10,.3)'; x.fillRect(cx - w / 2 + 12, cy - h / 2 + 16, w, h);
  rect(x, cx - w / 2 - 14, cy - h / 2 - 34, w + 28, 54, PAL.woodD, { w: 3 });
  const page = (d, sy = 1) => { x.save(); x.translate(cx, cy - h / 2 + 20); x.scale(1, sy); rect(x, -w / 2, 0, w, h - 20, '#ece6d4', { w: 2.6 }); rect(x, -w / 2, 0, w, 76, '#8a4a3c', { w: 2.6 }); txt(x, month, 0, 40, 40, { col: '#f3ead6' }); txt(x, String(d), 0, 230, 190, { col: '#2b2621' }); txt(x, year, 0, 380, 42, { col: '#4a4036', bold: false }); x.restore(); };
  if (flip > 0 && next != null) { page(next); if (flip < 1) page(day, 1 - flip); } else page(day);
  for (const sx of [-1, 1]) for (let k = 0; k < 3; k++) ell(x, cx + sx * (60 + k * 40), cy - h / 2 - 8, 8, 8, '#cfc6ae', { w: 2 });
}
function newspaper(x, cx, cy, w, h, head, rot = 0, k = 1) {
  if (k <= 0) return; x.save(); x.translate(cx, cy); x.rotate(rot); const sc = .7 + .3 * back(clamp(k), 1.5); x.scale(sc, sc); x.globalAlpha = clamp(k * 3);
  x.fillStyle = 'rgba(25,18,10,.35)'; x.fillRect(-w / 2 + 10, -h / 2 + 14, w, h); rect(x, -w / 2, -h / 2, w, h, '#e7e1cf', { w: 2.2 });
  line(x, [[-w / 2 + 20, -h / 2 + 30], [w / 2 - 20, -h / 2 + 30]], { w: 2, double: false }); txt(x, head, 0, -h / 2 + 80, Math.min(58, w * .9 / Math.max(4, head.length) * 1.7), { col: '#1f1b17' });
  line(x, [[-w / 2 + 20, -h / 2 + 124], [w / 2 - 20, -h / 2 + 124]], { w: 1.6, double: false });
  seed(head.length * 13); for (let c = 0; c < 3; c++) for (let r = 0; r < Math.floor((h - 170) / 22); r++) { const x0 = -w / 2 + 24 + c * (w - 48) / 3, L = (w - 48) / 3 - 18 - (r % 7 === 6 ? rnd(30, 60) : 0); line(x, [[x0, -h / 2 + 150 + r * 22], [x0 + L, -h / 2 + 150 + r * 22]], { w: 1.4, alpha: .4, double: false, over: 0 }); }
  x.restore();
}
function card(x, cx, cy, w, h, label, icon, k, rot = 0) {
  if (k <= 0) return; x.save(); x.translate(cx, cy); x.rotate(rot); const sc = .6 + .4 * back(clamp(k), 1.8); x.scale(sc, sc); x.globalAlpha = clamp(k * 3);
  x.fillStyle = 'rgba(25,18,10,.35)'; x.fillRect(-w / 2 + 10, -h / 2 + 14, w, h); rect(x, -w / 2, -h / 2, w, h, '#ebe5d3', { w: 2.6 });
  icon?.(x); txt(x, label, 0, h / 2 - 56, 40); x.restore();
}
function sun(x, cx, cy, r, k = 1) { glowAt(x, cx, cy, r * 5, .9 * k, '255,226,170'); ell(x, cx, cy, r, r, '#f6cf6a', { w: 2.4 }); }

// ════════ S01 · imagine a man… ════════
export const s01fog = E => ({ bg: x => { sky(x, 'fog'); hills(x, 700, '#8a877b', 1, 50); hills(x, 800, '#77746a', 2, 70); ground(x, 880, '#6d6a5f'); },
  draw: (x, t) => { person(x, 960, 900, .62, { seed: 3, col: '#2a2622' }); x.save(); x.globalAlpha = .55; for (let i = 0; i < 5; i++) { const y = 640 + i * 70, o = Math.sin(t * .3 + i) * 120; x.fillStyle = 'rgba(220,214,198,.32)'; x.fillRect(-100 + o, y, 2200, 40); } x.restore(); },
  fx: x => vignette(x, .6), cam: push(E, [960, 620, 1.25], [960, 600, 1.0]), stk: [st('ลองจินตนาการดูว่า...', E.H.fog + .3, 960, 170, { big: true })] });
export const s01family = E => ({ bg: x => { sky(x, 'day'); tree(x, 260, 900, 100); woodHouse(x, 1240, 900, 560); ground(x, 900, PAL.floor); },
  draw: (x, t) => { person(x, 700, 940, 1.0, { seed: 5 }); person(x, 820, 940, .55, { seed: 6, dress: 'suit', pose: 'stand' }); },
  cam: push(E, [900, 600, 1.08], [960, 560, 1.0]), stk: [st('เริ่มต้นจากครอบครัวทหาร', E.H.fam + .4, 420, 180)] });
export const s01stairs = E => {
  const H = E.H, steps = 8;
  return { bg: x => { sky(x, 'dawn'); for (let i = 0; i < steps; i++) { const sx = 300 + i * 160, sy = 980 - i * 90; rect(x, sx, sy, 170, 1100 - sy, i % 2 ? '#8f8770' : '#a39b83', { w: 3 }); hatch(x, rectPts(sx, sy, 170, 1100 - sy), { gap: 10, alpha: .14 }); txt(x, ['ร.ต.', 'ร.ท.', 'ร.อ.', 'พ.ต.', 'พ.ท.', 'พ.อ.', 'พล.ต.', 'พล.ท.'][i], sx + 85, sy + 46, 30, { col: '#3a332c' }); } },
    draw: (x, t) => { const u = eio(seg(t, E.T0 + .3, H.peak)), i = Math.min(steps - 1, u * (steps - 1)), fi = Math.floor(i), fr = i - fi, px = 385 + i * 160, py = 980 - fi * 90 - (fr > .5 ? 90 * ss((fr - .5) * 2) : 0);
      person(x, px, py, .55, { seed: 7, walk: u < 1 ? t * 7 : null }); const k = ss(seg(t, H.peak, H.peak + .6)); if (k > 0) { glowAt(x, 1525, 250, 260, k); shape(x, [[1525, 180], [1540, 228], [1590, 228], [1550, 256], [1565, 304], [1525, 276], [1485, 304], [1500, 256], [1460, 228], [1510, 228]], PAL.gold, { w: 2.6, fillAlpha: k }); } },
    cam: [[E.T0, [700, 760, 1.25]], [H.peak, [1180, 520, 1.15]], [E.T1 + .4, [1100, 520, 1.05]]],
    stk: [st('เส้นทางราชการ', E.P(2) + .3, 420, 170), st('อำนาจสูงสุดแห่งหนึ่งของกองทัพ', H.peak + .2, 1150, 120, { big: true })] };
};
export const s01cap = E => deskInsert(E, { seed: 11,
  props: x => { paperSheet(x, 640, 560, 520, 680, -.06, { ruled: true }); },
  draw: (x, t) => { const u = eo(seg(t, E.H.cap - 1.2, E.H.cap)); const cy = lerp(-200, 560, u), sc = lerp(1.4, 1, u); x.save(); x.translate(1250, cy); x.scale(sc, sc);
    x.fillStyle = 'rgba(25,18,10,.3)'; x.beginPath(); x.ellipse(20, 40 + (1 - u) * 80, 230, 120, 0, 0, TAU); x.fill();
    shape(x, ellPts(0, 0, 220, 130, 40), '#3a362f', { w: 3 }); shape(x, ellPts(0, -10, 170, 96, 36), '#2b2823', { w: 2.4 }); shape(x, ellPts(-60, 70, 160, 60, 30, 0, Math.PI), '#1d1a16', { w: 2.4 });
    line(x, ellPts(0, 0, 196, 112, 40, Math.PI * .1, Math.PI * .9), { w: 6, ink: '#9c8758', double: false, over: 0 }); shape(x, ellPts(-30, -20, 34, 30, 20), '#a89060', { w: 2 }); x.restore(); },
  stk: [st('แต่วันหนึ่ง...', E.P(4) + .1, 520, 140), st('ถอดเครื่องแบบทหาร', E.H.cap + .2, 1250, 860, { big: true })] });
export const s01walk = E => ({ bg: x => { sky(x, 'dusk'); domeHall(x, 1450, 860, 760); ground(x, 860, '#7c735f'); for (let i = 0; i < 12; i++) line(x, [[960, 1080], [i * 175 - 60, 860]], { w: 1.2, alpha: .25, double: false }); },
  draw: (x, t) => { const u = seg(t, E.T0, E.T1); person(x, lerp(420, 900, u), lerp(1060, 990, u), lerp(1.1, .8, u), { seed: 9, dress: 'suit', walk: t * 6 }); },
  fx: x => warmth(x, .25), cam: push(E, [900, 640, 1.1], [1100, 600, 1.0]), stk: [st('สนามการเมือง', E.H.walk + 1.2, 1450, 160, { big: true })] });
export const s01name = E => {
  const H = E.H;
  return { bg: x => { sky(x, 'night'); for (let i = 0; i < 14; i++) { const a = -Math.PI / 2 + (i - 6.5) * .1; line(x, [[960, 1080], [960 + Math.cos(a) * 1500, 1080 + Math.sin(a) * 1500]], { w: 2, alpha: .12, ink: '#e6dcc2', double: false }); } ground(x, 920, '#3b3631'); },
    draw: (x, t) => { const k = ss(seg(t, H.name - .4, H.name + .8)); glowAt(x, 960, 560, 520, .6 + .5 * k); person(x, 960, 960, 1.35, { seed: 12, pose: 'stand' }); },
    fx: (x, t) => vignette(x, .55), cam: push(E, [960, 600, 1.15], [960, 540, 1.0]),
    stk: [st('พลเอกชวลิต ยงใจยุทธ', H.name + .1, 960, 140, { size: 60 }), big('บิ๊กจิ๋ว', H.nick + .05, { x: 960, y: 830, size: 92 })] };
};

// ════════ S02 · birth, the academy, a soldier's trade ════════
export const s02date = E => deskInsert(E, { seed: 21,
  props: x => { paperSheet(x, 1280, 560, 620, 780, .04, { ruled: true, top: 260 }); },
  draw: (x, t) => { calendar(x, 560, 560, 15, 'พฤษภาคม', 'พ.ศ. 2475'); write(x, 'เกิด  15 พฤษภาคม 2475', 1030, 300, 44, seg(t, E.H.date, E.H.date + 1.4), { col: '#2b2621' }); write(x, 'ณ  กรุงเทพมหานคร', 1030, 390, 44, seg(t, E.H.year + 1, E.H.year + 2.2), { col: '#2b2621' }); },
  stk: [big('พ.ศ. 2475', E.H.year, { x: 1500, y: 870 })] });
export const s02house = E => ({ bg: x => { sky(x, 'day'); palm(x, 300, 900, 300); woodHouse(x, 980, 900, 640); tree(x, 1650, 900, 110); ground(x, 900, PAL.floor); },
  draw: (x, t) => { person(x, 1480, 940, .95, { seed: 21, pose: 'salute' }); person(x, 1360, 940, .55, { seed: 22, dress: 'suit', pose: t > E.H.fam + 1.5 ? 'salute' : 'stand' }); },
  cam: push(E, [1100, 600, 1.1], [1000, 560, 1.0]), stk: [st('ครอบครัวทหาร', E.H.fam + .3, 420, 170), st('ตั้งแต่วัยหนุ่ม', E.P(2) + 3.2, 420, 260)] });
export const s02academy = E => ({ bg: x => { sky(x, 'day'); academy(x, 960, 760, 1500); ground(x, 760, '#8e8570'); for (let i = 0; i < 10; i++) line(x, [[i * 210, 760], [i * 210 - 300 + i * 60, 1080]], { w: 1.2, alpha: .2, double: false }); },
  draw: (x, t) => { flag(x, 1520, 760, 420, t, .8); formation(x, 400, 1500, 1020, .78, 3); },
  cam: push(E, [960, 560, 1.0], [960, 600, 1.08]), stk: [st('โรงเรียนนายร้อยพระจุลจอมเกล้า', E.H.crma, 960, 130, { size: 50 }), big('รุ่นที่ 1', E.H.one, { x: 420, y: 250 })] });
export const s02march = E => ({ bg: x => { sky(x, 'day'); hills(x, 700, '#8a877b', 3, 40); ground(x, 760, '#8e8570'); },
  draw: (x, t) => { const off = (t - E.T0) * 90; for (let r = 2; r >= 0; r--) for (let i = 0; i < 8; i++) { const px = ((i * 230 + off + r * 60) % 2300) - 190; person(x, px, 900 + r * 70, .7 + r * .08, { dress: 'cadet', walk: t * 6 + i * .2, seed: 60 + i + r * 9, plain: true }); } },
  cam: push(E, [960, 640, 1.05], [960, 620, 1.0]), stk: [st('จากนักเรียนนายร้อย', E.P(5) + .2, 400, 170), st('สู่ชีวิตทหาร', E.H.march + 1.4, 400, 260, { big: true })] });
export const s02skills = E => deskInsert(E, { seed: 22,
  draw: (x, t) => { const H = E.H;
    card(x, 440, 520, 420, 480, 'การสื่อสาร', x => { line(x, [[0, 60], [0, -140]], { w: 5 }); for (let i = 1; i < 4; i++) line(x, ellPts(0, -140, i * 34, i * 26, 16, -Math.PI * .85, -Math.PI * .15), { w: 3, double: false, over: 0 }); shape(x, [[-70, 60], [70, 60], [50, 100], [-50, 100]], '#5a5048', { w: 2 }); }, seg(t, H.s1, H.s1 + .4), -.05);
    card(x, 960, 560, 420, 480, 'การวางแผน', x => { rect(x, -150, -170, 300, 210, '#cfc6a6', { w: 2 }); line(x, [[-120, 0], [-40, -60], [40, -20], [110, -130]], { w: 4, ink: '#8a3428', double: false }); shape(x, [[110, -130], [86, -116], [102, -100]], '#8a3428', { w: 2, ink: '#8a3428' }); for (const [a, b] of [[-90, -110], [30, -120], [-20, 10]]) line(x, [[a - 12, b - 12], [a + 12, b + 12]], { w: 3, ink: '#3e4a66', double: false }); }, seg(t, H.s2, H.s2 + .4), .03);
    card(x, 1480, 520, 420, 480, 'การบัญชาการ', x => { shape(x, [[0, -170], [18, -110], [80, -110], [30, -74], [48, -14], [0, -50], [-48, -14], [-30, -74], [-80, -110], [-18, -110]], PAL.gold, { w: 2.6 }); line(x, [[-120, 40], [120, 10]], { w: 9, ink: '#4a3c30', double: false }); }, seg(t, H.s3, H.s3 + .4), -.03); },
  stk: [st('สะสมประสบการณ์หลายด้าน', E.P(7) + .4, 960, 140, { big: true })] });

// ════════ S03 · security is not only force ════════
export const s03map = E => ({ bg: x => { sky(x, 'day', 400); rect(x, -20, -20, 1960, 1120, '#a79f87', { w: 0, ink: false }); rect(x, 260, 120, 1400, 700, '#d7cfb5', { w: 4 }); grain(x, 260, 820, 1400, 60, { gap: 12 });
    // a schematic map of Thailand-shaped land is avoided; instead a generic regional map with rivers and grid
    for (let i = 1; i < 7; i++) line(x, [[260 + i * 200, 120], [260 + i * 200, 820]], { w: 1, alpha: .25, double: false }); for (let i = 1; i < 4; i++) line(x, [[260, 120 + i * 175], [1660, 120 + i * 175]], { w: 1, alpha: .25, double: false });
    for (let r = 0; r < 3; r++) { const P = []; for (let u = 0; u < 1400; u += 40) P.push([260 + u, 300 + r * 170 + 50 * Math.sin(u * .006 + r * 2)]); line(x, P, { w: 3, ink: '#5f6f8a', double: false }); }
    for (let i = 0; i < 14; i++) shape(x, ellPts(rnd(320, 1600), rnd(160, 780), rnd(40, 90), rnd(26, 50), 18), 'rgba(110,116,88,.45)', { w: 1.4, alpha: .6 }); },
  draw: (x, t) => person(x, 1500, 1180, 1.7, { seed: 31, pose: 'stand' }),
  fx: x => darken(x, .12), cam: push(E, [900, 520, 1.0], [960, 520, 1.08]), stk: [st('บุคคลสำคัญ', E.P(0) + 1.4, 560, 200, { big: true }), st('ไม่ใช่เพียงความสามารถในกองทัพ', E.P(1) + .3, 560, 300)] });
export const s03era = E => deskInsert(E, { seed: 31,
  draw: (x, t) => { for (let i = 0; i < 5; i++) newspaper(x, 420 + i * 270, 560 + (i % 2) * 60, 360, 480, '', (i - 2) * .05, seg(t, E.T0 + .2 + i * .18, E.T0 + .6 + i * .18)); },
  stk: [big('ทศวรรษ 2520–2530', E.H.era, { x: 960, y: 540, size: 96 })] });
export const s03hills = E => ({ bg: x => { sky(x, 'night'); hills(x, 520, '#3b3e3c', 4, 90); hills(x, 650, '#2f3230', 5, 80); hills(x, 780, '#262826', 6, 60); },
  draw: (x, t) => { const H = E.H; for (let i = 0; i < 6; i++) { const px = 300 + i * 260, py = 700 + (i % 3) * 30; rect(x, px - 30, py - 30, 60, 40, '#3a352f', { w: 2 }); shape(x, [[px - 40, py - 30], [px, py - 60], [px + 40, py - 30]], '#2a2622', { w: 2 }); glowAt(x, px, py - 10, 60, .5); }
    [[520, 600], [1100, 520], [1500, 640]].forEach(([px, py], i) => { const k = seg(t, H.pins + i * .35, H.pins + i * .35 + .3); if (k <= 0) return; const y = py - 60 * (1 - back(k, 2)); line(x, [[px, y], [px, y - 70]], { w: 4 }); shape(x, ellPts(px, y - 80, 18, 18, 14), '#a8473a', { w: 2.4 }); glowAt(x, px, y - 80, 90, .5 * k, '220,120,100'); }); },
  fx: x => vignette(x, .5), cam: push(E, [960, 560, 1.12], [960, 560, 1.0]), stk: [st('ปัญหาความมั่นคง', E.H.sec, 400, 170, { dark: true }), st('คอมมิวนิสต์ในชนบท', E.H.pins + 1.2, 400, 260, { dark: true })] });
export const s03scale = E => deskInsert(E, { seed: 33,
  draw: (x, t) => { const H = E.H, tilt = .14 * ss(seg(t, H.dev, H.dev + 1.2)) - .1 * ss(seg(t, H.force, H.force + .8)) * (1 - ss(seg(t, H.dev, H.dev + 1.2)));
    shape(x, [[900, 900], [1020, 900], [990, 860], [930, 860]], PAL.woodD, { w: 3 }); line(x, [[960, 860], [960, 300]], { w: 8 });
    x.save(); x.translate(960, 300); x.rotate(tilt); line(x, [[-460, 0], [460, 0]], { w: 8 }); ell(x, 0, 0, 16, 16, PAL.gold, { w: 2 });
    for (const [sx, lab, ic] of [[-1, 'กำลังทหาร', 'gun'], [1, 'แก้ความยากจน', 'rice']]) { x.save(); x.translate(sx * 440, 0); x.rotate(-tilt); line(x, [[0, 0], [-120, 240]], { w: 2 }); line(x, [[0, 0], [120, 240]], { w: 2 }); shape(x, ellPts(0, 250, 160, 30, 30, 0, Math.PI), PAL.gold, { w: 3 });
      if (ic === 'gun') { shape(x, [[-90, 220], [80, 200], [86, 214], [-84, 234]], '#3a352f', { w: 2 }); rect(x, -60, 214, 40, 34, '#3a352f', { w: 2 }); } else { for (let i = 0; i < 5; i++) shape(x, ellPts(-60 + i * 30, 210 - (i % 2) * 14, 18, 40, 14), '#b8a46a', { w: 2 }); }
      txt(x, lab, 0, 340, 40); x.restore(); }
    x.restore(); },
  stk: [st('ไม่อาจใช้กำลังทหารเพียงอย่างเดียว', E.H.force, 960, 110), st('พัฒนาคุณภาพชีวิตประชาชน', E.H.dev + .6, 960, 880, { big: true })] });
export const s03isan = E => {
  const H = E.H;
  return { bg: x => { sky(x, 'day', 600); hills(x, 560, '#9a8f74', 7, 40); },
    draw: (x, t) => { const g = ss(seg(t, H.isan, H.green + 2.5));
      const gc = `rgb(${lerp(168, 112, g) | 0},${lerp(150, 124, g) | 0},${lerp(112, 84, g) | 0})`; rect(x, -20, 600, 1960, 500, gc, { w: 3 });
      if (g < .98) { x.save(); x.globalAlpha = 1 - g; seed(5); for (let i = 0; i < 60; i++) { const px = rnd(0, 1920), py = rnd(640, 1080), P = [[px, py]]; let a = rnd(0, TAU); for (let k = 0; k < 4; k++) { a += rnd(-.8, .8); P.push([P[k][0] + Math.cos(a) * 40, P[k][1] + Math.sin(a) * 18]); } line(x, P, { w: 1.6, alpha: .6, double: false }); } x.restore(); }
      // canal filling with water
      const wk = ss(seg(t, H.green - .3, H.green + 1.8)); shape(x, [[-20, 900], [700, 820], [1300, 860], [1940, 800], [1940, 840], [1300, 900], [700, 860], [-20, 950]], wk > .02 ? `rgba(95,111,138,${.25 + .6 * wk})` : '#8a7e62', { w: 2.4 });
      seed(9); for (let i = 0; i < 14; i++) { const px = 120 + i * 135 + rnd(-30, 30), py = 700 + (i % 3) * 50; const k = ss(seg(t, H.isan + i * .12, H.isan + 1 + i * .12)); line(x, [[px, py], [px, py - 60 - 60 * k]], { w: 4 }); if (k > 0) { x.save(); x.translate(px, py - 100 - 40 * k); x.scale(k, k); shape(x, ellPts(0, 0, 50, 42, 16), PAL.green, { w: 2.2 }); x.restore(); } }
      for (let i = 0; i < 4; i++) person(x, 300 + i * 420, 1000 + (i % 2) * 30, .5, { dress: 'suit', seed: 80 + i, pose: i % 2 ? 'carry' : 'stand', col: '#2f2a25' });
      sun(x, 1600, 170, 60, 1 - .4 * g); },
    cam: push(E, [960, 600, 1.08], [960, 560, 1.0]), stk: [st('พัฒนาชนบท', E.P(9) + 1.2, 400, 170), big('อีสานเขียว', H.isan + .2, { x: 960, y: 140, size: 84 }), st('แก้ความแห้งแล้ง', H.green + .6, 1500, 300)] };
};

// ════════ S04 · the top of the army ════════
export const s04parade = E => ({ bg: x => { sky(x, 'day'); academy(x, 960, 640, 1700); ground(x, 640, '#8e8570'); rect(x, 760, 560, 400, 80, PAL.woodL, { w: 3 }); rect(x, 740, 540, 440, 26, PAL.gold, { w: 2.4 }); },
  draw: (x, t) => { flag(x, 1240, 640, 380, t, .7); person(x, 960, 570, .62, { seed: 41, pose: t > E.H.chief ? 'salute' : 'stand' }); formation(x, 100, 1820, 1040, .9, 3, { pose: t > E.H.chief + .4 ? 'salute' : 'stand' }); },
  cam: push(E, [960, 640, 1.0], [960, 560, 1.12]), stk: [big('พ.ศ. 2529', E.H.year, { x: 420, y: 140 }), st('ผู้บัญชาการทหารบก', E.H.chief, 1500, 160, { big: true })] });
export const s04peak = E => ({ bg: x => { sky(x, 'dawn'); hills(x, 900, '#8a877b', 8, 50); mountain(x, 960, 1000, 1500, 700); },
  draw: (x, t) => { const c = ss(seg(t, E.H.but, E.H.but + 3)); sun(x, 1500, 260, 70, 1 - c); flag(x, 990, 300, 120, t, .4); person(x, 940, 304, .32, { seed: 42, pose: 'stand' });
    x.save(); x.globalAlpha = .8 * c; for (let i = 0; i < 4; i++) { const cx = lerp(-700, 0, c) + [300, 620, 1300, 1640][i], cy = 110 + (i % 2) * 80; seed(70 + i); cloud(x, cx, cy, 520 + i * 90, `rgba(70,76,96,${.32 + (i % 3) * .08})`); } x.restore(); glowAt(x, 960, 270, 260, .9 * c, '255,240,210'); },
  fx: (x, t) => darken(x, .45 * ss(seg(t, E.H.but, E.H.but + 3))),
  cam: [[E.T0, [960, 420, 1.4]], [E.H.but, [960, 480, 1.1]], [E.T1 + .4, [960, 540, 1.0]]], stk: [st('จุดสูงสุดในชีวิตราชการทหาร', E.H.peak + .6, 960, 870, { big: true, out: E.H.but }), st('แต่เรื่องราวยังไม่จบ...', E.H.but + 1.4, 960, 870, { dark: true })] });

// ════════ S05 · out of uniform, into politics ════════
export const s05letter = E => deskInsert(E, { seed: 51,
  props: x => { shape(x, ellPts(1480, 380, 200, 118, 40), '#3a362f', { w: 3 }); shape(x, ellPts(1480, 370, 154, 88, 36), '#2b2823', { w: 2.4 }); line(x, ellPts(1480, 380, 178, 104, 40, Math.PI * .1, Math.PI * .9), { w: 5, ink: '#9c8758', double: false, over: 0 }); },
  draw: (x, t) => { paperSheet(x, 760, 560, 700, 860, -.03, { draw: x => { txt(x, 'หนังสือลาออกจากราชการ', 0, -330, 44); line(x, [[-260, -290], [260, -290]], { w: 2, alpha: .6 }); seed(3); for (let r = 0; r < 9; r++) { const P = []; for (let u = 0; u < 520 - (r === 8 ? 220 : 0); u += 12) P.push([-260 + u, -220 + r * 46 + Math.sin(u * .2 + r) * 3]); line(x, P, { w: 1.6, alpha: .45, double: false, over: 0 }); } write(x, 'ลงชื่อ', 40, 260, 40, seg(t, E.H.sign - .4, E.H.sign), { col: '#2b2621' }); const k = seg(t, E.H.sign, E.H.sign + 1.2); if (k > 0) { const P = []; for (let u = 0; u < 200 * k; u += 6) P.push([150 + u, 262 + Math.sin(u * .09) * 16 - u * .05]); if (P.length > 1) line(x, P, { w: 3.4, ink: '#2c3a5c', double: false, over: 0 }); } } }); },
  stk: [big('พ.ศ. 2533', E.H.year, { x: 1480, y: 700 }), st('ลาออกจากราชการทหาร', E.H.year + 1.6, 1480, 820)] });
export const s05gate = E => ({ bg: x => { sky(x, 'day'); hills(x, 560, '#9a9580', 9, 30); rect(x, -20, 300, 820, 600, '#bdb59b', { w: 3 }); rect(x, 1120, 300, 820, 600, '#bdb59b', { w: 3 }); for (const gx of [800, 1120]) { rect(x, gx - 30, 220, 60, 680, '#d6cfb6', { w: 3 }); shape(x, ellPts(gx, 220, 44, 20, 16), PAL.gold, { w: 2 }); } ground(x, 900, PAL.floor); },
  draw: (x, t) => { const u = seg(t, E.T0, E.T1); person(x, 960, lerp(860, 1180, eio(u)), lerp(.7, 1.4, eio(u)), { seed: 51, dress: 'suit', walk: t * 5 }); },
  cam: push(E, [960, 560, 1.0], [960, 600, 1.06]), stk: [st('ก้าวเข้าสู่โลกการเมือง', E.H.gate + .8, 1500, 170, { big: true })] });
export const s05party = E => ({ bg: x => { sky(x, 'day'); skyline(x, 900, { seed: 51, tall: 300 }); ground(x, 900, PAL.floor); },
  draw: (x, t) => { const k = back(seg(t, E.H.party - .3, E.H.party + .3), 1.6), y = lerp(-300, 420, clamp(k));
    for (const sx of [-1, 1]) line(x, [[960 + sx * 420, y - 160], [960 + sx * 420, 900]], { w: 6 });
    rect(x, 520, y - 160, 880, 260, '#ebe5d3', { w: 4 }); rect(x, 540, y - 140, 840, 220, null, { w: 2, ink: '#8a4a3c' }); txt(x, 'พรรคความหวังใหม่', 960, y - 30, 84, { col: '#3e4a66' });
    person(x, 960, 1000, .8, { seed: 52, dress: 'suit', pose: t > E.H.party + .6 ? 'wave' : 'stand' }); },
  cam: push(E, [960, 520, 1.0], [960, 520, 1.06]), stk: [st('ก่อตั้งพรรค', E.H.party + .5, 1640, 860)] });
export const s05rally = E => ({ bg: x => { sky(x, 'day'); hills(x, 600, '#9a9580', 10, 40); palm(x, 200, 700, 300); palm(x, 1720, 700, 330); ground(x, 700, PAL.floor); rect(x, 640, 540, 640, 160, PAL.woodL, { w: 3 }); rect(x, 600, 320, 720, 110, '#ebe5d3', { w: 3 }); txt(x, 'เศรษฐกิจ · ชนบท', 960, 375, 58, { col: '#8a4a3c' }); for (const sx of [600, 1320]) line(x, [[sx, 320], [sx, 700]], { w: 5 }); },
  draw: (x, t) => { person(x, 960, 560, .5, { seed: 53, dress: 'suit', pose: (t * .7 | 0) % 2 ? 'wave' : 'podium' }); crowd(x, -40, 1960, 760, { rows: 4, seed: 54, arms: true }); },
  cam: push(E, [960, 520, 1.05], [960, 600, 1.0]), stk: [st('นโยบายพัฒนาเศรษฐกิจ', E.H.rally, 380, 170), st('และชนบท', E.H.rally + 2.6, 380, 260)] });
export const s05papers = E => deskInsert(E, { seed: 55,
  draw: (x, t) => { const heads = ['บิ๊กจิ๋ว', 'บิ๊กจิ๋ว ลงพื้นที่', 'ความหวังใหม่', 'บิ๊กจิ๋ว', 'เสียงจากชนบท', 'บิ๊กจิ๋ว']; heads.forEach((h, i) => newspaper(x, 300 + (i % 3) * 660 + (i > 2 ? 120 : 0), 330 + (i > 2 ? 420 : 0), 560, 420, h, ((i * 37) % 9 - 4) * .02, seg(t, E.H.name + i * .45, E.H.name + .4 + i * .45))); },
  cam: push(E, [960, 540, 1.1], [960, 540, 1.0]), stk: [st('เป็นที่รู้จักมากขึ้นเรื่อย ๆ', E.H.name + 2.8, 960, 540, { big: true })] });

// ════════ S06 · the election, the premiership ════════
export const s06ballot = E => deskInsert(E, { seed: 61,
  draw: (x, t) => { rect(x, 660, 460, 600, 460, '#ebe5d3', { w: 4 }); rect(x, 820, 440, 280, 30, '#3a352f', { w: 2 }); txt(x, 'หีบบัตรเลือกตั้ง', 960, 700, 52, { col: '#3e4a66' }); hatch(x, rectPts(660, 460, 600, 460), { gap: 12, alpha: .1 });
    for (let i = 0; i < 6; i++) { const t0 = E.T0 + .3 + i * .7, u = seg(t, t0, t0 + .6); if (u <= 0 || u >= 1) continue; x.save(); x.translate(960 + (i % 2 ? 40 : -40) * (1 - u), lerp(80, 450, eio(u))); x.rotate((i % 2 ? .3 : -.3) * (1 - u)); rect(x, -110, -70, 220, 140, '#f0eadb', { w: 2.2 }); shape(x, [[-30, -10], [-10, 20], [40, -40]], null, { w: 5, ink: '#8a3428', double: false }); x.restore(); }
    const k = ss(seg(t, E.H.win, E.H.win + .6)); if (k > 0) glowAt(x, 960, 600, 600, .6 * k); },
  stk: [big('พ.ศ. 2539', E.H.year, { x: 400, y: 160 }), st('คว้าชัยชนะ', E.H.win + .2, 1500, 260, { big: true })] });
export const s06podium = E => ({ bg: x => { sky(x, 'day'); domeHall(x, 960, 760, 1300); ground(x, 760, PAL.floor); rect(x, 860, 700, 200, 180, PAL.woodD, { w: 3 }); },
  draw: (x, t) => { flag(x, 620, 760, 400, t, .7); person(x, 960, 840, .9, { seed: 61, dress: 'suit', pose: 'podium' }); rect(x, 860, 720, 200, 200, PAL.woodD, { w: 3 }); hatch(x, rectPts(860, 720, 200, 200), { gap: 9, alpha: .2 }); crowd(x, -40, 1960, 900, { rows: 3, seed: 62 }); },
  cam: push(E, [960, 600, 1.0], [960, 600, 1.1]), stk: [st('นายกรัฐมนตรี', E.P(1) + 1.6, 1500, 160), big('คนที่ 22', E.H.pm, { x: 1500, y: 270 })] });
export const s06peak = E => ({ bg: x => { sky(x, 'dawn'); hills(x, 900, '#8a877b', 11, 50); mountain(x, 1060, 1000, 1700, 800, '#7a7466'); },
  draw: (x, t) => { sun(x, 520, 220, 70, 1); flag(x, 1090, 200, 120, t, .4); person(x, 1040, 204, .32, { seed: 63, dress: 'suit', pose: 'wave' }); },
  fx: x => warmth(x, .35), cam: push(E, [1060, 300, 1.5], [1000, 480, 1.0]), stk: [st('จุดสูงสุดของชีวิตอีกครั้ง', E.H.peak + 1, 960, 870, { big: true })] });

// ════════ S07 · the crisis ════════
export const s07storm = E => ({ bg: x => { sky(x, 'storm'); skyline(x, 900, { seed: 71, lit: (wx, wy) => (wx * 7 + wy * 3) % 11 < 3 }); ground(x, 900, '#4a4740'); },
  draw: (x, t) => { const f = Math.max(0, 1 - Math.abs(t - E.H.dark) * 6); if (f > 0) { x.save(); x.globalAlpha = f * .7; x.fillStyle = '#f2ecd8'; x.fillRect(0, 0, 1920, 1080); x.restore(); line(x, [[1300, 0], [1260, 160], [1320, 220], [1240, 420]], { w: 5, ink: '#f4efe0', double: false }); }
    x.save(); x.globalAlpha = .5; x.strokeStyle = '#cfcab8'; x.lineWidth = 1.4; for (let i = 0; i < 120; i++) { const px = (i * 173 + t * 900) % 2000 - 40, py = (i * 97 + t * 1400) % 1100; x.beginPath(); x.moveTo(px, py); x.lineTo(px - 10, py + 40); x.stroke(); } x.restore(); },
  fx: x => vignette(x, .55), cam: push(E, [960, 540, 1.0], [960, 560, 1.1]), stk: [st('แต่เพียงไม่นาน...', E.P(0) + .2, 420, 160, { dark: true }), st('วิกฤตเศรษฐกิจครั้งใหญ่', E.H.dark + .4, 1450, 160, { big: true, dark: true })] });
export const s07chart = E => deskInsert(E, { seed: 72,
  draw: (x, t) => { const H = E.H; paperSheet(x, 960, 560, 1400, 840, -.01, { draw: x => {
      for (let i = 0; i < 7; i++) line(x, [[-600, -320 + i * 100], [620, -320 + i * 100]], { w: 1.2, ink: '#5f6f8a', alpha: .35, double: false });
      line(x, [[-600, -340], [-600, 340], [620, 340]], { w: 3 }); txt(x, 'ค่าเงินบาท', -420, 290, 40);
      const k = clamp((t - E.T0) / (H.drop + 2.5 - E.T0)), pts = []; for (let u = 0; u <= k; u += .01) { const yy = u < .45 ? -220 + Math.sin(u * 60) * 8 : -220 + 520 * ss((u - .45) / .4) + Math.sin(u * 50) * 14; pts.push([-600 + u * 1220, yy]); }
      if (pts.length > 1) line(x, pts, { w: 6, ink: '#8a3428', double: false, over: 0 });
      const d = ss(seg(t, H.drop, H.drop + .5)); if (d > 0) { x.save(); x.globalAlpha = d; line(x, [[-60, -260], [-60, 330]], { w: 2.4, ink: '#2b2621', alpha: .6 }); txt(x, '2 ก.ค. 2540', -60, -290, 32, { col: '#2b2621' }); x.restore(); } } }); },
  shake: t => (t > E.H.drop && t < E.H.drop + .5) ? 6 : 0,
  stk: [big('พ.ศ. 2540', E.H.year, { x: 400, y: 120 }), st('วิกฤตต้มยำกุ้ง', E.H.tom, 1450, 120, { big: true }), st('ลอยตัวค่าเงินบาท', E.H.drop + .3, 1450, 860, { dark: true })] });
export const s07shake = E => ({ bg: x => { sky(x, 'storm'); skyline(x, 940, { seed: 73, tall: 520, lit: (wx, wy) => (wx + wy) % 9 < 2 }); ground(x, 940, '#4a4740'); },
  draw: (x, t) => { const k = seg(t, E.H.shake, E.H.shake + 4); seed(3); for (let i = 0; i < 18; i++) { const px = rnd(0, 1920), py = rnd(200, 900) + k * 220 * rnd(.5, 1); rect(x, px, py, rnd(8, 20), rnd(8, 20), '#3a352f', { w: 1.4 }); } },
  shake: t => 10 * Math.max(0, 1 - Math.abs(t - E.H.shake - 1.5) / 2.2),
  fx: x => vignette(x, .6), cam: push(E, [960, 560, 1.05], [960, 540, 1.0]), stk: [st('แรงสั่นสะเทือนอย่างรุนแรง', E.H.shake + .6, 960, 150, { big: true, dark: true })] });
export const s07street = E => ({ bg: x => { sky(x, 'storm', 500); for (let i = 0; i < 5; i++) { const sx = i * 400 - 20; rect(x, sx, 260, 380, 560, ['#8a8270', '#7a7362', '#948b77'][i % 3], { w: 3 }); rect(x, sx + 30, 520, 320, 300, '#5a554c', { w: 2.4 }); for (let r = 0; r < 12; r++) line(x, [[sx + 30, 530 + r * 24], [sx + 350, 530 + r * 24]], { w: 1.6, alpha: .7, double: false }); rect(x, sx + 60, 300, 260, 70, '#ebe5d3', { w: 2.2 }); } ground(x, 820, '#6b6558'); },
  draw: (x, t) => { const H = E.H; for (let i = 0; i < 5; i++) { const k = back(seg(t, H.bank + i * .3, H.bank + .4 + i * .3), 2); if (k <= 0) continue; x.save(); x.translate(i * 400 + 170, 335); x.rotate(.06 * (i % 2 ? 1 : -1)); x.scale(k, k); rect(x, -120, -30, 240, 60, '#e9e0c6', { w: 2.6 }); txt(x, 'ปิดกิจการ', 0, 2, 38, { col: '#8a3428' }); x.restore(); }
    for (let i = 0; i < 4; i++) { const u = seg(t, H.job - 1 + i * .4, E.T1); person(x, lerp(-100 + i * 80, 2000, u * .5) + i * 380, 1000 + (i % 2) * 30, .62, { dress: 'suit', seed: 90 + i, pose: 'carry', walk: t * 4 + i, col: '#2a2622' }); } },
  fx: x => darken(x, .18), cam: push(E, [960, 580, 1.08], [960, 560, 1.0]), stk: [st('ธุรกิจล้มละลาย', E.H.bank + .2, 400, 150, { dark: true }), st('ผู้คนตกงาน', E.H.job + .2, 960, 150, { dark: true }), st('ความเชื่อมั่นลดลง', E.H.conf + .2, 1520, 150, { dark: true })] });
export const s07desk = E => ({ bg: x => { rect(x, -20, -20, 1960, 1120, '#5a5448', { w: 0, ink: false }); rect(x, 200, 100, 1520, 520, '#6d6658', { w: 3 }); for (let i = 0; i < 4; i++) rect(x, 260 + i * 370, 160, 300, 400, '#3f4652', { w: 2.4 }); rect(x, 300, 760, 1320, 50, PAL.woodD, { w: 3 }); rect(x, 330, 810, 40, 280, PAL.woodD, { w: 2.6 }); rect(x, 1550, 810, 40, 280, PAL.woodD, { w: 2.6 }); },
  draw: (x, t) => { person(x, 960, 1050, 1.1, { seed: 71, dress: 'suit', pose: t > E.H.crit + 1 ? 'bow' : 'podium' }); rect(x, 300, 760, 1320, 50, PAL.woodD, { w: 3 });
    const heads = ['วิกฤต!', 'ค่าเงินดิ่ง', 'ปิดกิจการ', 'คนตกงาน', 'กดดันรัฐบาล', 'วิจารณ์หนัก', 'ทางออก?', 'เศรษฐกิจทรุด'];
    heads.forEach((h, i) => { const t0 = (i < 3 ? E.H.press : E.H.crit) + (i % 3) * .4 + (i >= 6 ? 1.3 : 0); const u = seg(t, t0, t0 + .45); if (u <= 0) return; const tx = [380, 1540, 700, 1240, 300, 1620, 520, 1400][i], ty = [520, 480, 680, 640, 820, 760, 900, 900][i]; newspaper(x, lerp(960 + (tx - 960) * 2.2, tx, eo(u)), lerp(-300, ty, eo(u)), 380, 280, h, ((i * 31) % 9 - 4) * .04, u); }); },
  fx: x => { darken(x, .2); vignette(x, .55); }, cam: push(E, [960, 600, 1.0], [960, 640, 1.14]), stk: [st('แรงกดดันอย่างหนัก', E.H.press + .2, 960, 110, { dark: true, big: true })] });
export const s07date = E => deskInsert(E, { seed: 74,
  draw: (x, t) => { const f = seg(t, E.H.date - .4, E.H.date + .2); calendar(x, 960, 560, 5, 'พฤศจิกายน', 'พ.ศ. 2540', f, 6); if (f >= 1) { x.save(); x.globalAlpha = ss(seg(t, E.H.date + .2, E.H.date + .7)); line(x, ellPts(960, 560, 170, 150, 30, -.4, TAU - .6), { w: 6, ink: '#8a3428', double: false }); x.restore(); } },
  stk: [st('สุดท้าย...', E.P(11) + .1, 420, 200), big('6 พฤศจิกายน 2540', E.H.date + .3, { x: 1500, y: 860 })] });
export const s07resign = E => deskInsert(E, { seed: 75,
  draw: (x, t) => { paperSheet(x, 960, 560, 760, 900, .02, { draw: x => { txt(x, 'ลาออกจากตำแหน่ง', 0, -340, 52); txt(x, 'นายกรัฐมนตรี', 0, -270, 46, { bold: false }); line(x, [[-300, -220], [300, -220]], { w: 2, alpha: .6 }); seed(5); for (let r = 0; r < 8; r++) { const P = []; for (let u = 0; u < 600 - (r === 7 ? 260 : 0); u += 12) P.push([-300 + u, -160 + r * 48 + Math.sin(u * .2 + r) * 3]); line(x, P, { w: 1.6, alpha: .45, double: false, over: 0 }); }
    const k = seg(t, E.H.resign - .2, E.H.resign + 1.2); if (k > 0) { const P = []; for (let u = 0; u < 260 * k; u += 6) P.push([20 + u, 300 + Math.sin(u * .08) * 20 - u * .06]); if (P.length > 1) line(x, P, { w: 3.6, ink: '#2c3a5c', double: false, over: 0 }); } } }); },
  fx: (x, t) => darken(x, .3 * ss(seg(t, E.H.resign + .8, E.H.resign + 2.5))),
  cam: push(E, [960, 600, 1.12], [960, 560, 1.0]), stk: [] });

// ════════ S08 · the arc of a life ════════
export const s08two = E => ({ bg: x => { sky(x, 'dusk'); rect(x, 958, -20, 4, 1120, '#2b2621', { w: 0, ink: false }); academy(x, 480, 860, 900); domeHall(x, 1440, 860, 860); ground(x, 860, '#7c735f'); },
  draw: (x, t) => { const a = ss(seg(t, E.H.left - .3, E.H.left + .6)), b = ss(seg(t, E.H.right - .3, E.H.right + .6)); if (a > 0) { x.save(); x.globalAlpha = a; person(x, 480, 1010, 1.0, { seed: 81, pose: 'salute' }); x.restore(); } if (b > 0) { x.save(); x.globalAlpha = b; person(x, 1440, 1010, 1.0, { seed: 82, dress: 'suit', pose: 'podium' }); x.restore(); } },
  fx: x => warmth(x, .2), cam: push(E, [960, 560, 1.05], [960, 540, 1.0]), stk: [st('นายทหารผู้บัญชาการกองทัพ', E.H.left + .4, 480, 170), st('ผู้นำรัฐบาลในวิกฤต', E.H.right + .4, 1440, 170), st('พลเอกชวลิต ยงใจยุทธ', E.H.name, 960, 860, { big: true })] });
export const s08arc = E => {
  const H = E.H, curve = u => [200 + u * 1520, 900 - 640 * Math.sin(u * Math.PI)];
  return { bg: x => { sky(x, 'dusk'); const P = []; for (let u = 0; u <= 1.001; u += .02) P.push(curve(u)); shape(x, [...P, [1720, 1100], [200, 1100]], '#6f6b5f', { w: 3 }); hatch(x, [...P.slice(25), [1720, 1100], [960, 1100]], { gap: 9, alpha: .25 }); ground(x, 900, '#5d5a52'); },
    draw: (x, t) => { const u = clamp(eio(seg(t, H.up - .6, H.down + 2.6))); const [px, py] = curve(u); person(x, px, py + 4, .42, { seed: 83, dress: u < .5 ? 'uniform' : 'suit', walk: t * 6 });
      const k = ss(seg(t, H.top - .2, H.top + .5)); glowAt(x, 960, 260, 300, k * (u < .6 ? 1 : .4)); },
    cam: push(E, [960, 560, 1.0], [960, 560, 1.04]), stk: [st('จุดสูงสุด', H.top, 960, 110, { big: true }), st('จุดตกต่ำ', H.down + 1.2, 1600, 620, { dark: true })] };
};
export const s08book = E => deskInsert(E, { seed: 84,
  props: x => { x.fillStyle = 'rgba(30,20,10,.35)'; x.fillRect(274, 158, 1400, 820); rect(x, 250, 140, 1420, 820, '#4a3a2e', { w: 3 }); for (const sx of [-1, 1]) rect(x, sx < 0 ? 270 : 966, 156, 684, 788, '#ebe5d2', { w: 2.4 }); line(x, [[960, 156], [960, 944]], { w: 3 }); },
  draw: (x, t) => { const H = E.H; txt(x, 'ประวัติศาสตร์', 612, 260, 56, { alpha: ss(seg(t, E.T0 + .3, E.T0 + 1)) }); seed(4); for (let r = 0; r < 12; r++) { const P = []; for (let u = 0; u < 540 - (r % 5 === 4 ? 200 : 0); u += 12) P.push([340 + u, 340 + r * 46 + Math.sin(u * .2 + r) * 3]); line(x, P, { w: 1.6, alpha: .4, double: false, over: 0 }); }
    write(x, 'วันที่ขึ้นสู่ตำแหน่งสูงสุด', 1010, 300, 44, seg(t, H.book + 1, H.book + 2.4), { col: '#2b2621' }); write(x, '...และวันที่ยากที่สุด', 1010, 400, 44, seg(t, E.P(6) + .3, E.P(6) + 1.6), { col: '#8a3428' }); },
  stk: [st('ประวัติศาสตร์จดจำ...', E.H.book + .2, 1310, 860, { big: true })] });
export const s08cross = E => ({ bg: x => { sky(x, 'dusk'); hills(x, 700, '#7c786b', 12, 40); ground(x, 760, '#6d6a5f'); shape(x, [[900, 760], [1020, 760], [1400, 1100], [520, 1100]], '#8c846e', { w: 3 }); shape(x, [[940, 760], [980, 760], [140, 900], [40, 900]], '#8c846e', { w: 2.6 }); shape(x, [[940, 760], [980, 760], [1880, 880], [1780, 900]], '#8c846e', { w: 2.6 }); line(x, [[960, 900], [960, 660]], { w: 6 }); for (const [a, s] of [[-.2, -1], [.15, 1]]) { x.save(); x.translate(960, 690); x.rotate(a); shape(x, [[0, -22], [s * 180, -22], [s * 210, 0], [s * 180, 22], [0, 22]], PAL.woodL, { w: 2.6 }); x.restore(); } },
  draw: (x, t) => { sun(x, 1500, 640, 60, .8); person(x, 960, 1040, 1.0, { seed: 85, dress: 'suit', pose: 'stand' }); },
  fx: x => { warmth(x, .35); vignette(x, .5); }, cam: push(E, [960, 700, 1.15], [960, 600, 1.0]), stk: [st('วันที่ยากลำบากที่สุด', E.P(7) + .3, 400, 170), st('เขาตัดสินใจอย่างไร?', E.H.ask, 1500, 170, { big: true })] });
export const s08end = E => {
  const H = E.H;
  return { bg: x => { sky(x, 'night'); for (let i = 0; i < 14; i++) { const a = -Math.PI / 2 + (i - 6.5) * .1; line(x, [[960, 1080], [960 + Math.cos(a) * 1500, 1080 + Math.sin(a) * 1500]], { w: 2, alpha: .12, ink: '#e6dcc2', double: false }); } ground(x, 920, '#3b3631'); },
    draw: (x, t) => { glowAt(x, 960, 560, 560, .9); person(x, 760, 960, 1.15, { seed: 86, pose: 'stand' }); person(x, 1160, 960, 1.15, { seed: 87, dress: 'suit', pose: 'stand' }); },
    fx: (x, t) => { vignette(x, .55); const k = ss(seg(t, H.ttl, H.ttl + 1.2)); if (k > 0) { darken(x, .85 * k, '#15120f'); x.save(); x.globalAlpha = k; txt(x, 'บิ๊กจิ๋ว', 960, 430, 150, { col: '#efe6cf' }); txt(x, 'ชายผู้เคยอยู่บนจุดสูงสุดของอำนาจ', 960, 580, 62, { col: '#d8c79c', bold: false }); line(x, [[700, 650], [1220, 650]], { w: 3, ink: '#b89a5c', double: false }); txt(x, 'พลเอกชวลิต ยงใจยุทธ · 2475 –', 960, 710, 40, { col: '#cbbf9f', bold: false }); x.restore(); } },
    cam: push(E, [960, 600, 1.1], [960, 540, 1.0]), stk: [big('บิ๊กจิ๋ว', H.nick, { x: 960, y: 150, size: 80, out: H.ttl - .4 }), st('อำนาจสูงสุดทั้งในกองทัพและการเมืองไทย', H.last, 960, 270, { out: H.ttl - .4 })] };
};

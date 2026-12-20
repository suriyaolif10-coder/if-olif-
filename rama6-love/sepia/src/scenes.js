// scenes.js — every shot of the film in the sepia storybook style.
// A shot: { bg(x) once, draw(x,t) each frame in world coords, fx(x,t) in screen coords, cam:[[t,[cx,cy,zoom]]...], stk:[stickers] }
// Respect: the King only from behind; the women as black silhouettes; the baby a swaddled bundle; the 2504 death is a window going dark.
import { lerp, clamp, ss, seg, eio, eo, back, TAU } from './lib.js';
import { INK, PAL, line, shape, rect, ell, ellPts, rectPts, hatch, mottle, grain, seed, rnd } from './ink.js';
import { room, desk, paperSheet, thaiRoof, hall, tree, palm, nightSky, crib, candle, umbrella, throne, villa, ground } from './sets.js';
import { king, woman, child, bundle } from './figs.js';

// ——— helpers ———
const st = (text, at, x, y, o = {}) => ({ text, at, x, y, rot: o.rot ?? (((text.length * 7) % 5) - 2) * .006, ...o });
const big = (text, at, o = {}) => ({ text, at, big: true, rot: 0, anchor: o.x != null ? 'c' : 'r', ...o, x: o.x ?? 1860, y: o.y ?? 100 });
const push = (E, a = [960, 540, 1], b = [960, 530, 1.07]) => [[E.T0, a], [E.T1 + .4, b]];
const FONTB = 'KanitB', FONTS = 'KanitS';
function txt(x, s, px, py, size, o = {}) { x.save(); x.font = `${size}px ${o.bold === false ? FONTS : FONTB}`; x.fillStyle = o.col || INK; x.textAlign = o.align || 'center'; x.textBaseline = 'middle'; if (o.rot) { x.translate(px, py); x.rotate(o.rot); px = 0; py = 0; } x.globalAlpha = o.alpha ?? 1; x.fillText(s, px, py); x.restore(); }
// candle flame + warm glow (k: 0 out … 1 lit)
function flame(x, fx, fy, k, t, s = 1) {
  if (k <= 0.01) return;
  const f = 1 + .08 * Math.sin(t * 13) * Math.sin(t * 5.3) + .04 * Math.sin(t * 29);
  x.save(); x.globalCompositeOperation = 'screen'; const r = 260 * s * k * f; const g = x.createRadialGradient(fx, fy, 0, fx, fy, r);
  g.addColorStop(0, `rgba(255,214,140,${.55 * k})`); g.addColorStop(.35, `rgba(240,180,100,${.22 * k})`); g.addColorStop(1, 'rgba(240,180,100,0)'); x.fillStyle = g; x.fillRect(fx - r, fy - r, 2 * r, 2 * r); x.restore();
  x.save(); x.translate(fx, fy); x.scale(s * k, s * k * f);
  shape(x, [[0, -30], [9, -10], [8, 4], [0, 9], [-8, 4], [-9, -10]], '#f4d98a', { w: 2, double: false }); shape(x, [[0, -12], [4, -2], [0, 5], [-4, -2]], '#fff3cf', { ink: false });
  x.restore();
}
function smoke(x, fx, fy, u) { if (u <= 0 || u >= 1) return; x.save(); x.globalAlpha = .55 * (1 - u); const P = []; for (let i = 0; i < 12; i++) P.push([fx + Math.sin(i * .8 + u * 6) * 10 * (i / 12) * (1 + u * 3), fy - i * 14 * (.3 + u)]); line(x, P, { w: 2.4, ink: '#6a625a', double: false }); x.restore(); }
function darken(x, k, col = '#2a3140') { if (k <= 0) return; x.save(); x.globalCompositeOperation = 'multiply'; x.globalAlpha = clamp(k); x.fillStyle = col; x.fillRect(0, 0, 1920, 1080); x.restore(); }
function warmth(x, k) { if (k <= 0) return; x.save(); x.globalCompositeOperation = 'soft-light'; x.globalAlpha = clamp(k); x.fillStyle = '#d9a35a'; x.fillRect(0, 0, 1920, 1080); x.restore(); }
function glowAt(x, px, py, r, k, col = '255,214,140') { if (k <= 0) return; x.save(); x.globalCompositeOperation = 'screen'; const g = x.createRadialGradient(px, py, 0, px, py, r); g.addColorStop(0, `rgba(${col},${.5 * k})`); g.addColorStop(1, `rgba(${col},0)`); x.fillStyle = g; x.fillRect(px - r, py - r, 2 * r, 2 * r); x.restore(); }

// an old photo print (real archival photograph) lying on the desk: cream border, shadow, two bits of tape
function photoPrint(x, key, cx, cy, h, rot = 0, k = 1) {
  const im = globalThis.PHOTOS?.[key]; if (!im || k <= 0) return; const w = h * im.width / im.height, b = h * .045;
  x.save(); x.translate(cx, cy); x.rotate(rot); const sc = .7 + .3 * back(clamp(k), 1.6); x.scale(sc, sc); x.globalAlpha = clamp(k * 3);
  x.fillStyle = 'rgba(25,18,10,.4)'; x.fillRect(-w / 2 - b + 12, -h / 2 - b + 16, w + 2 * b, h + 2 * b);
  rect(x, -w / 2 - b, -h / 2 - b, w + 2 * b, h + 2 * b, '#ece5d2', { w: 2.2 });
  x.drawImage(im, -w / 2, -h / 2, w, h); line(x, rectPts(-w / 2, -h / 2, w, h), { w: 1.6, alpha: .6, close: true, double: false });
  for (const sx of [-1, 1]) { x.save(); x.translate(sx * w * .38, -h / 2 - b); x.rotate(sx * .5); x.fillStyle = 'rgba(214,200,160,.75)'; x.fillRect(-36, -12, 72, 24); x.restore(); }
  x.restore();
}
// add a real photo print on top of any shot, popping in at time `at`
function withPhoto(sh, key, at, cx, cy, h, rot = 0) { const d = sh.draw; sh.draw = (x, t) => { d && d(x, t); photoPrint(x, key, cx, cy, h, rot, seg(t, at, at + .5)); }; return sh; }
// ——— shared rooms ———
function frameOnWall(x, cx, cy, w, h, o = {}) { rect(x, cx - w / 2, cy - h / 2, w, h, PAL.gold, { w: 3 }); rect(x, cx - w / 2 + 14, cy - h / 2 + 14, w - 28, h - 28, o.inner || '#9a9682', { w: 2 }); if (o.land) { line(x, [[cx - w / 2 + 20, cy + 10], [cx - w * .1, cy - h * .15], [cx + w * .1, cy + 4], [cx + w / 2 - 20, cy - h * .1]], { w: 2, alpha: .6 }); } }
function pottedPalm(x, cx, gy, s = 1) { palm(x, cx, gy - 70 * s, 260 * s, { col: PAL.greenD }); shape(x, [[cx - 44 * s, gy - 80 * s], [cx + 44 * s, gy - 80 * s], [cx + 34 * s, gy], [cx - 34 * s, gy]], '#8a6e55', { w: 2.6 }); hatch(x, [[cx - 44 * s, gy - 80 * s], [cx + 44 * s, gy - 80 * s], [cx + 34 * s, gy], [cx - 34 * s, gy]], { gap: 7, alpha: .2 }); }
function cabinet(x, cx, gy, w, h) { rect(x, cx - w / 2, gy - h, w, h, PAL.wood, { w: 3 }); for (let i = 0; i < 2; i++) rect(x, cx - w / 2 + 12 + i * (w / 2 - 6), gy - h + 14, w / 2 - 18, h - 50, PAL.woodL, { w: 2 }); line(x, [[cx - 6, gy - h / 2], [cx - 6, gy - h / 2 + 12]], { w: 3 }); line(x, [[cx + 6, gy - h / 2], [cx + 6, gy - h / 2 + 12]], { w: 3 }); hatch(x, rectPts(cx - w / 2, gy - h, w, h), { gap: 8, alpha: .2 }); }
function rug(x, R, u0, u1, w0, w1, col = '#7a4a3a') { const P = [R.F(u0, w0), R.F(u0, w1), R.F(u1, w1), R.F(u1, w0)]; shape(x, P, col, { w: 2.6 }); const Q = [R.F(u0 + .04, w0 + .03), R.F(u0 + .04, w1 - .03), R.F(u1 - .03, w1 - .03), R.F(u1 - .03, w0 + .03)]; shape(x, Q, null, { w: 1.6, alpha: .7 }); hatch(x, P, { gap: 9, alpha: .14, ang: .3 }); }
function chair(x, cx, gy, s = 1) { rect(x, cx - 50 * s, gy - 190 * s, 100 * s, 110 * s, PAL.woodL, { w: 2.6 }); rect(x, cx - 34 * s, gy - 175 * s, 68 * s, 80 * s, '#8a6a50', { w: 1.6 }); rect(x, cx - 58 * s, gy - 90 * s, 116 * s, 18 * s, PAL.wood, { w: 2.6 }); for (const sx of [-1, 1]) { line(x, [[cx + sx * 50 * s, gy - 72 * s], [cx + sx * 54 * s, gy]], { w: 4 }); } }
function sconce(x, cx, cy) { line(x, [[cx, cy + 30], [cx, cy - 10]], { w: 3 }); shape(x, [[cx - 20, cy - 10], [cx + 20, cy - 10], [cx + 12, cy - 44], [cx - 12, cy - 44]], '#d8cba0', { w: 2.4 }); }
function palaceRoom(x, o = {}) {
  room(x, { winL: true, winR: o.winR ?? false, seed: o.seed ?? 4, drawRoom: (x, R) => { rug(x, R, .25, .85, .2, .8); }, drawBack: (x, B) => { sconce(x, B.bx0 + 260, B.by0 + 200); sconce(x, B.bx1 - 330, B.by0 + 200); chair(x, B.bx1 - 330, B.by1 + 60, 1.1);
    frameOnWall(x, (B.bx0 + B.bx1) / 2, B.by0 + 160, 300, 190, { land: true });
    cabinet(x, B.bx1 - 150, B.by1, 190, 210); pottedPalm(x, B.bx0 + 110, B.by1 + 30, 1);
    if (o.plaque) { rect(x, (B.bx0 + B.bx1) / 2 - 170, B.by0 + 22, 340, 62, '#cfc7ae', { w: 3 }); txt(x, o.plaque, (B.bx0 + B.bx1) / 2, B.by0 + 54, 34, { col: '#4a4036' }); }
  } });
}
function nurseryRoom(x, o = {}) {
  const r = room(x, { winL: true, nWin: 1, back: [460, 170, 1460, 720], seed: 6, drawRoom: (x, R) => rug(x, R, .3, .9, .25, .75, '#6e5a48'), drawBack: (x, B) => { chair(x, B.bx0 + 420, B.by1 + 40, 1); sconce(x, B.bx0 + 420, B.by0 + 210);
    frameOnWall(x, B.bx0 + 200, B.by0 + 170, 170, 210, { inner: '#a9a28c' });
    // tall window on the back wall
    shape(x, [[1150, 640], [1150, 300], [1250, 250], [1350, 300], [1350, 640]], o.day ? '#d0cab4' : PAL.night, { w: 3 }); line(x, [[1250, 250], [1250, 640]], { w: 2.4 }); line(x, [[1150, 450], [1350, 450]], { w: 2.4 }); if (!o.day) hatch(x, [[1150, 640], [1150, 300], [1250, 250], [1350, 300], [1350, 640]], { gap: 7, alpha: .16, ink: '#10161e' });
  } });
  return r;
}
function throneRoom(x, o = {}) {
  room(x, { winL: true, winR: true, nWin: 3, back: [520, 130, 1400, 700], wall: '#b3a98e', seed: 8, drawBack: (x, B) => {
    for (const cx of [B.bx0 + 60, B.bx1 - 60]) { rect(x, cx - 22, B.by0, 44, B.by1 - B.by0, PAL.wall2, { w: 2.6 }); hatch(x, rectPts(cx - 22, B.by0, 44, B.by1 - B.by0), { gap: 8, alpha: .2 }); }
    throne(x, 960, B.by1, 470); umbrella(x, 760, B.by1, 440); umbrella(x, 1160, B.by1, 440);
    thaiRoof(x, 960, B.by0 + 150, 560, 150, { tiers: 2 });
  }, drawRoom: (x, R) => { // red carpet to the throne
    shape(x, [R.F(0, .43), R.F(0, .57), R.F(1, .53), R.F(1, .47)], '#7a3a30', { w: 2.6 }); hatch(x, [R.F(0, .43), R.F(0, .57), R.F(1, .53), R.F(1, .47)], { gap: 10, alpha: .15 });
  } });
}
function gardenNight(x, o = {}) {
  nightSky(x, { moon: o.moon ?? [1520, 170], h: 640 });
  hall(x, o.hallX ?? 560, 600, 520, 340, { lit: o.lit ?? [0, 1, 0, 1, 0], shade: .25 }); tree(x, 1060, 610, 70, {}); tree(x, 190, 620, 90, {});
  palm(x, 1260, 600, 240); palm(x, 1700, 610, 280);
  rect(x, -20, 590, 1960, 40, PAL.wallD, { w: 2.6 }); for (let u = 0; u < 1960; u += 46) rect(x, u, 572, 28, 20, PAL.wallD, { w: 2 });
  ground(x, 630, PAL.greenD);
  shape(x, ellPts(1200, 800, 520, 90, 40), '#4c5868', { w: 3 }); hatch(x, ellPts(1200, 800, 520, 90, 40), { gap: 9, alpha: .2, ang: 0 });
  for (let i = 0; i < 9; i++) { const lx = 800 + i * 95 + rnd(-20, 20), ly = 790 + rnd(-40, 40); shape(x, ellPts(lx, ly, 34, 10, 16), PAL.green, { w: 2 }); if (i % 3 === 0) shape(x, [[lx - 10, ly - 6], [lx - 14, ly - 30], [lx - 4, ly - 22], [lx, ly - 38], [lx + 4, ly - 22], [lx + 14, ly - 30], [lx + 10, ly - 6]], '#e1d6c2', { w: 2 }); }
  for (let i = 0; i < 60; i++) { const px = rnd(0, 1920), py = rnd(900, 1080); line(x, [[px, py], [px + rnd(-6, 6), py - rnd(14, 34)]], { w: 1.6, alpha: .5, double: false }); }
}
function deskInsert(E, o) { return { bg: x => { desk(x, { seed: o.seed ?? 5 }); o.props?.(x); }, draw: o.draw, fx: o.fx, cam: o.cam || push(E, [960, 540, 1.02], [960, 535, 1.08]), stk: o.stk, shake: o.shake, camLinear: o.camLinear }; }

// ——— props for inserts ———
function calendar(x, cx, cy, day, month, year, flip = 0, next) {
  const w = 380, h = 470;
  x.fillStyle = 'rgba(30,20,10,.3)'; x.fillRect(cx - w / 2 + 12, cy - h / 2 + 16, w, h);
  rect(x, cx - w / 2 - 14, cy - h / 2 - 34, w + 28, 54, PAL.woodD, { w: 3 });
  const page = (d, sy = 1) => { x.save(); x.translate(cx, cy - h / 2 + 20); x.scale(1, sy); rect(x, -w / 2, 0, w, h - 20, '#ece6d4', { w: 2.6 }); rect(x, -w / 2, 0, w, 76, '#8a4a3c', { w: 2.6 }); txt(x, month, 0, 40, 40, { col: '#f3ead6' }); txt(x, String(d), 0, 230, 190, { col: '#2b2621' }); txt(x, year, 0, 380, 42, { col: '#4a4036', bold: false }); x.restore(); };
  if (flip > 0 && next != null) { page(next); if (flip < 1) page(day, 1 - flip); }
  else page(day);
  for (const sx of [-1, 1]) for (let k = 0; k < 3; k++) ell(x, cx + sx * (60 + k * 40), cy - h / 2 - 8, 8, 8, '#cfc6ae', { w: 2 });
}
function book(x, cx, cy, w, h, title, sub, open = 0) {
  x.fillStyle = 'rgba(30,20,10,.35)'; x.fillRect(cx - w / 2 + 14, cy - h / 2 + 18, w, h);
  rect(x, cx - w / 2, cy - h / 2, w, h, '#5a3a2c', { w: 3.4 }); rect(x, cx - w / 2 + 26, cy - h / 2 + 26, w - 52, h - 52, null, { w: 2, ink: '#c9a96a' });
  hatch(x, rectPts(cx - w / 2, cy - h / 2, w, h), { gap: 9, alpha: .12 });
  txt(x, title, cx, cy - 40, 64, { col: '#e2c98c' }); if (sub) txt(x, sub, cx, cy + 50, 30, { col: '#d9c193', bold: false });
}
function watch(x, cx, cy, r, t, speed) {
  line(x, [[cx, cy - r - 30], [cx - 30, cy - r - 120], [cx - 120, cy - r - 160]], { w: 3 });
  ell(x, cx, cy - r - 14, 22, 18, PAL.gold, { w: 2.6 }); ell(x, cx, cy, r + 18, r + 18, PAL.gold, { w: 3.4 }); ell(x, cx, cy, r, r, '#ece5d1', { w: 2.6 });
  for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; line(x, [[cx + Math.cos(a) * r * .82, cy + Math.sin(a) * r * .82], [cx + Math.cos(a) * r * .94, cy + Math.sin(a) * r * .94]], { w: i % 3 ? 2 : 4, double: false }); }
  const m = t * speed, hA = m / 12 * TAU - Math.PI / 2, mA = m * TAU - Math.PI / 2;
  line(x, [[cx, cy], [cx + Math.cos(hA) * r * .5, cy + Math.sin(hA) * r * .5]], { w: 6, double: false, over: 0 }); line(x, [[cx, cy], [cx + Math.cos(mA) * r * .78, cy + Math.sin(mA) * r * .78]], { w: 3.4, double: false, over: 0 }); ell(x, cx, cy, 8, 8, INK, { w: 1 });
}
// an official paper: header, title lines, scribbled body, red seal
function decree(x, w, h, head, lines, o = {}) {
  txt(x, head, 0, -h / 2 + 80, 40); line(x, [[-w / 2 + 70, -h / 2 + 120], [w / 2 - 70, -h / 2 + 120]], { w: 2, alpha: .6 });
  lines.forEach((l, i) => txt(x, l, 0, -h / 2 + 190 + i * 62, l.length > 20 ? 36 : 44, { col: '#2b2621' }));
  seed(31); for (let i = 0; i < (o.rows ?? 6); i++) { const y = -h / 2 + 200 + lines.length * 62 + i * 38; const L = w - 160 - (i === (o.rows ?? 6) - 1 ? 200 : rnd(0, 60)); const P = []; for (let u = 0; u < L; u += 12) P.push([-w / 2 + 80 + u, y + Math.sin(u * .2 + i) * 3]); line(x, P, { w: 1.6, alpha: .45, double: false, over: 0 }); }
  if (o.seal) { const sy = h / 2 - 110; x.save(); x.globalAlpha = o.seal; shape(x, ellPts(w / 2 - 140, sy, 62, 62, 30), 'rgba(150,50,40,.75)', { w: 3, ink: '#8a3428' }); line(x, ellPts(w / 2 - 140, sy, 44, 44, 24), { w: 2, ink: '#f0d8c8', alpha: .7, double: false, close: true }); line(x, [[w / 2 - 160, sy - 14], [w / 2 - 140, sy + 16], [w / 2 - 120, sy - 14]], { w: 3, ink: '#f0d8c8', alpha: .8, double: false }); x.restore(); }
}
// a paper that can tear in two along a jagged vertical line (u: 0 whole … 1 apart)
function tearable(x, cx, cy, w, h, u, drawPaper) {
  seed(41); const J = []; for (let y = -h / 2 - 10; y <= h / 2 + 10; y += 26) J.push([rnd(-16, 16), y]);
  for (const side of [-1, 1]) {
    x.save(); x.translate(cx + side * u * 160, cy + u * u * 60); x.rotate(side * u * .16);
    x.beginPath(); if (side < 0) { x.moveTo(-w, -h); J.forEach(([jx, jy]) => x.lineTo(jx, jy)); x.lineTo(-w, h); } else { x.moveTo(w, -h); J.forEach(([jx, jy]) => x.lineTo(jx, jy)); x.lineTo(w, h); } x.closePath(); x.clip();
    x.fillStyle = 'rgba(30,20,10,.3)'; x.fillRect(-w / 2 + 10, -h / 2 + 14, w, h); rect(x, -w / 2, -h / 2, w, h, '#ebe5d3', { w: 2.4 }); drawPaper(x);
    x.restore();
    if (u > 0) { x.save(); x.translate(cx + side * u * 160, cy + u * u * 60); x.rotate(side * u * .16); line(x, J.map(([jx, jy]) => [jx, Math.max(-h / 2, Math.min(h / 2, jy))]), { w: 2, alpha: .8, double: false, over: 0 }); x.restore(); }
  }
}
function notebook(x, cx, cy, w, h) {
  x.fillStyle = 'rgba(30,20,10,.35)'; x.fillRect(cx - w / 2 + 14, cy - h / 2 + 20, w, h);
  rect(x, cx - w / 2 - 16, cy - h / 2 - 14, w + 32, h + 28, '#4a3a2e', { w: 3 });
  for (const sx of [-1, 1]) { rect(x, sx < 0 ? cx - w / 2 : cx + 6, cy - h / 2, w / 2 - 6, h, '#ebe5d2', { w: 2.4 }); for (let y = cy - h / 2 + 110; y < cy + h / 2 - 30; y += 62) line(x, [[sx < 0 ? cx - w / 2 + 30 : cx + 36, y], [sx < 0 ? cx - 30 : cx + w / 2 - 30, y]], { w: 1.2, ink: '#5f6f8a', alpha: .5, double: false }); }
  line(x, [[cx, cy - h / 2], [cx, cy + h / 2]], { w: 3 }); hatch(x, rectPts(cx - 30, cy - h / 2, 60, h), { gap: 6, alpha: .12 });
}
// handwriting that writes itself on (k 0..1)
function write(x, s, px, py, size, k, o = {}) { if (k <= 0) return; x.save(); x.font = `${size}px ${FONTS}`; const w = x.measureText(s).width; x.beginPath(); x.rect(px - 4, py - size, (w + 8) * clamp(k), size * 2); x.clip(); x.fillStyle = o.col || '#2c3a5c'; x.textAlign = 'left'; x.textBaseline = 'middle'; x.translate(px, py); x.rotate(o.rot ?? -.01); x.fillText(s, 0, 0); x.restore(); }
function strike(x, px, py, w, k, col = '#8a3428') { if (k <= 0) return; line(x, [[px, py], [px + w * clamp(k), py - 4]], { w: 4, ink: col, double: false, over: 0 }); }

// ════════ S01 · the ending first ════════
function palaceNight(E, o = {}) {
  return { bg: x => { nightSky(x, { moon: [1500, 160] }); hall(x, 960, 760, 900, 560, { lit: o.lit || [1, 0, 1, 1, 0], win: 5, shade: .22 }); tree(x, 260, 790, 110); tree(x, 1700, 800, 120); palm(x, 420, 780, 320); rect(x, -20, 760, 1960, 60, PAL.wallD, { w: 3 }); for (let u = 0; u < 1960; u += 50) rect(x, u, 738, 30, 24, PAL.wallD, { w: 2 }); ground(x, 820, PAL.floorD); },
    draw: (x, t) => { const L = o.lit || [1, 0, 1, 1, 0]; for (let i = 0; i < 5; i++) if (L[i]) glowAt(x, 960 - 450 + (i + .5) * 180, 650, 140, .5 * (o.k ? o.k(t) : 1)); },
    cam: o.cam || push(E, [960, 520, 1.0], [960, 560, 1.12]), stk: o.stk };
}
export const s01night = E => palaceNight(E, { stk: [big('24 พฤศจิกายน', E.H.date), st('พุทธศักราช 2468', E.P(1) + .2, 1690, 200)] });
function nursery(E, o) {
  return { bg: x => { nurseryRoom(x, o); const c = crib(x, 900, 930, 1.5); if (o.cand !== false) candle(x, 560, 930, 1.3); o.bgMore?.(x); },
    draw: (x, t) => { if (typeof o.baby === 'function' ? o.baby(t) : o.baby) bundle(x, 900, 790, 1.35); const k = o.flame ? o.flame(t) : 1; if (o.cand !== false) { flame(x, 560, 930 - 168 * 1.3, k, t, 1.2); smoke(x, 560, 930 - 168 * 1.3 - 10, o.smoke ? o.smoke(t) : 0); } o.draw?.(x, t); },
    fx: (x, t) => { darken(x, o.dark ? o.dark(t) : .25); warmth(x, o.warm ? o.warm(t) : .35); },
    cam: o.cam || push(E, [900, 600, 1.04], [880, 640, 1.16]), stk: o.stk };
}
export const s01crib = E => nursery(E, { baby: true, stk: [st('พระราชธิดาพระองค์เดียว', E.H.only, 1380, 230), st('ประสูติ', E.H.birth, 1380, 320, { big: true })] });
function calShot(E, o) {
  return deskInsert(E, { seed: 12, props: x => { paperSheet(x, 1400, 640, 420, 300, .12, { ruled: true }); line(x, [[1290, 820], [1560, 700]], { w: 5 }); },
    draw: (x, t) => calendar(x, 760, 560, o.d0, 'พฤศจิกายน', 'พุทธศักราช 2468', ss(seg(t, o.flipAt, o.flipAt + .35)) + ss(seg(t, o.flipAt + .5, o.flipAt + .85)), o.flipAt != null && t > o.flipAt + .5 ? o.d1 : o.dm),
    cam: push(E, [820, 540, 1.04], [780, 560, 1.12]), stk: o.stk });
}
// the calendar: 24 → 25 → 26 (two page flips)
function calendarTwo(E, at, stk) {
  return deskInsert(E, { seed: 12, props: x => { paperSheet(x, 1420, 660, 420, 300, .12, { ruled: true }); line(x, [[1300, 840], [1570, 720]], { w: 5 }); },
    draw: (x, t) => { const f1 = ss(seg(t, at, at + .3)), f2 = ss(seg(t, at + .5, at + .8)); if (f1 < 1) calendar(x, 760, 560, 24, 'พฤศจิกายน', 'พุทธศักราช 2468', f1, 25); else calendar(x, 760, 560, 25, 'พฤศจิกายน', 'พุทธศักราช 2468', f2, 26); },
    cam: push(E, [820, 540, 1.04], [780, 560, 1.12]), stk });
}
export const s01calendar = E => calendarTwo(E, E.H.two, [st('สองวันต่อมา', E.H.two + .9, 1420, 300, { big: true })]);
function candleShot(E, outAt, stk) {
  return { bg: x => { room(x, { winR: true, nWin: 1, back: [380, 150, 1540, 760], seed: 13, drawBack: (x, B) => { frameOnWall(x, 960, 330, 260, 170, { land: true }); } }); rect(x, 520, 820, 880, 40, PAL.woodD, { w: 3 }); rect(x, 560, 860, 30, 220, PAL.woodD, { w: 2.6 }); rect(x, 1330, 860, 30, 220, PAL.woodD, { w: 2.6 }); candle(x, 960, 822, 1.6); },
    draw: (x, t) => { const k = 1 - ss(seg(t, outAt, outAt + .25)); flame(x, 960, 822 - 168 * 1.6, k * (t > outAt - .6 ? .8 + .2 * Math.sin(t * 40) : 1), t, 1.5); smoke(x, 960, 822 - 168 * 1.6 - 8, seg(t, outAt + .1, outAt + 3)); },
    fx: (x, t) => { const d = ss(seg(t, outAt, outAt + .6)); darken(x, .2 + .55 * d); warmth(x, .35 * (1 - d)); },
    cam: push(E, [960, 560, 1.1], [960, 520, 1.22]), stk };
}
export const s01candle = E => candleShot(E, E.H.candleOut, [st('เสด็จสวรรคต', E.H.candleOut + .4, 1500, 250, { dark: true })]);
// the King from behind in a doorway, looking at the crib in the lit room beyond
function kingLooks(E, o = {}) {
  return { bg: x => { room(x, { back: [620, 260, 1300, 700], winL: true, nWin: 3, seed: 15, drawBack: (x, B) => { rect(x, 840, 380, 240, 320, '#d6cba8', { w: 3 }); crib(x, 960, 690, .7, { col: PAL.woodL }); } }); },
    draw: (x, t) => { glowAt(x, 960, 560, 300, .6); king(x, 760, 1060, 1.55, { turn: .2, arms: 'behind' }); },
    fx: (x, t) => { darken(x, .32); warmth(x, .25); },
    cam: push(E, [880, 600, 1.08], [900, 560, 1.0]), stk: o.stk };
}
export const s01king = E => kingLooks(E, { stk: [st('รอคอยทายาทมาทั้งพระชนมชีพ', E.H.king + .6, 1450, 200), st('เพียงสองวัน', E.H.twodays, 1450, 300, { big: true })] });
function bookShot(E, o) {
  return deskInsert(E, { seed: 17, props: x => { candle(x, 1550, 900, 1.1); paperSheet(x, 400, 860, 360, 260, -.2, { ruled: true }); },
    draw: (x, t) => { book(x, 960, 520, 760, 520, 'รักโศกของรัชกาลที่ 6', 'ห้าสตรี หนึ่งบัลลังก์'); flame(x, 1550, 900 - 168 * 1.1, o.flame ? o.flame(t) : 1, t, 1); },
    fx: (x, t) => { darken(x, o.dark ? o.dark(t) : .1); warmth(x, .3); },
    cam: o.cam || push(E, [960, 540, 1.0], [960, 520, 1.1]), stk: o.stk });
}
export const s01book = E => bookShot(E, { stk: [st('นี่คือตอนจบ', E.H.end + .4, 380, 160), st('เรื่องเริ่มก่อนหน้านั้นหลายปี', E.H.story + 1.2, 1480, 160)] });

// ════════ S02 · the King of letters, alone; time passes; the throne needs an heir ════════
function study(E, o = {}) {
  return { bg: x => { room(x, { winR: true, nWin: 2, seed: 21, drawBack: (x, B) => {
      for (let s = 0; s < 4; s++) { const y = B.by0 + 90 + s * 120; rect(x, B.bx0 + 40, y, 340, 12, PAL.woodD, { w: 2 }); for (let u = B.bx0 + 50; u < B.bx0 + 370;) { const w = rnd(14, 26), h = rnd(60, 100); rect(x, u, y - h, w, h, [PAL.red, PAL.woodL, PAL.green, PAL.cream][(u | 0) % 4], { w: 1.6 }); u += w + 3; } }
      rect(x, B.bx0 + 30, B.by0 + 40, 360, B.by1 - B.by0 - 40, null, { w: 3 });
      frameOnWall(x, B.bx1 - 220, B.by0 + 200, 220, 150, { land: true });
      // a model stage (the King loved the theatre)
      rect(x, B.bx1 - 330, B.by1 - 190, 220, 140, '#7a3a30', { w: 2.6 }); rect(x, B.bx1 - 300, B.by1 - 170, 160, 100, '#d9cfb0', { w: 2 }); rect(x, B.bx1 - 340, B.by1 - 60, 240, 30, PAL.woodD, { w: 2.4 });
    } });
    rect(x, 640, 800, 640, 46, PAL.woodD, { w: 3 }); rect(x, 670, 846, 40, 240, PAL.woodD, { w: 2.6 }); rect(x, 1210, 846, 40, 240, PAL.woodD, { w: 2.6 });
    paperSheet(x, 1060, 790, 200, 40, .05, {}); rect(x, 760, 740, 70, 60, '#e2d8bd', { w: 2.4 }); candle(x, 1180, 800, .9); },
    draw: (x, t) => { flame(x, 1180, 800 - 168 * .9, 1, t, .9); king(x, 960, 1130, 1.6, { arms: 'reach' }); if (o.woman) woman(x, o.woman, 1110, 1.5, { arms: 'hold' }); o.draw?.(x, t); },
    fx: (x, t) => { darken(x, o.dark ? o.dark(t) : .22); warmth(x, .3); },
    cam: o.cam || push(E, [960, 600, 1.06], [980, 560, 1.0]), stk: o.stk };
}
export const s02desk = E => withPhoto(study(E, { stk: [big('รัชกาลที่ 6', E.P(0) + .1, { x: 300 }), st('พระปรีชาสามารถ', E.P(1) + 1.2, 300, 210)] }), 'k1', E.P(0) + .4, 1420, 530, 720, .03);
export const s02books = E => deskInsert(E, { seed: 22,
  props: x => { for (let i = 0; i < 4; i++) rect(x, 260 + i * 8, 640 - i * 70, 460 - i * 16, 70, [PAL.red, PAL.green, PAL.woodL, '#5a4a6a'][i], { w: 2.6 }); paperSheet(x, 1180, 520, 520, 640, .06, { draw: x => { txt(x, 'บทละคร', 0, -230, 56); seed(5); for (let i = 0; i < 9; i++) { const P = []; for (let u = 0; u < 360 - (i % 3) * 60; u += 12) P.push([-200 + u, -140 + i * 48 + Math.sin(u * .2 + i) * 3]); line(x, P, { w: 1.6, alpha: .45, double: false, over: 0 }); } } });
    line(x, [[1500, 900], [1760, 700]], { w: 6 }); line(x, [[1480, 920], [1500, 900]], { w: 10, ink: '#4a3a2e' }); shape(x, ellPts(560, 900, 90, 36, 20), '#d8cfba', { w: 2.4 }); },
  stk: [st('วรรณกรรม', E.H.w1, 1640, 220), st('ศิลปะ', E.P(3) + .1, 1640, 310), st('การละคร', E.P(4) + .2, 1640, 400)] });
export const s02alone = E => ({ bg: x => throneRoom(x), draw: (x, t) => king(x, 960, 1020, .95, { arms: 'behind' }), fx: x => darken(x, .2),
  cam: push(E, [960, 560, 1.0], [960, 640, 1.18]), stk: [st('ครองพระองค์เป็นโสด', E.P(5) + .6, 1500, 180), big('พระชนมายุใกล้ 40', E.H.forty - .2, { x: 1500, y: 300 })] });
export const s02watch = E => deskInsert(E, { seed: 23, props: x => { paperSheet(x, 520, 420, 380, 300, -.1, { ruled: true }); },
  draw: (x, t) => watch(x, 1060, 600, 220, t - E.T0, 2.2), cam: push(E, [1000, 560, 1.0], [1060, 600, 1.12]), stk: [st('เวลาผ่านไป', E.P(7) + .3, 420, 160)] });
export const s02heir = E => ({ bg: x => { throneRoom(x); crib(x, 960, 1000, 1.1, { col: PAL.woodL }); }, fx: x => darken(x, .18),
  cam: push(E, [960, 560, 1.12], [960, 600, 1.0]), stk: [st('พระราชภารกิจสำคัญ', E.P(8) + 1.3, 380, 170), st('พระราชโอรส · พระราชธิดา', E.P(9) + 1.2, 380, 260), st('สืบสายพระราชวงศ์', E.H.heir, 380, 350, { big: true })] });
function corridor(x, o = {}) { room(x, { back: [820, 330, 1100, 620], winL: true, winR: true, nWin: 4, wains: .7, seed: o.seed ?? 25, lamp: false }); }
export const s02five = E => ({ bg: x => corridor(x),
  draw: (x, t) => { for (let i = 0; i < 5; i++) { const k = ss(seg(t, E.P(11) + .4 + i * .3, E.P(11) + .8 + i * .3)); x.save(); x.globalAlpha = k; woman(x, 840 + i * 62, 650, .46, { seed: 30 + i }); x.restore(); } king(x, 700, 1120, 1.6, { arms: 'behind', turn: -.2 }); },
  fx: x => darken(x, .3), cam: push(E, [900, 600, 1.0], [940, 580, 1.14]), stk: [st('เลือกคู่ครอง', E.P(11) + 1.6, 1500, 180), st('เรื่องที่ไม่มีใครคาดคิด', E.P(12) + 1.2, 1500, 270)] });

// ════════ the five women (black silhouettes, named by stickers) ════════
function silShot(E, o) {
  return { bg: x => o.garden ? gardenNight(x, { lit: [1, 0, 1, 0, 1] }) : palaceRoom(x, { seed: 40 + o.n }),
    draw: (x, t) => { const k = ss(seg(t, E.T0 + .1, E.T0 + .7)); if (o.photo && globalThis.PHOTOS?.[o.photo]) photoPrint(x, o.photo, o.px ?? 1180, 520, o.ph ?? 720, o.rot ?? .03, seg(t, E.T0 + .15, E.T0 + .75)); else { x.save(); x.globalAlpha = k; woman(x, o.x ?? 1100, o.garden ? 1000 : 1040, o.s ?? 1.55, { seed: 50 + o.n, garland: o.garland }); x.restore(); } for (let i = 0; i < 5; i++) { const on = i < o.n; shape(x, ellPts(1500 + i * 64 - 128 + 140, 950, 20, 20, 14), i === o.n - 1 ? '#c89a50' : on ? '#7a7064' : '#d2cab4', { w: 2.4 }); } },
    fx: x => darken(x, o.garden ? .1 : .18),
    cam: push(E, [1060, 560, 1.0], [1100, 520, 1.12]), stk: [big(`หญิงคนที่ ${o.n}`, E.T0 + .35, { x: 400, y: 120 }), ...o.stk] };
}
// ════════ S03 · the first: engagement, then broken ════════
export const s03sil = E => silShot(E, { n: 1, photo: 'w1', stk: [st('หม่อมเจ้าวรรณวิมล วรวรรณ', E.P(1) + .4, 400, 230), st('พระวรกัญญาปทาน', E.P(2) + 2.4, 400, 320), st('พระองค์เจ้าวัลลภาเทวี', E.P(2) + 4.6, 400, 410), st('พระคู่หมั้น', E.P(3) + .1, 400, 500, { big: true })] });
const engagePaper = x => decree(x, 640, 820, 'ประกาศ', ['เรื่อง การหมั้น', 'พระวรกัญญาปทาน'], { rows: 7, seal: 1 });
export const s03letter = E => deskInsert(E, { seed: 33,
  draw: (x, t) => tearable(x, 900, 560, 640, 820, eo(seg(t, E.H.snap, E.H.snap + .5)), engagePaper),
  cam: push(E, [900, 560, 1.02], [900, 560, 1.1]), shake: t => 6 * Math.max(0, 1 - Math.abs(t - E.H.snap) * 4),
  stk: [big('ราว 8 เดือน', E.P(4) + 1.4, { x: 1560 }), st('ถอนหมั้น', E.H.snap + .1, 1560, 240, { big: true, dark: true })] });
export const s03apart = E => ({ bg: x => palaceRoom(x, { seed: 34 }),
  draw: (x, t) => { const u = eio(seg(t, E.T0 + .3, E.T0 + 2.5)); king(x, 760 - 120 * u, 1040, 1.4, { turn: -.4 }); woman(x, 1160 + 140 * u, 1040, 1.35, { seed: 51 }); },
  fx: x => darken(x, .22), cam: push(E, [960, 560, 1.06], [960, 560, 1.0]), stk: [st('เหตุผลที่ปรากฏ', E.P(5) + .2, 960, 150), st('พระราชอัธยาศัยไม่ต้องกัน', E.P(6) + .6, 960, 240, { big: true })] });
export const s03dais = E => ({ bg: x => { palaceRoom(x, { seed: 35 }); rect(x, 560, 820, 800, 60, PAL.gold, { w: 3 }); rect(x, 600, 760, 720, 60, PAL.woodL, { w: 3 }); shape(x, ellPts(960, 750, 120, 24, 24), PAL.gold, { w: 2.6 }); shape(x, [[930, 750], [950, 690], [990, 700], [990, 750]], '#e9e1cc', { w: 2.4 }); candle(x, 720, 760, .9); candle(x, 1200, 760, .9); for (const cx of [700, 1220]) { line(x, [[cx - 80, 520], [cx, 600], [cx + 80, 520]], { w: 2 }); for (let i = 0; i < 9; i++) ell(x, cx - 80 + i * 20, 520 + Math.sin(i / 8 * Math.PI) * 80, 7, 7, '#ece4cf', { w: 1.6 }); } },
  fx: (x, t) => darken(x, .2 + .25 * ss(seg(t, E.T0 + 1, E.T1))), cam: push(E, [960, 640, 1.0], [960, 680, 1.12]), stk: [st('ก่อนถึงวันอภิเษก', E.Pe(7) - 2.2, 1500, 200, { big: true })] });
function windowShot(E, o = {}) {
  return { bg: x => { room(x, { back: [300, 100, 1620, 820], seed: 37, wains: .78, lamp: false, drawBack: (x, B) => {
      x.save(); shape(x, [[640, 760], [640, 330], [960, 180], [1280, 330], [1280, 760]], null, { ink: false }); x.beginPath(); x.moveTo(640, 760); x.lineTo(640, 330); x.lineTo(960, 180); x.lineTo(1280, 330); x.lineTo(1280, 760); x.closePath(); x.clip();
      x.translate(0, 0); nightSky(x, { moon: [1120, 300], h: 900 }); hall(x, 900, 700, 460, 300, { lit: [0, 0, 0, 0, 0], shade: .3 }); x.restore();
      line(x, [[640, 760], [640, 330], [960, 180], [1280, 330], [1280, 760], [640, 760]], { w: 4 }); line(x, [[960, 180], [960, 760]], { w: 3 }); line(x, [[640, 500], [1280, 500]], { w: 3 });
    } }); },
    draw: (x, t) => { const k = o.lit ? ss(seg(t, o.lit, o.lit + .8)) : 0; if (k > 0) { x.save(); x.globalAlpha = k; const wx = 900 - 230 + 2.5 * 92; shape(x, [[wx - 20, 670], [wx - 20, 620], [wx, 605], [wx + 20, 620], [wx + 20, 670]], PAL.glow, { w: 2 }); x.restore(); glowAt(x, wx, 640, 90, k); }
      if (o.king !== false) king(x, 960, 1140, 1.7, { arms: 'behind' }); if (o.mother) woman(x, 980, 1120, 1.6, { baby: true, seed: 55 }); o.draw?.(x, t); },
    fx: x => darken(x, .3), cam: push(E, [960, 560, 1.0], [960, 470, 1.14]), stk: o.stk };
}
export const s03window = E => windowShot(E, { lit: E.H.heart, stk: [st('หัวใจผูกพันอยู่กับใคร?', E.P(9) + .4, 1560, 180, { big: true })] });

// ════════ S04 · the second: love in the garden; the throne waits ════════
export const s04sil = E => silShot(E, { n: 2, garden: true, garland: true, photo: 'w2', px: 1290, stk: [st('หม่อมเจ้าวรรณพิมล วรวรรณ', E.P(0) + .8, 400, 230), st('น้องต่างมารดาของพระคู่หมั้นเดิม', E.P(1) + 1, 400, 320), st('พระนางเธอลักษมีลาวัณ', E.P(3) + .1, 400, 420, { big: true })] });
function walkGarden(E, o) {
  return { bg: x => gardenNight(x),
    draw: (x, t) => { const tl = t - E.T0, p = o.pos(t); king(x, p[0], 1000, 1.05, { walk: o.walk ? tl * 6 : null, seed: 11 }); woman(x, p[1], 1000, 1.0, { walk: o.walk ? tl * 6 + 2 : null, garland: true, seed: 52 });
      for (let i = 0; i < 12; i++) { const ph = i * 1.9; const fx = 200 + i * 140 + 40 * Math.sin(tl * .5 + ph), fy = 700 + 80 * Math.sin(tl * .4 + ph * 1.3); glowAt(x, fx, fy, 26, (o.ff ?? 1) * (.5 + .5 * Math.sin(tl * 2 + ph)), '230,240,170'); } },
    fx: x => darken(x, .12), cam: o.cam || push(E, [900, 640, 1.08], [1040, 640, 1.08]), stk: o.stk };
}
export const s04walk = E => walkGarden(E, { walk: true, pos: t => { const w = (t - E.T0) * 34; return [600 + w, 690 + w]; }, stk: [st('สนิทสนมเกินธรรมเนียม', E.P(4) + 2, 1500, 180), st('เหมือนหนุ่มสาวทั่วไป', E.P(5) + .4, 1500, 270)] });
export const s04throne = E => ({ bg: x => throneRoom(x), draw: (x, t) => { king(x, 930, 980, .7, { seed: 11 }); woman(x, 1000, 980, .68, { garland: true, seed: 52 }); }, fx: x => darken(x, .25),
  cam: push(E, [960, 760, 1.25], [960, 520, 1.0]), stk: [st('ไม่ได้มีเพียงคนสองคน', E.P(6) + 2.4, 1500, 180), st('ราชบัลลังก์รอรัชทายาท', E.P(7) + .8, 1500, 270, { big: true })] });
export const s04garland = E => deskInsert(E, { seed: 44,
  draw: (x, t) => { const cx = 960, cy = 520; for (let i = 0; i < 40; i++) { const a = i / 40 * TAU, px = cx + Math.cos(a) * 300, py = cy + Math.sin(a) * 170; let fall = 0; for (const [k, at] of [[7, E.H.petal1], [19, E.H.petal2], [31, E.H.petal3]]) if (i === k) fall = seg(t, at, at + 1.6); x.save(); x.translate(px + fall * 40, py + fall * fall * 260); x.rotate(fall * 4); x.globalAlpha = 1 - fall * .3; shape(x, ellPts(0, 0, 16, 14, 12), '#eee8d6', { w: 2, double: false }); shape(x, ellPts(0, 0, 5, 5, 8), '#d9c98f', { w: 1, double: false }); x.restore(); } shape(x, [[cx - 20, cy + 170], [cx + 20, cy + 170], [cx + 14, cy + 300], [cx - 14, cy + 300]], '#8a4a3c', { w: 2 }); },
  cam: push(E, [960, 560, 1.0], [960, 600, 1.12]), stk: [st('จะยืนอยู่ได้นานเพียงใด', E.P(10) + .3, 1520, 180, { big: true })] });

// ════════ S05 · apart; the villa; 29 August 2504 ════════
export const s05apart = E => walkGarden(E, { walk: true, ff: .3, pos: t => { const u = eio(seg(t, E.H.apart - .5, E.H.apart + 4)); return [860 - 360 * u, 960 + 420 * u]; }, cam: push(E, [960, 640, 1.08], [960, 620, 1.0]), stk: [st('ไม่เป็นอย่างที่หวัง', E.P(0) + 2.2, 1500, 180), st('ไม่มีพระราชโอรสธิดา', E.P(1) + .5, 1500, 270)] });
function villaShot(E, o) {
  return { bg: x => { if (o.night) nightSky(x, { moon: [380, 170], h: 700 }); else { const g = x.createLinearGradient(0, 0, 0, 700); g.addColorStop(0, '#bdb7a0'); g.addColorStop(1, '#d9d3bd'); x.fillStyle = g; x.fillRect(-20, -20, 1960, 740); for (let i = 0; i < 6; i++) shape(x, ellPts(rnd(0, 1920), rnd(80, 300), rnd(120, 260), rnd(20, 34), 24), '#e2ddc9', { w: 1.6, alpha: .5 }); }
      tree(x, 240, 760, 120); tree(x, 1700, 760, 130); palm(x, 1500, 740, 300); villa(x, 960, 760, 760, { lit: o.night ? (i, fy) => i === 3 && fy < 700 : null });
      ground(x, 760, PAL.floor); rect(x, -20, 820, 1960, 50, PAL.wall2, { w: 3 }); for (let u = 0; u < 1960; u += 40) line(x, [[u, 820], [u, 760]], { w: 3 });
      rect(x, 840, 700, 240, 160, null, { ink: false }); rect(x, 820, 640, 30, 230, PAL.wall2, { w: 3 }); rect(x, 1070, 640, 30, 230, PAL.wall2, { w: 3 });
      rect(x, 830, 600, 260, 56, '#d9d0b6', { w: 3 }); txt(x, 'วังลักษมีวิลาศ', 960, 630, 32, { col: '#3e352c' }); },
    draw: (x, t) => { if (o.night) { const k = 1 - ss(seg(t, E.H.dark, E.H.dark + .15)); const wx = 960 - 380 + 3.5 * 152; glowAt(x, wx, 760 - 760 * .62 * .48 - 80, 120, k); } if (o.walker) { const u = seg(t, E.T0 + .4, E.T0 + 5); x.save(); x.globalAlpha = 1 - ss(seg(u, .8, 1)); woman(x, 960, 1080 - 230 * u, 1.2 - .7 * u, { walk: t * 6, seed: 52 }); x.restore(); } },
    fx: (x, t) => { darken(x, o.night ? .35 + .3 * ss(seg(t, E.H.dark, E.H.dark + .2)) : .12); },
    cam: push(E, [960, 600, 1.0], [960, 560, 1.12]), stk: o.stk };
}
export const s05villa = E => villaShot(E, { walker: true, stk: [st('แยกไปประทับต่างหาก', E.P(3) + 1.6, 380, 170), st('ห่างไกลจากราชสำนัก', E.P(4) + 3, 380, 260)] });
export const s05years = E => villaShot(E, { night: true, stk: [st('หลายสิบปีต่อมา', E.H.years, 1560, 200), big('29 สิงหาคม 2504', E.H.date + .2, { x: 1560, y: 100 })] });

// ════════ S06 · the third: the wedding, beside him to the end ════════
export const s06sil = E => silShot(E, { n: 3, photo: 'w3', stk: [st('คุณเปรื่อง สุจริตกุล', E.P(1) + .3, 400, 230), st('ธิดาเจ้าพระยาสุธรรมมนตรี', E.H.father, 400, 320)] });
export const s06wedding = E => deskInsert(E, { seed: 61,
  props: x => { paperSheet(x, 1340, 560, 520, 680, .05, { draw: x => decree(x, 520, 680, 'บันทึก', ['การอภิเษกสมรส'], { rows: 8, seal: 1 }) }); shape(x, ellPts(620, 620, 300, 130, 36), PAL.gold, { w: 3 }); shape(x, ellPts(620, 600, 250, 100, 36), '#c8ad72', { w: 2 });
    shape(x, [[560, 600], [600, 520], [680, 540], [690, 600]], '#ebe3cf', { w: 2.6 }); for (let i = 0; i < 26; i++) { const a = i / 26 * TAU; ell(x, 620 + Math.cos(a) * 200, 600 + Math.sin(a) * 76, 9, 9, '#f0ead8', { w: 1.6 }); } },
  stk: [big('27 ตุลาคม 2464', E.H.date, { x: 480, y: 120 }), st('พระสุจริตสุดา', E.H.title, 480, 240, { big: true })] });
export const s06beside = E => study(E, { woman: 1260, cam: push(E, [1060, 600, 1.0], [1080, 580, 1.08]), stk: [st('สุขุม · นิ่ง', E.P(6) + .4, 380, 170), st('ถวายงานใกล้ชิด', E.P(7) + 1, 380, 260), st('จนวาระสุดท้ายของรัชกาล', E.P(7) + 3, 380, 350)] });
export const s06crib = E => nursery(E, { baby: false, cand: false, dark: t => .45, warm: () => 0,
  draw: (x, t) => { const k = ss(seg(t, E.H.door, E.H.door + 1.2)); if (k > 0) { x.save(); x.globalAlpha = k; shape(x, [[520, 720], [520, 420], [640, 420], [640, 720]], PAL.glow, { w: 3 }); x.restore(); glowAt(x, 580, 600, 300, k); } },
  stk: [st('ยังไม่มีทายาท', E.P(9) + 3.4, 1500, 180), st('ความหวังจะมาจากที่ใด?', E.P(10) + 1.2, 1500, 270, { big: true })] });

// ════════ S07 · the fourth: queen, then the hope fails ════════
export const s07sil = E => deskInsert(E, { seed: 70,
  draw: (x, t) => { photoPrint(x, 'p2', 700, 540, 700, -.04, seg(t, E.T0 + .1, E.T0 + .6)); for (let i = 0; i < 5; i++) shape(x, ellPts(1330 + i * 64, 900, 20, 20, 14), i === 3 ? '#c89a50' : i < 3 ? '#7a7064' : '#d2cab4', { w: 2.4 }); },
  cam: push(E, [880, 540, 1.0], [860, 530, 1.06]),
  stk: [big('หญิงคนที่ 4', E.T0 + .35, { x: 1460, y: 200 }), st('คุณประไพ สุจริตกุล', E.P(0) + .5, 1460, 320), st('น้องสาวของพระสุจริตสุดา', E.P(1) + .3, 1460, 410), st('พระอินทราณี', E.P(3) + .1, 1460, 510, { big: true })] });
export const s07news = E => nursery(E, { baby: false, flame: t => ss(seg(t, E.H.hope - .3, E.H.hope + .5)), warm: t => .4 * ss(seg(t, E.H.hope, E.H.hope + 2)), dark: t => .45 - .25 * ss(seg(t, E.H.hope, E.H.hope + 2)),
  stk: [st('ข่าวการทรงพระครรภ์', E.P(4) + .5, 1500, 180), st('ความหวังกลับมาอีกครั้ง', E.P(5) + 1, 1500, 270, { big: true })] });
const queenPaper = (s = 1) => x => decree(x, 620, 800, 'ประกาศ', ['สถาปนา', 'สมเด็จพระนางเจ้าอินทรศักดิศจี', 'พระบรมราชินี'], { rows: 5, seal: s });
export const s07decree = E => withPhoto(deskInsert(E, { seed: 71,
  draw: (x, t) => { paperSheet(x, 900, 560, 620, 800, -.03, { draw: queenPaper(ss(seg(t, E.H.queen2 + .2, E.H.queen2 + .35))) }); const u = seg(t, E.H.queen2 - .2, E.H.queen2 + .3); if (u > 0 && u < 1) { const y = 960 - 300 * Math.sin(u * Math.PI); shape(x, [[1110, y - 160], [1170, y - 160], [1180, y], [1100, y]], PAL.wood, { w: 3 }); shape(x, ellPts(1140, y + 10, 70, 22, 20), '#8a3428', { w: 2.6 }); } },
  shake: t => 7 * Math.max(0, 1 - Math.abs(t - E.H.queen2 - .25) * 5), stk: [st('พระบรมราชินี', E.H.queen2 + .4, 1560, 200, { big: true })] }), 'w4', E.H.queen2 + .8, 1520, 640, 600, .05);
export const s07loss = E => nursery(E, { baby: false, flame: t => 1 - ss(seg(t, E.H.fail, E.H.fail + .2)), smoke: t => seg(t, E.H.fail + .1, E.H.fail + 3), warm: t => .4 * (1 - ss(seg(t, E.H.fail, E.H.fail + .6))), dark: t => .2 + .35 * ss(seg(t, E.H.fail, E.H.fail + .6)),
  stk: [st('ความหวังไม่เป็นจริง', E.P(8) + 1.2, 1500, 180, { dark: true })] });
export const s07strip = E => deskInsert(E, { seed: 72,
  draw: (x, t) => { const dx = -900 * eio(seg(t, E.P(12) + .3, E.P(12) + 1.3)); paperSheet(x, 900 + dx, 560, 620, 800, -.03, { draw: x => { queenPaper(1)(x); strike(x, -260, -148, 520, ss(seg(t, E.H.uncrown, E.H.uncrown + .5))); } }); },
  stk: [st('ลดพระอิสริยยศ', E.H.uncrown + .2, 1560, 200, { dark: true }), st('แยกไปประทับต่างหาก', E.P(12) + .3, 1560, 300)] });
export const s07corridor = E => ({ bg: x => corridor(x, { seed: 26 }),
  draw: (x, t) => { const u = seg(t, E.T0 + .2, E.T1); woman(x, 960, lerp(1080, 640, u), lerp(1.5, .4, u), { walk: t * 5, seed: 54 }); },
  fx: (x, t) => darken(x, .25 + .25 * seg(t, E.T0, E.T1)), cam: push(E, [960, 600, 1.0], [960, 560, 1.1]), stk: [st('ความหวังของแผ่นดิน', E.P(13) + .8, 1500, 180), st('ถอยออกมาอย่างเงียบ ๆ', E.P(14) + 1, 1500, 270)] });

// ════════ S08 · the fifth: the theatre, the title, the hope comes true ════════
export const s08sil = E => silShot(E, { n: 5, photo: 'w5a', stk: [st('คุณเครือแก้ว อภัยวงศ์', E.P(0) + 1, 400, 230, { big: true })] });
export const s08theatre = E => ({
  bg: x => { rect(x, -20, -20, 1960, 1120, '#2e2924', { ink: false }); rect(x, 360, 160, 1200, 620, '#d8c9a0', { w: 3 }); tree(x, 620, 640, 70); tree(x, 1300, 650, 80); thaiRoof(x, 960, 560, 420, 200, { tiers: 2 }); rect(x, 360, 640, 1200, 140, PAL.woodL, { w: 3 }); grain(x, 360, 640, 1200, 140);
    shape(x, [[260, -20], [1660, -20], [1660, 160], [1560, 160], [1560, 800], [1660, 800], [1660, 1100], [260, 1100], [260, 800], [360, 800], [360, 160], [260, 160]], '#5a2a22', { w: 3 }); for (let u = 400; u < 1560; u += 60) line(x, [[u, 100], [u + 30, 160]], { w: 1.6, alpha: .5 }); hatch(x, rectPts(260, -20, 1400, 180), { gap: 8, alpha: .2 }); },
  draw: (x, t) => { const o = eio(seg(t, E.H.stage, E.H.stage + 1.8)); woman(x, 960 + 40 * Math.sin(t * .8), 720, .9, { seed: 56, garland: true }); for (const sx of [-1, 1]) { const cx = 960 + sx * lerp(300, 600, o); shape(x, [[cx - 300, 140], [cx + 300, 140], [cx + 300, 800], [cx - 300, 800]], '#8a3a2c', { w: 3 }); for (let i = -5; i <= 5; i++) line(x, [[cx + i * 54, 150], [cx + i * 56, 790]], { w: 1.4, alpha: .5, double: false }); }
    for (let r = 0; r < 2; r++) for (let i = 0; i < 9; i++) { const sx = 160 + i * 210 + r * 60, sy = 960 + r * 110; if (r === 0 && i === 3) continue; shape(x, [[sx - 70, sy + 160], [sx - 70, sy], [sx - 50, sy - 40], [sx + 50, sy - 40], [sx + 70, sy], [sx + 70, sy + 160]], '#3a2a22', { w: 2.6 }); }
    king(x, 790, 1230, 1.5, { arms: 'down' }); glowAt(x, 960, 500, 500, .4); },
  fx: x => darken(x, .15), cam: push(E, [960, 600, 1.08], [960, 520, 1.0]), stk: [big('พ.ศ. 2467', E.H.year), st('ผ่านการแสดงละคร', E.P(1) + 2.6, 1690, 210)] });
export const s08decree = E => withPhoto(deskInsert(E, { seed: 81, draw: (x, t) => paperSheet(x, 900, 560, 640, 800, .02, { draw: x => decree(x, 640, 800, 'ประกาศ', ['สถาปนา', 'พระนางเจ้าสุวัทนา', 'พระวรราชเทวี'], { rows: 5, seal: ss(seg(t, E.H.title, E.H.title + .3)) }) }),
  stk: [st('พระนางเจ้าสุวัทนา พระวรราชเทวี', E.H.title + .3, 1500, 200)] }), 'w5b', E.H.title + .8, 1520, 640, 600, .04);
export const s08hope = E => nursery(E, { baby: t => t > E.H.hope, warm: t => .2 + .3 * ss(seg(t, E.H.hope, E.H.hope + 1.5)), stk: [st('ความหวังเป็นจริง', E.P(4) + 2.2, 1500, 180, { big: true })] });

// ════════ S09 · born on the 24th; the 26th; mother and child; growing up ════════
export const s09night = E => palaceNight(E, { stk: [big('24 พฤศจิกายน 2468', E.H.date + .3)] });
export const s09crib = E => nursery(E, { baby: true, stk: [st('สมเด็จเจ้าฟ้าเพชรรัตนราชสุดา', E.H.name, 1380, 220), st('ประสูติ', E.H.name + 1.6, 1380, 310, { big: true })] });
export const s09calendar = E => calendarTwo(E, E.H.cal, [st('สองวันต่อมา', E.H.two - .2, 1420, 300), big('26 พฤศจิกายน', E.H.cal + 1, { x: 1420, y: 170 })]);
export const s09candle = E => candleShot(E, E.H.candleOut, [st('เสด็จสวรรคต', E.H.candleOut + .4, 1500, 250, { dark: true })]);
export const s09mother = E => withPhoto(windowShot(E, { king: false, mother: true, stk: [st('พระนางเจ้าสุวัทนา', E.P(4) + .8, 380, 170), st('เลี้ยงดูโดยปราศจากพระราชบิดา', E.P(4) + 4, 380, 260)] }), 'w5c', E.P(4) + 1.4, 1360, 560, 720, .03);
export const s09grow = E => ({ bg: x => { palaceRoom(x, { seed: 91 }); shape(x, ellPts(1300, 420, 110, 140, 30), PAL.gold, { w: 3.4 }); shape(x, ellPts(1300, 420, 86, 114, 30), '#a9a28c', { w: 2 }); x.save(); x.translate(1300, 470); x.scale(.5, .5); king(x, 0, 120, 1, { seed: 11 }); x.restore(); line(x, [[1300, 260], [1300, 220]], { w: 2 }); },
  draw: (x, t) => { const k = t < E.H.grow1 ? 0 : t < E.H.grow2 ? .5 : 1; const sz = [.7, 1.0, 1.35][k * 2]; woman(x, 980, 1040, sz, { seed: 57 }); },
  fx: (x, t) => { const d = Math.max(1 - Math.abs(t - E.H.grow1) / .3, 1 - Math.abs(t - E.H.grow2) / .3, 0); darken(x, .2 + .6 * ss(d)); },
  cam: push(E, [1080, 600, 1.0], [1160, 520, 1.12]), stk: [st('ความหวังของราชวงศ์', E.P(5) + 2, 400, 180), st('ความทรงจำถึงพระบิดา', E.H.look, 400, 270, { big: true })] });

// ════════ S10 · five lives in one notebook; the throne; two people meet, the lamp goes out ════════
export const s10book = E => {
  const H = E.H, rows = [['1. ม.จ.วรรณวิมล', 'ถอนหมั้นก่อนอภิเษก', H.k1, H.f1], ['2. พระนางเธอลักษมีลาวัณ', 'แยกทาง', H.k2, H.f2], ['3. พระสุจริตสุดา', 'เคียงข้างจนวาระสุดท้าย', H.k3, H.f3 + 1], ['4. พระอินทราณี', 'ความหวังที่ไม่เป็นจริง', H.k4, H.f4], ['5. พระนางเจ้าสุวัทนา', 'ให้กำเนิดพระราชธิดา', H.k5, H.f5]];
  const cam = [[0, [960, 540, 1.0]], [H.k1 - .5, [760, 470, 1.25]], [H.k3 - .5, [760, 600, 1.25]], [H.k5 - .5, [760, 760, 1.25]], [H.king, [960, 560, 1.05]], [E.T1 + .4, [960, 540, 1.0]]];
  return deskInsert(E, { seed: 101, props: x => { notebook(x, 960, 560, 1400, 860); line(x, [[1620, 980], [1820, 760]], { w: 6 }); },
    draw: (x, t) => { write(x, 'ผู้หญิงทั้งห้าคน', 320, 230, 48, ss(seg(t, H.show, H.show + 1.2)), { col: '#2b2621' });
      rows.forEach(([n, f, k, fa], i) => { const y = 340 + i * 124; write(x, n, 330, y, 40, seg(t, k - .2, k + .8)); write(x, f, 1000, y, 38, seg(t, fa - .2, fa + .9), { col: i === 4 ? '#8a3428' : '#2c3a5c' }); if (i < 4 && t > fa + .9) strike(x, 990, y + 4, 480, 0); if (t > k + .3) shape(x, [[290, y - 6], [300, y + 8], [318, y - 16]], null, { w: 3, ink: '#8a3428', double: false }); });
      write(x, '...สูญเสียพระสวามีในอีกสองวัน', 1000, 340 + 5 * 124 - 30, 34, seg(t, H.king - .4, H.king + 1.2), { col: '#5a4a3e' }); },
    camLinear: false, cam, stk: [] });
};
export const s10five = E => ({ bg: x => throneRoom(x),
  draw: (x, t) => { for (let i = 0; i < 5; i++) woman(x, 760 + i * 100, 1000, .72, { seed: 60 + i, garland: i === 1 }); },
  fx: x => darken(x, .25), cam: push(E, [960, 700, 1.2], [960, 540, 1.0]), stk: [st('ไม่ได้มีเพียงความรักของกษัตริย์', E.P(15) + 1.2, 960, 140)] });
// the five photographs laid out on the desk, one after another
export const s10photos = E => deskInsert(E, { seed: 103,
  draw: (x, t) => { const L = [['w1', 300, 580, -.06], ['w2', 630, 540, .04], ['w3', 960, 590, -.02], ['w4', 1290, 550, .05], ['w5a', 1620, 590, -.04]]; L.forEach(([k, px, py, r], i) => photoPrint(x, k, px, py, 440, r, seg(t, E.T0 + .2 + i * .45, E.T0 + .7 + i * .45))); },
  cam: push(E, [960, 520, 1.0], [960, 520, 1.06]), stk: [st('ความคาดหวังของราชบัลลังก์', E.P(16) + 4, 960, 150, { big: true }), ...['วัลลภาเทวี', 'ลักษมีลาวัณ', 'สุจริตสุดา', 'อินทรศักดิศจี', 'สุวัทนา'].map((n, i) => st(n, E.T0 + .7 + i * .45, 300 + i * 330, 860, { size: 30 }))] });
export const s10end = E => {
  const H = E.H;
  return { bg: x => gardenNight(x, { lit: [0, 1, 0, 0, 0] }),
    draw: (x, t) => { const m = eio(seg(t, H.meet - 2, H.meet + .6)); const off = ss(seg(t, H.off, H.off + .15)); king(x, lerp(520, 890, m), 1000, 1.05, { walk: m < 1 ? t * 6 : null, seed: 11 }); woman(x, lerp(1400, 1030, m), 1000, 1.0, { walk: m < 1 ? t * 6 + 2 : null, seed: 58 });
      // a lantern on its post between them
      line(x, [[960, 1000], [960, 760]], { w: 4 }); shape(x, [[930, 760], [990, 760], [980, 700], [940, 700]], PAL.wood, { w: 2.4 }); shape(x, [[938, 755], [982, 755], [976, 705], [944, 705]], off ? '#4b4a44' : PAL.glow, { w: 2 }); glowAt(x, 960, 730, 340, .7 * (1 - off)); },
    fx: (x, t) => { const off = ss(seg(t, H.off, H.off + .15)); darken(x, .15 + .7 * off, '#11141a');
      const k = ss(seg(t, H.ttl, H.ttl + 1.4)); if (k > 0) { x.save(); x.globalAlpha = k; x.translate(960, 500); book(x, 0, 0, 1000, 480, 'รักโศกของรัชกาลที่ 6', 'ห้าสตรี หนึ่งบัลลังก์ และความรักที่ไม่อาจกำหนดชะตาได้'); x.restore(); } },
    cam: push(E, [960, 640, 1.12], [960, 620, 1.0]), stk: [st('ความรักทำให้คนสองคนได้พบกัน', E.P(18) + .6, 960, 150), st('แต่ไม่อาจกำหนดตอนจบของชีวิต', E.P(19) + 1, 960, 240, { big: true, out: H.off })] };
};

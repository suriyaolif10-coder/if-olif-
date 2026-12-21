// ink.js — sepia storybook drawing kit: wobbly fineliner lines, flat muted fills, hatching, grime.
// Everything is seeded, so every render worker draws the same picture.
import { mulberry } from './lib.js';

export const INK = '#26211c';
export const PAL = {
  paper: '#ece6d6', cream: '#e4dcc8', wall: '#b8b29a', wall2: '#a39d85', wallD: '#86806a',
  wood: '#6e5a47', woodL: '#8a7560', woodD: '#4a3c30', floor: '#9c927a', floorD: '#7c735f',
  night: '#454d57', nightL: '#646b70', nightD: '#2c3238', glow: '#efdcaa', gold: '#b89a5c',
  black: '#1e1a16', cloth: '#7d6a58', green: '#6f7458', greenD: '#4f5440', red: '#8a4a3c', sky: '#c9c3ad',
};
let R = mulberry(1);
export const seed = n => { R = mulberry(n | 0); };
export const rnd = (a = 0, b = 1) => a + (b - a) * R();
const J = a => (R() - .5) * 2 * a;

// jittered polyline, subdivided; returns the point list
function wob(pts, close, jit) {
  const P = [], n = pts.length, segs = close ? n : n - 1;
  for (let i = 0; i < segs; i++) {
    const a = pts[i], b = pts[(i + 1) % n], L = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.max(1, Math.ceil(L / 26));
    for (let s = 0; s < k; s++) { const u = s / k; P.push([a[0] + (b[0] - a[0]) * u + J(jit), a[1] + (b[1] - a[1]) * u + J(jit)]); }
  }
  if (!close) { const a = pts[n - 1]; P.push([a[0] + J(jit), a[1] + J(jit)]); }
  return P;
}
function trace(x, P, close) { x.beginPath(); x.moveTo(P[0][0], P[0][1]); for (let i = 1; i < P.length; i++) x.lineTo(P[i][0], P[i][1]); if (close) x.closePath(); }

// a fineliner stroke (two passes: a firm line and a faint second line slightly off)
export function line(x, pts, o = {}) {
  const w = o.w ?? 3, jit = o.jit ?? 1.1, close = !!o.close;
  x.save(); x.lineCap = 'round'; x.lineJoin = 'round'; x.strokeStyle = o.ink || INK;
  let p = pts;
  if (!close && o.over !== false && pts.length >= 2) {   // overshoot the ends a little
    const a = pts[0], b = pts[1], c = pts[pts.length - 2], d = pts[pts.length - 1], ov = o.over ?? 4;
    const la = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, ld = Math.hypot(d[0] - c[0], d[1] - c[1]) || 1;
    p = [[a[0] + (a[0] - b[0]) / la * ov * R(), a[1] + (a[1] - b[1]) / la * ov * R()], ...pts.slice(1, -1), [d[0] + (d[0] - c[0]) / ld * ov * R(), d[1] + (d[1] - c[1]) / ld * ov * R()]];
    if (pts.length === 2) p = [p[0], p[p.length - 1]];
  }
  x.globalAlpha = o.alpha ?? 1; x.lineWidth = w; trace(x, wob(p, close, jit), close); x.stroke();
  if (o.double !== false) { x.globalAlpha = (o.alpha ?? 1) * .32; x.lineWidth = w * .55; trace(x, wob(p, close, jit * 1.6), close); x.stroke(); }
  x.restore();
}
// filled shape + ink outline; the fill is a touch off-register like a wash
export function shape(x, pts, fill, o = {}) {
  if (fill) { x.save(); x.fillStyle = fill; x.globalAlpha = o.fillAlpha ?? 1; const P = wob(pts, true, .8); x.translate(o.mis ?? J(1.2), o.mis ?? J(1.2)); trace(x, P, true); x.fill(); x.restore(); }
  if (o.ink !== false) line(x, pts, { ...o, close: true });
}
export const rectPts = (x0, y0, w, h) => [[x0, y0], [x0 + w, y0], [x0 + w, y0 + h], [x0, y0 + h]];
export const ellPts = (cx, cy, rx, ry, n = 36, a0 = 0, a1 = Math.PI * 2) => { const P = []; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; P.push([cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]); } return P; };
export const rect = (x, x0, y0, w, h, fill, o) => shape(x, rectPts(x0, y0, w, h), fill, o);
export const ell = (x, cx, cy, rx, ry, fill, o) => shape(x, ellPts(cx, cy, rx, ry, 36, 0, Math.PI * 2 * 35 / 36), fill, o);

// hatching inside a clip path (pts), for shade
export function hatch(x, pts, o = {}) {
  const gap = o.gap ?? 9, ang = o.ang ?? -.9, w = o.w ?? 1.3;
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [px, py] of pts) { x0 = Math.min(x0, px); y0 = Math.min(y0, py); x1 = Math.max(x1, px); y1 = Math.max(y1, py); }
  x.save(); trace(x, pts, true); x.clip(); x.strokeStyle = o.ink || INK; x.globalAlpha = o.alpha ?? .35; x.lineWidth = w; x.lineCap = 'round';
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, D = Math.hypot(x1 - x0, y1 - y0) / 2 + 10, ca = Math.cos(ang), sa = Math.sin(ang);
  for (let d = -D; d <= D; d += gap) { const ax = cx + d * -sa, ay = cy + d * ca; x.beginPath(); x.moveTo(ax - ca * D + J(2), ay - sa * D + J(2)); x.lineTo(ax + ca * D + J(2), ay + sa * D + J(2)); x.stroke(); }
  x.restore();
}
// soft blotches (stains, damp, dust) inside a region
export function mottle(x, x0, y0, w, h, o = {}) {
  x.save(); if (o.clip) { trace(x, o.clip, true); x.clip(); }
  const n = o.n ?? Math.round(w * h / 9000);
  for (let i = 0; i < n; i++) { const cx = x0 + R() * w, cy = y0 + R() * h, r = (o.r0 ?? 20) + R() * (o.r1 ?? 90); const g = x.createRadialGradient(cx, cy, 0, cx, cy, r);
    const dark = R() < (o.dark ?? .6); const c = dark ? (o.dc || '40,30,20') : (o.lc || '255,250,235'); const a = (o.a ?? .07) * (.4 + R());
    g.addColorStop(0, `rgba(${c},${a})`); g.addColorStop(1, `rgba(${c},0)`); x.fillStyle = g; x.fillRect(cx - r, cy - r, 2 * r, 2 * r); }
  x.restore();
}
// cracks on plaster
export function cracks(x, x0, y0, w, h, n = 4) {
  for (let i = 0; i < n; i++) { let px = x0 + R() * w, py = y0 + R() * h; const P = [[px, py]]; let a = R() * Math.PI * 2; for (let k = 0; k < 5 + R() * 6; k++) { a += J(.8); px += Math.cos(a) * (10 + R() * 22); py += Math.sin(a) * (10 + R() * 22); P.push([px, py]); }
    line(x, P, { w: 1.2, alpha: .55, double: false, over: 0 }); if (R() < .6) { const b = P[2 + (R() * (P.length - 3) | 0)]; line(x, [b, [b[0] + J(30), b[1] + J(30)]], { w: 1, alpha: .45, double: false }); } }
}
// wood grain lines across a rect
export function grain(x, x0, y0, w, h, o = {}) {
  x.save(); x.beginPath(); x.rect(x0, y0, w, h); x.clip(); const gap = o.gap ?? 14;
  for (let y = y0 + gap * .5; y < y0 + h; y += gap * (.6 + R() * .8)) { const P = []; for (let u = x0 - 10; u <= x0 + w + 10; u += 40) P.push([u, y + 2.5 * Math.sin(u * .013 + y) + J(1.5)]); line(x, P, { w: o.w ?? 1.1, alpha: o.alpha ?? .3, double: false, over: 0 }); }
  if (o.knots) for (let i = 0; i < o.knots; i++) { const cx = x0 + R() * w, cy = y0 + R() * h; line(x, ellPts(cx, cy, 10 + R() * 10, 3 + R() * 3, 14), { w: 1, alpha: .35, double: false, close: true }); }
  x.restore();
}
export function canvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }

// page-wide grime: multiply layer (vignette, damp blotches, dust specks, faint scratches)
export function grime(w, h, s = 7) {
  seed(s); const c = canvas(w, h), x = c.getContext('2d');
  x.fillStyle = '#fff'; x.fillRect(0, 0, w, h);
  mottle(x, -100, -100, w + 200, h + 200, { n: 160, r0: 40, r1: 260, a: .07, dark: .85, dc: '70,55,35', lc: '255,255,255' });
  const g = x.createRadialGradient(w / 2, h * .48, h * .35, w / 2, h / 2, h * 1.05); g.addColorStop(0, 'rgba(60,45,30,0)'); g.addColorStop(1, 'rgba(50,38,25,.55)'); x.fillStyle = g; x.fillRect(0, 0, w, h);
  x.fillStyle = 'rgba(40,30,20,.35)'; for (let i = 0; i < 2200; i++) { const r = R() * 1.6 + .3; x.fillRect(R() * w, R() * h, r, r); }
  x.strokeStyle = 'rgba(40,30,20,.12)'; x.lineWidth = 1; for (let i = 0; i < 26; i++) { const px = R() * w, py = R() * h, a = R() * Math.PI, L = 30 + R() * 140; x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * L, py + Math.sin(a) * L); x.stroke(); }
  return c;
}

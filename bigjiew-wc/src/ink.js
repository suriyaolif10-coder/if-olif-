// ink.js — sepia storybook drawing kit: wobbly fineliner lines, flat muted fills, hatching, grime.
// Everything is seeded, so every render worker draws the same picture.
import { mulberry } from './lib.js';

export const INK = '#3a2f27';
export const PAL = {
  paper: '#f3eee2', cream: '#f1e7cf', wall: '#e6d6b2', wall2: '#d9c9a6', wallD: '#a99c80',
  wood: '#9a6b45', woodL: '#b98a5e', woodD: '#6b4a33', floor: '#c8b089', floorD: '#a8916c',
  night: '#33445c', nightL: '#55697f', nightD: '#22303f', glow: '#ffe3a0', gold: '#d6a840',
  black: '#211f29', cloth: '#8a5a4a', green: '#6f9a5a', greenD: '#4c7444', red: '#b5483a', sky: '#bcd0de',
};
// watercolor look: the sepia-era colours used across the scenes are mapped to a watercolor palette here, so every
// shape picks up the new colour without touching each scene
const MAP = {
  '#8a877b': '#9bb0a0', '#77746a': '#7f9886', '#6d6a5f': '#b9a27a', '#8a3428': '#b03a2e', '#8a4a3c': '#b5483a', '#3e4a66': '#3c5a8c',
  '#3a352f': '#3d3a40', '#d6cfb6': '#efe6cc', '#9a9580': '#a6b79a', '#8e8570': '#c4ad80', '#8c846e': '#c9b48a', '#4a4740': '#5a5a66',
  '#2c3a5c': '#2c4a80', '#2a2622': '#26232d', '#bdb59b': '#e3d2ae', '#9c8758': '#c9a24a', '#7c735f': '#a98f68', '#6f6b5f': '#7d8a96',
  '#5d5a52': '#6f7a84', '#3b3631': '#3a3442', '#3a362f': '#3a3a44', '#2b2823': '#2a2a33', '#8c7a52': '#c9a24a', '#1e1a16': '#211f29',
  '#a79f87': '#c8b28c', '#d7cfb5': '#f0e6c8', '#cfc7ad': '#efe2c2', '#d8d0b6': '#f2e7cb', '#cbc3a8': '#e6dcc0', '#cfc6a6': '#e8dcb4',
  '#b8a46a': '#e0c070', '#a89060': '#d6b24e', '#a8473a': '#c4463a', '#5f6f8a': '#4f78a8', '#6d6658': '#8f8170', '#5a5448': '#6e6250',
  '#3f4652': '#53627a', '#8f8770': '#c7b48e', '#a39b83': '#d8c6a0', '#7a7466': '#7f8c99', '#9a8f74': '#b49a6c', '#3b3e3c': '#3a4a5e',
  '#2f3230': '#2c394b', '#262826': '#202a38', '#4a433b': '#3c3a48', '#3a342e': '#34323f', '#2c2723': '#2e2c38', '#3b352f': '#3a3846',
  '#4b443c': '#46445a', '#8a8270': '#c9a27c', '#7a7362': '#a9b6c4', '#948b77': '#d8c49a', '#5a554c': '#7d7f86', '#6b6558': '#8c8070',
  '#59606a': '#5b7390', '#3e3a34': '#5a4636', '#5a5048': '#6a5a4c', '#2f2a25': '#2f2c38', '#3a332c': '#4a3a30', '#e6dcc2': '#fff4d8',
  '#8f8370': '#b08a62', '#d9c193': '#e8cf98', '#e2c98c': '#f0d08c', '#5a3a2c': '#7a3e2e', '#4a3a2e': '#6a4430', '#c9a96a': '#e2bb6a',
};
const col = c => (typeof c === 'string' && MAP[c.toLowerCase()]) || c;
export const mapColor = col;
let GRAN = null;
function gran() {   // granulation: fine pigment specks settling in the paper tooth
  if (GRAN) return GRAN; const S = 256, c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d'), im = x.createImageData(S, S), r = mulberry(7);
  for (let k = 0; k < S * S; k++) { const v = r() < .18 ? 150 + r() * 70 : 255; im.data[k * 4] = im.data[k * 4 + 1] = v; im.data[k * 4 + 2] = v + 10; im.data[k * 4 + 3] = 255; }
  x.putImageData(im, 0, 0); GRAN = x.createPattern(c, 'repeat'); return GRAN;
}
let TEX = null;
// pigment texture: soft multi-scale blotches around mid-grey (soft-light: darker and lighter passages of one wash)
function tex() {
  if (TEX) return TEX;
  const S = 512, c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d');
  x.fillStyle = '#808080'; x.fillRect(0, 0, S, S); const r = mulberry(99);
  for (const [n, a] of [[6, .55], [14, .4], [40, .25], [128, .14]]) {
    const g = document.createElement('canvas'); g.width = g.height = n; const gx = g.getContext('2d'), im = gx.createImageData(n, n);
    for (let i = 0; i < n * n; i++) { const v = r() * 255; im.data[i * 4] = im.data[i * 4 + 1] = im.data[i * 4 + 2] = v; im.data[i * 4 + 3] = 255; }
    gx.putImageData(im, 0, 0); x.globalAlpha = a; x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high'; x.filter = `blur(${Math.round(S / n * .45)}px)`; for (const dx of [-S, 0, S]) for (const dy of [-S, 0, S]) x.drawImage(g, dx, dy, S, S); x.filter = 'none';
  }
  TEX = x.createPattern(c, 'repeat'); return TEX;
}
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
  x.save(); x.lineCap = 'round'; x.lineJoin = 'round'; x.strokeStyle = col(o.ink) || INK;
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
  if (fill) {
    fill = col(fill);
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [px, py] of pts) { x0 = Math.min(x0, px); y0 = Math.min(y0, py); x1 = Math.max(x1, px); y1 = Math.max(y1, py); }
    const m = Math.min(x1 - x0, y1 - y0), P = wob(pts, true, m > 60 ? 2.2 : .8);
    x.save(); x.translate(o.mis ?? J(2), o.mis ?? J(2)); trace(x, P, true); x.clip();
    x.globalAlpha = (o.fillAlpha ?? 1) * .92; x.fillStyle = fill; x.fillRect(x0 - 10, y0 - 10, x1 - x0 + 20, y1 - y0 + 20);
    if (m > 14) {   // unequal pigment: soft-light blotches, offset per shape
      x.globalCompositeOperation = 'soft-light'; x.globalAlpha = (o.fillAlpha ?? 1) * .75; x.fillStyle = tex();
      const ox = R() * 512, oy = R() * 512; x.translate(-ox, -oy); x.fillRect(x0 - 10 + ox, y0 - 10 + oy, x1 - x0 + 20, y1 - y0 + 20); x.translate(ox, oy);
      if (m > 60) { x.globalCompositeOperation = 'multiply'; x.globalAlpha = (o.fillAlpha ?? 1) * .35; x.fillStyle = gran(); x.fillRect(x0 - 10, y0 - 10, x1 - x0 + 20, y1 - y0 + 20); }
      // pigment pooled at the drying edge
      x.globalCompositeOperation = 'multiply'; x.globalAlpha = (o.fillAlpha ?? 1) * .5; x.strokeStyle = fill; x.lineWidth = Math.max(3, Math.min(16, m * .08));
      if (m > 90) x.filter = 'blur(3px)'; trace(x, P, true); x.stroke(); x.filter = 'none';
    }
    x.restore();
  }
  if (o.ink !== false) line(x, pts, { ...o, close: true, w: (o.w ?? 3) * .5, alpha: (o.alpha ?? 1) * .55, double: false });
}
export const rectPts = (x0, y0, w, h) => [[x0, y0], [x0 + w, y0], [x0 + w, y0 + h], [x0, y0 + h]];
export const ellPts = (cx, cy, rx, ry, n = 36, a0 = 0, a1 = Math.PI * 2) => { const P = []; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; P.push([cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]); } return P; };
export const rect = (x, x0, y0, w, h, fill, o) => shape(x, rectPts(x0, y0, w, h), fill, o);
export const ell = (x, cx, cy, rx, ry, fill, o) => shape(x, ellPts(cx, cy, rx, ry, 36, 0, Math.PI * 2 * 35 / 36), fill, o);

// hatching inside a clip path (pts), for shade
export function hatch(x, pts, o = {}) {
  const gap = o.gap ?? 9, ang = o.ang ?? -.9, w = o.w ?? 1.3;
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [px, py] of pts) { x0 = Math.min(x0, px); y0 = Math.min(y0, py); x1 = Math.max(x1, px); y1 = Math.max(y1, py); }
  x.save(); trace(x, pts, true); x.clip(); x.strokeStyle = o.ink || INK; x.globalAlpha = (o.alpha ?? .35) * .35; x.lineWidth = w * .7; x.lineCap = 'round';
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
export function grime(w, h, s = 7) {   // watercolor paper: cold-press grain + a few faint wash blooms, multiplied over the picture
  seed(s); const c = canvas(w, h), x = c.getContext('2d');
  x.fillStyle = '#fbf7ee'; x.fillRect(0, 0, w, h);
  const g = canvas(w / 3 | 0, h / 3 | 0), gx = g.getContext('2d'), im = gx.createImageData(g.width, g.height);
  for (let i = 0; i < g.width * g.height; i++) { const v = 228 + R() * 27; im.data[i * 4] = v; im.data[i * 4 + 1] = v - 2; im.data[i * 4 + 2] = v - 6; im.data[i * 4 + 3] = 255; }
  gx.putImageData(im, 0, 0); x.globalCompositeOperation = 'multiply'; x.globalAlpha = .55; x.imageSmoothingEnabled = true; x.drawImage(g, 0, 0, w, h);
  x.globalAlpha = 1; x.globalCompositeOperation = 'source-over';
  mottle(x, -100, -100, w + 200, h + 200, { n: 40, r0: 60, r1: 260, a: .035, dark: .7, dc: '120,100,70', lc: '255,255,255' });
  const v = x.createRadialGradient(w / 2, h * .5, h * .45, w / 2, h / 2, h * 1.1); v.addColorStop(0, 'rgba(90,70,40,0)'); v.addColorStop(1, 'rgba(90,70,40,.22)'); x.fillStyle = v; x.fillRect(0, 0, w, h);
  return c;
}

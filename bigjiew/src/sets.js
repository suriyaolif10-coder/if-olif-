// sets.js — the places, drawn once per shot into a cached picture (world = 1920×1080).
// One-point-perspective rooms, a wooden desk for close inserts, a palace at night, a garden, a villa, a stage.
import { INK, PAL, line, shape, rect, ell, ellPts, rectPts, hatch, mottle, cracks, grain, seed, rnd } from './ink.js';

const lerp = (a, b, t) => a + (b - a) * t;

// ——— a room in one-point perspective ———
// o: { back:[x0,y0,x1,y1], wall, side, floor, ceil, wains, winL, winR, nWin, night, door, frame, drawBack(x,B), drawSide(x,L,Rw) }
export function room(x, o = {}) {
  seed(o.seed ?? 3);
  const [bx0, by0, bx1, by1] = o.back || [430, 170, 1490, 720];
  const L = (u, v) => [lerp(-20, bx0, u), lerp(lerp(-80, by0, u), lerp(1160, by1, u), v)];
  const Rw = (u, v) => [lerp(1940, bx1, u), lerp(lerp(-80, by0, u), lerp(1160, by1, u), v)];
  const F = (u, w) => [lerp(lerp(-20, 1940, w), lerp(bx0, bx1, w), u), lerp(1160, by1, u)];
  const C = (u, w) => [lerp(lerp(-20, 1940, w), lerp(bx0, bx1, w), u), lerp(-80, by0, u)];
  // ceiling, walls, floor
  shape(x, [C(0, 0), C(0, 1), C(1, 1), C(1, 0)], o.ceil || PAL.wallD, { w: 3 });
  for (let k = 1; k < 7; k++) line(x, [C(k / 7, 0), C(k / 7, 1)], { w: 1.4, alpha: .45 });
  shape(x, [L(0, 0), L(1, 0), L(1, 1), L(0, 1)], o.side || PAL.wall2, { w: 3 });
  shape(x, [Rw(0, 0), Rw(1, 0), Rw(1, 1), Rw(0, 1)], o.side || PAL.wall2, { w: 3 });
  rect(x, bx0, by0, bx1 - bx0, by1 - by0, o.wall || PAL.wall, { w: 3 });
  shape(x, [F(0, 0), F(0, 1), F(1, 1), F(1, 0)], o.floor || PAL.floor, { w: 3 });
  // floor boards converge to the vanishing point
  for (let k = 1; k < 16; k++) line(x, [F(0, k / 16), F(1, k / 16)], { w: 1.3, alpha: .5, double: false });
  for (const u of [.18, .34, .48, .6, .7, .79, .87, .94]) line(x, [F(u, 0), F(u, 1)], { w: 1, alpha: .25, double: false });
  // wainscot on all three walls
  const wv = o.wains ?? .66;
  if (wv) {
    shape(x, [L(0, wv), L(1, wv), L(1, 1), L(0, 1)], o.wainsCol || PAL.wood, { w: 2.5 });
    shape(x, [Rw(0, wv), Rw(1, wv), Rw(1, 1), Rw(0, 1)], o.wainsCol || PAL.wood, { w: 2.5 });
    const wy = lerp(by0, by1, wv); rect(x, bx0, wy, bx1 - bx0, by1 - wy, o.wainsCol || PAL.wood, { w: 2.5 });
    for (let k = 0; k < 8; k++) { const a = bx0 + 18 + k * (bx1 - bx0 - 36) / 8; rect(x, a + 6, wy + 14, (bx1 - bx0 - 36) / 8 - 12, by1 - wy - 30, null, { w: 1.4, alpha: .6 }); }
    for (const W of [L, Rw]) for (let k = 0; k < 5; k++) { const u0 = .08 + k * .18, u1 = u0 + .13; shape(x, [W(u0, wv + .05), W(u1, wv + .05), W(u1, .95), W(u0, .95)], null, { w: 1.4, alpha: .6 }); }
  }
  // side windows (night glass)
  const nW = o.nWin ?? 2;
  for (const [W, on] of [[L, o.winL], [Rw, o.winR]]) if (on) for (let k = 0; k < nW; k++) {
    const u0 = .12 + k * (.7 / nW), u1 = u0 + .7 / nW * .62;
    const P = [W(u0, .16), W(u1, .2), W(u1, wv - .03), W(u0, wv - .03)];
    shape(x, P, o.night === false ? '#d8d2bc' : PAL.night, { w: 3 });
    const m0 = [(P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2], m1 = [(P[2][0] + P[3][0]) / 2, (P[2][1] + P[3][1]) / 2];
    line(x, [m0, m1], { w: 2.4 }); const h0 = [lerp(P[0][0], P[3][0], .45), lerp(P[0][1], P[3][1], .45)], h1 = [lerp(P[1][0], P[2][0], .45), lerp(P[1][1], P[2][1], .45)]; line(x, [h0, h1], { w: 2.4 });
    if (o.night !== false) hatch(x, P, { gap: 7, alpha: .18, ang: .9, ink: '#10161e' });
    // curtains
    const c0 = W(u0 - .03, .12), c1 = W(u0 + .04, .12), c2 = W(u0 + .035, wv - .02), c3 = W(u0 - .035, wv - .02);
    shape(x, [c0, c1, c2, c3], PAL.cloth, { w: 2.4 }); for (let i = 1; i < 3; i++) line(x, [[lerp(c0[0], c1[0], i / 3), lerp(c0[1], c1[1], i / 3)], [lerp(c3[0], c2[0], i / 3), lerp(c3[1], c2[1], i / 3)]], { w: 1.2, alpha: .5, double: false });
  }
  // shade the side walls and ceiling
  hatch(x, [L(0, 0), L(1, 0), L(1, wv || 1), L(0, wv || 1)], { gap: 11, alpha: .14 }); hatch(x, [Rw(0, 0), Rw(1, 0), Rw(1, wv || 1), Rw(0, wv || 1)], { gap: 11, alpha: .1, ang: .9 });
  mottle(x, bx0, by0, bx1 - bx0, (by1 - by0) * wv, { n: 40, a: .09 }); cracks(x, bx0 + 20, by0 + 10, bx1 - bx0 - 40, (by1 - by0) * .4, o.cracks ?? 3);
  mottle(x, 0, 0, 1920, 1080, { n: 60, a: .05 });
  // ceiling lamp or fan
  if (o.lamp !== false) { const cx = (bx0 + bx1) / 2, cy = lerp(-80, by0, .55); line(x, [[cx, cy - 120], [cx, cy]], { w: 2 }); shape(x, [[cx - 40, cy + 26], [cx - 16, cy], [cx + 16, cy], [cx + 40, cy + 26]], PAL.gold, { w: 2.5 }); }
  o.drawBack?.(x, { bx0, by0, bx1, by1, wy: lerp(by0, by1, wv || 1) });
  o.drawRoom?.(x, { L, Rw, F, C, bx0, by0, bx1, by1 });
  return { L, Rw, F, C, bx0, by0, bx1, by1 };
}

// ——— the wooden desk seen from above (for close inserts) ———
export function desk(x, o = {}) {
  seed(o.seed ?? 5);
  rect(x, -20, -20, 1960, 1120, o.col || '#8f8370', { w: 0 , ink: false });
  for (let k = 0; k < 6; k++) { const y0 = -20 + k * 190; rect(x, -20, y0, 1960, 190, k % 2 ? '#93877373' : '#8a7e6a55', { w: 2.4, alpha: .8 }); grain(x, -20, y0, 1960, 190, { gap: 13, alpha: .28, knots: 2 }); }
  mottle(x, 0, 0, 1920, 1080, { n: 90, a: .1, dark: .75 });
  for (let i = 0; i < 18; i++) { const px = rnd(0, 1920), py = rnd(0, 1080), a = rnd(0, Math.PI), L = rnd(40, 200); line(x, [[px, py], [px + Math.cos(a) * L, py + Math.sin(a) * L]], { w: 1, alpha: .3, double: false }); }
  for (let i = 0; i < 3; i++) { const cx = rnd(200, 1700), cy = rnd(150, 950), r = rnd(50, 80); line(x, ellPts(cx, cy, r, r * .96, 30, 0, Math.PI * (1.4 + rnd(0, .5))), { w: 2, alpha: .22, double: false, over: 0 }); }
}
// a sheet of paper lying on the desk (with ruled lines); returns its rect
export function paperSheet(x, cx, cy, w, h, rot = 0, o = {}) {
  x.save(); x.translate(cx, cy); x.rotate(rot);
  x.fillStyle = 'rgba(30,20,10,.28)'; x.fillRect(-w / 2 + 10, -h / 2 + 14, w, h);
  rect(x, -w / 2, -h / 2, w, h, o.col || '#ebe5d3', { w: 2.4 });
  mottle(x, -w / 2, -h / 2, w, h, { n: 14, a: .08, clip: rectPts(-w / 2, -h / 2, w, h) });
  if (o.ruled) for (let y = -h / 2 + (o.top ?? 120); y < h / 2 - 40; y += o.gap ?? 46) line(x, [[-w / 2 + 40, y], [w / 2 - 40, y]], { w: 1.2, ink: '#5f6f8a', alpha: .45, double: false });
  o.draw?.(x);
  x.restore();
}

// ——— Thai roof (layered gables with chofa finials) ———
export function thaiRoof(x, cx, base, w, h, o = {}) {
  const tiers = o.tiers ?? 3, fill = o.fill || PAL.woodD, front = o.front || PAL.wood;
  for (let i = tiers - 1; i >= 0; i--) {
    const ww = w * (1 - i * .2), yb = base - i * h * .3, rh = h * (.5 - i * .06), rw = ww * .52, top = yb - rh;
    const P = [[cx - ww / 2, yb], [cx - rw / 2, top], [cx + rw / 2, top], [cx + ww / 2, yb]];
    shape(x, P, i ? fill : front, { w: 2.8 });
    for (let t = .2; t < 1; t += .2) line(x, [[lerp(cx - ww / 2, cx - rw / 2, t), lerp(yb, top, t)], [lerp(cx + ww / 2, cx + rw / 2, t), lerp(yb, top, t)]], { w: 1, alpha: .35, double: false });
    hatch(x, P, { gap: 7, alpha: .16 });
    // serrated bargeboard along the slopes and upturned finials at the ridge ends and eaves
    for (const sx of [-1, 1]) { const a = [cx + sx * ww / 2, yb], b = [cx + sx * rw / 2, top];
      for (let t = .1; t < .95; t += .12) { const px = lerp(a[0], b[0], t), py = lerp(a[1], b[1], t); line(x, [[px, py], [px + sx * 9, py - 12]], { w: 2, double: false }); }
      line(x, [b, [b[0] + sx * 6, b[1] - h * .16], [b[0] + sx * 18, b[1] - h * .2]], { w: 3.4 });
      line(x, [a, [a[0] + sx * 14, a[1] - 18]], { w: 3 }); }
    rect(x, cx - ww / 2, yb - 4, ww, 10, PAL.gold, { w: 2 });
  }
}
// a palace hall front: base, columns, windows (lit or not), Thai roof
export function hall(x, cx, base, w, h, o = {}) {
  const wy = base - h * .55;
  rect(x, cx - w / 2, wy, w, h * .55, o.wall || '#c9c1a7', { w: 2.8 }); for (let k = 0; k < 9; k++) { const px = cx - w / 2 + (k + .5) * w / 9; rect(x, px - 8, wy, 16, h * .55 - 22, '#b3ab92', { w: 1.6 }); }
  rect(x, cx - w / 2 - 14, base - 22, w + 28, 22, o.wallD || PAL.wall2, { w: 2.4 });
  const n = o.win ?? 5;
  for (let i = 0; i < n; i++) { const wx = cx - w / 2 + (i + .5) * w / n, ww = w / n * .42, wh = h * .3;
    shape(x, [[wx - ww / 2, base - 30], [wx - ww / 2, base - 30 - wh * .75], [wx, base - 30 - wh], [wx + ww / 2, base - 30 - wh * .75], [wx + ww / 2, base - 30]], (o.lit?.[i] ? PAL.glow : PAL.nightD), { w: 2.4 });
    if (i < n - 1) line(x, [[cx - w / 2 + (i + 1) * w / n, base - 22], [cx - w / 2 + (i + 1) * w / n, wy]], { w: 2, alpha: .7 }); }
  thaiRoof(x, cx, wy + 6, w * 1.2, h * .75, { tiers: o.tiers ?? 3, fill: o.roof || PAL.woodD, front: o.roofF || PAL.wood });
  hatch(x, rectPts(cx - w / 2, wy, w, h * .55), { gap: 9, alpha: o.shade ?? .12 });
}
export function tree(x, cx, base, r, o = {}) {
  line(x, [[cx, base], [cx - 4, base - r * 1.1], [cx + 6, base - r * 1.6]], { w: 4 });
  const blobs = [[0, -1.9, 1], [-.7, -1.5, .75], [.7, -1.6, .8], [-.35, -2.4, .7], [.4, -2.35, .65]];
  for (const [dx, dy, k] of blobs) { const P = []; for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2, rr = r * k * (.82 + .18 * Math.sin(i * 2.7 + cx)); P.push([cx + dx * r + Math.cos(a) * rr, base + dy * r + Math.sin(a) * rr * .85]); } shape(x, P, o.col || PAL.green, { w: 2.4 }); hatch(x, P, { gap: 8, alpha: .16 }); }
}
export function palm(x, cx, base, h, o = {}) {
  line(x, [[cx, base], [cx + h * .08, base - h * .5], [cx + h * .04, base - h]], { w: 4 });
  for (let i = 0; i < 7; i++) { const a = -Math.PI / 2 + (i - 3) * .42, L = h * .42; const tip = [cx + h * .04 + Math.cos(a) * L, base - h + Math.sin(a) * L * .6 + L * .25];
    shape(x, [[cx + h * .04, base - h], [lerp(cx + h * .04, tip[0], .5) + 10, lerp(base - h, tip[1], .5) - 12], tip, [lerp(cx + h * .04, tip[0], .5) - 6, lerp(base - h, tip[1], .5) + 6]], o.col || PAL.greenD, { w: 2 }); }
}
// a night sky with a soft moon
export function nightSky(x, o = {}) {
  seed(o.seed ?? 9);
  const g = x.createLinearGradient(0, 0, 0, o.h ?? 760); g.addColorStop(0, o.top || '#363c44'); g.addColorStop(1, o.bot || '#6c7070'); x.fillStyle = g; x.fillRect(-20, -20, 1960, (o.h ?? 760) + 20);
  for (let i = 0; i < 9; i++) { const cy = rnd(60, 420), cx = rnd(0, 1920), w = rnd(180, 420); shape(x, ellPts(cx, cy, w / 2, rnd(14, 26), 24), 'rgba(120,128,130,.35)', { w: 1.2, alpha: .3, double: false }); }
  if (o.moon !== false) { const [mx, my] = o.moon || [1500, 190]; const r = 54; const gg = x.createRadialGradient(mx, my, r * .8, mx, my, r * 4); gg.addColorStop(0, 'rgba(240,230,200,.35)'); gg.addColorStop(1, 'rgba(240,230,200,0)'); x.fillStyle = gg; x.fillRect(mx - r * 4, my - r * 4, r * 8, r * 8); ell(x, mx, my, r, r, '#e9e0c4', { w: 2.6 }); mottle(x, mx - r, my - r, 2 * r, 2 * r, { n: 6, r0: 6, r1: 16, a: .2, clip: ellPts(mx, my, r, r) }); }
  x.fillStyle = 'rgba(240,235,220,.7)'; for (let i = 0; i < 70; i++) { const r = rnd(.8, 2.2); x.fillRect(rnd(0, 1920), rnd(0, (o.h ?? 760) * .7), r, r); }
}
// a hanging Thai crib (pel) on a stand, with an optional swaddled baby drawn by the shot
export function crib(x, cx, gy, s = 1, o = {}) {
  const w = 230 * s, h = 70 * s, top = gy - 260 * s;
  line(x, [[cx - w * .62, gy], [cx - w * .5, top]], { w: 4 }); line(x, [[cx + w * .62, gy], [cx + w * .5, top]], { w: 4 }); line(x, [[cx - w * .56, top + 4], [cx + w * .56, top + 4]], { w: 4 });
  for (const sx of [-1, 1]) line(x, [[cx + sx * w * .08, top + 4], [cx + sx * w * .44, gy - 130 * s]], { w: 1.8 });
  const cy = gy - 120 * s;
  shape(x, [[cx - w / 2, cy - h * .2], [cx + w / 2, cy - h * .2], [cx + w * .44, cy + h * .7], [cx - w * .44, cy + h * .7]], o.col || PAL.woodL, { w: 3 });
  for (let i = 1; i < 9; i++) line(x, [[cx - w / 2 + i * w / 9, cy - h * .2], [cx - w * .44 + i * w * .88 / 9, cy + h * .7]], { w: 1.4, alpha: .6, double: false });
  hatch(x, [[cx - w / 2, cy - h * .2], [cx + w / 2, cy - h * .2], [cx + w * .44, cy + h * .7], [cx - w * .44, cy + h * .7]], { gap: 8, alpha: .15 });
  return { cy: cy - h * .2, w };
}
// a candle on a brass stand (flame is drawn live by the shot)
export function candle(x, cx, gy, s = 1) {
  shape(x, [[cx - 34 * s, gy], [cx - 12 * s, gy - 10 * s], [cx - 6 * s, gy - 90 * s], [cx - 20 * s, gy - 98 * s], [cx + 20 * s, gy - 98 * s], [cx + 6 * s, gy - 90 * s], [cx + 12 * s, gy - 10 * s], [cx + 34 * s, gy]], PAL.gold, { w: 2.6 });
  rect(x, cx - 8 * s, gy - 150 * s, 16 * s, 52 * s, '#ece4cf', { w: 2.4 });
  line(x, [[cx, gy - 150 * s], [cx + 1, gy - 160 * s]], { w: 2 });
  return [cx, gy - 168 * s];
}
// a nine-tiered umbrella of state (as a simple sketch)
export function umbrella(x, cx, base, h, o = {}) {
  line(x, [[cx, base], [cx, base - h]], { w: 3.4 });
  for (let i = 0; i < 9; i++) { const y = base - h * .32 - i * h * .07, w = h * (.34 - i * .028); shape(x, [[cx - w / 2, y], [cx + w / 2, y], [cx + w * .44, y + h * .045], [cx - w * .44, y + h * .045]], o.col || '#e6ddc6', { w: 2 }); line(x, [[cx - w * .44, y + h * .045], [cx - w * .44, y + h * .065]], { w: 1.2, alpha: .6, double: false }); line(x, [[cx + w * .44, y + h * .045], [cx + w * .44, y + h * .065]], { w: 1.2, alpha: .6, double: false }); }
  line(x, [[cx, base - h], [cx, base - h - h * .08]], { w: 2.4 });
}
// the throne: a tall tiered seat on steps
export function throne(x, cx, base, h, o = {}) {
  for (let i = 0; i < 3; i++) { const w = h * (1.1 - i * .2); rect(x, cx - w / 2, base - (i + 1) * h * .07, w, h * .07, i % 2 ? PAL.gold : PAL.woodL, { w: 2.4 }); }
  const sy = base - h * .21;
  shape(x, [[cx - h * .2, sy], [cx - h * .22, sy - h * .3], [cx - h * .16, sy - h * .58], [cx, sy - h * .7], [cx + h * .16, sy - h * .58], [cx + h * .22, sy - h * .3], [cx + h * .2, sy]], PAL.gold, { w: 2.8 });
  shape(x, [[cx - h * .12, sy], [cx - h * .12, sy - h * .34], [cx, sy - h * .46], [cx + h * .12, sy - h * .34], [cx + h * .12, sy]], o.seat || '#7a3a30', { w: 2.4 });
  for (let i = 0; i < 6; i++) line(x, [[cx - h * .2 + i * h * .08, sy - h * .05], [cx - h * .2 + i * h * .08, sy - h * .02]], { w: 1.2, alpha: .5, double: false });
  hatch(x, [[cx - h * .2, sy], [cx - h * .16, sy - h * .58], [cx, sy - h * .7], [cx + h * .16, sy - h * .58], [cx + h * .2, sy]], { gap: 8, alpha: .14 });
}
// a two-storey villa (for Lakshmi Vilas)
export function villa(x, cx, base, w, o = {}) {
  const h = w * .62, f1 = base - h * .48;
  rect(x, cx - w / 2, base - h, w, h, PAL.cream, { w: 3 });
  shape(x, [[cx - w * .56, base - h], [cx - w * .4, base - h * 1.32], [cx + w * .4, base - h * 1.32], [cx + w * .56, base - h]], PAL.wood, { w: 3 });
  for (let i = 1; i < 6; i++) line(x, [[cx - w * .56 + i * w * .02, base - h - i * h * .055], [cx + w * .56 - i * w * .02, base - h - i * h * .055]], { w: 1, alpha: .4, double: false });
  line(x, [[cx - w / 2, f1], [cx + w / 2, f1]], { w: 2.6 });
  for (const fy of [base - 20, f1 - 20]) for (let i = 0; i < 5; i++) { const wx = cx - w / 2 + (i + .5) * w / 5, ww = w * .09, wh = h * .3;
    shape(x, [[wx - ww / 2, fy], [wx - ww / 2, fy - wh * .8], [wx, fy - wh], [wx + ww / 2, fy - wh * .8], [wx + ww / 2, fy]], o.lit?.(i, fy) ? PAL.glow : '#4b5564', { w: 2.4 }); line(x, [[wx, fy], [wx, fy - wh]], { w: 1.4, alpha: .7 }); }
  rect(x, cx - w * .1, f1 - 8, w * .2, 16, PAL.wall2, { w: 2 }); for (let i = 0; i < 10; i++) line(x, [[cx - w * .1 + i * w * .022, f1 + 8], [cx - w * .1 + i * w * .022, f1 + 40]], { w: 1.4 });
  hatch(x, rectPts(cx - w / 2, base - h, w, h), { gap: 10, alpha: .1 }); mottle(x, cx - w / 2, base - h, w, h, { n: 20, a: .08, clip: rectPts(cx - w / 2, base - h, w, h) });
}
export function ground(x, y, col = PAL.floor, o = {}) {
  rect(x, -20, y, 1960, 1100 - y, col, { w: 3 });
  for (let i = 0; i < 40; i++) { const px = rnd(0, 1920), py = rnd(y + 10, 1080); line(x, [[px, py], [px + rnd(20, 70), py + rnd(-3, 3)]], { w: 1.1, alpha: .3, double: false }); }
  mottle(x, 0, y, 1920, 1080 - y, { n: 30, a: .08 });
}

// figs.js — the cast for "บิ๊กจิ๋ว": every person is a dark silhouette with no face (a real, living public figure is
// never drawn as a likeness). Origin = between the feet on the ground; s = 1 → about 330 px tall.
import { INK, PAL, line, shape, ellPts, seed } from './ink.js';

const DARK = '#262940', EDGE = '#6a6480';

function legs(x, cx, gy, s, walk, col) {
  const sw = walk == null ? 0 : Math.sin(walk) * 13 * s, lift = walk == null ? 0 : Math.max(0, Math.cos(walk)) * 5 * s;
  for (const [sx, k] of [[-1, 1], [1, -1]]) {
    const hx = cx + sx * 15 * s, fx = hx + k * sw, fy = gy - (k > 0 ? lift : 0);
    shape(x, [[hx - 13 * s, gy - 120 * s], [hx + 13 * s, gy - 120 * s], [fx + 11 * s, fy - 6 * s], [fx - 11 * s, fy - 6 * s]], col, { w: 2.4, ink: col });
    shape(x, ellPts(fx + sx * 5 * s, fy - 4 * s, 15 * s, 6 * s, 14), col, { w: 2, ink: col });
  }
}
function arm(x, ax, ay, hx, hy, s, col) {
  const mx = (ax + hx) / 2, my = (ay + hy) / 2;
  line(x, [[ax, ay], [mx, my], [hx, hy]], { w: 17 * s, ink: col, over: 0, double: false, jit: .4 });
  shape(x, ellPts(hx, hy, 8 * s, 8 * s, 10), col, { w: 1.6, ink: col });
}
// pose: 'stand' | 'salute' | 'wave' | 'podium' (hands forward) | 'bow' (head low) | 'walk' (use o.walk phase)
// dress: 'uniform' (peaked cap, epaulettes, medals glint) | 'suit' (bare head, tie line) | 'cadet' (cap, slimmer)
export function person(x, cx, gy, s = 1, o = {}) {
  seed(o.seed ?? 17);
  const col = o.col || DARK, dress = o.dress || 'uniform', pose = o.pose || 'stand';
  const bob = o.walk == null ? 0 : Math.abs(Math.sin(o.walk)) * 3 * s, hip = gy - 118 * s - bob, sh = hip - 128 * s;
  legs(x, cx, gy, s, o.walk, col);
  const torso = [[cx - 44 * s, sh], [cx + 44 * s, sh], [cx + 38 * s, hip + 6 * s], [cx - 38 * s, hip + 6 * s]];
  shape(x, torso, col, { w: 3, ink: col });
  // dress details, drawn as faint lines on the silhouette
  const det = { w: 1.8, ink: EDGE, alpha: .85, double: false, over: 0 };
  if (dress === 'suit') { line(x, [[cx - 14 * s, sh], [cx, sh + 40 * s], [cx + 14 * s, sh]], det); line(x, [[cx, sh + 40 * s], [cx, hip - 10 * s]], { ...det, alpha: .5 }); }
  else {
    line(x, [[cx - 40 * s, hip - 26 * s], [cx + 40 * s, hip - 26 * s]], det);              // belt
    for (const sx of [-1, 1]) line(x, [[cx + sx * 26 * s, sh + 2 * s], [cx + sx * 44 * s, sh + 4 * s]], { ...det, w: 4 * s, alpha: .9 }); // epaulettes
    if (dress === 'uniform' && !o.plain) for (let i = 0; i < 3; i++) shape(x, [[cx - 30 * s + i * 9 * s, sh + 34 * s], [cx - 23 * s + i * 9 * s, sh + 34 * s], [cx - 23 * s + i * 9 * s, sh + 44 * s], [cx - 30 * s + i * 9 * s, sh + 44 * s]], '#8c7a52', { w: 1, ink: EDGE, double: false });
  }
  // arms by pose
  const L = [cx - 40 * s, sh + 10 * s], R = [cx + 40 * s, sh + 10 * s];
  if (pose === 'salute') { arm(x, ...L, cx - 50 * s, hip - 10 * s, s, col); arm(x, ...R, cx + 62 * s, sh - 10 * s, s, col); line(x, [[cx + 62 * s, sh - 10 * s], [cx + 22 * s, sh - 70 * s]], { w: 16 * s, ink: col, double: false, over: 0 }); }
  else if (pose === 'wave') { arm(x, ...L, cx - 50 * s, hip - 10 * s, s, col); arm(x, ...R, cx + 90 * s, sh - 90 * s, s, col); }
  else if (pose === 'podium') { arm(x, ...L, cx - 30 * s, sh + 80 * s, s, col); arm(x, ...R, cx + 34 * s, sh + 78 * s, s, col); }
  else if (pose === 'carry') { arm(x, ...L, cx - 50 * s, hip - 10 * s, s, col); arm(x, ...R, cx + 56 * s, hip - 6 * s, s, col); shape(x, [[cx + 40 * s, hip - 6 * s], [cx + 84 * s, hip - 6 * s], [cx + 84 * s, hip + 30 * s], [cx + 40 * s, hip + 30 * s]], '#3a332c', { w: 2, ink: col }); }
  else { arm(x, ...L, cx - 50 * s, hip - 6 * s, s, col); arm(x, ...R, cx + 50 * s, hip - 6 * s, s, col); }
  // neck + head (no face); bowed head shifts down/forward
  const bow = pose === 'bow' ? 1 : 0, hx = cx + bow * 10 * s, hy = sh - 46 * s + bow * 16 * s;
  shape(x, [[cx - 12 * s, sh + 4 * s], [cx + 12 * s, sh + 4 * s], [cx + 10 * s, sh - 20 * s], [cx - 10 * s, sh - 20 * s]], col, { w: 2, ink: col });
  shape(x, ellPts(hx, hy, 33 * s, 38 * s, 26), col, { w: 3, ink: col });
  line(x, ellPts(hx, hy, 33 * s, 38 * s, 20, Math.PI * 1.1, Math.PI * 1.45), { w: 2.4, ink: EDGE, double: false, over: 0, jit: .3 });
  if (dress === 'uniform' || dress === 'cadet') {   // peaked cap
    const cy = hy - 26 * s, w = dress === 'cadet' ? 40 : 44;
    shape(x, [[hx - w * s, cy + 4 * s], [hx - 30 * s, cy - 26 * s], [hx + 34 * s, cy - 30 * s], [hx + w * s, cy + 2 * s]], col, { w: 2.6, ink: col });
    shape(x, [[hx - 10 * s, cy + 2 * s], [hx + 54 * s, cy + 4 * s], [hx + 46 * s, cy + 12 * s], [hx - 6 * s, cy + 10 * s]], col, { w: 2, ink: col });  // visor
    line(x, [[hx - 34 * s, cy + 1 * s], [hx + 36 * s, cy - 1 * s]], { w: 2.4 * s, ink: '#8c7a52', double: false, over: 0, alpha: .9 });
    if (dress === 'uniform') shape(x, ellPts(hx + 2 * s, cy - 13 * s, 7 * s, 7 * s, 10), '#a89060', { w: 1, ink: EDGE, double: false });
  }
}
// a row of soldiers (formation), back rows smaller and paler
export function formation(x, x0, x1, gy, s, rows = 3, o = {}) {
  for (let r = rows - 1; r >= 0; r--) {
    const ss = s * (1 - r * .16), y = gy - r * 70 * s, n = Math.round((x1 - x0) / (95 * ss));
    for (let i = 0; i <= n; i++) person(x, x0 + (x1 - x0) * i / n + (r % 2) * 30 * ss, y, ss, { dress: o.dress || 'cadet', seed: 40 + r * 31 + i, col: r ? ['#3a3e5c', '#555a78', '#7a7f9a'][Math.min(r - 1, 2)] : DARK, pose: o.pose, plain: true });
  }
}
// a crowd seen from behind (heads + shoulders), for rallies and protests; signs: array of short strings or null
export function crowd(x, x0, x1, top, o = {}) {
  seed(o.seed ?? 5);
  for (let r = 0; r < (o.rows ?? 4); r++) {
    const y = top + r * 60, s = .55 + r * .14, n = Math.round((x1 - x0) / (70 * s));
    for (let i = 0; i < n; i++) {
      const cx = x0 + (i + (r % 2) * .5) * (x1 - x0) / n + ((i * 37 + r * 11) % 17 - 8), col = ['#9aa0b8', '#7a8099', '#5a607c', '#41465f'][Math.min(r, 3)], hs = .85 + ((i * 13 + r * 7) % 7) / 20;
      shape(x, [[cx - 44 * s, y + 90 * s], [cx - 38 * s, y + 20 * s], [cx + 38 * s, y + 20 * s], [cx + 44 * s, y + 90 * s]], col, { w: 2, ink: col });
      shape(x, ellPts(cx, y - 8 * s * hs, 24 * s * hs, 28 * s * hs, 18), col, { w: 2, ink: col });
      if (o.arms && (i * 7 + r) % 5 === 0) line(x, [[cx + 30 * s, y + 24 * s], [cx + 46 * s, y - 60 * s]], { w: 12 * s, ink: col, double: false, over: 0 });
    }
  }
}

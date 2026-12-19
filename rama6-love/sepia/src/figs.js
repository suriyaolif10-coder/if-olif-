// figs.js — the cast, storybook style: big round heads, egg bodies, stick legs.
// Respect rule: the King is only ever seen from behind; the five women are black silhouettes (no faces);
// the baby is a swaddled bundle. Origin = between the feet on the ground; s = 1 → about 300 px tall.
import { INK, PAL, line, shape, ellPts, hatch, seed } from './ink.js';

const SKIN = '#e9dfcb', JACKET = '#e3dccb', JONG = '#5a4a3b', HAIR = '#29241f';

function legs(x, cx, gy, s, walk, col = INK) {
  const sw = walk == null ? 0 : Math.sin(walk) * 12 * s, lift = walk == null ? 0 : Math.max(0, Math.cos(walk)) * 4 * s;
  for (const [sx, k] of [[-1, 1], [1, -1]]) {
    const hx = cx + sx * 17 * s, fx = hx + k * sw, fy = gy - (k > 0 ? lift : 0);
    line(x, [[hx, gy - 72 * s], [fx, fy - 4 * s]], { w: 3.2 * Math.max(.7, s), ink: col, over: 0 });
    shape(x, ellPts(fx + sx * 4 * s, fy - 3 * s, 10 * s, 5 * s, 16), col === INK ? '#2a2420' : col, { w: 2, ink: col });
  }
}
function arm(x, ax, ay, hx, hy, s, col = INK, hand = SKIN) {
  line(x, [[ax, ay], [(ax + hx) / 2 + (hx > ax ? 2 : -2) * s, (ay + hy) / 2], [hx, hy]], { w: 3 * Math.max(.7, s), ink: col, over: 0 });
  if (hand) shape(x, ellPts(hx, hy, 5.5 * s, 5.5 * s, 12), hand, { w: 1.8, ink: col });
}

// The King, from behind (turn: 0 straight back, ±1 a little toward screen left/right — still no face)
export function king(x, cx, gy, s = 1, o = {}) {
  seed(o.seed ?? 11);
  const bob = o.walk == null ? 0 : Math.abs(Math.sin(o.walk)) * 3 * s, by = gy - 72 * s - bob;
  legs(x, cx, gy, s, o.walk);
  // body: white jacket over a dark chong kraben
  const body = ellPts(cx, by - 62 * s, 54 * s, 66 * s, 30);
  shape(x, body, JACKET, { w: 3 });
  x.save(); x.beginPath(); body.forEach(([px, py], i) => i ? x.lineTo(px, py) : x.moveTo(px, py)); x.clip();
  shape(x, [[cx - 70 * s, by - 34 * s], [cx + 70 * s, by - 30 * s], [cx + 70 * s, by + 10 * s], [cx - 70 * s, by + 10 * s]], JONG, { w: 2.5 });
  for (let i = -2; i <= 2; i++) line(x, [[cx + i * 14 * s, by - 30 * s], [cx + i * 16 * s, by + 2 * s]], { w: 1.2, alpha: .5, double: false });
  hatch(x, body.map(([px, py]) => [px, py]), { gap: 10 * s, alpha: .12, ang: -1.1 });
  x.restore();
  line(x, [[cx, by - 120 * s], [cx, by - 40 * s]], { w: 1.4, alpha: .35, double: false });   // back seam
  // arms
  const ar = o.arms || 'down';
  if (ar === 'down') { arm(x, cx - 50 * s, by - 96 * s, cx - 62 * s, by - 40 * s, s); arm(x, cx + 50 * s, by - 96 * s, cx + 62 * s, by - 40 * s, s); }
  else if (ar === 'behind') { arm(x, cx - 48 * s, by - 96 * s, cx - 14 * s, by - 52 * s, s); arm(x, cx + 48 * s, by - 96 * s, cx + 10 * s, by - 50 * s, s); }
  else if (ar === 'reach') { arm(x, cx - 50 * s, by - 96 * s, cx - 62 * s, by - 40 * s, s); arm(x, cx + 50 * s, by - 100 * s, cx + 96 * s, by - 120 * s, s); }
  // collar band
  shape(x, [[cx - 26 * s, by - 126 * s], [cx + 26 * s, by - 126 * s], [cx + 24 * s, by - 114 * s], [cx - 24 * s, by - 114 * s]], JACKET, { w: 2.2 });
  // head from behind: ears, then hair over almost all of it
  const hy = by - 178 * s, t = o.turn ?? 0;
  for (const sx of [-1, 1]) shape(x, ellPts(cx + sx * 58 * s + t * 8 * s, hy + 6 * s, 9 * s, 14 * s, 14), SKIN, { w: 2.2 });
  shape(x, ellPts(cx, hy, 60 * s, 58 * s, 32), SKIN, { w: 3 });
  const hair = [...ellPts(cx + t * 6 * s, hy - 4 * s, 61 * s, 56 * s, 26, Math.PI * .97, Math.PI * 2.03), [cx + 50 * s, hy + 24 * s], [cx + 30 * s, hy + 38 * s], [cx, hy + 41 * s], [cx - 30 * s, hy + 38 * s], [cx - 50 * s, hy + 24 * s]];
  shape(x, hair, HAIR, { w: 3, jit: .3 });
  line(x, ellPts(cx + t * 6 * s - 14 * s, hy - 14 * s, 34 * s, 30 * s, 14, Math.PI * 1.15, Math.PI * 1.55), { w: 3.4 * s, ink: '#5a524a', alpha: .8, double: false, over: 0, jit: .3 });
}

// A woman as a black silhouette (no face). o: { walk, baby, grey (0..1 fade to grey), garland, arms }
export function woman(x, cx, gy, s = 1, o = {}) {
  seed(o.seed ?? 23);
  const col = o.col || PAL.black, bob = o.walk == null ? 0 : Math.abs(Math.sin(o.walk)) * 3 * s, by = gy - 64 * s - bob;
  legs(x, cx, gy, s * .92, o.walk, col);
  // pha nung skirt flaring a little, sabai over the shoulder
  const body = [[cx - 36 * s, by - 118 * s], [cx + 36 * s, by - 118 * s], [cx + 50 * s, by - 60 * s], [cx + 56 * s, by], [cx - 56 * s, by], [cx - 50 * s, by - 60 * s]];
  shape(x, body, col, { w: 3, ink: col });
  line(x, [[cx - 34 * s, by - 112 * s], [cx + 46 * s, by - 50 * s]], { w: 2, ink: '#4a433b', alpha: .9, double: false });
  line(x, [[cx - 50 * s, by - 52 * s], [cx + 50 * s, by - 56 * s]], { w: 1.6, ink: '#4a433b', alpha: .8, double: false });
  if (o.baby) { shape(x, ellPts(cx + 6 * s, by - 86 * s, 30 * s, 20 * s, 20), '#e6dfcf', { w: 2.4 }); shape(x, ellPts(cx + 28 * s, by - 94 * s, 13 * s, 12 * s, 14), '#d9d0bd', { w: 2 });
    arm(x, cx - 36 * s, by - 108 * s, cx + 8 * s, by - 74 * s, s, col, col); }
  else if (o.arms === 'hold') { arm(x, cx - 36 * s, by - 108 * s, cx - 6 * s, by - 70 * s, s, col, col); arm(x, cx + 36 * s, by - 108 * s, cx + 6 * s, by - 72 * s, s, col, col); }
  else { arm(x, cx - 36 * s, by - 108 * s, cx - 48 * s, by - 56 * s, s, col, col); arm(x, cx + 36 * s, by - 108 * s, cx + 48 * s, by - 56 * s, s, col, col); }
  // head with the short court hairstyle of the 1920s
  const hy = by - 160 * s;
  shape(x, [[cx - 14 * s, by - 124 * s], [cx + 14 * s, by - 124 * s], [cx + 12 * s, by - 112 * s], [cx - 12 * s, by - 112 * s]], col, { w: 2, ink: col });
  shape(x, ellPts(cx, hy - 40 * s, 20 * s, 14 * s, 16), col, { w: 2.4, ink: col });   // small top-knot
  shape(x, ellPts(cx, hy, 54 * s, 52 * s, 30), col, { w: 3, ink: col });
  line(x, ellPts(cx, hy, 54 * s, 52 * s, 30, Math.PI * .15, Math.PI * .85), { w: 2.6, ink: '#6e655a', double: false, over: 0, jit: .4 });
  line(x, ellPts(cx - 10 * s, hy - 8 * s, 34 * s, 32 * s, 12, Math.PI * 1.15, Math.PI * 1.5), { w: 3 * s, ink: '#4a433b', double: false, over: 0, jit: .3 });
  if (o.garland) { const g = ellPts(cx, hy - 40 * s, 24 * s, 9 * s, 18); for (const [px, py] of g) shape(x, ellPts(px, py, 3.4 * s, 3.4 * s, 8), '#eee7d4', { w: 1, double: false }); }
}

// A child silhouette (k: 0 toddler … 1 girl)
export function child(x, cx, gy, s = 1, o = {}) { woman(x, cx, gy, s * (.5 + .25 * (o.k ?? 0)), { ...o, garland: false }); }

// A swaddled baby (lying, seen from the side; just a bundle and a tuft)
export function bundle(x, cx, cy, s = 1) {
  shape(x, ellPts(cx, cy, 46 * s, 22 * s, 22), '#e9e2d0', { w: 2.6 });
  line(x, [[cx - 20 * s, cy - 18 * s], [cx - 8 * s, cy + 20 * s]], { w: 1.4, alpha: .5, double: false }); line(x, [[cx + 2 * s, cy - 20 * s], [cx + 14 * s, cy + 18 * s]], { w: 1.4, alpha: .5, double: false });
  shape(x, ellPts(cx + 44 * s, cy - 6 * s, 16 * s, 15 * s, 16), '#ddd3be', { w: 2.2 });
  line(x, [[cx + 50 * s, cy - 19 * s], [cx + 56 * s, cy - 24 * s]], { w: 2, double: false });
}

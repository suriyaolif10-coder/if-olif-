// The film in the sepia storybook style, one scene per render: ?scene=S01 … S10. plans.js gives the timeline
// (shots, hits, subtitles, music, sound) from the voice alignment; scenes.js draws the shots on a 2D canvas.
import { ss, seg, clamp, lerp, eio, track } from './lib.js';
import { makePlan } from '../plans.js';
import { grime, canvas, seed } from './ink.js';
import { sticker, subtitle } from './ui.js';
import * as SC from './scenes.js';

const Q = new URLSearchParams(location.search), SCENE = Q.get('scene') || 'S01';
const A = await (await fetch(`align/${SCENE}.json`)).json();
const TL = makePlan(SCENE, A);
const FROM = Q.has('from') ? +Q.get('from') : 0, TO = Q.has('to') ? +Q.get('to') : TL.DUR;
window.DUR = +(TO - FROM).toFixed(3);
window.EV = [{ t: 0, type: 'plan', plan: TL }];
const TR = { cut: 0, dissolve: .6, slow: 1.2 };
const plan = TL.SHOTS.map(([id, start, tr]) => ({ id, start, tin: TR[tr || 'cut'] ?? 0 }));
plan.forEach((s, i) => { s.end = i + 1 < plan.length ? plan[i + 1].start : TL.DUR; });
const Pf = i => TL.P[Math.min(i, TL.P.length - 1)], Pef = i => TL.Pe[Math.min(i, TL.Pe.length - 1)];

globalThis.PHOTOS = {};
await Promise.all(['p1', 'p2', 'p3', 'p4', 'p5', 'k1', 'w1', 'w2', 'w3', 'w4', 'w5a', 'w5b', 'w5c'].map(k => new Promise(res => { const im = new Image(); im.onload = () => { PHOTOS[k] = im; res(); }; im.onerror = () => res(); im.src = `photos/${k}.jpg`; })));
const main = document.getElementById('c'), X = main.getContext('2d');
await Promise.all([document.fonts.load('40px KanitS', 'พฤศจิกายน 2468'), document.fonts.load('40px KanitB', 'รัชกาลที่ 6')]);
const GRIME = grime(1920, 1080), BGS = 1.5;
const bufA = canvas(1920, 1080), bufB = canvas(1920, 1080);

const live = new Map();
function get(i) {
  if (live.has(i)) return live.get(i);
  const p = plan[i], E = { H: TL.HIT, T0: p.start, T1: p.end, DUR: TL.DUR, P: Pf, Pe: Pef, scene: SCENE };
  const sh = SC[p.id](E);
  const bg = canvas(1920 * BGS, 1080 * BGS), bx = bg.getContext('2d'); bx.scale(BGS, BGS); seed(sh.seed ?? 1); sh.bg(bx);
  const cam = track(sh.cam || [[p.start, [960, 540, 1]], [p.end + .5, [960, 530, 1.06]]]);
  const o = { sh, bg, cam, E }; live.set(i, o); return o;
}
function gc(keep) { for (const i of [...live.keys()]) if (!keep.includes(i)) live.delete(i); }

function draw(i, t, x) {
  const { sh, bg, cam, E } = get(i);
  const k0 = (sh.cam || [[E.T0]])[0][0], ck = sh.cam ? sh.cam[sh.cam.length - 1][0] : E.T1 + .5;
  const c = cam(sh.camLinear ? t : lerp(k0, ck, eio(seg(t, k0, ck))));
  x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = '#1a1612'; x.fillRect(0, 0, 1920, 1080);
  const shake = sh.shake ? sh.shake(t) : 0;
  x.translate(960 + shake * Math.sin(t * 61), 540 + shake * Math.cos(t * 47)); x.scale(c[2], c[2]); x.translate(-c[0], -c[1]);
  x.drawImage(bg, 0, 0, 1920, 1080);
  seed(777); sh.draw?.(x, t);
  x.setTransform(1, 0, 0, 1, 0, 0);
  sh.fx?.(x, t);
  x.globalCompositeOperation = 'saturation'; x.fillStyle = 'rgba(128,128,128,.42)'; x.fillRect(0, 0, 1920, 1080);
  x.globalCompositeOperation = 'multiply'; x.fillStyle = '#e6dcc6'; x.fillRect(0, 0, 1920, 1080); x.drawImage(GRIME, 0, 0); x.globalCompositeOperation = 'source-over';
  for (const st of sh.stk || []) sticker(x, st, t);
}

function R(t) {
  let i = plan.findIndex(p => t >= p.start && t < p.end); if (i < 0) i = plan.length - 1;
  const p = plan[i], tl = t - p.start;
  if (i > 0 && p.tin > 0 && tl < p.tin) {
    draw(i - 1, t, bufA.getContext('2d')); draw(i, t, bufB.getContext('2d')); gc([i - 1, i]);
    X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.drawImage(bufA, 0, 0); X.globalAlpha = ss(tl / p.tin); X.drawImage(bufB, 0, 0); X.globalAlpha = 1;
  } else { draw(i, t, X); gc([i]); }
  X.setTransform(1, 0, 0, 1, 0, 0);
  let c = null, a = 0;
  for (const q of TL.cues) if (t > q.t0 && t < q.t1) { c = q; a = Math.min(ss(seg(t, q.t0, q.t0 + .15)), 1 - ss(seg(t, q.t1 - .18, q.t1))); }
  if (!Q.has('nosub') && c) subtitle(X, c.th, a);
  const fin = TL.fadeOut ? 1 - ss(seg(t, TL.DUR - TL.fadeOut, TL.DUR - .05)) : 1, fi = TL.fadeIn ? ss(clamp(t / TL.fadeIn)) : 1;
  const f = fi * fin; if (f < 1) { X.fillStyle = `rgba(0,0,0,${1 - f})`; X.fillRect(0, 0, 1920, 1080); }
}
window.render = t => R(FROM + t);
window.READY = true;

// S01 "สองวัน": one timeline (timeline.json) drives the picture and subtitles; mix.js reads the same file.
// ?from=a&to=b renders a span; ?nosub=1 hides subtitles; ?ssaa=N supersampling (default 2).
import * as THREE from 'three';
import { Pipe } from './post.js';
import { dispose } from './stage.js';
import { ss, seg, clamp } from './lib.js';
import * as SH from './shots.js';

const Q = new URLSearchParams(location.search), SSAA = +(Q.get('ssaa') || 2);
const TL = await (await fetch('timeline.json')).json();
const FROM = Q.has('from') ? +Q.get('from') : 0, TO = Q.has('to') ? +Q.get('to') : TL.DUR;
window.DUR = +(TO - FROM).toFixed(3);
const BUILD = { night: SH.night, room: SH.room, king: SH.king, title: SH.title };
const TR = { cut: { type: 'cut', dur: 0 }, dissolve: { type: 'dissolve', dur: .9 } };
const plan = TL.SHOTS.map(([id, start, tr]) => ({ id, start, in: TR[tr] || TR.cut }));
plan.forEach((s, i) => { s.end = i + 1 < plan.length ? plan[i + 1].start : TL.DUR; });

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: true });
renderer.setPixelRatio(SSAA); renderer.setSize(1920, 1080, false);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.VSMShadowMap;
renderer.toneMapping = THREE.NoToneMapping; renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
const pipe = new Pipe(renderer, 1920, 1080, SSAA);
await Promise.all([document.fonts.load('40px Chonburi', 'พฤศจิกายน 2468'), document.fonts.load('500 40px NotoSerifThai', 'พระราชธิดา')]);

const live = new Map();
function get(i) { if (!live.has(i)) live.set(i, BUILD[plan[i].id]({ H: TL.HIT, T0: plan[i].start, T1: plan[i].end, DUR: TL.DUR })); return live.get(i); }
function gc(keep) { for (const [i, s] of live) if (!keep.includes(i)) { dispose(s.S.scene); live.delete(i); } }
function draw(i, t, target) { const s = get(i); s.update(t); pipe.shot(s.S.scene, s.S.cam, s.post(t), target); return s.grade(t); }

const sub = document.getElementById('sub'), th = sub.querySelector('.th');
function R(t) {
  let i = plan.findIndex(p => t >= p.start && t < p.end); if (i < 0) i = plan.length - 1;
  const p = plan[i], tl = t - p.start;
  let g, mixB = 0;
  if (i > 0 && p.in.type !== 'cut' && tl < p.in.dur) { draw(i - 1, t, pipe.rtA); g = draw(i, t, pipe.rtB); mixB = ss(tl / p.in.dur); gc([i - 1, i]); }
  else { g = draw(i, t, pipe.rtA); gc([i]); }
  const fin = 1 - ss(seg(t, TL.DUR - 1.4, TL.DUR - .05));
  pipe.final({ ...g, mixB, fade: (g.fade ?? 1) * ss(clamp(t / .4)) * fin });
  let c = null, a = 0;
  for (const q of TL.cues) if (t > q.t0 && t < q.t1) { c = q; a = Math.min(ss(seg(t, q.t0, q.t0 + .2)), 1 - ss(seg(t, q.t1 - .22, q.t1))); }
  th.textContent = c ? c.th : ''; sub.style.opacity = Q.has('nosub') ? 0 : a;
}
window.render = t => R(FROM + t);
window.READY = true;

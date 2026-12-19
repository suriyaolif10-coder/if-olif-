// kit: shared paper helpers and motifs (from S01) in one paper lightbox. Each build(E) → { S, update(t), post(t), grade(t) }, t = film seconds.
// Respect rule: royal figures are cut-paper silhouettes from behind; no faces. Symbols carry the story.
import * as THREE from 'three';
import { sheet, skyPanel, moon, setMoon, text } from './paper.js';
import { stage, aim } from './stage.js';
import { mulberry, lerp, clamp, TAU, ss, seg, eio, eo, vnoise } from './lib.js';

export const PAPER = '#9a9a9a', BASE = new THREE.Color(PAPER).r;
export const tint = (m, hex, k = 1) => m.material.color.set(hex).multiplyScalar(k / BASE);
export const CA = new THREE.Color(), CB = new THREE.Color();
export const tintMix = (m, a, b, u, k = 1) => { CA.set(a); CB.set(b); m.material.color.copy(CA.lerp(CB, clamp(u))).multiplyScalar(k / BASE); };
export const cut = (x, fn) => { x.save(); x.globalCompositeOperation = 'destination-out'; x.fillStyle = '#000'; x.strokeStyle = '#000'; fn(); x.restore(); };
export const TITLE = 'Chonburi';
export const flick = t => 1 + .06 * Math.sin(7.3 * t) * Math.sin(3.1 * t) + .03 * Math.sin(17 * t + 1);

// ——— lamp-on helper: each layer's translucency (and glow) switches on in a stagger ———
export function lamp(layers) { return (t, t0, step = .4) => layers.forEach((m, i) => { const k = ss(seg(t, t0 + i * step, t0 + i * step + .5)); const u = m.material.userData.u; u.uTrans.value = m.userData.trans0 * k; }); }
export function remember(m, trans) { m.userData.trans0 = trans; return m; }

export function glowDisc(r, col = '#ffd590') {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(r * 2, r * 2), new THREE.ShaderMaterial({ uniforms: { col: { value: new THREE.Color(col) }, k: { value: 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'varying vec2 vUv; uniform vec3 col; uniform float k; void main(){ float r = length(vUv - .5) * 2.; gl_FragColor = vec4(col * k * (pow(max(0., 1. - r), 3.) * .9 + pow(max(0., 1. - r * 4.), 2.) * .8), 1.); }' }));
  m.renderOrder = 12; m.userData.set = k => { m.material.uniforms.k.value = k; }; return m;
}

// ——— a paper strip with glowing gold letters, revealed from its left edge (texture repeat follows the scale, glyphs never squash) ———
export function strip(S, U, o) {
  const m = S.add(sheet({ U, w: o.w, h: o.h, ax: -o.w / 2, z: o.z, trans: .05, glow: o.glow ?? 1.5, glowCol: '#ffc870', ppm: 9000, glowRes: 1, shadow: o.shadow ?? false, recv: false,
    finish: { rim: .25 },
    draw: x => { x.fillStyle = o.bg || '#1d130c'; x.beginPath(); x.roundRect(-o.w / 2, -o.h / 2, o.w, o.h, o.h * .12); x.fill();
      x.strokeStyle = o.rule || '#8a6a3a'; x.lineWidth = o.h * .03; x.strokeRect(-o.w / 2 + o.h * .1, -o.h / 2 + o.h * .1, o.w - o.h * .2, o.h - o.h * .2);
      for (const [s, size, dy] of o.lines) text(x, s, 0, dy, size, o.font || TITLE, { fill: o.fg || '#e8c27a' }); },
    glowDraw: g => { g.fillStyle = '#000'; g.fillRect(-o.w / 2, -o.h / 2, o.w, o.h); for (const [s, size, dy] of o.lines) text(g, s, 0, dy, size, o.font || TITLE, { fill: '#fff' }); } }));
  m.position.set(o.x, o.y, o.z);
  const maps = [m.material.map, m.material.emissiveMap];
  m.userData.reveal = k => { k = clamp(k, .0005, 1); m.scale.x = k; for (const t of maps) if (t) t.repeat.x = k; m.visible = k > .001; };
  m.userData.reveal(0);
  return m;
}

// ——— Thai motifs in metre space ———
export function kanok(x, cx, cy, s, flip = 1) {   // a flame-shaped kranok leaf
  x.beginPath(); x.moveTo(cx - s * .28 * flip, cy);
  x.quadraticCurveTo(cx - s * .42 * flip, cy + s * .62, cx + s * .06 * flip, cy + s);
  x.quadraticCurveTo(cx - s * .06 * flip, cy + s * .55, cx + s * .26 * flip, cy + s * .38);
  x.quadraticCurveTo(cx + s * .18 * flip, cy + s * .12, cx + s * .28 * flip, cy); x.closePath(); x.fill();
}
export function kanokRow(x, x0, x1, y, s, down = false) { for (let u = x0; u <= x1; u += s * .62) { x.save(); if (down) { x.translate(0, 2 * y); x.scale(1, -1); } kanok(x, u, y, s); x.restore(); } }
// a palace hall seen from the front: plinth, wall, stacked gable roofs with chofa and hang hong, optional spire
export function hall(x, cx, base, w, h, o = {}) {
  const wallH = h * .36, tiers = o.tiers ?? 3;
  x.fillRect(cx - w * .54, base, w * 1.08, h * .05);                                   // plinth
  x.fillRect(cx - w / 2, base + h * .05, w, wallH);                                    // wall
  let topY = base;
  for (let i = tiers - 1; i >= 0; i--) {
    const yb = base + h * .05 + wallH - h * .02 + i * h * .1, hw = w / 2 * (1.12 - i * .2), ah = h * .22;
    x.beginPath(); x.moveTo(cx - hw - h * .02, yb - h * .015);
    x.quadraticCurveTo(cx - hw * .5, yb + ah * .3, cx, yb + ah); x.quadraticCurveTo(cx + hw * .5, yb + ah * .3, cx + hw + h * .02, yb - h * .015);
    x.lineTo(cx + hw - h * .01, yb - h * .025); x.lineTo(cx - hw + h * .01, yb - h * .025); x.closePath(); x.fill();
    x.lineWidth = h * .012; x.lineCap = 'round';
    for (const sx of [-1, 1]) { x.beginPath(); x.moveTo(cx + sx * (hw + h * .02), yb - h * .015); x.quadraticCurveTo(cx + sx * (hw + h * .05), yb - h * .005, cx + sx * (hw + h * .045), yb + h * .03); x.stroke(); }   // hang hong
    if (i === tiers - 1) { x.beginPath(); x.moveTo(cx, yb + ah - h * .01); x.quadraticCurveTo(cx + h * .02, yb + ah + h * .05, cx - h * .025, yb + ah + h * .075); x.stroke(); topY = yb + ah; }   // chofa
  }
  if (o.spire) {   // stacked diminishing tiers and a needle
    let y = topY - h * .02, ww = w * .22;
    x.fillRect(cx - ww / 2, y, ww, h * .08); y += h * .08;
    for (let k = 0; k < 7; k++) { const wk = ww * (1 - k * .12); x.beginPath(); x.moveTo(cx - wk / 2, y); x.lineTo(cx - wk * .42, y + h * .045); x.lineTo(cx + wk * .42, y + h * .045); x.lineTo(cx + wk / 2, y); x.fill(); y += h * .05; }
    x.beginPath(); x.moveTo(cx - ww * .1, y); x.lineTo(cx, y + h * .35); x.lineTo(cx + ww * .1, y); x.fill();
  }
  // arched windows, lighter paper (the glow map lights them)
  const n = o.win ?? 5, wy = base + h * .12, ww = w / (n * 2.2), wh = wallH * .62;
  x.save(); x.fillStyle = '#d0b080';
  for (let i = 0; i < n; i++) { const wx = cx - w / 2 + (i + .5) * w / n; archPath(x, wx, wy, ww, wh); x.fill(); }
  x.restore();
}
export function hallWindows(g, cx, base, w, h, o = {}) {
  const wallH = h * .36, n = o.win ?? 5, wy = base + h * .12, ww = w / (n * 2.2), wh = wallH * .62;
  for (let i = 0; i < n; i++) { const wx = cx - w / 2 + (i + .5) * w / n; g.fillStyle = i === o.hot ? '#fff' : `rgba(255,255,255,${o.dim ?? .3})`; archPath(g, wx, wy, ww, wh); g.fill(); }
}
export function archPath(x, cx, y, w, h) { x.beginPath(); x.moveTo(cx - w / 2, y); x.lineTo(cx - w / 2, y + h * .7); x.quadraticCurveTo(cx - w / 2, y + h * .92, cx, y + h); x.quadraticCurveTo(cx + w / 2, y + h * .92, cx + w / 2, y + h * .7); x.lineTo(cx + w / 2, y); x.closePath(); }
export function tree(x, cx, base, r, seed = 1) {
  const R = mulberry(seed); x.fillRect(cx - r * .08, base, r * .16, r * 1.2);
  for (let i = 0; i < 9; i++) { const a = R() * TAU, d = R() * r * .55; x.beginPath(); x.arc(cx + Math.cos(a) * d, base + r * 1.5 + Math.sin(a) * d * .7, r * (.42 + R() * .25), 0, TAU); x.fill(); }
}
export function palm(x, cx, base, h, lean = .1) {
  x.lineWidth = h * .035; x.lineCap = 'round'; x.beginPath(); x.moveTo(cx, base); x.quadraticCurveTo(cx + lean * h * .3, base + h * .5, cx + lean * h, base + h); x.stroke();
  const tx = cx + lean * h, ty = base + h;
  for (let i = 0; i < 9; i++) { const a = -2.6 + i * .64, l = h * (.32 + .06 * Math.sin(i * 3)); x.lineWidth = h * .022; x.beginPath(); x.moveTo(tx, ty); x.quadraticCurveTo(tx + Math.cos(a + .5) * l * .5, ty + Math.sin(a + .5) * l * .6 + h * .06, tx + Math.cos(a) * l, ty + Math.sin(a) * l * .6); x.stroke(); }
}
export function semaWall(x, x0, x1, y, h) {   // wall with bai sema crenellations
  x.fillRect(x0, y - .3, x1 - x0, .3 + h);
  for (let u = x0; u < x1; u += h * 1.1) { x.beginPath(); x.moveTo(u + h * .15, y + h); x.quadraticCurveTo(u + h * .15, y + h * 1.45, u + h * .5, y + h * 1.9); x.quadraticCurveTo(u + h * .85, y + h * 1.45, u + h * .85, y + h); x.fill(); }
}
// a Thai swinging cradle (front view), local origin at the floor centre, size s ≈ width
export function cradle(x, s, baby = true) {
  x.lineCap = 'round'; x.lineWidth = s * .045;
  for (const sx of [-1, 1]) { x.beginPath(); x.moveTo(sx * s * .5, 0); x.lineTo(sx * s * .42, s * .78); x.lineTo(sx * s * .34, 0); x.stroke(); }   // A-frame legs
  x.fillRect(-s * .52, s * .76, s * 1.04, s * .05);                                     // top beam
  for (const sx of [-1, 1]) { x.beginPath(); x.arc(sx * s * .53, s * .81, s * .035, 0, TAU); x.fill(); x.lineWidth = s * .022; x.beginPath(); x.moveTo(sx * s * .53, s * .84); x.quadraticCurveTo(sx * s * .5, s * .93, sx * s * .58, s * .95); x.stroke(); }
  x.lineWidth = s * .012;
  for (const sx of [-1, 1]) for (const ex of [.38, .16]) { x.beginPath(); x.moveTo(sx * s * .26, s * .76); x.lineTo(sx * s * ex, s * .3); x.stroke(); }   // ropes (sa-raek)
  x.beginPath(); x.moveTo(-s * .4, s * .3); x.quadraticCurveTo(0, -s * .02, s * .4, s * .3); x.lineTo(s * .36, s * .34); x.lineTo(-s * .36, s * .34); x.closePath(); x.fill();   // the boat-shaped basket
  if (baby) { x.beginPath(); x.ellipse(s * .05, s * .345, s * .2, s * .045, 0, Math.PI, 0, true); x.fill();   // the swaddled child, a soft mound
  x.beginPath(); x.arc(-s * .2, s * .36, s * .05, 0, TAU); x.fill(); }
  cut(x, () => { for (let i = -3; i <= 3; i++) { x.beginPath(); const cx = i * s * .085, cy = s * .2 + Math.abs(i) * s * .012; x.moveTo(cx, cy - s * .035); x.lineTo(cx + s * .025, cy); x.lineTo(cx, cy + s * .035); x.lineTo(cx - s * .025, cy); x.closePath(); x.fill(); } });
}
// the King seen from behind, standing: body (local origin at the feet) — hands clasped behind, uniform with epaulettes
export function kingBody(x) {
  x.beginPath();
  x.moveTo(-.0058, .1345); x.quadraticCurveTo(-.017, .1325, -.0245, .1285);               // collar to shoulder, sloping
  x.quadraticCurveTo(-.0292, .126, -.0288, .117);                                       // shoulder cap
  x.quadraticCurveTo(-.0296, .104, -.0268, .094);                                       // upper arm
  x.quadraticCurveTo(-.0236, .084, -.0196, .079);                                       // elbow turning in to the clasped hands
  x.quadraticCurveTo(-.0188, .072, -.0205, .064);                                       // jacket skirt flares a little
  x.lineTo(-.0128, .0625); x.lineTo(-.0118, .0065);                                      // left leg
  x.quadraticCurveTo(-.0075, .0045, -.0028, .0065); x.lineTo(-.0012, .052);
  x.lineTo(.0012, .052); x.lineTo(.0028, .0065); x.quadraticCurveTo(.0075, .0045, .0118, .0065);
  x.lineTo(.0128, .0625); x.lineTo(.0205, .064);
  x.quadraticCurveTo(.0188, .072, .0196, .079); x.quadraticCurveTo(.0236, .084, .0268, .094);
  x.quadraticCurveTo(.0296, .104, .0288, .117); x.quadraticCurveTo(.0292, .126, .0245, .1285);
  x.quadraticCurveTo(.017, .1325, .0058, .1345); x.closePath(); x.fill();
  for (const sx of [-1, 1]) { x.beginPath(); x.ellipse(sx * .0078, .0035, .0068, .0032, 0, 0, TAU); x.fill(); }   // shoes
  for (const sx of [-1, 1]) { x.save(); x.translate(sx * .0245, .1272); x.rotate(sx * -.32); x.fillRect(-.0058, -.0016, .0116, .0034); for (let i = 0; i < 7; i++) x.fillRect(-.0055 + i * .0018, -.0048, .0006, .0034); x.restore(); }   // epaulettes with fringe
  cut(x, () => { x.lineWidth = .0005; x.beginPath(); x.moveTo(-.019, .0655); x.lineTo(.019, .0655); x.stroke(); x.beginPath(); x.moveTo(0, .0655); x.lineTo(0, .11); x.stroke();
    x.beginPath(); x.moveTo(-.016, .081); x.quadraticCurveTo(0, .0835, .016, .081); x.stroke(); });                 // hem, back seam, belt line where the hands rest
}
export function kingHead(x) {   // local origin at the neck
  x.fillRect(-.0045, -.002, .009, .007);
  x.beginPath(); x.ellipse(0, .0158, .0102, .0124, 0, 0, TAU); x.fill();
  for (const sx of [-1, 1]) { x.beginPath(); x.ellipse(sx * .0098, .0145, .0022, .0034, 0, 0, TAU); x.fill(); }
}


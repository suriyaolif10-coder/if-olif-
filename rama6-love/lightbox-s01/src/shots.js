// S01 "สองวัน" — four shots in one paper lightbox. Each build(E) → { S, update(t), post(t), grade(t) }, t = film seconds.
// Respect rule: royal figures are cut-paper silhouettes from behind; no faces. Symbols carry the story.
import * as THREE from 'three';
import { sheet, skyPanel, moon, setMoon, text } from './paper.js';
import { stage, aim } from './stage.js';
import { mulberry, lerp, clamp, TAU, ss, seg, eio, eo, vnoise } from './lib.js';

export const PAPER = '#9a9a9a', BASE = new THREE.Color(PAPER).r;
const tint = (m, hex, k = 1) => m.material.color.set(hex).multiplyScalar(k / BASE);
const CA = new THREE.Color(), CB = new THREE.Color();
const tintMix = (m, a, b, u, k = 1) => { CA.set(a); CB.set(b); m.material.color.copy(CA.lerp(CB, clamp(u))).multiplyScalar(k / BASE); };
const cut = (x, fn) => { x.save(); x.globalCompositeOperation = 'destination-out'; x.fillStyle = '#000'; x.strokeStyle = '#000'; fn(); x.restore(); };
const TITLE = 'Chonburi';
const flick = t => 1 + .06 * Math.sin(7.3 * t) * Math.sin(3.1 * t) + .03 * Math.sin(17 * t + 1);

// ——— lamp-on helper: each layer's translucency (and glow) switches on in a stagger ———
function lamp(layers) { return (t, t0, step = .4) => layers.forEach((m, i) => { const k = ss(seg(t, t0 + i * step, t0 + i * step + .5)); const u = m.material.userData.u; u.uTrans.value = m.userData.trans0 * k; }); }
function remember(m, trans) { m.userData.trans0 = trans; return m; }

export function glowDisc(r, col = '#ffd590') {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(r * 2, r * 2), new THREE.ShaderMaterial({ uniforms: { col: { value: new THREE.Color(col) }, k: { value: 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'varying vec2 vUv; uniform vec3 col; uniform float k; void main(){ float r = length(vUv - .5) * 2.; gl_FragColor = vec4(col * k * (pow(max(0., 1. - r), 3.) * .9 + pow(max(0., 1. - r * 4.), 2.) * .8), 1.); }' }));
  m.renderOrder = 12; m.userData.set = k => { m.material.uniforms.k.value = k; }; return m;
}

// ——— a paper strip with glowing gold letters, revealed from its left edge (texture repeat follows the scale, glyphs never squash) ———
function strip(S, U, o) {
  const m = S.add(sheet({ U, w: o.w, h: o.h, ax: -o.w / 2, z: o.z, trans: .05, glow: o.glow ?? 1.5, glowCol: '#ffc870', ppm: 9000, glowRes: 1, shadow: o.shadow ?? false, recv: false,
    finish: { rim: .25 },
    draw: x => { x.fillStyle = o.bg || '#1d130c'; x.beginPath(); x.roundRect(-o.w / 2, -o.h / 2, o.w, o.h, o.h * .12); x.fill();
      x.strokeStyle = '#8a6a3a'; x.lineWidth = o.h * .03; x.strokeRect(-o.w / 2 + o.h * .1, -o.h / 2 + o.h * .1, o.w - o.h * .2, o.h - o.h * .2);
      for (const [s, size, dy] of o.lines) text(x, s, 0, dy, size, o.font || TITLE, { fill: '#e8c27a' }); },
    glowDraw: g => { g.fillStyle = '#000'; g.fillRect(-o.w / 2, -o.h / 2, o.w, o.h); for (const [s, size, dy] of o.lines) text(g, s, 0, dy, size, o.font || TITLE, { fill: '#fff' }); } }));
  m.position.set(o.x, o.y, o.z);
  const maps = [m.material.map, m.material.emissiveMap];
  m.userData.reveal = k => { k = clamp(k, .0005, 1); m.scale.x = k; for (const t of maps) if (t) t.repeat.x = k; m.visible = k > .001; };
  m.userData.reveal(0);
  return m;
}

// ——— Thai motifs in metre space ———
function kanok(x, cx, cy, s, flip = 1) {   // a flame-shaped kranok leaf
  x.beginPath(); x.moveTo(cx - s * .28 * flip, cy);
  x.quadraticCurveTo(cx - s * .42 * flip, cy + s * .62, cx + s * .06 * flip, cy + s);
  x.quadraticCurveTo(cx - s * .06 * flip, cy + s * .55, cx + s * .26 * flip, cy + s * .38);
  x.quadraticCurveTo(cx + s * .18 * flip, cy + s * .12, cx + s * .28 * flip, cy); x.closePath(); x.fill();
}
function kanokRow(x, x0, x1, y, s, down = false) { for (let u = x0; u <= x1; u += s * .62) { x.save(); if (down) { x.translate(0, 2 * y); x.scale(1, -1); } kanok(x, u, y, s); x.restore(); } }
// a palace hall seen from the front: plinth, wall, stacked gable roofs with chofa and hang hong, optional spire
function hall(x, cx, base, w, h, o = {}) {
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
function hallWindows(g, cx, base, w, h, o = {}) {
  const wallH = h * .36, n = o.win ?? 5, wy = base + h * .12, ww = w / (n * 2.2), wh = wallH * .62;
  for (let i = 0; i < n; i++) { const wx = cx - w / 2 + (i + .5) * w / n; g.fillStyle = i === o.hot ? '#fff' : `rgba(255,255,255,${o.dim ?? .3})`; archPath(g, wx, wy, ww, wh); g.fill(); }
}
function archPath(x, cx, y, w, h) { x.beginPath(); x.moveTo(cx - w / 2, y); x.lineTo(cx - w / 2, y + h * .7); x.quadraticCurveTo(cx - w / 2, y + h * .92, cx, y + h); x.quadraticCurveTo(cx + w / 2, y + h * .92, cx + w / 2, y + h * .7); x.lineTo(cx + w / 2, y); x.closePath(); }
function tree(x, cx, base, r, seed = 1) {
  const R = mulberry(seed); x.fillRect(cx - r * .08, base, r * .16, r * 1.2);
  for (let i = 0; i < 9; i++) { const a = R() * TAU, d = R() * r * .55; x.beginPath(); x.arc(cx + Math.cos(a) * d, base + r * 1.5 + Math.sin(a) * d * .7, r * (.42 + R() * .25), 0, TAU); x.fill(); }
}
function palm(x, cx, base, h, lean = .1) {
  x.lineWidth = h * .035; x.lineCap = 'round'; x.beginPath(); x.moveTo(cx, base); x.quadraticCurveTo(cx + lean * h * .3, base + h * .5, cx + lean * h, base + h); x.stroke();
  const tx = cx + lean * h, ty = base + h;
  for (let i = 0; i < 9; i++) { const a = -2.6 + i * .64, l = h * (.32 + .06 * Math.sin(i * 3)); x.lineWidth = h * .022; x.beginPath(); x.moveTo(tx, ty); x.quadraticCurveTo(tx + Math.cos(a + .5) * l * .5, ty + Math.sin(a + .5) * l * .6 + h * .06, tx + Math.cos(a) * l, ty + Math.sin(a) * l * .6); x.stroke(); }
}
function semaWall(x, x0, x1, y, h) {   // wall with bai sema crenellations
  x.fillRect(x0, y - .3, x1 - x0, .3 + h);
  for (let u = x0; u < x1; u += h * 1.1) { x.beginPath(); x.moveTo(u + h * .15, y + h); x.quadraticCurveTo(u + h * .15, y + h * 1.45, u + h * .5, y + h * 1.9); x.quadraticCurveTo(u + h * .85, y + h * 1.45, u + h * .85, y + h); x.fill(); }
}
// a Thai swinging cradle (front view), local origin at the floor centre, size s ≈ width
function cradle(x, s) {
  x.lineCap = 'round'; x.lineWidth = s * .045;
  for (const sx of [-1, 1]) { x.beginPath(); x.moveTo(sx * s * .5, 0); x.lineTo(sx * s * .42, s * .78); x.lineTo(sx * s * .34, 0); x.stroke(); }   // A-frame legs
  x.fillRect(-s * .52, s * .76, s * 1.04, s * .05);                                     // top beam
  for (const sx of [-1, 1]) { x.beginPath(); x.arc(sx * s * .53, s * .81, s * .035, 0, TAU); x.fill(); x.lineWidth = s * .022; x.beginPath(); x.moveTo(sx * s * .53, s * .84); x.quadraticCurveTo(sx * s * .5, s * .93, sx * s * .58, s * .95); x.stroke(); }
  x.lineWidth = s * .012;
  for (const sx of [-1, 1]) for (const ex of [.38, .16]) { x.beginPath(); x.moveTo(sx * s * .26, s * .76); x.lineTo(sx * s * ex, s * .3); x.stroke(); }   // ropes (sa-raek)
  x.beginPath(); x.moveTo(-s * .4, s * .3); x.quadraticCurveTo(0, -s * .02, s * .4, s * .3); x.lineTo(s * .36, s * .34); x.lineTo(-s * .36, s * .34); x.closePath(); x.fill();   // the boat-shaped basket
  x.beginPath(); x.ellipse(s * .05, s * .345, s * .2, s * .045, 0, Math.PI, 0, true); x.fill();   // the swaddled child, a soft mound
  x.beginPath(); x.arc(-s * .2, s * .36, s * .05, 0, TAU); x.fill();
  cut(x, () => { for (let i = -3; i <= 3; i++) { x.beginPath(); const cx = i * s * .085, cy = s * .2 + Math.abs(i) * s * .012; x.moveTo(cx, cy - s * .035); x.lineTo(cx + s * .025, cy); x.lineTo(cx, cy + s * .035); x.lineTo(cx - s * .025, cy); x.closePath(); x.fill(); } });
}
// the King seen from behind, standing: body (local origin at the feet) — hands clasped behind, uniform with epaulettes
function kingBody(x) {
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
function kingHead(x) {   // local origin at the neck
  x.fillRect(-.0045, -.002, .009, .007);
  x.beginPath(); x.ellipse(0, .0158, .0102, .0124, 0, 0, TAU); x.fill();
  for (const sx of [-1, 1]) { x.beginPath(); x.ellipse(sx * .0098, .0145, .0022, .0034, 0, 0, TAU); x.fill(); }
}

// ═════════════ SHOT 1 · night: darkness, one pinhole → the moon; the lamp turns on; the palace; the date writes itself ═════════════
export function night(E) {
  const H = E.H;
  const S = stage({ light: [.15, .07, -.12], lightR: .17, lightCol: '#b8c8f0', key: 1.0, keyCol: '#c8d4ff', amb: .2, ambCol: '#5a6ca8', floor: .3, keyPos: [-.05, .3, .3], keyTarget: [0, -.03, -.09], keyAngle: 1.0 });
  const { U } = S;
  const sky = S.add(skyPanel({ w: 1.2, h: .62, z: -.142, stops: [[0, '#040820'], [.45, '#0a1534'], [.8, '#172a56'], [1, '#22386a']], stars: 320, starMinY: -.04 }));
  const mn = S.add(moon({ r: .022, x: .215, y: .098, z: -.139, gain: 2.2, halo: 6, haloGain: .4 }));
  const far = S.add(remember(sheet({ U, w: .9, h: .4, z: -.128, trans: .85, ppm: 3000, draw: x => { x.fillStyle = PAPER;
    x.fillRect(-.45, -.2, .9, .17); const R = mulberry(5); for (let u = -.45; u < .45; u += .02 + R() * .02) { x.beginPath(); x.arc(u, -.03, .012 + R() * .014, 0, TAU); x.fill(); }
    for (const [cx, hh] of [[-.33, .07], [-.27, .05], [.31, .06], [.38, .045]]) { x.beginPath(); x.moveTo(cx - .012, -.03); x.lineTo(cx - .004, -.03 + hh * .7); x.lineTo(cx, -.03 + hh); x.lineTo(cx + .004, -.03 + hh * .7); x.lineTo(cx + .012, -.03); x.fill(); } } }), .85));
  const palace = S.add(remember(sheet({ U, w: .9, h: .4, z: -.105, trans: .5, glow: 2.6, glowCol: '#ffbe68', ppm: 4200, glowRes: 1,
    draw: x => { x.fillStyle = PAPER; x.fillRect(-.45, -.2, .9, .13);
      x.fillRect(-.24, -.07, .48, .03);                                                   // galleries
      hall(x, -.17, -.07, .12, .17, { win: 3, tiers: 2 }); hall(x, .19, -.07, .12, .17, { win: 3, tiers: 2 }); hall(x, .02, -.07, .17, .22, { win: 5, spire: true }); },
    glowDraw: g => { g.fillStyle = '#000'; g.fillRect(-.45, -.2, .9, .4); hallWindows(g, -.17, -.07, .12, .17, { win: 3, dim: .25 }); hallWindows(g, .19, -.07, .12, .17, { win: 3, dim: .25 }); hallWindows(g, .02, -.07, .17, .22, { win: 5, hot: 3, dim: .3 }); } }), .5));
  const wall = S.add(remember(sheet({ U, w: .9, h: .4, z: -.085, trans: .3, ppm: 4200, draw: x => { x.fillStyle = PAPER; semaWall(x, -.45, .45, -.095, .014);
    tree(x, -.36, -.095, .04, 3); tree(x, .37, -.095, .045, 8); palm(x, -.28, -.095, .1, .15); palm(x, .3, -.095, .085, -.12); } }), .3));
  const front = S.add(remember(sheet({ U, w: .9, h: .42, z: -.045, trans: .08, ppm: 3600, draw: x => { x.fillStyle = PAPER;
    x.beginPath(); x.moveTo(-.45, -.21); for (let u = -.45; u <= .45; u += .005) x.lineTo(u, -.105 + .008 * Math.sin(u * 30) + .012 * Math.sin(u * 7)); x.lineTo(.45, -.21); x.closePath(); x.fill();
    const R = mulberry(13); for (let i = 0; i < 26; i++) { const u = -.45 + R() * .9; x.beginPath(); x.ellipse(u, -.1 + R() * .012, .006 + R() * .01, .02 + R() * .02, (R() - .5) * .8, 0, TAU); x.fill(); }
    x.lineWidth = .006; x.lineCap = 'round'; x.beginPath(); x.moveTo(-.45, .17); x.quadraticCurveTo(-.32, .14, -.2, .16); x.stroke();      // an overhanging branch, top left
    for (let i = 0; i < 14; i++) { const u = -.42 + i * .017; x.beginPath(); x.ellipse(u, .155 - .012 * Math.sin(i), .008, .004, .4 + i * .3, 0, TAU); x.fill(); } } }), .08));
  tint(far, '#6a86c2'); tint(palace, '#3f5a92'); tint(wall, '#22305c'); tint(front, '#0b1230');
  const on = lamp([far, palace, wall, front]);
  const date = strip(S, U, { w: .17, h: .034, x: -.2, y: .09, z: -.06, lines: [['24 พฤศจิกายน 2468', .016, -.001]] });
  const winGlow = S.add(glowDisc(.03, '#ffc070')); winGlow.position.set(.02 - .085 + 3.5 * .17 / 5, -.07 + .22 * .12 + .02, -.104);
  return {
    S,
    update(t) {
      const hole = eo(seg(t, .15, 1.7));                                        // pinhole → moon
      mn.scale.setScalar(lerp(.06, 1, hole)); setMoon(mn, lerp(.5, 1, hole));
      sky.material.color.setScalar(ss(seg(t, .9, 2.3)) * sky.userData.base);
      on(t, 1.4, .35);
      palace.material.userData.u.uGlowLit.value = ss(seg(t, 2.6, 3.4)) * flick(t);
      winGlow.userData.set(ss(seg(t, 2.8, 3.6)) * .9 * flick(t + 2));
      S.key.intensity = 1.0 * ss(seg(t, 1.2, 2.6)); S.amb.intensity = .2 * ss(seg(t, 1.2, 2.6));
      date.userData.reveal(eio(seg(t, H.date + .2, H.date + 1.6)));
      const p = eio(seg(t, 2.5, 8.2));
      aim(S.cam, [lerp(-.01, .01, p), lerp(.01, .0, p), lerp(.6, .5, p), lerp(0, .012, p), lerp(.0, -.004, p), -.1], t);
    },
    post: () => ({ focus: S.cam.position.z + .105, aper: 7, maxCoc: 8, bloom: { strength: .38, radius: .55, threshold: 1.1 } }),
    grade: () => ({ expo: 1.05 }),
  };
}

// ═════════════ SHOT 2 · the birth room: curtains part, a candle-lit cradle; two days later the candle goes out and the room turns cold ═════════════
export function room(E) {
  const H = E.H, CO = H.candleOut;
  const S = stage({ light: [-.12, -.03, -.1], lightR: .2, lightCol: '#ffcf86', key: 1.2, keyCol: '#ffe2b8', amb: .25, ambCol: '#8a6a50', floor: .35, keyPos: [-.04, .3, .3], keyTarget: [0, -.03, -.09], keyAngle: 1.0 });
  const { U } = S;
  const WX = .135, WY = -.005, WW = .085, WH = .135;
  S.add(skyPanel({ w: .8, h: .5, z: -.152, stops: [[0, '#060c26'], [.6, '#13234c'], [1, '#22386a']], stars: 220 }));
  const mn = S.add(moon({ r: .014, x: WX + .012, y: WY + .085, z: -.149, gain: 2.3, halo: 6, haloGain: .4 }));
  const wallM = S.add(sheet({ U, w: .8, h: .5, z: -.132, trans: .8, ppm: 3600, draw: x => { x.fillStyle = PAPER; x.fillRect(-.4, -.25, .8, .5);
    cut(x, () => { archPath(x, WX, WY, WW, WH); x.fill(); });
    x.lineWidth = .003; x.beginPath(); x.moveTo(WX, WY); x.lineTo(WX, WY + WH * .96); x.moveTo(WX - WW / 2, WY + WH * .42); x.lineTo(WX + WW / 2, WY + WH * .42); x.stroke();
    x.lineWidth = .0015; for (let i = -6; i <= 6; i++) { x.strokeRect(-.4 + (i + 6) * .066, -.19, .05, .07); } } }));
  const pattern = S.add(sheet({ U, w: .8, h: .5, z: -.12, trans: .6, ppm: 3600, draw: x => { x.fillStyle = PAPER;
    x.fillRect(-.4, .118, .8, .01); kanokRow(x, -.4, .4, .128, .02); x.fillRect(-.4, -.115, .8, .008); kanokRow(x, -.4, .4, -.115, .014, true);
    for (const cx of [-.2, .02, .27]) { x.lineWidth = .0018; x.beginPath(); x.moveTo(cx - .05, .118); x.quadraticCurveTo(cx, .085, cx + .05, .118); x.stroke(); for (let i = -2; i <= 2; i++) { x.beginPath(); x.arc(cx + i * .02, .118 - .024 * (1 - (i * i) / 6.25), .003, 0, TAU); x.fill(); } x.beginPath(); x.moveTo(cx, .093); x.lineTo(cx - .004, .078); x.lineTo(cx + .004, .078); x.fill(); } } }));
  const drapes = S.add(sheet({ U, w: .8, h: .5, z: -.105, trans: .45, ppm: 3600, draw: x => { x.fillStyle = PAPER;
    for (const sx of [-1, 1]) { const ex = WX + sx * (WW / 2 + .006); x.beginPath(); x.moveTo(ex, .135); x.quadraticCurveTo(ex + sx * .01, .03, ex + sx * .004, -.1); x.lineTo(ex + sx * .03, -.1); x.quadraticCurveTo(ex + sx * .03, .03, ex + sx * .026, .135); x.closePath(); x.fill(); }
    x.beginPath(); x.moveTo(WX - .065, .14); x.quadraticCurveTo(WX, .1, WX + .065, .14); x.lineTo(WX + .065, .15); x.lineTo(WX - .065, .15); x.fill();
    x.beginPath(); x.moveTo(-.4, .25); x.lineTo(-.4, -.25); x.lineTo(-.33, -.25); x.quadraticCurveTo(-.29, -.02, -.31, .25); x.closePath(); x.fill(); } }));
  const crad = S.add(sheet({ U, w: .2, h: .16, z: -.088, trans: .25, ppm: 7000, ay: -.07, draw: x => { x.fillStyle = PAPER; x.translate(0, -.07); cradle(x, .125); } }));
  crad.position.set(-.005, -.112, -.088);
  const stand = S.add(sheet({ U, w: .06, h: .12, z: -.072, trans: .1, ppm: 8000, draw: x => { x.fillStyle = PAPER; x.translate(0, -.06);
    x.beginPath(); x.moveTo(-.016, 0); x.lineTo(-.005, .006); x.lineTo(-.003, .05); x.lineTo(-.011, .056); x.lineTo(.011, .056); x.lineTo(.003, .05); x.lineTo(.005, .006); x.lineTo(.016, 0); x.closePath(); x.fill();
    x.fillRect(-.0045, .056, .009, .028); } }));
  stand.position.set(-.125, -.054, -.072); stand.scale.setScalar(1.25); stand.position.y = -.0625;
  const flame = S.add(sheet({ U, w: .012, h: .02, ay: -.008, z: -.0715, trans: .3, glow: 3.2, glowCol: '#ffc060', ppm: 16000, glowRes: 1, shadow: false, finish: { rim: 0, under: 0 },
    draw: x => { x.fillStyle = '#e8b060'; x.beginPath(); x.moveTo(0, -.008); x.quadraticCurveTo(.005, -.004, 0, .009); x.quadraticCurveTo(-.005, -.004, 0, -.008); x.fill(); },
    glowDraw: g => { g.fillStyle = '#000'; g.fillRect(-.006, -.01, .012, .02); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(0, -.008); g.quadraticCurveTo(.005, -.004, 0, .009); g.quadraticCurveTo(-.005, -.004, 0, -.008); g.fill(); } }));
  flame.position.set(-.125, -.0325, -.0715);
  const halo = S.add(glowDisc(.07, '#ffb860')); halo.position.set(-.125, -.017, -.07);
  const smoke = S.add(sheet({ U, w: .03, h: .1, z: -.0718, trans: .5, ppm: 9000, shadow: false, recv: false, finish: { rim: 0, under: 0, grain: false }, draw: x => { x.strokeStyle = PAPER; x.lineWidth = .0012; x.lineCap = 'round';
    x.beginPath(); x.moveTo(0, -.05); for (let y = -.05; y <= .05; y += .002) x.lineTo(.004 * Math.sin(y * 160) * (y + .05) * 12, y); x.stroke(); } }));
  smoke.position.set(-.125, .016, -.0718);
  const front = S.add(sheet({ U, w: .8, h: .5, z: -.035, trans: .05, ppm: 3200, draw: x => { x.fillStyle = PAPER;
    x.fillRect(-.4, -.25, .8, .115); x.beginPath(); x.moveTo(-.4, .25); x.lineTo(-.15, .25); x.quadraticCurveTo(-.25, .19, -.4, .14); x.closePath(); x.fill();
    x.fillRect(.22, -.135, .1, .012); x.fillRect(.23, -.2, .008, .07); x.fillRect(.302, -.2, .008, .07);   // a low table
    x.beginPath(); x.ellipse(.27, -.112, .014, .011, 0, 0, TAU); x.fill(); } }));
  // curtains in front that part at the start of the shot
  const curt = [-1, 1].map(sx => { const m = S.add(sheet({ U, w: .2, h: .3, z: .06, trans: .15, ppm: 2400, shadow: false, recv: false, draw: x => { x.fillStyle = PAPER; x.fillRect(-.1, -.15, .2, .3); cut(x, () => { x.lineWidth = .0012; for (let i = -4; i <= 4; i++) { x.beginPath(); x.moveTo(i * .02, -.15); x.quadraticCurveTo(i * .02 + .006, 0, i * .02, .15); x.stroke(); } }); } })); m.userData.sx = sx; tint(m, '#3a1a12'); return m; });
  const two = strip(S, U, { w: .12, h: .028, x: -.19, y: .088, z: -.06, lines: [['สองวันต่อมา', .016, -.001]] });
  const date2 = strip(S, U, { w: .12, h: .019, x: -.19, y: .062, z: -.06, lines: [['26 พฤศจิกายน 2468', .0095, -.0005]], glow: 1.2 });
  const W = { wall: ['#e8b878', '#5a76b0'], pat: ['#c88a50', '#3c5288'], drapes: ['#9a5a30', '#2a3c70'], crad: ['#5a3420', '#1a2650'], stand: ['#3a2214', '#0e1636'], front: ['#1e0e08', '#060a1a'] };
  return {
    S,
    update(t) {
      // cold: every layer cools in a stagger after the candle dies
      const c = i => ss(seg(t, CO + .15 + i * .3, CO + .9 + i * .3));
      tintMix(wallM, ...W.wall, c(0)); tintMix(pattern, ...W.pat, c(1)); tintMix(drapes, ...W.drapes, c(2)); tintMix(crad, ...W.crad, c(3)); tintMix(stand, ...W.stand, c(3)); tintMix(front, ...W.front, c(4));
      const cold = c(2);
      CA.set('#ffcf86'); CB.set('#86a2e0'); U.uLightCol.value.copy(CA.lerp(CB, cold)).multiplyScalar(lerp(flick(t), .8, cold));
      U.uLight.value.set(lerp(-.12, WX, cold), lerp(-.03, WY + .06, cold), -.1); U.uLightR.value = lerp(.2, .15, cold);
      S.key.color.set('#ffe2b8').lerp(new THREE.Color('#b8c8ff'), cold); S.key.intensity = lerp(1.2, .8, cold); S.amb.color.set('#8a6a50').lerp(new THREE.Color('#3a4a88'), cold);
      // the candle: flicker, gutter, out
      const die = seg(t, CO - .25, CO + .15), alive = 1 - ss(die);
      const gutter = die > 0 && die < 1 ? .6 + .4 * Math.sin(t * 60) : 1;
      flame.scale.set(1.7 * alive, Math.max(.001, 1.7 * alive * flick(t) * gutter), 1); flame.visible = alive > .01;
      halo.userData.set(.85 * alive * flick(t + .7) * gutter);
      const sm = seg(t, CO + .05, CO + 2.2); smoke.visible = sm > 0 && sm < 1;
      smoke.material.userData.u.uClip.value.set(-.125, -.032, lerp(0, .12, eo(sm)), 0); if (sm > .55) smoke.material.userData.u.uClip.value.set(-.125, -.032, lerp(0, .12, (sm - .55) / .45), 1);
      smoke.position.x = -.125 + .004 * Math.sin(t * 1.3);
      for (const m of curt) m.position.set(m.userData.sx * lerp(.1, .34, eio(seg(t, E.T0 + .2, E.T0 + 1.6))), 0, .06);
      two.userData.reveal(eio(seg(t, H.two + .2, H.two + 1.1))); date2.userData.reveal(eio(seg(t, H.two + .7, H.two + 1.7)));
      const p = eio(seg(t, E.T0, CO - .6)), q = eio(seg(t, CO + 2, E.T1 + 1));
      aim(S.cam, [lerp(0, -.012, p) + .006 * q, lerp(0, -.006, p), lerp(.48, .435, p) + .025 * q, lerp(0, -.012, p) + .008 * q, lerp(-.005, -.012, p), -.1], t);
    },
    post: () => ({ focus: S.cam.position.z + .088, aper: 9, maxCoc: 10, bloom: { strength: .4, radius: .55, threshold: 1.05 } }),
    grade: () => ({}),
  };
}

// ═════════════ SHOT 3 · the King at the window, the cradle across the room, one moonbeam between them ═════════════
export function king(E) {
  const H = E.H;
  const S = stage({ light: [-.12, .06, -.13], lightR: .15, lightCol: '#9fb6e8', key: .9, keyCol: '#b8c8ff', amb: .2, ambCol: '#4a5c98', floor: .28, keyPos: [.05, .3, .3], keyTarget: [0, -.03, -.09], keyAngle: 1.0 });
  const { U } = S;
  const WX = -.11, WY = -.088, WW = .1, WH = .2;
  S.add(skyPanel({ w: .9, h: .55, z: -.152, stops: [[0, '#050a22'], [.55, '#0f1d44'], [1, '#22386a']], stars: 260 }));
  const mn = S.add(moon({ r: .016, x: WX + .028, y: WY + .17, z: -.149, gain: 2.4, halo: 6, haloGain: .4 }));
  const wallM = S.add(sheet({ U, w: .9, h: .55, z: -.13, trans: .7, ppm: 3400, draw: x => { x.fillStyle = PAPER; x.fillRect(-.45, -.275, .9, .55);
    cut(x, () => { archPath(x, WX, WY, WW, WH); x.fill(); });
    x.lineWidth = .003; x.beginPath(); x.moveTo(WX, WY); x.lineTo(WX, WY + WH * .97); for (const f of [.3, .6]) { x.moveTo(WX - WW / 2, WY + WH * f); x.lineTo(WX + WW / 2, WY + WH * f); } x.stroke(); } }));
  const cols = S.add(sheet({ U, w: .9, h: .55, z: -.115, trans: .5, ppm: 3400, draw: x => { x.fillStyle = PAPER;
    for (const cx of [-.22, .04, .3]) { x.fillRect(cx - .011, -.12, .022, .25); for (let k = 0; k < 4; k++) { const s = .014 - k * .002; kanok(x, cx - .003, .13 + k * .006, s, -1); kanok(x, cx + .003, .13 + k * .006, s, 1); } x.fillRect(cx - .016, -.125, .032, .01); }
    x.fillRect(-.45, .16, .9, .012); kanokRow(x, -.45, .45, .172, .018); } }));
  const crad = S.add(sheet({ U, w: .2, h: .16, z: -.1, trans: .3, ppm: 7000, ay: -.07, draw: x => { x.fillStyle = PAPER; x.translate(0, -.07); cradle(x, .1); } }));
  crad.position.set(.15, -.118, -.1);
  const body = S.add(sheet({ U, w: .07, h: .15, z: -.06, trans: .04, ppm: 9000, ay: -.074, draw: x => { x.fillStyle = PAPER; x.translate(0, -.074); kingBody(x); } }));
  const head = S.add(sheet({ U, w: .03, h: .04, z: -.0598, trans: .04, ppm: 9000, ay: -.016, draw: x => { x.fillStyle = PAPER; x.translate(0, -.016); kingHead(x); } }));
  const KX = WX + .004, KY = -.124;
  const floor = S.add(sheet({ U, w: .9, h: .55, z: -.035, trans: .04, ppm: 3000, draw: x => { x.fillStyle = PAPER; x.fillRect(-.45, -.275, .9, .148);
    for (const sx of [-1, 1]) { x.beginPath(); x.moveTo(sx * .45, .275); x.lineTo(sx * .29, .275); x.quadraticCurveTo(sx * .33, .1, sx * .37, -.13); x.lineTo(sx * .45, -.13); x.closePath(); x.fill(); } } }));
  // one moonbeam: an additive wedge of light from the window to the cradle, in the air in front of the wall
  const SA = [WX + .02, WY + .1], SB = [.15, -.1], SL = Math.hypot(SB[0] - SA[0], SB[1] - SA[1]);
  const shaft = new THREE.Mesh(new THREE.PlaneGeometry(SL, .12), new THREE.ShaderMaterial({ uniforms: { k: { value: 0 }, col: { value: new THREE.Color('#a8c0f0') } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'varying vec2 vUv; uniform float k; uniform vec3 col; void main(){ float w = mix(.12, .5, vUv.x); float d = (vUv.y - .5) / w; float a = exp(-d*d*3.) * smoothstep(0., .12, vUv.x) * (1. - smoothstep(.7, 1., vUv.x)); gl_FragColor = vec4(col * a * k * .35, 1.); }' }));
  shaft.position.set((SA[0] + SB[0]) / 2, (SA[1] + SB[1]) / 2, -.092); shaft.rotation.z = Math.atan2(SB[1] - SA[1], SB[0] - SA[0]); shaft.renderOrder = 11; S.add(shaft);
  shaft.userData.set = k => { shaft.material.uniforms.k.value = k; };
  tint(wallM, '#3a5290'); tint(cols, '#2a3d72'); tint(crad, '#22346a'); tint(body, '#060a1a'); tint(head, '#060a1a'); tint(floor, '#03050f');
  return {
    S,
    update(t) {
      const tl = t - E.T0;
      // one moonbeam from the window across to the cradle
      shaft.userData.set(.55 * ss(seg(tl, .2, 2.0)) * (1 + .05 * Math.sin(t * .9)));
      const breath = .0005 * Math.sin(t * 1.4);
      body.position.set(KX, KY, -.06); body.scale.y = 1 + breath * 2;
      const bow = eio(seg(t, H.bowHead, H.bowHead + 1.4));
      head.position.set(KX, KY + .1335 * (1 + breath * 2) - .0035 * bow, -.0598);
      const p = eio(seg(t, E.T0, E.T1 + .6));
      aim(S.cam, [lerp(-.05, -.01, p), lerp(-.005, .0, p), lerp(.42, .52, p), lerp(-.045, .01, p), lerp(-.012, -.012, p), -.1], t, { hand: .0005 });
    },
    post: t => { const r = eio(seg(t, H.bowHead + .4, H.bowHead + 2.2)); return { focus: S.cam.position.z + lerp(.06, .1, r), aper: 10, maxCoc: 11, bloom: { strength: .4, radius: .6, threshold: 1.05 } }; },
    grade: () => ({ sat: .92 }),
  };
}

// ═════════════ SHOT 4 · the title, cut in paper; pull out of the lamp to a table in a dark room; a new sheet slides in: 2463 ═════════════
export function title(E) {
  const H = E.H;
  const S = stage({ light: [0, .02, -.12], lightR: .22, lightCol: '#ffcf86', key: 1.1, keyCol: '#ffe2c0', amb: .22, ambCol: '#5a3a50', floor: .3, keyPos: [0, .3, .4], keyTarget: [0, -.04, -.08], keyAngle: .9 });
  const { U } = S;
  const CW = .56, CH = .33;
  const back = S.add(sheet({ U, w: CW, h: CH, z: -.145, trans: .9, ppm: 3000, draw: x => { x.fillStyle = PAPER; x.fillRect(-CW / 2, -CH / 2, CW, CH);
    cut(x, () => { const R = mulberry(4); for (let i = 0; i < 60; i++) { x.beginPath(); x.arc((R() - .5) * CW, (R() - .5) * CH, .0012, 0, TAU); x.fill(); } }); } }));
  const border = S.add(sheet({ U, w: CW, h: CH, z: -.125, trans: .6, ppm: 3600, draw: x => { x.fillStyle = PAPER; x.fillRect(-CW / 2, -CH / 2, CW, CH);
    cut(x, () => { x.beginPath(); x.roundRect(-CW / 2 + .03, -CH / 2 + .03, CW - .06, CH - .06, .01); x.fill(); });
    kanokRow(x, -CW / 2 + .03, CW / 2 - .03, CH / 2 - .03, .016, true); kanokRow(x, -CW / 2 + .03, CW / 2 - .03, -CH / 2 + .03, .016); } }));
  const arch = S.add(sheet({ U, w: CW, h: CH, z: -.105, trans: .35, ppm: 3600, draw: x => { x.fillStyle = PAPER; x.fillRect(-CW / 2, -CH / 2, CW, CH);
    cut(x, () => { x.beginPath(); x.moveTo(-.2, -CH / 2); x.lineTo(-.2, .02); x.quadraticCurveTo(-.2, .1, -.12, .115); x.quadraticCurveTo(-.03, .12, 0, .15); x.quadraticCurveTo(.03, .12, .12, .115); x.quadraticCurveTo(.2, .1, .2, .02); x.lineTo(.2, -CH / 2); x.closePath(); x.fill(); });
    x.lineWidth = .003; x.beginPath(); x.moveTo(0, .15); x.quadraticCurveTo(.004, .17, -.006, .18); x.stroke(); } }));
  const front = S.add(sheet({ U, w: CW, h: CH, z: -.055, trans: .05, ppm: 3200, draw: x => { x.fillStyle = PAPER;
    x.fillRect(-CW / 2, -CH / 2, CW, .04);
    for (const sx of [-1, 1]) { x.beginPath(); x.moveTo(sx * CW / 2, CH / 2); x.lineTo(sx * .12, CH / 2); x.quadraticCurveTo(sx * .2, .12, sx * CW / 2, .05); x.closePath(); x.fill(); } } }));
  tint(back, '#f0c890'); tint(border, '#b0704a'); tint(arch, '#6a3424'); tint(front, '#1e0e08');
  const ttl = strip(S, U, { w: .32, h: .056, x: -.16, y: .02, z: -.08, lines: [['รักโศกของรัชกาลที่ 6', .024, -.002]], glow: 1.7 });
  const sub = strip(S, U, { w: .32, h: .022, x: -.16, y: -.024, z: -.08, lines: [['ห้าสตรี หนึ่งบัลลังก์ และความรักที่ไม่อาจกำหนดชะตาได้', .0085, -.0005]], glow: 1.2 });
  const seal = S.add(sheet({ U, w: .022, h: .022, z: -.079, trans: .1, glow: .6, glowCol: '#ff6040', ppm: 12000, glowRes: 1, shadow: false, finish: { rim: .2 },
    draw: x => { x.fillStyle = '#a8231c'; x.fillRect(-.011, -.011, .022, .022); x.strokeStyle = '#f0dcc0'; x.lineWidth = .0008; x.strokeRect(-.0092, -.0092, .0184, .0184); text(x, 'ร.๖', 0, -.0005, .0085, TITLE, { fill: '#f0dcc0' }); },
    glowDraw: g => { g.fillStyle = '#300'; g.fillRect(-.011, -.011, .022, .022); } }));
  seal.position.set(.176, .034, -.079);
  const yr = strip(S, U, { w: .17, h: .05, x: -.085, y: .0, z: -.03, lines: [['พ.ศ. 2463', .026, -.002]], glow: 1.8 });
  // the lamp as an object: wood frame, black lining, a table, warm spill
  const frame = S.add(sheet({ U, w: .66, h: .43, z: .004, trans: 0, ppm: 1800, shadow: false, finish: { rim: .25 }, draw: x => { x.fillStyle = '#3a2416'; x.fillRect(-.33, -.215, .66, .43);
    cut(x, () => x.fillRect(-CW / 2, -CH / 2, CW, CH)); x.strokeStyle = '#5a3a22'; x.lineWidth = .004; x.strokeRect(-.31, -.195, .62, .39); } }));
  const lining = new THREE.MeshStandardMaterial({ color: '#0b0806', roughness: 1 });
  for (const [w, h, px, py, rx, ry] of [[CW, .15, 0, CH / 2, Math.PI / 2, 0], [CW, .15, 0, -CH / 2, -Math.PI / 2, 0], [.15, CH, -CW / 2, 0, 0, Math.PI / 2], [.15, CH, CW / 2, 0, 0, -Math.PI / 2]]) {
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), lining); p.position.set(px, py, -.073); p.rotation.set(rx, ry, 0); p.receiveShadow = true; S.add(p);
  }
  const table = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.4), new THREE.MeshStandardMaterial({ color: '#2a1810', roughness: .85 }));
  table.rotation.x = -Math.PI / 2; table.position.set(0, -.216, .3); table.receiveShadow = true; S.add(table);
  const spill = glowDisc(.45, '#ffb060'); spill.rotation.x = -Math.PI / 2; spill.position.set(0, -.2155, .2); spill.scale.set(1.4, .8, 1); S.add(spill);
  const spill2 = glowDisc(.6, '#ff9840'); spill2.position.set(0, 0, -.16); S.add(spill2);
  return {
    S,
    update(t) {
      ttl.userData.reveal(eio(seg(t, H.end + .2, H.end + 1.5))); sub.userData.reveal(eio(seg(t, H.end + 1.0, H.end + 2.1)));
      const sp = seg(t, H.end + 1.9, H.end + 2.05); seal.visible = sp > 0; seal.scale.setScalar(lerp(1.35, 1, eo(sp)));
      const up = eio(seg(t, H.story + .4, H.story + 1.6));                       // the title leaves upward, out of the box
      for (const m of [ttl, sub]) m.position.y = (m === ttl ? .02 : -.024) + up * .26; seal.position.y = .034 + up * .26;
      const drop = seg(t, H.years - .2, H.years + .9);                          // the new sheet slides in from above and settles
      yr.position.y = lerp(.26, .0, eo(drop)) + (drop > .55 ? .003 * Math.sin((drop - .55) * 18) * (1 - drop) : 0); yr.userData.reveal(drop > 0 ? 1 : 0);
      const out = eio(seg(t, H.story, H.story + 3.4));
      spill.userData.set(.55 * out); spill2.userData.set(.25 * out);
      aim(S.cam, [0, lerp(0, .05, out), lerp(.42, 1.05, out), 0, lerp(0, -.03, out), -.08], t, { hand: .0005 });
    },
    post: () => ({ focus: S.cam.position.z + lerp(.08, .02, clamp((S.cam.position.z - .42) / .6)), aper: 8, maxCoc: 9, bloom: { strength: .4, radius: .6, threshold: 1.05 } }),
    grade: () => ({ vig: .45 }),
  };
}

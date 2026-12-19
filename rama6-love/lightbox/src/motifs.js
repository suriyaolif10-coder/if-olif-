// motifs: cut-paper figures and props in metre space (y up, origin at the floor centre unless noted). Fill = the paper.
// Respect rule: people are silhouettes seen from behind; no faces.
import { TAU, mulberry } from './lib.js';
import { cut, kanok, kanokRow, archPath } from './kit.js';

// a court lady of the 1920s seen from behind: bob haircut, sabai over one shoulder, ankle-length pha-sin. Height ≈ .152
export function womanBack(x, o = {}) {
  x.beginPath();
  x.moveTo(-.0035, .1265); x.quadraticCurveTo(-.012, .1255, -.0175, .121);                 // neck to sloping shoulder
  x.quadraticCurveTo(-.021, .118, -.0205, .11);                                           // shoulder
  x.lineTo(-.0195, .086); x.quadraticCurveTo(-.0185, .078, -.016, .074);                  // arm down the side
  x.lineTo(-.0118, .076);                                                                 // waist
  x.quadraticCurveTo(-.0128, .05, -.0142, .006);                                          // skirt (pha-sin)
  x.lineTo(.0142, .006); x.quadraticCurveTo(.0128, .05, .0118, .076);
  x.lineTo(.016, .074); x.quadraticCurveTo(.0185, .078, .0195, .086); x.lineTo(.0205, .11);
  x.quadraticCurveTo(.021, .118, .0175, .121); x.quadraticCurveTo(.012, .1255, .0035, .1265); x.closePath(); x.fill();
  // sabai tail falling from the left shoulder, flaring past the arm
  x.beginPath(); x.moveTo(-.0175, .12); x.quadraticCurveTo(-.026, .1, -.0235, .072); x.lineTo(-.0185, .068); x.quadraticCurveTo(-.019, .095, -.012, .118); x.closePath(); x.fill();
  for (const sx of [-1, 1]) { x.beginPath(); x.ellipse(sx * .0065, .0035, .0058, .0028, 0, 0, TAU); x.fill(); }   // feet
  x.fillRect(-.0032, .124, .0064, .009);                                                   // neck
  x.beginPath(); x.ellipse(0, .1395, .0088, .0105, 0, 0, TAU); x.fill();                  // head
  x.beginPath(); x.moveTo(-.0108, .1315); x.lineTo(-.0108, .1405); x.quadraticCurveTo(-.0105, .1525, 0, .1535); x.quadraticCurveTo(.0105, .1525, .0108, .1405); x.lineTo(.0108, .1315); x.closePath(); x.fill();   // the bob
  if (o.baby) { x.beginPath(); x.ellipse(.011, .114, .0125, .0075, -.5, 0, TAU); x.fill(); x.beginPath(); x.ellipse(.022, .098, .004, .007, .4, 0, TAU); x.fill(); }   // a bundle on the right shoulder
  cut(x, () => { x.lineWidth = .00045; x.beginPath(); x.moveTo(-.0172, .12); x.quadraticCurveTo(0, .1, .0118, .077); x.stroke();      // sabai edge across the back
    x.beginPath(); x.moveTo(-.0118, .0755); x.lineTo(.0118, .0755); x.stroke(); x.beginPath(); x.moveTo(.003, .074); x.lineTo(.0045, .008); x.stroke(); });   // waistband, skirt pleat
}
// a little girl seen from behind (the princess growing up): bob, short dress. Height ≈ .1 at s = 1
export function girlBack(x) {
  x.beginPath(); x.moveTo(-.003, .074); x.quadraticCurveTo(-.011, .073, -.0125, .068); x.lineTo(-.0135, .05); x.lineTo(-.016, .03); x.lineTo(.016, .03); x.lineTo(.0135, .05); x.lineTo(.0125, .068); x.quadraticCurveTo(.011, .073, .003, .074); x.closePath(); x.fill();
  for (const sx of [-1, 1]) { x.fillRect(sx * .0055 - .0022, .004, .0044, .028); x.beginPath(); x.ellipse(sx * .0055, .004, .004, .0024, 0, 0, TAU); x.fill(); }
  x.fillRect(-.0025, .072, .005, .006);
  x.beginPath(); x.ellipse(0, .087, .0085, .0098, 0, 0, TAU); x.fill();
  x.beginPath(); x.moveTo(-.0102, .08); x.lineTo(-.0102, .088); x.quadraticCurveTo(-.01, .099, 0, .0995); x.quadraticCurveTo(.01, .099, .0102, .088); x.lineTo(.0102, .08); x.closePath(); x.fill();
  x.beginPath(); x.ellipse(.0085, .097, .0035, .0022, .6, 0, TAU); x.fill();               // a ribbon
}
// a hanging Thai lantern, origin at its centre; s ≈ body height. Body is lighter paper (lit by the glow map)
export function lantern(x, s, body = '#d8b880') {
  x.fillRect(-s * .015, s * .55, s * .03, s * 2);                                          // cord
  x.beginPath(); x.moveTo(-s * .32, s * .42); x.quadraticCurveTo(0, s * .5, 0, s * .72); x.quadraticCurveTo(0, s * .5, s * .32, s * .42); x.closePath(); x.fill();   // roof
  x.beginPath(); x.moveTo(-s * .34, s * .42); x.lineTo(s * .34, s * .42); x.lineTo(s * .28, s * .36); x.lineTo(-s * .28, s * .36); x.fill();
  x.beginPath(); x.moveTo(-s * .26, -s * .36); x.lineTo(s * .26, -s * .36); x.lineTo(s * .3, -s * .42); x.lineTo(-s * .3, -s * .42); x.fill();
  x.beginPath(); x.moveTo(-s * .1, -s * .42); x.lineTo(0, -s * .62); x.lineTo(s * .1, -s * .42); x.fill();                    // finial
  x.lineWidth = s * .02; for (let i = -2; i <= 2; i++) { x.beginPath(); x.moveTo(0, -s * .6); x.lineTo(i * s * .035, -s * .95); x.stroke(); }   // tassel
  x.save(); x.fillStyle = body; lanternBody(x, s); x.fill(); x.restore();
  x.lineWidth = s * .025; x.beginPath(); x.moveTo(0, -s * .36); x.lineTo(0, s * .36); x.moveTo(-s * .28, 0); x.lineTo(s * .28, 0); x.stroke();
}
export function lanternBody(x, s) { x.beginPath(); x.moveTo(-s * .28, s * .36); x.quadraticCurveTo(-s * .4, 0, -s * .24, -s * .36); x.lineTo(s * .24, -s * .36); x.quadraticCurveTo(s * .4, 0, s * .28, s * .36); x.closePath(); }
// the royal nine-tiered umbrella on its pole; origin at the pole foot, height s
export function umbrella9(x, s) {
  x.fillRect(-s * .008, 0, s * .016, s * .95);
  for (let i = 0; i < 9; i++) {
    const y = s * (.3 + i * .068), w = s * (.21 - i * .019);
    x.fillRect(-w, y, w * 2, s * .012);
    for (let u = -w; u <= w + 1e-6; u += s * .012) { x.beginPath(); x.arc(u, y, s * .006, Math.PI, 0, true); x.fill(); }     // scalloped fringe
    x.fillRect(-w * .55, y + s * .012, w * 1.1, s * .02);
  }
  x.beginPath(); x.moveTo(-s * .01, s * .91); x.lineTo(0, s * 1.02); x.lineTo(s * .01, s * .91); x.fill();
}
// the busabok throne: stepped plinths, four columns, a stacked spire roof; the seat inside is empty (cut through)
export function throne(x, s) {
  for (let i = 0; i < 3; i++) x.fillRect(-s * (.3 - i * .04), s * i * .05, s * (.6 - i * .08), s * .05);
  const y0 = s * .15, y1 = s * .42;
  x.fillRect(-s * .2, y0, s * .4, y1 - y0);
  cut(x, () => { x.beginPath(); x.moveTo(-s * .16, y0 + s * .02); x.lineTo(-s * .16, y1 - s * .05); x.quadraticCurveTo(-s * .16, y1, 0, y1 - s * .005); x.quadraticCurveTo(s * .16, y1, s * .16, y1 - s * .05); x.lineTo(s * .16, y0 + s * .02); x.closePath(); x.fill(); });
  x.fillRect(-s * .12, y0, s * .24, s * .06);                                                  // the seat
  x.fillRect(-s * .09, y0 + s * .06, s * .18, s * .08);                                        // its back
  let y = y1;
  for (let k = 0; k < 6; k++) { const w = s * (.24 - k * .033); x.beginPath(); x.moveTo(-w, y); x.lineTo(-w * .8, y + s * .07); x.lineTo(w * .8, y + s * .07); x.lineTo(w, y); x.fill(); y += s * .07; }
  x.beginPath(); x.moveTo(-s * .025, y); x.lineTo(0, y + s * .32); x.lineTo(s * .025, y); x.fill();
  for (const sx of [-1, 1]) for (let k = 0; k < 4; k++) { const w = s * (.24 - k * .033); x.beginPath(); x.moveTo(sx * w, y1 + k * s * .07); x.quadraticCurveTo(sx * (w + s * .03), y1 + k * s * .07 + s * .02, sx * (w + s * .02), y1 + k * s * .07 + s * .05); x.lineWidth = s * .01; x.stroke(); }
}
// a writing desk: legs, top, a stack of books, an open book, an oil lamp (its chimney is lighter paper)
export function desk(x, s) {
  x.fillRect(-s * .5, s * .48, s, s * .05); for (const sx of [-1, 1]) x.fillRect(sx * s * .45 - s * .025, 0, s * .05, s * .48);
  x.fillRect(-s * .5, s * .3, s, s * .03);
  for (let i = 0; i < 4; i++) x.fillRect(-s * .42 + i * s * .01, s * .53 + i * s * .05, s * (.22 - i * .02), s * .045);
  x.beginPath(); x.moveTo(-s * .05, s * .53); x.quadraticCurveTo(s * .05, s * .58, s * .15, s * .55); x.quadraticCurveTo(s * .25, s * .58, s * .35, s * .53); x.closePath(); x.fill();
  x.fillRect(s * .3, s * .53, s * .1, s * .03); x.fillRect(s * .34, s * .56, s * .02, s * .06);
  x.save(); x.fillStyle = '#d8b880'; x.beginPath(); x.ellipse(s * .35, s * .68, s * .045, s * .07, 0, 0, TAU); x.fill(); x.restore();
}
export function deskGlow(g, s) { g.fillStyle = '#fff'; g.beginPath(); g.ellipse(s * .35, s * .68, s * .045, s * .07, 0, 0, TAU); g.fill(); }
// a proscenium stage: kranok arch, drawn-back curtains, boards; the opening is cut through
export function proscenium(x, w, h) {
  x.fillRect(-w / 2, -h / 2, w, h);
  cut(x, () => { x.beginPath(); x.moveTo(-w * .36, -h * .3); x.lineTo(-w * .36, h * .2); x.quadraticCurveTo(-w * .36, h * .3, -w * .2, h * .32); x.quadraticCurveTo(-w * .05, h * .34, 0, h * .4); x.quadraticCurveTo(w * .05, h * .34, w * .2, h * .32); x.quadraticCurveTo(w * .36, h * .3, w * .36, h * .2); x.lineTo(w * .36, -h * .3); x.closePath(); x.fill(); });
  kanokRow(x, -w * .4, w * .4, h * .4, h * .05);
}
export function curtains(x, w, h, open) {   // two swagged curtain halves; open 0..1
  for (const sx of [-1, 1]) { const e = sx * w * (.02 + .3 * open); x.beginPath(); x.moveTo(sx * w * .4, h * .35); x.lineTo(e, h * .35); x.quadraticCurveTo(e + sx * w * .02 * open, 0, e + sx * w * .08 * open, -h * .3); x.lineTo(sx * w * .4, -h * .3); x.closePath(); x.fill(); }
}
// a small villa (Laksami Vilas): two storeys, gable, verandah; windows are lighter paper
export function villa(x, s, win = '#d0b080') {
  x.fillRect(-s * .5, 0, s, s * .55); x.beginPath(); x.moveTo(-s * .56, s * .55); x.lineTo(0, s * .82); x.lineTo(s * .56, s * .55); x.fill();
  x.fillRect(-s * .62, s * .26, s * 1.24, s * .03); x.beginPath(); x.moveTo(-s * .2, s * .82); x.lineTo(-s * .2, s * .92); x.lineTo(-s * .12, s * .92); x.lineTo(-s * .12, s * .78); x.fill();
  x.save(); x.fillStyle = win; for (const [cx, cy] of [[-.3, .08], [-.1, .08], [.1, .08], [.3, .08], [-.3, .36], [-.1, .36], [.1, .36], [.3, .36]]) { archPath(x, cx * s, cy * s, s * .09, s * .14); x.fill(); } x.restore();
}
export function villaGlow(g, s, hot = [1, 1, 1, 1, 1, 1, 1, 1]) { [[-.3, .08], [-.1, .08], [.1, .08], [.3, .08], [-.3, .36], [-.1, .36], [.1, .36], [.3, .36]].forEach(([cx, cy], i) => { g.fillStyle = `rgba(255,255,255,${hot[i]})`; archPath(g, cx * s, cy * s, s * .09, s * .14); g.fill(); }); }
// a garland (phuang malai), origin at the hook; length s
export function garland(x, s) {
  x.lineWidth = s * .01; x.beginPath(); x.moveTo(0, 0); x.lineTo(0, -s * .12); x.stroke();
  x.beginPath(); x.ellipse(0, -s * .2, s * .1, s * .08, 0, 0, TAU); x.fill();
  cut(x, () => { x.beginPath(); x.ellipse(0, -s * .2, s * .055, s * .04, 0, 0, TAU); x.fill(); });
  for (let i = 0; i < 9; i++) { x.beginPath(); x.arc(0, -s * (.3 + i * .06), s * .028, 0, TAU); x.fill(); }
  x.beginPath(); x.moveTo(-s * .05, -s * .84); x.lineTo(0, -s * .9); x.lineTo(s * .05, -s * .84); x.lineTo(0, -s); x.closePath(); x.fill();
}
export function petal(x, s) { x.beginPath(); x.ellipse(0, 0, s * .5, s * .28, 0, 0, TAU); x.fill(); }
// the queen's pointed crown (chada), origin at its base, height s
export function crown(x, s) {
  x.beginPath(); x.moveTo(-s * .24, 0); x.lineTo(s * .24, 0); x.lineTo(s * .22, s * .12); x.lineTo(-s * .22, s * .12); x.fill();
  let y = s * .12; for (let k = 0; k < 5; k++) { const w = s * (.2 - k * .03); x.beginPath(); x.moveTo(-w, y); x.lineTo(-w * .85, y + s * .1); x.lineTo(w * .85, y + s * .1); x.lineTo(w, y); x.fill(); y += s * .1; }
  x.beginPath(); x.moveTo(-s * .05, y); x.lineTo(0, y + s * .32); x.lineTo(s * .05, y); x.fill();
  for (const sx of [-1, 1]) { x.beginPath(); x.moveTo(sx * s * .22, s * .04); x.quadraticCurveTo(sx * s * .36, s * .1, sx * s * .3, s * .3); x.quadraticCurveTo(sx * s * .26, s * .14, sx * s * .2, s * .12); x.fill(); }
  cut(x, () => { const R = mulberry(3); for (let k = 0; k < 14; k++) { x.beginPath(); x.arc((R() - .5) * s * .3, s * (.05 + R() * .55), s * .012, 0, TAU); x.fill(); } });
}
// a pedestal tray with a conch shell (the wedding water blessing), origin at the foot, size s
export function trayConch(x, s) {
  x.fillRect(-s * .1, 0, s * .2, s * .04); x.beginPath(); x.moveTo(-s * .06, s * .04); x.lineTo(-s * .03, s * .2); x.lineTo(s * .03, s * .2); x.lineTo(s * .06, s * .04); x.fill();
  x.beginPath(); x.ellipse(0, s * .22, s * .4, s * .04, 0, 0, TAU); x.fill();
  x.beginPath(); x.moveTo(-s * .22, s * .24); x.quadraticCurveTo(-s * .15, s * .46, s * .12, s * .4); x.quadraticCurveTo(s * .3, s * .34, s * .26, s * .25); x.quadraticCurveTo(s * .3, s * .3, s * .34, s * .32); x.lineTo(s * .3, s * .24); x.closePath(); x.fill();
  cut(x, () => { x.lineWidth = s * .012; for (let i = 0; i < 3; i++) { x.beginPath(); x.arc(-s * .02, s * .33, s * (.04 + i * .04), Math.PI * .9, Math.PI * 1.9); x.stroke(); } });
}
// an oval portrait frame on a ribbon; the portrait itself is a plain dark oval (no face)
export function portrait(x, s) {
  x.lineWidth = s * .02; x.beginPath(); x.moveTo(0, s * .62); x.lineTo(-s * .12, s * .5); x.moveTo(0, s * .62); x.lineTo(s * .12, s * .5); x.stroke();
  x.beginPath(); x.ellipse(0, 0, s * .3, s * .4, 0, 0, TAU); x.fill();
  for (let i = 0; i < 24; i++) { const a = i / 24 * TAU; x.beginPath(); x.arc(Math.cos(a) * s * .3, Math.sin(a) * s * .4, s * .025, 0, TAU); x.fill(); }
}
// lotus pond strip: leaves and a few closed buds; along x0..x1 at water level y
export function lotus(x, x0, x1, y, s, seed = 2) {
  const R = mulberry(seed);
  for (let u = x0; u < x1; u += s * (.6 + R() * .8)) {
    if (R() < .6) { x.beginPath(); x.ellipse(u, y + s * .05, s * .4, s * .09, 0, 0, TAU); x.fill(); }
    else { const h = s * (.6 + R() * .8); x.fillRect(u - s * .02, y, s * .04, h); x.beginPath(); x.moveTo(u, y + h + s * .32); x.quadraticCurveTo(u - s * .16, y + h + s * .1, u, y + h); x.quadraticCurveTo(u + s * .16, y + h + s * .1, u, y + h + s * .32); x.fill(); }
  }
}
// a thread (sai sin) between two points, sagging; draw from a to b
export function thread(x, a, b, sag = .01, lw = .0012) { x.lineWidth = lw; x.lineCap = 'round'; x.beginPath(); x.moveTo(a[0], a[1]); x.quadraticCurveTo((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - sag, b[0], b[1]); x.stroke(); }

// builders: one declarative shot → { S, update(t), post(t), grade(t) }.
// cfg: { light, light2, sky, moon, layers[], strips[], glows[], cam: [[t,[px,py,pz,tx,ty,tz]],...], cool(t), lampOn, focus, update(t,R,S,U), grade(t), bloom }
import * as THREE from 'three';
import { sheet, skyPanel, moon, setMoon } from './paper.js';
import { stage, aim } from './stage.js';
import { lerp, clamp, ss, seg, eio, track } from './lib.js';
import { PAPER, tint, tintMix, CA, CB, strip, glowDisc } from './kit.js';

export function set(E, c) {
  const S = stage(c.light);
  const { U } = S, R = { U, S };
  if (c.sky) R.sky = S.add(skyPanel({ w: c.sky.w ?? 1.3, h: c.sky.h ?? .7, z: c.sky.z ?? -.155, stops: c.sky.stops, stars: c.sky.stars ?? 0, starMinY: -.06 }));
  if (c.moon) R.moon = S.add(moon({ halo: 6, haloGain: .4, gain: 2.3, ...c.moon }));
  const layers = [];
  for (const L of c.layers) {
    const m = S.add(sheet({ U, w: L.w ?? .9, h: L.h ?? .55, z: L.z, trans: L.trans ?? .5, ppm: L.ppm ?? 3400, glow: L.glow ?? 0, glowCol: L.glowCol || '#ffbe68', glowRes: L.glowRes ?? 1,
      ax: L.ax, ay: L.ay, shadow: L.shadow, recv: L.recv, finish: L.finish,
      draw: x => { x.fillStyle = PAPER; x.strokeStyle = PAPER; L.draw(x); },
      glowDraw: L.glowDraw ? g => { g.fillStyle = '#000'; g.fillRect(-5, -5, 10, 10); g.fillStyle = '#fff'; g.strokeStyle = '#fff'; L.glowDraw(g); } : undefined }));
    if (L.pos) m.position.set(...L.pos);
    if (L.scale) m.scale.setScalar(L.scale);
    if (L.tint) tint(m, L.tint);
    m.userData.trans0 = L.trans ?? .5; m.userData.L = L; layers.push(m);
    if (L.name) R[L.name] = m;
  }
  for (const st of c.strips || []) R[st.name] = strip(S, U, st);
  for (const gd of c.glows || []) { const g = S.add(glowDisc(gd.r, gd.col)); g.position.set(...gd.pos); g.userData.set(gd.k ?? 0); R[gd.name] = g; }
  const cam = track(c.cam.length > 1 ? c.cam : [c.cam[0], [c.cam[0][0] + 1, c.cam[0][1]]]);
  const camEase = c.camEase !== false;
  const k0 = c.cam[0][0], k1 = c.cam[c.cam.length - 1][0];
  const L1 = c.light || {}, L2 = c.light2;
  return {
    S, R,
    update(t) {
      for (const st of c.strips || []) { if (st.at == null) continue; const o = st.out != null ? 1 - eio(seg(t, st.out, st.out + .6)) : 1; R[st.name].userData.reveal(eio(seg(t, st.at, st.at + (st.dur ?? 1))) * o); }
      if (c.lampOn != null) layers.forEach((m, i) => { m.material.userData.u.uTrans.value = m.userData.trans0 * ss(seg(t, c.lampOn + i * .3, c.lampOn + i * .3 + .5)); });
      if (c.cool) {
        layers.forEach((m, i) => { const L = m.userData.L; if (L.tint && L.tint2) tintMix(m, L.tint, L.tint2, c.cool(t - i * .12)); });
        if (L2) { const u = clamp(c.cool(t));
          if (L2.lightCol) { CA.set(L1.lightCol || '#ffe0a8'); CB.set(L2.lightCol); U.uLightCol.value.copy(CA.lerp(CB, u)); }
          if (L2.light) U.uLight.value.set(...[0, 1, 2].map(k => lerp((L1.light || [0, .05, -.12])[k], L2.light[k], u)));
          if (L2.keyCol) { S.key.color.set(L1.keyCol || '#ffeedd').lerp(new THREE.Color(L2.keyCol), u); }
          if (L2.key != null) S.key.intensity = lerp(L1.key ?? 2.2, L2.key, u);
          if (L2.ambCol) S.amb.color.set(L1.ambCol || '#9fb0d8').lerp(new THREE.Color(L2.ambCol), u);
          if (L2.lightR != null) U.uLightR.value = lerp(L1.lightR ?? .14, L2.lightR, u);
        }
      }
      if (c.update) c.update(t, R, S, U);
      const tt = camEase ? lerp(k0, k1, eio(seg(t, k0, k1))) : t;
      aim(S.cam, cam(tt), t, { hand: c.hand ?? .0006 });
    },
    post: t => ({ focus: S.cam.position.z - (typeof c.focus === 'function' ? c.focus(t) : (c.focus ?? -.09)), aper: c.aper ?? 8, maxCoc: c.maxCoc ?? 9, bloom: { strength: .38, radius: .55, threshold: 1.08, ...(c.bloom || {}) } }),
    grade: t => (c.grade ? c.grade(t) : {}),
  };
}

// ui.js — sticker labels (cream card, thick dark border, pop-in) and outlined subtitles, drawn on top of the picture.
import { back, seg, ss, clamp } from './lib.js';

export const FONT = 'KanitS';
function rr(x, x0, y0, w, h, r) { x.beginPath(); x.moveTo(x0 + r, y0); x.arcTo(x0 + w, y0, x0 + w, y0 + h, r); x.arcTo(x0 + w, y0 + h, x0, y0 + h, r); x.arcTo(x0, y0 + h, x0, y0, r); x.arcTo(x0, y0, x0 + w, y0, r); x.closePath(); }

// st: { text | lines:[...], at, out, x, y, size, rot, anchor:'c'|'l'|'r', big, dark }
export function sticker(x, st, t) {
  if (t < st.at) return;
  const pop = back(seg(t, st.at, st.at + .32), 2.2), a = Math.min(clamp((t - st.at) / .12), st.out != null ? 1 - ss(seg(t, st.out, st.out + .3)) : 1);
  if (a <= 0) return;
  const size = st.size ?? (st.big ? 56 : 38), lines = st.lines || [st.text], lh = size * 1.32;
  x.save(); x.font = `${size}px ${FONT}`;
  const tw = Math.max(...lines.map(l => x.measureText(l).width)), padX = size * .7, padY = size * .34;
  const w = tw + padX * 2, h = lh * lines.length + padY * 2 - size * .2;
  const ax = st.anchor === 'l' ? w / 2 : st.anchor === 'r' ? -w / 2 : 0;
  x.translate(st.x + ax, st.y); x.rotate(st.rot ?? 0); x.scale(.55 + .45 * pop, .55 + .45 * pop); x.globalAlpha = a;
  const R = Math.min(18, h * .3);
  x.fillStyle = 'rgba(20,15,10,.38)'; rr(x, -w / 2 + 5, -h / 2 + 7, w, h, R); x.fill();
  x.fillStyle = st.dark ? '#2c2824' : '#efebe0'; rr(x, -w / 2, -h / 2, w, h, R); x.fill();
  x.lineWidth = st.big ? 6 : 4.5; x.strokeStyle = st.dark ? '#e9e3d4' : '#35312b'; x.stroke();
  x.lineWidth = 1.5; x.strokeStyle = st.dark ? 'rgba(255,255,255,.18)' : 'rgba(0,0,0,.12)'; rr(x, -w / 2 + 6, -h / 2 + 6, w - 12, h - 12, Math.max(4, R - 5)); x.stroke();
  x.fillStyle = st.dark ? '#f1ece0' : '#2a2621'; x.textAlign = 'center'; x.textBaseline = 'middle';
  lines.forEach((l, i) => x.fillText(l, 0, (i - (lines.length - 1) / 2) * lh + size * .06));
  x.restore();
}
// subtitles: white Kanit with a dark outline, bottom centre
export function subtitle(x, text, a) {
  if (!text || a <= 0) return;
  x.save(); x.globalAlpha = a; x.font = `44px ${FONT}`; x.textAlign = 'center'; x.textBaseline = 'alphabetic';
  x.lineJoin = 'round'; x.lineWidth = 9; x.strokeStyle = 'rgba(22,18,14,.92)'; x.strokeText(text, 960, 1022);
  x.fillStyle = '#fbf8f0'; x.fillText(text, 960, 1022); x.restore();
}

// THE FILM — S01 "หนึ่งดวงใจ สองวันสุดท้าย". Cinematic 2D vector, Siam 1925: night palace, a cradle in
// candlelight, a candle that goes out, the King as a silhouette at the window (no faces are drawn),
// the title, then calendar pages flipping back to 2463. Every frame is a pure function of t.
(function () {
  const U = globalThis.U, G = globalThis.G, S = globalThis.SCORE, Studio = globalThis.Studio;
  const { ev } = S;
  const { clamp, lerp, ease } = U;
  const W = G.W, H = G.H;
  const K = Math.min(W / 1920, H / 1080);           // design units: a 1920x1080 stage
  const VERT = H > W;
  const THAI = '"Kanit", sans-serif', SERIF = '"Sarabun", serif';
  const GOLD = '#E8C47A', GOLD_D = '#9C7A3C', INK = '#120E1A';
  const ss = (a, b, t) => { const x = clamp((t - a) / (b - a)); return x * x * (3 - 2 * x); };
  const hash = (i, s) => U.hash(i, s);

  // ---------- light & atmosphere ----------
  function glow(ctx, x, y, r, col, a) {
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, col.replace('A', a)); g.addColorStop(1, col.replace('A', 0));
    ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2);
  }
  function dust(ctx, t, x0, y0, w, h, warm, a) {
    for (let i = 0; i < 70; i++) {
      const px = x0 + hash(i, 1) * w + Math.sin(t * 0.3 + i) * 20 * K;
      const py = y0 + ((hash(i, 2) * h - t * (8 + hash(i, 3) * 12) * K) % h + h) % h;
      const r = (1 + hash(i, 4) * 2.2) * K;
      ctx.fillStyle = warm ? `rgba(255,220,150,${a * (0.25 + 0.5 * hash(i, 5))})` : `rgba(190,210,255,${a * (0.2 + 0.4 * hash(i, 5))})`;
      ctx.beginPath(); ctx.arc(px, py, r, 0, Math.PI * 2); ctx.fill();
    }
  }
  function rays(ctx, x, y, len, a, col) {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 7; i++) {
      const ang = -0.35 + i * 0.12;
      const g = ctx.createLinearGradient(x, y, x + Math.cos(ang + 1.2) * len, y + Math.sin(ang + 1.2) * len);
      g.addColorStop(0, col.replace('A', a * 0.18)); g.addColorStop(1, col.replace('A', 0));
      ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x, y);
      ctx.lineTo(x + Math.cos(ang + 1.15) * len, y + Math.sin(ang + 1.15) * len);
      ctx.lineTo(x + Math.cos(ang + 1.23) * len, y + Math.sin(ang + 1.23) * len); ctx.fill();
    }
    ctx.restore();
  }

  // ---------- set pieces (drawn on the 1920x1080 stage) ----------
  function room(ctx, warmth) {  // panelled teak room of the palace; warmth 1 = candlelit, 0 = cold dawn
    const g = ctx.createLinearGradient(0, 0, 0, 1080);
    g.addColorStop(0, `rgb(${lerp(18, 40, warmth)},${lerp(22, 26, warmth)},${lerp(40, 30, warmth)})`);
    g.addColorStop(1, `rgb(${lerp(10, 22, warmth)},${lerp(12, 14, warmth)},${lerp(24, 16, warmth)})`);
    ctx.fillStyle = g; ctx.fillRect(0, 0, 1920, 1080);
    ctx.strokeStyle = `rgba(${lerp(120, 200, warmth)},${lerp(130, 150, warmth)},${lerp(170, 100, warmth)},0.12)`; ctx.lineWidth = 3;
    for (let x = 60; x < 1920; x += 180) { ctx.strokeRect(x, 120, 140, 560); ctx.strokeRect(x + 14, 134, 112, 532); }
    ctx.fillStyle = `rgba(${lerp(30, 60, warmth)},${lerp(26, 38, warmth)},${lerp(34, 26, warmth)},1)`; ctx.fillRect(0, 760, 1920, 320);
    for (let x = -40; x < 1960; x += 120) { ctx.fillStyle = 'rgba(0,0,0,0.12)'; ctx.fillRect(x, 760, 4, 320); }
  }
  function archWindow(ctx, x, y, w, h, light, cold) {  // gothic-arched palace window
    ctx.save();
    ctx.beginPath(); ctx.moveTo(x, y + h); ctx.lineTo(x, y + w * 0.5); ctx.quadraticCurveTo(x, y, x + w / 2, y - w * 0.15); ctx.quadraticCurveTo(x + w, y, x + w, y + w * 0.5); ctx.lineTo(x + w, y + h); ctx.closePath();
    const g = ctx.createLinearGradient(0, y, 0, y + h);
    if (cold) { g.addColorStop(0, `rgba(120,150,200,${light})`); g.addColorStop(1, `rgba(60,80,130,${light})`); }
    else { g.addColorStop(0, `rgba(40,60,120,${0.9})`); g.addColorStop(1, `rgba(20,30,70,0.9)`); }
    ctx.fillStyle = g; ctx.fill();
    ctx.strokeStyle = GOLD_D; ctx.lineWidth = 10; ctx.stroke();
    ctx.clip();
    if (!cold) { ctx.fillStyle = 'rgba(255,250,230,0.9)'; ctx.beginPath(); ctx.arc(x + w * 0.7, y + h * 0.28, w * 0.09, 0, Math.PI * 2); ctx.fill(); glow(ctx, x + w * 0.7, y + h * 0.28, w * 0.5, 'rgba(200,220,255,A)', 0.35); }
    ctx.strokeStyle = 'rgba(20,16,10,0.85)'; ctx.lineWidth = 8;
    ctx.beginPath(); ctx.moveTo(x + w / 2, y - w * 0.15); ctx.lineTo(x + w / 2, y + h); ctx.moveTo(x, y + h * 0.45); ctx.lineTo(x + w, y + h * 0.45); ctx.stroke();
    ctx.restore();
  }
  function cradle(ctx, x, y, s, t, lit) {  // ornate royal cradle, ivory and gold, with a canopy and a sleeping bundle
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const rock = Math.sin(t * 1.1) * 0.025 * lit;
    ctx.rotate(rock);
    ctx.strokeStyle = GOLD; ctx.lineWidth = 9; ctx.beginPath(); ctx.arc(0, -40, 330, Math.PI * 0.3, Math.PI * 0.7); ctx.stroke(); // rocker
    for (const sx of [-170, 170]) { ctx.fillStyle = GOLD_D; ctx.fillRect(sx - 10, 120, 20, 110); }
    // basket
    const bg = ctx.createLinearGradient(0, 0, 0, 160); bg.addColorStop(0, '#F4EBD8'); bg.addColorStop(1, '#CDB894');
    ctx.fillStyle = bg; ctx.beginPath(); ctx.moveTo(-230, 0); ctx.quadraticCurveTo(-240, 150, -150, 150); ctx.lineTo(150, 150); ctx.quadraticCurveTo(240, 150, 230, 0); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = GOLD; ctx.lineWidth = 6; ctx.stroke();
    for (let i = -4; i <= 4; i++) { ctx.strokeStyle = 'rgba(156,122,60,0.5)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(i * 48, 8); ctx.lineTo(i * 44, 145); ctx.stroke(); }
    // blanket + sleeping bundle (no face, just a soft shape)
    ctx.fillStyle = '#FFF7E6'; ctx.beginPath(); ctx.ellipse(-30, -6, 150, 40, -0.05, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#F2DCC0'; ctx.beginPath(); ctx.ellipse(-150, -22, 42, 36, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#E8C9D2'; ctx.beginPath(); ctx.moveTo(-120, -30); ctx.quadraticCurveTo(0, -70, 150, -20); ctx.quadraticCurveTo(40, 30, -120, 10); ctx.closePath(); ctx.fill();
    // canopy
    ctx.strokeStyle = GOLD; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-230, 0); ctx.quadraticCurveTo(-260, -300, -60, -360); ctx.stroke();
    ctx.fillStyle = GOLD; ctx.beginPath(); ctx.arc(-60, -362, 16, 0, Math.PI * 2); ctx.fill();
    const cg = ctx.createLinearGradient(-60, -360, 160, 40); cg.addColorStop(0, 'rgba(255,248,235,0.55)'); cg.addColorStop(1, 'rgba(255,248,235,0.08)');
    ctx.fillStyle = cg; ctx.beginPath(); ctx.moveTo(-60, -360);
    for (let k = 0; k <= 12; k++) { const u = k / 12; ctx.lineTo(-60 + u * 300 + Math.sin(t * 0.8 + u * 6) * 8, -360 + u * 380); }
    ctx.lineTo(-240, 10); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  function candle(ctx, x, y, s, t, out, warmA) {  // tall candle; out 0..1 = flame dying, then smoke
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    ctx.fillStyle = '#7A5A2A'; ctx.beginPath(); ctx.ellipse(0, 0, 70, 16, 0, 0, Math.PI * 2); ctx.fill();
    const cg = ctx.createLinearGradient(-30, 0, 30, 0); cg.addColorStop(0, '#E9DFC9'); cg.addColorStop(0.5, '#FFF8EA'); cg.addColorStop(1, '#D8CCB2');
    ctx.fillStyle = cg; ctx.fillRect(-30, -300, 60, 300);
    ctx.fillStyle = '#2A2018'; ctx.fillRect(-2, -318, 4, 20);
    const f = 1 - ease.inCubic(clamp(out));
    if (f > 0.01) {
      glow(ctx, 0, -350, 380 * f, 'rgba(255,190,90,A)', 0.55 * f * warmA);
      const fl = 1 + 0.08 * Math.sin(t * 13) + 0.05 * Math.sin(t * 7.3);
      ctx.save(); ctx.translate(0, -318); ctx.scale(f * (1 + 0.04 * Math.sin(t * 9)), f * fl);
      ctx.beginPath(); ctx.moveTo(0, -95); ctx.quadraticCurveTo(34, -25, 0, 0); ctx.quadraticCurveTo(-34, -25, 0, -95); ctx.fillStyle = '#FFC04A'; ctx.fill();
      ctx.beginPath(); ctx.moveTo(0, -55); ctx.quadraticCurveTo(15, -15, 0, 0); ctx.quadraticCurveTo(-15, -15, 0, -55); ctx.fillStyle = '#FFF6D6'; ctx.fill();
      ctx.restore();
    }
    if (out > 0.15) {  // smoke curling up after the flame dies
      const age = (out - 0.15) * 4;
      for (let k = 0; k < 3; k++) {
        ctx.strokeStyle = `rgba(200,200,210,${0.35 * Math.max(0, 1 - age / 3.2) * (1 - k * 0.25)})`; ctx.lineWidth = 5 - k;
        ctx.beginPath();
        for (let j = 0; j <= 30; j++) { const u = j / 30; const yy = -320 - u * 420 * Math.min(1, age); const xx = Math.sin(u * 7 + t * 1.5 + k) * 30 * u + k * 8; j ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy); }
        ctx.stroke();
      }
    }
    ctx.restore();
  }
  function kingSilhouette(ctx, x, y, s, t) {  // seen from behind at the window: high-collared uniform, hands clasped behind
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const b = Math.sin(t * 1.2) * 1.5;  // slow breathing
    const P = [[-150, -470], [-162, -430], [-156, -300], [-146, -190], [-118, -150], [-110, 0], [-82, 0], [-80, 255], [-100, 272], [-20, 272], [-18, 34],
      [18, 34], [20, 272], [100, 272], [80, 255], [82, 0], [110, 0], [118, -150], [146, -190], [156, -300], [162, -430], [150, -470], [92, -496], [32, -508], [24, -532],
      [-24, -532], [-32, -508], [-92, -496]];
    const body = () => {
      ctx.beginPath(); ctx.moveTo(P[0][0], P[0][1] + b);
      P.forEach(([px, py], k) => { if (k) ctx.lineTo(px, py + (py < -400 ? b : 0)); });
      ctx.closePath();
      ctx.moveTo(46, -590); ctx.ellipse(0, -590, 46, 58, 0, 0, Math.PI * 2);   // head (back)
    };
    body(); ctx.fillStyle = '#06050A'; ctx.fill();
    ctx.save(); body(); ctx.clip();                                             // rim light from the window, along the edges
    ctx.strokeStyle = 'rgba(200,215,255,0.35)'; ctx.lineWidth = 10; body(); ctx.stroke(); ctx.restore();
    ctx.fillStyle = 'rgba(232,196,122,0.5)';                                    // gold epaulettes and collar edge catch the light
    ctx.beginPath(); ctx.ellipse(-128, -476 + b, 30, 8, -0.2, 0, Math.PI * 2); ctx.ellipse(128, -476 + b, 30, 8, 0.2, 0, Math.PI * 2); ctx.fill();
    ctx.fillRect(-30, -508, 60, 5);
    ctx.strokeStyle = 'rgba(232,196,122,0.18)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(0, -500); ctx.lineTo(0, -10); ctx.stroke(); // back seam
    ctx.restore();
  }

  // ---------- text ----------
  function letters(ctx, str, x, y, size, t, t0, dur, { color = GOLD, font = THAI, weight = 600, align = 'center', alpha = 1 } = {}) {
    const chars = [...new Intl.Segmenter('th', { granularity: 'grapheme' }).segment(str)].map((s) => s.segment);
    ctx.save(); ctx.font = `${weight} ${size}px ${font}`; ctx.textBaseline = 'alphabetic';
    const full = ctx.measureText(str).width;
    let cx = align === 'center' ? x - full / 2 : x;
    chars.forEach((c, i) => {
      const a = clamp((t - t0 - i * (dur / chars.length)) / 0.35) * alpha;
      const w = ctx.measureText(c).width;
      if (a > 0) {
        ctx.globalAlpha = a; ctx.shadowColor = 'rgba(232,196,122,0.6)'; ctx.shadowBlur = 18 * a;
        ctx.fillStyle = color; ctx.fillText(c, cx, y + 14 * (1 - a));
      }
      cx += w;
    });
    ctx.restore();
  }
  function line(ctx, str, x, y, size, a, { color = '#F3E9D6', font = SERIF, weight = 500 } = {}) {
    if (a <= 0) return;
    ctx.save(); ctx.globalAlpha = a; ctx.font = `${weight} ${size}px ${font}`; ctx.textAlign = 'center'; ctx.fillStyle = color;
    ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 12; ctx.fillText(str, x, y); ctx.restore();
  }

  // ---------- shots ----------
  function stage(ctx, fn) {  // draw a 1920x1080 composition fitted to the frame (cover)
    const sc = Math.max(W / 1920, H / 1080);
    ctx.save(); ctx.translate((W - 1920 * sc) / 2, (H - 1080 * sc) / 2); ctx.scale(sc, sc); fn(); ctx.restore();
  }
  function shotNight(ctx, t) {  // the palace at night; the date writes itself in gold
    stage(ctx, () => {
      const g = ctx.createLinearGradient(0, 0, 0, 1080); g.addColorStop(0, '#0B1030'); g.addColorStop(0.6, '#1C1838'); g.addColorStop(1, '#09080F');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 1920, 1080);
      for (let i = 0; i < 120; i++) { const a = 0.3 + 0.5 * Math.abs(Math.sin(t * 0.7 + i)); ctx.fillStyle = `rgba(255,255,240,${a * 0.6})`; ctx.fillRect(hash(i, 7) * 1920, hash(i, 8) * 560, 2, 2); }
      const push = 1 + 0.04 * ss(0, ev.birth, t);
      ctx.save(); ctx.translate(960, 760); ctx.scale(push, push); ctx.translate(-960, -760);
      // palace silhouette with lit windows (Phaya Thai style: gables, a tower)
      ctx.fillStyle = '#05050A';
      ctx.beginPath(); ctx.moveTo(260, 820); ctx.lineTo(260, 560); ctx.lineTo(420, 470); ctx.lineTo(580, 560); ctx.lineTo(580, 520); ctx.lineTo(860, 520); ctx.lineTo(860, 380); ctx.lineTo(960, 250); ctx.lineTo(1060, 380); ctx.lineTo(1060, 520); ctx.lineTo(1340, 520); ctx.lineTo(1340, 560); ctx.lineTo(1500, 470); ctx.lineTo(1660, 560); ctx.lineTo(1660, 820); ctx.closePath(); ctx.fill();
      for (let i = 0; i < 14; i++) { const wx = 320 + i * 95, lit = i === 7 ? 1 : 0.25 + 0.5 * hash(i, 9); ctx.fillStyle = `rgba(255,200,110,${lit * 0.85})`; ctx.fillRect(wx, 620, 30, 54); if (i === 7) glow(ctx, wx + 15, 647, 160, 'rgba(255,190,100,A)', 0.5 * (0.8 + 0.2 * Math.sin(t * 3))); }
      ctx.restore();
      ctx.fillStyle = '#030306'; ctx.fillRect(0, 820, 1920, 260);
    });
    const a = 1 - ss(ev.birth - 0.6, ev.birth, t);
    letters(ctx, '24 พฤศจิกายน 2468', W / 2, H * (VERT ? 0.3 : 0.24), 96 * K * (VERT ? 1.4 : 1), t, ev.date, 1.6, { alpha: a });
  }
  function shotCradle(ctx, t) {  // the princess is born: warm candlelit cradle, slow push-in
    const u = clamp((t - ev.birth) / (ev.two - ev.birth));
    stage(ctx, () => {
      const z = 1 + 0.1 * ease.inOutQuad(u);
      ctx.save(); ctx.translate(960, 620); ctx.scale(z, z); ctx.translate(-960, -620);
      room(ctx, 1);
      archWindow(ctx, 1380, 240, 300, 460, 0.9, false);
      candle(ctx, 520, 800, 0.9, t, 0, 1);
      glow(ctx, 960, 640, 700, 'rgba(255,190,110,A)', 0.22);
      rays(ctx, 520, 470, 1100, 1, 'rgba(255,210,140,A)');
      cradle(ctx, 1000, 640, 1.05, t, 1);
      dust(ctx, t, 300, 200, 1400, 700, true, 1);
      ctx.restore();
    });
    line(ctx, 'พระราชธิดาพระองค์เดียว ประสูติ', W / 2, H * (VERT ? 0.82 : 0.88), 44 * K * (VERT ? 1.5 : 1), ss(ev.birth + 1.2, ev.birth + 2.2, t) * (1 - ss(ev.two - 0.5, ev.two, t)));
  }
  function shotCandle(ctx, t) {  // "two days later": the room cools, the candle goes out
    const u = clamp((t - ev.two) / (ev.king - ev.two));
    const warm = 1 - ss(0.1, 0.8, u);
    stage(ctx, () => {
      room(ctx, warm);
      archWindow(ctx, 1380, 240, 300, 460, 0.5 + 0.4 * (1 - warm), true);
      cradle(ctx, 1200, 700, 0.7, t, warm);
      candle(ctx, 700, 860, 1.25, t, ss(0.35, 0.65, u), 1);
      dust(ctx, t, 200, 200, 1500, 700, warm > 0.5, 0.6);
    });
    const cold = 1 - warm;
    ctx.fillStyle = `rgba(20,40,90,${0.18 * cold})`; ctx.fillRect(0, 0, W, H);
    letters(ctx, 'สองวันต่อมา', W / 2, H * (VERT ? 0.26 : 0.2), 88 * K * (VERT ? 1.4 : 1), t, ev.two + 0.2, 0.9, { color: '#DDE6FF', alpha: 1 - ss(ev.king - 0.6, ev.king, t) });
    line(ctx, '26 พฤศจิกายน 2468', W / 2, H * (VERT ? 0.32 : 0.29), 40 * K * (VERT ? 1.4 : 1), ss(ev.two + 1.6, ev.two + 2.4, t) * (1 - ss(ev.king - 0.6, ev.king, t)), { color: '#B9C6E8' });
  }
  function shotKing(ctx, t) {  // the King who waited all his life: silhouette at the window, the cradle far away
    const u = clamp((t - ev.king) / (ev.end - ev.king));
    stage(ctx, () => {
      room(ctx, 0.15);
      archWindow(ctx, 760, 160, 420, 640, 0.95, true);
      rays(ctx, 970, 200, 1200, 0.9, 'rgba(190,210,255,A)');
      const px = lerp(0, -40, ease.inOutQuad(u));   // slow parallax
      ctx.save(); ctx.translate(px, 0); kingSilhouette(ctx, 970, 820, 0.86, t); ctx.restore();
      ctx.save(); ctx.translate(-px * 1.8, 0); cradle(ctx, 1640, 820, 0.45, t, 0.2); ctx.restore();
      dust(ctx, t, 600, 150, 800, 700, false, 0.8);
    });
    const a = ss(ev.king + 2.0, ev.king + 3.0, t) * (1 - ss(ev.end - 0.5, ev.end, t));
    line(ctx, 'อยู่ร่วมโลกกับพระราชธิดา', W / 2, H * (VERT ? 0.78 : 0.83), 46 * K * (VERT ? 1.4 : 1), a);
    letters(ctx, 'เพียงสองวัน', W / 2, H * (VERT ? 0.86 : 0.92), 66 * K * (VERT ? 1.4 : 1), t, ev.king + 3.4, 0.8, { color: '#F3E9D6', alpha: 1 - ss(ev.end - 0.5, ev.end, t) });
  }
  function shotTitle(ctx, t) {  // title card over a dark gold-dusted curtain
    stage(ctx, () => {
      const g = ctx.createRadialGradient(960, 520, 100, 960, 540, 1100); g.addColorStop(0, '#2A1A2C'); g.addColorStop(1, '#07050A');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 1920, 1080);
      for (let i = 0; i < 9; i++) { ctx.strokeStyle = 'rgba(232,196,122,0.06)'; ctx.lineWidth = 60; ctx.beginPath(); ctx.moveTo(100 + i * 220, 0); ctx.quadraticCurveTo(140 + i * 220 + Math.sin(t * 0.4 + i) * 20, 540, 100 + i * 220, 1080); ctx.stroke(); }
      dust(ctx, t, 0, 0, 1920, 1080, true, 0.8);
    });
    const big = 110 * K * (VERT ? 1.25 : 1);
    letters(ctx, 'รักโศกของรัชกาลที่ 6', W / 2, H * 0.46, big, t, ev.end + 0.3, 1.2, { weight: 700 });
    ctx.save(); ctx.globalAlpha = ss(ev.end + 1.4, ev.end + 2.0, t); ctx.fillStyle = GOLD;
    const bw = 520 * K * ss(ev.end + 1.4, ev.end + 2.2, t); ctx.fillRect(W / 2 - bw / 2, H * 0.5, bw, 3 * K); ctx.restore();
    line(ctx, 'ห้าสตรี หนึ่งบัลลังก์ และความรักที่ไม่อาจกำหนดชะตาได้', W / 2, H * 0.57, 42 * K * (VERT ? 1.1 : 1), ss(ev.end + 1.8, ev.end + 2.8, t), { color: '#EADFC8' });
  }
  function shotFlip(ctx, t) {  // calendar pages flip back from 2468 to 2463 — the bridge into S02
    stage(ctx, () => { ctx.fillStyle = '#0B0910'; ctx.fillRect(0, 0, 1920, 1080); dust(ctx, t, 0, 0, 1920, 1080, true, 0.5); });
    const years = [2468, 2467, 2466, 2465, 2464, 2463];
    const u = clamp((t - ev.flip) / 2.4);
    const k = u * (years.length - 1);
    const i = Math.min(years.length - 1, Math.floor(k));
    const f = k - i;
    const cw = 520 * K * (VERT ? 1.3 : 1), ch = 640 * K * (VERT ? 1.3 : 1), cx = W / 2, cy = H / 2;
    const page = (yr, sy, a) => {
      ctx.save(); ctx.globalAlpha = a; ctx.translate(cx, cy - ch / 2); ctx.scale(1, sy);
      ctx.fillStyle = '#F3EAD6'; ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 30; ctx.fillRect(-cw / 2, 0, cw, ch); ctx.shadowBlur = 0;
      ctx.fillStyle = '#7A1E22'; ctx.fillRect(-cw / 2, 0, cw, ch * 0.2);
      ctx.fillStyle = '#F3EAD6'; ctx.font = `600 ${ch * 0.09}px ${THAI}`; ctx.textAlign = 'center'; ctx.fillText('พุทธศักราช', 0, ch * 0.14);
      ctx.fillStyle = '#2A1A14'; ctx.font = `700 ${ch * 0.3}px ${THAI}`; ctx.fillText(String(yr), 0, ch * 0.66);
      ctx.restore();
    };
    page(years[Math.min(i + 1, years.length - 1)], 1, 1);
    if (i < years.length - 1) page(years[i], Math.max(0.02, 1 - ease.inQuad(f)), 1); else page(years[i], 1, 1);
  }

  Studio.film({
    draw(ctx, t) {
      if (t < ev.birth) shotNight(ctx, t);
      else if (t < ev.two) shotCradle(ctx, t);
      else if (t < ev.king) shotCandle(ctx, t);
      else if (t < ev.end) shotKing(ctx, t);
      else if (t < ev.flip) shotTitle(ctx, t);
      else shotFlip(ctx, t);
      // soft dip to black on every cut
      for (const c of [ev.birth, ev.two, ev.king, ev.end, ev.flip]) {
        const d = Math.abs(t - c);
        if (d < 0.35) { ctx.fillStyle = `rgba(0,0,0,${0.85 * (1 - d / 0.35)})`; ctx.fillRect(0, 0, W, H); }
      }
    },
    post: { paper: 0.06, vignette: 0.45, grain: 0.04 },
    fadeOut: 0.8,
  });
})();

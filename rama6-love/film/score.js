// THE SCORE — "รักโศกของรัชกาลที่ 6", scene S01. Every visual beat is a time here, set from the narration
// (voice/raw/S01.wav): the pauses in the recording mark where each sentence starts.
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const FPS = 30;
  const FORMAT = U.pickFormat('16:9');
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const WIDE = W / H > 1.2;
  const clock = MU.makeClock({ bpm: 66, offset: 0 });
  const T = clock.T;

  const VO_AT = 1.5;          // narration starts after a beat of night ambience
  const B = (globalThis.S01_BEATS || (node && (() => { try { return require('./s01_beats.json'); } catch (e) { return null; } })())) || {
    // phrase starts inside the S01 take (seconds); replaced by s01_beats.json measured from the take
    date: 0.0, birth: 5.54, two: 13.29, king: 17.99, end: 25.94, flip: 29.0, len: 32.6,
  };
  const ev = {
    date: VO_AT + B.date,      // "24 พฤศจิกายน 2468" — gold date, palace at night
    birth: VO_AT + B.birth,    // the princess is born — warm cradle
    two: VO_AT + B.two,        // "สองวันต่อมา" — the light turns cold, the candle goes out
    king: VO_AT + B.king,      // the King who waited all his life — silhouette at the window
    end: VO_AT + B.end,        // "นี่คือตอนจบ..." — title card
    flip: VO_AT + (B.flip != null ? B.flip : B.len + 0.3), // pages flip back to 2463 (bridge to S02)
  };
  const DURATION = Math.ceil(Math.max(ev.flip + 3.2, VO_AT + B.len + 2.0) * 10) / 10;
  const markers = { date: { t: ev.date, sync: 'v' }, birth: { t: ev.birth, sync: 'v' }, two: { t: ev.two, sync: 'v' }, king: { t: ev.king, sync: 'v' }, end: { t: ev.end, sync: 'v' }, flip: { t: ev.flip, sync: 'v' } };
  const S = { night: [0, ev.birth], cradle: [ev.birth, ev.two], candle: [ev.two, ev.king], king: [ev.king, ev.end], title: [ev.end, ev.flip], flip: [ev.flip, DURATION] };
  const SCORE = { FPS, FORMAT, W, H, SAFE, WIDE, DURATION, clock, T, S, ev, markers, VO_AT, B, STYLE: 'flat', subtitles: [] };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();

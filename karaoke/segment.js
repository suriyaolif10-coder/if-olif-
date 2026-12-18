// Splits Thai lyric lines into words (Intl.Segmenter) for the karaoke sweep: one line per lyric line,
// words separated by TAB; a real space is kept as its own " " token.   node segment.js IN.txt OUT.txt
const fs = require('fs');
const seg = new Intl.Segmenter('th', { granularity: 'word' });
const out = fs.readFileSync(process.argv[2], 'utf8').split('\n').filter((l) => l.trim())
  .map((l) => [...seg.segment(l.trim())].map((s) => s.segment).join('\t'));
fs.writeFileSync(process.argv[3], out.join('\n') + '\n');
console.log(out.slice(0, 3).map((l) => l.split('\t').join('|')).join('\n'));

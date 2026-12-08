// Shared helpers for the risk-committee Word documents (TH SarabunPSK 16 pt, A4, like the cooperative's originals).
const D = require('docx');
const { Paragraph, TextRun, Table, TableRow, TableCell, WidthType, AlignmentType, BorderStyle, PageBreak, VerticalAlign, ShadingType, Footer, PageNumber, TabStopType } = D;

const FONT = 'TH SarabunPSK';
const SZ = 32; // half-points: 16 pt

const run = (text, o = {}) => new TextRun({ text, font: { ascii: FONT, hAnsi: FONT, cs: FONT, eastAsia: FONT }, size: o.size || SZ, sizeComplexScript: o.size || SZ, bold: o.bold, boldComplexScript: o.bold, italics: o.italic, underline: o.underline ? {} : undefined, color: o.color });

// p('text') or p([run, run]) ; o: { bold, center, right, indent (cm), first (cm), size, after, before, italic }
const cm = (x) => Math.round(x * 567);
function p(content, o = {}) {
  const children = Array.isArray(content) ? content : [run(content, o)];
  return new Paragraph({
    children,
    alignment: o.center ? AlignmentType.CENTER : o.right ? AlignmentType.RIGHT : o.justify ? AlignmentType.THAI_DISTRIBUTE || AlignmentType.JUSTIFIED : AlignmentType.LEFT,
    indent: { left: cm(o.indent || 0), firstLine: o.first ? cm(o.first) : undefined, hanging: o.hanging ? cm(o.hanging) : undefined },
    spacing: { after: o.after ?? 0, before: o.before ?? 0, line: 240, lineRule: 'auto' },
    keepNext: o.keepNext,
    pageBreakBefore: o.pageBreak,
  });
}
const b = (text, o = {}) => run(text, { ...o, bold: true });
const blank = () => p('');
const pageBreak = () => new Paragraph({ children: [new PageBreak()] });
const h = (text, o = {}) => p([b(text, { size: o.size })], { center: o.center, before: o.before ?? 120, after: o.after ?? 60, indent: o.indent, keepNext: true });
// numbered / bulleted list item with a hanging indent
const li = (mark, text, indent = 1.0, o = {}) => p([run(mark + '\t'), ...(Array.isArray(text) ? text : [run(text, o)])], { indent: indent + 0.75, hanging: 0.75 });
const dots = (n = 90) => '.'.repeat(n);

const border = { style: BorderStyle.SINGLE, size: 4, color: '000000' };
const borders = { top: border, bottom: border, left: border, right: border, insideHorizontal: border, insideVertical: border };
// table(headers, rows, widths in %) ; a cell may be a string, an array of strings (lines) or { text, bold, center }
function table(headers, rows, widths, o = {}) {
  const total = 9638; // dxa width of the text column on A4 with ~2 cm margins
  const mk = (c, head) => {
    const lines = Array.isArray(c) ? c : [c && typeof c === 'object' ? c.text : String(c ?? '')];
    const bold = head || (c && c.bold);
    const center = head || (c && c.center);
    return lines.map((l) => new Paragraph({ children: [run(l, { bold, size: o.size || SZ })], alignment: center ? AlignmentType.CENTER : AlignmentType.LEFT, spacing: { after: 0, before: 0 } }));
  };
  const row = (cells, head) => new TableRow({
    tableHeader: head,
    cantSplit: true,
    children: cells.map((c, i) => new TableCell({
      children: mk(c, head),
      width: { size: Math.round((widths[i] / 100) * total), type: WidthType.DXA },
      verticalAlign: head ? VerticalAlign.CENTER : VerticalAlign.TOP,
      shading: head ? { type: ShadingType.CLEAR, color: 'auto', fill: o.headFill || 'D9E2F3' } : undefined,
      margins: { left: 80, right: 80, top: 20, bottom: 20 },
    })),
  });
  return new Table({ rows: [row(headers, true), ...rows.map((r) => row(r, false))], width: { size: total, type: WidthType.DXA }, borders, columnWidths: widths.map((w) => Math.round((w / 100) * total)) });
}

function doc(children, { footerText } = {}) {
  return new D.Document({
    styles: { default: { document: { run: { font: FONT, size: SZ } } } },
    sections: [{
      properties: { page: { size: { width: 11907, height: 16840 }, margin: { top: cm(2), bottom: cm(1.8), left: cm(2.5), right: cm(1.8) } } },
      footers: footerText ? { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [run(footerText + '  หน้า ', { size: 24 }), new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 24 })] })] }) } : undefined,
      children,
    }],
  });
}
async function save(d, file) {
  const buf = await D.Packer.toBuffer(d);
  require('fs').writeFileSync(file, buf);
  console.log('wrote', file);
}

module.exports = { D, run, p, b, blank, pageBreak, h, li, dots, table, doc, save, cm };

// Renders the clip's text graphics (1920x1080, transparent PNG) with headless Chromium.
//   node overlays.js OUT_DIR
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const out = process.argv[2] || 'overlays';
fs.mkdirSync(out, { recursive: true });

const css = `
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 1920px; height: 1080px; background: transparent; font-family: 'Sarabun', sans-serif; }
  .k { font-family: 'Kanit', sans-serif; font-weight: 700; }
  .lt { position: absolute; left: 90px; bottom: 90px; }
  .tag { display: inline-block; background: #E8202A; color: #fff; font: 600 34px 'Kanit'; padding: 6px 26px 8px; border-radius: 10px 10px 0 0; letter-spacing: .5px; }
  .bar { background: rgba(10, 32, 80, .88); color: #fff; padding: 18px 36px 22px; border-left: 12px solid #FFC72C; border-radius: 0 14px 14px 14px; box-shadow: 0 10px 30px rgba(0,0,0,.35); }
  .bar .a { font: 700 58px 'Kanit'; line-height: 1.25; }
  .bar .b { font: 600 40px 'Sarabun'; color: #FFE08A; line-height: 1.3; }
  .full { position: absolute; inset: 0; }
`;
const pages = {
  title: `
    <div class="full" style="background: linear-gradient(180deg, rgba(0,0,0,0) 30%, rgba(5,20,60,.85) 78%);"></div>
    <div class="full" style="display:flex; flex-direction:column; justify-content:flex-end; align-items:center; padding-bottom:110px; text-align:center; color:#fff;">
      <div style="font: 600 40px 'Kanit'; background:#E8202A; padding: 6px 30px 10px; border-radius: 40px; margin-bottom: 22px;">สำนักงานพัฒนาชุมชนอำเภอโนนสัง</div>
      <div class="k" style="font-size: 104px; line-height: 1.15; text-shadow: 0 6px 24px rgba(0,0,0,.5);">ปฏิญาณต่อต้านยาเสพติด</div>
      <div class="k" style="font-size: 60px; color:#FFC72C; line-height: 1.3; text-shadow: 0 4px 16px rgba(0,0,0,.5);">ระดับหมู่บ้าน · บ้านโคกกลาง</div>
    </div>`,
  lt1: `<div class="lt"><div class="tag">ผู้นำหมู่บ้าน · หัวหน้าคุ้ม</div><div class="bar"><div class="a">ร่วมลงนามปฏิญาณต่อต้านยาเสพติด</div><div class="b">ผู้นำหมู่บ้านและหัวหน้าคุ้มทุกคุ้ม บ้านโคกกลาง</div></div></div>`,
  lt2: `<div class="lt"><div class="tag">แสดงพลัง</div><div class="bar"><div class="a">ร่วมใจกัน ต่อต้านยาเสพติด</div><div class="b">เริ่มจากคุ้ม สู่หมู่บ้าน</div></div></div>`,
  lt3: `<div class="lt"><div class="tag">กล่าวคำปฏิญาณ</div><div class="bar"><div class="a">ชาวบ้านบ้านโคกกลาง ร่วมกล่าวคำปฏิญาณ</div><div class="b">ต่อต้านยาเสพติดระดับหมู่บ้าน</div></div></div>`,
  lt4: `<div class="lt"><div class="tag">บ้านโคกกลาง</div><div class="bar"><div class="a">ร่วมใจ ต้านภัยยาเสพติด</div><div class="b">อำเภอโนนสัง จังหวัดหนองบัวลำภู</div></div></div>`,
  end: `
    <div class="full" style="background: rgba(5,20,60,.78);"></div>
    <div class="full" style="display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; color:#fff;">
      <div class="k" style="font-size: 92px; line-height: 1.2;">บ้านโคกกลาง</div>
      <div class="k" style="font-size: 110px; line-height: 1.2; color:#FFC72C;">ร่วมใจ ต้านภัยยาเสพติด</div>
      <div style="width: 560px; height: 6px; background:#E8202A; border-radius: 3px; margin: 34px 0 30px;"></div>
      <div style="font: 600 50px 'Kanit';">สำนักงานพัฒนาชุมชนอำเภอโนนสัง</div>
      <div style="font: 500 40px 'Sarabun'; color:#D6E2FF; margin-top: 6px;">จังหวัดหนองบัวลำภู</div>
      <div style="font: 500 34px 'Sarabun'; color:#FFE08A; margin-top: 36px;">#โนนสัง #บ้านโคกกลาง #ต่อต้านยาเสพติด #พัฒนาชุมชน</div>
    </div>`,
};

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  for (const [name, html] of Object.entries(pages)) {
    await page.setContent(`<!doctype html><meta charset="utf-8"><style>${css}</style><body>${html}</body>`);
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(out, name + '.png'), omitBackground: true });
    console.log('wrote', name);
  }
  await browser.close();
})();

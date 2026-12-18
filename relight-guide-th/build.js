// Thai translation of "How I change the light in any video with AI" (Awa K. Penn), same 14-page layout.
//   node build.js OUT.pdf
const { chromium } = require('playwright');
const out = process.argv[2] || 'relight-guide-th.pdf';
const P = '#5B16E8', DARK = '#24125E', SOFT = '#EDE9FD';
const looks = [
  { n: 1, name: 'แสงผ่านมู่ลี่หน้าต่าง', en: 'Window blinds', sub: 'แดดอุ่นกับเงาเป็นริ้ว', from: 'ด้านซ้าย ส่องผ่านมู่ลี่หน้าต่าง', color: 'แดดอุ่นช่วงบ่ายแก่ ๆ', mood: 'นุ่มและอบอุ่น เงาเป็นริ้วคมชัด',
    prompt: 'Relight this video only. Warm late-afternoon sunlight coming through window blinds from the left, casting sharp striped shadows across his face, hoodie, table and the wall behind him. Soft warm tone, realistic. Keep his face structure, face shape, skin tone, turban, glasses, beard, hoodie and every movement exactly identical to the original. No face smoothing, same room, static camera, no text.',
    th: 'เปลี่ยนเฉพาะแสงของวิดีโอนี้ แดดอุ่นช่วงบ่ายแก่ส่องผ่านมู่ลี่จากด้านซ้าย ทอดเงาเป็นริ้วคมชัดพาดผ่านใบหน้า เสื้อฮู้ด โต๊ะ และผนังด้านหลัง โทนอุ่นนุ่ม ดูสมจริง คงโครงหน้า รูปหน้า สีผิว ผ้าโพกหัว แว่น เครา เสื้อฮู้ด และทุกการเคลื่อนไหวให้เหมือนต้นฉบับทุกประการ ไม่ปรับหน้าให้เนียน ห้องเดิม กล้องนิ่ง ไม่มีตัวหนังสือ' },
  { n: 2, name: 'แสงอุ่นอารมณ์ลึก', en: 'Moody warm light', sub: 'โคมไฟสีส้มดวงเดียว เงาเข้ม', from: 'ด้านซ้าย โคมไฟดวงเดียว', color: 'ส้มอุ่น', mood: 'มืดแบบภาพยนตร์ ฉากหลังจางหายไปในความมืด',
    prompt: 'Relight this video only. Dark room, a single warm orange tungsten light from the left side, deep soft shadows on the right half of his face, background falling into darkness. Cinematic low-key mood, realistic. Keep his face structure, face shape, skin tone, turban, glasses, beard, hoodie and every movement exactly identical to the original. No face smoothing, same room, static camera, no text.',
    th: 'เปลี่ยนเฉพาะแสงของวิดีโอนี้ ห้องมืด มีไฟทังสเตนสีส้มอุ่นดวงเดียวจากด้านซ้าย เงานุ่มเข้มบนใบหน้าซีกขวา ฉากหลังจมหายในความมืด อารมณ์โลว์คีย์แบบภาพยนตร์ ดูสมจริง คงโครงหน้า รูปหน้า สีผิว ผ้าโพกหัว แว่น เครา เสื้อฮู้ด และทุกการเคลื่อนไหวให้เหมือนต้นฉบับทุกประการ ไม่ปรับหน้าให้เนียน ห้องเดิม กล้องนิ่ง ไม่มีตัวหนังสือ' },
  { n: 3, name: 'นีออนแดงและน้ำเงิน', en: 'Red and blue neon', sub: 'แดงด้านหนึ่ง น้ำเงินอีกด้าน', from: 'แดงจากซ้าย น้ำเงินจากขวา', color: 'แดงและน้ำเงินเข้ม', mood: 'นีออน สองสีผสมกันบนใบหน้า',
    prompt: 'Relight this video only. Dark room, strong red light from the left and deep blue light from the right, red and blue light mixing on his face and the wall behind him, neon mood, realistic. Keep his face structure, face shape, skin tone, turban, glasses, beard, hoodie and every movement exactly identical to the original. No face smoothing, same room, static camera, no text.',
    th: 'เปลี่ยนเฉพาะแสงของวิดีโอนี้ ห้องมืด แสงแดงจัดจากด้านซ้ายและแสงน้ำเงินเข้มจากด้านขวา สองสีผสมกันบนใบหน้าและผนังด้านหลัง อารมณ์นีออน ดูสมจริง คงโครงหน้า รูปหน้า สีผิว ผ้าโพกหัว แว่น เครา เสื้อฮู้ด และทุกการเคลื่อนไหวให้เหมือนต้นฉบับทุกประการ ไม่ปรับหน้าให้เนียน ห้องเดิม กล้องนิ่ง ไม่มีตัวหนังสือ' },
  { n: 4, name: 'แสงขอบ (ริมไลต์)', en: 'Rim light', sub: 'เส้นขอบสีขาวบาง ๆ ในความมืด', from: 'ด้านหลังตัวคุณ', color: 'ขาวโทนเย็น', mood: 'ดราม่า ใบหน้าอยู่ในเงา',
    prompt: 'Relight this video only. Almost black room, a thin cool white rim light from behind outlining the edges of his turban, shoulders and raised hand, face mostly in soft shadow, very dark background, dramatic and realistic. Keep his face structure, face shape, turban, glasses, beard, hoodie and every movement exactly identical to the original. No face smoothing, same room, static camera, no text.',
    th: 'เปลี่ยนเฉพาะแสงของวิดีโอนี้ ห้องเกือบมืดสนิท มีแสงขอบสีขาวโทนเย็นบาง ๆ จากด้านหลัง ตัดขอบผ้าโพกหัว ไหล่ และมือที่ยกขึ้น ใบหน้าส่วนใหญ่อยู่ในเงานุ่ม ฉากหลังมืดมาก ดราม่าและสมจริง คงโครงหน้า รูปหน้า ผ้าโพกหัว แว่น เครา เสื้อฮู้ด และทุกการเคลื่อนไหวให้เหมือนต้นฉบับทุกประการ ไม่ปรับหน้าให้เนียน ห้องเดิม กล้องนิ่ง ไม่มีตัวหนังสือ' },
  { n: 5, name: 'ราตรีสีน้ำเงิน', en: 'Blue night', sub: 'แสงจันทร์เย็นกับหมอกจาง ๆ', from: 'หน้าต่างด้านขวา', color: 'แสงจันทร์สีน้ำเงินเย็น', mood: 'กลางคืน มีหมอกจาง ๆ ในอากาศ',
    prompt: 'Relight this video only. Cold blue moonlight coming from a window on the right, low-key night mood, light haze in the air, soft blue tones on his face and hoodie, dark background, realistic. Keep his face structure, face shape, turban, glasses, beard, hoodie and every movement exactly identical to the original. No face smoothing, same room, static camera, no text.',
    th: 'เปลี่ยนเฉพาะแสงของวิดีโอนี้ แสงจันทร์สีน้ำเงินเย็นส่องจากหน้าต่างด้านขวา อารมณ์กลางคืนโลว์คีย์ มีหมอกจาง ๆ ในอากาศ โทนฟ้านุ่มบนใบหน้าและเสื้อฮู้ด ฉากหลังมืด ดูสมจริง คงโครงหน้า รูปหน้า ผ้าโพกหัว แว่น เครา เสื้อฮู้ด และทุกการเคลื่อนไหวให้เหมือนต้นฉบับทุกประการ ไม่ปรับหน้าให้เนียน ห้องเดิม กล้องนิ่ง ไม่มีตัวหนังสือ' },
  { n: 6, name: 'เงาดำขอบทอง', en: 'Golden silhouette', sub: 'โครงร่างมืด ขอบเรืองแสงสีทอง', from: 'ด้านหลังตัวคุณพอดี', color: 'ทองสว่างจ้า', mood: 'ตัวคุณกลายเป็นเงาดำ ขอบเรืองแสง',
    prompt: 'Relight this video only. A very bright golden light directly behind him, so he becomes a dark silhouette with glowing golden edges around his turban, shoulders and raised hand, warm golden haze filling the background. Cinematic and realistic. Keep his outline, turban shape, glasses, beard, hoodie and every movement exactly identical to the original. Same room, static camera, no text.',
    th: 'เปลี่ยนเฉพาะแสงของวิดีโอนี้ แสงสีทองสว่างจ้าอยู่ด้านหลังตัวเขาพอดี จนตัวเขากลายเป็นเงาดำ มีขอบเรืองแสงสีทองรอบผ้าโพกหัว ไหล่ และมือที่ยกขึ้น หมอกสีทองอุ่นเต็มฉากหลัง แบบภาพยนตร์และสมจริง คงโครงร่าง รูปทรงผ้าโพกหัว แว่น เครา เสื้อฮู้ด และทุกการเคลื่อนไหวให้เหมือนต้นฉบับทุกประการ ห้องเดิม กล้องนิ่ง ไม่มีตัวหนังสือ' },
  { n: 7, name: 'ป้ายนีออนสีเขียว', en: 'Neon green sign', sub: 'แสงเขียวเรือง อารมณ์สตูดิโอครีเอเตอร์', from: 'ป้ายนีออนบนผนังด้านหลัง', color: 'เขียว', mood: 'สตูดิโอครีเอเตอร์มีอารมณ์ หมอกจาง ๆ',
    prompt: 'Relight this video only. Dark room with light haze, a glowing green neon sign on the wall behind him casting soft green light on his turban, shoulders, the table and the haze, gentle green fill on his face from the front, deep shadows around the edges, moody creator-studio look, realistic. Keep his face structure, face shape, skin tone, turban, glasses, beard, hoodie and every movement exactly identical to the original. No face smoothing, same room, static camera, no text.',
    th: 'เปลี่ยนเฉพาะแสงของวิดีโอนี้ ห้องมืดมีหมอกจาง ๆ ป้ายนีออนสีเขียวเรืองแสงบนผนังด้านหลัง ส่องแสงเขียวนุ่มลงบนผ้าโพกหัว ไหล่ โต๊ะ และหมอก มีแสงเขียวอ่อนเติมบนใบหน้าจากด้านหน้า เงาเข้มรอบขอบภาพ ลุคสตูดิโอครีเอเตอร์มีอารมณ์ ดูสมจริง คงโครงหน้า รูปหน้า สีผิว ผ้าโพกหัว แว่น เครา เสื้อฮู้ด และทุกการเคลื่อนไหวให้เหมือนต้นฉบับทุกประการ ไม่ปรับหน้าให้เนียน ห้องเดิม กล้องนิ่ง ไม่มีตัวหนังสือ' },
];

const css = `
@page { size: 1125px 1406px; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: 'Sarabun', sans-serif; color: #111; }
.pg { width: 1125px; height: 1406px; padding: 46px 75px; position: relative; page-break-after: always; overflow: hidden; background: #fff; }
.dark { background: ${DARK}; color: #fff; }
.by { position: absolute; top: 58px; right: 75px; font: 700 30px 'Kanit'; }
.dark .by { left: 0; right: 0; text-align: center; }
.pill { display: inline-block; background: ${SOFT}; color: ${P}; font: 700 38px 'Kanit'; padding: 6px 26px 10px; border-radius: 40px; }
.big { font: 400 150px 'Kanit'; color: ${P}; line-height: 1.15; margin-top: 150px; }
.bar { width: 100px; height: 10px; background: ${P}; border-radius: 6px; margin: 18px 0 40px; }
.lead { font: 400 40px 'Sarabun'; line-height: 1.45; }
.row { display: flex; padding: 22px 0; border-bottom: 2px solid #EEE; font-size: 32px; }
.row b { color: ${P}; width: 300px; font-family: 'Kanit'; font-weight: 600; flex: none; }
.num { display: inline-flex; width: 64px; height: 64px; border-radius: 12px; background: ${P}; color: #fff; font: 700 32px 'Kanit'; align-items: center; justify-content: center; flex: none; }
.step { display: flex; align-items: center; gap: 22px; margin: 20px 0; font-size: 34px; }
.sec { font: 600 32px 'Kanit'; color: ${P}; margin-bottom: 8px; }
.box { background: ${SOFT}; border-radius: 30px; padding: 30px 34px; margin-top: 40px; }
.box .h { display: flex; justify-content: space-between; font: 600 28px 'Kanit'; color: ${P}; margin-bottom: 12px; }
.box .h span { color: #222; font-weight: 400; }
.en { font: 400 27px/1.5 'Sarabun'; color: #111; }
.th { font: 400 25px/1.5 'Sarabun'; color: #4a4560; margin-top: 16px; padding-top: 14px; border-top: 2px dashed #CFC6F5; }
.foot { position: absolute; bottom: 70px; left: 75px; border-left: 8px solid ${P}; padding-left: 20px; font-size: 30px; }
`;
const pageLook = (l) => `
<div class="pg"><div class="by">Awa K. Penn</div>
  <div class="pill">ลุคที่ ${l.n} จาก 7</div>
  <div style="display:flex; align-items:center; gap:26px; margin-top: 40px;"><span class="num" style="width:88px;height:88px;font-size:46px;border-radius:16px">${l.n}</span>
    <div><div style="font: 400 68px 'Kanit'; color:${P}; line-height:1.1">${l.name}</div><div style="font: 400 30px 'Sarabun'; color:#777">${l.en}</div></div></div>
  <div class="sec" style="margin-top: 40px;">ลักษณะแสง</div>
  <div class="row"><b>มาจาก</b><span>${l.from}</span></div>
  <div class="row"><b>สี</b><span>${l.color}</span></div>
  <div class="row"><b>อารมณ์</b><span>${l.mood}</span></div>
  <div class="box"><div class="h">พรอมต์สำหรับ Gemini<span>คัดลอกภาษาอังกฤษทั้งหมด</span></div>
    <div class="en">${l.prompt}</div><div class="th"><b>ความหมาย:</b> ${l.th}</div></div>
  <div class="foot">ได้ภาพแล้ว? ไปที่ขั้นตอนที่ 3 หน้า 13</div>
</div>`;

const pages = [
  `<div class="pg dark"><div class="by">Awa K. Penn</div>
    <div style="text-align:center; margin-top: 180px; font: 400 78px 'Kanit';">วิธีเปลี่ยน</div>
    <div style="text-align:center; font: 700 250px 'Kanit'; line-height: 1.05;">แสง</div>
    <div style="text-align:center; font: 400 44px 'Kanit'; margin-top: 10px;">ในวิดีโอด้วย AI</div>
    <div style="text-align:center; font: 400 36px 'Sarabun'; margin-top: 46px; line-height:1.5">7 ลุค 3 ขั้นตอน<br>และมีพรอมต์ครบทุกอันในเล่มนี้</div>
    <div style="display:grid; grid-template-columns: 1fr 1fr; gap: 0 50px; margin-top: 90px;">
      ${looks.map((l) => `<div style="display:flex;align-items:center;gap:22px;padding:20px 0;border-bottom:2px solid #5B16E8;font-size:34px"><span class="num">${l.n}</span>${l.name}</div>`).join('')}
      <div style="display:flex;align-items:center;gap:22px;padding:20px 0;border-bottom:2px solid #5B16E8;font-size:34px"><span class="num">+</span>พรอมต์ Google Flow</div>
    </div></div>`,
  `<div class="pg"><div class="pill">เริ่มที่นี่</div><div class="by">Awa K. Penn</div>
    <div class="big">เตรียมตัว</div><div class="bar"></div>
    <div class="lead">เปลี่ยนแสงในวิดีโอได้โดยไม่ต้องซื้อโคมไฟสักดวง สิ่งที่ต้องมีคือ</div>
    <div style="margin-top: 50px;">
      <div class="row"><b>วิดีโอของคุณ</b><span>คลิปดิบที่ถ่ายไว้</span></div>
      <div class="row"><b>Gemini</b><span>เปลี่ยนแสงในภาพแคปจากวิดีโอ</span></div>
      <div class="row"><b>Google Flow</b><span>นำแสงนั้นไปใช้กับวิดีโอทั้งคลิป</span></div></div>
    <div style="position:absolute; bottom: 90px; left: 75px; right: 75px;"><div class="sec">ทำงานอย่างไร</div>
      <div class="step"><span class="num">1</span>แคปหน้าจอจากวิดีโอของคุณ</div>
      <div class="step"><span class="num">2</span>เปลี่ยนแสงใน Gemini ด้วยพรอมต์ 1 ใน 7 แบบ</div>
      <div class="step"><span class="num">3</span>ให้ Google Flow ใช้วิดีโอกับภาพใหม่</div></div></div>`,
  `<div class="pg"><div class="pill">ขั้นตอนที่ 1</div><div class="by">Awa K. Penn</div>
    <div class="big">แคปภาพ</div><div class="bar"></div>
    <div class="lead">แคปหน้าจอจากวิดีโอดิบ หยุดที่เฟรมที่เห็นหน้าคุณชัดและคมที่สุด</div>
    <div style="position:absolute; bottom: 90px; left: 75px; right: 75px;"><div class="sec">วิธีแคปหน้าจอ</div>
      <div class="row"><b>Windows</b><span>ปุ่ม Windows + Shift + S</span></div>
      <div class="row"><b>Mac</b><span>Cmd + Shift + 4</span></div>
      <div class="row"><b>iPhone</b><span>ปุ่มด้านข้าง + เพิ่มเสียง</span></div>
      <div class="row" style="border:0"><b>Android</b><span>ปุ่มเปิดปิด + ลดเสียง</span></div></div></div>`,
  `<div class="pg"><div class="pill">ขั้นตอนที่ 2</div><div class="by">Awa K. Penn</div>
    <div class="big">เปลี่ยนแสง</div><div class="bar"></div>
    <div class="lead">เข้า Google Gemini อัปโหลดภาพแคป แล้วใช้พรอมต์ใดก็ได้ 1 ใน 7 แบบในเล่มนี้</div>
    <div style="margin-top: 60px;">
      <div class="step"><span class="num">1</span>เปิด Gemini แล้วเริ่มแชตใหม่</div>
      <div class="step"><span class="num">2</span>อัปโหลดภาพแคปของคุณ</div>
      <div class="step"><span class="num">3</span>เลือกลุค (หน้า 6 ถึง 12) แล้ววางพรอมต์ของลุคนั้น</div>
      <div class="step"><span class="num">4</span>บันทึกภาพที่ Gemini สร้างให้</div></div></div>`,
  `<div class="pg"><div class="pill">ลุคทั้งหมด</div><div class="by">Awa K. Penn</div>
    <div style="font: 400 80px 'Kanit'; color:${P}; margin-top: 60px;">7 ลุคในเล่มนี้</div>
    <div class="lead" style="margin-bottom: 30px;">เลือกหนึ่งแบบ แล้ววางพรอมต์ลงใน Gemini</div>
    ${looks.map((l) => `<div style="display:flex;align-items:center;gap:26px;padding:20px 0;border-bottom:2px solid #EEE">
      <span class="num">${l.n}</span><div style="flex:1"><div style="font:600 38px 'Kanit';color:${P}">${l.name}</div><div style="font-size:28px">${l.sub}</div></div>
      <div style="font:600 30px 'Kanit';color:${P}">หน้า ${l.n + 5}</div></div>`).join('')}</div>`,
  ...looks.map(pageLook),
  `<div class="pg"><div class="pill">ขั้นตอนที่ 3</div><div class="by">Awa K. Penn</div>
    <div class="big">ทำให้ตรงกัน</div><div class="bar"></div>
    <div class="lead">ใน Google Flow อัปโหลดวิดีโอดิบกับภาพที่ Gemini สร้าง แล้ววางพรอมต์นี้</div>
    <div class="box"><div class="h">พรอมต์สำหรับ Google Flow<span>คัดลอกภาษาอังกฤษทั้งหมด</span></div>
      <div class="en" style="font-size:32px">Relight this video to match the reference image lighting exactly. Keep my face, turban, glasses, beard, hoodie and every movement identical. Only change the light. Static camera, no text.</div>
      <div class="th"><b>ความหมาย:</b> เปลี่ยนแสงของวิดีโอนี้ให้ตรงกับแสงในภาพอ้างอิงทุกประการ คงใบหน้า ผ้าโพกหัว แว่น เครา เสื้อฮู้ด และทุกการเคลื่อนไหวให้เหมือนเดิม เปลี่ยนแค่แสงเท่านั้น กล้องนิ่ง ไม่มีตัวหนังสือ</div></div>
    <div class="box" style="background:#FFF6E0"><div class="h" style="color:#9A6400">เคล็ดลับสำหรับวิดีโอของคุณเอง</div>
      <div style="font-size:28px; line-height:1.5">พรอมต์ในเล่มเขียนไว้สำหรับผู้ชายใส่ผ้าโพกหัว แว่น และเสื้อฮู้ด ให้เปลี่ยนคำว่า <i>turban, glasses, beard, hoodie</i> เป็นสิ่งที่อยู่ในคลิปของคุณ เช่น <i>short hair, white tank top</i> หรือ <i>the girl's light blue T-shirt</i> และถ้ามีหลายคนในภาพ ให้ใช้ <i>them</i> แทน <i>him / his</i></div></div></div>`,
  `<div class="pg dark">
    <div style="display:flex; align-items:center; gap: 34px; margin-top: 150px;"><div style="width:180px;height:180px;border-radius:50%;background:${P};border:6px solid #fff;display:flex;align-items:center;justify-content:center;font:700 60px 'Kanit'">AP</div>
      <div><div style="font:700 44px 'Kanit'">Awa K. Penn</div><div style="font-size:30px">วิดีโอเดียว เจ็ดลุคใหม่</div></div></div>
    <div style="font:700 96px 'Kanit'; color:#8F6BFF; margin-top: 230px; line-height:1.1">ทำของคุณเอง</div>
    <div style="font:700 96px 'Kanit'; line-height:1.1">ไปพร้อมกับผม</div>
    <div style="font-size:34px; margin-top: 40px; line-height:1.5">ติดขั้นตอนไหน? เข้าร่วมชุมชน The AI Opportunity Circle บน Skool แล้วถามผมได้ที่นั่น</div>
    <div style="font:600 34px 'Sarabun'; text-decoration: underline; margin-top: 20px;">skool.com/the-opportunity-circle-5179</div>
    <div style="position:absolute; bottom: 76px; left:75px; right:75px; border:2px solid #8F6BFF; border-radius: 40px; padding: 18px; text-align:center; font-size:30px;">เรียน AI ฟรีที่ <u><b>awa-newsletter.beehiiv.com/subscribe</b></u></div>
    <div style="position:absolute; bottom: 20px; left:75px; right:75px; text-align:center; font-size:20px; color:#B9AEE8">แปลเป็นภาษาไทยจากต้นฉบับ "How I change the light in any video with AI" โดย Awa K. Penn</div></div>`,
];

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.setContent(`<!doctype html><meta charset="utf-8"><style>${css}</style><body>${pages.join('')}</body>`);
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: out, width: '1125px', height: '1406px', printBackground: true, preferCSSPageSize: true });
  await browser.close();
  console.log('wrote', out);
})();

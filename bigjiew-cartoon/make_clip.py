#!/usr/bin/env python3
"""Big Jiew cartoon version: assemble one scene as a 9:16 clip from generated images.

Layout follows the storybook-short look:
- slow zoom/pan on each picture
- white lead line + big gold headline + red pill tags at the top, each popping in on its beat
- drifting sparkles, Thai subtitles near the bottom
- the film's own mix (voice + score + SFX)

usage: make_clip.py S01 out.mp4
"""
import json, math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.join(HERE, '..', 'bigjiew'); FONTS = os.path.join(PROJ, 'fonts')
W, H, FPS = 1080, 1920, 30
S = sys.argv[1]; OUT = sys.argv[2]

# shots: (image, start, cam) ; titles: (t, kind, text, y)   kind: lead | gold | pill
SCENES = {
 'S01': dict(
  shots=[('01', 0.0, (1.18, 1.0, 0, -40)), ('02', 3.5, (1.0, 1.12, 0, 30)), ('03', 8.22, (1.0, 1.15, 0, -60)),
         ('04', 16.91, (1.12, 1.0, 0, 0)), ('05', 21.44, (1.0, 1.1, 0, -30)), ('06', 24.55, (1.0, 1.18, 0, -40))],
  titles=[(1.73, 'lead', 'ลองจินตนาการ', 170), (2.1, 'gold', 'ดูว่า...', 290),
          (4.6, 'lead', 'เริ่มต้นจาก', 170), (4.9, 'gold', 'ครอบครัวทหาร', 290),
          (8.6, 'lead', 'เติบโตในเส้นทาง', 170), (9.0, 'gold', 'ราชการ', 290), (13.8, 'pill', 'อำนาจสูงสุดของกองทัพ', 420),
          (17.1, 'lead', 'แต่วันหนึ่ง...', 170), (20.0, 'gold', 'ถอดเครื่องแบบ', 290),
          (21.8, 'lead', 'เดินเข้าสู่', 170), (22.2, 'gold', 'สนามการเมือง', 290),
          (24.7, 'lead', 'ชายคนนั้นคือ', 170), (26.5, 'pill', 'พลเอกชวลิต ยงใจยุทธ', 300), (31.8, 'gold', 'บิ๊กจิ๋ว', 450)]),
 'S02': dict(
  shots=[('07', 0.0, (1.0, 1.12, 0, -30)), ('08', 6.85, (1.12, 1.0, 0, 20)), ('09', 17.61, (1.0, 1.12, 0, -40)), ('10', 23.86, (1.0, 1.1, 30, 0)), ('11', 27.63, (1.12, 1.0, 0, -20))],
  titles=[(1.6, 'lead', 'ถือกำเนิดเมื่อ', 170), (4.4, 'gold', 'พ.ศ. 2475', 290),
          (7.45, 'lead', 'เติบโตใน', 170), (7.8, 'gold', 'ครอบครัวทหาร', 290),
          (18.1, 'pill', 'โรงเรียนนายร้อยพระจุลจอมเกล้า', 420), (22.3, 'gold', 'รุ่นที่ 1', 290),
          (24.4, 'lead', 'จากนักเรียนนายร้อย', 170), (25.4, 'gold', 'สู่ชีวิตทหาร', 290),
          (28.0, 'lead', 'สะสมประสบการณ์', 170), (31.3, 'pill', 'การสื่อสาร', 300), (32.8, 'pill', 'การวางแผน', 410), (34.1, 'pill', 'การบัญชาการ', 520)]),
 'S03': dict(
  shots=[('12', 0.0, (1.0, 1.12, 0, -20)), ('13', 7.63, (1.12, 1.0, 0, 0)), ('14', 12.81, (1.0, 1.12, 0, -30)), ('15', 19.78, (1.0, 1.15, 0, 20)), ('16', 35.21, (1.0, 1.12, 0, -30))],
  titles=[(1.0, 'lead', 'ไม่ใช่แค่', 170), (1.4, 'gold', 'ความเป็นทหาร', 290),
          (10.66, 'lead', 'ช่วงทศวรรษ', 170), (10.9, 'gold', '2520–2530', 290),
          (13.5, 'lead', 'ปัญหาความมั่นคง', 170), (16.9, 'gold', 'คอมมิวนิสต์', 290), (17.6, 'pill', 'ในชนบท', 420),
          (20.3, 'lead', 'ไม่อาจใช้แค่', 170), (25.1, 'gold', 'กำลังทหาร', 290), (28.0, 'pill', 'แก้ความยากจน', 420), (30.4, 'pill', 'พัฒนาคุณภาพชีวิตประชาชน', 530),
          (35.6, 'lead', 'แนวทางพัฒนาชนบท', 170), (38.1, 'gold', 'อีสานเขียว', 290), (41.0, 'pill', 'แก้ความแห้งแล้ง', 420)]),
 'S04': dict(
  shots=[('17', 0.0, (1.0, 1.12, 0, -30)), ('18', 7.24, (1.15, 1.0, 0, 40))],
  titles=[(2.6, 'gold', 'พ.ศ. 2529', 290), (5.0, 'pill', 'ผู้บัญชาการทหารบก', 420),
          (7.94, 'lead', 'จุดสูงสุดในชีวิต', 170), (8.3, 'gold', 'ราชการทหาร', 290), (11.94, 'pill', 'แต่เรื่องราวยังไม่จบ...', 420)]),
 'S05': dict(
  shots=[('19', 0.0, (1.12, 1.0, 0, 0)), ('20', 6.23, (1.0, 1.12, 0, -30)), ('21', 11.73, (1.0, 1.1, 20, 0)), ('22', 16.34, (1.0, 1.12, 0, -30)), ('23', 23.61, (1.12, 1.0, 0, 0))],
  titles=[(2.3, 'gold', 'พ.ศ. 2533', 290), (3.9, 'pill', 'ลาออกจากราชการทหาร', 420),
          (7.13, 'lead', 'ก้าวเข้าสู่', 170), (7.5, 'gold', 'โลกการเมือง', 290),
          (12.13, 'lead', 'ก่อตั้งพรรค', 170), (12.5, 'gold', 'ความหวังใหม่', 290),
          (17.14, 'lead', 'นโยบายพัฒนา', 170), (17.5, 'gold', 'เศรษฐกิจ', 290), (19.0, 'pill', 'และชนบท', 420),
          (24.2, 'lead', 'เป็นที่รู้จัก', 170), (24.6, 'gold', 'มากขึ้นเรื่อยๆ', 290)]),
 'S06': dict(
  shots=[('24', 0.0, (1.0, 1.15, 0, -20)), ('25', 7.79, (1.0, 1.12, 0, -30)), ('26', 15.62, (1.12, 1.0, 0, 30))],
  titles=[(3.6, 'gold', 'พ.ศ. 2539', 290), (6.2, 'pill', 'คว้าชัยชนะการเลือกตั้ง', 420),
          (11.49, 'lead', 'นายกรัฐมนตรี', 170), (11.9, 'gold', 'คนที่ 22', 290),
          (16.4, 'lead', 'จุดสูงสุดของชีวิต', 170), (16.8, 'gold', 'อีกครั้ง', 290)]),
 'S07': dict(
  shots=[('27', 0.0, (1.0, 1.12, 0, 0)), ('28', 8.48, (1.0, 1.12, 0, -20)), ('29', 15.87, (1.0, 1.15, 0, 0)), ('30', 20.17, (1.12, 1.0, 0, -20)),
         ('31', 28.52, (1.0, 1.12, 0, -20)), ('32', 37.43, (1.0, 1.12, 0, 0)), ('33', 42.21, (1.0, 1.15, 0, -40))],
  titles=[(1.0, 'lead', 'แต่เพียงไม่นาน...', 170), (4.7, 'gold', 'วิกฤตเศรษฐกิจ', 290),
          (8.88, 'gold', 'พ.ศ. 2540', 290), (11.52, 'pill', 'วิกฤตต้มยำกุ้ง', 420), (14.0, 'lead', 'ลอยตัวค่าเงินบาท', 170),
          (16.17, 'lead', 'แรงสั่นสะเทือน', 170), (16.5, 'gold', 'อย่างรุนแรง', 290),
          (20.87, 'gold', 'ธุรกิจล้ม', 290), (23.38, 'pill', 'ผู้คนตกงาน', 420), (25.38, 'lead', 'ความเชื่อมั่นลดลง', 170),
          (29.22, 'lead', 'รัฐบาลเผชิญ', 170), (29.6, 'gold', 'แรงกดดัน', 290), (33.13, 'pill', 'เสียงวิพากษ์วิจารณ์', 420),
          (37.8, 'lead', 'สุดท้าย...', 170), (39.77, 'gold', '6 พ.ย. 2540', 290),
          (43.51, 'gold', 'ลาออก', 290), (44.2, 'pill', 'จากตำแหน่งนายกรัฐมนตรี', 420)]),
 'S08': dict(
  shots=[('34', 0.0, (1.0, 1.1, 0, -20)), ('35', 12.71, (1.0, 1.12, 0, -30)), ('23', 19.68, (1.12, 1.0, 0, 0)), ('36', 29.15, (1.0, 1.12, 0, -30)), ('06', 35.13, (1.0, 1.2, 0, -40))],
  titles=[(1.6, 'pill', 'ผู้บัญชาการทหารบก', 300), (5.26, 'pill', 'นายกรัฐมนตรี', 420), (10.34, 'gold', 'ชวลิต ยงใจยุทธ', 170),
          (14.0, 'lead', 'ชีวิตที่มีทั้ง', 170), (16.2, 'gold', 'จุดสูงสุด', 290), (17.0, 'pill', 'และจุดตกต่ำ', 420),
          (21.2, 'lead', 'ประวัติศาสตร์', 170), (21.6, 'gold', 'จดจำ', 290),
          (29.5, 'lead', 'วันที่ยากลำบากที่สุด', 170), (32.69, 'gold', 'ตัดสินใจอย่างไร?', 290),
          (35.43, 'lead', 'ชายผู้เคยอยู่บนจุดสูงสุดของอำนาจ', 170), (37.1, 'gold', 'บิ๊กจิ๋ว', 300), (39.0, 'pill', 'พลเอกชวลิต ยงใจยุทธ', 450)]),
}
SC = SCENES[S]
sys.path.insert(0, PROJ)
plan = json.loads(subprocess.check_output(['node', '-e', f"""import('{PROJ}/plans.js').then(m=>{{const fs=require('fs');const TL=m.makePlan('{S}',JSON.parse(fs.readFileSync('{PROJ}/align/{S}.json')));process.stdout.write(JSON.stringify({{dur:TL.DUR,cues:TL.cues}}))}})"""]))
DUR = plan['dur']; N = int(DUR * FPS)
ONLY = [float(a) for a in sys.argv[3:]]   # optional: only write stills at these times (preview)

def F(n, s): return ImageFont.truetype(os.path.join(FONTS, n), s)
FL, FG, FP, FS = F('Kanit-SemiBold.ttf', 58), F('Kanit-Bold.ttf', 132), F('Kanit-SemiBold.ttf', 50), F('Kanit-SemiBold.ttf', 50)

def title_img(kind, text):
    """Pre-render one title element as an RGBA sprite."""
    if kind == 'lead':
        f = FL; w = int(FL.getlength(text)) + 60; im = Image.new('RGBA', (w, 110)); d = ImageDraw.Draw(im)
        d.text((w / 2, 55), text, font=f, fill=(255, 255, 255), anchor='mm', stroke_width=8, stroke_fill=(96, 10, 16)); return im
    if kind == 'gold':
        w = int(FG.getlength(text)) + 80; im = Image.new('RGBA', (w, 220)); d = ImageDraw.Draw(im)
        d.text((w / 2 + 4, 116), text, font=FG, fill=(40, 0, 0, 160), anchor='mm', stroke_width=14, stroke_fill=(40, 0, 0, 160))   # drop shadow
        d.text((w / 2, 110), text, font=FG, fill=(0, 0, 0), anchor='mm', stroke_width=12, stroke_fill=(118, 12, 18))
        m = Image.new('L', im.size); ImageDraw.Draw(m).text((w / 2, 110), text, font=FG, fill=255, anchor='mm')
        g = Image.new('RGBA', im.size); gd = ImageDraw.Draw(g)
        for y in range(im.height):
            k = min(1, max(0, (y - 40) / 140)); gd.line((0, y, w, y), fill=(255, int(244 - 70 * k), int(160 - 120 * k), 255))
        im.paste(g, (0, 0), m)
        d.line((w / 2 - 170, 205, w / 2 + 170, 205), fill=(240, 196, 90), width=6); return im
    w = int(FP.getlength(text)) + 70; im = Image.new('RGBA', (w + 10, 110)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((5, 8, w + 5, 102), 20, fill=(176, 22, 30), outline=(244, 200, 96), width=5)
    d.text((w / 2 + 5, 55), text, font=FP, fill=(255, 250, 238), anchor='mm'); return im

TITLES = [(t, title_img(k, s), y) for t, k, s, y in SC['titles']]
# a title stays until the next shot starts (titles belong to their shot)
starts = [s[1] for s in SC['shots']] + [DUR + 1]
def shot_end(t): return min(s for s in starts if s > t)

def sub_img(text):
    lines = [text]
    if FS.getlength(text) > 940:   # two lines, broken at the Thai word boundary nearest the middle
        from pythainlp.tokenize import word_tokenize
        ws = word_tokenize(text, keep_whitespace=True); best = None
        for k in range(1, len(ws)):
            a, b = ''.join(ws[:k]).strip(), ''.join(ws[k:]).strip(); sc = max(FS.getlength(a), FS.getlength(b))
            if best is None or sc < best[0]: best = (sc, a, b)
        lines = [best[1], best[2]]
    im = Image.new('RGBA', (W, 80 * len(lines) + 30)); d = ImageDraw.Draw(im)
    for j, L in enumerate(lines): d.text((W / 2, 50 + 78 * j), L.replace('\u00a0', ' '), font=FS, fill=(255, 255, 255), anchor='mm', stroke_width=7, stroke_fill=(20, 14, 10))
    return im
SUBS = [(c['t0'], c['t1'], sub_img(c['th'])) for c in plan['cues']]

PICS = {}
def pic(name):
    if name not in PICS:
        p = os.path.join(HERE, 'img', name + '.png'); im = Image.open(p).convert('RGB')
        PICS[name] = im.resize((int(W * 1.25), int(W * 1.25 * im.height / im.width)), Image.LANCZOS)
    return PICS[name]

def frame_of(i, t):
    s0, s1 = SC['shots'][i][1], (SC['shots'][i + 1][1] if i + 1 < len(SC['shots']) else DUR)
    z0, z1, dx, dy = SC['shots'][i][2]; k = (t - s0) / max(.1, s1 - s0); k = k * k * (3 - 2 * k)
    z = z0 + (z1 - z0) * k; src = pic(SC['shots'][i][0])
    cw, ch = src.width / 1.25 / z * 1.0, src.width / 1.25 * H / W / z
    cx, cy = src.width / 2 + dx * k, src.height / 2 + dy * k
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return src.resize((W, H), Image.BILINEAR, box=box)

random.seed(4); SPK = [(random.random() * W, random.random() * H, random.uniform(2, 6), random.uniform(.2, 1), random.random() * 6) for _ in range(70)]
def sparkles(d, t):
    for x, y, r, sp, ph in SPK:
        yy = (y - t * 40 * sp) % H; a = int(150 * (.5 + .5 * math.sin(t * 2 + ph)))
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 240, 190, a))

def pop(t, t0):
    """Pop-in scale/alpha for a title appearing at t0."""
    u = (t - t0) / .28
    if u <= 0: return None
    if u >= 1: return 1, 255
    s = 1 + .18 * math.sin(u * math.pi) * (1 - u) + (u - 1) * .25 * (1 - u)
    return max(.5, s), int(255 * min(1, u * 1.6))

ff = None if ONLY else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-i', os.path.join(PROJ, 'out', f'mix_{S}.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
                       '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
XF = .5
for n in ([int(x * FPS) for x in ONLY] or range(N)):
    t = n / FPS; i = max(j for j, s in enumerate(SC['shots']) if s[1] <= t)
    fr = frame_of(i, t)
    if i + 1 < len(SC['shots']) and t > SC['shots'][i + 1][1] - XF:   # dissolve into the next shot
        fr = Image.blend(fr, frame_of(i + 1, SC['shots'][i + 1][1]), (t - (SC['shots'][i + 1][1] - XF)) / XF)
    fr = fr.convert('RGBA'); ov = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(ov)
    top = Image.new('L', (W, H)); ImageDraw.Draw(top).rectangle((0, 0, W, 620), fill=70); top = top.filter(ImageFilter.GaussianBlur(120))
    fr = Image.composite(Image.new('RGBA', (W, H), (10, 6, 4, 255)), fr, top)
    sparkles(d, t); fr.alpha_composite(ov)
    for t0, im, y in TITLES:
        if t > shot_end(t0) - .05: continue
        p = pop(t, t0)
        if not p: continue
        s, a = p; sp = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
        if a < 255: sp.putalpha(sp.getchannel('A').point(lambda v: v * a // 255))
        fr.alpha_composite(sp, (int(W / 2 - sp.width / 2), int(y - sp.height / 2)))
    for t0, t1, im in SUBS:
        if t0 <= t < t1: fr.alpha_composite(im, (0, 1640 - im.height // 2))
    if t > DUR - 1.2: fr = Image.blend(fr, Image.new('RGBA', (W, H), (0, 0, 0, 255)), (t - (DUR - 1.2)) / 1.2)
    if ONLY: fr.convert('RGB').save(f'{OUT}_{t:05.2f}.jpg', quality=88); continue
    ff.stdin.write(fr.convert('RGB').tobytes())
if ff: ff.stdin.close(); ff.wait(); print('clip', OUT, f'{DUR:.1f}s')

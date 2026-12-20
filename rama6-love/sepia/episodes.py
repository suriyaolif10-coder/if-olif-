from PIL import Image, ImageDraw, ImageFont
import subprocess, sys
FT='/tmp/claude-0/s/958264823922/scratchpad/rama6-title/assets/fonts/'; V='/tmp/claude-0/s/958264823922/scratchpad/vfilm/'
def F(n,s): return ImageFont.truetype(FT+n,s)
OFF=[0,39.7,78.633,117.353,158.573,194.773,240.74,285.573,315.707,360.927,425.26]
T=['จุดจบที่เป็นจุดเริ่มต้น','กษัตริย์ผู้ยังไม่มีคู่ครอง','หญิงคนที่ 1 · พระคู่หมั้น','หญิงคนที่ 2 · ลักษมีลาวัณ','หัวใจที่ต้องแยกทาง','หญิงคนที่ 3 · พระสุจริตสุดา','หญิงคนที่ 4 · พระบรมราชินี','หญิงคนที่ 5 · พระนางเจ้าสุวัทนา','สองวันที่รอคอยมาทั้งชีวิต','ห้าสตรี หนึ่งบัลลังก์']
W,H=1080,1920; VY,VH=600,545
def header(i):
    im=Image.new('RGBA',(W,H),(18,12,8,95)); d=ImageDraw.Draw(im)
    f1=F('Chonburi.ttf',46); t1,t2='รักโศก','ของรัชกาลที่ 6'; wa=d.textlength(t1,font=f1); wb=d.textlength(t2,font=f1); x0=(W-wa-wb)/2
    d.text((x0,250),t1,font=f1,fill=(214,92,66),anchor='ls',stroke_width=2,stroke_fill=(30,18,10)); d.text((x0+wa,250),t2,font=f1,fill=(240,226,196),anchor='ls',stroke_width=2,stroke_fill=(30,18,10))
    fe=F('Kanit-SemiBold.ttf',56); ep=f'EP.{i+1}'; we=d.textlength(ep,font=fe)
    d.rounded_rectangle(((W-we)/2-34,300,(W+we)/2+34,384),20,fill=(150,30,22)); d.text((W/2,342),ep,font=fe,fill=(255,240,220),anchor='mm')
    ft=F('Chonburi.ttf',60 if len(T[i])<22 else 52); d.text((W/2,470),T[i],font=ft,fill=(250,236,206),anchor='mm',stroke_width=3,stroke_fill=(30,18,10))
    d.text((W/2,540),f'ตอนที่ {i+1} จาก 10',font=F('Taviraj.ttf',34),fill=(220,196,150),anchor='mm')
    d.rectangle((0,VY-4,W,VY-1),fill=(201,154,70)); d.rectangle((0,VY+VH+1,W,VY+VH+4),fill=(201,154,70))
    im.save(f'h{i+1}.png')
def nxt(i):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    if i<9: a='ตอนต่อไป »'; b=f'EP.{i+2}  {T[i+1]}'
    else: a='จบบริบูรณ์'; b='ขอบคุณที่ติดตามครบทั้ง 10 ตอน'
    fa=F('Kanit-SemiBold.ttf',44); fb=F('Kanit-SemiBold.ttf',42)
    wb=max(d.textlength(b,font=fb),d.textlength(a,font=fa))+90
    d.rounded_rectangle(((W-wb)/2,1460,(W+wb)/2,1640),28,fill=(20,12,8,225),outline=(201,154,70,255),width=3)
    d.text((W/2,1510),a,font=fa,fill=(232,170,80),anchor='mm'); d.text((W/2,1585),b,font=fb,fill=(250,238,214),anchor='mm')
    im.save(f'n{i+1}.png')
for i in range(10): header(i); nxt(i)
# outro: first 3 s of the vertical logo card, faded
subprocess.run(['ffmpeg','-v','error','-y','-ss','0.2','-t','3','-i','/tmp/claude-0/s/958264823922/scratchpad/outro/outro_v.mp4','-vf','fade=out:st=2.5:d=0.5','-af','afade=out:st=2.4:d=0.6,volume=-2dB','-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','outro3.mp4'],check=True)
only=[int(x) for x in sys.argv[1:]] or range(1,11)
for e in only:
    i=e-1; st=OFF[i]; du=OFF[i+1]-OFF[i]
    fg=(f"[0:v]split[a][b];[a]scale=-2:480,crop=270:480,boxblur=12:2,scale=1080:1920,eq=brightness=-0.08:saturation=0.6[bg];"
        f"[b]crop=1920:968:0:0,scale=1080:545[fg];[bg][1:v]overlay=0:0:shortest=1[bh];[bh][fg]overlay=0:600,"
        f"setpts=PTS+{st}/TB,subtitles={V}subs_v.ass:fontsdir={V},setpts=PTS-STARTPTS[sv];"
        f"[2:v]format=rgba,fade=in:st={du-3.4:.2f}:d=0.4:alpha=1[nx];[sv][nx]overlay=0:0:shortest=1,fps=30,format=yuv420p,setsar=1[v0];"
        f"[0:a]afade=out:st={du-0.25:.2f}:d=0.25[a0];[3:v]setsar=1[v1];[v0][a0][v1][3:a]concat=n=2:v=1:a=1[v][a]")
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(st),'-t',f'{du:.3f}','-i','/tmp/claude-0/s/958264823922/scratchpad/film_nt.mp4',
        '-loop','1','-t',f'{du:.3f}','-i',f'h{e}.png','-loop','1','-t',f'{du:.3f}','-i',f'n{e}.png','-i','outro3.mp4',
        '-filter_complex',fg,'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',
        f'EP{e:02d}.mp4'],check=True)
    print('done',e,flush=True)

import numpy as np, subprocess, sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D='/tmp/claude-0/s/958264823922/scratchpad/cn/'
SRC=sys.argv[1]; OUT=sys.argv[2]; PREVIEW=sys.argv[3:] 
W,H,FPS,DUR=1080,1920,30,21.6
ZC=lambda s: ImageFont.truetype(D+'zcool.ttf',s)
SC=lambda s: ImageFont.truetype(D+'notosc.ttf',s)
KB=lambda s: ImageFont.truetype('/root/.fonts/Kanit-Bold.ttf',s)
KS=lambda s: ImageFont.truetype('/root/.fonts/Kanit-SemiBold.ttf',s)
CH=list('祝你生日快乐'); PY=['zhù','nǐ','shēng','rì','kuài','lè']
LINES=[[6.15,6.33,6.67,7.27,7.75,8.30,8.95],[9.33,9.60,9.83,10.39,10.85,11.36,11.95],
       [12.38,12.55,12.88,13.33,13.87,14.75,15.15],[15.56,15.93,16.21,16.70,17.15,17.60,18.30]]
THAI=[(0.15,1.30,'สวัสดีค่ะ'),(1.30,3.50,'วันนี้วันเกิดน้องเดนะคะ'),(3.50,5.75,'จะมาร้องเพลงวันเกิดให้ตัวเองค่ะ'),(5.75,6.15,'เริ่มค่ะ!')]
def ease_back(x):
    x=max(0,min(1,x)); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def outlined(d,xy,txt,font,fill,stroke=(40,20,30),sw=8,anchor='mm'):
    d.text(xy,txt,font=font,fill=fill,stroke_width=sw,stroke_fill=stroke,anchor=anchor)
# pre-render char glyph images (white & gold) for wipe
FCH=ZC(128); FPY=SC(40)
def glyph(c,fill,stroke):
    im=Image.new('RGBA',(190,190),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((95,100),c,font=FCH,fill=fill,stroke_width=9,stroke_fill=stroke,anchor='mm'); return im
GW={c:glyph(c,(255,255,255,255),(60,30,50,255)) for c in CH}
GG={c:glyph(c,(255,214,70,255),(150,20,70,255)) for c in CH}
XS=[W/2+(i-2.5)*160 for i in range(6)]
random.seed(3)
CONF=[(random.uniform(0,W),random.uniform(-900,-20),random.uniform(140,330),random.uniform(-60,60),random.uniform(0,6.3),random.uniform(3,9),
       random.choice([(255,90,120),(255,210,60),(90,200,255),(140,230,120),(200,120,255),(255,150,60)])) for _ in range(140)]
def panel(img,box,alpha=150,r=46):
    ov=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.rounded_rectangle(box,r,fill=(30,15,35,alpha)); img.alpha_composite(ov)
def lyric(img,t,li):
    L=LINES[li]; t0=L[0]-0.45
    k=ease_back((t-t0)/0.35)
    y0=1560+(1-k)*80
    panel(img,(60,int(y0-170),W-60,int(y0+165)),int(150*min(1,(t-t0)/0.3)))
    d=ImageDraw.Draw(img)
    d.text((100,int(y0+125)),f'{li+1}/4',font=KS(30),fill=(255,220,150),anchor='lm')
    d.text((W-100,int(y0+125)),'♪',font=SC(40),fill=(255,214,70),anchor='rm')
    for i,c in enumerate(CH):
        s,e=L[i],L[i+1]
        p=0 if t<s else (1 if t>=e else (t-s)/(e-s))
        cur= s<=t<e
        bounce= -18*math.sin(math.pi*min(1,(t-s)/0.25)) if 0<=t-s<0.25 else 0
        x=int(XS[i]-95); y=int(y0-50-95+bounce)
        img.alpha_composite(GW[c],(x,y))
        if p>0:
            g=GG[c]; cw=int(190*min(1,p*1.0+0.0)) if p<1 else 190
            if cw>0: img.alpha_composite(g.crop((0,0,cw,190)),(x,y))
        col=(255,214,70) if p>0 else (230,230,240)
        d.text((XS[i],y0-112+bounce*.5),PY[i],font=FPY,fill=col,stroke_width=4,stroke_fill=(40,20,30),anchor='mm')
    outlined(d,(W/2,y0+110),'สุขสันต์วันเกิด',KS(46),(255,240,215),sw=5)
def thai_sub(img,t):
    for s,e,txt in THAI:
        if s<=t<e:
            a=min(1,(t-s)/0.15,(e-t)/0.12)
            k=ease_back((t-s)/0.25)
            d=ImageDraw.Draw(img)
            f=KB(64 if len(txt)<20 else 56)
            outlined(d,(W/2,1650+(1-k)*30),txt,f,(255,255,255,int(255*a)),stroke=(20,10,20),sw=10)
def title(img,t):
    if 0.2<t<6.0:
        a=min(1,(t-0.2)/0.4,(6.0-t)/0.4); k=ease_back((t-0.2)/0.5)
        ov=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
        f1=SC(48); f2=KB(46); t1='生日快乐歌'; t2='  ·  ร้องภาษาจีน'
        w1=d.textlength(t1,font=f1); w2=d.textlength(t2,font=f2); w=int(w1+w2+90); x0=(W-w)//2; y=150-int((1-k)*60)
        d.rounded_rectangle((x0,y,x0+w,y+110),55,fill=(255,236,190,int(235*a)),outline=(150,20,70,int(255*a)),width=5)
        d.text((x0+45,y+55),t1,font=f1,fill=(150,20,70,int(255*a)),anchor='lm')
        d.text((x0+45+w1,y+58),t2,font=f2,fill=(150,20,70,int(255*a)),anchor='lm')
        img.alpha_composite(ov)
def ending(img,t):
    te=18.35
    if t<te: return
    u=t-te
    ov=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    for (x,y,vy,vx,ph,sp,c) in CONF:
        yy=y+vy*u+60*u*u; xx=x+vx*u+25*math.sin(ph+u*sp*0.6)
        if -30<yy<H+30:
            ang=ph+u*sp; w2=12*abs(math.cos(ang))+3
            d.rectangle((xx-w2,yy-8,xx+w2,yy+8),fill=c+(235,))
    img.alpha_composite(ov)
    if u>0.15:
        k=ease_back((u-0.15)/0.45); d=ImageDraw.Draw(img)
        s=int(170*k) or 1
        outlined(d,(W/2,1430),'生日快乐！',ZC(s),(255,214,70),stroke=(150,20,70),sw=12)
    if u>0.55:
        a=min(1,(u-0.55)/0.4); d=ImageDraw.Draw(img)
        outlined(d,(W/2,1580),'shēngrì kuàilè',SC(52),(255,255,255,int(255*a)),sw=6)
        outlined(d,(W/2,1680),'สุขสันต์วันเกิดนะคะ',KB(66),(255,240,215,int(255*a)),sw=9)
def compose(frame,t):
    img=Image.fromarray(frame).convert('RGBA')
    if t>18.3:  # warm dim + slow zoom on freeze
        z=1+0.012*(t-18.3)
        if z>1:
            w2,h2=int(W*z),int(H*z); img=img.resize((w2,h2),Image.BICUBIC).crop(((w2-W)//2,(h2-H)//2,(w2-W)//2+W,(h2-H)//2+H))
        a=min(1,(t-18.3)/0.6)
        img.alpha_composite(Image.new('RGBA',img.size,(40,10,30,int(90*a))))
    # soft bottom gradient for legibility
    img.alpha_composite(GRAD)
    title(img,t); thai_sub(img,t)
    for li,L in enumerate(LINES):
        nxt=LINES[li+1][0]-0.45 if li<3 else 18.35
        if L[0]-0.45<=t<nxt: lyric(img,t,li)
    ending(img,t)
    return img.convert('RGB')
g=np.zeros((H,W,4),np.uint8); yy=np.arange(H)
al=np.clip((yy-1250)/670,0,1)**1.4*150; g[...,3]=al[:,None].astype(np.uint8); g[...,:3]=(20,8,20)
GRAD=Image.fromarray(g,'RGBA')
dec=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-vf',f'scale={W}:{H},fps={FPS},tpad=stop_mode=clone:stop_duration=3','-t',str(DUR),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
if PREVIEW:
    want=[float(x) for x in PREVIEW]; i=0
    while True:
        b=dec.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        t=i/FPS
        for w in want:
            if abs(t-w)<0.5/FPS: compose(np.frombuffer(b,np.uint8).reshape(H,W,3),t).resize((540,960)).save(f'{OUT}_{w:05.2f}.jpg',quality=85)
        i+=1
    sys.exit()
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',D+'mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
i=0
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    enc.stdin.write(compose(np.frombuffer(b,np.uint8).reshape(H,W,3),i/FPS).tobytes()); i+=1
enc.stdin.close(); enc.wait(); print('frames',i)

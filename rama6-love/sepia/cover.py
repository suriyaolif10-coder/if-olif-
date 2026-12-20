from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
import numpy as np, sys
PH='/home/user/if-olif-/rama6-love/sepia/photos/'; FT='/tmp/claude-0/s/958264823922/scratchpad/rama6-title/assets/fonts/'
LOGO=Image.open('/root/.claude/uploads/f6d6bf6b-21ef-5524-9ba3-6797addc0298/d1a89da1-image.jpg').convert('RGB').crop((95,280,1120,615))
def F(n,s): return ImageFont.truetype(FT+n,s)
def paper(W,H):
    p=Image.open('/tmp/claude-0/s/958264823922/scratchpad/rama6-title/assets/paper.jpg').convert('RGB')
    p=ImageOps.fit(p,(W,H)); a=np.asarray(p,np.float32)
    yy,xx=np.mgrid[0:H,0:W]; d=np.sqrt(((xx-W/2)/(W*.6))**2+((yy-H/2)/(H*.6))**2); a*=np.clip(1-.45*d**2,.35,1)[...,None]
    return Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA')
def fade_portrait(im,w,h,side):
    im=ImageOps.fit(im,(w,h),centering=(0.5,0.2)).convert('RGBA'); m=np.ones((h,w),np.float32)
    x=np.linspace(0,1,w)
    if side=='left': m*=np.clip(x/0.35,0,1)[None,:]
    if side=='bottom': m*=(np.clip((1-np.linspace(0,1,h))/0.3,0,1)*np.clip(np.linspace(0,1,h)/0.12,0,1))[:,None]
    m*=np.clip((1-np.linspace(0,1,h))/0.12,0,1)[:,None] if side=='left' else 1
    im.putalpha(Image.fromarray((m*255).astype(np.uint8))); return im
def print_(key,h,rot):
    im=Image.open(PH+key+'.jpg').convert('RGB'); w=int(h*im.width/im.height); im=im.resize((w,h),Image.LANCZOS)
    b=int(h*.05); card=Image.new('RGBA',(w+2*b,h+2*b),(236,229,210,255)); card.paste(im,(b,b))
    ImageDraw.Draw(card).rectangle((0,0,card.width-1,card.height-1),outline=(90,70,50,255),width=2)
    sh=Image.new('RGBA',(card.width+60,card.height+60),(0,0,0,0)); sh.paste(Image.new('RGBA',card.size,(20,12,6,150)),(36,40)); sh=sh.filter(ImageFilter.GaussianBlur(12))
    sh.alpha_composite(card,(20,20)); return sh.rotate(rot,expand=True,resample=Image.BICUBIC)
def text(d,xy,t,f,fill,sw=0,sf=None,anchor='la'): d.text(xy,t,font=f,fill=fill,stroke_width=sw,stroke_fill=sf,anchor=anchor)
def logo(img,x,y,w):
    l=LOGO.resize((w,int(w*LOGO.height/LOGO.width)),Image.LANCZOS); m=Image.new('L',l.size,0); ImageDraw.Draw(m).rounded_rectangle((3,3,l.width-3,l.height-3),int(l.height*.13),fill=255); img.paste(l,(x,y),m)
def horiz():
    W,H=1920,1080; img=paper(W,H)
    k=fade_portrait(Image.open(PH+'k1.jpg'),820,1080,'left'); img.alpha_composite(k,(W-820,0))
    # dark wash left for text
    g=np.zeros((H,W,4),np.uint8); g[...,:3]=(28,18,10); g[...,3]=(np.clip(1-np.linspace(0,1,W)/0.62,0,1)**1.3*120).astype(np.uint8)[None,:]
    img.alpha_composite(Image.fromarray(g))
    d=ImageDraw.Draw(img)
    logo(img,70,60,360)
    text(d,(80,245),'สารคดีเชิงละคร',F('Taviraj.ttf',46),(244,220,166),sw=3,sf=(28,14,8))
    text(d,(70,300),'รักโศก',F('Chonburi.ttf',230),(206,58,40),sw=8,sf=(28,14,8))
    text(d,(80,560),'ของรัชกาลที่ 6',F('Chonburi.ttf',130),(250,238,212),sw=7,sf=(28,14,8))
    # label
    f=F('Kanit-SemiBold.ttf',54); t='ห้าสตรี · หนึ่งบัลลังก์'; tw=d.textlength(t,font=f)
    d.rounded_rectangle((80,745,80+tw+60,830),18,fill=(150,30,22)); text(d,(110,787),t,f,(255,240,220),anchor='lm')
    ps=[print_(kk,165,r) for kk,r in zip(['w1','w2','w3','w4','w5a'],[-6,4,-3,5,-4])]
    x=60
    for p in ps: img.alpha_composite(p,(x,872)); x+=p.width-30
    return img.convert('RGB')
def vert():
    W,H=1080,1920; img=paper(W,H)
    k=fade_portrait(Image.open(PH+'k1.jpg'),1080,1100,'bottom'); img.alpha_composite(k,(0,140))
    g=np.zeros((H,W,4),np.uint8); g[...,:3]=(28,18,10); yy=np.linspace(0,1,H); g[...,3]=(np.clip((yy-0.45)/0.25,0,1)*150).astype(np.uint8)[:,None]
    img.alpha_composite(Image.fromarray(g)); d=ImageDraw.Draw(img)
    logo(img,(W-420)//2,50,420)
    text(d,(W/2,1052),'สารคดีเชิงละคร',F('Taviraj.ttf',48),(250,226,170),sw=4,sf=(28,14,8),anchor='ma')
    text(d,(W/2,1110),'รักโศก',F('Chonburi.ttf',210),(206,58,40),sw=8,sf=(28,14,8),anchor='ma')
    text(d,(W/2,1355),'ของรัชกาลที่ 6',F('Chonburi.ttf',118),(250,238,212),sw=7,sf=(28,14,8),anchor='ma')
    f=F('Kanit-SemiBold.ttf',52); t='ห้าสตรี · หนึ่งบัลลังก์'; tw=d.textlength(t,font=f)
    d.rounded_rectangle(((W-tw)/2-30,1520,(W+tw)/2+30,1600),18,fill=(150,30,22)); text(d,(W/2,1560),t,f,(255,240,220),anchor='mm')
    xs=[0,210,420,630,840]
    for i,(kk,r) in enumerate(zip(['w1','w2','w3','w4','w5a'],[-6,4,-3,5,-4])):
        p=print_(kk,215,r); img.alpha_composite(p,(xs[i]+ (200-p.width)//2+10,1640))
    return img.convert('RGB')
horiz().save('cover_16x9.jpg',quality=92); vert().save('cover_9x16.jpg',quality=92)

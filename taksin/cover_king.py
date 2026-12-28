"""Covers with the user's supplied portrait (img/king.webp, not in git) -> cover_fb.jpg 1640x720, cover_1x1.jpg.
The artist's credit mark is carried over beside the picture."""
import film as r, numpy as np
from puppet import *
from PIL import Image,ImageDraw,ImageFilter
K=Image.open(f'{r.HERE}/img/king.webp').convert('RGB'); print(K.size); q=K.width/1296; cut=lambda *b:K.crop([int(v*q) for v in b])
CR=cut(22,1512,204,1604); m=np.asarray(CR.convert('L')).astype(float); m=np.clip((m-105)/90,0,1)*230; CRED=Image.new('RGBA',CR.size,(255,236,205,0)); CRED.putalpha(Image.fromarray(m.astype(np.uint8)))
L0=Image.open(f'{r.HERE}/../garuda/img/logo.jpg').convert('RGB'); s=L0.width/1200; L0=L0.crop([int(v*s) for v in (105,290,1115,606)])
def logo(im,cx,y,w):
    L=L0.resize((w,int(w*L0.height/L0.width)),Image.LANCZOS); k=Image.new('L',(L.width*4,L.height*4)); ImageDraw.Draw(k).rounded_rectangle((0,0,k.width-1,k.height-1),w*.9/4*1,fill=255); im.paste(L,(cx-w//2,y),k.resize(L.size,Image.LANCZOS))
def put(im,cx,t,f,col,y,sw):
    for g,dy in((r.text(t,f,(20,4,6),(20,4,6),sw+4).filter(ImageFilter.GaussianBlur(8)),7),(r.text(t,f,col,(58,12,16),sw),0)): 
        b=g.getbbox(); im.alpha_composite(g.crop((b[0],0,b[2],g.height)),(cx-540+b[0],y-g.height//2+dy))
G,Wt,Y=(250,204,92),(255,250,236),(255,222,150); ss_=lambda v:v*v*(3-2*v)
# wide page cover: key content in x 180-1460, y 48-672
W,H=1640,720; S=skia.Surface(W,H); c=S.getCanvas()
c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(0,H)],[skia.Color(*v) for v in((34,12,14),(104,34,22),(206,104,40))],[0,.55,1]))); glow(c,1100,560,620,(255,160,70),.35)
for k in(-300,560,1200):
    for f,x,z in r.AYU: f(c,k+x*.8,676,z*.55,(58,18,22))
c.drawRect(skia.Rect.MakeLTRB(0,674,W,H),P((24,8,12))); [flame(c,x,676,32,70,i*.7,i*4) for i,x in enumerate((860,1010,1190,1540))]; r.embers(c,3,60)
b=S.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3].astype(np.float32); b*=np.tile(r.TEX,(1,2,1))[:H,:W]
z=.60; P0=cut(0,0,1296,H/z).resize((int(1296*z),H),Image.LANCZOS); a=np.ones(P0.width); n=np.arange(P0.width); a=ss_(np.clip(n/110,0,1))*ss_(np.clip((P0.width-n)/170,0,1)); x0=40
b[:,x0:x0+P0.width]=b[:,x0:x0+P0.width]*(1-a[None,:,None])+np.asarray(P0,np.float32)*a[None,:,None]
im=Image.fromarray(np.clip(b,0,255).astype(np.uint8)).convert('RGBA'); CX=1120
put(im,CX,'พระเจ้าตาก',r.F('Bold',140),G,200,13); put(im,CX,'ทุบหม้อข้าว กู้แผ่นดิน',r.F('Bold',66),Wt,344,9); put(im,CX,'๒๘ ธันวาคม วันสมเด็จพระเจ้าตากสินมหาราช',r.F('SemiBold',32),Y,432,6); logo(im,CX,520,250)
g=CRED.resize((150,int(150*CRED.height/CRED.width)),Image.LANCZOS); im.alpha_composite(g,(1300,594)); im.convert('RGB').save(f'{r.HERE}/cover_fb.jpg',quality=95)
# square clip cover
b=np.asarray(cut(0,40,1296,1336).resize((1080,1080),Image.LANCZOS),np.float32); d=ss_(np.clip((np.arange(1080)-560)/300,0,1))[:,None,None]*.9; b=b*(1-d)+np.array([28,8,10])*d
im=Image.fromarray(b.astype(np.uint8)).convert('RGBA'); put(im,540,'พระเจ้าตาก',r.F('Bold',176),G,738,15); put(im,540,'ทุบหม้อข้าว กู้แผ่นดิน',r.F('Bold',82),Wt,892,10); logo(im,540,966,270)
g=CRED.resize((170,int(170*CRED.height/CRED.width)),Image.LANCZOS); im.alpha_composite(g,(24,980)); im.convert('RGB').save(f'{r.HERE}/cover_1x1.jpg',quality=95)

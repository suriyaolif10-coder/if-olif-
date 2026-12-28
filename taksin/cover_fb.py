"""Facebook page cover 1640x720 -> cover_fb.jpg. Key content stays in x 180-1460, y 48-672 (phone and desktop crops)."""
import film as r, numpy as np
from puppet import *
from PIL import Image,ImageDraw,ImageFilter
W,H=1640,720; S=skia.Surface(W,H); c=S.getCanvas()
c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(0,H)],[skia.Color(*q) for q in((26,8,20),(140,34,30),(246,140,56))],[0,.5,.95])))
glow(c,480,320,640,(255,170,80),.6); c.drawCircle(480,320,236,P((255,210,128)))
[r.cloud(c,60+i*330,150+100*(i%3),400,(120,34,36),.5,i+3) for i in range(6)]; r.birds(c,2.1,5,560,130,(60,16,24),0)
for k in(-300,560,1200):
    for f,x,s in r.AYU: f(c,k+x*.8,640,s*.55,(74,20,28))
[flame(c,x,640,34,76,i*.7,i*4) for i,x in enumerate((70,210,760,930,1120,1330,1560))]
r.light('ffe2a0',.12,(1.7,-1.5)); c.drawPath(path([(-50,800),(-50,640),('q',240,560,480,562),('q',760,566,1000,632),('q',1300,668,1700,650),(1700,800)]),P((22,8,16)))
horse(c,470,580,1.55,0,.2,rear=30,t=.6,rider=r.rider(.4,172,168)); r.embers(c,3,70)
b=S.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3].astype(np.float32); d=np.clip((np.arange(W)-640)/320,0,1)[None,:,None]*.5; b=b*(1-d)+np.array([30,8,12])*d
tx=np.tile(r.TEX,(1,2,1))[:H,:W]; im=Image.fromarray(np.clip(b*tx,0,255).astype(np.uint8)).convert('RGBA'); CX=1085
def put(t,f,col,y,sw):
    for g,dy in((r.text(t,f,(20,4,6),(20,4,6),sw+4).filter(ImageFilter.GaussianBlur(8)),7),(r.text(t,f,col,(58,12,16),sw),0)): im.alpha_composite(g,(CX-540,y-g.height//2+dy))
put('พระเจ้าตาก',r.F('Bold',150),(250,204,92),325,13); put('ทุบหม้อข้าว กู้แผ่นดิน',r.F('Bold',70),(255,250,236),468,9); put('๒๘ ธันวาคม วันสมเด็จพระเจ้าตากสินมหาราช',r.F('SemiBold',34),(255,222,150),555,6)
L=Image.open(f'{r.HERE}/../garuda/img/logo.jpg').convert('RGB'); s=L.width/1200; L=L.crop([int(v*s) for v in (105,290,1115,606)]); L=L.resize((250,int(250*L.height/L.width)),Image.LANCZOS)
k=Image.new('L',(L.width*4,L.height*4)); ImageDraw.Draw(k).rounded_rectangle((0,0,k.width-1,k.height-1),56,fill=255); im.paste(L,(CX-125,105),k.resize(L.size,Image.LANCZOS)); im.convert('RGB').save(f'{r.HERE}/cover_fb.jpg',quality=95)

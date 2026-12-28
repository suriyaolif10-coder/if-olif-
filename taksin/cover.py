"""Square cover -> cover_1x1.jpg"""
import film as r, numpy as np
from puppet import *
from PIL import Image,ImageDraw,ImageFilter
W=1080; c=r.SURF.getCanvas(); r.sky(c,[(26,8,20),(140,34,30),(246,140,56)],[0,.5,.85]); glow(c,560,400,680,(255,170,80),.6); c.drawCircle(560,390,320,P((255,210,128)))
[r.cloud(c,120+i*300,210+130*(i%3),420,(120,34,36),.5,i+3) for i in range(4)]; r.birds(c,2.1,5,720,150,(60,16,24),0)
for f,x,s in r.AYU: f(c,x,742,s*.7,(74,20,28))
[flame(c,x,742,40,90,i*.7,i*4) for i,x in enumerate((60,200,900,1010))]; r.light('ffe2a0',.12,(1.7,-1.5)); c.drawPath(path([(-300,1300),(-300,800),('q',300,690,560,700),('q',860,710,1400,830),(1400,1300)]),P((22,8,16)))
horse(c,545,722,2.05,0,.2,rear=30,t=.6,rider=r.rider(.4,172,168)); r.embers(c,3,70)
b=r.SURF.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3].astype(np.float32); d=np.clip((np.arange(W)-640)/260,0,1)[:,None,None]*.85; b=b*(1-d)+np.array([30,8,12])*d; im=Image.fromarray(np.clip(b*r.TEX,0,255).astype(np.uint8)).convert('RGBA')
def put(t,f,col,y,sw):
    s=r.text(t,f,(20,4,6),(20,4,6),sw+4).filter(ImageFilter.GaussianBlur(9)); im.alpha_composite(s,(0,y-s.height//2+8)); s=r.text(t,f,col,(58,12,16),sw); im.alpha_composite(s,(0,y-s.height//2))
put('พระเจ้าตาก',r.F('Bold',186),(250,204,92),800,15); put('ทุบหม้อข้าว กู้แผ่นดิน',r.F('Bold',88),(255,250,236),972,11)
L=Image.open(f'{r.HERE}/../garuda/img/logo.jpg').convert('RGB'); s=L.width/1200; L=L.crop([int(v*s) for v in (105,290,1115,606)]); L=L.resize((270,int(270*L.height/L.width)),Image.LANCZOS)
k=Image.new('L',(L.width*4,L.height*4)); ImageDraw.Draw(k).rounded_rectangle((0,0,k.width-1,k.height-1),60,fill=255); im.paste(L,(32,32),k.resize(L.size,Image.LANCZOS)); im.convert('RGB').save(f'{r.HERE}/cover_1x1.jpg',quality=95)

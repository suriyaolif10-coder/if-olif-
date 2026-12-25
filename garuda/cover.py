"""Square cover -> cover_isan_1x1.jpg"""
import numpy as np, cv2, motion as m, render as r
from PIL import Image, ImageDraw, ImageFilter
W=1080; X0,Y0,SZ=60,330,1416                       # crop of the picture
crop=lambda n: cv2.resize(m.lay(n)[Y0:Y0+SZ,X0:X0+SZ],(W,W),interpolation=cv2.INTER_AREA).astype(np.float32)
b=crop('s01_bg'); yy,xx=np.mgrid[0:W,0:W]
g=np.exp(-(((xx-540)/400)**2+((yy-400)/380)**2))[...,None]; b=b*(.72+.35*g)+g*np.array([150,96,30])
f=crop('s01_fg'); a=f[...,3:]/255
rim=cv2.GaussianBlur(a[...,0],(0,0),14)[...,None]; b=b+rim*np.array([150,105,40])*.8
b=b*(1-a)+f[...,:3]*1.03
d=np.clip((yy-600)/330,0,1)[...,None]*.88; b=b*(1-d)+np.array([38,10,14])*d
im=Image.fromarray(np.clip(b,0,255).astype(np.uint8)).convert('RGBA')
def put(t,f,col,y,sw):
    s=r.text(t,f,(20,4,6),(20,4,6),sw+4).filter(ImageFilter.GaussianBlur(9)); im.alpha_composite(s,(0,y-s.height//2+8))
    s=r.text(t,f,col,(58,12,16),sw); im.alpha_composite(s,(0,y-s.height//2))
put('พญาครุฑ',r.F('Bold',232),(250,200,88),770,16)
put('บุกสวรรค์ผู้เดียว เพื่อแม่',r.F('Bold',80),(255,250,236),965,11)
L=Image.open('img/logo.jpg').convert('RGB'); s=L.width/1200; L=L.crop([int(v*s) for v in (105,290,1115,606)]); L=L.resize((300,int(300*L.height/L.width)),Image.LANCZOS)
k=Image.new('L',(L.width*4,L.height*4)); ImageDraw.Draw(k).rounded_rectangle((0,0,k.width-1,k.height-1),60,fill=255); im.paste(L,(36,36),k.resize(L.size,Image.LANCZOS))
im.convert('RGB').save('cover_isan_1x1.jpg',quality=94)

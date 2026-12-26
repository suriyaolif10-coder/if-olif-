"""Square cover -> cover_1x1.jpg"""
import numpy as np, cv2, film as r
from PIL import Image, ImageDraw, ImageFilter
W=1080; X0,Y0,SZ=380,215,1300
b=cv2.cvtColor(cv2.imread(f'{r.HERE}/img/s01.jpg'),cv2.COLOR_BGR2RGB); q=b.shape[0]/2048
b=cv2.resize(b[int(Y0*q):int((Y0+SZ)*q),int(X0*q):int((X0+SZ)*q)],(W,W),interpolation=cv2.INTER_AREA).astype(np.float32)
yy,xx=np.mgrid[0:W,0:W]; g=np.exp(-(((xx-540)/430)**2+((yy-330)/400)**2))[...,None]; b=(b-128)*1.08+128; b=b*(.70+.38*g)+g*np.array([34,20,4])
d=np.clip((yy-600)/300,0,1)[...,None]*.9; b=b*(1-d)+np.array([38,10,14])*d
im=Image.fromarray(np.clip(b,0,255).astype(np.uint8)).convert('RGBA')
def put(t,f,col,y,sw):
    s=r.text(t,f,(20,4,6),(20,4,6),sw+4).filter(ImageFilter.GaussianBlur(9)); im.alpha_composite(s,(0,y-s.height//2+8))
    s=r.text(t,f,col,(58,12,16),sw); im.alpha_composite(s,(0,y-s.height//2))
put('พญาคันคาก',r.F('Bold',184),(250,200,88),785,15)
put('คางคกผู้กล้ารบกับฟ้า',r.F('Bold',88),(255,250,236),965,11)
L=Image.open(f'{r.HERE}/../garuda/img/logo.jpg').convert('RGB'); s=L.width/1200; L=L.crop([int(v*s) for v in (105,290,1115,606)]); L=L.resize((270,int(270*L.height/L.width)),Image.LANCZOS)
k=Image.new('L',(L.width*4,L.height*4)); ImageDraw.Draw(k).rounded_rectangle((0,0,k.width-1,k.height-1),60,fill=255); im.paste(L,(32,32),k.resize(L.size,Image.LANCZOS))
im.convert('RGB').save(f'{r.HERE}/cover_1x1.jpg',quality=95)

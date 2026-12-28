"""Sign-off card with the user's logo (4.5 s): python3 outro.py OUT.mp4"""
import sys,math,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFilter
W,H,N=1080,1920,135; L=Image.open('img/logo.jpg').convert('RGB').crop((105,290,1116,607)); k=Image.new('L',(L.width*4,L.height*4)); ImageDraw.Draw(k).rounded_rectangle((2,2,k.width-5,k.height-5),200,fill=255); k=k.resize(L.size,Image.LANCZOS); L.putalpha(k)
yy,xx=np.mgrid[0:H,0:W]; d=np.hypot(xx-540,(yy-900))/900; g=np.clip(1-d,0,1)[...,None]**1.6; BG=np.array([4,14,30])+g*np.array([22,40,84])
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
for n in range(N):
    t=n/30; x=min(1,t/.55); e=1+2.4*(x-1)**3+1.4*(x-1)**2; s=max(.02,e)*(.92+.012*t); im=Image.fromarray(BG.astype(np.uint8)).convert('RGBA'); w,h=int(L.width*s),int(L.height*s); l=L.resize((w,h),Image.LANCZOS)
    u=(t-1.)/.8                                     # a glint crosses the logo once
    if 0<u<1:
        a=np.asarray(l).astype(np.float32); X,Y=np.meshgrid(np.arange(w),np.arange(h)); q=np.exp(-((X+Y*.5-(w+h)*u*1.1)/60)**2)[...,None]*110; a[...,:3]=np.clip(a[...,:3]+q,0,255); l=Image.fromarray(a.astype(np.uint8))
    if t>.1: sh=Image.new('RGBA',(w+120,h+120)); sh.paste((0,0,0,150),(60,60),l.getchannel('A')); sh=sh.filter(ImageFilter.GaussianBlur(22)); im.alpha_composite(sh,(540-w//2-60,900-h//2-42)) if w+120<=W else im.alpha_composite(sh.crop(((w+120-W)//2,0,(w+120-W)//2+W,h+120)),(0,900-h//2-42))
    im.alpha_composite(l,(540-w//2,900-h//2)); a=np.asarray(im.convert('RGB')).astype(np.float32)*min(1,t/.2,(N/30-t)/.4); ff.stdin.write(a.astype(np.uint8).tobytes())
ff.stdin.close(); sys.exit(ff.wait())

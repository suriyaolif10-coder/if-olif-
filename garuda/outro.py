"""Channel sign-off (4.5 s): host picture + logo (img/host.jpg, img/logo.jpg) -> outro.mp4;  'still' -> test.jpg"""
import sys, math, subprocess, wave, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H,FPS,D = 1080,1920,30,4.5
def rounded(im,r):
    m=Image.new('L',(im.width*3,im.height*3)); ImageDraw.Draw(m).rounded_rectangle((0,0,m.width-1,m.height-1),r*3,fill=255)
    im=im.convert('RGBA'); im.putalpha(m.resize(im.size,Image.LANCZOS)); return im
h=rounded(Image.open('img/host.jpg').convert('RGB').resize((800,800),Image.LANCZOS),64)
host=Image.new('RGBA',(832,832)); host.alpha_composite(rounded(Image.new('RGB',(832,832),(255,255,255)),80)); host.alpha_composite(h,(16,16))
L=Image.open('img/logo.jpg').convert('RGB'); s=L.width/1200
logo=rounded(L.crop([int(v*s) for v in (105,290,1115,606)]),int(50*s)); logo=logo.resize((960,int(960*logo.height/logo.width)),Image.LANCZOS)
yy,xx=np.mgrid[0:H,0:W]; g=np.exp(-(((xx-540)/620)**2+((yy-760)/760)**2))[...,None]
BG=Image.fromarray((np.array([4,14,32])*(1-g)+np.array([26,46,98])*g).astype(np.uint8)).convert('RGBA')
def back(u): u=min(1,max(0,u))-1; return 1+2.7*u**3+1.7*u*u
def put(fr,im,cx,cy,z):
    if z<=.02: return
    im=im.resize((int(im.width*z),int(im.height*z)),Image.BICUBIC); x,y=int(cx-im.width/2),int(cy-im.height/2)
    sh=Image.new('RGBA',(im.width+80,im.height+80)); sh.paste((0,0,0,150),(40,40),im.getchannel('A')); sh=sh.resize((sh.width//4,sh.height//4)).filter(ImageFilter.GaussianBlur(5)).resize(sh.size)
    fr.alpha_composite(sh,(max(0,x-40),y-22)) if x>=40 else None; fr.alpha_composite(im,(max(0,x),y))
def frame(t):
    fr=BG.copy()
    put(fr,host,540,720+6*math.sin(t*2),back((t-.15)/.5)*(1+.012*t))
    put(fr,logo,540,1350,back((t-.75)/.45))
    q=min(1,t/.3,(D-t)/.5); return Image.blend(Image.new('RGB',(W,H)),fr.convert('RGB'),max(0,q))
if sys.argv[1:]==['still']:
    c=Image.new('RGB',(4*362,640))
    for i,t in enumerate((.35,.95,2,4)): c.paste(frame(t).resize((360,640)),(i*362,0))
    c.save('test.jpg'); sys.exit()
SR=48000; a=np.zeros(int(D*SR)); rng=np.random.default_rng(1)
def add(t,x,g): i=int(t*SR); x=x[:len(a)-i]; a[i:i+len(x)]+=x*g
def pl(m,d): t=np.arange(int(d*SR))/SR; f=440*2**((m-69)/12); return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(2+1.6*k))/k for k in range(1,7))
def dr(f,d): t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(f*t+5*(1-np.exp(-t*18))))*np.exp(-t*5/d)
add(.2,dr(60,.8),.45); add(.8,dr(60,1.2),.5)
for i,m in enumerate((57,60,64,69)): add(.2+i*.14,pl(m,1.5),.2)
for m in (57,64,69,72,76,81): add(.8,pl(m,3.4),.13)
a[-SR//2:]*=np.linspace(1,0,SR//2); a=np.tanh(a); a*=.7/np.abs(a).max()
with wave.open('outro.wav','wb') as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.repeat(a[:,None],2,1)*32767).astype('<i2').tobytes())
ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -i outro.wav -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k outro.mp4'.split(),stdin=subprocess.PIPE)
for n in range(int(D*FPS)): ff.stdin.write(frame(n/FPS).tobytes())
ff.stdin.close(); ff.wait(); os.remove('outro.wav')

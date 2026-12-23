"""paper texture + original backing track (all synthesised here)"""
import numpy as np, wave
from PIL import Image, ImageFilter
r=np.random.default_rng(3)
f=np.asarray(Image.fromarray(r.integers(0,255,(960,540),np.uint8)).filter(ImageFilter.GaussianBlur(3)).resize((1080,1920),3),float)
n=r.normal(0,1,(1920,1080)); g=np.asarray(Image.fromarray(np.uint8(np.clip(128+n*40,0,255))).filter(ImageFilter.GaussianBlur(.7)),float)
v=238+(f-f.mean())*1.1+(g-g.mean())*.45
Image.fromarray(np.uint8(np.clip(np.stack([v+3,v,v-9],-1),0,255))).save('paper.png')
SR=44100;D=16.4;N=int(SR*D);x=np.zeros((N+SR*2,2));bpm=164.4/2*1.6;b=60/bpm
def add(t,s,p=0,v=1):
    i=int(t*SR)
    if i<N: s=s[:len(x)-i]; x[i:i+len(s),0]+=s*v*(1-p*.5); x[i:i+len(s),1]+=s*v*(1+p*.5)
T=lambda d:np.arange(int(d*SR))/SR
m=lambda k:440*2**((k-69)/12)
saw=lambda f,t:sum(np.sin(2*np.pi*f*h*t)/h for h in range(1,12))
def lp(s,w):return np.convolve(s,np.ones(w)/w,'same')
def power(k,d):
    t=T(d);s=saw(m(k),t)+saw(m(k+7)*1.002,t)+.7*saw(m(k+12)*.998,t);return lp(np.tanh(s*1.6),14)*np.minimum(1,t*200)*np.exp(-t*.9)*np.minimum(1,(d-t)*40)
def pluck(k,d=.6):
    p=int(SR/m(k));buf=r.uniform(-1,1,p);o=np.empty(int(d*SR))
    for i in range(len(o)): o[i]=buf[i%p];buf[i%p]=.497*(buf[i%p]+buf[(i+1)%p])
    return lp(o,3)
kick=lambda:(lambda t:np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))/2.2))*np.exp(-t*13))(T(.3))
sn=lambda:(lambda t:(r.normal(0,1,len(t))*.55+np.sin(2*np.pi*190*t)*.7)*np.exp(-t*19))(T(.25))
hat=lambda:(lambda t:np.diff(r.normal(0,1,len(t)),prepend=0)*np.exp(-t*60))(T(.08))
ch=[(45,57,60,64),(41,57,60,65),(48,55,60,64),(43,55,59,62)]
mel=[76,74,72,74,76,79,76,72, 74,72,71,67,72,74,76,79]
bar=4*b
for i in range(int(D/bar)+1):
    c=ch[i%4];t0=i*bar;big=4.5<=t0+.05
    for e in range(8): add(t0+e*b/2,pluck(c[1+[0,1,2,1,0,2,1,2][e]]+0,.7),(-1)**e*.5,.30 if not big else .2)
    if big:
        add(t0,power(c[0]-0,bar*.98),-.5,.055);add(t0+.012,power(c[0],bar*.98),.5,.055)
        for e in range(8):
            t=T(b/2);add(t0+e*b/2,np.tanh(2*np.sin(2*np.pi*m(c[0]-12)*t))*np.exp(-t*4),0,.2);add(t0+e*b/2,hat(),.3,.1)
        for q in (0,1.5,2):add(t0+q*b,kick(),0,.7)
        for q in (1,3):add(t0+q*b,sn(),0,.27)
        for q in range(4):add(t0+q*b,pluck(mel[(i*4+q)%16],.9),.2,.42)
    else: add(t0,kick(),0,.35)
x=x[:N];x=np.tanh(x*1.1);x*=.8/abs(x).max();x[-int(1.2*SR):]*=np.linspace(1,0,int(1.2*SR))[:,None]
w=wave.open('music.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())

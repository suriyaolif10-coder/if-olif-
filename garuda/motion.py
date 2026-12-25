"""Layered 2.5D motion on top of render.py: python3 motion.py seg T0 T1 OUT | still t..."""
import sys, math, subprocess, os, numpy as np, cv2
import render as r
from timeline import *
cv2.setNumThreads(1); W,H=1080,1920; LD=f'{HERE}/layers/'; T=lambda i,d=0:START[i]+d
C={}
def lay(n):
    if n not in C:
        im=cv2.cvtColor(cv2.imread(LD+n+'.png',-1),cv2.COLOR_BGRA2RGBA if not n.endswith(('bg','off')) else cv2.COLOR_BGR2RGB)
        if im.shape[2]==4: im=im.astype(np.float32); im[...,:3]*=im[...,3:]/255; im=im.astype(np.uint8)   # premultiplied
        C[n]=im
    return C[n]
OX,OY=np.meshgrid(np.arange(W,dtype=np.float32)-W/2+.5,np.arange(H,dtype=np.float32)-H/2+.5)
class Cam:
    """depth p: 0 = far, 1 = subject, 2 = foreground"""
    def __init__(s,k,t):
        S=r.S; a=S[k][0]; b=S[k+1][0]+.35 if k+1<len(S) else r.E1+.6; u=min(1,max(0,(t-a)/(b-a))); s.u=u; e=.5*u+.5*u*u*(3-2*u)
        s.cx,s.cy,s.z=(p+(q-p)*e for p,q in zip(S[k][2],S[k][3])); s.t=t; s.a=a; s.sw=math.sin((t-a)*.95-.9)*44; s.sh=0
    def xy(s,p):
        z=max(s.z,1.09)*(1+.13*(p-.3)*(s.u-.2)); ch=2752/z; k=ch/H; cw=W*k
        if cw>1536: k=1536/W; cw=1536; ch=H*k
        x=min(max(s.cx*1536,cw/2),1536-cw/2)+s.sw*(p-.25)+s.sh*math.sin(s.t*61); y=min(max(s.cy*2752,ch/2),2752-ch/2)+s.sh*math.sin(s.t*47)
        return OX*k+x, OY*k+y
def rm(im,x,y,far=False): return cv2.remap(im,x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101 if far else cv2.BORDER_CONSTANT)
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def bg(im,c,amp=15,fade=None,flow=1.):
    x,y=c.xy(0); t=c.t*flow; m=1 if fade is None else 1-ss((y-fade)/250)        # clouds roll: slow travelling waves
    dx=(np.sin(y/170+t*1.3)+.6*np.sin(y/83-x/300+t*1.9))*amp*m; dy=(np.sin(x/210-t*1.1)+.5*np.sin(x/97+y/260+t*1.6))*amp*.7*m
    return rm(im,x+dx,y+dy,True).astype(np.float32)
def over(b,f,lit=0,shadow=.32):
    if shadow:
        s=cv2.resize(f[...,3],(W//8,H//8),interpolation=cv2.INTER_AREA); s=cv2.GaussianBlur(s,(0,0),4); s=np.roll(s,(5,3),(0,1)); b*=1-cv2.resize(s,(W,H))[...,None]*(shadow/255)
    a=f[...,3:].astype(np.float32)/255; c=f[...,:3].astype(np.float32); c=c*(1+lit*.16)+lit*16*a; b*=1-a; b+=c; return b
def wings(im,c,x0,r0,span,A,sp=3.1,bob=16,p=1.,ylim=None,sides=(1,1),legs=None):
    x,y=c.xy(p); t=c.t; ph=t*sp; dx=x-x0; e=np.clip((np.abs(dx)-r0)/span,0,1.3)
    e=e*np.where(dx<0,sides[0],sides[1])
    if ylim is not None: e=e*(1-ss((y-ylim)/160))
    f=math.sin(ph)+.22*math.sin(2*ph+.6)
    yy=y+A*f*e**1.35+bob*math.sin(ph-1.2)-7*math.sin(ph*1.0-1.0)*e*np.sin(e*5)    # tips lag behind the shoulders
    xx=x+np.sign(dx)*e**1.2*A*.33*(1+math.cos(ph+.4)*.9)
    if legs: xx=xx+10*ss((y-legs)/300)*np.sin(t*1.8+y/210)
    return rm(im,xx,yy)
def front(b,im,c,y0,y1,p=2.):                       # cloud bank nearer than the figure
    x,y=c.xy(p); x=x+16*np.sin(y/190+c.t*1.1); y=y+12*np.sin(x/230-c.t*.9)
    a=ss((y-y0)/(y1-y0))[...,None].astype(np.float32); return b*(1-a)+rm(im,x,y,True)*a
def flick(t,ts): return min(1,max([math.exp(-(t-q)*5.5)*(.6+.4*math.cos((t-q)*38)) for q in ts if t>=q] or [0]))
rng=np.random.default_rng(4)
STREAK=[(rng.random()*W,rng.random()*H,rng.uniform(.5,1.6)) for _ in range(26)]
SPK=[(rng.uniform(0,6.283),rng.uniform(250,950),rng.uniform(3,8)) for _ in range(60)]
def s01(c):
    t=c.t; q=[c.a+d for d in(.12,.34,1.7,2.4,3.05,3.25,4.4,5.2,6.3)]; f=flick(t,q); g=max(f,.0)
    b=bg(lay('s01_off'),c,17)
    if g>.01: b+=(bg(lay('s01_bg'),c,17)-b)*g; b*=1+.28*g
    b=over(b,wings(lay('s01_fg'),c,770,215,470,105,2.9,legs=1450),f); return front(b,lay('s01_off'),c,1880,2120)
def s13(c):
    t=c.t; b=bg(lay('s13_bg'),c,20,2280,1.5)
    for x,y,v in STREAK:                            # rushing air
        Y=(y+t*1500*v)%(H+500)-250; X=x-(Y-H/2)*.35; cv2.line(b,(int(X),int(Y)),(int(X-60*v),int(Y+170*v)),(255,250,235),int(2+2*v),cv2.LINE_AA)
    return over(b,wings(lay('s13_fg'),c,900,190,400,120,5.2,20,ylim=1500,sides=(1,0),legs=1750))
def s14(c):
    t=c.t; hit=T(27,1.0); f=max(flick(t,[T(26,.1),T(26,1.2),T(26,2.3),hit,hit+.22,hit+.9,hit+1.6]),.12+.1*math.sin(t*31)); c.sh=16*math.exp(-3*(t-hit)) if t>=hit else 0
    b=bg(lay('s14_bg'),c,17); b*=1+.4*f
    x,y=c.xy(.55); o=9*math.sin(t*1.7); fl=ss((x-1290)/160)*ss((y-820)/60)*(1-ss((y-1060)/60))            # Indra + waving sash
    arm=ss((x-1180)/120)*(1-ss((y-560)/90)); b=over(b,rm(lay('s14_in'),x+arm*5*math.sin(t*3),y+o+fl*16*np.sin(x/45-t*7)+arm*14*math.sin(t*3)),f)
    b=over(b,wings(lay('s14_ga'),c,520,175,330,70,3.4,5,.9,ylim=2150),f)
    x,y=c.xy(.7); j=5*np.sin(y/37+t*53)+4*np.sin(y/19-t*71); bo=rm(lay('s14_bolt'),x+j,y+o*.5); gl=cv2.resize(cv2.GaussianBlur(cv2.resize(bo,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),7),(W,H)).astype(np.float32)
    b=over(b,bo,1.2*f+.3,0); b+=gl[...,:3]*(.35+1.3*f)
    if t>=hit:                                      # sparks fly from the impact
        x,y=c.xy(.9); k=x[0,1]-x[0,0]; ix,iy=(640-x[0,0])/k,(1610-y[0,0])/k; q=t-hit
        for a,v,s in SPK:
            z=1-q/1.3
            if z>0: X=ix+math.cos(a)*v*(1-math.exp(-2.5*q)); Y=iy+math.sin(a)*v*(1-math.exp(-2.5*q))+420*q*q; cv2.circle(b,(int(X),int(Y)),max(1,int(s*z*1.6)),(255,214,110),-1,cv2.LINE_AA)
    return b
def s15(c):
    t=c.t-c.a; x,y=c.xy(0); br=np.exp(-(((x-768)/420)**2+((y-560)/420)**2)); C15=lay('s15_bg'); m=1-br
    b=rm(C15,x+16*m*np.sin(y/170+t*1.2)-(x-768)*br*.012*math.sin(t*1.6),y+13*m*np.sin(x/200-t)+9*br*math.sin(t*1.6),True).astype(np.float32)
    x,y=c.xy(1.4); s=math.sin(t*2.1); fall=-1250*(1-min(1,t/2.6))**1.8+38*max(0,t-1.5); px,py=768+0+105*s*(1 if t<2.6 else .8),1390+fall-26*abs(s)
    a=.24*math.cos(t*2.1)+.05; X,Y=x-px,y-py; w=1+.10*math.sin(t*2.1+1)
    X,Y=(X*math.cos(a)+Y*math.sin(a))*w,-X*math.sin(a)+Y*math.cos(a); X=X+12*np.sin(Y/170+t*3)
    return over(b,rm(lay('s15_fe'),X+768,Y+1390),0,.4)
def s18(c):
    b=bg(lay('s18_bg'),c,14); b=over(b,wings(lay('s18_fg'),c,768,190,520,85,2.6,18,ylim=1950)); return front(b,lay('s18_bg'),c,2180,2330)
SC=dict(s01=s01,s13=s13,s14=s14,s15=s15,s18=s18); old=r.cam
def cam(k,t):
    f=SC.get(r.S[k][1])
    return old(k,t) if not f else r.Image.fromarray(np.clip(f(Cam(k,t)),0,255).astype(np.uint8))
r.cam=cam
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[float(x) for x in sys.argv[2:]]; c=r.Image.new('RGB',(6*362,(len(ts)+5)//6*640))
        for i,t in enumerate(ts): c.paste(r.frame(t).resize((360,640)),(i%6*362,i//6*640))
        c.save(f'{HERE}/test.jpg',quality=88)
    else:
        a,b=float(sys.argv[2]),float(sys.argv[3])
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-preset','fast','-crf','21','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for n in range(round(a*30),round(b*30)): ff.stdin.write(r.frame(n/30).tobytes())
        ff.stdin.close(); sys.exit(ff.wait())

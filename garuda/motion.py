"""Layered 2.5D motion on top of render.py: python3 motion.py seg T0 T1 OUT | still t..."""
import sys, math, subprocess, os, numpy as np, cv2
import render as r
from timeline import *
cv2.setNumThreads(1); W,H=1080,1080; LD=f'{HERE}/layers/'; T=lambda i,d=0:START[i]+d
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
        s.cx,s.cy,s.z=(p+(q-p)*e for p,q in zip(S[k][2],S[k][3])); s.t=t; s.a=a; s.n=S[k][1]; s.sw=math.sin((t-a)*.95-.9)*44; s.sh=0
    def xy(s,p):
        z=max(s.z,1.06)*(1+.13*(p-.3)*(s.u-.2)); cw=min(1536/z,1536); k=cw/W; ch=H*k; ym=2389 if s.n in('s04','s11') else 2752
        x=min(max(s.cx*1536,cw/2),1536-cw/2)+s.sw*(p-.25)+s.sh*math.sin(s.t*61); y=min(max(s.cy*2752,ch/2),ym-ch/2)+s.sh*math.sin(s.t*47)
        return OX*k+x, OY*k+y
def rm(im,x,y,far=False): return cv2.remap(im,x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101 if far else cv2.BORDER_CONSTANT)
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def bg(im,c,amp=15,fade=None,flow=1.):
    x,y=c.xy(0); t=c.t*flow; m=1 if fade is None else 1-ss((y-fade)/250)        # clouds roll: slow travelling waves
    dx=(np.sin(y/170+t*1.3)+.6*np.sin(y/83-x/300+t*1.9))*amp*m; dy=(np.sin(x/210-t*1.1)+.5*np.sin(x/97+y/260+t*1.6))*amp*.7*m
    return rm(im,x+dx,y+dy,True).astype(np.float32)
def over(b,f,lit=0,shadow=.32):
    if shadow:
        s=cv2.resize(f[...,3],(W//8,H//8),interpolation=cv2.INTER_AREA); s=cv2.GaussianBlur(s,(0,0),4); s=cv2.warpAffine(s,np.float32([[1,0,3],[0,1,5]]),(W//8,H//8)); b*=1-cv2.resize(s,(W,H))[...,None]*(shadow/255)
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
    x,y=c.xy(1.4); s=math.sin(t*2.1); fall=-1250*(1-min(1,t/2.6))**1.8+38*max(0,t-1.5); px,py=768+105*s*(1 if t<2.6 else .8),1250+fall-26*abs(s)
    a=.24*math.cos(t*2.1)+.05; X,Y=x-px,y-py; w=1+.10*math.sin(t*2.1+1)
    X,Y=(X*math.cos(a)+Y*math.sin(a))*w,-X*math.sin(a)+Y*math.cos(a); X=X+12*np.sin(Y/170+t*3)
    return over(b,rm(lay('s15_fe'),X+768,Y+1390),0,.4)
def s18(c):
    b=bg(lay('s18_bg'),c,14); b=over(b,wings(lay('s18_fg'),c,768,190,520,85,2.6,18,ylim=1950)); return front(b,lay('s18_bg'),c,2180,2330)
GY,GX=np.mgrid[0:H//8,0:W//8].astype(np.float32)*8+4
def glow(b,c,x0,y0,s,amp,col=(255,205,110),p=0):          # additive soft light at a picture position
    x,y=c.xy(p); k=x[0,1]-x[0,0]; X,Y=(x0-x[0,0])/k,(y0-y[0,0])/k; q=np.exp(-((GX-X)**2+(GY-Y)**2)/(2*(s/k)**2))*amp
    b+=cv2.resize(q,(W,H))[...,None]*np.array(col,np.float32); return b
def full(n,c,dx=0,dy=0,p=0):
    x,y=c.xy(p); dx=dx(x,y) if callable(dx) else dx; dy=dy(x,y) if callable(dy) else dy; return rm(lay(n),x+dx,y+dy,True).astype(np.float32)
def body(n,c,x0,y0,h,A=9,ph=0,p=1.,bob=0,extra=None):      # rooted at y0: sways and breathes, feet stay put
    x,y=c.xy(p); t=c.t; w=np.clip((y0-y)/h,0,1.2); br=math.sin(t*1.7+ph)
    X=x+A*math.sin(t*1.15+ph)*w**1.4-(x-x0)*.010*br*w; Y=y+5*br*w+bob
    if extra: X,Y=extra(x,y,X,Y)
    return rm(lay(n),X,Y)
def bump(x,y,x0,y0,sx,sy): return np.exp(-(((x-x0)/sx)**2+((y-y0)/sy)**2))
FL=[(rng.random()*W,rng.random()*H,rng.uniform(.6,1.4),rng.uniform(0,6.3)) for _ in range(16)]
def drift(b,c,col,edge,size=9,v=70):                        # leaves / petals
    t=c.t
    for x,y,s,ph in FL:
        X=(x+40*math.sin(t*1.1+ph)+t*22*s)%(W+60)-30; Y=(y+t*v*s)%(H+60)-30; a=math.degrees(ph+t*1.5*s); q=(max(2,int(size*s)),max(1,int(size*s*(.25+.35*abs(math.sin(t*1.7+ph))))))
        cv2.ellipse(b,((X,Y),(q[0]*2,q[1]*2),a),col,-1,cv2.LINE_AA); cv2.ellipse(b,((X,Y),(q[0]*2,q[1]*2),a),edge,1,cv2.LINE_AA)
    return b
def s02(c):
    t=c.t; m=lambda x,y:14*(1-bump(x,y,768,560,620,560)); b=full('s02_bg',c,lambda x,y:m(x,y)*(np.sin(y/170+t*1.3)+.6*np.sin(y/83-x/300+t*1.9)),lambda x,y:m(x,y)*.7*np.sin(x/210-t*1.1))
    b=glow(b,c,765,740,120,.34+.12*math.sin(t*2.6)); b=over(b,wings(lay('s02_ga'),c,768,150,560,85,3.6,18,legs=1950)); return front(b,lay('s02_bg'),c,2300,2470)
def s03(c):
    t=c.t; x,y=c.xy(.2); dx=x-768; e=np.clip((np.abs(dx)-250)/330,0,1.2)*(1-ss((y-1600)/160))*ss((y-560)/160); f=math.sin(t*2.4)
    br=bump(x,y,768,1150,330,420); hd=bump(x,y,740,560,260,330)
    b=rm(lay('s03_bg'),x+np.sign(dx)*e*16*(1+math.cos(t*2.4))-dx*br*.014*math.sin(t*1.7)+hd*9*math.sin(t*1.1),y+e*34*f+6*br*math.sin(t*1.7)+hd*5*math.sin(t*1.1+1),True).astype(np.float32)
    return glow(b,c,768,620,470,.10+.05*math.sin(t*1.9))
def s04(c):
    t=c.t; b=full('s04_bg',c,lambda x,y:(1-ss((y-650)/500))*(9*np.sin(y/150+x/240+t*1.3)+5*np.sin(x/70+t*2.1)),lambda x,y:(1-ss((y-650)/500))*6*np.sin(x/130+t*1.6)+4*bump(x,y,770,1430,190,260)*math.sin(t*1.5))
    b=over(b,body('s04_w1',c,330,2280,760,9,0,.7),0,.2); b=over(b,body('s04_w2',c,1210,2280,760,9,2.1,.7),0,.2); return drift(b,c,(196,168,88),(90,70,40),7,55)
def s05(c):
    t=c.t; d=lambda x,y:.35+.65*ss((y-100)/900); b=full('s05_bg',c,lambda x,y:d(x,y)*(26*np.sin(y/185+x/260+t*1.7)+9*np.sin(y/70-t*2.6)),lambda x,y:d(x,y)*13*np.sin(x/120+t*2.0+y/300))
    return over(b,body('s05_ka',c,770,2260,1150,13,0,1.1),0,.4)
def s06(c):
    t=c.t; fk=.5+.5*math.sin(t*9.1)*math.sin(t*5.3+1); b=full('s06_bg',c); b*=.97+.06*fk; b=glow(b,c,1165,1470,230,.16+.10*fk,(255,190,90))
    def keep(x,y,X,Y): w=ss((x-820)/140)*ss((y-1500)/100); return X+(x-X)*w,Y+(y-Y)*w
    b=over(b,body('s06_vi',c,620,2050,1300,12,0,1.,0,keep),0,.35); pu=.5+.5*math.sin(t*2.3); return glow(b,c,1170,1800,190,.07+.12*pu,(255,205,90),1.)
def s07(c):
    t=c.t; b=bg(lay('s07_bg'),c,20); b=glow(b,c,1140,860,300,.13+.08*math.sin(t*2.2),(255,170,80))
    def fl(x,y,X,Y): w=bump(x,y,768,1560,420,330); h=1-ss((y-1650)/250); return X+w*(12*np.sin(y/60+t*4)+6*np.sin(x/45-t*5)),Y+h*13*math.sin(t*1.6)+w*8*np.sin(x/60+t*4.4)
    return over(b,body('s07_ar',c,768,2400,1900,10,0,1.,0,fl),0,.28)
def s08(c):
    t=c.t; x,y=c.xy(0); b=full('s08_bg',c); th=np.arctan2(y-1250,x-768); r_=ss((np.hypot(x-768,y-1250)-150)/500); b*=(1+.22*r_*np.sin(th*9+t*2.4)*(y<2280))[...,None]
    b=glow(b,c,768,1150,380,.30+.10*math.sin(t*3)); pop=min(1,max(0,(t-c.a)/.7)) if c.z>0 else 1
    return over(b,wings(lay('s08_ga'),c,768,300,470,80,3.5,0,1.,ylim=1300))
def s09(c):
    t=c.t; sea=lambda x,y:ss((y-430)/200)*(1-ss((y-1980)/160)); hw=lambda x,y:bump(x,y,740,720,430,430)
    b=full('s09_bg',c,lambda x,y:sea(x,y)*(1-.85*hw(x,y))*(20*np.sin(y/90+t*2)+10*np.sin(x/110-t*2.4))+hw(x,y)*(y-900)*.045*math.sin(t*1.9),lambda x,y:sea(x,y)*(1-.8*hw(x,y))*13*np.sin(x/150+t*1.8)+hw(x,y)*(20*math.sin(t*1.9)-(x-700)*.05*math.sin(t*1.9+.5)))
    b=over(b,body('s09_w1',c,390,2660,1100,12,0,.9),0,.22); return over(b,body('s09_w2',c,1170,2660,1100,12,2.4,.9),0,.22)
def s10(c):
    t=c.t; b=full('s10_bg',c,lambda x,y:(1-ss((y-900)/400))*7*np.sin(y/160+x/200+t*1.2)+ss((y-2230)/90)*15*np.sin(x/38+t*4)*0+ss((y-2230)/90)*10*np.sin(x/60+t*3.2),lambda x,y:ss((y-2230)/90)*9*np.sin(x/42+t*4.1))
    def sn(x,y,X,Y):
        m=bump(x,y,640,1230,230,330)*ss((x-430)/90)*1.2; q=ss((x-1130)/90)*ss((y-1430)/160); return X+m*13*np.sin(y/42+t*4.2)+q*(16*np.sin(y/95+t*2.6)),Y+m*9*np.sin(x/36-t*3.7)
    return over(b,body('s10_ho',c,700,2380,1500,10,0,1.,0,sn),0,.35)
def s11(c):
    t=c.t; b=full('s11_bg',c,lambda x,y:11*np.sin(y/330+t*1.1)*(1-ss((y-1000)/350))*(1-bump(x,y,1100,800,300,420))+(bump(x,y,740,1450,190,420)+bump(x,y,1380,1600,190,380))*15*np.sin(y/130+t*2),lambda x,y:4*bump(x,y,1080,850,240,330)*math.sin(t*1.6)); b*=.96+.05*math.sin(t*7)*math.sin(t*3.1)
    return over(b,body('s11_vi',c,430,2230,1000,9,0,1.),0,.4)
def s12(c):
    t=c.t; w=lambda x,y:ss((x-760)/140)*ss((y-430)/200)*(1-ss((y-1500)/600)); b=full('s12_bg',c,lambda x,y:w(x,y)*(24*np.sin(y/290+t*1.6)+7*np.sin(y/110-t*2.3+x/200))+(1-ss((x-720)/60))*(1-ss((y-850)/300))*7*np.sin(x/90+t*1.5),lambda x,y:w(x,y)*11*np.sin(x/170+t*1.9))
    b=glow(b,c,1070,325,150,.25+.12*math.sin(t*2.4)); return over(b,body('s12_ga',c,440,2430,1450,8,0,1.,0,lambda x,y,X,Y:(X,Y+np.clip((255-x)/240,0,1)**1.2*46*math.sin(t*2.7)*(1-ss((y-1850)/150)))),0,.3)
def s16(c):
    t=c.t; x,y=c.xy(0); cx_,cy_=768,1080; R=np.hypot(x-cx_,y-cy_); w=(1-ss((R-560)/330)); a=.17*math.sin(t*.9)*w+.012*np.sin(R/60-t*5)*w; X=cx_+(x-cx_)*np.cos(a)-(y-cy_)*np.sin(a); Y=cy_+(x-cx_)*np.sin(a)+(y-cy_)*np.cos(a)
    sea=ss((y-1950)/150); up=1-ss((y-420)/250); X=X+sea*26*np.sin(y/80+t*2.6)+up*22*np.sin(y/120+x/240+t*1.8); Y=Y+sea*17*np.sin(x/140-t*2.4)
    b=rm(lay('s16_bg'),X,Y,True).astype(np.float32); hit=(t*1.15)%1.; k=math.exp(-7*hit); c.sh=9*k; L=34*(1-k)*math.sin(math.pi*min(1,hit*1.05))
    b=glow(b,c,768,1080,420,.10+.10*k,(255,140,70))
    x,y=c.xy(1.); q=np.tanh((x-775)/170); e=np.clip((330-x)/300,0,1.2)*(1-ss((y-1350)/150))      # both lunge at the centre
    b=over(b,rm(lay('s16_ga'),x-L*q*.9,y+7*math.sin(t*3+.8*0)+q*6*math.sin(t*2.2)+e**1.3*45*math.sin(t*4.4)),k*.8)
    if k>.05: b=glow(b,c,915,1090,95*(1+.6*k),1.1*k,(255,225,150),1.)
    return b
def s17(c):
    t=c.t; b=bg(lay('s17_bg'),c,15); b=glow(b,c,900,1330,330,.10+.07*math.sin(t*2),(255,220,140)); b=over(b,body('s17_na',c,1080,2160,1700,6,0,1.,10*math.sin(t*1.3)),0,.2)
    b=over(b,body('s17_ga',c,450,2190,1000,8,1.2,1.1,0,lambda x,y,X,Y:(X,Y+np.clip((330-x)/260,0,1)**1.2*30*math.sin(t*1.9))),0,.25); return drift(b,c,(238,160,168),(150,70,80),9,75)
SC=dict(s01=s01,s02=s02,s03=s03,s04=s04,s05=s05,s06=s06,s07=s07,s08=s08,s09=s09,s10=s10,s11=s11,s12=s12,s13=s13,s14=s14,s15=s15,s16=s16,s17=s17,s18=s18); old=r.cam
def cam(k,t):
    f=SC.get(r.S[k][1])
    return old(k,t) if not f else r.Image.fromarray(np.clip(f(Cam(k,t)),0,255).astype(np.uint8))
r.cam=cam
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[float(x) for x in sys.argv[2:]]; c=r.Image.new('RGB',(6*362,(len(ts)+5)//6*362))
        for i,t in enumerate(ts): c.paste(r.frame(t).resize((360,360)),(i%6*362,i//6*362))
        c.save(f'{HERE}/test.jpg',quality=88)
    else:
        a,b=float(sys.argv[2]),float(sys.argv[3])
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-preset','fast','-crf','21','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for n in range(round(a*30),round(b*30)): ff.stdin.write(r.frame(n/30).tobytes())
        ff.stdin.close(); sys.exit(ff.wait())

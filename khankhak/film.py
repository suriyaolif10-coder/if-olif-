"""Puppet animation: python3 film.py still t... | seg T0 T1 OUT | sheet"""
import sys,re,math,subprocess,os,random,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from pythainlp.tokenize import word_tokenize
from timeline import *; from limbs import LIMB; import launch
cv2.setNumThreads(1); W=H=1080; FPS=30; S2=2048; sin,cos,exp,pi=math.sin,math.cos,math.exp,math.pi
ENV=np.load(f'{HERE}/audio/env.npz')['e']; RAW='/tmp/claude-0/s/958264823922/scratchpad/kr/'
def ss(x): x=min(1.,max(0.,x)); return x*x*(3-2*x)
def SS(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def bump(t,a,b,r=.3): return ss((t-a)/r)*ss((b-t)/r)            # 1 between a and b
def line(t): 
    for l in LN:
        if l[0]-.02<=t<l[1]+.02: return l
def talk(sp,t): l=line(t); return float(ENV[int(t*100)]) if l and l[2]==sp else 0.
def on(src,t,r=.35): return bump(t,AT[src]-.25,EN[src]+.2,r)
# ---------- textures ----------
C={}
def tex(n):
    if n not in C:
        if n.endswith('_bg'):
            p=f'{HERE}/layers/{n}.png'; im=cv2.imread(p if os.path.exists(p) else f'{RAW}{n[:3]}.png'); C[n]=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2RGB),(0,0),.55)
        else:
            q=cv2.cvtColor(cv2.imread(f'{HERE}/layers/{n}.png',-1),cv2.COLOR_BGRA2RGBA).astype(np.float32); q[...,:3]*=q[...,3:]/255; q=cv2.GaussianBlur(q,(0,0),.55).astype(np.uint8)
            ys,xs=np.where(q[...,3]>2); C[n]=(q,(xs.min(),ys.min(),xs.max(),ys.max()))
    return C[n]
OX,OY=np.meshgrid(np.arange(W,dtype=np.float32)+.5,np.arange(H,dtype=np.float32)+.5)
class V:                                        # view: output -> picture coordinates, bent by the soft moves
    def __init__(s,cx,cy,z,shx=0,shy=0):
        s.w=S2/max(z,1.0); s.k=s.w/W; h=s.w/2; s.x0=min(max(cx,h),S2-h)-h+shx; s.y0=min(max(cy,h),S2-h)-h+shy; s.X=OX*s.k+s.x0; s.Y=OY*s.k+s.y0
    def roi(s,x0,y0,x1,y1):
        a,b,c,d=(int(q) for q in((x0-s.x0)/s.k,(y0-s.y0)/s.k,(x1-s.x0)/s.k+1,(y1-s.y0)/s.k+1)); a,b,c,d=max(a,0),max(b,0),min(c,W),min(d,H)
        return (slice(b,d),slice(a,c)) if c>a and d>b else None
    def out(s,x,y): return (x-s.x0)/s.k,(y-s.y0)/s.k
def soft(v,ops,O=None):
    """ops: (cx,cy,rx,ry, px,py,angle, dx,dy, sx,sy) - rotation about p, shift and scale, fading out towards the rim of the ellipse"""
    X=v.X.copy(); Y=v.Y.copy()
    for cx,cy,rx,ry,px,py,a,dx,dy,sx,sy in ops:
        r=v.roi(cx-rx,cy-ry,cx+rx,cy+ry)
        if r is None: continue
        x=v.X[r]; y=v.Y[r]; w=1-SS((np.sqrt(((x-cx)/rx)**2+((y-cy)/ry)**2)-.5)/.5); c,s=cos(a),sin(a); u,q=x-dx-px,y-dy-py
        X[r]+=w*((c*u+s*q)/sx+px-x); Y[r]+=w*((-s*u+c*q)/sy+py-y)
    return X,Y
def rot(cx,cy,rx,ry,px,py,deg,dx=0,dy=0): return (cx,cy,rx,ry,px,py,math.radians(deg),dx,dy,1,1)
def mv(cx,cy,rx,ry,dx,dy): return (cx,cy,rx,ry,cx,cy,0,dx,dy,1,1)
def sc(cx,cy,rx,ry,sx,sy,py=None): return (cx,cy,rx,ry,cx,cy if py is None else py,0,0,0,sx,sy)
def limb(b,n,name,v,X,Y,angs,root=None,sh=0):
    """angs: degrees per joint; root=(px,py,deg,dx,dy) moves the whole piece first"""
    q,(x0,y0,x1,y1)=tex(f'{n}_{name}'); js=[l for l in LIMB[n] if l[0]==name][0][3]; m=30
    if js: P=js[0][0]; R=max(math.hypot(a-P[0],c-P[1]) for a in(x0,x1) for c in(y0,y1)); bx=(max(x0-m,P[0]-R),max(y0-m,P[1]-R),min(x1+m,P[0]+R),min(y1+m,P[1]+R)) if False else (P[0]-R,P[1]-R,P[0]+R,P[1]+R)
    else: bx=(x0-m,y0-m,x1+m,y1+m)
    if root: g=abs(root[2])*10+20; bx=(bx[0]+root[3]-g,bx[1]+root[4]-g,bx[2]+root[3]+g,bx[3]+root[4]+g)
    r=v.roi(*bx)
    if r is None: return b
    x=X[r]; y=Y[r]
    if root: px,py,d,dx,dy=root; a=math.radians(d); c,s=cos(a),sin(a); u,w=x-dx-px,y-dy-py; x,y=c*u+s*w+px,-s*u+c*w+py
    for (P,ra,rb,dr),d in zip(js,angs):
        if abs(d)<.02: continue
        u,w=x-P[0],y-P[1]; k=SS((np.hypot(u,w)-ra)/max(1,rb-ra)) if rb>1 else 1.
        if dr: k=k*SS((u*dr[0]+w*dr[1]+rb*.15)/(rb*.6))
        a=math.radians(d)*k; c,s=np.cos(a),np.sin(a); x,y=c*u+s*w+P[0],-s*u+c*w+P[1]
    f=cv2.remap(q,x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT).astype(np.float32); al=f[...,3:]/255; b[r]=b[r]*(1-al)+f[...,:3]; return b
# ---------- faces ----------
def pt(p): return (int(p[0]*16),int(p[1]*16))
def mouth(im,pts,h,o,col=(88,30,34)):
    if o<.06: return
    (x0,y0),(x1,y1),(x2,y2)=pts; U=np.linspace(0,1,17); cx=2*x1-(x0+x2)/2; cy=2*y1-(y0+y2)/2
    lx=(1-U)**2*x0+2*U*(1-U)*cx+U*U*x2; ly=(1-U)**2*y0+2*U*(1-U)*cy+U*U*y2; d=h*o*np.sin(pi*U)**.8
    P=np.concatenate([np.stack([lx,ly-d*.12],1),np.stack([lx,ly+d],1)[::-1]]); q=(P*16).astype(np.int32); cv2.fillPoly(im,[q],col,cv2.LINE_AA,4)
    T=np.concatenate([np.stack([lx,ly+d*.62],1)[4:13],np.stack([lx,ly+d*.95],1)[4:13][::-1]]); cv2.fillPoly(im,[(T*16).astype(np.int32)],(190,92,84),cv2.LINE_AA,4); cv2.polylines(im,[q],True,(40,20,18),max(2,int(h/9)),cv2.LINE_AA,4)
def blink(im,eyes,t,ph):
    u=(t+ph)%3.7; k=max(0,1-abs(u-.09)/.09)
    if k<.3: return
    for x,y,rx,ry in eyes:
        c=tuple(int(v) for v in im[int(y-ry*1.35),int(x)]); cv2.ellipse(im,pt((x,y)),pt((rx,ry)),0,0,360,c,-1,cv2.LINE_AA,4); cv2.ellipse(im,pt((x,y)),pt((rx,ry*.55)),0,15,165,(45,24,20),max(2,int(ry/5)),cv2.LINE_AA,4)
FACE=dict(                                       # scene: [(speaker, lip line, opening), ...], [(eyes, phase)]
 s02=([('S',[(612,929),(634,935),(657,930)],15),('E',[(1612,767),(1640,763),(1668,767)],15)],[([(630,866,19,8),(686,884,16,8)],.4),([(1597,685,18,9),(1662,683,20,9)],2.)]),
 s03=([('K',[(480,1091),(588,1052),(698,1019)],46),('E',[(1700,692),(1726,689),(1752,693)],16)],[([(512,973,38,30)],0),([(1690,615,17,9),(1757,613,14,9)],1.7)]),
 s04=([('K',[(537,1161),(620,1116),(698,1082)],42),('I',[(1484,455),(1505,461),(1528,453)],14)],[([(1470,408,15,6),(1527,400,17,7)],1.1)]),
 s05=([('U',[(1212,729),(1235,736),(1259,731)],15)],[([(1202,669,16,8),(1257,668,19,8)],.8)]),
 s09=([('K',[(1655,610),(1681,613),(1708,610)],17),('V',[(430,1267),(445,1270),(457,1267)],12)],[([(1636,538,21,10),(1721,537,21,10)],.5)]),
 s10=([('K',[(1016,527),(1030,529),(1044,527)],10),('F',[(1243,1313),(1350,1322),(1468,1352)],52)],[([(1440,1258,36,30)],1.2)]),
 s16=([('K',[(525,688),(544,693),(561,687)],13),('T',[(1569,706),(1590,703),(1612,706)],14)],[([(523,622,17,8),(586,626,13,8)],1.4),([(1553,632,15,8),(1622,629,19,8)],.3)]))
def base(n,t):
    """background picture with lips and eyelids painted for time t (a small patch copy)"""
    im=tex(n+'_bg'); F=FACE.get(n)
    if not F: return im
    im=im.copy(); [mouth(im,p,h,talk(sp,t)*(1 if sp!='K' or n not in('s03','s04') else .9)) for sp,p,h in F[0]]; [blink(im,e,t,ph) for e,ph in F[1]]; return im
def rm(im,X,Y): return cv2.remap(im,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
# ---------- little extras ----------
def bee_sprite():
    if 'bee' not in C:
        import cut; im=cv2.imread(RAW+'s10.png'); m=cut.limb(im,[(1470,305),(1630,305),(1630,460),(1470,460)],75,[]); a=cut.soft(m)[305:460,1470:1630]; q=np.dstack([cv2.cvtColor(im,cv2.COLOR_BGR2RGB)[305:460,1470:1630]*a[...,None],a*255]).astype(np.uint8); C['bee']=q
    return C['bee']
def sprite(b,q,x,y,s,deg=0,flip=False,sy=1.):
    h,w=q.shape[:2]; 
    if flip: q=q[:,::-1]
    R=int(max(h,w)*s*.75)+2; x0,y0=int(x)-R,int(y)-R; a,c=max(0,x0),max(0,y0); e,f=min(W,x0+2*R),min(H,y0+2*R)
    if e<=a or f<=c: return
    M=cv2.getRotationMatrix2D((w/2,h/2),deg,s); M[1]*=sy; M[0,2]+=R-w/2; M[1,2]+=R-h/2*sy; o=cv2.warpAffine(q,M,(2*R,2*R),flags=cv2.INTER_AREA if s<.6 else cv2.INTER_LINEAR)[c-y0:f-y0,a-x0:e-x0].astype(np.float32); al=o[...,3:]/255; b[c:f,a:e]=b[c:f,a:e]*(1-al)+o[...,:3]
def bees(b,v,t,N,cx,cy,rx,ry,s,sp=1.,seed=0,face=None):
    r=random.Random(seed); q=bee_sprite()
    for i in range(N):
        p=r.uniform(0,6.28); w=r.uniform(.7,1.5)*sp; k=r.uniform(.6,1); f=lambda t:(cx+rx*k*cos(t*w+p)+30*sin(t*3.1+p*5),cy+ry*k*sin(t*w*1.3+p*2)+18*sin(t*5+p))
        x,y=f(t); x2=f(t+.05)[0]
        if face:                                     # keep them off the face
            fx,fy,fr=face; d=max(1,math.hypot(x-fx,y-fy)); k_=max(d,fr+.25*min(d,fr))/d; x,y=fx+(x-fx)*k_,fy+(y-fy)*k_
        X,Y=v.out(x,y); sprite(b,q,X,Y,s*r.uniform(.75,1.15)/v.k,10*sin(t*4+p),x2>x,.9+.12*sin(t*47+p))
def cloud(b,v,P):
    P=[(*v.out(x,y),r/v.k) for x,y,r in P if r>2]
    if not P: return
    for x,y,r in P: cv2.circle(b,pt((x,y)),int((r+2.2)*16),(70,44,34),-1,cv2.LINE_AA,4)
    for x,y,r in P: cv2.circle(b,pt((x,y)),int(r*16),(214,196,170),-1,cv2.LINE_AA,4)
    for x,y,r in P: cv2.circle(b,pt((x-r*.12,y-r*.16)),int(r*.8*16),(244,234,212),-1,cv2.LINE_AA,4)
    for x,y,r in P[::3]: cv2.ellipse(b,pt((x,y)),pt((r*.5,r*.5)),0,160,330,(150,120,96),max(1,int(r/16)),cv2.LINE_AA,4)
def rain(b,t,amt=1.):
    r=random.Random(3)
    for _ in range(int(120*amt)):
        x,y,s=r.random()*1300,r.random()*H,r.uniform(.6,1.4); Y=(y+t*1500*s)%(H+160)-80; X=x-Y*.2; c=(225,240,240) if s>1 else (60,92,100); cv2.line(b,(int(X),int(Y)),(int(X-9*s),int(Y+46*s)),c,1 if s<1.1 else 2,cv2.LINE_AA)
def dust(b,v,x,y,t,N,seed,fall,spread,col,period=1.6):
    r=random.Random(seed)
    for _ in range(N):
        p,q,s=r.random(),r.uniform(-1,1),r.uniform(4,11); u=((t/period)+p)%1; X,Y=v.out(x+q*spread*(.35+u),y+fall*u*u); cv2.circle(b,pt((X,Y)),int(s*(1-.4*u)/v.k*16),(58,36,26),-1,cv2.LINE_AA,4); cv2.circle(b,pt((X,Y)),int(max(.5,s*(1-.4*u)/v.k-1)*16),col,-1,cv2.LINE_AA,4)
def petals(b,t,col,edge,N=14,v=60):
    r=random.Random(8)
    for _ in range(N):
        x,y,s,ph=r.random()*W,r.random()*H,r.uniform(.6,1.4),r.uniform(0,6.3); X=(x+40*sin(t*1.1+ph)+t*20*s)%(W+60)-30; Y=(y+t*v*s)%(H+60)-30; a=math.degrees(ph+t*1.5*s); q=(max(2,int(11*s))*2,max(1,int(11*s*(.3+.35*abs(sin(t*1.7+ph)))))*2); cv2.ellipse(b,((X,Y),q,a),col,-1,cv2.LINE_AA); cv2.ellipse(b,((X,Y),q,a),edge,1,cv2.LINE_AA)
def hop(t,ph,sp=1.): return abs(sin(t*sp*2.6+ph))**1.5
def crowd(t,P,h=16,sp=1.): return [sc(x,y-r*.7,r*1.5,r*1.6,1-.05*hop(t,i*1.9,sp),1+.13*hop(t,i*1.9,sp)*h/16,y) for i,(x,y,r) in enumerate(P)]
def clouds(L,t,a=12): return [mv(x,y,rx,ry,a*sin(t*.8+i*1.7),a*.6*sin(t*.63+i*2.3)) for i,(x,y,rx,ry) in enumerate(L)]
# ---------- scenes: return (soft moves, painter) ----------
def s01(t):
    p=on('v2',t); q=on('v3',t); pt_=ss((t-AT['v3']-.2)/.8) if t<200 else ss((t-AT['v37'])/1.); wv=sin(t*2.1)
    o=[rot(1030,560,330,330,1030,740,3.2*sin(t*1.05)),sc(1030,880,260,220,1+.014*sin(t*1.7),1.0)]+crowd(t,[(100,1930,80),(235,1880,70),(470,1840,90),(590,1800,90),(750,1790,90),(640,1980,90),(1360,1790,90),(1700,1800,80),(1830,1880,80),(1960,1930,90)],16)+[mv(330,1800,130,130,9*sin(t*5),4*sin(t*7)),mv(1590,1770,150,150,8*sin(t*4.4),5*sin(t*6.1)),mv(1490,1920,140,70,14*sin(t*3),0)]+clouds([(240,160,260,220),(1800,180,300,220),(200,900,260,260),(1850,800,260,260)],t)
    def d(b,v,X,Y): limb(b,'s01','arm',v,X,Y,(-16+16*pt_+5*wv,-24+24*pt_+9*sin(t*2.1-.7))); bees(b,v,t,9,1030,520,700,260,.72,.7,1,(1040,540,300))
    return o,d
def s02(t):
    s=talk('S',t); e=talk('E',t); r=1.9*sin(t*1.3)
    o=[rot(640,840,230,250,640,1000,2.2*sin(t*1.1)+2*s),mv(620,1155,120,80,5*sin(t*2.6),11*sin(t*2.6)),rot(765,1110,110,110,760,1190,3*sin(t*1.9)),mv(560,1380,90,70,7*sin(t*3.7),9*sin(t*4.3)),rot(1650,640,230,360,1650,860,-1.6+3.4*sin(t*.95)-2.5*e),mv(1610,860,90,110,3*sin(t*2.2),7*sin(t*2.2)),rot(1810,1260,150,230,1800,1160,4*sin(t*1.2)),sc(1660,1020,240,260,1+.012*sin(t*1.6),1)]+[sc(x,y,50,80,1+.10*sin(t*13+x),1+.16*sin(t*11+x),y+40) for x,y in((170,1030),(1000,1110),(1988,1150))]
    return o,lambda b,v,X,Y:[glow(b,v,x,y,170,.16+.05*sin(t*9+x)*sin(t*5.3)) for x,y in((170,1030),(1000,1110),(1988,1150))]
def s03(t):
    k=talk('K',t); a=on('b1',t); kb=max(on('b0',t),on('b2',t)); o=[rot(560,960,260,280,470,1150,3*sin(t*1.2)-5*k),mv(700,1290,190,210,4*kb*sin(t*3.6),-10*kb*(.5+.5*sin(t*3.6))+4*sin(t*1.7)),rot(1690,560,230,380,1690,790,(4.2*sin(t*5.2)*a if a else 0)+1.6*sin(t*1.1)),mv(1670,1200,110,70,0,5*sin(t*2.4)),rot(180,1800,150,150,300,1760,4*sin(t*1.5)),sc(1680,960,220,260,1+.012*sin(t*1.6),1)]
    return o,lambda b,v,X,Y:limb(b,'s03','arm',v,X,Y,(4*sin(t*1.4)+a*(5+11*sin(t*5.2)),4*sin(t*1.4-.6)+a*17*sin(t*5.2-.9)))
def s04(t):
    k=talk('K',t); a=on('c1',t,.6); kb=on('c0',t); f=9*sin(t*1.1); o=[rot(570,1060,260,270,480,1240,2.6*sin(t*1.1)-4*k),mv(740,1330,170,200,0,5*sin(t*1.7)-12*kb*(.5+.5*sin(t*2.4))),rot(1500,330,220,380,1510,520,2.4*sin(t*1.2)+3*a*sin(t*2)),mv(1600,650,560,560,0,f),mv(960,1580,90,80,8*sin(t*2.3),0)]
    def d(b,v,X,Y): 
        limb(b,'s04','arm',v,X,Y,(4*sin(t*1.3)+a*(-6+12*sin(t*1.9)),5*sin(t*1.3-.7)+a*13*sin(t*1.9-.8))); glow(b,v,1500,620,520,.07+.04*sin(t*1.7)+.08*a,(255,214,130)); r=random.Random(2)
        for _ in range(int(26*(.3+a))): p,q=r.random(),r.random(); u=(t*.22+p)%1; x,y=v.out(1330-760*u+260*(q-.5)*u,850+520*u+300*(q-.5)*u); s=(2+4*q)*abs(sin(t*3+p*9)); cv2.circle(b,pt((x,y)),int(s*16),(255,226,150),-1,cv2.LINE_AA,4)
    return o,d
def s05(t):
    u=talk('U',t); h=11*sin(t*1.9); fl=1-ss((t-AT['v14']-1.6)/1.4)*.0; o=[mv(1010,1080,190,130,3*sin(t*1.9+1),h),rot(830,520,240,420,850,720,2.3*sin(t*1.1)+1.5),rot(1250,680,220,220,1260,840,-2.4*sin(t*1.1+.6)-3*u),rot(560,1260,200,210,640,1050,7*sin(t*1.5)),rot(1500,1450,170,420,1420,900,3.6*sin(t*1.35+1)),sc(380,1830,330,230,1,1+.035*sin(t*1.3),1950)]+clouds([(230,280,330,200),(1450,370,330,130),(1830,170,300,170),(200,1100,300,260)],t,14)
    def d(b,v,X,Y): 
        petals(b,t,(252,244,226),(120,84,60)); q=exp(-1.8*max(0,t-AT['v14']-1.7)) if t>AT['v14']+1.7 else 0
        if q>.02: glow(b,v,800,1000,560,1.0*q,(255,232,170))
        if on('v12',t)>0: glow(b,v,1640,600,420,.22*on('v12',t)*(1+.4*sin(t*3)),(255,220,130))
    return o,d
def s06(t):
    P=[(95,1240,1650,1),(230,1180,1650,1),(480,1210,1640,1),(340,1340,1800,1),(160,1420,1850,1),(1560,1210,1650,-1),(1630,1300,1680,-1),(1720,1360,1800,-1),(1850,1190,1650,-1),(1960,1210,1650,-1),(1900,1420,1850,-1)]
    b_=lambda i:(.5-.5*cos(max(0,(t*.9-i*.12))*1.25))
    o=[rot(x,y,170,260,x-40*d,py,d*(6.5*b_(i%6))) for i,(x,y,py,d) in enumerate(P)]+[rot(1030,650,200,310,1030,830,2.2*sin(t*1.0),0,3*sin(t*2)),mv(815,1220,90,90,0,-7*max(0,sin(t*1.6))),mv(1250,1220,90,90,0,-7*max(0,sin(t*1.6+2))),sc(1030,950,220,230,1+.014*sin(t*1.6),1),rot(1030,280,340,320,1030,60,1.6*sin(t*.9))]
    return o,lambda b,v,X,Y:glow(b,v,1030,700,430,.10+.05*sin(t*1.6),(255,215,120))
def s07(t):
    a=on('e0',t); T_=talk('T',t); n=.5+.5*sin(t*2.); o=[sc(745,688,105,62,1,.55+.75*max(T_,.25+.2*sin(t*2)) ,668),rot(740,480,260,360,740,760,2.2*sin(t*1.2)+5*T_*sin(t*7)),mv(465,1180,130,110,5*sin(t*2.7),9*a*sin(t*8)+4*sin(t*1.8)),rot(1390,1130,270,300,1560,1130,-5*n-6*bump(t,AT['e0']+3.2,EN['e0']+.6)),mv(1430,1330,60,70,8*sin(t*6),4*sin(t*7)),rot(1980,1640,160,130,1900,1660,5*sin(t*2.4))]+clouds([(200,130,330,200),(1100,130,330,180),(1800,180,330,230),(300,1500,330,190),(1050,1500,260,170)],t,16)
    f=max([exp(-(t-q)*5)*(.6+.4*cos((t-q)*36)) for q in(SC[8][0]+.1,AT['v18']+1.2,AT['e0']-.15,AT['e0']+2.2,AT['e0']+4.6) if t>=q] or [0])
    def d(b,v,X,Y):
        limb(b,'s07','arm',v,X,Y,(7*sin(t*1.3)+a*(-6+13*sin(t*4.1)),4*sin(t*1.3-.8)+a*10*sin(t*4.1-1)))
        if f>.02: b*=1+.45*f
    return o,d
def s08(t):
    a=sin(t*1.6); o=[rot(1050,1110,230,260,1010,1230,3.2*sin(t*1.1)-3),rot(620,1330,290,280,540,1160,5.5*sin(t*1.15)),rot(70,1330,80,210,90,1140,8*sin(t*2.7)),sc(480,300,330,330,1+.035*sin(t*2.2),1+.035*sin(t*2.2)),sc(930,1300,190,220,1+.02*sin(t*2),1),rot(1700,1650,200,240,1690,1800,3*sin(t*1.7)),rot(1950,1600,200,300,1940,1790,3*sin(t*1.7+1)),mv(1110,1600,120,60,4*sin(t*1.9),5*sin(t*1.9))]
    def d(b,v,X,Y): glow(b,v,480,300,480,.16+.06*sin(t*2.2),(255,190,90)); dust(b,v,1300,1465-22*a,t,16,4,290+22*a,34,(150,98,58)); limb(b,'s08','arm',v,X,Y,(-4+7*a,))
    return o,d
def s09(t):
    a=on('f1',t,.25); f=on('f0',t); vt=talk('V',t); y=lambda i:7*sin(t*3.2+i)*(.4+f)+5*f*sin(t*6+i)
    o=[rot(370,1210,240,200,330,1370,3*sin(t*1.3)-4*vt),mv(470,1450,130,150,2*sin(t*3),y(0)),rot(700,1260,170,180,690,1420,3*sin(t*1.2+1)),mv(785,1480,120,140,2*sin(t*3+1),y(1.2)),rot(930,1220,190,150,910,1380,3*sin(t*1.4+2)),mv(1040,1430,110,110,2*sin(t*3+2),y(2.1)),rot(1000,1500,130,120,960,1600,3*sin(t*2)),rot(1680,460,230,420,1680,700,2*sin(t*1.1)+3.5*a*sin(t*4.2)),mv(1680,860,150,110,0,4*sin(t*1.9)),sc(1690,900,230,220,1+.012*sin(t*1.7),1)]+clouds([(200,220,330,190),(700,470,330,130),(1330,160,300,130)],t,16)
    return o,lambda b,v,X,Y:limb(b,'s09','arm',v,X,Y,(3*sin(t*1.5)+a*(-8+11*sin(t*5.2)),))
def s10(t):
    m=on('g0',t,.2); f=on('g1',t,.2); k=on('f2',t,.2); M=talk('M',t); F=talk('F',t); jm=m*abs(sin(t*6)); jf=f*abs(sin(t*5.2)); P=[(70,1130,60),(180,1130,60),(310,1130,60),(430,1130,60),(560,1150,60),(690,1130,55),(90,1460,110),(290,1360,100),(410,1290,80)]
    o=crowd(t,P,18,1.2)+[rot(720,1300,190,190,680,1420,4*sin(t*1.5)+9*M*sin(t*13)),rot(730,1160,190,100,700,1230,5*sin(t*3.1)),mv(700,1500,330,420,0,-16*jm),mv(1420,1500,330,420,0,-20*jf),rot(1370,1290,210,170,1370,1420,2.5*sin(t*1.3)+5*F*sin(t*9)),sc(1370,1560,170,170,1+.03*sin(t*2.2)+.05*F,1+.02*sin(t*2.2)),mv(1590,1590,110,120,5*sin(t*2.1),7*sin(t*2.1)),rot(1030,470,120,190,1030,570,2*sin(t*1.2)+4*k*sin(t*5)),rot(1140,730,70,130,1110,610,5*sin(t*1.4))]+[mv(x,1080,70,90,0,-12*hop(t,x*.01,1.4)) for x in range(1370,2040,95)]+[mv(x,y,120,150,10*sin(t*3+x),8*sin(t*4+y)) for x,y in((1580,1220),(1780,1220),(1930,1250),(1680,1420))]+[mv(x,y,130,45,6*sin(t*5+x),5*sin(t*6+x)) for x,y in((230,930),(570,930),(730,890),(1640,930),(1850,930))]
    def d(b,v,X,Y):
        limb(b,'s10','arm',v,X,Y,(4*sin(t*1.7)+k*(4+17*sin(t*5)),)); limb(b,'s10','spear',v,X,Y,(3*sin(t*1.9)+m*(-6+13*sin(t*6.3)),)); limb(b,'s10','frog',v,X,Y,(5*sin(t*1.6)+f*(16+15*sin(t*7)),)); bees(b,v,t,12,1000,330,950,210,.85,.8,2,(1030,480,210))
    return o,d
def s11(t):
    w=2.6*pi/2; q=t*w; st=sin(q); u=(t-AT['v24']); P=[(470,1590,110),(630,1560,130),(780,1540,110),(250,1660,90),(300,1740,110),(440,1810,90),(590,1890,100),(760,1890,110),(1030,1890,120),(1260,1890,100),(1450,1880,100),(1270,1120,80),(1410,1140,80),(1510,1170,75),(1600,1160,60),(1670,1200,80)]
    o=crowd(t,P,26,1.7)+clouds([(200,900,300,330),(1850,750,300,330),(300,250,350,230),(1700,250,350,230),(1300,550,260,100),(700,570,300,130)],t,20)
    def d(b,v,X,Y):
        root=(1040,1540,1.3*sin(q*2),10+13*u,-12*abs(cos(q))+4-5*u)
        limb(b,'s11','legL',v,X,Y,(15*st,),root); limb(b,'s11','legR',v,X,Y,(-15*st,),root); limb(b,'s11','armR',v,X,Y,(20*st,),root); limb(b,'s11','body',v,X,Y,(),root); limb(b,'s11','armL',v,X,Y,(-20*st,),root); bees(b,v,t,10,900,1500,850,330,.62,.9,5)
    return o,d
def s12(t):
    a=on('e1',t,.15); g=on('g2',t,.15); T_=talk('T',t); M=talk('M',t); sh=5*sin(t*23)*(.35+a); n=sin(t*15)
    o=[sc(1737,642,95,62,1,.6+.7*max(T_,.2*(1+sin(t*2))),622),rot(1737,460,240,360,1737,700,2*sin(t*1.5)+(7*sin(t*8.5)*a)),mv(1470,870,170,190,sh,.8*sh+8*a*sin(t*9)),mv(1760,950,130,90,-sh,sh*.6),rot(625,660,150,150,600,770,3*n*(.5+g)+8*M*sin(t*12),0,-14*g*abs(sin(t*7))),rot(1030,1480,150,210,1060,1650,2*sin(t*2)),rot(620,1300,150,330,690,1580,1.6*sin(t*2.6))]
    def d(b,v,X,Y): dust(b,v,1400,760,t,18,3,950,60,(150,104,62),1.9); dust(b,v,780,640,t,9,5,900,26,(196,150,86),1.3); dust(b,v,430,900,t,12,6,640,150,(170,120,70),1.5)
    return o,d
def s13(t):
    T_=on('v27',t); c=ss((t-AT['v27']-.8)/.6); q=lambda i:.5+.5*sin(t*(5+i%3)+i*1.7); A=c*.85+.15; TH=[(1510,920,120),(1240,1380,115),(1470,1440,130),(1770,1450,110),(1390,1090,100),(1690,1060,95),(1650,1230,95),(1370,1000,70),(1880,1090,100)]
    o=[sc(x,y,r*1.4,r*1.4,1+.13*A*q(i),1+.12*A*q(i)) for i,(x,y,r) in enumerate(TH)]+[rot(x,y,130,130,x+40,y+120,5*A*sin(t*7+i)) for i,(x,y) in enumerate(((1650,640),(1810,740),(1860,560),(1800,640),(1830,1160)))]+[rot(490,560,240,330,480,790,2*sin(t*1.4)+4*c*sin(t*9)),mv(450,930,120,120,5*sin(t*2.4),8*sin(t*2.4)+4*c*sin(t*21)),mv(490,700,40,24,0,2*sin(t*17))]+clouds([(250,130,350,190),(1500,200,360,220),(300,1750,360,180),(1250,1850,360,180)],t,15)
    def d(b,v,X,Y):
        limb(b,'s13','arm',v,X,Y,(7*sin(t*2.2)+3*c*sin(t*19),13*sin(t*2.2-.8)+5*c*sin(t*23)))
        for x,y in((1560,640),(1300,940),(1190,1290)):                 # sound waves travelling at the sky god
            for i in range(4):
                u=(t*.75+i/4)%1; X_,Y_=v.out(x-560*u,y-40*u); al=A*sin(pi*u); R=(70+260*u)/v.k
                if al>.05: cv2.ellipse(b,pt((X_+R,Y_)),pt((R,R)),0,152,208,(250*al+40*(1-al),226*al+70*(1-al),150*al+75*(1-al)),max(2,int(6*al)),cv2.LINE_AA,4)
    return o,d
def s14(t):
    f=sin(t*6.); g=sin(t*6.-.9); bob=-15*sin(t*6.-1.4); o=[mv(1450,800,560,430,0,bob),rot(1190,680,150,140,1300,700,4*sin(t*2.1)),mv(1040,980,170,110,12*sin(t*4),10*sin(t*5)),mv(1560,1270,180,120,16*sin(t*3.6),10*sin(t*4.4))]+[mv(x,y,120,150,15*sin(t*2.7+x),9*sin(t*3.3+x)) for x,y in((290,1080),(640,1080),(960,1300),(1000,1480))]+[sc(x,y,170,150,1+.03*sin(t*7+x),1+.24*sin(t*7+x),y+30) for x,y in((350,290),(790,260),(215,590),(740,720))]+[mv(x,y,90,90,0,-9*hop(t,x,1.3)) for x,y in((260,1630),(390,1660),(520,1700))]+clouds([(200,1650,330,190),(1000,1850,400,180),(1700,1750,400,200),(1700,1350,300,260)],t,13)
    def d(b,v,X,Y): limb(b,'s14','far',v,X,Y,(15*f,),(1300,600,0,0,bob*.8)); limb(b,'s14','near',v,X,Y,(-15*g,),(1430,680,0,0,bob*.8))
    return o,d
def s15(t):
    T_=talk('T',t); a=on('e2',t,.2); j=abs(sin(t*3.6)); q=sin(t*3.6)
    def d(b,v,X,Y):
        nb=tex('s15_body')[0]; root=(1010,1880,4.5*q,30*sin(t*1.8),-46*j); X2,Y2=soft(v,[]) if False else (X,Y)
        # the face: squash the open mouth and shake the head inside the body layer
        fx=1025+root[3]; fy=690+root[4]; k=.62+.6*max(T_,.3+.25*sin(t*9)); r=v.roi(fx-150,fy-60,fx+130,fy+80); X2=X.copy(); Y2=Y.copy()
        if r: x,y=X[r],Y[r]; w=1-SS((np.sqrt(((x-fx)/115)**2+((y-fy)/62)**2)-.45)/.55); Y2[r]=y+w*((y-(fy-22))/k+(fy-22)-y)
        limb(b,'s15','shin',v,X,Y,(17*sin(t*7.2),),root); limb(b,'s15','body',v,X2,Y2,(),root); limb(b,'s15','armL',v,X,Y,(8+13*sin(t*6.3),16*sin(t*9)),root); limb(b,'s15','armR',v,X,Y,(-8-13*sin(t*6.3+.9),-16*sin(t*9+.7)),root); bees(b,v,t,14,1010,470,470,330,.85,2.1,9,(1020+root[3],620+root[4],215))
    return clouds([(300,300,330,220),(250,1000,330,300),(1750,900,330,330),(1750,250,300,200),(500,1850,450,200),(1600,1800,450,220)],t,18),d
def s16(t):
    k=talk('K',t); T_=talk('T',t); ko=max(on('h0',t),on('h2',t)); to=max(on('h1',t),on('h3',t)); st=sin(t*2.); la=on('h3',t)
    o=[rot(520,560,230,370,520,760,2*sin(t*1.1)+3.4*ko*sin(t*2.7)),sc(500,900,230,220,1+.013*sin(t*1.6),1),rot(1620,570,240,390,1630,770,-2*sin(t*1.05)+3.2*to*sin(t*2.9)+la*3*sin(t*8)),mv(1555,860,120,170,3*st,14*st),sc(1680,960,240,240,1+.013*sin(t*1.7)+.015*la*sin(t*8),1),mv(1660,1180,110,90,0,5*sin(t*1.8)),mv(440,1180,110,90,0,5*sin(t*1.9)),mv(720,1250,80,60,0,4*sin(t*2.3))]+clouds([(200,130,350,220),(1700,200,380,230),(200,1550,400,190),(1700,1600,400,190),(1000,1900,500,140)],t,14)
    return o,lambda b,v,X,Y:limb(b,'s16','arm',v,X,Y,(3*sin(t*1.5)+ko*(-7+10*sin(t*2.6)),4*sin(t*1.5-.7)+ko*12*sin(t*2.6-.9)))
def s17(t):
    q=t*2*pi*1.05; sw=lambda p:sin(q/2+p); ju=lambda p:abs(sin(q/2+p)); fe=[(180,1950),(410,1880),(600,1960),(870,1960),(1170,1960),(1370,1930),(1580,1980),(1860,1980)]
    o=[rot(x,y-330,150,420,x,y,3.0*sw(i*1.3),0,-11*ju(i*.9)) for i,(x,y) in enumerate(fe)]+[mv(x,1400,80,110,0,-9*ju(x)) for x in(320,500,700,1490,1730,1950)]+[mv(1500,1600,70,50,0,9*sin(q*2)),mv(1660,1590,70,50,0,-9*sin(q*2)),mv(1750,1600,70,50,0,9*sin(q*2+1)),mv(1910,1600,70,50,0,-9*sin(q*2+1)),mv(1300,1350,110,170,5*sin(q),0),mv(650,1610,90,60,8*sw(0),8*sw(1)),mv(900,1620,90,60,8*sw(2),8*sw(3)),mv(1075,1620,90,60,8*sw(1),8*sw(2)),sc(185,1415,60,40,1,1+.5*talk('V',t),1405)]+clouds([(450,650,300,260),(400,1050,330,230),(200,280,300,170),(1800,250,330,200)],t,15)
    T0=[x for x in launch.T0 if t<x+25]; L=T0[0] if T0 and (t<20 or t<AT['v34']) else -99; u=t-L if L>0 else 9
    def d(b,v,X,Y):
        dx,dy=.626,-.78; D=0 if u<0 else 260*u+900*u*u
        P=[]
        for i in range(44):                                             # smoke left along the path
            q=i*36; age=u-(max(0,-260+math.sqrt(260**2+3600*q))/1800)
            if u>0 and age>0 and q<D+60: r=random.Random(i); P.append((1035+dx*q+r.uniform(-24,24)*(1+age),770+dy*q+r.uniform(-20,20)+26*age,(36+r.uniform(0,24))*(1+.7*min(age,2.2))*min(1,.3+age*4)*max(0,1-(age/3.6)**3)))
        cloud(b,v,P)
        if 0<=u<1.6 or u<0:
            j=0 if u<0 else 3*sin(t*70); z=0 if u<-1.2 or u>0 else (1+u/1.2)*4*sin(t*60); X2,Y2=v.out(1030+dx*D,760+dy*D)
            if u>0: 
                for i in range(3): L_=(150+60*sin(t*50+i*2))/v.k; cv2.line(b,pt((X2+(i-1)*13/v.k,Y2)),pt((X2-dx*L_+(i-1)*18/v.k,Y2-dy*L_)),((255,214,110),(255,150,60),(255,236,180))[i],max(3,int(16/v.k)),cv2.LINE_AA,4)
            limb(b,'s17','rocket',v,X,Y,(),(1240,460,0,dx*D+j+z,dy*D+j))
        limb(b,'s17','w2',v,X,Y,(13*sw(2.2),)); limb(b,'s17','w3',v,X,Y,(-13*sw(.7),)); limb(b,'s17','m1',v,X,Y,(14*sin(q),)); limb(b,'s17','m2',v,X,Y,(-14*sin(q+.6),))
    return o,d
def s18(t):
    q=lambda p:.5+.5*sin(t*5.2+p); o=[]
    for i,(x,y,m,yy) in enumerate(((1030,1690,(1030,1265,190,90),1450),(650,1680,(675,1350,120,90),1470),(1450,1680,(1440,1350,120,90),1470))):
        o+=[sc(m[0],m[1],m[2],m[3],1,.55+.62*q(i*2.1),m[1]-38),sc(m[0],yy,190,170,1+.10*q(i*2.1+.8),1+.07*q(i*2.1+.8)),mv(x,1450,280,330,0,-9*hop(t,i*1.4,1.1))]
    o+=[mv(1255,900,75,75,9*sin(t*3),13*sin(t*3)),mv(1800,905,75,75,-9*sin(t*3+1),13*sin(t*3+1)),rot(1410,860,120,130,1410,960,4*sin(t*2)),rot(1540,1000,80,80,1540,1060,6*sin(t*3.2)),rot(1665,880,110,110,1665,960,4*sin(t*2+2)),rot(1690,1090,130,110,1780,1060,5*sin(t*1.4)),rot(1950,1120,50,120,1945,1020,10*sin(t*3))]+crowd(t,[(230,1360,50),(160,1490,60),(290,1900,90),(640,1930,90),(1820,1900,90),(1890,1390,60)],20,1.2)+clouds([(1000,250,500,280),(250,200,330,220),(1750,220,330,230)],t,17)
    def d(b,v,X,Y):
        rain(b,t); r=random.Random(5)
        for i in range(16): p,x,y=r.random(),r.uniform(60,1990),r.choice([r.uniform(1260,1420),r.uniform(1880,2010)]); u=(t*.8+p)%1; X_,Y_=v.out(x,y); cv2.ellipse(b,pt((X_,Y_)),pt((70*u/v.k,20*u/v.k)),0,0,360,(214,236,232),1 if u>.6 else 2,cv2.LINE_AA,4)
    return o,d
GY,GX=np.mgrid[0:H//8,0:W//8].astype(np.float32)*8+4
def glow(b,v,x,y,s,amp,col=(255,190,95)): X,Y=v.out(x,y); q=np.exp(-((GX-X)**2+(GY-Y)**2)/(2*(s/v.k)**2))*amp; b+=cv2.resize(q,(W,H))[...,None]*np.array(col,np.float32)
FN={k:v for k,v in globals().items() if len(k)==3 and k[0]=='s' and k[1:].isdigit()}
# ---------- camera: source line -> (cx,cy,zoom) start, end ----------
CAM=dict(v0=((1050,1050,1.0),(1130,760,1.18)),v1=((1000,1350,1.35),(1024,1100,1.02)),v2=((1030,600,2.0),(1030,640,1.6)),v3=((900,1560,1.6),(1130,1500,1.45)),v4=((1030,900,1.12),(1030,1000,1.0)),
 v5=((1000,900,1.0),(950,1000,1.1)),v6=((760,1050,1.35),(720,1060,1.6)),v7=((730,1180,2.3),(690,1200,2.0)),a0=((1640,900,1.75),(1650,860,1.95)),a1=((680,1020,1.9),(670,1000,2.15)),v8=((900,1000,1.15),(1024,1024,1.0)),
 v9=((1000,1000,1.0),(980,1060,1.1)),b0=((620,1170,1.6),(610,1120,1.8)),b1=((1580,900,1.6),(1600,860,1.8)),b2=((600,1130,1.75),(590,1080,2.0)),v11=((900,1200,1.0),(700,1350,1.35)),c0=((640,1290,1.7),(630,1230,1.95)),c1=((1450,620,1.5),(1430,600,1.7)),
 v12=((1500,600,1.45),(1300,800,1.12)),v13=((1200,900,1.4),(1260,860,1.6)),v14=((520,1650,1.7),(800,950,1.25)),d0=((1080,850,1.7),(1120,800,1.95)),v15=((1030,900,1.0),(1030,850,1.35)),v16=((400,1400,1.6),(1000,1200,1.05)),
 v17=((1050,900,1.0),(900,900,1.15)),v18=((740,800,1.6),(740,680,1.85)),e0=((880,830,1.45),(930,830,1.3)),v19=((1450,1350,1.55),(1400,1250,1.4)),v20=((600,500,1.4),(1000,1250,1.05)),v21=((1024,1100,1.0),(900,1200,1.15)),f0=((560,1370,1.75),(600,1360,1.9)),f1=((1690,780,1.7),(1690,740,1.9)),
 v22=((1024,700,1.45),(1024,900,1.0)),v23=((420,1200,1.5),(1500,1200,1.5)),g0=((720,1420,1.75),(730,1380,1.95)),g1=((1400,1470,1.75),(1400,1430,1.95)),f2=((1024,620,1.9),(1024,900,1.05)),v24=((1050,1300,1.45),(1050,1000,1.0)),
 v25=((560,950,1.5),(700,1050,1.2)),e1=((1640,740,1.5),(1670,680,1.75)),g2=((620,700,2.5),(640,680,2.9)),v26=((560,850,1.55),(640,900,1.3)),v27=((1024,1000,1.0),(1300,1050,1.35)),v28=((900,1050,1.0),(1350,700,1.3)),v29=((1024,1000,1.0),(1020,900,1.15)),e2=((1010,640,1.65),(1010,700,1.4)),
 h0=((640,850,1.55),(720,900,1.35)),h1=((1580,850,1.65),(1590,800,1.85)),h2=((560,820,1.75),(700,880,1.4)),h3=((1580,830,1.6),(1300,900,1.1)),v33=((1500,1300,1.35),(1200,1300,1.15)),f3=((420,1430,1.7),(1100,800,1.0)),v34=((900,1520,1.75),(1250,1520,1.75)),
 v35=((1030,1400,1.45),(1030,1350,1.7)),v36=((1550,1000,1.8),(1500,1050,1.5)),x0=((1030,1150,1.05),(1030,1100,1.15)),v37=((1030,1000,1.0),(1030,680,1.5)))
SH=[]                                            # shots: (start, scene picture, source)
for i,l in enumerate(LN): im=STORY[l[5]][0]; a=0 if i==0 else [s[0] for s in SC if s[2]==l[5]][0] if LN[i-1][5]!=l[5] else (LN[i-1][1]+l[0])/2; SH.append((a,im,l[4]))
def cam(k,t):
    a,im,src=SH[k]; b=SH[k+1][0]+.3 if k+1<len(SH) else DUR; p,q=CAM[src]; e=min(1,max(0,(t-a)/(b-a))); e=.45*e+.55*e*e*(3-2*e)
    if src=='f3': e=ss((t-launch.T0[1]+.9)/1.2)
    if src=='v14': e=ss((t-AT['v14']-1.2)/1.3)
    return V(*(x+(y-x)*e for x,y in zip(p,q)),shx=3*sin(t*.9),shy=3*sin(t*1.13))
def scene(k,t):
    v=cam(k,t); n=SH[k][1]; ops,d=FN[n](t); X,Y=soft(v,ops); b=rm(base(n,t),X,Y); d(b,v,X,Y); return np.clip(b,0,255)
# ---------- text ----------
F=lambda n,s:ImageFont.truetype(f'{HERE}/../garuda/Kanit-{n}.ttf',s)
KEEP=['น้อย ๆ','พญาเอกราช','ท้าวคันคาก','พญาคันคาก','ฮูปคันคาก','ฮูปฮ่าง','ไหว้วอน','พญานาค','พญาแถน','พระอินทร์','ชาวบ้าน','กบเขียด','คันคาก','บ่ให้','เมืองฟ้า','เมียผู้งาม','บั้งไฟ','จั่งใด๋','เด้อ!','ผู้หนึ่ง']
def text(txt,f,fill,stroke,sw):
    ls=[txt]
    if f.getlength(txt)>950:
        ws=[w for i,p in enumerate(re.split('('+'|'.join(KEEP)+')',txt)) for w in ([p] if i%2 else word_tokenize(p,keep_whitespace=True)) if w]; best=None
        for k in range(1,len(ws)):
            if ws[k][0] in 'ๆ !': continue
            a,b=''.join(ws[:k]).strip(),''.join(ws[k:]).strip(); s=max(f.getlength(a),f.getlength(b))-(230 if ws[k-1]==' ' else 0)
            if best is None or s<best[0]: best=(s,a,b)
        ls=[best[1],best[2]]
    lh=int(f.size*1.46); im=Image.new('RGBA',(W,lh*len(ls)+36)); d=ImageDraw.Draw(im)
    for j,l in enumerate(ls): d.text((W/2,18+lh*(j+.5)),l,font=f,fill=fill,anchor='mm',stroke_width=sw,stroke_fill=stroke)
    return im
COL=dict(N=(255,250,236),K=(255,221,110),E=(226,226,214),S=(255,214,206),U=(190,240,222),I=(180,244,190),T=(158,220,255),V=(255,206,150),M=(255,180,140),F=(196,240,130)); NM=dict(NAME,K='คันคาก')
FS=F('SemiBold',52); SUB=[(l[0]-.05,l[1]+.12,text(l[3],FS,COL[l[2]],(52,16,16),8),l[2]) for l in LN]
def chip(tx,c):
    f=F('SemiBold',36); w=int(f.getlength(tx))+52; im=Image.new('RGBA',(w,58)); d=ImageDraw.Draw(im); d.rounded_rectangle((2,2,w-3,55),20,fill=(92,24,30,235),outline=c,width=3); d.text((w/2,28),tx,font=f,fill=c,anchor='mm'); return im
CH={k:chip(NM[k],COL[k]) for k in NM}
TT=[text('พญาคันคาก',F('Bold',176),(246,198,92),(58,14,16),14),text('ผู้ทวงฝนจากฟ้า',F('SemiBold',84),(255,244,218),(58,14,16),10)]
g=np.zeros((H,W),np.float32); g[:]=(np.clip((np.arange(H)-740)/230,0,1)*.55)[:,None]; GR=g[...,None]; DK=np.array((34,12,14),np.float32)
def ease(u): u=min(1,max(0,u)); return 1-(1-u)**3
def alpha(im,a):
    if a>=1: return im
    im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*a))); return im
def frame(t):
    k=max(j for j,s in enumerate(SH) if s[0]<=t); b=scene(k,t); a=(t-SH[k][0])/.28; new=k and SH[k][1]!=SH[k-1][1]
    if new and a<1: b=scene(k-1,t)*(1-a)+b*a
    b=b*(1-GR)+DK*GR; fr=Image.fromarray(b.astype(np.uint8)).convert('RGBA')
    t0=EN['v4']+.2; t1=AT['v5']-.45
    if t0<=t<t1:
        for im,y,dl in((TT[0],800,0),(TT[1],950,.3)): a=max(0,min(1,min(ease((t-t0-dl)/.4),(t1-t)/.3))); fr.alpha_composite(alpha(im,a),(0,int(y+30*(1-a))-im.height//2))
    for a0,b0,im,sp in SUB:
        if a0<=t<b0:
            y=962-im.height//2; fr.alpha_composite(im,(0,y))
            if sp in CH: c=CH[sp]; fr.alpha_composite(c,((W-c.width)//2,y-c.height+8))
    fr=fr.convert('RGB'); q=min(1,t/.4,(DUR-t)/.8); return fr if q>=1 else Image.blend(Image.new('RGB',(W,H)),fr,max(0,q))
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[float(x) for x in sys.argv[3:]]; z=480; n=4; c=Image.new('RGB',(n*z,(len(ts)+n-1)//n*z))
        for i,t in enumerate(ts): c.paste(frame(t).resize((z-4,z-4),Image.LANCZOS),(i%n*z,i//n*z))
        c.save(sys.argv[2],quality=88)
    else:
        a,b=float(sys.argv[2]),float(sys.argv[3]); ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for n in range(round(a*30),round(b*30)): ff.stdin.write(frame(n/30).tobytes())
        ff.stdin.close(); sys.exit(ff.wait())

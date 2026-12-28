"""King Taksin shadow-puppet film: python3 film.py still OUT t... | seg T0 T1 OUT"""
import sys,re,subprocess
from puppet import *
from timeline import *
from PIL import Image,ImageDraw,ImageFont
from pythainlp.tokenize import word_tokenize
W=H=1080; ENV=np.load(f'{HERE}/audio/env.npz')['e'] if __import__('os').path.exists(f'{HERE}/audio/env.npz') else np.zeros(99999)
T0={im:a for a,im,k in SC}; T1={SC[i][1]:(SC[i+1][0] if i+1<len(SC) else DUR) for i in range(len(SC))}
def talk(t): 
    for l in LN:
        if l[0]<=t<l[1]: return float(ENV[int(t*100)]) if l[2]=='T' else 0
    return 0
def sky(c,cols,pos=None): c.drawRect(skia.Rect.MakeLTRB(-600,-600,W+600,H+600),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(0,H)],[skia.Color(*map(int,q)) for q in cols],pos)))
def stars(c,t,N=90,a=1.):
    r=random.Random(9)
    for i in range(N): c.drawCircle(r.random()*1300-100,r.random()*620,r.uniform(.8,2.2),P((235,230,210),a*(.35+.5*abs(sin(t*.8+i)))))
def moon(c,x,y,r,col=(250,232,190)): glow(c,x,y,r*3.4,col,.4); c.drawCircle(x,y,r,P(col)); [c.drawCircle(x+a*r,y+b*r,q*r,P(mix(col,(150,120,90),.25),.5)) for a,b,q in((-.3,-.2,.2),(.25,.3,.26),(.35,-.35,.12))]
class cam:                                       # zoom z about (x,y) for a layer of the given depth
    def __init__(s,c,x=540,y=540,z=1.,d=1.,px=0): s.a=(c,x,y,1+(z-1)*d,px*d)
    def __enter__(s): c,x,y,z,px=s.a; c.save(); c.translate(540+px,540); c.scale(z,z); c.translate(-540-(x-540)*(z-1)/max(z,.01) if 0 else -540-(x-540)*min(1,(z-1)*2),-540-(y-540)*min(1,(z-1)*2)); return c
    def __exit__(s,*e): s.a[0].restore()
def light(rim,k=.45,off=(1.6,-1.6),amb=1.,dark='140a10',ra=.9): st.rim=hx(rim); st.k=k; st.off=off; st.amb=amb; st.dark=hx(dark); st.ra=ra; st.fl=1
def birds(c,t,n,x,y,col,v=40):
    for i in range(n): X=x+i*46+v*t+18*sin(i*7); Y=y+30*sin(i*2.3)+8*sin(t+i); f=9*sin(t*7+i); c.drawPath(path([(X-16,Y-f),('q',X-7,Y-5,X,Y),('q',X+7,Y-5,X+16,Y-f)],False),P(col,1,stroke=3))
def skyline(c,y,col,L):
    for f,x,s in L: f(c,x,y,s,col)
AYU=[(prang,150,1.0),(chedi,265,.9),(hall,380,.9),(prang,520,1.35),(chedi,650,1.15),(chedi,745,1.0),(hall,870,1.0),(prang,985,.85)]
def rider(t,sw=165,arm=150,tk=0): return lambda c:fig(c,-4,-122,1,dict(lean=8+2*sin(t*8),hF=58,kF=62,hB=50,kB=60,aF=arm+4*sin(t*5),eF=10,aB=50,eB=30),'tak',1,t,itF=('sword',sw+6*sin(t*5)),root=True,talk=tk)
MEN=('sol','sol2','sol3')
def s01(c,t,u):
    z=1+.02*u; sky(c,[(28,8,18),(120,24,20),(238,104,36),(255,190,90)],[0,.32,.6,.72]); glow(c,540,640,760,(255,120,40),.5+.08*sin(t*7))
    with cam(c,540,560,z,.4): [smoke(c,x,640,t,12,170,620,(40,14,20),.5,.35,i) for i,x in enumerate((200,520,860))]
    with cam(c,540,600,z,.7):
        skyline(c,676,(66,18,24),[(chedi,60,.7),(prang,330,.8),(hall,600,.7),(chedi,800,.8),(hall,1030,.7)]); [flame(c,x,676,60+20*(i%3),110+50*(i%2),t+i,i*7.7) for i,x in enumerate(range(40,1080,130))]
    with cam(c,540,620,z,1.): skyline(c,720,(30,9,16),AYU); wall(c,-60,1140,740,46,(24,8,14)); [flame(c,x,y,w,h,t+i*.7,i*3.3) for i,(x,y,w,h) in enumerate(((385,560,70,150),(860,560,80,170),(640,600,50,120),(150,560,44,100),(230,700,60,110),(480,705,70,130),(760,705,60,120),(990,660,60,140)))]
    water(c,738,t,(120,34,22),(20,8,16),(255,170,70))
    light('ff9a3c',.72,(-1.2,-2.2))
    with cam(c,540,760,z,1.25):
        for i,(x,k,s) in enumerate(((880,'old',.95),(1010,'wom',.92),(1130,'sol3',.98),(1260,'wom',.86),(1390,'old',.9),(750,'sol2',.9))): X=x-46*u; ph=t*4.4+i*1.4; fig(c,X,985+(i%2)*14,s,dict(walk(ph,20,14,13),aF=70,eF=40),k,-1,t,itF=('bundle',0) if i%3!=2 else None)
        c.drawPath(path([(-200,985),('q',300,960,700,984),('q',1000,994,1300,975),(1300,1300),(-200,1300)]),P((14,6,12)))
    embers(c,t,90)
def forest_bg(c,t,px,far,mid,near,y=700):
    for d,col,s,step in((.25,far,.8,150),(.55,mid,1.15,210)):
        o=-(px*d)%step
        for i in range(-1,int(1500/step)+1): k=i+math.floor(px*d/step); tree(c,i*step+o,y+ (20 if s>1 else -30),s*(1+.16*sin(k*2.7)),col,seed=k*7+int(s*10),t=t)
        bush(c,-60,1160,y+(30 if s>1 else -20),34*s,col,seed=int(s*9))
def s02(c,t,u):
    px=330*u; a3=ss((t-AT['a3']+.5)/1.2); sky(c,[(6,10,28),(18,34,66),(54,78,104)],[0,.55,.8]); [cloud(c,200+i*330-12*t%200,170+60*(i%2),420,(20,30,54),.8,i) for i in range(4)]; moon(c,820,210,58,(214,224,232))
    if (t*1.0)%3.7<.16: c.drawRect(skia.Rect.MakeWH(W,H),P((180,200,255),.22))
    with cam(c,560,560,1+.42*a3,.5): skyline(c,640,(20,30,50),[(f,(x-px*.06)*.8+150,s*.55) for f,x,s in AYU]); [flame(c,(80+i*150-px*.12)%1200-60,655,16,34,t+i,i*5) for i in range(8)]
    with cam(c,560,560,1+.42*a3,1): forest_bg(c,t,px,(16,26,42),(10,17,30),None,740)
    light('9fc0ea',.40,(1.6,-1.8),.95,'0a0e18')
    with cam(c,600,700,1+.55*a3,1):
        c.drawRect(skia.Rect.MakeLTRB(-600,820,1700,1700),P((8,12,20))); grass(c,-60,1160,826,40,(8,12,20),t,1)
        r=random.Random(5)
        for i in range(9): X=440-i*92+26*sin(t*.9+i*2); fig(c,X,856+(i%3)*16,.92+.05*(i%3),dict(run(t*11+i*1.3),aF=60,eF=30),MEN[i%3],1,t,itF=(('spear',112),('sword',130),('torch',160))[i%3])
        horse(c,680+20*sin(t*.8),868,1.18,t*10.5,1,t=t,rider=rider(t,112,96))
        for i in range(3):                       # besiegers in the way are knocked down one after another
            q=(u*330-900*i-700); X=1250-q
            if -200<X<1300: k=ss((820-X)/160); c.save(); c.translate(X,866); c.rotate(-82*k); fig(c,0,0,.95,dict(run(t*8),aF=90,eF=20),'bur',-1,t,itF=('spear',-95)); c.restore()
        for i in range(8): v=(t*1.1+i*.37)%1.6; X=1200-v*980; Y=430+i*22+260*v*v; c.save(); c.translate(X,Y); c.rotate(-math.degrees(math.atan2(520*v,980))); c.drawLine(-34,0,34,0,P((150,160,180),.9,stroke=2.4)); c.restore()
    with cam(c,560,560,1.,1): grass(c,-40,1120,1090,120,(4,6,12),t,3,14)
    rain(c,t,120,.32,sl=.35)
def s03(c,t,u):
    sky(c,[(20,8,24),(110,28,34),(240,130,56)],[0,.55,.85]); z=1+.03*u; glow(c,540,470,620,(255,170,80),.5)
    with cam(c,540,470,z,.5): c.drawCircle(540,440,270,P((255,206,120))); [cloud(c,150+i*300+9*t,250+130*(i%3),460,(120,36,40),.55,i+3) for i in range(5)]
    light('ffe2a0',.5,(1.8,-1.6)); birds(c,t,7,-60,220,(50,14,24),70)
    with cam(c,540,600,z,1):
        c.drawPath(path([(-300,1300),(-300,860),('c',100,850,260,742,470,726),('q',640,716,760,790),('q',900,860,1400,880),(1400,1300)]),P((22,8,16))); horse(c,535,750,1.5,.0,.2,rear=30+3*sin(t*1.8),t=t,rider=rider(t,172,168))
    embers(c,t,60)
def s04(c,t,u):
    px=95*u; d=ss((t-AT['a6']+.8)/2.2); C=lambda a,b:mix(hx(a),hx(b),d)
    sky(c,[C('0c1826','5a3a5a'),C('24404e','e08a5c'),C('4a6a70','ffd890')],[0,.5,.72]); 
    if d: glow(c,900,560,700,(255,200,110),.7*d); c.drawCircle(900,600,70,P((255,236,180),d))
    forest_bg(c,t,px,C('28444c','b06a50'),C('162a32','6a3438'),None,740)
    for i in range(7): X=(i*70-260+u*9); fig(c,X,752,.42,walk(t*6+i),'bur',1,t,itF=('torch',165)) if d<.9 else 0
    light('bcd4dc' if d<.5 else 'ffd890',.5-.08*d,(1.6,-1.8),.85)
    c.drawPath(path([(-100,850),('q',300,836,600,856),('q',900,872,1200,846),(1200,1200),(-100,1200)]),P(C('0c171c','2c1420')))
    for i in range(10): X=790-i*118+(12*sin(t*.5+i)); fig(c,X,884+(i%2)*18,1.02,dict(walk(t*5.2+i*1.1,24,12,10+4*sin(i)),**({} if i%3 else dict(aF=60,eF=60))),MEN[i%3],1,t,itF=(('spear',172),('flag',176),('bundle',0),('spear',168))[i%4])
    horse(c,925,892,1.12,t*5.2,.5,t=t,rider=lambda c:fig(c,-4,-122,1,dict(lean=4,hF=58,kF=62,hB=50,kB=60,aF=52,eF=34,aB=44,eB=30,head=4*sin(t*.8)),'tak',1,t,root=True))
    o=-(px*1.7)%560
    for i in range(-1,3): tree(c,i*560+o,1200,2.5,C('060c10','1a0a12'),seed=i+int(px*1.7//560),t=t,crown=False)
    grass(c,-40,1120,1090,130,C('060c10','1a0a12'),t,3,14)
    if d<1: rain(c,t,int(150*(1-d)),.4*(1-d))
GEO=dict(ay=(100.57,14.35,'อยุธยา'),nn=(101.21,14.2,'นครนายก'),pc=(101.37,14.05,'ปราจีนบุรี'),cc=(101.07,13.69,'ฉะเชิงเทรา'),cb=(100.98,13.36,'ชลบุรี'),ry=(101.28,12.68,'ระยอง'),ch=(102.10,12.61,'จันทบุรี'))
gx=lambda lo,la:(150+(lo-100.05)*355,190+(14.55-la)*300)
SEA=[gx(*q) for q in((99.2,11.2),(99.75,12.0),(99.98,12.6),(100.05,13.1),(100.0,13.36),(100.25,13.5),(100.55,13.53),(100.85,13.48),(100.97,13.36),(100.92,13.17),(100.87,12.95),(100.85,12.68),(100.95,12.61),(101.25,12.65),(101.45,12.62),(101.7,12.6),(101.85,12.5),(102.05,12.43),(102.25,12.2),(102.5,11.95),(102.8,11.6),(102.9,11.0))]
def s05(c,t,u):
    c.clear(skia.Color(214,176,116)); glow(c,540,480,900,(60,46,20),.6); r=random.Random(3)
    for i in range(60): c.drawCircle(r.random()*W,r.random()*H,r.uniform(20,120),P((150,104,56),.05,blur=20))
    with cam(c,560,440,1+.018*u,1):
        c.drawPath(smooth(SEA),P((96,132,132),.75)); c.drawPath(smooth(SEA),P((92,52,30),1,stroke=5)); st.ra=0
        for i in range(16): x,y=300+150*(i%4)+40*(i//4%2),760+58*(i//4); c.drawPath(path([(x-16,y),('q',x-8,y-8+2*sin(t*2+i),x,y),('q',x+8,y+8,x+16,y)],False),P((60,96,100),.8,stroke=3)) if x<560 or y>880 else 0
        L=[gx(*GEO[k][:2]) for k in GEO]; p=skia.Path(); p.moveTo(*L[0])
        for a,b in zip(L,L[1:]): p.quadTo((a[0]+b[0])/2+18,(a[1]+b[1])/2-14,*b)
        m=skia.PathMeasure(p,False); n=m.getLength(); q=ss((u-.5)/8.2); seg=skia.Path(); m.getSegment(0,n*q,seg,True); pa=P((160,30,26),1,stroke=8); c.drawPath(seg,P((250,226,170),.9,stroke=15)); pa.setPathEffect(skia.DashPathEffect.Make([20,14],0)); c.drawPath(seg,pa)
        light('fff0c0',.12,(1.2,-1.4)); f=[0,.17,.24,.40,.52,.75,1]
        flame(c,L[0][0],L[0][1]-14,34,66,t,3); chedi(c,L[0][0]-64,L[0][1]+6,.42,BROWN,True)
        for i,(k,(x,y)) in enumerate(zip(GEO,L)):
            a=ss((q-f[i]*.96)*14+ (1 if i==0 else 0))
            if a>0: c.drawCircle(x,y,11*a,P((70,24,20))); c.drawCircle(x,y,6*a,P((250,210,110)) ); im,dx,dy=LAB[k]; c.drawImage(im,x+dx,y+dy,skia.SamplingOptions(),P((0,0,0),a))
        ps,tg=m.getPosTan(n*min(q,.999)); 
        if q<1: horse(c,ps.fX,ps.fY-8,.5,t*10,.9 if 0<q<1 else 0,t=t,rider=rider(t),flip=1 if tg.fX>-.2 else -1)
        else: wall(c,L[-1][0]-40,L[-1][0]+60,L[-1][1]-16,26,(92,40,30),16)
        k=t-AT['b2']
        for i,(dl,x,y) in enumerate(((.3,215,800),(1.5,890,640),(2.7,830,480))):
            a=ss((k-dl)/.5)
            if a>0:
                c.save(); c.translate(x,y+20*(1-a)); c.scale(a,a)
                if i==0: junk(c,0,10,.62,t,oars=False,men=0)
                elif i==1: [pot(c,-40+j*40,20-(26 if j==1 else 0),.6) for j in(0,2,1)]
                else: [fig(c,-60+j*40,30,.62,dict(aF=165 if j%2 else 20,eF=10),(('sol','wom','old','sol2')[j]),1,t) for j in range(4)]
                c.restore()
def dusk(c,t,glowx=820):
    sky(c,[(24,16,44),(96,40,62),(226,110,66),(255,196,110)],[0,.35,.58,.7]); glow(c,glowx,650,560,(255,160,80),.55); [cloud(c,100+i*290+6*t,190+80*(i%3),440,(70,30,58),.6,i+11) for i in range(5)]
def chan(c,y,col,z=1.,gate=True):
    wall(c,560,1700,y,96,col,36)
    for x in(600,1010): c.drawRect(skia.Rect.MakeLTRB(x-44,y-150,x+44,y),P(col)); hall(c,x,y-146,.55,col)
    [chedi(c,x,y-90,.62,mix(col,(255,170,100),.12)) for x in(720,900)]; hall(c,810,y-80,.8,mix(col,(255,170,100),.1))
def camp(c,t,eat=0,stand=0):
    """tired soldiers around the pots"""
    for i,(x,f) in enumerate(((90,1),(215,1),(335,1),(560,-1),(690,-1))):
        r=ss(stand*1.6-i*.12); b=2*sin(t*1.5+i)
        if r<.98 and r<=.02: e=eat*max(0,sin(t*3.4+i*1.7)); fig(c,x,936+(i%2)*22,1.12,dict(lean=8+b+6*eat,head=16-10*eat+b,hF=126,kF=152,hB=112,kB=146,aF=48+30*e,eF=50+62*e,aB=34,eB=50),MEN[i%3],f,t,itF=('bowl',0) if eat else None,root=False)
        else: fig(c,x,936+(i%2)*22,1.12,dict(lean=8*(1-r),head=8*(1-r),hF=126*(1-r)+10,kF=152*(1-r)+4,hB=112*(1-r)-8,kB=146*(1-r)+4,aF=40+110*r,eF=40-20*r,aB=20,eB=30),MEN[i%3],1,t,itF=('sword',165))
def fire(c,x,y,t,s=1.): [c.drawPath(taper((x-40*s,y-4+i*4),(x+40*s,y+6-i*5),6*s,5*s),P((40,18,16))) for i in range(3)]; flame(c,x,y-2,56*s,96*s,t,2); glow(c,x,y-40,420*s,(255,130,50),.33+.05*sin(t*11))
def s06(c,t,u):
    z=1.16+.02*u; dusk(c,t)
    with cam(c,640,620,z,.6): c.drawPath(path([(-200,760),('q',300,650,700,690),('q',1000,650,1400,700),(1400,1300),(-200,1300)]),P((72,30,46))); chan(c,694,(60,24,42)); [palm(c,x,730,.8,(52,20,36),t,i) for i,x in enumerate((60,180,470,1060))]
    light('ffb060',.42,(1.8,-1.4))
    with cam(c,640,800,z,1):
        c.drawPath(path([(-200,890),('q',400,850,1300,880),(1300,1300),(-200,1300)]),P((28,11,22))); camp(c,t); fire(c,450,950,t); pot(c,450,922,1.0)
        fig(c,900,930,1.34,dict(lean=1,head=-2+2*sin(t*.7),aF=8,eF=30,aB=-14,eB=20),'tak',1,t,itB=('sword',20))
    grass(c,-40,1120,1086,70,(14,6,14),t,4,13); embers(c,t,26)
B5=AT['b5']+3.6                                 # the blow lands on "ทุบ"
def s07(c,t,u):
    tt=AT['t1']-.45; b6=AT['b6']-.35
    if t<tt:                                     # eat, then smash
        z=1.18+.03*max(0,t-B5); dusk(c,t); c.drawPath(path([(-200,760),('q',300,650,700,690),('q',1000,650,1400,700),(1400,1300),(-200,1300)]),P((72,30,46))); chan(c,694,(60,24,42)); light('ffb060',.42,(1.8,-1.4))
        k=t-B5; shk=9*exp_(k) if k>0 else 0
        with cam(c,760,800,z,1,shk*sin(t*60)):
            c.drawPath(path([(-200,890),('q',400,850,1300,880),(1300,1300),(-200,1300)]),P((28,11,22))); camp(c,t,eat=1-ss((t-B5+.6)/.5)); fire(c,450,950,t)
            for i,x in enumerate((850,940,1030)):
                d=k-(0,.75,1.4)[i]
                if d<0: pot(c,x,968-(i%2)*8,1.25)
                else: smash(c,x,968,1.25,d,i+2)
            w=0
            for i,dl in enumerate((0,.75,1.4)): v=k-dl; w=max(w,ss((v+.55)/.4)*(1-ss((v+.12)/.13)) if v<.05 else 0)
            v=ss((k+.9)/.5); hit=1-w; X=755+90*ss((k+.05-.2)/.4)*.9+85*ss((k-.9)/.35); fig(c,X-30,944,1.34,dict(lean=4+26*v*hit-8*w,head=8*v,aF=14+(150*w+36*(1-w))*v,eF=18,aB=-20,eB=25,hF=14+16*v,kF=22*v,hB=-12-10*v,kB=8),'tak',1,t,itF=('sword',(170*w+58*(1-w))*v+15*(1-v)))
        embers(c,t,26)
    elif t<b6:                                   # the order
        k=t-tt; sky(c,[(20,10,30),(110,34,44),(240,120,60)],[0,.5,.9]); glow(c,860,560,640,(255,150,70),.6); z=1+.025*k; light('ffc070',.3,(1.4,-1.1))
        with cam(c,600,560,z,.4): c.drawPath(path([(-200,880),('q',500,800,1400,850),(1400,1300),(-200,1300)]),P((64,24,38))); chan(c,850,(54,20,36))
        [fig(c,90+i*105,1090+(i%2)*26,1.7,dict(aF=30+120*ss((t-EN['t1']+.9)/.4)+6*sin(t*6+i),eF=20,head=-6),MEN[i%3],1,t,itF=(('spear',178) if i%2 else ('sword',170))) for i in range(3)]
        a=ss((t-AT['t1']-.1)/.5); b=ss((t-AT['t1']-2.9)/.4); g=6*sin(t*2.3)
        with cam(c,560,520,z,1): fig(c,500,1390,4.3,dict(lean=2+3*b,head=-3+3*sin(t*1.8),aF=20+(74+g)*a-30*b,eF=18-10*a+50*b,aB=-12,eB=40),'tak',1,t,itF=('sword',20+74*a+80*b+g),talk=talk(t))
        embers(c,t,50)
    else:                                        # no way back
        k=t-b6; dn=ss(k/7); sky(c,[mix((24,16,44),(8,10,30),dn),mix((110,44,62),(24,28,60),dn),mix((226,120,70),(70,60,96),dn)],[0,.5,.75]); stars(c,t,70,dn); moon(c,250,240,46) if dn>.3 else 0
        with cam(c,640,620,1.05,.6): c.drawPath(path([(-200,760),('q',300,650,700,690),('q',1000,650,1400,700),(1400,1300),(-200,1300)]),P(mix((72,30,46),(22,22,44),dn))); chan(c,694,mix((60,24,42),(16,16,36),dn)); [c.drawCircle(x,560,5,P((255,190,90))) for x in(600,1010,720,900)]
        light('ffb060',.45,(1.6,-1.6)); c.drawPath(path([(-200,890),('q',400,850,1300,880),(1300,1300),(-200,1300)]),P((18,9,20))); fire(c,450,945,t,.8); camp(c,t,0,ss((t-AT['b6']-4.0)/2.4)); [smash(c,x,985,1.3,9,i+2) for i,x in enumerate((800,900,1000))]
        fig(c,900,925,1.34,dict(aF=20+130*ss((t-AT['b6']-5)/1),eF=20,aB=-14,eB=20),'tak',1,t,itF=('sword',20+145*ss((t-AT['b6']-5)/1))); embers(c,t,26)
exp_=lambda k:math.exp(-6*k)
HIT=AT['t2']+2.75                                # the elephant reaches the gate
def night(c,t,d=0): sky(c,[mix((8,8,26),(60,50,90),d),mix((24,24,58),(210,120,96),d),mix((64,44,72),(255,210,130),d)],[0,.5,.75]); stars(c,t,90,1-d)
def gate(c,t,x,y,br):
    col=(58,34,44); wall(c,x-900,x-150,y,250,col,44,True); wall(c,x+150,x+900,y,250,col,44,True)
    if br<0: c.drawRect(skia.Rect.MakeLTRB(x-112,y-240,x+112,y),P((50,28,24))); [part(c,path([(x+d*4,y-240),(x+d*108,y-240),(x+d*108,y),(x+d*4,y)]),BROWN) for d in(-1,1)]; [c.drawCircle(x+a*26,y-40-b*50,4,P(sh(GOLD))) for a in(-3,-2,-1,1,2,3) for b in range(4)]
    else:
        c.drawRect(skia.Rect.MakeLTRB(x-112,y-240,x+112,y),P((236,140,60))); glow(c,x,y-110,260,(255,150,60),.5); r=random.Random(8)
        for i in range(16): T=min(br,1.5); X=x+r.uniform(-90,90)+r.uniform(60,420)*T; Y=min(y+6,y-r.uniform(40,230)-r.uniform(40,420)*T+620*T*T); c.save(); c.translate(X,Y); c.rotate(r.uniform(0,360)+r.uniform(-300,300)*T); part(c,path([(-9,-46),(9,-40),(7,44),(-8,48)]),BROWN); c.restore()
    for d in(-1,1): part(c,path([(x+d*108,y),(x+d*108,y-300),(x+d*176,y-300),(x+d*176,y)]),col)
    part(c,path([(x-190,y-236),(x+190,y-236),(x+190,y-300),(x-190,y-300)]),col); hall(c,x,y-296,1.15,col,True)
def s08(c,t,u):
    t2=AT['t2']-.4; dawn=ss((t-AT['c2']+.4)/2.6)
    if t<t2:                                     # war drum
        k=t-T0['s08']; night(c,t); moon(c,800,230,64); light('ffb060',.35,(1.6,-1.5)); z=1+.03*k
        with cam(c,560,600,z,1):
            c.drawPath(path([(-200,860),('q',500,830,1400,866),(1400,1300),(-200,1300)]),P((16,10,24))); [fig(c,40+i*70,872,.8,dict(aF=30,eF=30),MEN[i%3],1,t,itF=(('torch',170) if i%4==1 else ('spear',178))) for i in range(16)]
            q=(t-AT['c1'])*2*pi/1.0; a=max(0,sin(q)); b=max(0,sin(q+pi)); v=3*max(0,cos(q*2))
            part(c,path([(560,980),(620,860),(640,860),(590,980)]),BROWN); part(c,path([(880,980),(820,860),(800,860),(850,980)]),BROWN)
            part(c,smooth([(560,640),(720,600),(880,640),(910,760),(880,870),(720,905),(560,870),(530,760)]),RED); [part(c,skia.Path().addCircle(566+i*0,650+i*26,5),GOLD) for i in range(9)]; [part(c,skia.Path().addCircle(876,650+i*26,5),GOLD) for i in range(9)]
            e=skia.Path(); e.addOval(skia.Rect.MakeXYWH(520-v,640,76+v*2,236)); part(c,e,CREAM); c.drawCircle(556,758,20,P(sh(BROWN)))
            for i in range(3): w=((t-AT['c1'])*2+i/3)%1; c.drawOval(skia.Rect.MakeXYWH(556-60-160*w,758-120-150*w,120+320*w,240+300*w),P((255,190,110),.4*(1-w),stroke=4))
            fig(c,380,990,2.3,dict(lean=10+4*a,aF=60+66*a,eF=30,aB=60+66*b,eB=30,hF=24,kF=16,hB=-18,kB=8),'sol',1,t,itF=('stick',84+40*a),itB=('stick',84+40*b))
        embers(c,t,40)
    else:                                        # the elephant breaks the gate
        k=t-HIT; shk=16*math.exp(-3*k) if k>0 else 0; night(c,t,dawn)
        if dawn: glow(c,760,620,700,(255,190,110),.5*dawn)
        z=1.06+.02*(t-t2)
        with cam(c,560,640,z,1,shk*sin(t*55)):
            light('ffb468',.42-.1*dawn,(1.6,-1.6)); chedi(c,930,560,.8,mix((26,20,48),(120,60,70),dawn)); prang(c,300,560,.9,mix((26,20,48),(120,60,70),dawn)); gate(c,t,800,880,k)
            for i in range(9): x=80+i*62 if i<9 else 0; fig(c,x if x<590 else x+390,632,.62,dict(aF=80,eF=20,lean=10),'bur',-1 if x<590 else -1,t,itF=('spear',-70+8*sin(t*3+i))) if (k<0.2 or i%2) and dawn<.3 and x<560 else 0
            for i,x in enumerate((70,330,1010)): flame(c,x,632,16,36,t+i,i*4)
            c.drawRect(skia.Rect.MakeLTRB(-400,878,1600,1700),P(mix((14,9,20),(44,20,26),dawn)))
            xe=(560-190*max(0,-k)) if k<0 else 560+150*min(k,1)+90*max(0,k-1); g=1 if k<0 or k>.5 else .3
            f_=lambda c:fig(c,24,-206,1,dict(lean=6,hF=70,kF=80,hB=60,kB=80,aF=96+20*sin(t*4),eF=5,aB=50,eB=20),'tak',1,t,itF=('sword',108+14*sin(t*4)),root=True,talk=talk(t))
            for i in range(12): X=xe-300-i*72+(120*max(0,k-.4)); fig(c,X,900+(i%3)*18,.92,dict(run(t*10+i*1.7),aF=110+20*sin(t*8+i),eF=20),MEN[i%3],1,t,itF=(('sword',150),('spear',110),('torch',165),('flag',172))[i%4]) if -80<X<1200 else 0
            elephant(c,xe,898,1.12,t*5.2,t,f_,gait=g,raise_=ss((k+1.2)/.8)*(1-ss((k-2)/1)))
            for i in range(9): X=xe-420-i*84+(150*max(0,k-.4)); fig(c,X,936+(i%2)*20,1.05,dict(run(t*10.5+i*2.1),aF=120+20*sin(t*8+i),eF=20),MEN[(i+1)%3],1,t,itF=(('sword',155),('spear',112))[i%2]) if -80<X<1200 else 0
            if k>0: smoke(c,800,900,t,9,150,240,(230,180,130),.45*math.exp(-.7*k),.5,2)
            if dawn>.2: a=ss((dawn-.2)/.5); fig(c,800,636,.8,dict(aF=100,eF=50),'sol',1,t,itF=('flag',178))
        for i in range(10):
            v=(t*1.2+i*.31)%1.5
            if dawn<.2: X=100+v*760; Y=560-420*v+330*v*v+i*14; c.save(); c.translate(X,Y); c.rotate(math.degrees(math.atan2(-420+660*v,760))); c.drawLine(-26,0,26,0,P((170,140,130),.9,stroke=2.2)); c.drawCircle(26,0,4,P((255,170,60),plus=True)); c.restore()
        embers(c,t,70)
        if 0<k<.12: c.drawRect(skia.Rect.MakeWH(W,H),P((255,230,180),.5))
def s09(c,t,u):
    sh_=AT['c4']+3.2
    if t<sh_:                                    # the army grows, row after row
        k=(t-T0['s09'])/(sh_-T0['s09']); sky(c,[(70,60,110),(236,150,100),(255,224,150)],[0,.5,.7]); glow(c,540,560,640,(255,210,130),.55); c.drawCircle(540,560,96,P((255,240,190))); [cloud(c,140+i*300+6*t,180+90*(i%3),460,(250,176,130),.5,i) for i in range(5)]
        bush(c,-60,640,640,22,(150,84,76),4); chan(c,650,(150,84,76)); light('fff0c0',.3,(1.4,-1.8))
        for row in range(7,-1,-1):
            a=ss(k*7.5-row*.62); s=.42+.13*(7-row)**1.05*.8; y=662+(7-row)*46+(7-row)**2*3.2; st.k=.3+.06*row*.5; col=mix((150,84,70),(48,20,26),(7-row)/7); c.drawRect(skia.Rect.MakeLTRB(-20,y-4,1100,1300),P(col)); n=int(1200/(108*s))+1
            for i in range(n): x=-20+i*108*s+(row%2)*50*s; fig(c,x,y+260*(1-a)*0,s,dict(aF=36+100*a*max(0,sin(t*3.2+row*.4)),eF=24),MEN[(i*5+row)%3],1,t,itF=(('spear',179),('spear',179),('sword',165),('flag',179))[(i*3+row)%4 if row%3==0 or (i*3+row)%4<3 else 0]) if (i*37+row*11)%100<=a*104 and a>0 else 0
        n=int(500*10**(ss((k-.15)/.75))); return ('NUM',f'{n:,} คน',ss(k*6))
    # shipyard
    k=t-sh_; sky(c,[(90,130,160),(210,200,170),(255,230,180)],[0,.5,.66]); glow(c,250,430,520,(255,230,160),.5); [cloud(c,100+i*330+8*t,170+70*(i%2),480,(255,246,224),.7,i) for i in range(4)]
    c.drawPath(path([(500,640),('q',760,520,980,560),('q',1100,570,1300,520),(1300,700),(500,700)]),P((110,136,130))); water(c,640,t,(120,164,166),(60,110,120),(255,250,220)); light('fff4d0',.16,(1.3,-1.6))
    junk(c,250+8*t%30,690,.5,t,seed=2,men=2); junk(c,480,664,.34,t,seed=4,men=0,oars=False); [palm(c,x,840,1.3,(52,64,52),t,i) for i,x in enumerate((60,1010))]
    z=1+.02*k
    with cam(c,560,760,z,1):
        c.drawPath(path([(-200,850),('q',300,800,800,836),('q',1000,850,1400,830),(1400,1400),(-200,1400)]),P((196,150,98)))
        g=ss(k/5.5); st.k=.12                     # hull ribs, then planks
        for i in range(12): x=250+i*54; h=130-(abs(i-5.5)*9); part(c,path([(x-6,900),('q',x-22,840,x-26+(i-5.5)*5,900-h),(x-12+(i-5.5)*5,900-h),('q',x-6,846,x+7,900)]),BROWN)
        part(c,path([(210,900),(880,900),('q',960,860,985,740),('q',950,870,890,926),(220,926),('q',160,880,130,760),('q',160,850,210,900)]),hx('7a4a2c'))
        for i in range(int(g*5.99)): y=896-i*22; q=ss(g*6-i); w=26+i*13; part(c,path([(230-w,y),(230-w+(650+2*w)*q,y),(230-w+(650+2*w)*q+6,y-19),(222-w,y-19)]),mix(hx('9a6238'),BROWN,(i%2)*.4))
        for i,(x,y) in enumerate(((170,1000),(400,1010),(640,1004),(880,1012))): a=max(0,sin(t*6.5+i*1.6)); fig(c,x,y,1.12,dict(lean=12,aF=62+78*a,eF=24,hF=20,kF=24,hB=-14,kB=10),('sol3','sol','old','sol2')[i],(1,1,-1,-1)[i],t,itF=('hammer',86+60*a))
        for i in range(3): X=(-160+i*470+88*k)%1500-150; fig(c,X,1080,1.24,dict(walk(t*5+i,22,0,6),aF=165,eF=-12,aB=165,eB=-12),MEN[i],1,t); part(c,taper((X-110,1080-262),(X+130,1080-262),9,9),hx('9a6238'))
        fig(c,1000,930,1.2,dict(aF=60+18*sin(t*2),eF=26),'tak',-1,t)
def s10(c,t,u):
    b=AT['c6']-.35
    if t<b:
        k=t-T0['s10']; sky(c,[(40,26,70),(190,80,80),(255,176,100)],[0,.42,.6]); glow(c,540,600,640,(255,170,90),.6); c.drawCircle(540,585,90,P((255,226,160))); [cloud(c,100+i*280+7*t,170+80*(i%3),440,(120,50,80),.6,i+5) for i in range(5)]
        bush(c,-60,300,612,16,(90,40,60),1); bush(c,800,1140,612,16,(90,40,60),2); [palm(c,x,618,.5,(80,34,54),t,i) for i,x in enumerate((40,130,230,860,960,1050))]; water(c,612,t,(230,130,90),(40,20,54),(255,214,140)); light('ffd890',.42,(1.6,-1.8)); birds(c,t,6,0,260,(80,30,56),46)
        for i,(x,y,s) in enumerate(((760,650,.34),(480,660,.38),(250,680,.46),(930,712,.56),(600,740,.66),(200,790,.86))): junk(c,x-60+k*16*(.5+s),y,s,t,seed=i,men=3 if s>.4 else 0,oars=s>.4)
        X=560+k*22; junk(c,X,930,1.5,t,seed=9,men=0); fig(c,X+128,896+7*sin(t*1.2+9),1.0,dict(aF=92+4*sin(t*2),eF=6,aB=-14,eB=24,hF=16,kF=10),'tak',1,t,itF=('sword',98)); [fig(c,X-110+i*62,890+5*sin(t*1.2+9),.8,dict(aF=34,eF=30),MEN[i%3],1,t,itF=(('spear',178),('flag',178))[i==0]) for i in range(4)]
        w=P((255,226,170),.35,stroke=4); [c.drawPath(path([(X-230-i*40,960+i*16),('q',X,985+i*18+5*sin(t*3+i),X+220+i*30,955+i*16)],False),w) for i in range(4)]
    else:
        k=t-b; sky(c,[(20,8,24),(130,34,30),(250,130,50)],[0,.5,.8]); glow(c,820,640,620,(255,120,40),.6); [smoke(c,x,660,t,10,170,560,(44,16,24),.5,.3,i) for i,x in enumerate((720,980))]; z=1+.03*k; light('ffa24a',.42,(1.6,-1.6)); shk=5*max(0,sin(t*9))**8
        with cam(c,640,680,z,1,shk):
            for i in range(26): x=560+i*24; part(c,path([(x-11,800),(x-11,640+10*(i%2)),(x,612+10*(i%2)),(x+11,640+10*(i%2)),(x+11,800)]),BROWN)
            for x in(660,960): part(c,path([(x-50,800),(x-40,560),(x+40,560),(x+50,800)]),BROWN); part(c,path([(x-70,560),(x,500),(x+70,560)]),hx('8a7040')); fig(c,x,562,.6,dict(aF=80),'bur',-1,t,itF=('spear',-80)) if k<2 else 0
            [flame(c,x,y,w,h,t+i,i*5) for i,(x,y,w,h) in enumerate(((700,640,80,190),(830,660,70,150),(990,600,90,220),(590,700,60,120),(1070,700,70,160)))]
            c.drawRect(skia.Rect.MakeLTRB(-400,798,1700,1700),P((24,9,16)))
            for i in range(5): X=830+i*70+60*k; fig(c,X,850+(i%2)*20,1.,dict(run(t*10+i*2)),'bur',1,t)
            for i in range(11): X=640-i*82+105*k; fig(c,X,880+(i%3)*24,1.08,dict(run(t*10.5+i*1.9),aF=112+22*sin(t*8+i),eF=18),MEN[i%3],1,t,itF=(('sword',150),('spear',108),('flag',172),('sword',140))[i%4]) if X<1000 else 0
            horse(c,420+110*k,968,1.3,t*10.5,1,t=t,rider=rider(t,120,110))
            for i in range(3): w=(t*.9+i*.36)%1.1; c.drawCircle(60+w*820,640-420*w+430*w*w,8,P((20,8,12))); glow(c,60+w*820,640-420*w+430*w*w,44,(255,150,50),.6)
        embers(c,t,110)
def s11(c,t,u):
    d=ss(u/3.6); C=lambda a,b:mix(hx(a),hx(b),d); sky(c,[C('1c0a1c','6ea6c8'),C('7a2420','f8d8a0'),C('f07a34','fff0c4')],[0,.48,.68]); y=690-210*d; glow(c,540,y,760,(255,210,120),.7); c.drawCircle(540,y,92,P((255,244,204)))
    for i in range(12): a=i*30+t*4; q=[(540+cos(math.radians(a+w))*1300,y+sin(math.radians(a+w))*1300) for w in(-4,4)]; c.drawPath(path([(540,y),*q]),P((255,236,170),.10*d,plus=True))
    [cloud(c,60+i*290+8*t,190+80*(i%3),460,C('3a1420','fff6e0'),.6,i) for i in range(5)]; birds(c,t,11,-260,300,C('1c0a1c','6a4a50'),105)
    for f,x,s in AYU: (chedi(c,x,700,s*.8,C('2a0c16','a07a78'),broken=1) if f is chedi and x>600 else f(c,x,700,s*.8,C('2a0c16','a07a78')))
    if d<.9: [flame(c,x,700,60*(1-d),130*(1-d),t+i,i*4) for i,x in enumerate((200,420,640,860))]
    for i in range(6): c.drawPath(path([(-100,720+i*62),('q',300,700+i*62,560,722+i*62),('q',860,744+i*62,1200,716+i*62),(1200,1500),(-100,1500)]),P(mix(C('2a0c14','7aa04c'),C('14060c','3a6a34'),i/5))); grass(c,-40,1120,738+i*62,20+i*7,mix(C('2a0c14','93b858'),C('14060c','4a7c3a'),i/5),t,i,12+i*3)
    light('fff0c0',.25+.4*(1-d),(1.2,-1.8))
    for i,(x,k,f) in enumerate(((180,'old',1),(300,'wom',1),(640,'sol',-1),(770,'wom',-1),(900,'sol3',-1),(1000,'old',-1))): a=ss((u-1.6-i*.25)/.8); fig(c,x,1000+(i%2)*16,1.18,dict(lean=8*(1-a),head=-10*a,aF=20+145*a+6*sin(t*4+i),eF=10,aB=10+145*a+6*sin(t*4+i+1),eB=10),k,f,t)
    grass(c,-40,1120,1086,70,C('0c0408','2a5230'),t,8,13); embers(c,t,int(70*(1-d))+1)
def s12(c,t,u):
    k2=AT['d2']-.4
    if t<k2:
        k=t-T0['s12']; sky(c,[(96,150,190),(250,214,160),(255,238,196)],[0,.45,.58]); glow(c,820,420,560,(255,226,150),.6); [cloud(c,60+i*300+8*t,170+70*(i%3),500,(255,248,228),.75,i) for i in range(5)]; g=ss((t-AT['d1']-2.3)/2.6)
        light('fff6d8',.12,(1.2,-1.4))
        bush(c,-60,1140,622,24,(120,150,110),3)
        for i,(f,x,s,col) in enumerate(((hall,180,.95,hx('c88a50')),(hall,900,.95,hx('c88a50')),(prang,330,.8,hx('d8c090')),(chedi,770,.95,hx('e8d8a8')),(hall,540,1.45,hx('d89a48')))): q=ss(g*2.2-i*.26); c.save(); c.clipRect(skia.Rect.MakeLTRB(-200,0,1300,642)); f(c,x,642+330*(1-q),s,col,True); c.restore()
        wall(c,-60,1140,664,46,hx('e0c8a0'),30,True); part(c,path([(960,664),(970,560),(1090,560),(1100,664)]),hx('e8d8b8')); wall(c,964,1096,562,10,hx('e8d8b8'),22); part(c,taper((1030,560),(1030,430),4,3),BROWN); f=[(1030-0+i*11,440+4*sin(t*6-i*.7)) for i in range(9)]; part(c,smooth(f+[(a,b+40) for a,b in f[::-1]]),RED)
        [palm(c,x,650,.75,(70,104,72),t,i) for i,x in enumerate((60,430,660))]; water(c,662,t,(170,196,186),(60,116,130),(255,252,226)); junk(c,250+k*12,770,.6,t,seed=1); junk(c,840-k*10,730,.44,t,seed=3,flip=-1)
        for i,(x,y,s,v) in enumerate(((180,900,1.,16),(700,960,1.25,-14))):
            X=x+v*k; f_=1 if v>0 else -1; [fig(c,X-(40-j*70)*s*f_,y-8,.86*s,dict(hF=100,kF=120,hB=90,kB=115,aF=58+26*sin(t*3+j),eF=24,lean=8),('wom','sol3')[j],f_,t) for j in range(2)]; part(c,path([(X-170*s,y-26*s),('q',X,y+20*s,X+170*s,y-26*s),('q',X+90*s,y+30*s,X,y+30*s),('q',X-90*s,y+30*s,X-170*s,y-26*s)]),BROWN)
        embers(c,t,20,(255,240,190))
    else:                                        # the coronation
        c.translate(0,50); k=t-k2; sky(c,[(70,16,24),(150,40,36),(220,120,50)],[0,.6,1]); 
        for i in range(24): a=i*15+t*2; c.drawPath(path([(540,470),*[(540+cos(math.radians(a+w))*1300,470+sin(math.radians(a+w))*1300) for w in(-3.5,3.5)]]),P((255,190,80),.16,plus=True))
        glow(c,540,470,640,(255,190,90),.55); light('ffe6a0',.14,(1.4,-1.6)); z=1+.02*k
        with cam(c,540,560,z,1):
            part(c,taper((540,900),(540,60),6,5),GOLD)
            for i in range(5): w=(190-i*30); y=236-i*42; part(c,path([(540-w,y),(540-w*.72,y-32),(540+w*.72,y-32),(540+w,y)]),hx('f6ecd0')); part(c,path([(540-w,y),(540+w,y),(540+w-3,y+13),(540-w+3,y+13)]),GOLD); [part(c,skia.Path().addCircle(540-w+8+j*(2*w-16)/8,y+20+2*sin(t*3+j),4),GOLD,False) for j in range(9)]
            part(c,path([(380,860),(400,520),('q',420,360,540,300),('q',660,360,680,520),(700,860)]),hx('b8782c')); part(c,path([(414,850),(430,530),('q',450,400,540,350),('q',630,400,650,530),(666,850)]),RED)
            for i,w in enumerate((170,230,300,380)): part(c,path([(540-w,820+i*34),(540+w,820+i*34),(540+w+10,856+i*34),(540-w-10,856+i*34)]),mix(GOLD,BROWN,.15+.12*(i%2)))
            part(c,path([(420,752),(640,752),(650,800),(640,822),(420,822),(410,800)]),hx('7a1c24')); part(c,path([(414,744),(646,744),(646,758),(414,758)]),GOLD)
            fig(c,516,752,2.15,dict(lean=0,head=0,hF=88,kF=88,hB=78,kB=80,aF=34,eF=46,aB=24,eB=54),'king',1,t,itF=('sword',172),root=True)
            for i in range(8): f=1 if i<4 else -1; x=(60+i*92) if i<4 else (1020-(i-4)*92); b=4*max(0,sin(t*1.1+i*.5)); fig(c,x,1010+(i%2)*26,1.12,dict(lean=24+b,head=12,hF=96,kF=150,hB=84,kB=146,aF=86,eF=58,aB=80,eB=60),('sol','wom','sol2','old')[i%4],f,t)
        portrait(c,t); petals(c,t)
KIMG=skia.Image.open(f'{HERE}/img/king.webp') if __import__('os').path.exists(f'{HERE}/img/king.webp') else None   # portrait supplied by the user; not in git
KT=AT['d2']+3.0
def portrait(c,t):
    """the supplied portrait fades in on "...becomes King Taksin the Great", slow push-in, lamp glow, falling gold petals"""
    a=ss((t-KT)/.9)
    if a<=0 or KIMG is None: return
    k=t-KT; c.save(); c.translate(0,lift('s12',t)-50); z=1.0+.014*k; w=1080*z; q=w/1296; x=540-w/2; y=-330*(z-1)
    c.drawImageRect(KIMG,skia.Rect.MakeXYWH(x,y,w,1616*q),skia.SamplingOptions(skia.CubicResampler.Mitchell()),P((0,0,0),a))
    glow(c,x+206*q,y+335*q,330+16*sin(t*9)+10*sin(t*23),(255,170,70),(.30+.05*sin(t*11))*a); glow(c,540,y+330*q,620,(255,190,90),.35*(1-ss(k/1.8))*a); c.restore()
def petals(c,t):
    r=random.Random(5)
    for i in range(40): x=(r.random()*1140+40*sin(t+i))%1140-30; y=(r.random()*1100+t*r.uniform(50,110))%1140-30; c.save(); c.translate(x,y); c.rotate(t*70*r.uniform(-1,1)+i*40); c.drawOval(skia.Rect.MakeXYWH(-8,-4,16,4+5*abs(sin(t*2+i))),P((255,214,110),.9)); c.restore()
def s13(c,t,u):
    d4=AT['d4']-.35; d5=AT['d5']-.35
    if t<d4:
        s03(c,t,u*.8); light('ffb060',.35,(1.6,-1.4)); smash(c,840,965,1.5,9,4); smash(c,250,980,1.4,9,7)
    elif t<d5:
        k=t-d4; sky(c,[(24,18,50),(150,70,80),(250,160,100)],[0,.45,.62]); glow(c,540,600,600,(255,170,90),.5); light('ffc880',.4,(1.3,-1.7)); o=60*k
        for row in range(7): s=.34+row*.14; y=640+row*52+row*row*3; st.k=.62-row*.05; c.drawRect(skia.Rect.MakeLTRB(-20,y-3,1100,1300),P(mix((120,54,64),(26,12,22),row/6))); n=int(1300/(100*s))+3; [fig(c,-60+((i*100*s+o*s)%(n*100*s)),y,s,walk(t*5+i*.4+row,20,8),MEN[(i+row)%3],1,t,itF=(('spear',178),('flag',178),('spear',176),('spear',179),('spear',177))[(i+row*2)%5]) for i in range(n)]
    else:
        k=t-d5; z=1+.035*k; sky(c,[(16,10,28),(90,28,40),(236,128,60)],[0,.5,.8]); glow(c,540,560,620,(255,160,80),.65); c.drawCircle(540,560,170,P((255,206,124))); light('ffd08a',.4,(1.6,-1.6))
        with cam(c,540,640,z,1):
            c.drawPath(path([(-200,880),('q',300,850,540,846),('q',800,850,1300,890),(1300,1400),(-200,1400)]),P((20,8,16))); fig(c,560,856,2.0,dict(head=-3+2*sin(t*.8),aF=16+136*ss((k-1.7)/.8),eF=18,aB=-16,eB=26,hF=12,hB=-12,kF=2,kB=2),'tak',1,t,itF=('sword',16+154*ss((k-1.7)/.8)))
            [smash(c,x,y,1.3,9,i+2) for i,(x,y) in enumerate(((250,960),(400,1000),(800,980)))]
        embers(c,t,60)
FN={k:v for k,v in globals().items() if len(k)==3 and k[0]=='s' and k[1:].isdigit()}
# ---------- text ----------
F=lambda n,s:ImageFont.truetype(f'{HERE}/../garuda/Kanit-{n}.ttf',s)
KEEP=['สมเด็จพระเจ้าตากสินมหาราช','พระยาตาก','กรุงธนบุรี','กรุงศรีอยุธยา','เมืองจันทบุรี','โพธิ์สามต้น','แม่น้ำเจ้าพระยา','ตัวรอด','กองทัพพม่า','หม้อข้าว','ในเมืองจันท์','เป็นทาส','ที่สุด','ห้าร้อยคน','ผู้หนึ่ง','กองเรือ','พระองค์']
def text(txt,f,fill,stroke,sw,mw=950):
    ls=[txt]
    if f.getlength(txt)>mw:
        ws=[w for i,p in enumerate(re.split('('+'|'.join(KEEP)+')',txt)) for w in ([p] if i%2 else word_tokenize(p,keep_whitespace=True)) if w]; best=None
        for k in range(1,len(ws)):
            if ws[k][0] in 'ๆ !': continue
            a,b=''.join(ws[:k]).strip(),''.join(ws[k:]).strip(); s=max(f.getlength(a),f.getlength(b))-(230 if ws[k-1]==' ' else 0)
            if best is None or s<best[0]: best=(s,a,b)
        ls=[best[1],best[2]]
    lh=int(f.size*1.46); im=Image.new('RGBA',(W,lh*len(ls)+36)); d=ImageDraw.Draw(im)
    for j,l in enumerate(ls): d.text((W/2,18+lh*(j+.5)),l,font=f,fill=fill,anchor='mm',stroke_width=sw,stroke_fill=stroke)
    return im
def label(tx,col=(74,22,18)): f=F('SemiBold',34); w=int(f.getlength(tx))+20; im=Image.new('RGBA',(w,56)); ImageDraw.Draw(im).text((w/2,26),tx,font=f,fill=col,anchor='mm',stroke_width=5,stroke_fill=(246,222,170)); return skia.Image.fromarray(np.array(im),colorType=skia.kRGBA_8888_ColorType)
LAB={k:(label(v[2]),dx,dy) for (k,v),(dx,dy) in zip(GEO.items(),((-150,-64),(-20,-64),(22,-34),(22,-24),(24,-24),(-60,14),(-60,18)))}
FS=F('SemiBold',50); CUT=dict(a2=['แต่ก่อนหน้านั้นราวสามเดือน','มีชายผู้หนึ่ง พาทหารเพียงห้าร้อยคน','ตีฝ่าวงล้อมพม่าออกไปในความมืด'],a5=['พระองค์พากำลังมุ่งสู่หัวเมืองชายทะเลตะวันออก','ผ่านป่า ผ่านฝน ผ่านการไล่ล่าของกองทัพพม่า'],b6=['ไม่มีหม้อ ไม่มีเสบียง ไม่มีทางถอย','เหลือเพียงดาบในมือ กับหัวใจที่ไม่ยอมเป็นทาส'],c4=['ที่จันทบุรี พระองค์รวบรวมผู้คน','สร้างเรือรบ สะสมอาวุธ','จากห้าร้อยคน กลายเป็นหลายพันคน'],b5=['พระยาตากจึงสั่งให้ทุกคนกินให้อิ่ม','แล้วทุบหม้อข้าวทิ้ง... ต่อหน้าต่อตา'],d1=['พระองค์ไม่ได้กลับไปสร้างอยุธยาเดิม','แต่สร้างราชธานีใหม่ ชื่อว่า กรุงธนบุรี'])
CT=dict(a2=[2.2,5.6],a5=[3.55],b6=[4.0],c4=[3.3,6.3],b5=[3.2],d1=[3.35])       # seconds into the line, read off the pauses in the takes
SUB=[]
for l in LN:
    p=CUT.get(l[4],[l[3]]); e=[l[0]-.05]+[l[0]+x for x in CT.get(l[4],[])]+[l[1]+.15]
    for x,a0,b0 in zip(p,e,e[1:]): SUB.append((a0,b0,text(x,FS,(255,218,120) if l[2]=='T' else (255,250,238),(30,8,12),8),l[2]))
fc=F('SemiBold',34); CHIP=Image.new('RGBA',(int(fc.getlength('พระยาตาก'))+50,56)); _d=ImageDraw.Draw(CHIP); _d.rounded_rectangle((2,2,CHIP.width-3,53),20,fill=(110,26,28,235),outline=(255,218,120),width=3); _d.text((CHIP.width/2,27),'พระยาตาก',font=fc,fill=(255,218,120),anchor='mm')
G2=(250,204,104); K2=(40,8,14)
TITLE=[(EN['a4']+.15,T1['s03']-.1,[(text('พระเจ้าตาก',F('Bold',170),G2,K2,14),805,0),(text('เส้นทางกู้ชาติ',F('SemiBold',84),(255,244,220),K2,10),960,.3)]),
 (EN['c7']-1.0,T1['s11']-.1,[(text('๗ เดือน',F('Bold',170),G2,K2,14),330,0)]),
 (EN['d2']+.15,T1['s12']-.1,[(text('๒๘ ธันวาคม พ.ศ. ๒๓๑๐',F('Bold',84),G2,K2,11),905,0),(text('วันปราบดาภิเษก',F('SemiBold',54),(255,244,220),K2,8),1000,.2)])]
VIG=np.clip(((np.mgrid[0:H,0:W][1]-540)/760)**2+((np.mgrid[0:H,0:W][0]-540)/760)**2-.25,0,1)[...,None].astype(np.float32)*.55; GR=np.clip((np.arange(H)-770)/220,0,1)[:,None,None].astype(np.float32)*.62
_r=np.random.default_rng(2); import cv2; TEX=(1+cv2.GaussianBlur(_r.normal(0,1,(H,W)).astype(np.float32),(0,0),1.1)*.06+cv2.resize(_r.normal(0,1,(27,27)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*.022)[...,None]; MUL=TEX*(1-VIG)*(1-GR)
LIFT=dict(s01=105,s02=50,s03=20,s04=60,s05=78,s06=125,s07=125,s08=70,s09=90,s10=105,s11=125,s12=95,s13=30)
def lift(im,t):                                  # keep the action above the subtitles
    if im=='s07' and AT['t1']-.45<=t<AT['b6']-.35: return 90
    if im=='s12' and t>=AT['d2']-.4: return 110
    if im=='s13' and t>=AT['d5']-.35: return 90
    return LIFT[im]
SURF=skia.Surface(W,H)
def paint(im,t): c=SURF.getCanvas(); c.clear(skia.ColorBLACK); c.save(); st.fl=1; c.translate(0,-lift(im,t)); x=FN[im](c,t,t-T0[im]); c.restore(); return SURF.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3].astype(np.float32),x
def _cred():                                     # the artist's own mark, carried over from the picture
    K=Image.open(f'{HERE}/img/king.webp').convert('L').crop((22,1512,204,1604)); g=Image.new('RGBA',K.size,(255,236,205,0)); g.putalpha(K.point(lambda v:int(min(1,max(0,(v-105)/90))*235))); return g
CRED=_cred() if KIMG is not None else None
def ease(u): u=min(1,max(0,u)); return 1-(1-u)**3
def alpha(im,a):
    if a>=1: return im
    im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*a))); return im
def frame(t):
    k=max(i for i,s in enumerate(SC) if s[0]<=t); a,im,_=SC[k]; b,ex=paint(im,t); u=(t-a)/.35
    if k and u<1: b=paint(SC[k-1][1],t)[0]*(1-u)+b*u
    fr=Image.fromarray(np.clip(b*MUL,0,255).astype(np.uint8)).convert('RGBA')
    if ex: g=text(ex[1],F('Bold',120),G2,K2,12); fr.alpha_composite(alpha(g,ex[2]),(0,150))
    if CRED and im=='s12' and t>KT: fr.alpha_composite(alpha(CRED,ss((t-KT)/.9)),(872,26))
    for t0,t1,L in TITLE:
        if t0<=t<t1: [fr.alpha_composite(alpha(g,q),(0,int(y+30*(1-q))-g.height//2)) for g,y,dl in L for q in [max(0,min(1,min(ease((t-t0-dl)/.45),(t1-t)/.3)))]]
    for a0,b0,g,sp in SUB:
        if a0<=t<b0:
            if any(t0<=t<t1 and L[0][1]>700 for t0,t1,L in TITLE): continue
            y=966-g.height//2; fr.alpha_composite(g,(0,y)); fr.alpha_composite(CHIP,((W-CHIP.width)//2,y-CHIP.height+8)) if sp=='T' else None
    fr=fr.convert('RGB'); q=min(1,t/.6,(DUR-t)/.9); return fr if q>=1 else Image.blend(Image.new('RGB',(W,H)),fr,max(0,q))
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[float(x) for x in sys.argv[3:]]; z=480; n=4; o=Image.new('RGB',(n*z,(len(ts)+n-1)//n*z)); [o.paste(frame(t).resize((z-4,z-4),Image.LANCZOS),(i%n*z,i//n*z)) for i,t in enumerate(ts)]; o.save(sys.argv[2],quality=88)
    else:
        a,b=float(sys.argv[2]),float(sys.argv[3]); ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for n in range(round(a*30),round(b*30)): ff.stdin.write(frame(n/30).tobytes())
        ff.stdin.close(); sys.exit(ff.wait())

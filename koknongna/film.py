"""python3 film.py still OUT t... | seg T0 T1 OUT   (env WORK = folder made by shots.py)"""
import sys,os,math,random,subprocess,functools,glob
import numpy as np,skia,cv2
from PIL import Image,ImageDraw,ImageFont
from timeline import *; from shotlist import SHOTS,FLASH
W,H=1080,1920; HERE=os.path.dirname(os.path.abspath(__file__)); WK=os.environ['WORK']; sin,cos,pi=math.sin,math.cos,math.pi
G0,G1,CREAM,GOLD=(9,48,38),(20,92,66),(255,248,228),(255,205,86); COL={1:(18,160,140),2:(58,120,236),3:(232,84,72)}
CX0,CY0,CW,CH=40,296,1000,1130
def P(c,a=1.,stroke=0,blur=0): 
    p=skia.Paint(AntiAlias=True,Color=skia.Color(*[int(max(0,min(255,v))) for v in c],int(255*max(0,min(1,a)))))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    return p
ss=lambda x:(lambda v:v*v*(3-2*v))(min(1,max(0,x))); out=lambda x:1-(1-min(1,max(0,x)))**3
def back(x): x=min(1,max(0,x)); return 1+2.4*(x-1)**3+1.4*(x-1)**2
SO=skia.SamplingOptions(skia.CubicResampler.Mitchell()); RR=lambda x,y,w,h,r:skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x,y,w,h),r,r)
def ski(im): return skia.Image.fromarray(np.ascontiguousarray(np.array(im.convert('RGBA'))),colorType=skia.kRGBA_8888_ColorType)
@functools.lru_cache(400)
def T(t,s,col=CREAM,sc=None,sw=0,f='Bold'):
    F=ImageFont.truetype(f'{HERE}/../garuda/Kanit-{f}.ttf',s); L=t.split('|'); w=int(max(F.getlength(l) for l in L))+2*sw+20; lh=int(s*1.42); im=Image.new('RGBA',(w,lh*len(L)+2*sw+10),(0,0,0,0)); d=ImageDraw.Draw(im)
    for i,l in enumerate(L): d.text((w/2,sw+5+lh*(i+.5)),l,font=F,fill=col,anchor='mm',stroke_width=sw,stroke_fill=sc)
    return ski(im)
def txt(c,im,x,y,a=1.,s=1.,al='m'):
    w,h=im.width()*s,im.height()*s; x0={'m':x-w/2,'l':x,'r':x-w}[al]; c.drawImageRect(im,skia.Rect.MakeXYWH(x0,y-h/2,w,h),SO,P((0,0,0),a))
@functools.lru_cache(20)
def pho(n): return skia.Image.open(f'{HERE}/img/{n}.jpg')
CNT={n:len(glob.glob(f'{WK}/{n}/*.jpg')) for n in os.listdir(WK) if os.path.isdir(f'{WK}/{n}')}
@functools.lru_cache(12)
def vf(n,i): b=cv2.imread(f'{WK}/{n}/{i:04d}.jpg'); g=cv2.GaussianBlur(b,(0,0),1.6); b=cv2.addWeighted(b,1.45,g,-.45,0); return skia.Image.fromarray(np.ascontiguousarray(cv2.cvtColor(b,cv2.COLOR_BGR2RGBA)),colorType=skia.kRGBA_8888_ColorType)
def cover(c,im,x,y,w,h,fx=.5,fy=.5,z=1.,a=1.):
    k=max(w/im.width(),h/im.height())*z; sw,sh=w/k,h/k; c.drawImageRect(im,skia.Rect.MakeXYWH((im.width()-sw)*fx,(im.height()-sh)*fy,sw,sh),skia.Rect.MakeXYWH(x,y,w,h),SO,P((0,0,0),a),skia.Canvas.kFast_SrcRectConstraint)
def vid(c,n,off,sp,y,u):                       # the lower part of the vertical footage, at full width
    im=vf(n,max(1,min(CNT[n],int((off+max(0,u)*sp)*30)+1))); h=CH/CW*540; z=1+.012*u; w2,h2=540/z,h/z; c.drawImageRect(im,skia.Rect.MakeXYWH(270-w2/2,y+(h-h2)/2,w2,h2),skia.Rect.MakeXYWH(CX0,CY0,CW,CH),SO,P((0,0,0)),skia.Canvas.kFast_SrcRectConstraint)
# ---------- icons, drawn around (0,0) in a box of about 200 ----------
def path(*q):
    p=skia.Path(); p.moveTo(*q[0]); [p.lineTo(*v) if len(v)==2 else p.cubicTo(*v) for v in q[1:]]; return p
def pin(c,col,inner=CREAM): p=path((0,95),(-20,50,-68,20,-68,-28),(-68,-66,-38,-96,0,-96),(38,-96,68,-66,68,-28),(68,20,20,50,0,95)); p.close(); c.drawPath(p,P(col)); c.drawCircle(0,-28,28,P(inner))
def share(c,col,w=17): 
    for a,b in(((-52,0),(50,-58)),((-52,0),(50,58))): c.drawLine(*a,*b,P(col,1,w))
    [c.drawCircle(x,y,30,P(col)) for x,y in((-54,0),(54,-60),(54,60))]
def gift(c,col,op=0,rib=GOLD):
    for x,h,k in((-38,44,(214,128,72)),(38,44,(206,118,62)),(0,62,(232,150,92))):
        if op>0: c.drawOval(skia.Rect.MakeXYWH(x-25,-18-h*op+8,50,64),P(k)); c.drawOval(skia.Rect.MakeXYWH(x-13,-18-h*op+18,12,17),P((255,226,196),.7))
    c.drawRRect(RR(-72,-18,144,104,10),P(col)); c.drawRect(skia.Rect.MakeXYWH(-14,-18,28,104),P(rib)); c.save(); c.translate(0,-70*op); c.rotate(-16*op); c.drawRRect(RR(-84,-52,168,42,9),P([min(255,v+22) for v in col])); c.drawRect(skia.Rect.MakeXYWH(-14,-52,28,42),P(rib)); [c.drawPath(path((0,-52),(s*16,-108,s*74,-104,s*56,-68),(s*46,-52,s*20,-50,0,-52)),P(rib,1,13)) for s in(-1,1)]; c.restore()
def check(c,col,w=22,q=1.): 
    p=path((-44,4),(-12,36),(50,-34)); m=skia.PathMeasure(p,False); s=skia.Path(); m.getSegment(0,m.getLength()*q,s,True); c.drawPath(s,P(col,1,w))
def heart(c,col,a=1.): p=path((0,60),(-90,0,-70,-70,-30,-62),(-10,-60,0,-42,0,-34),(0,-42,10,-60,30,-62),(70,-70,90,0,0,60)); c.drawPath(p,P(col,a))
def icon(c,k,x,y,s,col,**kw): c.save(); c.translate(x,y); c.scale(s,s); (pin,share,gift)[k-1](c,col,**kw); c.restore()
# ---------- background: woven-basket pattern ----------
def bg(c,t):
    c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(0,H)],[skia.Color(*G1),skia.Color(*G0)])))
    o=(t*9)%72
    for j in range(-1,29):
        y=j*72+o; p=skia.Path(); p.moveTo(-40,y)
        for i in range(1,34): p.lineTo(-40+i*36,y+(18 if i%2 else 0))
        c.drawPath(p,P(CREAM if j%2 else GOLD,.045,16))
def confetti(c,t,n=46,a=1.):
    r=random.Random(3)
    for i in range(n): x=(r.random()*1180+34*sin(t*1.3+i))%1180-50; y=(r.random()*2000+t*r.uniform(110,240))%2000-40; q=r.choice([GOLD,(255,120,96),(120,220,190),CREAM]); c.save(); c.translate(x,y); c.rotate(t*r.uniform(-160,160)+i*50); c.scale(1,abs(cos(t*3+i))+.15); c.drawRect(skia.Rect.MakeXYWH(-9,-6,18,12),P(q,.85*a)); c.restore()
def burst(c,x,y,u,col=GOLD,n=14,R=420):
    if 0<u<.8: e=out(u/.8); [c.drawLine(x+cos(i*2*pi/n)*R*e*.62,y+sin(i*2*pi/n)*R*e*.62,x+cos(i*2*pi/n)*R*e,y+sin(i*2*pi/n)*R*e,P(col,1-u/.8,10)) for i in range(n)]
# ---------- header ----------
def sect(t): return 1 if AT['b1']-.35<=t<AT['c1']-.35 else 2 if AT['c1']-.35<=t<AT['d1']-.35 else 3 if AT['d1']-.35<=t<AT['e1']-.4 else 0
NM={1:('เช็กอิน','CHECK IN'),2:('แชร์','SHARE'),3:('รับของที่ระลึก','GIFT')}
def header(c,t):
    k=sect(t)
    if not k:
        txt(c,T('เที่ยวไร่ รับปีใหม่ ๒๕๗๐',74,GOLD,G0,8),540,168); txt(c,T('ศูนย์เรียนรู้ โคก หนอง นา  ไร่วงค์ชารีมีสุข',38,CREAM,G0,5,'SemiBold'),540,248); return
    for i in(1,2,3):
        x=40+(i-1)*342; on=i==k; dn=i<k; c.drawRRect(RR(x,130,316,120,60),P(COL[i] if on or dn else CREAM,1 if on else .55 if dn else .14))
        if on: c.drawRRect(RR(x,130,316,120,60),P(GOLD,1,6))
        c.save(); c.translate(x+62,190); c.scale(.42,.42)
        if dn: check(c,CREAM,26)
        else: (pin,share,gift)[i-1](c,CREAM,**({'inner':COL[i]} if i==1 and on else {'inner':G1} if i==1 else {'rib':COL[i] if on else G1} if i==3 else {}))
        c.restore(); s=1. if NM[i][0]!='รับของที่ระลึก' else .69; txt(c,T(NM[i][0],46),x+(112 if i<3 else 106),177,1 if on or dn else .7,s,'l'); txt(c,T(NM[i][1],26,CREAM,None,0,'SemiBold'),x+112,219,.85 if on or dn else .5,1,'l')
# ---------- shot kinds ----------
def polaroid(c,n,t,u,vf_=False):
    im=pho(n); cover(c,im,CX0,CY0,CW,CH,.5,.5,1.25); c.drawRect(skia.Rect.MakeXYWH(CX0,CY0,CW,CH),P(G0,.62)); e=back(u/.55); w=880; h=w*im.height()/im.width(); cx,cy=540,CY0+CH/2-20
    c.save(); c.translate(cx,cy+60*(1-e)); c.rotate(-2.2+.35*u+6*(1-e)); s=(.86+.14*e)*(1+.012*u); c.scale(s,s); c.drawRRect(RR(-w/2-20,-h/2-20,w+40,h+130,10),P((0,0,0),.4,0,22)); c.drawRRect(RR(-w/2-20,-h/2-20,w+40,h+130,10),P((255,253,246))); cover(c,im,-w/2,-h/2,w,h,.5,.5,1.0)
    cap={'sign1':'ไร่วงค์ชารีมีสุข บ้านหนองแกกลาง','basket_give':'ด้วยรักจากไร่','sign2':'มาด้วยกัน มีสุขด้วยกัน'}[n]; txt(c,T(cap,52,(24,82,60)),0,h/2+56); c.restore()
    if n=='sign1':                                 # camera viewfinder
        a=ss(u/.3); x0,y0,x1,y1=CX0+46,CY0+90,CX0+CW-46,CY0+CH-110
        for x,y,dx,dy in((x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)): c.drawPath(path((x,y+80*dy),(x,y),(x+80*dx,y)),P(CREAM,a,9))
        d=.35+.65*abs(sin(t*5)); c.drawCircle(x0+34,y0-36,13,P((255,70,60),d*a)); c.save(); c.translate(540,cy-20); q=1.25-.25*ss(u/.5); c.scale(q,q); c.drawRRect(RR(-120,-90,240,180,16),P(GOLD,a*(u<.9),5)); c.restore()
    if n=='basket_give': [_ht(c,540+(-1)**i*(400+40*sin(i*2.4)),CY0+CH-120-((t*150+i*150)%900),.34+.1*(i%3),t+i,1-((t*150+i*150)%900)/900) for i in range(6)]
def _ht(c,x,y,s,t,a): c.save(); c.translate(x+20*sin(t*2),y); c.scale(s,s); heart(c,(255,96,104),a); c.restore()
def menu(c,t,u):
    c.drawRect(skia.Rect.MakeXYWH(CX0,CY0,CW,CH),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,CY0),(0,CY0+CH)],[skia.Color(255,196,92),skia.Color(255,238,196)]))); x,y=540,CY0+330
    for i in range(24): a=math.radians(i*15+t*8); c.drawPath(path((x,y),(x+1400*cos(a),y+1400*sin(a)),(x+1400*cos(a+.13),y+1400*sin(a+.13))),P(CREAM,.35))
    e=back(u/.6); txt(c,T('สวัสดีปีใหม่',118,(188,44,40),CREAM,12),540,CY0+190,1,.6+.4*e); txt(c,T('๒๕๗๐',230,(20,92,66),CREAM,14),540,CY0+410,ss(u*2),.6+.4*back((u-.15)/.6)); [burst(c,x_,y_,(u-d)%1.9,q,12,230) for x_,y_,d,q in((180,CY0+300,.3,(232,84,72)),(900,CY0+260,.9,(18,160,140)),(840,CY0+560,1.4,(58,120,236)))]
    for i in(1,2,3):
        q=back((t-AT['a4']-2.2-.5*i)/.5)
        if t>AT['a4']+2.2+.5*i: X=210+(i-1)*330; c.save(); c.translate(X,CY0+840); c.scale(q,q); c.drawRRect(RR(-150,-190,300,390,40),P((0,0,0),.25,0,16)); c.drawRRect(RR(-150,-190,300,390,40),P(COL[i])); c.restore(); icon(c,i,X,CY0+770,.85*q,CREAM,**({'inner':COL[1]} if i==1 else {'rib':COL[3]} if i==3 else {})); txt(c,T(NM[i][0],52 if i<3 else 40),X,CY0+930,1,q); txt(c,T(NM[i][1],32,CREAM,None,0,'SemiBold'),X,CY0+990,.9,q)
def title(c,k,t,u):
    c.drawRect(skia.Rect.MakeXYWH(CX0,CY0,CW,CH),P(COL[k])); x,y=540,CY0+400
    for i in range(20): a=math.radians(i*18+t*10); c.drawPath(path((x,y),(x+1400*cos(a),y+1400*sin(a)),(x+1400*cos(a+.157),y+1400*sin(a+.157))),P(CREAM,.09))
    e=back(u/.55); drop=0 if k!=1 else -420*(1-out(u/.4)); c.drawOval(skia.Rect.MakeXYWH(x-110*e,y+206,220*e,34),P((0,0,0),.22)); icon(c,k,x,y+drop,(2.1+.05*sin(t*6))*(e if k>1 else 1),CREAM,**({'inner':COL[1]} if k==1 else {'op':ss((u-.8)/.5),'rib':GOLD} if k==3 else {})); burst(c,x,y,u-.35)
    if k==3 and u>.8: r=random.Random(1); [c.drawCircle(x+r.uniform(-300,300)*out((u-.8)/.9),y-70-r.uniform(60,420)*out((u-.8)/.9)+260*(u-.8)**2,r.uniform(7,16),P(r.choice([GOLD,CREAM]),max(0,1-(u-.8)/1.5))) for _ in range(34)]
    txt(c,T(f'ข้อ {k}',64,GOLD),540,CY0+700,ss(u*3)); txt(c,T(NM[k][0],150 if k<3 else 122,CREAM),540,CY0+840,1,.7+.3*back((u-.1)/.5)); txt(c,T(NM[k][1],70,CREAM,None,0,'SemiBold'),540,CY0+985,.85*ss((u-.25)*3))
def phone(c,t,u):
    cover(c,pho('sign2'),CX0,CY0,CW,CH,.5,.6,1.5); c.drawRect(skia.Rect.MakeXYWH(CX0,CY0,CW,CH),P(COL[2],.72)); e=back(u/.6); c.save(); c.translate(540,CY0+CH/2+(1-e)*500); c.rotate(-1.5+.6*sin(t*.9)); w,h=700,1050
    c.drawRRect(RR(-w/2-14,-h/2-14,w+28,h+28,70),P((0,0,0),.4,0,26)); c.drawRRect(RR(-w/2-14,-h/2-14,w+28,h+28,70),P((22,24,30))); c.clipRRect(RR(-w/2,-h/2,w,h,56),True); c.drawRect(skia.Rect.MakeXYWH(-w/2,-h/2,w,h),P((250,250,252))); L=-w/2+36; D=(34,40,48); k=t-AT['c2']
    txt(c,T('สร้างโพสต์',42,D),0,-h/2+62); c.drawLine(-w/2,-h/2+108,w/2,-h/2+108,P((215,218,224),1,2)); c.drawCircle(L+38,-h/2+166,38,P(COL[1])); c.save(); c.translate(L+38,-h/2+158); c.scale(.3,.3); heart(c,CREAM); c.restore(); txt(c,T('นักท่องเที่ยวใจดี',36,D),L+92,-h/2+146,1,1,'l')
    on=ss((k-2.35)/.3); z=1+.16*max(0,sin(pi*min(1,max(0,(k-2.35)/.5)))); c.save(); c.translate(L+92,-h/2+194); c.scale(z,z); c.drawRRect(RR(0,-22,186,44,12),P([a+(b-a)*on for a,b in zip((222,226,232),COL[2])])); c.drawCircle(26,0,12,P(CREAM if on>.5 else (120,126,136),1,3)); c.drawOval(skia.Rect.MakeXYWH(21,-12,10,24),P(CREAM if on>.5 else (120,126,136),1,2.5)); c.drawLine(14,0,38,0,P(CREAM if on>.5 else (120,126,136),1,2.5)); txt(c,T('สาธารณะ',28,CREAM if on>.5 else (100,106,116)),50,-1,1,1,'l'); c.restore()
    cap='เที่ยวไร่ รับปีใหม่ มีสุขมากก!'; txt(c,T(cap,38,D,None,0,'SemiBold'),L,-h/2+266,ss((k-.1)/.5),1,'l'); txt(c,T('#ไร่วงค์ชารีมีสุข #โคกหนองนา',34,COL[2],None,0,'SemiBold'),L,-h/2+318,ss((k-.7)/.5),1,'l'); cover(c,pho('sign2'),-w/2,-h/2+352,w,470,.45+.1*sin(t*.3),.85,1.25)
    q=back((k-3.65)/.5) if k>3.65 else 0; yy=-h/2+878; c.drawRRect(RR(L,yy-40,w-72,80,20),P((232,246,243) if q else (240,242,245))); c.save(); c.translate(L+44,yy); s_=.3*(q if q else .8); c.scale(s_,s_); pin(c,(226,64,56) if q else (160,166,176)); c.restore(); txt(c,T('ไร่วงค์ชารีมีสุข บ้านหนองแกกลาง' if q else 'เพิ่มสถานที่เช็กอิน',34,(16,110,94) if q else (130,136,146)),L+84,yy,1,1,'l')
    pr=1+.05*max(0,sin((k-5.4)*9)) if k>5.4 else 1; c.save(); c.translate(0,h/2-68); c.scale(pr,pr); c.drawRRect(RR(-w/2+36,-42,w-72,84,24),P(COL[2])); txt(c,T('แชร์เลย!',44),0,-2); c.restore(); c.restore()
def net(c,t,u):
    c.drawRect(skia.Rect.MakeXYWH(CX0,CY0,CW,CH),skia.Paint(Shader=skia.GradientShader.MakeRadial((540,CY0+CH/2),760,[skia.Color(92,156,255),skia.Color(30,70,170)]))); x0,y0=540,CY0+CH/2; N=[('sign1',.3,-430),('eggs',0,0),('smile',0,0),('drone',0,0),('lime',0,0)]; pos=[(-330,-250),(330,-250),(-300,330),(300,340),(0,-385)]; src=[lambda:vf('drone',30),lambda:pho('baskets'),lambda:vf('smile',40),lambda:vf('lime',40),lambda:vf('hens',90)]
    for i,((dx,dy),g) in enumerate(zip(pos,src)):
        q=back((t-AT['c3']-.3-.3*i)/.45) if t>AT['c3']+.3+.3*i else 0
        if q<=0: continue
        X,Y=x0+dx,y0+dy+10*sin(t*2+i); c.drawLine(x0,y0,x0+(X-x0)*min(1,q),y0+(Y-y0)*min(1,q),P(CREAM,.8,8)); v=(t*1.1+i*.3)%1; c.drawCircle(x0+(X-x0)*v,y0+(Y-y0)*v,13,P(GOLD)); r=140*q; c.drawCircle(X,Y,r+12,P(CREAM)); c.save(); cp=skia.Path(); cp.addCircle(X,Y,r); c.clipPath(cp,True); cover(c,g(),X-r,Y-r,2*r,2*r,.5,.62 if i!=2 else .75,1.05); c.restore()
    r=205*(1+.02*sin(t*5)); c.drawCircle(x0,y0,r+16,P(GOLD)); c.save(); cp=skia.Path(); cp.addCircle(x0,y0,r); c.clipPath(cp,True); cover(c,pho('sign1'),x0-r,y0-r,2*r,2*r,.56,.72,1.7); c.restore(); [_ht(c,x0+(-1)**i*(420+30*sin(i*2.1)),CY0+CH-60-((t*190+i*170)%1050),.3,t+i,1-((t*190+i*170)%1050)/1050) for i in range(6)]
def summ(c,t,u):
    vid(c,'drone2',.2,.6,260,u); c.drawRect(skia.Rect.MakeXYWH(CX0,CY0,CW,CH),P(G0,.66)); txt(c,T('ครบ 3 ข้อ สุขทั้งไร่',88,GOLD,G0,8),540,CY0+170,ss(u*3))
    for i,d in((1,.15),(2,.95),(3,1.6)):
        q=back((u-.1*i)/.45); y=CY0+400+(i-1)*235; k=(t-AT['e1']-d)/.35; c.save(); c.translate(540,y); c.scale(q,q); c.drawRRect(RR(-430,-96,860,192,50),P(COL[i])); c.restore(); icon(c,i,220,y,.62*q,CREAM,**({'inner':COL[1]} if i==1 else {'rib':COL[3]} if i==3 else {})); txt(c,T(NM[i][0],78 if i<3 else 66),320,y-6,1,q,'l'); c.drawCircle(878,y,54*q,P(CREAM,1 if k>0 else .3)); 
        if k>0: c.save(); c.translate(878,y); c.scale(.8,.8); check(c,COL[i],22,ss(k)); c.restore()
def endc(c,t,u):
    vid(c,'drone',0,.55,240,u); c.drawRect(skia.Rect.MakeXYWH(CX0,CY0,CW,CH),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,CY0),(0,CY0+CH)],[skia.Color(9,48,38,150),skia.Color(9,48,38,225)]))); txt(c,T('แล้วพบกันที่',66,CREAM,G0,6),540,CY0+130,ss(u*2.5)); txt(c,T('ไร่วงค์ชารีมีสุข',138,GOLD,G0,12),540,CY0+270,1,.7+.3*back(u/.6)); icon(c,1,540,CY0+460-14*abs(sin(t*3)),.8,(232,84,72)); txt(c,T('ศูนย์เรียนรู้ชุมชน โคก หนอง นา|บ้านหนองแกกลาง หมู่ 10|อ.ศรีบุญเรือง จ.หนองบัวลำภู',52,CREAM,G0,5,'SemiBold'),540,CY0+690,ss((u-.4)*2.5))
    for i in(1,2,3): q=back((u-.6-.2*i)/.45) if u>.6+.2*i else 0; X=540+(i-2)*290; c.drawCircle(X,CY0+915,66*q,P(COL[i])); icon(c,i,X,CY0+915,.42*q,CREAM,**({'inner':COL[1]} if i==1 else {'rib':COL[3]} if i==3 else {})); 
    a=ss((u-1.5)*2); c.drawRRect(RR(130,CY0+1012,820,78,39),P(CREAM,a)); txt(c,T('#ไร่วงค์ชารีมีสุข #โคกหนองนา #ศรีบุญเรือง',36,(20,92,66)),540,CY0+1050,a)
LBL=[(AT['a2']+.3,EN['a2'],'loc'),(AT['b2']+1.95,AT['b2']+3.6,'โคก หนอง นา'),(AT['b2']+3.7,AT['b2']+4.5,'แปลงผัก'),(AT['b2']+4.55,AT['b2']+5.7,'สวนผลไม้'),(AT['b2']+5.8,AT['b3']-.2,'แม่ไก่อารมณ์ดี'),(AT['b3'],AT['c1']-.45,'ผลผลิตสดจากไร่'),(AT['d2']+.2,AT['d2']+2.3,'จากไร่ของเรา'),(AT['d2']+2.5,AT['d3']-.25,'ไข่ไก่ในตะกร้าสาน')]
def shot(c,s,t):
    u=t-s[0]; k=s[1]; c.save(); c.clipRRect(RR(CX0,CY0,CW,CH,56),True)
    if k=='vid': vid(c,s[2],s[3],s[4],s[5],u)
    elif k=='pho': q=ss(u/3.6); cover(c,pho(s[2]),CX0,CY0,CW,CH,s[3]+(s[4]-s[3])*q,.5,s[5]+.03*u)
    elif k=='pol': polaroid(c,s[2],t,u)
    else: dict(menu=menu,phone=phone,net=net,sum=summ,end=endc)[k](c,t,u) if k!='title' else title(c,s[2],t,u)
    c.restore()
SURF=skia.Surface(W,H)
def frame(t):
    c=SURF.getCanvas(); c.clear(skia.ColorBLACK); bg(c,t); c.drawRRect(RR(CX0,CY0+10,CW,CH,56),P((0,0,0),.4,0,24)); i=max(j for j,s in enumerate(SHOTS) if s[0]<=t); s=SHOTS[i]; q=(t-s[0])/.3
    if i and q<1:
        shot(c,SHOTS[i-1],t); e=out(q)
        if s[1]=='title': c.save(); c.clipRRect(RR(CX0,CY0,CW,CH,56),True); cp=skia.Path(); cp.addCircle(540,CY0+400,1100*e); c.clipPath(cp,True); shot(c,s,t); c.restore()
        else: c.save(); c.clipRRect(RR(CX0,CY0,CW,CH,56),True); c.saveLayer(None,P((0,0,0),min(1,q*1.6))); c.translate(90*(1-e),0); shot(c,s,t); c.restore(); c.restore()
    else: shot(c,s,t)
    c.drawRRect(RR(CX0,CY0,CW,CH,56),P(GOLD,.9,7))
    for a,b,l in LBL:
        if a<=t<b:
            q=out((t-a)/.35)*min(1,(b-t)/.2)
            if l=='loc': y=CY0+CH-250; x=CX0+36-60*(1-q); c.drawRRect(RR(x,y,780,206,36),P(G0,.86*q)); icon(c,1,x+92,y+104+(-10*abs(sin(t*4))),.72,(232,84,72)); txt(c,T('ไร่วงค์ชารีมีสุข',64,GOLD),x+178,y+66,q,1,'l'); txt(c,T('บ้านหนองแกกลาง หมู่ 10 อ.ศรีบุญเรือง',34,CREAM,None,0,'SemiBold'),x+178,y+144,q,1,'l')
            else: im=T(l,54); w=im.width()+130; x=CX0+36-60*(1-q); y=CY0+CH-150; c.drawRRect(RR(x,y,w,104,52),P(COL[sect(t) or 1],.95*q)); icon(c,sect(t) or 1,x+58,y+52,.36,CREAM,**({'inner':COL[1]} if sect(t)==1 else {'rib':COL[3]})); txt(c,im,x+104,y+50,q,1,'l')
    if t<AT['a2'] or AT['a4']-.3<t<AT['b1']-.3 or t>AT['e2']-.2: confetti(c,t)
    header(c,t)
    for f in FLASH:
        if 0<=t-f<.35: c.drawRRect(RR(CX0,CY0,CW,CH,56),P((255,255,255),(1-(t-f)/.35)*.9))
    for a,b,s_ in SUB:
        if a<=t<b: txt(c,T(s_,60,CREAM,(6,34,27),9),540,1548,1,.94+.06*out((t-a)/.18)); break
    im=SURF.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3]; k=min(1,t/.4,(DUR-t)/.7); return im if k>=1 else (im*max(0,k)).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[float(x) for x in sys.argv[3:]]; n=6; w,h=310,551; o=Image.new('RGB',(n*w,-(-len(ts)//n)*h)); [o.paste(Image.fromarray(frame(t)).resize((w-4,h-4),Image.LANCZOS),(i%n*w,i//n*h)) for i,t in enumerate(ts)]; o.save(sys.argv[2],quality=90)
    else:
        a,b=float(sys.argv[2]),float(sys.argv[3]); ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for n in range(round(a*30),round(b*30)): ff.stdin.write(np.ascontiguousarray(frame(n/30)).tobytes())
        ff.stdin.close(); sys.exit(ff.wait())

"""Jointed shadow-puppet actors and scenery, drawn with skia. Angles in degrees: 0 = down, + = forward (right), 180 = up."""
import skia,math,random,numpy as np
sin,cos,pi=math.sin,math.cos,math.pi
def ss(x): x=min(1.,max(0.,x)); return x*x*(3-2*x)
def mix(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
def hx(s): return tuple(int(s[i:i+2],16) for i in(0,2,4))
class St: pass
st=St(); st.dark=hx('140a10'); st.k=.45; st.rim=hx('ffb45a'); st.ra=.9; st.off=(1.6,-1.6); st.amb=1.; st.fl=1
def P(col,a=1.,blur=0,plus=False,stroke=0):
    p=skia.Paint(AntiAlias=True,Color=skia.Color(*(int(min(255,max(0,v))) for v in col),int(255*min(1,max(0,a)))))
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    if plus: p.setBlendMode(skia.BlendMode.kPlus)
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
def sh(col): return mix(tuple(v*st.amb for v in col),st.dark,st.k)
def path(pts,close=True):
    """pts: list of points; a point given as ('c',x1,y1,x2,y2,x,y) or ('q',x1,y1,x,y) is a curve"""
    p=skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        if q[0]=='c': p.cubicTo(*q[1:])
        elif q[0]=='q': p.quadTo(*q[1:])
        else: p.lineTo(*q)
    if close: p.close()
    return p
def smooth(pts,close=True):
    n=len(pts); p=skia.Path(); p.moveTo(*pts[0])
    for i in range(n if close else n-1):
        a,b,c,d=(pts[(i+j)%n] if close else pts[min(n-1,max(0,i+j))] for j in(-1,0,1,2)); p.cubicTo(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(d[0]-b[0])/6,c[1]-(d[1]-b[1])/6,c[0],c[1])
    if close: p.close()
    return p
def part(c,p,col,rim=True):
    if rim and st.ra>0: c.save(); c.translate(st.off[0]*st.fl,st.off[1]); c.drawPath(p,P(st.rim,st.ra)); c.restore()
    c.drawPath(p,P(sh(col)))
def taper(a,b,r1,r2):
    d=math.atan2(b[1]-a[1],b[0]-a[0]); p=skia.Path(); n=(-sin(d),cos(d)); p.moveTo(a[0]+n[0]*r1,a[1]+n[1]*r1); p.lineTo(b[0]+n[0]*r2,b[1]+n[1]*r2); D=math.degrees(d)
    p.arcTo(skia.Rect.MakeXYWH(b[0]-r2,b[1]-r2,2*r2,2*r2),D+90,-180,False); p.lineTo(a[0]-n[0]*r1,a[1]-n[1]*r1); p.arcTo(skia.Rect.MakeXYWH(a[0]-r1,a[1]-r1,2*r1,2*r1),D-90,-180,False); p.close(); return p
def end(a,l,d): d=math.radians(d); return a[0]+l*sin(d),a[1]+l*cos(d)
SKIN=hx('c07a4a'); RED=hx('a02a22'); GOLD=hx('f0b848'); BLUE=hx('2c4a72'); GREEN=hx('3c6048'); CREAM=hx('e8d2a8'); BROWN=hx('6e4228'); STEEL=hx('c8d0d8'); INK=hx('241418'); PURP=hx('5a3058')
KIND=dict(tak=dict(top=RED,low=hx('7a1c24'),sash=GOLD,hat='tak'),sol=dict(top=SKIN,low=BLUE,sash=RED,hat='band'),sol2=dict(top=hx('8a4a30'),low=GREEN,sash=CREAM,hat='band'),sol3=dict(top=SKIN,low=hx('7c3a28'),sash=BLUE,hat='straw'),
 bur=dict(top=hx('5a4a62'),low=hx('8a7040'),sash=PURP,hat='wrap'),wom=dict(top=hx('a85a48'),low=PURP,sash=GOLD,hat='bun'),old=dict(top=CREAM,low=BROWN,sash=BROWN,hat='straw'),king=dict(top=GOLD,low=RED,sash=GOLD,hat='crown'))
def item(c,h,kind,a,t=0):
    if not kind: return
    if kind=='sword':
        c.save(); c.translate(*h); c.rotate(-a); part(c,path([(-2.6,-14),(2.6,-14),(2.6,5),(-2.6,5)]),GOLD); part(c,path([(-6,5),(6,5),(5,8),(-5,8)]),GOLD); part(c,path([(-2.6,8),(2.8,8),('q',6,44,3,74),('q',-1,66,-2.6,50)]),STEEL); c.restore()
    elif kind=='spear':
        e=end(h,70,a); b=end(h,-62,a); part(c,taper(b,e,1.7,1.5),BROWN); c.save(); c.translate(*e); c.rotate(-a); part(c,path([(-3,0),(3,0),('q',7,10,0,26),('q',-7,10,-3,0)]),STEEL); part(c,smooth([(-3,-2),(3,-2),(6,-9+2*sin(t*6)),(0,-6),(-6,-10+2*sin(t*6+1))]),RED); c.restore()
    elif kind=='torch':
        e=end(h,30,a); part(c,taper(end(h,-8,a),e,2,3),BROWN); flame(c,e[0],e[1]+3,15,34,t,h[0])
    elif kind=='flag':
        e=end(h,115,a); part(c,taper(end(h,-50,a),e,1.8,1.4),BROWN); n=9; up=[(e[0]-i*8,e[1]+4+3.5*sin(t*7-i*.8)*i/5) for i in range(n)]; part(c,smooth(up+[(x-1,y+30-i*1.6) for i,(x,y) in list(enumerate(up))[::-1]]),RED)
    elif kind=='stick': part(c,taper(h,end(h,34,a),2,2.6),BROWN); part(c,skia.Path().addCircle(*end(h,36,a),5),CREAM)
    elif kind=='hammer': e=end(h,26,a); part(c,taper(h,e,1.8,1.8),BROWN); c.save(); c.translate(*e); c.rotate(-a); part(c,path([(-10,-5),(10,-5),(10,6),(-10,6)]),STEEL); c.restore()
    elif kind=='bundle': part(c,smooth([(h[0]-14,h[1]-4),(h[0],h[1]-16),(h[0]+14,h[1]-4),(h[0]+11,h[1]+12),(h[0]-11,h[1]+12)]),CREAM)
    elif kind=='bowl': part(c,path([(h[0]-9,h[1]-5),(h[0]+9,h[1]-5),('q',h[0]+7,h[1]+6,h[0],h[1]+6),('q',h[0]-7,h[1]+6,h[0]-9,h[1]-5)]),CREAM)
    elif kind=='pot': pot(c,h[0],h[1]+10,.55)
def head(c,n,a,hat,t,talk=0):
    c.save(); c.translate(*n); c.rotate(a); part(c,taper((0,2),(1,-8),5,5),SKIN)
    j=2.6*talk
    part(c,path([(-10,-14),('c',-12,-27,-3,-32,4,-31),('q',10,-29,10.5,-22),(14.5,-16.5),(11.2,-15),(12,-12.6),(10.6,-11.6),(11.6,-9.2+j),('q',10,-4+j,4,-4+j*.6),('q',-6,-5,-10,-14)]),SKIN)
    if talk>.12: c.drawPath(path([(6,-11.4),(11.4,-11.6),(10.8,-10.6+j),(6.6,-10.4+j*.7)]),P(hx('3a0c10')))
    c.drawPath(path([(5.6,-20.4),(10,-20.2),(9.6,-18.8),(6,-19)]),P(hx('180a0c'))); c.drawPath(path([(4.6,-24),(10.6,-22.6),(10.4,-21.6),(4.6,-22.6)]),P(hx('180a0c')))
    part(c,smooth([(-3,-17),(0,-19),(1,-15),(-1,-12),(-3,-13)]),SKIN,False)
    if hat=='tak':
        part(c,smooth([(-10,-12),(-13,-22),(-8,-27),(-3,-25),(-3,-16),(-6,-10)]),INK)
        w=2*sin(t*5); part(c,smooth([(-6,-38),(-16,-54+w),(-30,-58+2*w),(-40,-50+3*w),(-28,-50+2*w),(-16,-44+w),(-8,-34)]),CREAM)
        part(c,path([(-9,-27),('c',-10,-44,10,-44,11,-27)]),hx('7a1c24')); part(c,path([(-9.4,-31),(11.4,-31),(11.4,-27),(-9.4,-27)]),GOLD); part(c,path([(-25,-25),('q',0,-32,26,-26),('q',2,-22,-25,-25)]),hx('5a141c')); part(c,skia.Path().addCircle(6,-33,3),GOLD)
    elif hat=='band':
        part(c,smooth([(-10,-14),(-12,-24),(-5,-33),(5,-33),(9,-28),(2,-26),(-4,-22),(-6,-13)]),INK); part(c,path([(-11,-25),(10.4,-26),(10.6,-22.6),(-10.6,-21.4)]),RED); w=3*sin(t*8+n[0]); part(c,smooth([(-10,-25),(-19,-24+w),(-27,-20+2*w),(-18,-20+w),(-10,-21)]),RED)
    elif hat=='straw': part(c,smooth([(-9,-12),(-11,-22),(0,-26),(-5,-14)]),INK); part(c,path([(-23,-21),('q',-4,-30,0,-42),('q',5,-30,24,-22),('q',0,-26,-23,-21)]),hx('c89a58'))
    elif hat=='wrap': part(c,smooth([(-9,-12),(-12,-22),(-4,-24),(-5,-12)]),INK); part(c,smooth([(-12,-22),(-9,-33),(3,-36),(12,-30),(11,-23),(0,-24)]),hx('b8a0a8')); part(c,smooth([(-2,-34),(-6,-42),(1,-47),(6,-41),(4,-34)]),INK)
    elif hat=='bun': part(c,smooth([(-9,-8),(-13,-20),(-7,-31),(4,-33),(9,-28),(0,-24),(-5,-12)]),INK); part(c,skia.Path().addCircle(-12,-29,6),INK)
    elif hat=='crown':
        part(c,smooth([(-9,-12),(-12,-22),(-5,-26),(-5,-12)]),INK); part(c,path([(-11,-25),(11,-26),(9,-33),(6,-34),(5,-41),(3,-42),(1,-66),(-1,-42),(-4,-41),(-5,-34),(-9,-33)]),GOLD); part(c,path([(-12,-22),(12,-23.4),(12,-27),(-12,-26)]),GOLD); part(c,path([(-10,-26),(-17,-33),(-14,-22)]),GOLD)
    c.restore()
D0=dict(lean=0,head=0,aF=12,eF=18,aB=-10,eB=18,hF=6,kF=4,hB=-6,kB=4)
def fig(c,x,y,s,p=None,kind='sol',flip=1,t=0,itF=None,itB=None,root=False,talk=0):
    """one person; y is the ground (or the seat when root=True); itF/itB = (item, absolute angle)"""
    q=dict(D0,**(p or {})); K=KIND[kind]; c.save(); c.translate(x,y); c.scale(s*flip,s); f0=st.fl; st.fl=flip*(1/s if s<1 else 1/s**.5); off=st.off; st.off=(off[0],off[1]*abs(st.fl))
    def leg(h,k): a=end((0,0),43,h); b=end(a,42,h-k); return a,b
    kF,fF=leg(q['hF'],q['kF']); kB,fB=leg(q['hB'],q['kB']); H=0 if root else -max(fF[1],fB[1])-3; c.translate(0,H)
    ln=q['lean']; N=end((0,0),-54,-ln); S=end((0,0),-46,-ln)
    def arm(a,e,it,back):
        A=end(S,28,a); B=end(A,27,a+e)
        if it and it[0] in('spear','flag'): item(c,B,it[0],it[1],t)
        part(c,taper(S,A,7.2 if K['top']!=SKIN else 6.6,5),K['top']); part(c,taper(A,B,5,3.6),SKIN)
        if kind in('tak','king'): part(c,taper(end(A,17,a+e),end(A,22,a+e),5,5),GOLD)
        if it and it[0] not in('spear','flag'): item(c,B,it[0],it[1],t)
        part(c,skia.Path().addCircle(*B,4.6),SKIN)
    def legd(k,f,h,kn):
        part(c,taper(k,f,6.2,4),SKIN); a=math.radians(h-kn); c.save(); c.translate(*f); c.rotate(-(h-kn)*.55 if not root else 0); part(c,path([(-5,-3),(3,-4),('q',12,0,14,4),(-5,4)]),SKIN if kind not in('tak','king') else INK); c.restore(); part(c,taper((0,-2),end((0,0),39,h),11.5,9.5),K['low'])
    if kind=='tak': w=6*sin(t*4); part(c,smooth([S,(-10,-20),(-20+w*.4,8),(-34+w,34),(-14+w*.7,36),(2,6)]),hx('581420'))   # cape
    arm(q['aB'],q['eB'],itB,True); legd(kB,fB,q['hB'],q['kB']); legd(kF,fF,q['hF'],q['kF'])
    c.save(); c.rotate(ln)
    if kind=='wom': part(c,path([(-10,-2),(11,-2),(16,34),(-14,34)]),K['low'])
    part(c,path([(-9,4),('q',-10,-20,-14,-40),('q',-12,-52,-3,-54),(5,-54),('q',13,-50,13,-38),('q',11,-18,10,4)]),K['top'])
    if kind in('tak','king'):
        part(c,path([(-10,2),(11,2),(15,17),(-13,17)]),K['top']); part(c,taper((1,-52),(8,-2),1.8,1.8),GOLD); [part(c,skia.Path().addCircle(9-.4*i,-40+i*9,1.5),GOLD,False) for i in range(4)]
    elif kind!='wom' and K['top']==SKIN: part(c,taper((-9,-46),(9,-6),3,3),K['sash'])
    part(c,path([(-10,-4),(11,-4),(11.4,4),(-10.4,4)]),K['sash']); c.restore()
    head(c,N,ln*.5+q['head'],K['hat'],t+x*.01,talk); arm(q['aF'],q['eF'],itF,False); c.restore(); st.fl=f0; st.off=off
def walk(ph,A=26,arm=22,lean=4):
    k=lambda u:6+34*max(0,cos(u))*A/26; return dict(lean=lean,hF=A*sin(ph)+4,kF=k(ph),hB=-A*sin(ph)+4,kB=k(ph+pi),aF=-arm*sin(ph),eF=16+A*.4,aB=arm*sin(ph),eB=16+A*.4)
def run(ph): return walk(ph,44,40,17)
def horse(c,x,y,s,ph,gait=1.,rear=0,t=0,col=hx('6a4030'),flip=1,rider=None):
    f0=st.fl; off=st.off; c.save(); c.translate(x,y); c.scale(s*flip,s); st.fl=flip/max(1,s**.5); st.off=(off[0],off[1]*abs(st.fl)); c.translate(0,-abs(6*gait*sin(ph)))
    if rear: c.translate(-46,0); c.rotate(-rear); c.translate(46,0)
    def leg(px,py,u,back,sh_):
        h=(34*sin(u))*gait+(4 if back else 0); k=(10+52*max(0,cos(u)))*gait
        if rear: h,k=((rear*.75+6*sin(t*3+sh_),4) if back else (62+14*sin(t*5+sh_),95+12*sin(t*5+sh_*2)))
        elif back: k=-k*.55-8
        a=end((px,py),42,h); b=end(a,40,h-k); part(c,taper((px,py),a,14 if back else 11,6.5),col); part(c,taper(a,b,6,4),col); part(c,path([(b[0]-5,b[1]-3),(b[0]+5,b[1]-3),(b[0]+8,b[1]+6),(b[0]-6,b[1]+6)]),INK)
    leg(-44,-84,ph+pi*.85,True,1); leg(44,-82,ph+.35,False,1)
    w=8*sin(t*6); part(c,smooth([(-60,-108),(-78,-112+w*.3),(-98,-92+w),(-108,-62+w*1.4),(-94,-74+w),(-78,-88),(-62,-96)]),INK)
    nod=5*gait*sin(ph+.6)
    part(c,smooth([(-66,-100),(-58,-116),(-30,-117),(4,-113),(34,-120),(52,-138),(66,-156+nod*.5),(76,-168+nod),(86,-163+nod),(96,-146+nod),(110,-130+nod),(108,-120+nod),(96,-119+nod),(82,-128+nod),(72,-116),(66,-94),(52,-74),(16,-70),(-20,-72),(-50,-74),(-66,-86)]),col)
    part(c,path([(72,-164+nod),(74,-182+nod),(82,-166+nod)]),col)
    part(c,smooth([(76,-170+nod),(62,-164+w*.2),(48,-146+w*.4),(34,-124+w*.4),(30,-116),(46,-124),(58,-140),(70,-156+nod)]),INK); c.drawCircle(88,-151+nod,2.2,P(hx('120608')))
    for a,b in(((92,-160+nod),(98,-122+nod)),((84,-160+nod),(96,-140+nod))): c.drawLine(*a,*b,P(sh(GOLD),1,stroke=2.6))
    part(c,path([(-24,-119),(20,-117),(24,-88),(-26,-88)]),RED); c.drawPath(path([(-24,-93),(24,-93)],False),P(sh(GOLD),1,stroke=3))
    c.drawLine(96,-130+nod,14,-138,P(sh(BROWN),1,stroke=2))
    if rider: rider(c)
    leg(-40,-84,ph,True,0); leg(48,-82,ph+pi+.35,False,0); c.restore(); st.fl=f0; st.off=off
def elephant(c,x,y,s,ph,t,riders=None,col=hx('6a5e68'),flip=1,raise_=0,gait=1.):
    f0=st.fl; off=st.off; c.save(); c.translate(x,y); c.scale(s*flip,s); st.fl=flip/max(1,s**.5); st.off=(off[0],off[1]*abs(st.fl)); c.translate(0,-abs(4*sin(ph)))
    def leg(px,u): h=18*sin(u)*gait; k=22*max(0,cos(u))*gait; a=end((px,-112),52,h); b=end(a,56,h-k); part(c,taper((px,-112),a,25,18),col); part(c,taper(a,b,18,17),col); [part(c,skia.Path().addCircle(b[0]+10-i*8,b[1]+13,4),CREAM,False) for i in range(3)]
    leg(-66,ph+pi); leg(58,ph+pi*.5)
    part(c,smooth([(-104,-150),(-112,-120+3*sin(t*3)),(-120,-80+6*sin(t*3)),(-114,-82+6*sin(t*3)),(-102,-118)]),col)
    part(c,smooth([(-108,-140),(-98,-184),(-60,-206),(-10,-212),(46,-204),(88,-196),(96,-150),(84,-108),(40,-92),(-20,-90),(-80,-96),(-104,-112)]),col)
    # head, trunk
    n=4*sin(ph*2); T=[(150,-150+n)]; a=lambda i:(8+i*10)-raise_*(38+i*21)+6*sin(t*3-i*.6)
    for i in range(9): T.append(end(T[-1],17,-a(i)+20 if not raise_ else 20-a(i)))
    for i in range(9,0,-1): part(c,taper(T[i-1],T[i],19-i*1.45,19-(i+1)*1.45),col)
    part(c,smooth([(84,-206+n),(104,-226+n),(132,-222+n),(154,-198+n),(166,-168+n),(164,-140+n),(140,-122+n),(108,-124+n),(86,-150+n)]),col)
    part(c,path([(146,-138+n),('q',176,-112+n,206,-128+n),('q',178,-124+n,154,-150+n)]),CREAM)
    f=10*sin(t*4); part(c,smooth([(98,-204+n),(76-f,-196+n),(62-f*1.4,-160+n),(72-f,-124+n),(92-f*.4,-120+n),(108,-150+n)]),mix(col,INK,.2)); c.drawCircle(138,-184+n,3,P(hx('120608')))
    part(c,path([(118,-224+n),(152,-202+n),(140,-186+n),(112,-204+n)]),RED); [part(c,skia.Path().addCircle(120+i*9,-214+i*6.5+n,3),GOLD,False) for i in range(4)]
    part(c,smooth([(-66,-208),(0,-214),(44,-206),(46,-128),(0,-120),(-62,-126)]),RED); c.drawPath(path([(-62,-136),(0,-130),(45,-138)],False),P(sh(GOLD),1,stroke=5)); [part(c,skia.Path().addCircle(-40+i*24,-165,5),GOLD,False) for i in range(4)]
    if riders: riders(c)
    leg(-52,ph); leg(74,ph+pi*1.5); c.restore(); st.fl=f0; st.off=off
# ---------- scenery ----------
def glow(c,x,y,r,col,a=1.): c.drawCircle(x,y,r,skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kPlus,Shader=skia.GradientShader.MakeRadial((x,y),r,[skia.Color(*map(int,col),int(255*min(1,a))),skia.Color(*map(int,col),int(90*min(1,a))),skia.Color(*map(int,col),0)],[0,.35,1])))
def flame(c,x,y,w,h,t,seed=0,a=1.):
    glow(c,x,y-h*.4,h*1.25,(255,110,30),.34*a); sd=float(seed)%97
    for k,(cw,ch,col) in enumerate(((1,1,(238,84,22)),(.68,.74,(255,160,40)),(.36,.46,(255,236,150)))):
        W,Hh=w*cw/2,h*ch*(.86+.16*sin(t*9+sd)+.08*sin(t*17+sd*2)); j=lambda f,p:w*.16*sin(t*f+sd+p)
        c.drawPath(path([(x-W,y),('c',x-W*1.25,y-Hh*.38,x-W*.3+j(7,1),y-Hh*.55,x+j(8,0)*1.6,y-Hh),('c',x+W*.35+j(9,2),y-Hh*.58,x+W*1.25,y-Hh*.36,x+W,y),('q',x,y+W*.5,x-W,y)]),P(col,.92*a,blur=1.2 if h>60 else 0))
def smoke(c,x,y,t,N,size,rise,col,a=.35,drift=.4,seed=0):
    r=random.Random(seed)
    for i in range(N): u=(t*.09*r.uniform(.8,1.2)+r.random())%1; q=r.uniform(-1,1); c.drawCircle(x+q*size*.5+drift*rise*u*u+20*sin(t*.5+i),y-rise*u,size*(.3+u*.95),P(col,a*min(1,u*5)*(1-u),blur=size*.28))
def embers(c,t,N,col=(255,170,70),seed=1,W=1080,H=1080,v=90):
    r=random.Random(seed)
    for i in range(N): s=r.uniform(.5,1.6); x=(r.random()*W+t*v*.4*s+30*sin(t*1.3+i))%W; y=(r.random()*H-t*v*s)%H; c.drawCircle(x,y,1.7*s,P(col,.5+.5*sin(t*5+i*2),plus=True))
def rain(c,t,N=130,a=.35,W=1080,H=1080,sl=.22):
    r=random.Random(4)
    for i in range(N): s=r.uniform(.7,1.5); y=(r.random()*H+t*1500*s)%(H+80)-80; x=(r.random()*(W+300)-y*sl)%(W+60); c.drawLine(x,y,x-46*s*sl,y+46*s,P((190,210,235),a*s*.7,stroke=1.5*s))
def cloud(c,x,y,w,col,a=1.,seed=0):
    r=random.Random(seed); p=skia.Path()
    for i in range(9): q=(i/8-.5); p.addOval(skia.Rect.MakeXYWH(x+q*w-w*.13,y-w*.10*(1-3*q*q)-r.uniform(0,w*.05),w*.27,w*.15))
    c.drawPath(p,P(col,a,blur=w*.02))
def chedi(c,x,y,s,col,rim=False,broken=0):
    c.save(); c.translate(x,y); c.scale(s,s); q=[(-60,0),(-60,-14),(-50,-14),(-50,-28),(-42,-28),(-42,-42),(-34,-42),('c',-36,-70,-24,-96,-14,-104),(-14,-114),(-9,-114),(0,-210),(9,-114),(14,-114),(14,-104),('c',24,-96,36,-70,34,-42),(42,-42),(42,-28),(50,-28),(50,-14),(60,-14),(60,0)]
    if broken: q=q[:9]+[(-6,-138),(-1,-128),(4,-146),(9,-114)]+q[12:]
    (part(c,path(q),col) if rim else c.drawPath(path(q),P(col))); c.restore()
def prang(c,x,y,s,col,rim=False):
    c.save(); c.translate(x,y); c.scale(s,s); q=[(-56,0),(-56,-20),(-46,-20),(-46,-44),(-36,-44),(-36,-72),('c',-38,-130,-22,-176,0,-196),('c',22,-176,38,-130,36,-72),(36,-44),(46,-44),(46,-20),(56,-20),(56,0)]; (part(c,path(q),col) if rim else c.drawPath(path(q),P(col))); d=P(mix(col,(0,0,0),.28),1,stroke=2)
    for i in range(6): w=36-i*i*.8; c.drawLine(-w,-80-i*17,w,-80-i*17,d)
    c.drawPath(path([(-2,-190),(0,-232),(2,-190)]),P(col)); c.drawPath(path([(-9,-226),('q',-10,-208,0,-206),('q',10,-208,9,-226)],False),P(col,1,stroke=2.4)); c.restore()
def hall(c,x,y,s,col,rim=False,win=None):
    """temple hall seen from the gable end: steep stacked roofs with chofa finials"""
    c.save(); c.translate(x,y); c.scale(s,s); D=(lambda p:part(c,p,col)) if rim else (lambda p:c.drawPath(p,P(col)))
    D(path([(-78,0),(-78,-10),(-66,-10),(-66,-60),(66,-60),(66,-10),(78,-10),(78,0)]))
    for w,y0,h in((86,-50,96),(64,-74,112),(43,-100,118)):
        D(path([(-w,y0+8),(-w-5,y0+3),('q',-w*.44,y0-h*.36,0,y0-h),('q',w*.44,y0-h*.36,w+5,y0+3),(w,y0+8),('q',w*.36,y0-h*.2,0,y0-h*.72),('q',-w*.36,y0-h*.2,-w,y0+6)])); c.drawPath(path([(-w,y0+4),('q',-w*.36,y0-h*.2,0,y0-h*.8),('q',w*.36,y0-h*.2,w,y0+4)]),P(mix(sh(col) if rim else col,(0,0,0),.18)))
    D(path([(-4,-214),('q',-4,-234,7,-250),('q',3,-230,4,-214)]))
    if win: [c.drawPath(path([(q-7,-14),(q-7,-38),(q,-50),(q+7,-38),(q+7,-14)]),P(win)) for q in(-40,0,40)]
    c.restore()
def palm(c,x,y,s,col,t,seed=0):
    b=10*sin(t*.9+seed); c.save(); c.translate(x,y); c.scale(s,s); lean=20*sin(seed*3.3); T=(lean+b,-230); c.drawPath(path([(-8,0),('q',lean*.2,-120,T[0]-4,T[1]),(T[0]+4,T[1]),('q',lean*.2+10,-120,9,0)]),P(col))
    for i in range(9):
        a=-200+i*27.5+4*sin(t*1.4+i+seed); d=(cos(math.radians(a)),sin(math.radians(a))); e=(T[0]+d[0]*86,T[1]+d[1]*52+34); m=(T[0]+d[0]*50,T[1]+d[1]*62-8); c.drawPath(path([T,('q',m[0],m[1]-9,*e),('q',m[0],m[1]+13,*T)]),P(col))
        for k in range(3,9): u=k/9; q=((1-u)**2*T[0]+2*u*(1-u)*m[0]+u*u*e[0],(1-u)**2*T[1]+2*u*(1-u)*m[1]+u*u*e[1]); c.drawLine(q[0],q[1],q[0]+d[0]*5,q[1]+20*(1-u*.5),P(col,1,stroke=2.6))
    c.restore()
def tree(c,x,y,s,col,seed=0,t=0,crown=True):
    r=random.Random(seed); c.save(); c.translate(x,y); c.scale(s,s); c.drawPath(path([(-13,0),('q',-6,-120,-12,-270),(8,-270),('q',5,-110,17,0)]),P(col)); c.drawPath(path([(-4,-190),('q',30,-230,62,-282),(68,-278),('q',36,-214,2,-168)]),P(col)); w=5*sin(t*.8+seed)
    if not crown: c.drawPath(path([(-12,-268),('q',-4,-420,-16,-560),(14,-560),('q',4,-420,8,-268)]),P(col))
    for i in range(13 if crown else 0): c.drawCircle(r.uniform(-105,105)+w,-300+r.uniform(-75,55),r.uniform(38,64),P(col))
    c.restore()
def bush(c,x0,x1,y,h,col,seed=0,step=46):
    r=random.Random(seed); p=skia.Path(); x=x0
    while x<x1: q=r.uniform(.6,1.2); p.addCircle(x,y,h*q); x+=step*r.uniform(.6,1)
    p.addRect(skia.Rect.MakeLTRB(x0,y,x1,y+500)); c.drawPath(p,P(col))
def grass(c,x0,x1,y,h,col,t,seed=0,step=9):
    r=random.Random(seed); p=skia.Path(); x=x0
    while x<x1: q=h*r.uniform(.4,1.1); w=q*.22*sin(t*1.7+x*.02)+q*r.uniform(-.2,.2); p.moveTo(x-2.4,y+3); p.quadTo(x,y-q*.5,x+w,y-q); p.quadTo(x+2,y-q*.5,x+2.4,y+3); x+=step*r.uniform(.6,1.4)
    c.drawPath(p,P(col))
def pot(c,x,y,s,col=hx('b0603a'),rim=True): c.save(); c.translate(x,y); c.scale(s,s); part(c,path([(-16,-52),(16,-52),(14,-44),('c',44,-38,42,0,16,0),(-16,0),('c',-42,0,-44,-38,-14,-44)]),col); part(c,path([(-20,-56),(20,-56),(17,-50),(-17,-50)]),mix(col,CREAM,.2)); c.restore()
SHARDS=[[(-18,-10),(4,-16),(14,2),(-6,12)],[(-10,-12),(12,-8),(6,12)],[(-14,-4),(2,-12),(16,-2),(4,12),(-10,8)],[(-8,-9),(9,-5),(1,10)],[(-20,-4),(16,-9),(20,3),(-14,8)]]
def smash(c,x,y,s,u,seed=0,col=hx('b0603a')):
    """broken pot, u seconds after the blow"""
    r=random.Random(seed)
    for i in range(16):
        vx,vy=r.uniform(-210,210),-r.uniform(90,420); T=2*(-vy)/900; k=min(u,T); X=x+vx*k*s; Y=y-24*s*(1-min(1,u*3))+(vy*k+450*k*k)*s; c.save(); c.translate(X,min(Y,y-4*s)); c.scale(s*r.uniform(.5,1.1),s*r.uniform(.5,1.)); c.rotate(r.uniform(0,360)+min(u,T)*r.uniform(-500,500)); part(c,path(SHARDS[i%5]),mix(col,BROWN,r.random()*.5)); c.restore()
    if u<.9: [c.drawCircle(x+r.uniform(-60,60)*s*(1+u*2),y-20*s-r.uniform(0,40)*s*u,(14+40*u)*s,P(CREAM,.25*(1-u/.9),blur=8)) for _ in range(6)]
def wall(c,x0,x1,y,h,col,merlon=34,rim=False):
    p=skia.Path(); p.addRect(skia.Rect.MakeLTRB(x0,y-h,x1,y)); x=x0
    while x<x1: p.addPath(path([(x+3,y-h+1),(x+3,y-h-merlon*.6),(x+merlon*.42,y-h-merlon),(x+merlon*.8,y-h-merlon*.6),(x+merlon*.8,y-h+1)])); x+=merlon
    (part(c,p,col) if rim else c.drawPath(p,P(col)))
def junk(c,x,y,s,t,col=hx('6e4228'),sail=hx('b04a34'),seed=0,flip=1,oars=True,men=3,cannon=0):
    """war junk; y = waterline"""
    f0=st.fl; off=st.off; b=5*sin(t*1.2+seed); c.save(); c.translate(x,y+b); c.scale(s*flip,s); c.rotate(1.6*sin(t*.9+seed)); st.fl=flip/max(1,s**.5)
    for mx,mh,w in((-52,210,74),(46,240,88)):
        part(c,taper((mx,-20),(mx,-mh),4,2.6),BROWN); bl=10+4*sin(t*1.1+seed+mx); q=[(mx-w*.42,-mh+34),('q',mx+w*.1,-mh+8,mx+w*.55,-mh+22),('q',mx+w*.75+bl,-mh*.55,mx+w*.62,-54),(mx-w*.5,-50),('q',mx-w*.36+bl*.5,-mh*.5,mx-w*.42,-mh+34)]; part(c,path(q),sail)
        for i in range(1,5): Y=-mh+34+i*(mh-84)/5; c.drawPath(path([(mx-w*.43,Y),('q',mx,Y-8,mx+w*.62,Y-5)],False),P(sh(BROWN),1,stroke=2.6))
        fw=[(mx-i*7,-mh-4+3*sin(t*6-i)) for i in range(6)]; part(c,smooth(fw+[(a,b_+13) for a,b_ in fw[::-1]]),RED)
    for i in range(men): fig(c,-70+i*52,-26,.42,dict(aF=30+12*sin(t*2+i),eF=40),('sol','sol2','sol3')[(i+seed)%3],1,t,itF=('spear',178))
    part(c,path([(-128,-66),(-112,-30),(104,-30),('q',128,-40,146,-72),('q',142,-10,104,16),(-96,16),('q',-128,-20,-128,-66)]),col); c.drawPath(path([(-112,-18),(114,-18)],False),P(sh(GOLD),1,stroke=4)); c.drawCircle(122,-42,6,P(sh(CREAM))); c.drawCircle(124,-42,2.6,P(INK))
    if oars: [part(c,taper((-80+i*30,-8),(-80+i*30-26+18*sin(t*2.6+i*.25),34),2,3.2),BROWN) for i in range(6)]
    if cannon: glow(c,150,-20,90,(255,170,70),cannon)
    c.restore(); st.fl=f0; st.off=off
def water(c,y,t,top,bot,lit,W=1080,H=1080,x=540):
    c.drawRect(skia.Rect.MakeLTRB(-400,y,W+400,H+400),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,y),(0,H)],[skia.Color(*map(int,top)),skia.Color(*map(int,bot))]))); r=random.Random(6)
    for i in range(110): u=r.random()**1.6; Y=y+4+u*(H-y); w=(14+120*u)*r.uniform(.4,1); X=x+r.gauss(0,1)*(120+420*u)+14*sin(t*1.2+i); c.drawLine(X-w/2,Y,X+w/2,Y,P(lit,(.16+.5*max(0,sin(t*1.5+i*2.1)))*(1-u*.5),plus=True,stroke=1+3*u))

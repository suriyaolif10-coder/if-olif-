"""python3 render.py part K OF | still t1 t2 ...   (frames -> part_K.mp4)"""
import sys, math, random, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pythainlp.tokenize import word_tokenize
from timeline import *
W,H,FPS = 1080,1080,30
F = lambda n,s: ImageFont.truetype(f'{HERE}/Kanit-{n}.ttf', s)
T = lambda i,d=0: START[i]+d
E1 = END[39]+.3                                # emblem card start
# shot: start, image, (cx,cy,zoom) -> (cx,cy,zoom); cx,cy = fractions of the picture
# shot: start, image, (cx,cy,zoom) -> (cx,cy,zoom); zoom 1 = full picture width in the 1:1 frame
_D=-.2
S = [(0,'s01',(.5,.36,1.35),(.5,.42,1.06))]+[(T(i,_D),n,a,b) for i,n,a,b in [
 (2,'s02',(.5,.61,1.15),(.5,.56,1.06)), (3,'s02',(.5,.42,1.12),(.5,.24,1.3)), (4,'s03',(.5,.25,1.25),(.5,.235,1.5)),
 (6,'s04',(.5,.585,1.08),(.5,.6,1.16)), (7,'s05',(.5,.6,1.4),(.5,.52,1.06)), (8,'s06',(.48,.5,1.1),(.5,.51,1.2)),
 (9,'s06',(.5,.51,1.15),(.57,.54,1.3)), (10,'s06',(.72,.64,1.7),(.75,.655,2.1)), (11,'s07',(.5,.3,1.3),(.5,.46,1.06)),
 (12,'s06',(.76,.66,2.1),(.8,.655,2.7)), (13,'s08',(.5,.36,1.35),(.5,.42,1.06)), (14,'s08',(.46,.32,1.7),(.46,.33,1.4)),
 (15,'s09',(.5,.74,1.25),(.5,.72,1.12)), (16,'s09',(.5,.68,1.08),(.5,.30,1.08)), (17,'s09',(.52,.29,1.3),(.56,.26,1.5)),
 (18,'s10',(.82,.36,1.9),(.5,.53,1.06)), (19,'s11',(.3,.63,1.6),(.5,.425,1.06)), (20,'s12',(.32,.58,1.3),(.36,.57,1.2)),
 (21,'s12',(.7,.38,1.3),(.68,.36,1.2)), (22,'s12',(.66,.15,1.6),(.5,.37,1.06)), (23,'s13',(.5,.53,1.3),(.5,.48,1.06)),
 (24,'s13',(.5,.36,1.08),(.5,.27,1.22)), (25,'s02',(.3,.36,1.45),(.7,.36,1.45)), (26,'s14',(.72,.27,1.5),(.7,.27,1.35)),
 (27,'s14',(.55,.42,1.1),(.45,.55,1.06)), (28,'s15',(.5,.27,1.15),(.5,.31,1.06)), (29,'s16',(.68,.4,1.5),(.6,.4,1.3)),
 (30,'s16',(.5,.45,1.06),(.5,.55,1.06)), (31,'s16',(.5,.41,1.3),(.5,.41,1.15)), (32,'s17',(.32,.62,1.6),(.34,.61,1.4)),
 (33,'s11',(.3,.62,1.6),(.3,.6,1.9)), (34,'s17',(.5,.47,1.15),(.5,.415,1.06)), (35,'s05',(.36,.2,1.75),(.64,.2,1.65)),
 (36,'s18',(.5,.6,1.08),(.5,.30,1.06)), (37,'s01',(.5,.41,1.06),(.5,.36,1.35)), (38,'s17',(.32,.62,1.6),(.33,.6,1.35)),
 (39,'s12',(.32,.57,1.35),(.34,.55,1.12))]]
TAGS = [(T(6),'พระกัศยปะ',7),(T(7,.1),'นางกัทรู',8),(T(8,.1),'นางวินตา',9),(T(11,1.6),'พระอรุณ',12),(T(17,.1),'ม้าอุไฉศรพ',18),
        (T(26,.1),'พระอินทร์',27),(T(29,.5),'พระนารายณ์',30)]
P = {}
def pic(n):
    if n not in P: P[n] = Image.open(f'{HERE}/img/{n}.jpg').convert('RGB')
    return P[n]
def cam(k,t):
    a = S[k][0]; b = S[k+1][0]+.35 if k+1<len(S) else E1+.6; u = min(1,max(0,(t-a)/(b-a))); u = .5*u+.5*u*u*(3-2*u)
    im = pic(S[k][1]); cx,cy,z = (p+(q-p)*u for p,q in zip(S[k][2],S[k][3]))
    ch = im.height/z; cw = ch*W/H
    if cw > im.width: cw = im.width; ch = cw*H/W
    x = cx*im.width; y = cy*im.height
    if S[k][1]=='s16': g=5*math.exp(-3*((t-a)%1.3)); x+=g*math.sin(t*61); y+=g*math.sin(t*47)
    ymax = im.height*(.868 if S[k][1] in ('s04','s11') else 1)      # these two have a blank strip at the foot
    x = min(max(x,cw/2),im.width-cw/2); y = min(max(y,ch/2),ymax-ch/2)
    return im.resize((W,H),Image.BICUBIC,box=(x-cw/2,y-ch/2,x+cw/2,y+ch/2))
def text(txt,f,fill,stroke,sw,w=W):
    ls=[txt]
    if f.getlength(txt)>930:
        ws=word_tokenize(txt,keep_whitespace=True); best=None
        for k in range(1,len(ws)):
            a,b=''.join(ws[:k]).strip(),''.join(ws[k:]).strip()
            sc=max(f.getlength(a),f.getlength(b))-(70 if ws[k-1]==' ' else 0)      # prefer a phrase break
            if best is None or sc<best[0]: best=(sc,a,b)
        ls=[best[1],best[2]]
    lh=int(f.size*1.5); im=Image.new('RGBA',(w,lh*len(ls)+40)); d=ImageDraw.Draw(im)
    for j,l in enumerate(ls): d.text((w/2,20+lh*(j+.5)),l,font=f,fill=fill,anchor='mm',stroke_width=sw,stroke_fill=stroke)
    return im
FS=F('SemiBold',54); SUB=[(START[i]-.05,(START[i+1]-.06 if i+1<len(LINES) and i+1 not in GAPS else END[i]-(GAPS.get(i+1,0))+.2),text(l,FS,(255,250,236),(58,16,18),8)) for i,l in enumerate(LINES)]
SUB=[(a,b,im) for a,b,im in SUB]
def tag(txt):
    f=F('SemiBold',50); w=int(f.getlength(txt))+90; im=Image.new('RGBA',(w,112)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((3,3,w-4,108),26,fill=(112,28,34,240),outline=(222,170,72),width=5); d.text((w/2,55),txt,font=f,fill=(255,240,208),anchor='mm'); return im
TG=[(t,START[e]-.4,tag(x)) for t,x,e in TAGS]
TT=[text('พญาครุฑ',F('Bold',190),(240,190,84),(58,12,16),14),text('ผู้ไม่เคยแพ้',F('SemiBold',92),(255,244,218),(58,12,16),10)]
# gradient behind subtitles
g=np.zeros((H,W),np.uint8); yy=np.arange(H); g[:]=(np.clip((yy-740)/220,0,1)*135)[:,None].astype(np.uint8); GR=Image.fromarray(g); DK=Image.new('RGB',(W,H),(34,12,14))
random.seed(5); MO=[(random.random()*W,random.random()*H,random.uniform(1.5,4.5),random.uniform(.3,1),random.random()*6) for _ in range(46)]
def ease(u): u=min(1,max(0,u)); return 1-(1-u)**3
def alpha(im,a): 
    if a>=1: return im
    im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*a))); return im
def emblem(t):
    u=t-E1; fr=Image.new('RGB',(W,H),(74,18,24)); d=ImageDraw.Draw(fr); cx,cy=W//2,375
    for k in range(24):
        a=k*math.pi/12+u*.05; d.polygon([(cx,cy)]+[(cx+1100*math.cos(a+s*.06),cy+1100*math.sin(a+s*.06)) for s in(-1,1)],fill=(96,28,30))
    R=int(255*(.86+.14*ease(u/.7))); src=pic('s03'); c=src.crop((330,130,1230,1030)).resize((2*R,2*R),Image.LANCZOS)
    m=Image.new('L',(4*R,4*R)); ImageDraw.Draw(m).ellipse((0,0,4*R-1,4*R-1),fill=255); m=m.resize((2*R,2*R),Image.LANCZOS)
    for k in range(32):                               # original flame-petal ring
        a=k*math.pi/16-u*.04; r0,r1=R+14,R+64; q=.085
        d.polygon([(cx+r0*math.cos(a-q),cy+r0*math.sin(a-q)),(cx+r1*math.cos(a),cy+r1*math.sin(a)),(cx+r0*math.cos(a+q),cy+r0*math.sin(a+q))],fill=(216,162,62),outline=(58,16,18),width=4)
    d.ellipse((cx-R-24,cy-R-24,cx+R+24,cy+R+24),fill=(216,162,62),outline=(58,16,18),width=5); d.ellipse((cx-R-7,cy-R-7,cx+R+7,cy+R+7),fill=(58,16,18))
    fr.paste(c,(cx-R,cy-R),m)
    fr=fr.convert('RGBA')
    for im,y,dl in ((TT[0],800,.35),(text('สัญลักษณ์แห่งความกตัญญู',F('SemiBold',68),(255,244,218),(58,12,16),9),955,.8)):
        a=ease((u-dl)/.5)
        if a>0: fr.alpha_composite(alpha(im,a),(0,int(y+30*(1-a))-im.height//2))
    return fr
FL=[0.12,.34,T(1,-.25),T(27,1.0),T(27,1.22),T(30,.0)]        # lightning flashes
def frame(t):
    if t>=E1+.5: fr=emblem(t)
    else:
        k=max(j for j,s in enumerate(S) if s[0]<=t); fr=cam(k,t); a=(t-S[k][0])/.35
        if k and a<1: fr=Image.blend(cam(k-1,t),fr,max(0,a))
        fr=Image.composite(DK,fr,GR)
        fl=max([math.exp(-(t-f)*9) for f in FL if t>=f] or [0])
        if fl>.02: fr=Image.blend(fr,Image.new('RGB',(W,H),(255,240,200)),min(.6,fl*.6))
        fr=fr.convert('RGBA'); ov=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(ov)
        for x,y,r,sp,ph in MO:
            y=(y-t*46*sp)%H; x+=18*math.sin(t*.7+ph); d.ellipse((x-r,y-r,x+r,y+r),fill=(246,204,110,int(150*(.5+.5*math.sin(t*2+ph)))))
        fr.alpha_composite(ov)
        for a0,b,im in TG:
            if a0<=t<b: a=min(ease((t-a0)/.35),(b-t)/.25); a=max(0,min(1,a)); fr.alpha_composite(alpha(im,a),(48,int(48-26*(1-a))))
        t0=END[5]-GAPS[6]+.15; t1=T(6,-.35)
        if t0<=t<t1:
            for im,y,dl in ((TT[0],800,0),(TT[1],955,.3)):
                a=min(ease((t-t0-dl)/.4),(t1-t)/.3); a=max(0,min(1,a)); fr.alpha_composite(alpha(im,a),(0,int(y+30*(1-a))-im.height//2))
        for a0,b,im in SUB:
            if a0<=t<b: fr.alpha_composite(im,(0,958-im.height//2))
        if t>E1: fr=Image.blend(fr,emblem(t),(t-E1)/.5)
    fr=fr.convert('RGB'); q=min(1,t/.4,(DUR-t)/1.0)
    return fr if q>=1 else Image.blend(Image.new('RGB',(W,H)),fr,max(0,q))
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[float(x) for x in sys.argv[2:]]; n=len(ts); c=Image.new('RGB',(6*360,(n+5)//6*360))
        for i,t in enumerate(ts): c.paste(frame(t).resize((356,356)),(i%6*360,i//6*360))
        c.save(f'{HERE}/test.jpg',quality=88)
    else:
        k,of=int(sys.argv[2]),int(sys.argv[3]); N=int(DUR*FPS); a,b=N*k//of,N*(k+1)//of
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','fast','-crf','20','-pix_fmt','yuv420p',f'{HERE}/part_{k}.mp4'],stdin=subprocess.PIPE)
        for n in range(a,b): ff.stdin.write(frame(n/FPS).tobytes())
        ff.stdin.close(); sys.exit(ff.wait())

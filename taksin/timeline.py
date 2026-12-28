"""Line timing: LN = [(start, end, speaker, text, source, scene index)], SC = [(start, image, scene index)]"""
import json,os
from story import STORY,NAME
HERE=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(f'{HERE}/audio/lines.json')); RATE={}
HEAD=1.2; GAP=.38; TURN=.55; SCENE=.75; AFTER=dict(a4=3.2,a1=.7,b5=1.1,t1=.8,t2=2.6,c2=1.2,c4=.6,c7=.8,d2=1.8,d5=.6); TAIL=1.8
LN=[]; SC=[]; t=HEAD
for k,(im,ls) in enumerate(STORY):
    SC.append((0 if k==0 else t-.3,im,k)); p=None
    for sp,tx,src in ls:
        if p and p!=sp: t+=TURN-GAP
        d=D[src]/RATE.get(sp,1); LN.append((t,t+d,sp,tx,src,k)); t+=d+AFTER.get(src,GAP); p=sp
    t+=SCENE-GAP
DUR=t-SCENE+GAP+TAIL
AT={l[4]:l[0] for l in LN}; EN={l[4]:l[1] for l in LN}
if __name__=='__main__':
    for l in LN: print(f'{l[0]:.2f} {l[1]-l[0]:.2f}',STORY[l[5]][0],l[2],l[4],l[3][:50])
    print(DUR)

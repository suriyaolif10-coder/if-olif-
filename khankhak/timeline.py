"""Line timing: LN = [(start, end, speaker, text, source, scene index)], SC = [(start, image, scene index)]"""
import json,os
from story import STORY,NAME
HERE=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(f'{HERE}/audio/lines.json')); RATE=dict(N=1.1)   # the narrator is sped up a little
HEAD=.7; GAP=.32; TURN=.42; SCENE=.62; AFTER={'v4':3.3,'f3':2.6,'e2':.8,'v28':.5,'x0':.8,'v24':1.9}; TAIL=1.4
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

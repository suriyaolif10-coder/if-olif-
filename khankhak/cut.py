"""python3 cut.py scene...  -> layers/<scene>_<limb>.png and layers/<scene>_bg.png (hole filled with LaMa)"""
import sys,cv2,numpy as np; from limbs import LIMB
S=2048; KR='/tmp/claude-0/s/958264823922/scratchpad/kr/'; EL=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)); yy,xx=np.mgrid[0:S,0:S]
def pm(p): m=np.zeros((S,S),np.uint8); cv2.fillPoly(m,[np.array(p,np.int32)],1); return m
def flood(im,poly,th):
    """line art: everything reachable from the polygon edge without crossing a dark outline is background"""
    p=pm(poly); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); dark=(g<th).astype(np.uint8); dark=cv2.morphologyEx(dark,cv2.MORPH_CLOSE,EL(5))
    free=((dark==0)&(p==1)).astype(np.uint8); n,l=cv2.connectedComponents(free,connectivity=4)[:2]; rim=(p==1)&(cv2.erode(p,EL(5))==0)
    return p,l,rim
def limb(im,poly,th,joints,o={}):
    p,l,rim=flood(im,poly,th)
    if joints:                                   # the cut across the joint is not a background edge
        P=o.get('jc',joints[0][0]); rim=rim&(np.hypot(xx-P[0],yy-P[1])>o.get('jr',max(joints[0][1]*1.6,40)))
    seeds=np.unique(l[rim]); bgm=np.isin(l,seeds[seeds>0]); fg=((p==1)&~bgm).astype(np.uint8); fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,EL(5))
    n,l2,st,_=cv2.connectedComponentsWithStats(fg); return np.isin(l2,[i for i in range(1,n) if st[i,4]>max(900,.06*st[1:,4].max())]).astype(np.uint8)
def soft(m): return np.clip(cv2.GaussianBlur(m.astype(np.float32),(0,0),1.3)*1.5-.25,0,1)
if __name__=='__main__':
    import torch; from torch.jit._serialization import load; torch.set_num_threads(2); M=load('/tmp/claude-0/s/958264823922/scratchpad/m/lama.pt',map_location='cpu').eval()
    def lama(im,mask):
        W=1024; s=cv2.resize(im,(W,W),interpolation=cv2.INTER_AREA); m=(cv2.resize(mask,(W,W))>20).astype(np.float32)
        with torch.no_grad(): r=M(torch.from_numpy(s/255.).float().permute(2,0,1)[None],torch.from_numpy(m)[None,None])[0].permute(1,2,0).numpy()
        r=cv2.resize((np.clip(r,0,1)*255).astype(np.uint8),(S,S),interpolation=cv2.INTER_CUBIC); a=cv2.GaussianBlur(mask,(0,0),2.5)[...,None]/255.; return (im*(1-a)+r*a).astype(np.uint8)
    for n in sys.argv[1:]:
        im=cv2.imread(KR+n+'.png'); hole=np.zeros((S,S),np.uint8); ms={}
        for nm,poly,th,js,o in LIMB[n]: ms[nm]=limb(im,poly,th,js,o)
        for nm,poly,th,js,o in LIMB[n]:
            m=ms[nm].copy(); keep=np.zeros((S,S),bool); src=im.copy()
            for q in o.get('minus',[]):
                J=[x for x in LIMB[n] if x[0]==q][0]; P,ra,rb,_=J[3][0]; m[(ms[q]==1)&(np.hypot(xx-P[0],yy-P[1])>ra)]=0
            m0=m.copy()
            if 'ext' in o: e=pm(o['ext']); src[(e==1)&(m==0)]=im[o['skin'][1],o['skin'][0]]; m0=m|e
            cv2.imwrite(f'layers/{n}_{nm}.png',np.dstack([src,(soft(m0)*255).astype(np.uint8)]))
            d=cv2.dilate(m,EL(17))
            if js and 'body' not in ms: P,ra,_,_=js[0]; d[np.hypot(xx-P[0],yy-P[1])<ra]=0
            hole|=d
            for e in('erase','erase2','erase3'):
                if e in o: hole|=pm(o[e])
        for *_,o in LIMB[n]:                         # plain sun disc: flat colour beats LaMa next to the arm stump
            if 'disc' in o: x0,y0,R=o['disc']; q=(hole==1)&(np.hypot(xx-x0,yy-y0)<R); f=im[o['flat'][1]-6:o['flat'][1]+6,o['flat'][0]-6:o['flat'][0]+6].reshape(-1,3).mean(0); a=cv2.GaussianBlur(q.astype(np.float32),(0,0),1.2)[...,None]; im=(im*(1-a)+f*a).astype(np.uint8); hole[q]=0
        cv2.imwrite(f'layers/{n}_bg.png',lama(im,hole*255)); print(n,flush=True)

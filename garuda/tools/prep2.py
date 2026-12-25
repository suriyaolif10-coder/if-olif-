import sys,cv2,numpy as np
ns=sys.argv[1:]; sys.argv=['x']; exec(open('inp.py').read().split('for n in sys.argv')[0]); from cut import cut
L='/home/user/if-olif-/garuda/layers/'; yy,xx=np.mgrid[0:2752,0:1536]
for n in ns:
    im,o=cut(n)
    if n=='s02': o['ga']=o['ga']*~((yy<1300)&(np.abs(xx-768)>12+(yy-1190)*.55)&(np.abs(xx-768)<150))
    if n=='s06': o['vi']=o['vi']*~((xx>1040)&(yy<1640))
    if n=='s07': o['ar']=o['ar']*((np.abs(xx-768)<560)&(yy<2420)&(yy>330)&((yy>1100)|(np.abs(xx-768)<300)))
    if n=='s08':
        a=np.load('s08.npz')['a']/255.; g=np.where(yy<1250,np.clip((a-.5)/.2,0,1),o['ga']); g=g*~((yy>1480)&((xx<420)|(xx>1180)))*(yy>300)
        eg=((xx-762)/375)**2+((yy-2090)/400)**2<1; g=np.where(eg&(yy>1830)&(yy<2500),1,g); o['ga']=cv2.GaussianBlur(g.astype(np.float32),(0,0),1)
    if n=='s11': o['vi']=o['vi']*~((xx>535)&(yy<1960)&(xx>535+(yy-1180)*.12))
    if n=='s17': o={k:v*(yy<2200) for k,v in o.items()}
    for k,v in o.items():
        r=(v>.3).astype(np.uint8); q,l,st,_=cv2.connectedComponentsWithStats(r); v=v*np.isin(l,[i for i in range(1,q) if st[i,4]>2500]+([0] if 0 else [])) if q>1 else v; o[k]=v
        cv2.imwrite(L+f'{n}_{k}.png',np.dstack([im,(np.clip(v,0,1)*255).astype(np.uint8)]))
    m=(np.max(list(o.values()),0)>.15).astype(np.uint8)*255; cv2.imwrite(L+n+'_bg.png',lama(im,dil(m,27)))

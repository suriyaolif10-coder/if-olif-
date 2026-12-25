import sys; sys.argv=['x']; import cv2,numpy as np
exec(open('inp.py').read().split('for n in sys.argv')[0]); from cut import cut
L='/home/user/if-olif-/garuda/layers/'; im,o=cut('s16'); v=np.maximum(o['ga'],o['na']).astype(np.float32)
g=np.zeros(v.shape,np.uint8); cv2.fillPoly(g,[np.array([(690,790),(780,770),(960,800),(1010,960),(1010,1250),(960,1330),(850,1330),(780,1420),(690,1260)])],255); g=cv2.GaussianBlur(g,(0,0),6)/255.
v=np.maximum(v,g); cv2.imwrite(L+'s16_ga.png',np.dstack([im,(v*255).astype(np.uint8)]))
m=((v>.1)*255).astype(np.uint8); cv2.fillPoly(m,[np.array([(560,600),(700,600),(1080,600),(1240,900),(1000,1600),(600,1600)])],255)
cv2.imwrite(L+'s16_bg.png',lama(im,dil(m,31)))

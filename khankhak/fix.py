"""Hand repairs of the filled backgrounds (run once after cut.py s14 s17)"""
import cv2,numpy as np
p='layers/s14_bg.png'; im=cv2.imread(p); q=1.0125; L=lambda P:(np.array([(1400+x*q,y*q) for x,y in P])*16).astype(np.int32)
wine=im[500:520,1410:1412].reshape(-1,3); wine=np.median(im[330:380,1405:1440].reshape(-1,3),0); cream=np.median(im[100:140,1700:1760].reshape(-1,3),0)
m=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(m,[L([(0,545),(0,360),(60,350),(112,338),(175,262),(215,225),(270,205),(330,205),(390,205),(440,235),(475,280),(540,335),(640,345),(640,468),(560,474),(490,520),(455,600),(20,600)])],255,cv2.LINE_AA,4)
a=cv2.GaussianBlur(m,(0,0),1.5)[...,None]/255.; g=np.random.default_rng(1).normal(0,2,im.shape[:2])[...,None]; im=im*(1-a)+(wine+g)*a; C=[(150,262,34),(205,222,46),(275,190,52),(350,186,50),(420,205,50),(478,250,42),(530,290,44)]
for x,y,r in C: cv2.circle(im,(int((1400+x*q)*16),int(y*q*16)),int((r+3)*16),(26,22,40),-1,cv2.LINE_AA,4)
for x,y,r in C: cv2.circle(im,(int((1400+x*q)*16),int(y*q*16)),int(r*16),tuple(cream),-1,cv2.LINE_AA,4)
cv2.fillPoly(im,[L([(150,235),(230,150),(420,150),(540,250),(530,300),(480,262),(420,215),(350,200),(275,205),(205,232)])],tuple(cream),cv2.LINE_AA,4)
cv2.imwrite(p,np.clip(im,0,255).astype(np.uint8))
p='layers/s17_bg.png'; im=cv2.imread(p).astype(np.float32); f=.78125; P=[(240,160),(300,135),(385,135),(410,160),(385,215),(345,275),(262,390),(214,390),(222,365),(262,290),(236,250)]
m=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(m,[(np.array([(800+x*f,450+y*f) for x,y in P])*16).astype(np.int32)],255,cv2.LINE_AA,4); a=cv2.GaussianBlur(m,(0,0),2)[...,None]/255.
l=cv2.blur(im[:,960:975].mean(1,keepdims=True),(1,9)); r=cv2.blur(im[:,1122:1134].mean(1,keepdims=True),(1,9)); r=r.reshape(-1,1,3); l=l.reshape(-1,1,3); l=np.where((np.arange(2048)<655)[:,None,None],l,r); u=np.clip((np.arange(2048)-967)/160,0,1)[None,:,None]
im=im*(1-a)+(l*(1-u)+r*u)*a; cv2.imwrite(p,np.clip(im,0,255).astype(np.uint8))

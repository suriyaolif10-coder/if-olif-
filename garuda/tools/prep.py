import cv2,numpy as np,os
exec(open('inp.py').read().split('for n in sys.argv')[0])
L='/home/user/if-olif-/garuda/layers/'; os.makedirs(L,exist_ok=True)
def save(n,im,al): cv2.imwrite(L+n+'.png',np.dstack([im,al]))
def hard(a): return (np.clip((a/255.-.3)/.45,0,1)*255).astype(np.uint8)
yy,xx=np.mgrid[0:2752,0:1536]
for n in('s01','s13','s18'):
    im=cv2.imread(G+n+'.jpg'); a=hard(np.load(n+'.npz')['a']); save(n+'_fg',im,a); cv2.imwrite(L+n+'_bg.png',cv2.imread(n+'_bg.png'))
cv2.imwrite(L+'s01_off.png',cv2.imread('s01_off.png'))
# s14: Indra, bolt, Garuda
im=cv2.imread(G+'s14.jpg'); a=np.load('s14.npz')['a']; a2=a.copy(); a2[(yy>2030)&(a<200)]=0
cv2.imwrite(L+'s14_bg.png',lama(im,dil(((a2>60)*255).astype(np.uint8),41)))
p=np.zeros_like(a); cv2.fillPoly(p,[np.array([(888,868),(640,1205),(815,1125),(610,1590),(665,1600),(990,1005),(840,1070),(905,880)])],255); p=dil(p,9)
h=hard(a2); bolt=np.minimum(h,cv2.GaussianBlur(p,(0,0),1.5)); rest=np.where(p>128,0,h).astype(np.uint8); up=((yy<1440)&(xx>790))|((yy<1290))
save('s14_bolt',im,bolt); save('s14_in',im,np.where(up,rest,0).astype(np.uint8)); save('s14_ga',im,np.where(up,0,rest).astype(np.uint8))
# s15: feather only
im=cv2.imread(G+'s15.jpg'); a=np.load('s15.npz')['a'].copy(); a[yy<970]=0
cv2.imwrite(L+'s15_bg.png',lama(im,dil(((a>40)*255).astype(np.uint8),41))); save('s15_fe',im,hard(a))

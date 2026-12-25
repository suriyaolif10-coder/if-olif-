import cv2,numpy as np,torch,sys,time
torch.set_num_threads(2)
G='/home/user/if-olif-/garuda/img/'; M=torch.jit.load('lama.pt',map_location='cpu').eval()
def lama(im,mask):
    h,w=im.shape[:2]; W,H=768,1376; s=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA); m=(cv2.resize(mask,(W,H))>20).astype(np.float32)
    with torch.no_grad(): r=M(torch.from_numpy(s/255.).float().permute(2,0,1)[None],torch.from_numpy(m)[None,None])[0].permute(1,2,0).numpy()
    r=cv2.resize((np.clip(r,0,1)*255).astype(np.uint8),(w,h),interpolation=cv2.INTER_CUBIC); a=cv2.GaussianBlur(mask,(0,0),3)[...,None]/255.
    return (im*(1-a)+r*a).astype(np.uint8)
def dil(m,k): return cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
for n in sys.argv[1:]:
    t=time.time(); im=cv2.imread(G+n+'.jpg'); a=np.load(n+'.npz')['a']; bg=lama(im,dil((a>40).astype(np.uint8)*255,41)); cv2.imwrite(n+'_bg.png',bg)
    if n in('s01',):   # lightning-free version
        b,g,r=[bg[...,i].astype(int) for i in range(3)]; L=((r>170)&(r-b>60)).astype(np.uint8)*255; L=cv2.morphologyEx(L,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
        cv2.imwrite(n+'_off.png',lama(bg,dil(L,45)))
    print(n,time.time()-t)

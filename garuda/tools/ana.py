import cv2,numpy as np,onnxruntime as o,sys
G='/home/user/if-olif-/garuda/img/'
so=o.SessionOptions(); so.intra_op_num_threads=3
A=o.InferenceSession('seg.onnx',so);B=o.InferenceSession('seg2.onnx',so);D=o.InferenceSession('depth.onnx',so)
rows=[]
for n in sys.argv[1:]:
    im=cv2.imread(G+n+'.jpg')[:,:,::-1]; h,w=im.shape[:2]; out=[]
    for S,mean in((A,(.485,.456,.406)),(B,(.5,.5,.5))):
        s=1024/max(h,w); r=cv2.resize(im,(int(w*s),int(h*s)),interpolation=cv2.INTER_AREA); p=np.zeros((1024,1024,3),np.float32); x0=(1024-r.shape[1])//2; p[:,x0:x0+r.shape[1]]=r/255.-np.array(mean); 
        m=S.run(None,{S.get_inputs()[0].name:p.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]; m=(m-m.min())/(m.max()-m.min()); out.append(cv2.resize(m[:,x0:x0+r.shape[1]],(w,h)))
    q=(cv2.resize(im,(384,384),interpolation=cv2.INTER_AREA)/255.-[.485,.456,.406])/[.229,.224,.225]
    d=D.run(None,{D.get_inputs()[0].name:q.transpose(2,0,1)[None].astype(np.float32)})[0].squeeze(); d=(d-d.min())/(d.max()-d.min()); d=cv2.resize(d,(w,h),interpolation=cv2.INTER_CUBIC)
    np.savez_compressed(n+'.npz',a=(out[0]*255).astype(np.uint8),b=(out[1]*255).astype(np.uint8),d=(np.clip(d,0,1)*255).astype(np.uint8))
    t=[cv2.resize(x,(200,358)) for x in (im,)+tuple(np.repeat((np.clip(x,0,1)*255).astype(np.uint8)[...,None],3,2) for x in (*out,d))]; rows.append(np.hstack(t))
while len(rows)%2: rows.append(rows[0]*0)
cv2.imwrite('ana.jpg',np.vstack([np.hstack(rows[i:i+2]) for i in range(0,len(rows),2)])[:,:,::-1])

"""Cut the takes into lines (the style prompt was read aloud at the start; it is dropped) -> audio/l_ID.wav, audio/lines.json"""
import json,wave,numpy as np
B=dict(a=dict(a1=(8.95,14.9),a2=(15.92,23.9),a3=(24.92,29.4),a4=(30.59,32.8),a5=(33.91,41.85),a6=(42.55,99)),
 b=dict(b1=(9.51,14.9),b2=(15.69,20.6),b3=(21.36,23.65),b4=(24.45,28.35),b5=(29.07,35.15),b6=(35.98,99)),
 c=dict(c1=(11.28,14.6),c2=(15.03,18.5),c3=(19.55,22.5),c4=(23.44,32.58),c5=(33.50,39.2),c6=(39.75,43.6),c7=(44.34,99)),
 d=dict(d1=(8.58,15.95),d2=(16.97,22.9),d3=(23.66,29.2),d4=(30.2,34.35),d5=(34.97,99)),t=dict(t1=(5.98,11.75),t2=(12.15,99)))
D={}
for g,ls in B.items():
    w=wave.open(f'audio/d_{g}.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
    for i,(a,b) in ls.items():
        y=x[int(max(0,a-.08)*sr):int((b+.08)*sr)].copy(); e=np.where(np.abs(y)>.01)[0]; y=y[max(0,e[0]-int(.05*sr)):e[-1]+int(.12*sr)]
        f=int(.02*sr); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); y*=.1/np.sqrt((y[np.abs(y)>.01]**2).mean()); y=np.clip(y,-.99,.99)
        o=wave.open(f'audio/l_{i}.wav','wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((y*32767).astype('<i2').tobytes()); o.close(); D[i]=round(len(y)/sr,2)
json.dump(D,open('audio/lines.json','w')); print(D,sum(D.values()))

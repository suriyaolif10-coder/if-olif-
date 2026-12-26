"""Cut the takes into one wav per script line -> audio/l_<source>.wav (24 kHz) and audio/lines.json"""
import numpy as np,wave,json,re; from story import STORY
L={s:t for _,b in STORY for _,t,s in b}; V=[l.strip() for l in open('narration_v1.txt') if l.strip()]
def rd(f): w=wave.open(f); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768,w.getframerate()
def gaps(a,sr):
    h=sr//100; e=np.sqrt((a[:len(a)//h*h].reshape(-1,h)**2).mean(1)); q=e<max(.005,e.max()*.025); r=[];k=0
    while k<len(q):
        if q[k]:
            j=k
            while j<len(q) and q[j]: j+=1
            if j-k>=12: r.append((k/100,j/100))
            k=j
        else: k+=1
    return r
FIX=dict(ke=dict(ids=['a0','b0','b1','b2','c0'],b=[8.14,13.73,20.61,25.64]),kt=dict(ids=['e0','f1','e1','f2','e2','h0','h1','h2','h3'],b=[7.0,11.69,15.09,19.69,25.06,30.43,34.82,40.03]),su=dict(ids=['a1','d0'],b=[6.55]),vi=dict(ids=['f0','c1','f3'],b=[7.55,14.6]))
TK=dict(mf=['g0','g1','g2'],n0=['v0','v1','v2','v3','v4','x0'],n1=['_']+[f'v{i}' for i in range(5,15)],n2=['_']+[f'v{i}' for i in range(15,22)],n3=['_']+[f'v{i}' for i in range(22,30)],n4=['_']+[f'v{i}' for i in range(30,38)])
out={}
for t in list(FIX)+list(TK):
    f=f'audio/{t}.wav' if t in('n1','n2','n3','n4') else f'audio/d_{t}.wav'; a,sr=rd(f); D=len(a)/sr; g=gaps(a,sr)
    if t in FIX: ids=FIX[t]['ids']; b=FIX[t]['b']
    else:
        ids=TK[t]; pre=ids[0]=='_'; T=[len(re.sub(r'[\u0e31\u0e34-\u0e3a\u0e47-\u0e4e\s.!?]','',L.get(i) or V[int(i[1:])])) +4 for i in ids if i!='_']; T=([10/D*sum(T)/(1-10/D)] if pre else [])+T; c=[x for x in g if .3<x[0] and x[1]<D-.3]; S=sum(T)
        mid=[(x+y)/2 for x,y in c]; w=[y-x for x,y in c]; n=len(ids); INF=1e9; best=[{-1:(0,None)}]
        for k in range(n):                       # dynamic programming over the pauses
            nb={}
            for j in ([len(c)] if k==n-1 else range(len(c))):
                e=D if j==len(c) else mid[j]
                for i,(co,_) in best[-1].items():
                    if i<j:
                        s0=0 if i<0 else mid[i]; ex=T[k]/S*D; q=co+((e-s0-ex)/ex)**2*4-(0 if j==len(c) else min(w[j],1.2)*2.2)
                        if q<nb.get(j,(INF,))[0]: nb[j]=(q,i)
            best.append(nb)
        j=len(c); b=[]
        for k in range(n,0,-1): j=best[k][j][1]; b.append(mid[j]) if j>=0 else 0
        b=b[::-1]
    if t=='n3': b[1]=15.05
    e=[0]+b+[D]
    if t in('n3','n4'): print(t,'gaps',[(round(x,2),round(y,2)) for x,y in g if y-x>.15],'cuts',[round(q,2) for q in b])
    if t[0]=='n': print(t,'prefix',round(e[1],1) if ids[0]=='_' else 0)
    for i,x,y in zip(ids,e,e[1:]):
        if i=='_': continue
        s=a[int(x*sr):int(y*sr)]; h=sr//100; en=np.sqrt((s[:len(s)//h*h].reshape(-1,h)**2).mean(1)); on=np.where(en>max(.006,en.max()*.03))[0]; s=s[max(0,(on[0]-6)*h):(on[-1]+14)*h].copy()
        s[:h]*=np.linspace(0,1,h); s[-3*h:]*=np.linspace(1,0,3*h); s*=.1/np.sqrt((s[np.abs(s)>.01]**2).mean()); s=np.clip(s,-.99,.99)
        w=wave.open(f'audio/l_{i}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((s*32767).astype('<i2').tobytes()); w.close(); out[i]=round(len(s)/sr,2)
json.dump(out,open('audio/lines.json','w')); print(out); print(sum(out.values()))

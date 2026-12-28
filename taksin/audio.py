"""Voices + an original dark cinematic score (strings, gong, war drums; synthesised here) + effects -> audio/mix.wav, audio/env.npz"""
import numpy as np,subprocess,wave
from timeline import *
SR=44100; OUT=4.5; N=int((DUR+OUT)*SR); rng=np.random.default_rng(7)
def load(p,af=None,ch=1): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
voice=np.zeros(N); ENV=np.zeros(int(DUR*100)+500); w=int(.06*SR); K=np.ones(w)/w
for a,b,sp,tx,src,k in LN:
    v=load(f'{HERE}/audio/l_{src}.wav','aecho=.85:.45:55|90:.14|.08' if sp=='T' else None); fr=np.fft.rfftfreq(len(v),1/SR); v=np.fft.irfft(np.fft.rfft(v)*(fr>70)*(1+.4*np.exp(-((np.log2(np.maximum(fr,1)/3200))/.9)**2)),len(v))
    lv=np.sqrt(np.convolve(v**2,K,'same'))+1e-6; v*=np.convolve(np.minimum(1,.09/lv)**.5,K,'same'); v*=10**(-16.5/20)/np.sqrt(np.mean(v[np.abs(v)>.012]**2)); v=np.tanh(v*1.1)/1.1
    i=int(a*SR); voice[i:i+len(v)]+=v; h=SR//100; e=np.sqrt((v[:len(v)//h*h].reshape(-1,h)**2).mean(1)); j=int(a*100); ENV[j:j+len(e)]=e
np.savez(f'{HERE}/audio/env.npz',e=np.clip(np.convolve(ENV,np.ones(5)/5,'same')/.16,0,1))
mus=np.zeros((N,2)); sfx=np.zeros((N,2)); hz=lambda m:440*2**((m-69)/12)
def add(buf,t,s,g=1,pan=0.):
    a=int(t*SR)
    if 0<=a<N: s=s[:N-a]; buf[a:a+len(s),0]+=s*g*min(1,1-pan); buf[a:a+len(s),1]+=s*g*min(1,1+pan)
def ar(n,a,r): e=np.ones(n); a=min(n,max(1,int(a*SR))); r=min(n,max(1,int(r*SR))); e[:a]=np.linspace(0,1,a); e[-r:]*=np.linspace(1,0,r); return e
def strings(m,d,br=6): t=np.arange(int(d*SR))/SR; return sum(np.sin(2*np.pi*hz(m)*dt*q*t+q*dt*9+.15*np.sin(2*np.pi*5*t+dt*50))*np.exp(-q/br)/q for q in range(1,10) for dt in(.996,1.,1.0042))*.3*ar(len(t),min(.9,d*.35),min(1.2,d*.4))
def noise(d,lo,hi): n=int(d*SR); F=np.fft.rfft(rng.standard_normal(n)); f=np.fft.rfftfreq(n,1/SR); s=np.fft.irfft(F*(f>lo)*np.exp(-(f/hi)**2),n); return s/np.abs(s).max()
def drum(f=56,d=.9): t=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*(f*t+f*.09*(1-np.exp(-t*22))))*np.exp(-t*5/d)+.18*noise(d,120,1400)*np.exp(-t*38))*ar(len(t),.002,.08)
def gong(f=98,d=6): t=np.arange(int(d*SR))/SR; return sum(np.sin(2*np.pi*f*q*t+q)*np.exp(-t*(.5+.35*q))/q**.7 for q in(1,1.48,2.02,2.74,3.6))*.4*ar(len(t),.01,1)
def whoosh(d=1.2,lo=250,hi=2600): s=noise(d,lo,hi); return s*np.sin(np.pi*np.linspace(0,1,len(s))**.7)**2
D_,BIG=drum(),drum(44,1.8)
# chords in D minor; mood = (seconds per chord, pattern on eighths, bpm, brightness)
CH=[(38,50,57,62,65),(34,46,53,62,65),(41,53,57,60,65),(36,48,55,60,64)]; HOPE=[(38,50,57,62,66),(43,55,59,62,67),(33,45,57,61,64),(38,50,57,62,66)]
MOOD=dict(s01=('slow',0),s02=('chase',0),s03=('hero',0),s04=('walk',0),s05=('walk',0),s06=('slow',0),s07=('tense',0),s08=('war',0),s09=('hero',1),s10=('war',0),s11=('slow',1),s12=('hero',1),s13=('hero',0))
PT=dict(slow=(60,[1,0,0,0,0,0,0,0]),walk=(84,[1,0,0,.4,.7,0,0,0]),tense=(72,[1,0,0,0,.5,.3,0,0]),chase=(126,[1,.3,.5,1,.3,.5,.9,.4]),war=(120,[1,.2,.6,.9,.2,1,.5,.6]),hero=(92,[1,0,.3,.6,.8,0,.4,.3]))
for j,(a,im,k) in enumerate(SC):
    b=SC[j+1][0] if j+1<len(SC) else DUR; md,mj=MOOD[im]; bpm,pt=PT[md]; q=30/bpm; bar=8*q; t=a; i=0
    if im=='s08':
        for u in np.arange(AT['c1'],AT['t2']-.4,.5): add(sfx,u,drum(50,1.1),.8)
    while t<b-.2:
        ch=(HOPE if mj else CH)[i%4]; d=min(bar,b-t)
        for n_,m in enumerate(ch): add(mus,t,strings(m,d+.9,3.5 if md in('slow','tense') else 6),(.5 if n_<2 else .3),(-.4,.3,-.2,.35,0)[n_])
        for n_ in range(8):
            if pt[n_] and t+n_*q<b: add(mus,t+n_*q,D_,pt[n_]*(.95 if md in('war','chase') else .6),(-.2,.2)[n_%2])
        if md in('chase','war'):                 # low string pulse
            for n_ in range(8):
                if t+n_*q<b: add(mus,t+n_*q,strings(ch[1],q*.9,5),.35,.1)
        t+=bar; i+=1
    if md in('slow','hero','tense'): add(mus,a,gong(),.5)
for d,g in((.043,.25),(.071,.2),(.113,.15),(.171,.1)): n=int(d*SR); mus[n:]+=mus[:-n,::-1]*g
mus*=10**(-30/20)/np.sqrt((mus**2).mean())
def fire(d): s=noise(d,60,500)*.4; [s.__setitem__(slice(i,i+900),s[i:i+900]+rng.uniform(.2,1)*rng.standard_normal(len(s[i:i+900]))*np.exp(-np.arange(len(s[i:i+900]))/160)) for i in rng.integers(0,len(s)-10,int(d*13))]; return s*ar(len(s),.6,.8)
def hoof(): return noise(.09,120,1100)*np.exp(-np.linspace(0,7,int(.09*SR)))
def clang(): t=np.arange(int(.5*SR))/SR; return sum(np.sin(2*np.pi*f*t) for f in(2130,3270,4710))*np.exp(-t*11)*.3
def crash(): t=np.arange(int(.7*SR))/SR; s=noise(.7,700,7000)*np.exp(-t*9); [s.__setitem__(slice(i,i+2500),s[i:i+2500]+.4*np.sin(2*np.pi*f*np.arange(len(s[i:i+2500]))/SR)*np.exp(-np.arange(len(s[i:i+2500]))/500)) for i,f in zip(rng.integers(0,15000,9),rng.uniform(1300,3600,9))]; return s
def crowd(d): t=np.arange(int(d*SR))/SR; s=sum(np.sin(2*np.pi*np.cumsum(f*(1+.05*np.sin(2*np.pi*rng.uniform(2,5)*t+p)))/SR*q)/q for f,p in zip(rng.uniform(150,320,14),rng.uniform(0,6,14)) for q in(1,2,3,4)); return (s/np.abs(s).max()+.25*noise(d,500,2200))*np.sin(np.pi*np.linspace(0,1,len(t))**.6)
def trumpet(): t=np.arange(int(1.5*SR))/SR; f=330+230*np.sin(np.pi*t/1.5)+25*np.sin(2*np.pi*23*t); ph=2*np.pi*np.cumsum(f)/SR; return sum(np.sin(q*ph)/q**.6 for q in range(1,9))*.25*np.sin(np.pi*t/1.5)**.6
B={im:(SC[j+1][0] if j+1<len(SC) else DUR) for j,(a,im,k) in enumerate(SC)}; A={im:a for a,im,k in SC}; B5=AT['b5']+3.6; HIT=AT['t2']+2.75
add(sfx,A['s01'],fire(B['s01']),.5); add(sfx,A['s02'],noise(B['s02']-A['s02'],900,7000)*ar(int((B['s02']-A['s02'])*SR),.5,.6),.16); add(sfx,A['s04'],noise(8,900,7000)*ar(int(8*SR),.5,2.5),.16)
for a,b,st in((A['s02'],B['s02'],.19),(AT['c6']-.3,B['s10'],.19)): [add(sfx,u+rng.uniform(-.01,.01),hoof(),.5) for u in np.arange(a,b,st)]
for u in(A['s03']+.1,EN['a4']+.15,EN['d2']+.15): add(sfx,u,BIG,.9)
add(sfx,A['s06'],fire(B['s06']-A['s06']),.22); add(sfx,A['s07'],fire(7),.22)
for d in(0,.75,1.4): add(sfx,B5+d,crash(),.8); add(sfx,B5+d,drum(60,.6),.6)
add(sfx,EN['t1']-.3,crowd(1.5),.45); add(sfx,HIT-1.5,trumpet(),.4); add(sfx,HIT,BIG,1.2); add(sfx,HIT,crash(),.5); add(sfx,HIT,noise(1.2,60,900)*np.exp(-np.linspace(0,6,int(1.2*SR))),1.); add(sfx,HIT+.2,crowd(2.6),.55)
for a,b in((HIT+.5,HIT+3),(AT['c6']+.3,B['s10'])): [add(sfx,u,clang(),.16*rng.uniform(.4,1),rng.uniform(-.6,.6)) for u in np.sort(rng.uniform(a,b,9))]
[add(sfx,u,noise(.06,500,2600)*np.exp(-np.linspace(0,7,int(.06*SR))),.35*rng.uniform(.5,1),rng.uniform(-.5,.5)) for u in np.arange(AT['c4']+3.4,B['s09'],.27)]
add(sfx,AT['c6']-.3,fire(B['s10']-AT['c6']+.3),.35); add(sfx,AT['c6'],crowd(2.4),.35); [add(sfx,AT['c6']+d,BIG,.8) for d in(.4,1.6,2.9)]; add(sfx,A['s11']+1.6,whoosh(2.2,900,6000),.1); add(sfx,EN['c7']-1,gong(130),.5)
w=int(.25*SR); lev=np.sqrt(np.convolve(voice**2,np.ones(w)/w,'same')); g=np.clip(lev/.03,0,1); w=int(.7*SR); g=np.convolve(g,np.ones(w)/w,'same'); duck=(1-.62*np.clip(g*1.5,0,1))[:,None]
fade=np.ones(N); f=int(1.2*SR); q=int((DUR+.2)*SR); fade[q-f:q]=np.linspace(1,0,f); fade[q:]=0; fade=fade[:,None]; ov=np.zeros((N,2)); o=load(f'{HERE}/../garuda/audio/mix.wav',ch=2).reshape(-1,2)[-int(OUT*SR):]; i=int(DUR*SR); ov[i:i+len(o)]=o[:N-i]
mix=voice[:,None]*1.1+mus*duck*fade+sfx*(.14+.26*duck)*fade+ov*.8; mix=np.tanh(mix*.95); mix*=.93/np.abs(mix).max()
with wave.open(f'{HERE}/audio/mix.wav','wb') as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix*32767).astype('<i2').tobytes())
r=lambda x:round(20*np.log10(np.sqrt(np.mean(x**2))+1e-9),1)
for s in('a1','a2','b5','t1','c6','d2'): q=slice(int(AT[s]*SR),int(EN[s]*SR)); print(s,'voice',r(voice[q]*1.1),'music',r((mus*duck)[q]),'sfx',r((sfx*(.14+.26*duck))[q]))
print(N/SR)

"""Voices + an original Isan backing (khaen, phin, drum, ching - synthesised here) + light sound effects -> audio/mix.wav, audio/env.npz (lip sync)"""
import numpy as np,subprocess,wave
from timeline import *
SR=44100; OUT=4.5; N=int((DUR+OUT)*SR); rng=np.random.default_rng(7)
def load(p,af=None): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
voice=np.zeros(N); env={}
FX=dict(T='bass=g=4:f=130,aecho=.85:.5:60|95:.16|.09',I='aecho=.8:.5:90|160:.22|.12',M='asetrate=24000*1.16,atempo=.862,aresample=24000',F='asetrate=24000*.93,atempo=1.075,aresample=24000')
EN100=np.zeros((int(DUR*100)+500,)); 
for a,b,sp,tx,src,k in LN:
    r=RATE.get(sp,1); af=','.join(x for x in (f'atempo={r}' if r!=1 else '',FX.get(sp,'')) if x); v=load(f'{HERE}/audio/l_{src}.wav',af or None)
    F=np.fft.rfft(v); fr=np.fft.rfftfreq(len(v),1/SR); v=np.fft.irfft(F*(fr>75)*(1+.4*np.exp(-((np.log2(np.maximum(fr,1)/3200))/.9)**2)),len(v))
    w=int(.06*SR); lv=np.sqrt(np.convolve(v**2,np.ones(w)/w,'same'))+1e-6; v=v*np.convolve(np.minimum(1,(.09/lv))**.5,np.ones(w)/w,'same')
    v*=10**(-16.5/20)/np.sqrt(np.mean(v[np.abs(v)>.012]**2)); v=np.tanh(v*1.1)/1.1
    i=int(a*SR); v=v[:N-i]; voice[i:i+len(v)]+=v; h=SR//100; e=np.sqrt((v[:len(v)//h*h].reshape(-1,h)**2).mean(1)); j=int(a*100); EN100[j:j+len(e)]=np.maximum(EN100[j:j+len(e)],e)
np.savez(f'{HERE}/audio/env.npz',e=np.clip(np.convolve(EN100,np.ones(5)/5,'same')/.16,0,1))
mus=np.zeros((N,2)); sfx=np.zeros((N,2))
def add(buf,t,s,g=1,pan=0.):
    a=int(t*SR); 
    if a<0 or a>=N: return
    s=s[:N-a]; buf[a:a+len(s),0]+=s*g*min(1,1-pan); buf[a:a+len(s),1]+=s*g*min(1,1+pan)
hz=lambda m:440*2**((m-69)/12)
def ar(n,a,r): e=np.ones(n); a=max(1,int(a*SR)); r=max(1,min(n,int(r*SR))); a=min(a,n); e[:a]=np.linspace(0,1,a); e[-r:]*=np.linspace(1,0,r); return e
C={}
def khaen(m,d):
    k=('k',m,round(d,2))
    if k not in C:
        t=np.arange(int(d*SR))/SR; s=0
        for det in(.9975,1.0,1.0028):
            for q,g in enumerate((1,.75,.6,.35,.28,.15,.1),1): s=s+g*np.sin(2*np.pi*hz(m)*det*q*t+q*det*9)
        C[k]=s/9*ar(len(t),.035,min(.09,d*.4))*(1+.10*np.sin(2*np.pi*5.5*t))
    return C[k]
def phin(m,d=1.1):
    k=('p',m)
    if k not in C: t=np.arange(int(d*SR))/SR; C[k]=sum(np.sin(2*np.pi*hz(m)*q*t*(1+.0005*q*q))*np.exp(-t*(3.2+1.5*q))/q**.85 for q in range(1,10))*.45*ar(len(t),.002,.1)
    return C[k]
def noise(d,lo,hi):
    n=int(d*SR); F=np.fft.rfft(rng.standard_normal(n)); fr=np.fft.rfftfreq(n,1/SR); s=np.fft.irfft(F*(fr>lo)*np.exp(-(fr/hi)**2),n); return s/np.abs(s).max()
def drum(f,d): t=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(f*t+f*.1*(1-np.exp(-t*20))))*np.exp(-t*6/d)*ar(len(t),.002,.05)
SLAP=noise(.09,500,3500)*np.exp(-np.linspace(0,7,int(.09*SR))); CH=(lambda t:(np.sin(2*np.pi*3150*t)+.7*np.sin(2*np.pi*4870*t))*np.exp(-t*7))(np.arange(int(.6*SR))/SR); CHP=CH*np.exp(-np.arange(len(CH))/SR*40)
A=57; P=[0,3,5,7,10,12,15,17,19,22,24]        # A minor pentatonic, the 'lai yai' mode of the khaen
MOT=[[5,6,7,6,5,4,5,-1],[7,8,7,6,5,6,5,4],[3,4,5,4,3,2,3,-1],[5,5,6,7,8,7,6,5],[8,7,6,7,5,6,4,5],[4,5,3,4,2,3,1,0],[5,7,6,5,4,3,4,5],[2,3,4,5,4,3,2,0]]
FORM=[0,1,2,7,3,4,6,5,0,4,2,5]
MOOD=dict(s17='fast',s10='march',s11='march',s13='march',s14='march',s07='dark',s08='dark',s04='slow',s15='march',s12='mid')
def section(t0,t1,mood,seed):
    bpm=dict(fast=126,march=112,mid=96,slow=72,dark=66)[mood]; q=60/bpm/2; r=np.random.default_rng(seed); t=t0; bar=0
    while t<t1-.05:
        m=MOT[FORM[(bar+seed)%len(FORM)]]
        for i,n in enumerate(m):
            u=t+i*q
            if u>=t1: break
            if mood!='dark':
                if n>=0: add(mus,u,phin(A+P[n]+12,1.1),.34*(1.15 if i%4==0 else .85),.25)
                if n>=0 and mood in('fast','march') and i%2==0: add(mus,u+q/2,phin(A+P[n]+12,1.1),.16,.25)
            if n>=0 and (mood in('slow','dark') or bar%4>=2 or mood=='fast'):
                L=q*(1.9 if mood in('slow','dark') else .95)
                if mood not in('slow','dark') or i%2==0: add(mus,u,khaen(A+P[n]+(12 if mood!='dark' else 0),L),.15,-.3)
            if mood in('fast','march','mid'):
                if i in((0,3,4,6) if mood!='mid' else (0,4)): add(mus,u,drum(74 if i in(0,4) else 98,.38),.34 if i in(0,4) else .2)
                if i in(2,6,7): add(mus,u,SLAP,.10,.15)
                if i%2==0: add(mus,u,CH if i%4==2 else CHP,.035,.45)
            elif mood=='slow' and i%4==0: add(mus,u,CH,.03,.45)
        for i in range(0,8,4 if mood in('slow','dark') else 2):              # khaen drone, breathing in and out
            if t+i*q<t1: d=q*(3.9 if mood in('slow','dark') else 1.85); add(mus,t+i*q,khaen(A,d)+.8*khaen(A+7,d)+(.6*khaen(A+12,d) if mood!='dark' else 0),.085,-.3)
        if mood=='dark': add(mus,t,drum(52,1.6),.35)
        t+=8*q; bar+=1
MUSIC=f'{HERE}/../garuda/audio/music.mp3'            # the user's instrumental, same as the Garuda clip; without the file the synthesised band plays
import os
if os.path.exists(MUSIC):
    m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',MUSIC,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
    h=441; mono=np.abs(m.mean(1)); en=np.sqrt((mono[:len(mono)//h*h].reshape(-1,h)**2).mean(1)); on=np.maximum(0,np.diff(en,prepend=en[0])); L=800; hd=on[100:100+L]-on[100:100+L].mean()
    best=max(range(len(on)-2200,len(on)-L-250),key=lambda k:np.dot(on[k:k+L]-on[k:k+L].mean(),hd)/(on[k:k+L].std()+1e-9)); jump=(best-100)*h; X=SR//2; r_=np.linspace(0,1,X)[:,None]
    wrap=m[jump:jump+X]*np.sqrt(1-r_)+m[:X]*np.sqrt(r_); mus=m[:jump].copy()              # loop on the beat as often as needed
    while len(mus)<N: mus=np.concatenate([mus,wrap,m[X:jump]])
    mus=mus[:N]*10**(-32/20)/np.sqrt((mus[:N]**2).mean()); print('loop',round(jump/SR,2))
else:
    for j,(a,im,k) in enumerate(SC):
        b=SC[j+1][0] if j+1<len(SC) else DUR+.2; section(a+(0 if j else .1),b,MOOD.get(im,'mid') ,k)
    sm=int(.035*SR); dl=np.zeros_like(mus)
    for d,g in((.031,.22),(.047,.18),(.083,.13),(.127,.09)): n=int(d*SR); dl[n:]+=mus[:-n,::-1]*g
    mus=mus+dl; mus*=10**(-29/20)/np.sqrt((mus**2).mean())
def whoosh(d=1.4,lo=250,hi=2600): s=noise(d,lo,hi); t=np.linspace(0,1,len(s)); return s*np.sin(np.pi*t**.7)**2
def thunder(d=3.): s=noise(d,25,170); t=np.arange(len(s))/SR; return s*np.exp(-t*1.5)+.5*noise(d,300,5000)*np.exp(-t*14)
def croak(f=95,d=.32): t=np.arange(int(d*SR))/SR; p=np.maximum(0,np.sin(2*np.pi*f*.5*t))**4; return p*np.sin(2*np.pi*(f*7)*t+2*np.sin(2*np.pi*f*t))*np.sin(np.pi*t/d)**.7
def buzz(d): t=np.arange(int(d*SR))/SR; f=205+22*np.sin(2*np.pi*1.3*t)+9*np.sin(2*np.pi*4.1*t); ph=2*np.pi*np.cumsum(f)/SR; return sum(np.sin(q*ph)/q for q in range(1,9))*.4*ar(len(t),.4,.6)*(.7+.3*np.sin(2*np.pi*.7*t))
def rocket(d=3.4): t=np.linspace(0,1,int(d*SR)); return (noise(d,200,3200)*np.minimum(1,t*9)*(1-t)**1.3)
def rain(d): return noise(d,900,7000)*ar(int(d*SR),.6,.8)
import launch as LA
for u in LA.T0: add(sfx,u-.05,rocket(),.8,.2); add(sfx,u-.05,drum(48,1.2),.7)
for a,im,k in SC:
    b=min([x[0] for x in SC if x[0]>a]+[DUR])
    if im=='s18':
        add(sfx,a,rain(b-a),.10)
        for u in np.arange(a+.3,b-.3,.47): add(sfx,u+rng.uniform(-.1,.1),croak(rng.choice([78,96,118,140]),rng.uniform(.2,.36)),.20*rng.uniform(.5,1),rng.uniform(-.7,.7))
    if im=='s13':
        for u in np.arange(AT['v27'],b,.21): add(sfx,u,croak(rng.choice([78,96,118,150])),.28*rng.uniform(.5,1),rng.uniform(0,.7))
    if im=='s15': add(sfx,a,buzz(b-a),.13)
    if im=='s10': add(sfx,a,buzz(b-a),.035)
    if im=='s14': [add(sfx,a+.3+q,whoosh(.8),.22) for q in np.arange(0,b-a-1,1.05)]
    if im=='s07': add(sfx,a,thunder(),.55); add(sfx,AT['e0']-.2,thunder(),.7)
    if im=='s12': [add(sfx,u,SLAP,.12,-.5) for u in np.arange(a,AT['e1'],.13)]
add(sfx,EN['v4']+.25,drum(48,2.2),.8); add(sfx,EN['v4']+.2,whoosh(1.2),.14); add(sfx,AT['v14']+1.6,whoosh(1.8,900,6000),.12)
w=int(.25*SR); lev=np.sqrt(np.convolve(voice**2,np.ones(w)/w,'same')); g=np.clip(lev/.03,0,1); g=np.convolve(g,np.ones(int(.7*SR))/int(.7*SR),'same'); duck=1-.66*np.clip(g*1.5,0,1)
fade=np.ones(N); f=int(.6*SR); q=int((DUR+.2)*SR); fade[q-f:q]=np.linspace(1,0,f); fade[q:]=0; ov=np.zeros((N,2))
o=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{HERE}/../garuda/audio/mix.wav','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2)[-int(OUT*SR):].astype(float); ov[int(DUR*SR):int(DUR*SR)+len(o)]=o[:N-int(DUR*SR)]   # sign-off sound of the Garuda clip
mix=voice[:,None]*1.1+(mus+0)*(duck*fade)[:,None]+sfx*(.20+.32*duck*fade)[:,None]*fade[:,None]+ov*.8
mix=np.tanh(mix*.95); mix*=.93/np.abs(mix).max()
with wave.open(f'{HERE}/audio/mix.wav','wb') as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix*32767).astype('<i2').tobytes())
r=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
for s in('v6','b1','g0','f1','v34'): q=slice(int(AT[s]*SR),int(EN[s]*SR)); print(s,'voice',round(r(voice[q]*1.1),1),'music',round(r((mus*duck[:,None])[q]),1),'sfx',round(r((sfx*(.2+.32*duck)[:,None])[q]),1))
print('dur',N/SR)

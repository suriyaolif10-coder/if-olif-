"""Narration + a light original tune (plucks, bells, soft drums; synthesised here) + effects -> audio/mix.wav"""
import numpy as np,subprocess,wave
from timeline import *
SR=44100; N=int(DUR*SR); rng=np.random.default_rng(4); load=lambda g:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/d_{g}.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
D={g:load(g) for g in 'abcde'}; v=np.zeros(N)
for i,(a,b) in CUT.items():
    x=D[i[0]][int(a*SR):int(b*SR)].copy(); f=np.fft.rfftfreq(len(x),1/SR); x=np.fft.irfft(np.fft.rfft(x)*(f>85)*(1+.3*np.exp(-((np.log2(np.maximum(f,1)/3800))/.9)**2)),len(x)); n=int(.02*SR); x[:n]*=np.linspace(0,1,n); x[-n*2:]*=np.linspace(1,0,n*2)
    x*=10**(-17/20)/np.sqrt(np.mean(x[np.abs(x)>.012]**2)); x=np.tanh(x*1.05)/1.05; k=int(AT[i]*SR); v[k:k+len(x)]+=x
mu=np.zeros((N,2)); fx=np.zeros((N,2)); hz=lambda m:440*2**((m-69)/12)
def add(b,t,s,g=1,p=0.):
    a=int(t*SR)
    if 0<=a<N: s=s[:N-a]; b[a:a+len(s),0]+=s*g*min(1,1-p); b[a:a+len(s),1]+=s*g*min(1,1+p)
def pluck(m,d=1.3): t=np.arange(int(d*SR))/SR; return sum(np.sin(2*np.pi*hz(m)*q*t*(1+.0002*q*q))*np.exp(-t*(2.6+1.5*q))/q**1.25 for q in range(1,8))*np.minimum(1,t/.003)*np.minimum(1,(d-t)/.05)
def bell(m,d=1.6): t=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*hz(m)*t+.8*np.sin(2*np.pi*hz(m)*3.01*t)*np.exp(-t*7)))*np.exp(-t*3.2)*np.minimum(1,t/.002)*np.minimum(1,(d-t)/.1)
def pad(m,d): t=np.arange(int(d*SR))/SR; e=np.minimum(1,t/.4)*np.minimum(1,(d-t)/.5); return (np.sin(2*np.pi*hz(m)*t)+.4*np.sin(2*np.pi*hz(m)*2.003*t)+.15*np.sin(2*np.pi*hz(m)*3*t))*e
def noise(d,lo,hi): n=int(d*SR); f=np.fft.rfftfreq(n,1/SR); s=np.fft.irfft(np.fft.rfft(rng.standard_normal(n))*(f>lo)*np.exp(-(f/hi)**2),n); return s/np.abs(s).max()
def kick(): t=np.arange(int(.25*SR))/SR; return np.sin(2*np.pi*(52*t+3*(1-np.exp(-t*30))))*np.exp(-t*15)
SH=noise(.07,5000,14000)*np.exp(-np.linspace(0,7,int(.07*SR))); CL=noise(.14,900,5000)*np.exp(-np.linspace(0,8,int(.14*SR)))
CH=[(48,60,64,67,72),(43,59,62,67,71),(45,60,64,69,72),(41,60,65,69,72)]; MEL=[[79,None,76,79,84,None,81,79],[74,None,76,79,None,76,74,None],[76,None,72,76,81,None,79,76],[77,None,76,74,72,None,None,None]]
q=60/104/2; bar=8*q; t=0; j=0
while t<DUR-.5:
    c=CH[j%4]; full=AT['a4']-1<t<EN['e2']+1
    for n in c[1:4]: add(mu,t,pad(n,bar+.4),.12)
    for k in range(8):
        add(mu,t+k*q,pluck(c[[1,3,2,4,3,2,4,3][k]]),.5 if k%2==0 else .34,(-.35,.35)[k%2])
        if k in(0,4): add(mu,t+k*q,pluck(c[0]-0,1.4),.75)
        if full:
            add(mu,t+k*q,SH,.10,.3)
            if k in(0,3,4): add(mu,t+k*q,kick(),.55)
            if k in(2,6): add(mu,t+k*q,CL,.16,-.1)
        m=MEL[j%4][k]
        if m and (j//4)%2==0: add(mu,t+k*q,bell(m),.17,.2)
    t+=bar; j+=1
for d,g in((.047,.22),(.083,.16),(.131,.1)): n=int(d*SR); mu[n:]+=mu[:-n,::-1]*g
mu*=10**(-24/20)/np.sqrt((mu**2).mean())
wh=lambda:noise(.5,400,5000)*np.sin(np.pi*np.linspace(0,1,int(.5*SR)))**2
def ding(t): [add(fx,t+i*.07,bell(m,1.2),.3) for i,m in enumerate((84,88,91))]
for s in('b1','c1','d1'): add(fx,AT[s]-.45,wh(),.3); ding(AT[s]+.05)
from shotlist import FLASH,POP
for t in FLASH: add(fx,t,CL,.55); add(fx,t+.07,SH,.6)
for t in POP: add(fx,t,pluck(88,.3),.35)
w=int(.2*SR); g=np.clip(np.sqrt(np.convolve(v**2,np.ones(w)/w,'same'))/.03,0,1); w=int(.6*SR); g=np.convolve(g,np.ones(w)/w,'same'); du=(1-.80*np.clip(g*1.4,0,1))[:,None]
f=np.ones(N); n=int(1.8*SR); f[-n:]=np.linspace(1,0,n); n=int(.5*SR); f[:n]=np.linspace(0,1,n); mix=v[:,None]*1.05+mu*du*f[:,None]+fx*.5*f[:,None]; mix=np.tanh(mix); mix*=.92/np.abs(mix).max()
with wave.open('audio/mix.wav','wb') as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix*32767).astype('<i2').tobytes())
r=lambda x:round(20*np.log10(np.sqrt(np.mean(x**2))+1e-9),1)
for i in('a2','b2','d2','e2'): s=slice(int(AT[i]*SR),int(EN[i]*SR)); print(i,'voice',r(v[s]*1.05),'music',r((mu*du)[s]))

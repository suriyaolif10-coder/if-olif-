"""Narration with section gaps + synthesized score (drone, khaen-like reeds, phin plucks, drum) + SFX -> audio/mix.wav"""
import numpy as np, subprocess, wave
from timeline import *
SR = 44100; N = int(DUR * SR); rng = np.random.default_rng(3)
def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout, np.float32).copy()
v = load(NAR); voice = np.zeros(N)
cuts = [0.0] + [cut(k) for k in sorted(GAPS)] + [len(v)/SR]; firsts = [0] + sorted(GAPS)
for j in range(len(cuts)-1):
    seg = v[int(cuts[j]*SR):int(cuts[j+1]*SR)].copy(); f = 300
    seg[:f] *= np.linspace(0,1,f); seg[-f:] *= np.linspace(1,0,f)
    a = int((cuts[j] + shift(firsts[j]))*SR); voice[a:a+len(seg)] += seg
voice *= 10**(-17/20) / np.sqrt(np.mean(voice[np.abs(voice) > .01]**2)); voice = np.tanh(voice*1.1)/1.1
mus = np.zeros((N,2)); sfx = np.zeros((N,2))
def add(buf, t, s, g=1, pan=0.):
    a = int(t*SR); s = s[:max(0, N-a)]
    if len(s): buf[a:a+len(s),0] += s*g*min(1,1-pan); buf[a:a+len(s),1] += s*g*min(1,1+pan)
hz = lambda m: 440*2**((m-69)/12)
def env(n, a, r):
    e = np.ones(n); a = int(a*SR); r = int(r*SR); e[:a] = np.linspace(0,1,a); e[-r:] *= np.linspace(1,0,r)**1.5; return e
def reed(m, d):                       # khaen-like free reed: two detuned pipes, odd+even partials
    t = np.arange(int(d*SR))/SR; s = 0
    for det in (.9985, 1.0015):
        for k, g in enumerate((1,.7,.55,.3,.2,.1),1): s = s + g*np.sin(2*np.pi*hz(m)*det*k*t + k)
    return s/6 * env(len(t), .06, min(.3,d*.5)) * (1+.12*np.sin(2*np.pi*5*t))
def pluck(m, d=1.4):                  # phin
    t = np.arange(int(d*SR))/SR
    return sum(np.sin(2*np.pi*hz(m)*k*t*(1+.0004*k*k))*np.exp(-t*(2.6+1.7*k))/k for k in range(1,8))*.5
def drum(f, d, g=1): 
    t = np.arange(int(d*SR))/SR; return g*np.sin(2*np.pi*(f*t + f*.09*(1-np.exp(-t*18))*1.2))*np.exp(-t*5/d)
def noise(d, lo, hi):
    n = int(d*SR); F = np.fft.rfft(rng.standard_normal(n)); fr = np.fft.rfftfreq(n,1/SR)
    F *= (fr>lo)*np.exp(-(fr/hi)**2); s = np.fft.irfft(F,n); return s/np.abs(s).max()
T = lambda i: START[i]
A = [45,57,60,62,64,67,69,72,74,76]    # A minor pentatonic
# mood per section: (t0, t1, bpm, drum level, melody level)
SEC = [(0,T(6)-.4,84,.8,.5),(T(6)-.4,T(13),66,.0,.55),(T(13),T(15),96,.8,.5),(T(15),T(20),66,.25,.5),(T(20),T(23),72,.4,.45),
       (T(23),T(28),120,1.,.4),(T(28),T(29),60,.0,.4),(T(29),T(32),126,1.1,.35),(T(32),T(37),66,.1,.7),(T(37),DUR,72,.45,.8)]
MEL = [[4,5,6,5,4,3,2,3],[6,7,6,5,4,3,4,1],[2,3,4,5,6,5,4,3],[8,7,6,5,6,4,3,1]]
for n,(a,b,bpm,dl,ml) in enumerate(SEC):
    L = b-a+.6; t = np.arange(int(L*SR))/SR; e = env(len(t),.8,.8)
    for m,g in ((33,.5),(45,.35),(52,.22)): add(mus,a,np.sin(2*np.pi*hz(m)*t+.6*np.sin(2*np.pi*hz(m)*t))*e*(1+.2*np.sin(2*np.pi*.13*t)),g*.2)
    q = 60/bpm; k = 0; x = a
    while x < b-.2:
        bar = MEL[(k//8+n)%4]; m = A[bar[k%8]]
        if ml and k%2==0: add(mus,x,reed(m,q*1.9),.075*ml,-.25)
        if ml: add(mus,x,pluck(m+(12 if k%4==3 else 0)),.11*ml,.35)
        if ml and k%4==2: add(mus,x+q/2,pluck(A[bar[(k+1)%8]]),.07*ml,.35)
        if dl:
            if k%4==0: add(mus,x,drum(58,.7),.42*dl)
            if k%4 in (2,3): add(mus,x,drum(110,.3),.2*dl)
            if bpm>90: add(mus,x+q/2,drum(150,.18),.14*dl,.2)
        x += q; k += 1
def thunder(d=3.2):
    s = noise(d,25,170); t = np.arange(len(s))/SR; c = noise(d,300,5000)*np.exp(-t*14); return (s*np.exp(-t*1.5)*(1+.5*np.sin(2*np.pi*3.1*t))+.6*c)
def whoosh(d=1.4): 
    s = noise(d,250,2600); t = np.linspace(0,1,len(s)); return s*np.sin(np.pi*t**.7)**2
add(sfx,.05,thunder(),.6); add(sfx,T(1)-.3,thunder(),.35,.4)
add(sfx,T(3)-.6,whoosh(1.8),.12); add(sfx,T(6)-3.3,drum(48,2.2),.7); add(sfx,T(6)-3.3,whoosh(1.2),.12)
for d in (0,.13,.21,.4): add(sfx,T(13)-.15+d,noise(.07,900,6000)*np.exp(-np.linspace(0,6,int(.07*SR))),.35)
add(sfx,T(13)+.3,drum(50,2),.6); add(sfx,T(13)+.2,whoosh(1.6),.16)
add(sfx,T(23)+.9,whoosh(2.2),.25); add(sfx,T(27)+.9,thunder(3.5),.95); add(sfx,T(29)-.1,drum(45,2.5),.8); add(sfx,T(30)-.1,thunder(3),.5)
add(sfx,T(31),drum(45,2),.6)
for i,m in enumerate((69,72,76,81,84)): add(sfx,T(34)+.3+i*.16,pluck(m,2.4),.13)
E1 = END[39]+.3; add(sfx,E1,drum(46,3),.8)
for i,m in enumerate((57,64,69,72,76,81)): add(sfx,E1+i*.05,pluck(m,3.5),.16)
# simple hall on music+sfx
def hall(x):
    y = x.copy()
    for d,g in ((.031,.35),(.047,.3),(.083,.24),(.131,.18),(.21,.12)): k=int(d*SR); y[k:] += x[:-k,::-1]*g
    return y
mus = hall(mus); 
w = int(.12*SR); lev = np.sqrt(np.convolve(voice**2, np.ones(w)/w, 'same')); duck = 1-.62*np.clip(lev/.06,0,1)
duck = np.convolve(duck, np.ones(int(.35*SR))/int(.35*SR), 'same')
fade = np.ones(N); f=int(2.2*SR); fade[-f:] = np.linspace(1,0,f)
mix = voice[:,None]*.95 + (mus*1.15*duck[:,None] + sfx*(.5+.5*duck[:,None]))*fade[:,None]
mix = np.tanh(mix*.95); mix *= .93/np.abs(mix).max()
with wave.open(f'{HERE}/audio/mix.wav','wb') as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix*32767).astype('<i2').tobytes())
r = lambda x: 20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
s = slice(int(T(7)*SR), int(T(10)*SR)); print('voice', round(r(voice[s]),1), 'bed', round(r((mus*1.15*duck[:,None])[s]),1), 'dur', N/SR)

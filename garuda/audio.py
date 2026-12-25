"""Isan narration + the user's instrumental (audio/music.mp3, looped) + storm SFX -> audio/mix.wav (includes the 4.5 s sign-off)"""
import numpy as np, subprocess, wave
from timeline import *
SR = 44100; OUT = 4.5; N = int((DUR + OUT) * SR); rng = np.random.default_rng(3)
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
E1 = END[39]+.3; add(sfx,E1,drum(46,3),.8)
def stereo(p):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
m = stereo(f'{HERE}/audio/music.mp3')
# loop on the beat: find where the last bars best match the opening bars (onset envelope correlation)
h = 441; mono = np.abs(m.mean(1)); en = np.sqrt((mono[:len(mono)//h*h].reshape(-1,h)**2).mean(1)); on = np.maximum(0, np.diff(en, prepend=en[0]))
L = 800; head = on[100:100+L]-on[100:100+L].mean(); best = max(range(len(on)-2200, len(on)-L-250), key=lambda k: np.dot(on[k:k+L]-on[k:k+L].mean(), head)/(on[k:k+L].std()+1e-9))
jump = (best-100)*h; X = int(.5*SR)                       # music time `jump` continues as time 0
if jump+X < len(m):
    r = np.linspace(0,1,X)[:,None]; loop = m[:jump].copy(); wrap = m[jump:jump+X]*np.sqrt(1-r)+m[:X]*np.sqrt(r)
    mus = np.concatenate([loop, wrap, m[X:]])
while len(mus) < N: mus = np.concatenate([mus, m])
mus = mus[:N]; print('loop at', round(jump/SR,2))
mus *= 10**(-26/20)/np.sqrt((mus**2).mean())
w = int(.25*SR); lev = np.sqrt(np.convolve(voice**2, np.ones(w)/w, 'same')); g = np.clip(lev/.03,0,1)
g = np.convolve(g, np.ones(int(.8*SR))/int(.8*SR), 'same'); duck = 1-.70*np.clip(g*1.6,0,1)     # under speech about -10 dB more
env_ = np.ones(N); f=int(2.5*SR); env_[-f:] = np.linspace(1,0,f)**1.3; env_[:SR//2] = np.linspace(.2,1,SR//2)
# even out and lift the voice (gentle compression, +presence)
F = np.fft.rfft(voice); fr = np.fft.rfftfreq(N,1/SR); voice = np.fft.irfft(F*(fr>75)*(1+.45*np.exp(-((np.log2(np.maximum(fr,1)/3200))/.9)**2)), N)
w2 = int(.06*SR); lv = np.sqrt(np.convolve(voice**2, np.ones(w2)/w2, 'same'))+1e-6; cg = np.minimum(1,(.09/lv))**.45; voice = voice*np.convolve(cg, np.ones(w2)/w2, 'same')*1.45
mix = voice[:,None]*1.05 + mus*(duck*env_)[:,None]*1.0 + sfx*(.22+.38*duck[:,None])
mix = np.tanh(mix*.95); mix *= .93/np.abs(mix).max()
with wave.open(f'{HERE}/audio/mix.wav','wb') as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix*32767).astype('<i2').tobytes())
r = lambda x: 20*np.log10(np.sqrt(np.mean(x**2))+1e-9); q = slice(int(T(7)*SR), int(T(11)*SR))
print('voice', round(r(voice[q]),1), 'music under voice', round(r((mus*duck[:,None])[q]),1), 'dur', N/SR)

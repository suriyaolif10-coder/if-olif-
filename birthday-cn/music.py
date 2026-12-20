import numpy as np, soundfile as sf, sys
from scipy.signal import fftconvolve, butter, sosfilt
SR=48000; DUR=21.6
L=np.zeros(int(SR*DUR)); R=np.zeros_like(L)
rng=np.random.default_rng(7)
def hz(m): return 440*2**((m-69)/12)
def add(sig,t,pan=0.0,g=1.0):
    i=int(t*SR); n=min(len(sig),len(L)-i)
    if n<=0: return
    a=np.sqrt((1-pan)/2); b=np.sqrt((1+pan)/2)
    L[i:i+n]+=sig[:n]*g*a; R[i:i+n]+=sig[:n]*g*b
def piano(m,dur,vel=.5):
    f=hz(m); n=int((dur+1.2)*SR); t=np.arange(n)/SR; s=np.zeros(n); B=0.00035
    for k in range(1,11):
        fk=f*k*np.sqrt(1+B*k*k)
        if fk>16000: break
        dec=np.exp(-t*(0.9+0.55*k)*(1+ (m-60)/60))
        s+=np.sin(2*np.pi*fk*t+rng.random()*6)*dec/(k**1.3)*(1+0.6*vel*(k>2))
    rel=np.ones(n); r0=int(dur*SR); rel[r0:]=np.exp(-np.arange(n-r0)/SR/0.18)
    att=np.minimum(1,t/0.004)
    click=rng.standard_normal(n)*np.exp(-t/0.004)*0.03
    return (s*rel*att+click)*vel*0.32
def celesta(m,dur=1.5,vel=.3):
    f=hz(m); n=int((dur+.5)*SR); t=np.arange(n)/SR
    s=np.sin(2*np.pi*f*t)*np.exp(-t/0.9)+0.35*np.sin(2*np.pi*f*4.0*t)*np.exp(-t/0.12)+0.15*np.sin(2*np.pi*f*2*t)*np.exp(-t/0.4)
    return s*np.minimum(1,t/0.002)*vel*0.25
def pad(ms,dur,vel=.2):
    n=int((dur+0.8)*SR); t=np.arange(n)/SR; s=np.zeros(n)
    for m in ms:
        for d in (-0.07,0.0,0.06):
            f=hz(m+d); ph=rng.random()*6
            for k in range(1,7): s+=np.sin(2*np.pi*f*k*t+ph*k)/(k**1.6)
    env=np.minimum(1,t/0.35)*np.where(t<dur,1,np.exp(-(t-dur)/0.35))
    sos=butter(2,2200,'lp',fs=SR,output='sos')
    return sosfilt(sos,s*env)*vel*0.05/len(ms)**.5
def shaker(vel=.15):
    n=int(0.09*SR); t=np.arange(n)/SR
    s=rng.standard_normal(n)*(np.minimum(1,t/0.012))*np.exp(-t/0.03)
    sos=butter(2,[5000,11000],'bp',fs=SR,output='sos'); return sosfilt(sos,s)*vel
def chord_notes(tonic,kind):
    # tonic = midi of 'do' (middle register); return root, triad tones
    q={'I':(0,[0,4,7]),'IV':(5,[5,9,12]),'V7':(7,[7,11,14,17]),'V':(7,[7,11,14])}[kind]
    return q
# ---------------- form ----------------
def bars_from(downs):
    return downs
intro=[(0.40,'I',66.1),(2.03,'IV',66.1),(3.66,'I',66.1),(5.29,'V7',66.1)]
song=[(6.67,'I',66.1),(8.30,'V7',66.1),(9.83,'V7',66.1),(11.36,'I',66.1),
      (12.88,'I',65.8),(13.89,'IV',65.6),(16.21,'I',65.1),(17.15,'V7',65.1),(17.60,'I',65.1)]
def play_bar(t0,t1,kind,dob,style='waltz',vel=.5):
    do=dob-12  # 'do' an octave below sung do'
    root,tones=chord_notes(do,kind)
    dur=t1-t0; beat=dur/3
    bass=do-12+root
    while bass>do-12+4: bass-=12
    if bass<do-19: bass+=12
    if style=='waltz':
        add(piano(bass,beat*1.1,vel*1.1),t0,-0.25)
        add(piano(bass-12,beat*1.1,vel*0.5),t0,-0.25)
        ch=[do+x for x in tones]
        for b in (1,2):
            for i,m in enumerate(ch): add(piano(m,beat*0.8,vel*0.55),t0+b*beat+i*0.006,0.2)
        for b in (1,2): add(shaker(0.05),t0+b*beat,0.4)
        add(shaker(0.03),t0,0.4)
    add(pad([do+x for x in tones]+[bass+12],dur,0.9),t0,0)
# intro: soft celesta arpeggios + pad, V7 fermata till song
for i,(t,k,dob) in enumerate(intro):
    t1= intro[i+1][0] if i+1<len(intro) else 6.67
    do=dob-12; root,tones=chord_notes(do,k)
    add(pad([do+x for x in tones],t1-t,0.7),t,0)
    seq=[do+12+x for x in tones[:3]]+[do+24+tones[0]]
    if k=='V7': seq=[do+12+x for x in tones]
    step=0.27
    nn= 6 if k!='V7' else 4
    for j in range(nn):
        m=seq[j%len(seq)] if j<len(seq) else seq[len(seq)-1-(j-len(seq))%len(seq)]
        add(celesta(m,1.2,0.28 if k!='V7' else 0.32),t+j*step,0.35*(1 if j%2 else -1))
    if k=='V7':
        add(piano(do-12+7-12,1.2,0.35),t,-0.2)
# "เริ่มค่ะ" sparkle (rising gliss) ~5.85
do=66.1
for j,x in enumerate([0,4,7,12,16,19,24]):
    add(celesta(do+12+x-12,0.8,0.18),5.80+j*0.045,(j/3)-1)
# song bars
for i,(t,k,dob) in enumerate(song):
    t1= song[i+1][0] if i+1<len(song) else t+1.6
    if i==len(song)-1:
        # final: rolled big I chord + celesta gliss, long ring
        dd=dob-12
        for j,m in enumerate([dd-24,dd-12,dd,dd+4,dd+7,dd+12,dd+16]):
            add(piano(m,3.2,0.55),t+j*0.035,-0.3+j*0.1)
        add(pad([dd,dd+4,dd+7,dd+12],3.0,1.0),t,0)
        for j,x in enumerate([0,4,7,12,16,19,24,28,31]):
            add(celesta(dd+12+x,1.6,0.22),18.35+j*0.07,(j%3-1)*0.5)
        add(celesta(dd+36,2.5,0.25),19.0,0)
        continue
    if k=='V7' and i==7:  # half-bar V7 (beat 3 of bar7)
        do2=dob-12; root,tones=chord_notes(do2,k)
        for i2,m in enumerate([do2+x for x in tones]): add(piano(m,0.4,0.3),t+i2*0.006,0.2)
        add(piano(do2-12+7-12,0.45,0.5),t,-0.25)
        add(pad([do2+x for x in tones],t1-t,0.9),t,0)
        continue
    if i==6:  # bar7 first two beats only (I) until V7 at 17.15
        do2=dob-12; beat=(17.60-t)/3
        add(piano(do2-12,beat,0.55),t,-0.25); add(piano(do2-24,beat,0.28),t,-0.25)
        for i2,m in enumerate([do2,do2+4,do2+7]): add(piano(m,beat*0.8,0.3),t+beat+i2*0.006,0.2)
        add(pad([do2,do2+4,do2+7],17.15-t,0.9),t,0)
        continue
    play_bar(t,t1,k,dob)
# reverb
n=int(1.8*SR); tt=np.arange(n)/SR
def ir():
    s=rng.standard_normal(n)*np.exp(-tt/0.42); s[:int(0.012*SR)]=0
    return sosfilt(butter(1,5000,'lp',fs=SR,output='sos'),s)
wl=fftconvolve(L,ir())[:len(L)]; wr=fftconvolve(R,ir())[:len(R)]
k=0.10/ (np.sqrt(np.mean(wl**2))/np.sqrt(np.mean(L**2)+1e-12)+1e-9)
L2=L+wl*k*1.0; R2=R+wr*k*1.0
out=np.vstack([L2,R2]).T
out/=np.max(np.abs(out))*1.12
sf.write(sys.argv[1],out,SR)
print('ok',out.shape)

import numpy as np, wave, os
SR=44100; DUR=66.0; N=int(SR*DUR); t=np.arange(N)/SR
rng=np.random.default_rng(77)
def add(b,s,at,g=1.0):
    i=int(at*SR)
    if i<0:
        s=s[-i:]; i=0
    if i>=len(b) or len(s)==0: return
    n=min(len(s),len(b)-i); b[i:i+n]+=s[:n]*g
def env(n,a,d,c=2.5):
    e=np.zeros(n); a=max(1,min(int(a*SR),n)); e[:a]=np.linspace(0,1,a)**0.6
    r=n-a
    if r>0:
        dd=min(max(1,int(d*SR)),r); e[a:a+dd]=np.linspace(1,0,dd)**c
    return e
def tone(f,d,kind='sine'):
    n=int(d*SR); tt=np.arange(n)/SR; ph=2*np.pi*f*tt
    if kind=='saw': return 2*((ph/(2*np.pi))%1)-1
    if kind=='tri': return 2*np.abs(2*((ph/(2*np.pi))%1)-1)-1
    return np.sin(ph)
def lp(x,c):
    X=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(fr/c)**4),len(x))
def hp(x,c):
    X=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X*(fr/c)**2/(1+(fr/c)**2),len(x))
def click(d=0.03):
    n=int(d*SR); return hp(rng.standard_normal(n),2600)*np.exp(-np.arange(n)/SR*150)
def bell(f,d=1.6,g=1.0):
    n=int(d*SR); tt=np.arange(n)/SR
    return (np.sin(2*np.pi*f*tt)*np.exp(-tt*3.4)+0.34*np.sin(2*np.pi*f*2.01*tt)*np.exp(-tt*5.2)
            +0.16*np.sin(2*np.pi*f*3.03*tt)*np.exp(-tt*7.0))*g
def tick(f=2400,d=0.04):
    n=int(d*SR); tt=np.arange(n)/SR
    return (np.sin(2*np.pi*f*tt)*np.exp(-tt*90)+0.5*np.sin(2*np.pi*f*1.5*tt)*np.exp(-tt*140))
def riser(d=3.0):
    n=int(d*SR); tt=np.arange(n)/SR; nz=rng.standard_normal(n); out=np.zeros(n)
    for i in range(0,n,4096):
        seg=nz[i:i+4096]; cut=400+7000*(tt[i]/d)**2
        out[i:i+len(seg)]=hp(seg,cut)
    return out*(tt/d)**1.6

A1,E2,B2,F3,A3,C4,E4,A4,B4,E5 = 55,82.41,123.47,174.61,220,261.63,329.63,440,493.88,659.25
music=np.zeros(N); sfx=np.zeros(N)

# низкий дрон + медленное «дыхание»
drone=(tone(A1,DUR)*0.38+tone(E2,DUR)*0.20+tone(B2,DUR)*0.10)
drone=lp(drone,210)*(0.65+0.35*np.sin(2*np.pi*0.045*t))*np.clip(t/3,0,1)
music+=drone*0.42

# пульс 72 bpm (мягкие удары)
k=0.8; beat=60/72
while k<DUR-2:
    add(music, lp(tone(A1,0.28,'saw'),280)*env(int(0.28*SR),0.004,0.26,2.2), k, 0.16)
    add(sfx, click(0.015), k, 0.035)
    k+=beat

# тиканье данных: учащается к концу
kk=4.0
while kk<DUR-4:
    frac=(kk-4)/(DUR-8)
    step=0.42-0.30*frac
    add(sfx, tick(1800+1400*rng.random(),0.035), kk, 0.05+0.05*frac)
    kk+=step

# каждая цифра — своя нота (pitch ladder) на 6-секундных переходах
SCALE=[A3,C4,E4,A4,B4,E5,A4,C4,E4,A4,B4]
for i,f in enumerate(SCALE):
    at=6*i+0.6
    if at>=DUR-2: break
    add(sfx, click(0.02), at-0.35, 0.10)
    add(sfx, riser(0.9), at-0.9, 0.16)
    add(music, bell(f,1.9), at, 0.16)
    add(music, bell(f*1.5,1.3), at+0.09, 0.07)

# финал: титр «ДАННЫЕ СХОДЯТСЯ В ОДНО ЧИСЛО» / последняя цифра
add(sfx, riser(2.6), DUR-4.4, 0.32)
add(music, lp(tone(A1,6.0,'saw')+tone(E2,6.0,'saw')+tone(A3,6.0,'saw'),850)*env(int(6*SR),0.5,4.2,1.3), DUR-4.0, 0.22)
for i,f in enumerate([A4,E5,A4,E4]):
    add(music, bell(f,2.6), DUR-3.2+i*0.42, 0.11)
add(sfx, click(0.03), DUR-0.4, 0.05)

mix=music+sfx*0.95
def rms(x): return np.sqrt(np.mean(x**2))
g=10**(-14/20)/(rms(mix)+1e-9)
y=np.tanh(mix*g*1.10)/1.10
y*=10**(-14/20)/(rms(y)+1e-9)
pk=np.abs(y).max()
if pk>0.95: y*=0.95/pk
fade=np.ones(N); head=int(0.6*SR); tail=int(1.4*SR)
fade[:head]=np.linspace(0,1,head); fade[-tail:]=np.linspace(1,0,tail)
y*=fade
print('RMS %.1f dB, peak %.2f'%(20*np.log10(rms(y)), np.abs(y).max()))
st=np.stack([y, np.concatenate([np.zeros(int(0.004*SR)), y[:-int(0.004*SR)]])*0.96],axis=1)
os.makedirs('work/radial',exist_ok=True)
with wave.open('work/radial/audio.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(st,-1,1)*32767).astype(np.int16).tobytes())
print('work/radial/audio.wav')

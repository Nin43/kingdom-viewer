import numpy as np, wave, os
SR=44100; DUR=28.65; N=int(SR*DUR); t=np.arange(N)/SR
rng=np.random.default_rng(1234)
T_SH=25.35
def add(b,s,at,g=1.0):
    i=int(at*SR)
    if i<0: s=s[-i:]; i=0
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
def ping(f,d=1.1):
    n=int(d*SR); tt=np.arange(n)/SR
    return (np.sin(2*np.pi*f*tt)*np.exp(-tt*9)+0.5*np.sin(2*np.pi*f*2.7*tt)*np.exp(-tt*13)
            +0.25*np.sin(2*np.pi*f*4.1*tt)*np.exp(-tt*18))
def glasshit(f=2600,d=0.12):
    n=int(d*SR); tt=np.arange(n)/SR
    return hp(rng.standard_normal(n),f)*np.exp(-tt*55)+0.5*np.sin(2*np.pi*f*tt)*np.exp(-tt*40)
def boom(d=2.6,f=40):
    n=int(d*SR); tt=np.arange(n)/SR
    return np.sin(2*np.pi*f*tt*(1+0.5*np.exp(-tt*3)))*np.exp(-tt*1.7)
def riser(d=3.0):
    n=int(d*SR); tt=np.arange(n)/SR; nz=rng.standard_normal(n); out=np.zeros(n)
    for i in range(0,n,4096):
        seg=nz[i:i+4096]; cut=400+7000*(tt[i]/d)**2
        out[i:i+len(seg)]=hp(seg,cut)
    return out*(tt/d)**1.6

D2,A2,D3,A3,C4,D4,E4,A4 = 73.42,110,146.83,220,261.63,293.66,329.63,440
music=np.zeros(N); sfx=np.zeros(N)

# низкий дрожащий гул стекла
hum=lp(tone(D2,DUR,'saw')*0.6+tone(A2,DUR)*0.35,240)*(0.7+0.3*np.sin(2*np.pi*0.09*t))
music+=hum*0.26*np.clip(t/2.5,0,1)
# «дыхание» — синус 0.5 Гц
music+=np.sin(2*np.pi*0.5*t)*0.02*np.clip(t/3,0,1)

# звоночки: темп растёт как число осколков
k=0.9
while k<T_SH-0.4:
    p=max(0,min(1,(k-1.0)/(T_SH-1.5)))
    f=1400+2600*p+rng.random()*500
    add(sfx, glasshit(f,0.12), k, 0.030+0.055*p)
    if rng.random()<0.25:
        add(music, ping(f*1.6,0.8), k, 0.022+0.03*p)
    k+=max(0.012, 0.24*(1-p)**1.5)
# отдельные «туки» по стеклу
for i in range(60):
    add(sfx, glasshit(900+rng.random()*2200,0.08), 1.0+rng.random()*(T_SH-1.5), 0.02+rng.random()*0.03)

# нарастание к разлому
add(sfx, riser(4.5), T_SH-4.6, 0.30)
add(music, lp(tone(D3,4.6,'saw')+tone(A3,4.6,'saw')+tone(D4,4.6,'saw'),900)*env(int(4.6*SR),0.5,4.0,1.4), T_SH-4.6, 0.22)
# РАЗЛОМ
add(sfx, boom(3.2,38), T_SH, 0.9)
n=int(2.2*SR); tt=np.arange(n)/SR
crash=hp(rng.standard_normal(n),2200)*np.exp(-tt*2.2)+0.5*hp(rng.standard_normal(n),600)*np.exp(-tt*1.2)
add(sfx, crash, T_SH, 0.55)
for i in range(120):
    at=T_SH+rng.random()*2.6
    add(sfx, glasshit(1800+rng.random()*3800,0.10), at, 0.02+rng.random()*0.05)
# «звенящий» хвост и низкий финал
add(music, ping(A4*2,3.0), T_SH+0.15, 0.10)
add(music, lp(tone(D2,4.5,'saw')+tone(A2,4.5,'saw'),700)*env(int(4.5*SR),0.1,3.6,1.4), T_SH, 0.22)

mix=music+sfx*0.95
def rms(x): return np.sqrt(np.mean(x**2))
g=10**(-14/20)/(rms(mix)+1e-9)
y=np.tanh(mix*g*1.12)/1.12
y*=10**(-14/20)/(rms(y)+1e-9)
pk=np.abs(y).max()
if pk>0.95: y*=0.95/pk
fade=np.ones(N); head=int(0.5*SR); tail=int(1.1*SR)
fade[:head]=np.linspace(0,1,head); fade[-tail:]=np.linspace(1,0,tail)
y*=fade
print('RMS %.1f dB, peak %.2f'%(20*np.log10(rms(y)), np.abs(y).max()))
st=np.stack([y, np.concatenate([np.zeros(int(0.004*SR)), y[:-int(0.004*SR)]])*0.97],axis=1)
os.makedirs('work/crack',exist_ok=True)
with wave.open('work/crack/audio.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(st,-1,1)*32767).astype(np.int16).tobytes())
print('work/crack/audio.wav')

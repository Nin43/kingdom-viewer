import numpy as np, wave, os
SR=44100; DUR=49.0; N=int(SR*DUR); t=np.arange(N)/SR
rng=np.random.default_rng(9)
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
    n=int(d*SR); return hp(rng.standard_normal(n),3000)*np.exp(-np.arange(n)/SR*170)
def drip(f=1300,d=0.14):
    n=int(d*SR); tt=np.arange(n)/SR
    bend=f*(1+0.7*np.exp(-tt*45))
    return np.sin(2*np.pi*bend*tt*np.cumsum(np.ones(n))/n*0+2*np.pi*np.cumsum(bend)/SR)*np.exp(-tt*26)
def clack(f=340,d=0.10):
    n=int(d*SR); tt=np.arange(n)/SR
    body=np.sin(2*np.pi*f*tt)*np.exp(-tt*40)+0.5*np.sin(2*np.pi*f*2.4*tt)*np.exp(-tt*60)
    return body+0.4*hp(rng.standard_normal(n),2200)*np.exp(-tt*120)
def boom(d=2.2,f=42):
    n=int(d*SR); tt=np.arange(n)/SR
    return np.sin(2*np.pi*f*tt*(1+0.4*np.exp(-tt*3)))*np.exp(-tt*1.8)
def riser(d=3.0):
    n=int(d*SR); tt=np.arange(n)/SR; nz=rng.standard_normal(n); out=np.zeros(n)
    for i in range(0,n,4096):
        seg=nz[i:i+4096]; cut=400+6000*(tt[i]/d)**2
        out[i:i+len(seg)]=hp(seg,cut)
    return out*(tt/d)**1.5

D2,A2,E3,F3,A3,C4,D4,E4,A4 = 73.42,110,164.81,174.61,220,261.63,293.66,329.63,440
music=np.zeros(N); sfx=np.zeros(N)

# катящийся фон: низкий гул барабана + триоли
rumble=lp(tone(D2,DUR,'saw')*0.6+tone(A2,DUR)*0.3,180)*(0.7+0.3*np.sin(2*np.pi*0.08*t))
music+=rumble*0.30*np.clip(t/2,0,1)

# ритм: барабанная пульсация 90 bpm, ускоряется к финалу
k=1.2
while k<DUR-3:
    frac=k/DUR
    beat=60/(88+40*frac)
    add(sfx, clack(300+120*frac,0.09), k, 0.10+0.10*frac)
    add(music, lp(tone(D2,0.22,'saw'),260)*env(int(0.22*SR),0.004,0.20,2.0), k, 0.14)
    k+=beat

# падающие шары: по одному удару на спавн
rate_pts=[(0.6,6,0.10),(6,18,0.05),(18,32,0.035),(32,42,0.03)]
for a,b,r in rate_pts:
    at=a
    while at<b:
        f=760+rng.random()*900
        add(sfx, drip(f,0.13), at, 0.07+rng.random()*0.05)
        add(sfx, clack(220+rng.random()*160,0.07), at, 0.05)
        at+=r
# удары о стенки/лопасти
for i in range(420):
    at=1.0+rng.random()*(DUR-4)
    add(sfx, clack(180+rng.random()*420,0.06), at, 0.02+rng.random()*0.045)

# рост напряжения: райзеры на 20, 32, 40
add(sfx, riser(3.2), 17.0, 0.18)
add(sfx, riser(3.0), 29.0, 0.24)
add(sfx, riser(3.4), 36.6, 0.30)

# 40 c — «заполнено 97%», сигнал тревоги
for i in range(6):
    add(music, tone(A4,0.16,'tri')*env(int(0.16*SR),0.004,0.14,2.0), 40.0+i*0.28, 0.11)
    add(music, tone(E4,0.16,'tri')*env(int(0.16*SR),0.004,0.14,2.0), 40.14+i*0.28, 0.10)

# 45.6 — переполнение: взрыв и сыпь
add(sfx, boom(3.0,46), 45.6, 0.85)
for i in range(90):
    at=45.6+rng.random()*3.0
    add(sfx, clack(200+rng.random()*700,0.07), at, 0.03+rng.random()*0.05)
add(sfx, riser(2.0), 45.4, 0.30)

# финальный аккорд
add(music, lp(tone(D2,5.0,'saw')+tone(A2,5.0,'saw')+tone(D4,5.0,'saw'),900)*env(int(5*SR),0.4,3.6,1.3), 44.6, 0.24)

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
os.makedirs('work/mill',exist_ok=True)
with wave.open('work/mill/audio.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(st,-1,1)*32767).astype(np.int16).tobytes())
print('work/mill/audio.wav')

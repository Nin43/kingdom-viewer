import numpy as np, wave, os
SR=44100; DUR=26.4; N=int(SR*DUR); t=np.arange(N)/SR
rng=np.random.default_rng(31)
T_FULL=22.0; T_OVER=23.6; T_RESET=25.1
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
def click(d=0.02,f=3200):
    n=int(d*SR); tt=np.arange(n)/SR
    return (np.sin(2*np.pi*f*tt)*np.exp(-tt*110)+0.6*hp(rng.standard_normal(n),4000)*np.exp(-tt*160))
def tick(d=0.05,f=1500):
    n=int(d*SR); tt=np.arange(n)/SR
    return np.sin(2*np.pi*f*tt)*np.exp(-tt*70)
def boom(d=2.4,f=44):
    n=int(d*SR); tt=np.arange(n)/SR
    return np.sin(2*np.pi*f*tt*(1+0.4*np.exp(-tt*3)))*np.exp(-tt*1.9)
def riser(d=2.5):
    n=int(d*SR); tt=np.arange(n)/SR; nz=rng.standard_normal(n); out=np.zeros(n)
    for i in range(0,n,4096):
        seg=nz[i:i+4096]; cut=400+6500*(tt[i]/d)**2
        out[i:i+len(seg)]=hp(seg,cut)
    return out*(tt/d)**1.6

A1,E2,A2,C3,E3,A3,E4,A4,B4 = 55,82.41,110,130.81,164.81,220,329.63,440,493.88
music=np.zeros(N); sfx=np.zeros(N)

# серво-гул: пила 62 Гц + гармоника, медленно ползёт вверх
servo=lp(tone(62,DUR,'saw')*0.5+tone(93,DUR,'saw')*0.25+tone(A1,DUR)*0.4,420)
music+=servo*0.26*np.clip(t/2,0,1)
# лёгкое «шорканье» сгребателя — раз в оборот
k=0.0
while k<DUR-1:
    add(sfx, lp(rng.standard_normal(int(0.22*SR)),900)*np.exp(-np.arange(int(0.22*SR))/SR*14), k, 0.05)
    k+=1/1.15   # период вращения
# тиканье счётчика: частота растёт вместе с наполнением
k=0.5; step=0.42
while k<T_FULL:
    p=max(0,min(1,(k-0.4)/(T_FULL-0.4)))
    add(sfx, click(0.02, 2400+1800*rng.random()), k, 0.030+0.045*p)
    k+=max(0.011, 0.42*(1-p)**1.6)
# нарастающий шум заполнения
k=1.0
while k<T_FULL-0.5:
    p=max(0,(k-1)/(T_FULL-1))
    add(sfx, hp(rng.standard_normal(int(0.05*SR)),1500+3500*p)*np.exp(-np.arange(int(0.05*SR))/SR*60), k, 0.02+0.06*p)
    k+=max(0.02,0.12*(1-p))
# подъём тона к 1999
add(sfx, riser(4.0), T_FULL-4.2, 0.30)
add(music, lp(tone(A2,5.0,'saw')+tone(E3,5.0,'saw'),800)*env(int(5*SR),0.4,3.6,1.3), T_FULL-4.6, 0.22)
# 1999 — «полный» сигнал
for i in range(3):
    add(music, tone(A4,0.18,'tri')*env(int(0.18*SR),0.004,0.16,2.0), T_FULL+i*0.3, 0.12)
    add(music, tone(E4,0.18,'tri')*env(int(0.18*SR),0.004,0.16,2.0), T_FULL+0.13+i*0.3, 0.11)
# 2000 — переполнение
add(sfx, boom(2.6,42), T_OVER, 0.85)
add(sfx, hp(rng.standard_normal(int(0.6*SR)),2600)*np.exp(-np.arange(int(0.6*SR))/SR*7), T_OVER, 0.16)
for i in range(26):
    add(sfx, click(0.02, 900+rng.random()*2600), T_OVER+rng.random()*0.8, 0.03+rng.random()*0.03)
add(music, lp(tone(A1,3.5,'saw')+tone(E2,3.5,'saw'),600)*env(int(3.5*SR),0.02,3.0,1.6), T_OVER, 0.22)
# 25.1 — сброс: короткий «вдох» и чистый тон
add(sfx, riser(0.9), T_RESET-0.9, 0.12)
add(music, tone(A3,1.4)*env(int(1.4*SR),0.01,1.2,1.8), T_RESET, 0.16)

mix=music+sfx*0.95
def rms(x): return np.sqrt(np.mean(x**2))
g=10**(-14/20)/(rms(mix)+1e-9)
y=np.tanh(mix*g*1.12)/1.12
y*=10**(-14/20)/(rms(y)+1e-9)
pk=np.abs(y).max()
if pk>0.95: y*=0.95/pk
fade=np.ones(N); head=int(0.4*SR); tail=int(1.0*SR)
fade[:head]=np.linspace(0,1,head); fade[-tail:]=np.linspace(1,0,tail)
y*=fade
print('RMS %.1f dB, peak %.2f'%(20*np.log10(rms(y)), np.abs(y).max()))
st=np.stack([y, np.concatenate([np.zeros(int(0.004*SR)), y[:-int(0.004*SR)]])*0.96],axis=1)
os.makedirs('work/sweep',exist_ok=True)
with wave.open('work/sweep/audio.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(st,-1,1)*32767).astype(np.int16).tobytes())
print('work/sweep/audio.wav')

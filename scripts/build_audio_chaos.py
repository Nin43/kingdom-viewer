import numpy as np, wave
SR=44100; DUR=47.0; N=int(SR*DUR); t=np.arange(N)/SR
rng=np.random.default_rng(21)
def add(b,s,at,g=1.0):
    i=int(at*SR)
    if i>=len(b): return
    n=min(len(s),len(b)-i); b[i:i+n]+=s[:n]*g
def env(n,a,d,c=2.5):
    e=np.zeros(n); a=max(1,min(int(a*SR),n)); e[:a]=np.linspace(0,1,a)**0.6
    r=n-a
    if r>0:
        dd=min(max(1,int(d*SR)),r); e[a:a+dd]=np.linspace(1,0,dd)**c
    return e
def tone(f,d,kind='sine',vib=0.0):
    n=int(d*SR); tt=np.arange(n)/SR; v=1+vib*np.sin(2*np.pi*4.5*tt)
    ph=2*np.pi*f*v*tt
    if kind=='saw': return 2*((ph/(2*np.pi))%1)-1
    if kind=='tri': return 2*np.abs(2*((ph/(2*np.pi))%1)-1)-1
    return np.sin(ph)
def lp(x,c):
    X=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(fr/c)**4),len(x))
def hp(x,c):
    X=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X*(fr/c)**2/(1+(fr/c)**2),len(x))
def click(d=0.03):
    n=int(d*SR); return hp(rng.standard_normal(n),3000)*np.exp(-np.arange(n)/SR*160)
def boom(d=2.0,f=38):
    n=int(d*SR); tt=np.arange(n)/SR
    return np.sin(2*np.pi*f*tt*(1+0.5*np.exp(-tt*3)))*np.exp(-tt*1.9)
def riser(d=4.0):
    n=int(d*SR); tt=np.arange(n)/SR; nz=rng.standard_normal(n)
    out=np.zeros(n); cut=300+8000*(tt/d)**2.2
    for i in range(0,n,4096):
        seg=nz[i:i+4096]; out[i:i+len(seg)]=hp(seg,cut[i])
    return out*(tt/d)**1.7

A1,E2,A2,C3,E3,F3,G3,A3,C4,E4,G4,A4 = 55,82.41,110,130.81,164.81,174.61,196,220,261.63,329.63,392,440
music=np.zeros(N); sfx=np.zeros(N)

# дрон
drone=(tone(A1,DUR)*0.36+tone(E2,DUR)*0.18+tone(C3,DUR)*0.10)
drone=lp(drone,240)*(0.7+0.3*np.sin(2*np.pi*0.06*t))*np.clip(t/2,0,1)
music+=drone*0.45

# метроном 60 bpm — «отсчёт»
for i in range(0,47):
    add(sfx, click(0.035), i*1.0, 0.16 if i%2==0 else 0.10)

# сердцебиение в первой половине
for at in [2.0,4.0,6.0,8.0]:
    add(music, np.sin(2*np.pi*52*np.arange(int(0.25*SR))/SR)*np.exp(-np.arange(int(0.25*SR))/SR*12), at, 0.35)

# пульс с 12 c
k=12.0; bpm=84.0; beat=60/bpm
while k<38:
    add(music, lp(tone(A1,0.3,'saw'),300)*env(int(0.3*SR),0.005,0.28,2.2), k, 0.22)
    add(music, click(0.02), k, 0.08)
    k+=beat

# расхождение: растущий шум и райзер
add(sfx, riser(5.5), 15.0, 0.32)
add(sfx, riser(3.6), 20.9, 0.42)
add(sfx, boom(2.6,40), 24.4, 0.85)      # «и вот уже хаос»
# хаос: сыпь тиков
for i in range(120):
    at=24.5+rng.random()*9.5
    add(sfx, click(0.02), at, 0.05+rng.random()*0.06)

# падение на 33.8 («так же непредсказуема и жизнь»)
add(sfx, boom(3.0,32), 33.8, 0.8)
pad=lp(tone(A2,6.0,'saw')+tone(E3,6.0,'saw')+tone(C4,6.0,'saw'),700)*env(int(6*SR),0.4,4.0,1.4)
add(music, pad, 33.8, 0.20)

# финальный титр 39.8
add(sfx, boom(2.8,36), 39.8, 0.75)
fin=(tone(A2,5.0)*0.5+tone(E3,5.0)*0.3+tone(A3,5.0)*0.2)*env(int(5*SR),0.3,4.0,1.3)
add(music, fin, 39.9, 0.30)
for i,f in enumerate([A4,C4,E3,A2]):
    n=int(1.2*SR); tt=np.arange(n)/SR
    bell=np.sin(2*np.pi*f*tt)*np.exp(-tt*4)+0.3*np.sin(2*np.pi*f*3*tt)*np.exp(-tt*7)
    add(music, bell, 40.2+i*0.45, 0.10)

mix=music+sfx*0.95
def rms(x): return np.sqrt(np.mean(x**2))
g=10**(-14/20)/(rms(mix)+1e-9)
y=np.tanh(mix*g*1.12)/1.12
y*=10**(-14/20)/(rms(y)+1e-9)
pk=np.abs(y).max()
if pk>0.96: y*=0.96/pk
# затухание в конце
fade=np.ones(N); tail=int(1.2*SR); fade[-tail:]=np.linspace(1,0,tail)
y*=fade
print('RMS %.1f dB, peak %.2f'%(20*np.log10(rms(y)), np.abs(y).max()))
st=np.stack([y, np.concatenate([np.zeros(int(0.003*SR)), y[:-int(0.003*SR)]])*0.97],axis=1)
pcm=(np.clip(st,-1,1)*32767).astype(np.int16)
import os; os.makedirs('work/chaos',exist_ok=True)
with wave.open('work/chaos/audio.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('work/chaos/audio.wav')

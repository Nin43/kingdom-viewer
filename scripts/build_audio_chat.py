import numpy as np, wave, os, json, sys
SR=44100
name=sys.argv[1] if len(sys.argv)>1 else 'a'
conv=json.load(open(f'work/chat/conv_{name}.json', encoding='utf-8'))
msgs=conv['messages']
DUR=msgs[-1]['t']+3.2
N=int(SR*DUR); t=np.arange(N)/SR
rng=np.random.default_rng(11 if name=='a' else 22)
def add(b,s,at,g=1.0):
    i=int(at*SR)
    if i<0: s=s[-i:]; i=0
    if i>=len(b) or len(s)==0: return
    n=min(len(s),len(b)-i); b[i:i+n]+=s[:n]*g
def lp(x,c):
    X=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(fr/c)**4),len(x))
def hp(x,c):
    X=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X*(fr/c)**2/(1+(fr/c)**2),len(x))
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

music=np.zeros(N); sfx=np.zeros(N)

# тихая комната: низкий гул
music += lp(rng.standard_normal(N),120)*0.05*np.clip(t/2,0,1)

# клавиатура: короткий «стук» перед каждым сообщением
def keyclick(f=2400,d=0.035):
    n=int(d*SR); tt=np.arange(n)/SR
    return hp(rng.standard_normal(n),f)*np.exp(-tt*180)+0.5*np.sin(2*np.pi*f*0.35*tt)*np.exp(-tt*90)
def pop(f=680,d=0.18):
    n=int(d*SR); tt=np.arange(n)/SR
    bend=f*(1+0.9*np.exp(-tt*60))
    return np.sin(2*np.pi*np.cumsum(bend)/SR)*np.exp(-tt*22)
def notify():
    a=np.sin(2*np.pi*1318*np.arange(int(0.16*SR))/SR)*np.exp(-np.arange(int(0.16*SR))/SR*18)
    b=np.sin(2*np.pi*1760*np.arange(int(0.22*SR))/SR)*np.exp(-np.arange(int(0.22*SR))/SR*14)
    out=np.zeros(int(0.4*SR)); out[:len(a)]+=a; 
    i=int(0.12*SR); out[i:i+len(b)]+=b[:len(out)-i]
    return out

prev=0.0
for m in msgs:
    tt=m['t']
    # набор текста 0.25-0.6 с до появления
    span=min(0.65, max(0.25, tt-prev-0.15))
    k=0.0
    while k<span:
        add(sfx, keyclick(2000+rng.random()*1400, 0.03), tt-span+k, 0.028+rng.random()*0.02)
        k+=0.075+rng.random()*0.05
    if m['from']=='in':
        add(sfx, pop(620+rng.random()*120,0.16), tt, 0.10)
    else:
        add(sfx, pop(880+rng.random()*160,0.12), tt, 0.055)
    prev=tt
# первое уведомление
add(sfx, notify(), msgs[0]['t']-0.05, 0.16)

# лёгкий лоу-фай бит
bpm=78; beat=60/bpm; k=0.0; i=0
while k<DUR-1.0:
    if i%2==0:
        n=int(0.28*SR); e=np.exp(-np.arange(n)/SR*11)
        add(music, np.sin(2*np.pi*54*np.arange(n)/SR)*e, k, 0.16)
    add(music, hp(rng.standard_normal(int(0.05*SR)),6000)*np.exp(-np.arange(int(0.05*SR))/SR*90), k+beat/2, 0.012)
    k+=beat; i+=1
# тихий аккорд-пэд
for f in [110, 164.81, 220]:
    music += lp(tone(f,DUR)*0.5, 400)*0.012*np.clip(t/4,0,1)

mix=music+sfx*0.95
def rms(x): return np.sqrt(np.mean(x**2))
g=10**(-14/20)/(rms(mix)+1e-9)
y=np.tanh(mix*g*1.1)/1.1
y*=10**(-14/20)/(rms(y)+1e-9)
pk=np.abs(y).max()
if pk>0.95: y*=0.95/pk
fade=np.ones(N); head=int(0.4*SR); tail=int(1.0*SR)
fade[:head]=np.linspace(0,1,head); fade[-tail:]=np.linspace(1,0,tail)
y*=fade
print(name,'RMS %.1f dB peak %.2f'%(20*np.log10(rms(y)), np.abs(y).max()))
st=np.stack([y, np.concatenate([np.zeros(int(0.004*SR)), y[:-int(0.004*SR)]])*0.96],axis=1)
os.makedirs('work/chat',exist_ok=True)
with wave.open(f'work/chat/audio_{name}.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(st,-1,1)*32767).astype(np.int16).tobytes())
print('work/chat/audio_%s.wav'%name)

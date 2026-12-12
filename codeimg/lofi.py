"""著作権フリー（自作）のローファイBGMを作る。使い方: python3 lofi.py 出力.wav 秒数 [種=1]"""
import sys, numpy as np, wave
SR=44100
out=sys.argv[1]; dur=float(sys.argv[2]); seed=int(sys.argv[3]) if len(sys.argv)>3 else 1
rng=np.random.default_rng(seed)
n=int(SR*dur); mix=np.zeros(n)
def note(f,t0,l,vel=0.25):
    i0=int(t0*SR); m=min(int(l*SR),n-i0)
    if m<=0: return
    t=np.arange(m)/SR
    env=np.exp(-t*2.2)*(1-np.exp(-t*300))
    w=sum(a*np.sin(2*np.pi*f*h*t+rng.random()) for h,a in [(1,1),(2,.35),(3,.12),(4,.05)])
    w*=1+0.003*np.sin(2*np.pi*5*t)   # ゆらぎ
    mix[i0:i0+m]+=vel*env*w
def midi(m): return 440*2**((m-69)/12)
progs=[[[60,64,67,71],[45]],[[57,60,64,67],[45]],[[53,57,60,64],[41]],[[55,59,62,65],[43]]]
progs=[[[60,64,67,71],[48]],[[57,60,64,67],[45]],[[53,57,60,64],[41]],[[55,59,62,65],[43]]]
bpm=78; beat=60/bpm; bar=beat*4
t=0; k=0
while t<dur:
    ch,bass=progs[k%4]
    for j,m in enumerate(ch): note(midi(m),t+j*0.025,bar,0.16)
    note(midi(bass[0]),t,bar,0.30)
    # 軽いメロディ
    for b in range(4):
        if rng.random()<0.55:
            m=ch[rng.integers(0,4)]+12; note(midi(m),t+b*beat+beat*0.5*rng.integers(0,2),beat*1.5,0.10)
    t+=bar; k+=1
# キック・ハイハット
def kick(t0):
    i0=int(t0*SR); m=min(int(0.25*SR),n-i0)
    if m<=0: return
    tt=np.arange(m)/SR; f=55+60*np.exp(-tt*30)
    mix[i0:i0+m]+=0.45*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*12)
def hat(t0,v):
    i0=int(t0*SR); m=min(int(0.05*SR),n-i0)
    if m<=0: return
    tt=np.arange(m)/SR; mix[i0:i0+m]+=v*rng.standard_normal(m)*np.exp(-tt*80)
b=0.0
while b<dur:
    kick(b); 
    if (round(b/beat))%4 in (1,3): kick(b+beat*0.5) if rng.random()<0.3 else None
    hat(b+beat*0.5,0.05); b+=beat
# レコードのノイズ
mix+=0.006*rng.standard_normal(n)
# こもらせる（ローパス）
a=0.18; y=np.zeros(n); acc=0.0
for i in range(n): acc+=a*(mix[i]-acc); y[i]=acc
fade=int(0.6*SR); y[:fade]*=np.linspace(0,1,fade); y[-fade:]*=np.linspace(1,0,fade)
y=y/np.max(np.abs(y))*0.5
pcm=(y*32767).astype(np.int16)
st=np.repeat(pcm[:,None],2,axis=1)
with wave.open(out,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())

import numpy as np, subprocess, os
from scipy.signal import fftconvolve, butter, sosfilt
SR=32000
rng=np.random.RandomState(7)
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def midi(n):
    p=N[n[0]]; i=1
    while n[i] in '#b': p+=1 if n[i]=='#' else -1; i+=1
    return p+12*(int(n[i:])+1)
def hz(m): return 440*2**((m-69)/12)
def T(d): return np.arange(int(d*SR))/SR
def env(n,a,d,s,r,hold):
    t=np.arange(n)/SR; e=np.minimum(1,t/max(a,1e-4)); e*=np.where(t>a,s+(1-s)*np.exp(-(t-a)/max(d,1e-4)),1); rel=t>hold; e[rel]*=np.exp(-(t[rel]-hold)/max(r,1e-4)); return e
def lp(x,f,o=2): return sosfilt(butter(o,min(f,SR*.45),fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def saw(f,t,ph=0,nh=14):
    y=0
    for k in range(1,nh+1):
        if f*k>SR*.42: break
        y=y+np.sin(2*np.pi*f*k*t+ph*k)/k
    return y*.6
def inst(name,m,d,v=1.0):
    f=hz(m)
    if name=='piano':
        t=T(min(d+1.2,4)); y=sum(np.sin(2*np.pi*f*k*np.sqrt(1+.0004*k*k)*t)*np.exp(-t*(1.1+.55*k)*(.6+f/700))/k**1.25 for k in range(1,9) if f*k<SR*.42); y+=.05*lp(rng.randn(len(t)),2500)*np.exp(-t*60); return y*env(len(t),.003,9,1,.18,d)*v*.55
    if name=='harp':
        t=T(min(d+1.6,3)); y=sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(1.7+1.1*k))/k**1.5 for k in range(1,7) if f*k<SR*.42); return y*env(len(t),.002,9,1,.5,d+.6)*v*.6
    if name=='lute':
        n=int(min(d+.9,2.4)*SR); p=max(2,int(SR/f)); b=lp(rng.uniform(-1,1,p),6000); y=np.zeros(n+p); y[:p]=b
        k=p
        while k<n+p:
            e=min(p,n+p-k); prev=y[k-p:k-p+e]; sh=np.concatenate([[y[k-p-1] if k-p>0 else 0],prev[:-1]]); y[k:k+e]=.4975*(prev+sh); k+=e
        y=y[:n]; t=T(n/SR)[:n]; return y*env(n,.001,9,1,.15,d+.35)*v*1.0
    if name=='strings':
        t=T(d+.5); vib=1+.0035*np.sin(2*np.pi*5.1*t)*np.minimum(1,t*2); y=sum(saw(f*c,t*1.0+np.cumsum(vib-1)/SR,p) for c,p in((1,0),(1.004,1.3),(.9965,2.1))); return lp(y,min(5200,900+f*3.2))*env(len(t),.12,1,.85,.22,d)*v*.26
    if name=='cello':
        t=T(d+.4); vib=np.cumsum(.004*np.sin(2*np.pi*4.8*t)*np.minimum(1,t*1.5))/SR; y=saw(f,t+vib,0,18)+.5*saw(f*1.003,t+vib,1); return lp(y,900+f*3)*env(len(t),.07,1,.85,.18,d)*v*.42
    if name=='flute':
        t=T(d+.25); vib=np.cumsum(.0045*np.sin(2*np.pi*5.3*t)*np.clip(t*2-.3,0,1))/SR; y=np.sin(2*np.pi*f*(t+vib))+.28*np.sin(4*np.pi*f*(t+vib))+.08*np.sin(6*np.pi*f*(t+vib)); y+=.05*bp(rng.randn(len(t)),max(200,f*.8),min(f*2.4,SR*.4)); return y*env(len(t),.05,1,.9,.09,d)*v*.42
    if name=='horn':
        t=T(d+.3); y=saw(f,t,0,10)*.7+saw(f*1.002,t,.7,10)*.5; b=lp(y,420+f*2); return (b*.6+lp(y,350)*.5)*env(len(t),.06,.8,.8,.14,d)*v*.5
    if name=='choir':
        t=T(d+.9); y=sum(saw(f*c,t+np.cumsum(.004*np.sin(2*np.pi*(4.4+i*.5)*t+i))/SR,i,12) for i,c in enumerate((1,1.005,.995))); y=bp(y,500,900)*1.2+bp(y,1000,1500)*.6+lp(y,400)*.35; return y*env(len(t),.28,1,.9,.45,d)*v*.34
    if name=='bell':
        t=T(min(d+2.2,4)); return sum(np.sin(2*np.pi*f*r*t)*np.exp(-t*q)*a for r,q,a in((1,1.6,1),(2.01,2.4,.5),(3.02,3.6,.28),(4.7,6,.2)))*env(len(t),.002,9,1,.8,d+1.2)*v*.34
    if name=='bass':
        t=T(d+.15); y=np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*5)+.2*np.sin(6*np.pi*f*t)*np.exp(-t*9); return y*env(len(t),.008,.6,.65,.07,d)*v*.6
    if name=='sbass':
        t=T(d+.1); return lp(saw(f,t,0,16),480+900*np.exp(-0))*env(len(t),.006,.25,.7,.05,d)*v*.62
    if name=='marimba':
        t=T(min(d+.6,1.4)); return (np.sin(2*np.pi*f*t)*np.exp(-t*6)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*18))*env(len(t),.001,9,1,.4,1)*v*.7
    if name=='oud':
        y=inst('lute',m,d,v); return y+.35*inst('lute',m-12,d,v)[:len(y)]
    raise KeyError(name)
def drum(k,v=1):
    if k=='k': t=T(.32); return (np.sin(2*np.pi*(46*t+5.5*(1-np.exp(-t*30))))*np.exp(-t*11)+.2*rng.randn(len(t))*np.exp(-t*180))*v*.95
    if k=='s': t=T(.24); return (hp(rng.randn(len(t)),1100)*np.exp(-t*19)*.5+np.sin(2*np.pi*185*t)*np.exp(-t*26)*.5)*v*.62
    if k=='h': t=T(.06); return hp(rng.randn(len(t)),7000)*np.exp(-t*75)*v*.24
    if k=='o': t=T(.25); return hp(rng.randn(len(t)),6500)*np.exp(-t*15)*v*.2
    if k=='t': t=T(.7); return (np.sin(2*np.pi*(72*t+3.4*(1-np.exp(-t*18))))*np.exp(-t*5.5)+.3*lp(rng.randn(len(t)),700)*np.exp(-t*20))*v*1.05
    if k=='c': t=T(1.8); return hp(rng.randn(len(t)),3800)*np.exp(-t*2.4)*v*.26
    if k=='f': t=T(.18); return (np.sin(2*np.pi*(210*t+1.6*(1-np.exp(-t*50))))*np.exp(-t*20)+.25*bp(rng.randn(len(t)),900,3000)*np.exp(-t*40))*v*.55
    if k=='m': t=T(.09); return hp(rng.randn(len(t)),5200)*np.sin(np.pi*np.minimum(1,t/.09))*v*.13
    if k=='a': t=T(.5); return sum(np.sin(2*np.pi*q*t) for q in(812,1190,1733,2210))*np.exp(-t*9)*v*.13
def ir(sec,seed=1,bright=4200):
    r=np.random.RandomState(seed); t=T(sec); y=np.stack([lp(r.randn(len(t)),bright)*np.exp(-t*6.2/sec) for _ in(0,1)]); y[:,:int(.012*SR)]*=.2; return y/np.sqrt((y**2).sum())
class Mix:
    def __init__(s,sec): s.L=int(sec*SR); s.dry=np.zeros((2,s.L)); s.wet=np.zeros((2,s.L))
    def add(s,y,at,pan=0,rev=.3,g=1):
        i=int(at*SR)%s.L; y=y*g; l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4); p=0
        while p<len(y):   # wrap so the loop point is seamless
            n=min(len(y)-p,s.L-i); 
            for c,q in((0,l),(1,r)): s.dry[c,i:i+n]+=y[p:p+n]*q; s.wet[c,i:i+n]+=y[p:p+n]*q*rev
            p+=n; i=0
    def out(s,rt=2.2,wrap=True):
        im=ir(rt); w=np.zeros((2,s.L))
        for c in(0,1):
            y=fftconvolve(s.wet[c],im[c]); 
            if wrap:
                for k in range(0,len(y),s.L): q=y[k:k+s.L]; w[c,:len(q)]+=q
            else: w[c]=y[:s.L]
        x=s.dry+w*1.5; x=x/np.sqrt((x**2).mean()+1e-9)*.13; x=np.tanh(x*1.15)/1.05; return x*min(1,.92/abs(x).max())
def save(x,path,loop=False,br='88k'):
    if x.ndim==1: x=np.stack([x,x])
    if loop: p=int(.25*SR); x=np.concatenate([x[:,-p:],x,x[:,:p]],1)
    raw=(np.clip(x,-1,1).T*32767).astype('<i2').tobytes(); os.makedirs(os.path.dirname(path),exist_ok=True)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-b:a',br,path],input=raw,check=True)

"""Original score + SFX. Every track is written here as chords + melody and rendered by synth.py."""
import sys,os,json; sys.path.insert(0,os.path.dirname(__file__))
from synth import *
Q={'':(0,4,7),'m':(0,3,7),'7':(0,4,7,10),'m7':(0,3,7,10),'M7':(0,4,7,11),'sus':(0,5,7),'dim':(0,3,6),'add9':(0,4,7,14),'5':(0,7,12)}
def chord(c):
    b=None
    if '/' in c: c,b=c.split('/')
    r=c[0]; q=c[1:]; a=0
    if q[:1] in('#','b'): a=1 if q[0]=='#' else -1; q=q[1:]
    root=(N[r]+a)%12; bass=root if b is None else (N[b[0]]+(b.count('#')-b[1:].count('b')))%12
    return root,Q[q],bass
def mel(s):
    """'A4 2 | r 1' style: note[:beats]; '-' extends"""
    out=[];t=0
    for k in s.replace('|',' ').split():
        n,_,d=k.partition(':'); d=float(d or 1); 
        if n!='r': out.append((t,midi(n),d))
        t+=d
    return out,t
PAT={'arp8':'0121 3121','up':'0123 2101','waltz':None}
def track(name,bpm,chords,lead,li,acc,ai,bpb=4,bass='bass',bp_='1...|..5.',pad='strings',dr=None,lead2=None,l2i=None,rev=2.2,lg=1,ag=1,pg=.6,dg=1,bg=.8,loop=True,oct_=0,alt=None):
    b=60/bpm; cs=chords.replace('|',' ').split(); half=len(cs)*bpb; cs=cs*(2 if alt else 1); M=Mix(len(cs)*bpb*b)
    for i,c in enumerate(cs):
        root,q,bs=chord(c); t0=i*bpb*b; vo=[48+root+x for x in q]; vo=[v if v<62 else v-12 for v in vo]; vo=sorted(vo)
        if pad: [M.add(inst(pad,v+12*(pad=='bell'),bpb*b*.98,.42),t0,(-.5+j*.4),.5,pg) for j,v in enumerate(vo)]
        up=[v+12 for v in vo]+[vo[0]+24]
        if acc=='arp8':
            for k in range(bpb*2): v=up[[0,1,2,3,2,1,2,1][k%8]%len(up)]; M.add(inst(ai,v,b*.5,.5+.12*(k%4==0)+rng.rand()*.06),t0+k*b/2,.3*(-1)**k,.35,ag)
        elif acc=='arp16':
            for k in range(bpb*4): v=up[[0,2,1,3,2,1,3,2][k%8]%len(up)]; M.add(inst(ai,v,b*.25,.42+.18*(k%4==0)),t0+k*b/4,.35*(-1)**k,.25,ag)
        elif acc=='strum':
            for k,o in((0,1),(1.5,.6),(2,.8),(3,.7),(3.5,.5)):
                if k<bpb: [M.add(inst(ai,v,b*.7,.36*o),t0+k*b+j*.014,-.2+j*.15,.25,ag) for j,v in enumerate(up[:4])]
        elif acc=='waltz':
            for k in range(1,bpb): [M.add(inst(ai,v,b*.8,.36),t0+k*b,-.2+j*.2,.35,ag) for j,v in enumerate(up[:3])]
        elif acc=='osti':
            for k in range(bpb*2): [M.add(inst(ai,v,b*.36,.5+.2*(k%4 in(0,3))),t0+k*b/2,-.3+j*.3,.18,ag) for j,v in enumerate((vo[0]+12,vo[-1]+(0 if k%2 else 12)))]
        elif acc=='block': [M.add(inst(ai,v,bpb*b*.9,.45),t0+j*.03,-.2+j*.15,.45,ag) for j,v in enumerate(up)]
        if bass:
            pt=bp_.replace('|',''); n=len(pt)
            for k,ch in enumerate(pt):
                if ch in'158': M.add(inst(bass,36+bs+{'1':0,'5':7,'8':12}[ch]-(12 if bs>8 else 0),bpb*b/n*(1.6 if n<=8 else .9),.8),t0+k*bpb*b/n,0,.08,bg)
        if dr:
            for d,pt in dr.items():
                pt=pt.replace('|',''); n=len(pt); kk=d[0]
                for k,ch in enumerate(pt):
                    if ch!='.' and (len(d)==1 or i%4==int(d[1])): M.add(drum(kk,{'x':1,'o':.55,'X':1.3}.get(ch,1)),t0+k*bpb*b/n,{'h':.35,'o':.35,'f':-.3,'m':-.4,'a':.4}.get(kk,0),.16,dg)
    for L,I,g in((lead,li,lg),(lead2,l2i,lg*.7)):
        if L:
            n,tt=mel(L)
            if abs(tt-half)>.01: print('  length',name,I,tt,half)
            for t,m,d in n: M.add(inst(I,m+oct_,d*b*.97,.85),t*b,.12 if I==li else -.35,.42,g)
            if alt:   # second pass: melody passes to another instrument, first one harmonises a sixth below
                J=alt if I==li else I
                for t,m,d in n: M.add(inst(J,m+oct_,d*b*.97,.9),(t+half)*b,-.1 if I==li else .3,.45,g)
    x=M.out(rev); save(x,f'public/assets/audio/bgm/{name}.mp3',loop); print(name,round(M.L/SR,1)); return round(M.L/SR,4)
D={}
# ---- the memory motif: A D E F | E C D
THEME='A4:1 D5:1 E5:1 F5:1 | E5:2 C5:1 D5:1 | A4:3 r:1 | A4:1 D5:1 E5:1 F5:1 | G5:2 E5:1 C5:1 | D5:4 | F5:1 G5:1 A5:2 | G5:1 F5:1 E5:2 | F5:1 E5:1 D5:1 C5:1 | D5:2 A4:2 | Bb4:1 D5:1 F5:1 A5:1 | G5:2 E5:2 | F5:1 E5:1 D5:1 C#5:1 | D5:3 r:1 | D5:4 | r:4'
TC='Dm C Dm Bb C Dm F C Bb Dm Bb C A Bb Dm A7'
D['title']=track('title',76,TC,THEME,'flute','arp8','harp',bp_='1...',pad='strings',lead2='r:24 | A4:2 C5:2 | G4:2 C5:2 | D5:2 Bb4:2 | F4:2 A4:2 | F4:2 Bb4:2 | E4:2 C5:2 | A4:2 E4:2 | F4:4 | F4:4 | r:4',l2i='cello',rev=3,pg=.75)
D['grass']=track('grass',104,'F C/E Dm Bb F C Bb C Dm Am Bb F Gm C F C','C5:1 F5:1.5 E5:.5 F5:1 | G5:1 E5:1 C5:2 | D5:1 F5:1.5 E5:.5 D5:1 | C5:1 Bb4:1 D5:2 | C5:1 F5:1.5 E5:.5 F5:1 | G5:1 A5:1 G5:2 | F5:1 D5:1 Bb4:1 D5:1 | C5:4 | A5:1.5 G5:.5 F5:1 D5:1 | E5:1.5 D5:.5 C5:2 | D5:1 Bb4:1 F5:1 D5:1 | C5:2 A4:2 | Bb4:1 D5:1 G5:1 F5:1 | E5:1 C5:1 G5:2 | F5:3 r:1 | r:4','flute','strum','lute',dr={'f':'x..o..x.','m':'.x.x.x.x'},pg=.45,alt='strings')
D['forest']=track('forest',84,'Am G F Em Am G F E Am C G Dm F Em Dm E','E5:2 A5:1 | G5:1 D5:2 | C5:2 F5:1 | E5:3 | A4:1 B4:1 C5:1 | B4:2 G4:1 | A4:1 C5:1 F5:1 | E5:3 | E5:1 C5:1 A5:1 | G5:2 E5:1 | D5:1 G5:1 B5:1 | A5:2 F5:1 | A5:1 G5:1 F5:1 | E5:2 B4:1 | D5:1 F5:1 A5:1 | G#5:3','flute','waltz','harp',bpb=3,bp_='1..',lead2='A4:3 B4:3 A4:3 G4:3 E4:3 G4:3 A4:3 G#4:3 C5:3 E5:3 B4:3 D5:3 C5:3 B4:3 A4:3 B4:3',l2i='cello',pg=.4,rev=2.8,alt='bell')
D['coast']=track('coast',118,'G D C G G D C D Em Bm C G Am D G D','B4:.5 D5:.5 G5:1 F#5:.5 G5:.5 A5:1 | F#5:1 D5:1 A4:2 | C5:.5 E5:.5 G5:1 E5:1 C5:1 | D5:2 B4:2 | B4:.5 D5:.5 G5:1 F#5:.5 G5:.5 B5:1 | A5:1 F#5:1 D5:2 | E5:.5 G5:.5 C6:1 B5:.5 A5:.5 G5:1 | A5:3 r:1 | G5:1 E5:.5 G5:.5 B5:2 | A5:1 F#5:.5 D5:.5 F#5:2 | E5:1 G5:1 C6:1 G5:1 | B5:2 D5:2 | C5:.5 E5:.5 A5:1 G5:1 E5:1 | F#5:1 A5:1 C6:1 A5:1 | G5:3 r:1 | r:4','marimba','strum','lute',bp_='1..5..1.',dr={'f':'x..x..x.','m':'xoxoxoxo'},lead2='G4:4 F#4:4 E4:4 G4:4 G4:4 A4:4 G4:4 F#4:4 E4:4 D4:4 E4:4 D4:4 E4:4 F#4:4 G4:4 F#4:4',l2i='cello',pg=.3,alt='flute')
D['snow']=track('snow',72,'Em C G D Em C Am B Em Bm C G Am Em Am B','B5:2 G5:1 E5:1 | G5:3 E5:1 | D5:2 B4:1 D5:1 | A5:4 | B5:2 G5:1 E5:1 | C6:2 B5:1 G5:1 | A5:1 G5:1 E5:1 C5:1 | D#5:4 | E5:1 F#5:1 G5:2 | F#5:2 D5:2 | E5:1 G5:1 C6:2 | B5:3 r:1 | A5:1 B5:1 C6:1 A5:1 | G5:2 E5:2 | F#5:1 E5:1 D#5:1 C5:1 | B4:4','bell','arp8','harp',bp_='1...',pad='choir',lead2='E4:4 E4:4 D4:4 F#4:4 G4:4 E4:4 C4:4 B3:4 E4:4 F#4:4 G4:4 D4:4 C4:4 B3:4 A3:4 B3:4',l2i='cello',rev=3.4,pg=.55)
D['desert']=track('desert',100,'Dm Eb Dm Cm Dm Eb Cm Dm Gm Dm Eb Dm Gm Eb Cm Dm','D5:1 Eb5:.5 F#5:.5 G5:1 A5:1 | G5:.5 F#5:.5 Eb5:1 D5:2 | A5:1 Bb5:.5 A5:.5 G5:1 F#5:1 | G5:1 Eb5:1 C5:2 | D5:1 Eb5:.5 F#5:.5 G5:1 A5:1 | Bb5:1 A5:.5 G5:.5 Bb5:2 | C6:.5 Bb5:.5 A5:.5 G5:.5 Eb5:2 | D5:4 | G5:1 Bb5:1 D6:1 C6:1 | A5:3 G5:1 | Bb5:.5 A5:.5 G5:1 F#5:.5 G5:.5 Eb5:1 | D5:4 | Bb5:1.5 A5:.5 G5:1 D5:1 | Eb5:1 G5:1 Bb5:2 | C6:.5 Bb5:.5 G5:.5 Eb5:.5 C5:1 Eb5:1 | D5:4','oud','osti','lute',bp_='1..1..5.',dr={'t':'x.......','f':'..xo.xo.','a':'....x...'},pg=.35,ag=.55,rev=1.8)
D['academy']=track('academy',96,'C G/B Am Em F C Dm G C E Am F C G F G','E5:1 G5:1 C6:1 B5:1 | D5:1 G5:1 B5:1 A5:1 | C5:1 E5:1 A5:1 G5:1 | B4:1 E5:1 G5:2 | A5:1 G5:.5 F5:.5 E5:1 D5:1 | E5:1 C5:1 G5:2 | F5:1 A5:1 D6:1 C6:1 | B5:3 r:1 | C6:1 B5:1 G5:1 E5:1 | G#5:1 B5:1 E6:2 | C6:1 A5:1 E5:1 C5:1 | F5:1 A5:1 C6:2 | G5:1 E5:1 C5:1 E5:1 | D5:1 B4:1 D5:2 | C5:1 F5:1 A5:1 G5:1 | G5:4','piano','arp8','harp',bp_='1.5.',lead2='G4:4 G4:4 A4:4 G4:4 F4:4 E4:4 D4:4 G4:4 E4:4 G#4:4 A4:4 A4:4 G4:4 G4:4 F4:4 B4:4',l2i='strings',pg=.4)
D['mine']=track('mine',92,'Am Am F G Am Am Dm E F C Dm Am F G Am E','A4:1 E5:1 D5:.5 C5:.5 B4:1 | C5:1 A4:1 E4:2 | F4:1 A4:1 C5:1 A4:1 | B4:2 D5:2 | A4:1 E5:1 D5:.5 E5:.5 G5:1 | E5:1 C5:1 A4:2 | D5:1 F5:1 A5:1 F5:1 | E5:3 r:1 | A5:1.5 G5:.5 F5:1 E5:1 | G5:2 E5:2 | F5:1 E5:1 D5:1 A4:1 | C5:3 r:1 | F5:1 E5:1 D5:1 C5:1 | D5:1 B4:1 G4:2 | A4:4 | B4:2 G#4:2','horn','strum','lute',bp_='1.1.5.1.',bass='sbass',dr={'k':'x...x...','a':'..x...x.','f':'...o.o..'},pg=.4)
D['margin']=track('margin',60,'Dm Bb F C Dm Bb Gm A','A5:1 D6:1 r:2 | F5:2 r:2 | E5:1 F5:1 r:2 | G5:2 r:2 | A5:1 D6:1 E6:1 F6:1 | D6:3 r:1 | Bb5:1 A5:1 G5:1 r:1 | E5:4','bell','block','harp',bp_='1...',pad='choir',rev=5,pg=.9,ag=.6)
D['dungeon']=track('dungeon',74,'Dm Dm Eb Dm Gm Dm Eb A Dm C Bb A Gm F Eb A','r:2 D5:1 F5:1 | E5:3 r:1 | r:2 Eb5:1 G5:1 | F5:3 r:1 | r:1 Bb4:1 D5:1 G5:1 | F5:2 D5:2 | Eb5:2 Bb4:2 | C#5:4 | r:2 D5:1 F5:1 | E5:2 G5:2 | F5:2 D5:2 | E5:4 | D5:1 Bb4:1 G4:2 | A4:2 C5:2 | Bb4:2 G4:2 | A4:4','cello','arp8','marimba',bp_='1..1....',pad='choir',dr={'t':'x.....o.'},rev=4,ag=.5,pg=.6)
D['battle']=track('battle',156,'Dm Dm Bb C Dm Dm Gm A Bb C Am Dm Gm C F A','D5:.5 E5:.5 F5:1 D5:1 A4:1 | D5:.5 E5:.5 F5:1 A5:2 | Bb5:1 A5:.5 G5:.5 F5:1 D5:1 | E5:1 G5:1 C5:2 | D5:.5 E5:.5 F5:1 D5:1 A4:1 | F5:.5 G5:.5 A5:1 D6:2 | Bb5:1 G5:1 D5:1 G5:1 | A5:2 C#5:2 | F5:1.5 G5:.5 A5:1 Bb5:1 | G5:1.5 F5:.5 E5:1 C5:1 | E5:1.5 F5:.5 G5:1 A5:1 | F5:3 D5:1 | G5:1 A5:.5 Bb5:.5 D6:1 Bb5:1 | C6:1 Bb5:.5 A5:.5 G5:1 E5:1 | A5:1 G5:.5 F5:.5 C5:2 | E5:1 C#5:1 A4:2','horn','osti','strings',bass='sbass',bp_='1.11.151',dr={'k':'x..x..x.','s':'....x..o','h':'xoxoxoxo','c0':'x.......'},lead2='r:32 | D5:4 | C5:4 | C5:4 | A4:4 | Bb4:4 | G4:4 | F4:4 | A4:4',l2i='flute',pg=.35,ag=1.1,rev=1.4,alt='strings')
D['boss']=track('boss',164,'Cm Cm Ab Bb Cm Fm G G Ab Bb Gm Cm Fm Ab Db G','C5:1 G5:1.5 F5:.5 Eb5:1 | D5:.5 Eb5:.5 D5:1 G4:2 | Ab4:1 Eb5:1.5 D5:.5 C5:1 | D5:1 F5:1 Bb5:2 | C5:1 G5:1.5 Ab5:.5 G5:1 | Ab5:1 F5:1 C6:2 | B5:1 G5:1 D5:1 F5:1 | G5:4 | C6:1.5 Bb5:.5 Ab5:1 Eb5:1 | D6:1.5 C6:.5 Bb5:1 F5:1 | Bb5:1 A5:1 G5:1 D5:1 | Eb5:3 G5:1 | Ab5:1 C6:1 F6:1 Eb6:1 | C6:2 Ab5:2 | F5:1 Ab5:1 Db6:2 | B5:2 G5:2','horn','arp16','strings',bass='sbass',bp_='1111|1155|1111|1185',dr={'t':'x..x..x.x..x....','s':'....x.......x..o','h':'x.xxx.xxx.xxx.xx','c0':'x...............'},pad='choir',lead2='C4:4 G3:4 Ab3:4 Bb3:4 C4:4 F4:4 D4:4 B3:4 C4:4 D4:4 Bb3:4 C4:4 F4:4 Eb4:4 Db4:4 D4:4',l2i='cello',pg=.55,ag=.75,rev=1.6,alt='strings')
D['final']=track('final',148,TC.replace('Dm A7','Dm A'),THEME,'horn','arp16','strings',bass='sbass',bp_='1..1|1..1|1..1|5.8.',dr={'t':'x..x..x.....x.x.','s':'........x.......','h':'x.x.x.x.x.x.x.x.','c0':'x...............'},pad='choir',lead2='D4:4 E4:4 F4:4 D4:4 E4:4 A4:4 C5:4 G4:4 F4:4 A4:4 D5:4 C5:4 A4:4 F4:4 A4:4 E4:4',l2i='cello',pg=.8,ag=.7,rev=2.4,lg=1.15,alt='strings')
D['sad']=track('sad',62,TC,THEME,'piano','arp8','harp',bp_='1...',pad='strings',ag=.42,pg=.45,rev=3.4,lead2='r:24 | F4:4 | E4:4 | D4:4 | F4:4 | F4:4 | E4:4 | C#4:4 | D4:4 | r:8',l2i='cello')
D['hope']=track('hope',84,'F C Dm Bb F C Bb C Dm Bb F C Bb C F F','C5:1 F5:1 G5:1 A5:1 | G5:2 E5:1 F5:1 | A4:3 r:1 | D5:1 F5:1 Bb5:1 A5:1 | A5:2 F5:2 | G5:3 r:1 | D5:1 F5:1 A5:1 G5:1 | G5:2 E5:2 | F5:1 G5:1 A5:1 C6:1 | D6:2 Bb5:2 | C6:1 A5:1 F5:2 | G5:3 r:1 | Bb5:1 A5:1 G5:1 F5:1 | E5:1 F5:1 G5:2 | F5:4 | r:4','strings','arp8','piano',bp_='1...5...',lead2='r:32 | A4:4 | F4:4 | A4:4 | E4:4 | D4:4 | C5:4 | A4:4 | F4:4',l2i='horn',pg=.5,rev=3,lg=1.2)
D['victory']=track('victory',132,'F Bb C F Bb C F F','C5:.5 C5:.5 F5:1 A5:1 C6:1 | D6:1 Bb5:1 F5:1 Bb5:1 | C6:1 G5:1 E5:1 G5:1 | A5:3 r:1 | D5:1 F5:1 Bb5:1 A5:.5 G5:.5 | G5:1 E5:1 C5:1 E5:1 | F5:3 r:1 | r:4','horn','strum','lute',dr={'k':'x...x...','s':'..x...x.','h':'xoxoxoxo'},bp_='1.5.',pg=.5)
json.dump(D,open('public/assets/audio/bgm.json','w'))
# ---------------- ambience
def amb(name,sec,fn): x=fn(int(sec*SR)); p=int(1.0*SR); f=np.linspace(0,1,p); y=x[:,:-p].copy(); y[:,:p]=y[:,:p]*f+x[:,-p:]*(1-f); y=y/abs(y).max()*.5; save(y,f'public/assets/audio/amb/{name}.mp3',True,'56k'); D['amb_'+name]=y.shape[1]/SR
def two(f): return np.stack([f(1),f(2)])
def slow(n,s,f=.25): r=np.random.RandomState(s); x=lp(r.randn(n+SR),f,1)[SR:]; x=x/abs(x).max(); return x*.5+.5
def wind(n,lo=250,hi=900): return two(lambda s: bp(np.random.RandomState(s).randn(n),lo,hi)*slow(n,s+5)**1.5)
def birds(n):
    x=wind(n)*.25; r=np.random.RandomState(3)
    for _ in range(16):
        i=r.randint(0,n-SR); f0=r.uniform(2300,4200); d=r.uniform(.06,.14); pn_=r.rand()
        for k in range(r.randint(2,6)): t=T(d); y=np.sin(2*np.pi*(f0*t+r.uniform(-3000,3000)*t*t))*np.sin(np.pi*t/d)**2*.09; j=i+int(k*(d+.05)*SR); x[0,j:j+len(y)]+=y*pn_; x[1,j:j+len(y)]+=y*(1-pn_)
    return x
def waves(n): t=np.arange(n)/SR; return two(lambda s: lp(np.random.RandomState(s).randn(n),1400)*(.12+.9*(.5+.5*np.sin(2*np.pi*t/5.5+s*.7))**3))
def cave(n):
    x=wind(n,80,240)*1.4; r=np.random.RandomState(4)
    for _ in range(9): i=r.randint(0,n-SR); t=T(.5); y=np.sin(2*np.pi*(r.uniform(900,1900)*t+220*t*t))*np.exp(-t*22)*.25; [x.__setitem__((c,slice(i+int(e*SR*.23),i+int(e*SR*.23)+len(y))),x[c,i+int(e*SR*.23):i+int(e*SR*.23)+len(y)]+y[:x.shape[1]-i-int(e*SR*.23)]*.5**e) for c in(0,1) for e in(0,1) if i+int(e*SR*.23)+len(y)<n]
    return x
def machine(n):
    x=wind(n,60,300)*.7
    for k in range(int(n/SR/.8)): i=int(k*.8*SR); y=np.concatenate([lp(rng.randn(3200),500)*np.exp(-np.arange(3200)/900)*.8,hp(rng.randn(6000),2500)*np.exp(-np.arange(6000)/2500)*.10*(k%4==3)]); y=y[:n-i]; x[:,i:i+len(y)]+=y
    return x
def rain(n): return two(lambda s: hp(np.random.RandomState(s).randn(n),1800)*.35*(.8+.2*slow(n,s))+lp(np.random.RandomState(s+3).randn(n),500)*.25)
amb('birds',16,birds); amb('wind',14,wind); amb('waves',17.5,waves); amb('cave',15,cave); amb('machine',13.8,machine); amb('rain',10,rain); amb('blizzard',14,lambda n:wind(n,400,1700))
json.dump(D,open('public/assets/audio/bgm.json','w'))
# ---------------- SFX
def sfx(name,y,rev=.15,g=.8):
    y=np.asarray(y,float); z=np.concatenate([y,np.zeros(int(.5*SR*(rev>0)))]); 
    if rev: w=fftconvolve(z,ir(.7)[0])[:len(z)]; z=z+w*rev*3
    z=z/max(1e-6,abs(z).max())*g; save(z,f'public/assets/audio/sfx/{name}.mp3',False,'64k')
def tone(f0,f1,d,k=8,h=(1,.3)): t=T(d); ph=2*np.pi*(f0*t+(f1-f0)*t*t/(2*d)); return sum(a*np.sin(ph*(i+1)) for i,a in enumerate(h))*np.exp(-t*k)*np.minimum(1,t*300)
def nzs(d,a,b,k=10,at=.002): t=T(d); return bp(rng.randn(len(t)),a,b)*np.exp(-t*k)*np.minimum(1,t/at)
def seq(ps):
    n=int(max(o*SR+len(y) for o,y in ps)); z=np.zeros(n+1); [z.__setitem__(slice(int(o*SR),int(o*SR)+len(y)),z[int(o*SR):int(o*SR)+len(y)]+y) for o,y in ps]; return z
I=lambda i,n,d,v=1: inst(i,midi(n),d,v)
sfx('move',tone(900,1000,.05,50),0,.25); sfx('ok',seq([(0,I('harp','A5',.1)),(.05,I('harp','E6',.2))]),.2,.45); sfx('cancel',seq([(0,I('harp','E5',.1)),(.05,I('harp','A4',.2))]),.2,.4); sfx('text',tone(620,600,.03,70),0,.16); sfx('error',seq([(0,tone(200,190,.12,12)),(.13,tone(170,160,.16,12))]),0,.4)
for i in(1,2): sfx(f'step{i}',nzs(.09,200+i*90,1300,45),0,.22)
sfx('swing',nzs(.22,700,3800,13,.05),0,.45); sfx('slash',seq([(0,nzs(.2,1800,9000,18)),(.03,tone(2600,900,.18,18,(1,.5,.3))*.3)]),.12,.7); sfx('hit',seq([(0,nzs(.18,120,1600,24)),(0,tone(150,60,.2,16)*1.2)]),.1,.85); sfx('heavy',seq([(0,nzs(.4,80,1400,11)),(0,tone(110,36,.5,7)*1.6)]),.25,.95); sfx('pierce',seq([(0,nzs(.12,2500,9000,30)),(.04,tone(300,90,.15,20))]),.1,.75); sfx('arrow',seq([(0,nzs(.16,1500,6000,16,.03)),(.12,tone(240,80,.12,26)*1.1)]),.1,.7); sfx('weak',seq([(0,tone(150,60,.2,16)),(0,I('bell','E6',.2)*.9),(.05,I('bell','B6',.2)*.7)]),.2,.8)
sfx('fire',seq([(0,nzs(.9,150,2400,4,.12)),(.05,tone(90,50,.7,4)*.5)]),.2,.85); sfx('ice',seq([(i*.045,I('bell',n,.15)*.6) for i,n in enumerate(('E6','B6','G6','E7','D7'))]+[(.1,nzs(.5,4000,11000,8))]),.35,.7); sfx('bolt',seq([(0,nzs(.08,900,10000,20)),(.07,nzs(.7,80,4200,6)),(.07,tone(80,40,.5,7))]),.3,.9); sfx('windm',nzs(.9,500,2600,3.5,.25),.3,.75); sfx('light',seq([(i*.05,I('bell',n,.4)*.6) for i,n in enumerate(('C6','E6','G6','C7'))]+[(0,I('choir','C5',.6)*.8)]),.5,.75); sfx('dark',seq([(0,tone(130,48,1.0,3,(1,.6,.4))),(0,nzs(.9,60,500,3,.2))]),.5,.85)
sfx('heal',seq([(i*.07,I('harp',n,.4)) for i,n in enumerate(('F5','A5','C6','F6','A6'))]),.5,.7); sfx('buff',seq([(i*.06,I('horn',n,.15)) for i,n in enumerate(('C5','E5','G5'))]),.3,.6); sfx('debuff',seq([(i*.08,I('cello',n,.18)) for i,n in enumerate(('Eb4','C4','Gb3'))]),.3,.65); sfx('unravel',seq([(0,nzs(.6,900,9000,6)),(0,tone(1500,120,.5,5,(1,.5,.3))),(.05,I('bell','D6',.6)),(.1,I('bell','A6',.6)),(0,drum('t'))]),.5,.95); sfx('boost',seq([(0,tone(300,900,.25,6)),(.08,I('harp','D6',.2))]),.2,.6); sfx('insight',seq([(i*.06,I('bell',n,.5)*.7) for i,n in enumerate(('D6','E6','A6','D7'))]+[(0,I('strings','D5',.5))]),.6,.75); sfx('correct',seq([(0,I('bell','A5',.3)),(.1,I('bell','D6',.5)),(.2,I('bell','F#6',.7))]),.5,.75); sfx('wrong',seq([(0,I('cello','D4',.25)),(.18,I('cello','Bb3',.45))]),.3,.6)
sfx('chest',seq([(0,nzs(.1,200,1200,30)),(.12,I('harp','C5',.2)),(.2,I('harp','E5',.2)),(.28,I('harp','G5',.2)),(.36,I('harp','C6',.5))]),.35,.7); sfx('item',seq([(0,I('bell','G5',.2)),(.09,I('bell','C6',.4))]),.35,.6); sfx('door',seq([(0,nzs(.25,120,700,10)),(.18,nzs(.1,200,1500,30))]),.2,.6); sfx('gate',seq([(0,nzs(1.1,60,500,2.4,.1)),(.9,drum('t'))]),.4,.9); sfx('save',seq([(i*.09,I('harp',n,.5)) for i,n in enumerate(('A4','D5','E5','F5','A5'))]),.6,.7); sfx('encounter',seq([(0,nzs(.5,300,5000,5,.2)),(.1,tone(200,800,.4,3)),(.42,drum('t'))]),.3,.85); sfx('levelup',seq([(i*.1,I('horn',n,.18)) for i,n in enumerate(('F4','A4','C5'))]+[(.3,I('horn','F5',.7)),(.3,I('strings','A5',.7))]),.4,.75); sfx('die',seq([(0,nzs(.7,200,3000,5)),(0,tone(400,50,.6,5))]),.3,.6); sfx('coin',seq([(0,I('bell','B6',.08)),(.06,I('bell','E7',.25))]),.15,.5); sfx('quest',seq([(0,I('horn','D5',.15)),(.15,I('horn','A5',.6)),(.15,I('harp','D6',.6))]),.5,.7); sfx('danger',seq([(0,I('cello','Db3',.6)),(0,I('cello','D3',.6)),(.0,drum('t'))]),.4,.85); sfx('warp',seq([(i*.05,I('harp',n,.4)) for i,n in enumerate(('D5','F5','A5','D6','F6','A6','D7'))]+[(0,nzs(1,800,6000,3,.4)*.6)]),.7,.7); sfx('mirror',seq([(0,nzs(.2,100,600,14)),(.12,I('bell','C7',.3)*.6)]),.3,.6); sfx('ult',seq([(0,tone(80,600,.8,1.2)),(0,nzs(.9,200,4000,2,.5)),(.75,drum('t',1.4)),(.75,I('choir','D5',.8)),(.75,I('bell','D6',.9))]),.6,.95)

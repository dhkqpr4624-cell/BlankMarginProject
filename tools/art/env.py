"""Seamless 64px ground/wall tiles, prop atlas, VFX sheets, UI frames and icons."""
import os, math, json
from px import *
A='public/assets'
def pn(seed,sc,n=64):
    r=np.random.RandomState(seed); g=gaussian_filter(r.rand(n,n),sc,mode='wrap'); return (g-g.mean())/g.std()
def quant(v,pal): pal=np.array([hx(p) for p in pal],np.uint8); return pal[np.clip((v*len(pal)).astype(int),0,len(pal)-1)]
Y,X=np.mgrid[0:64,0:64]
def ground(base,seed,ct=.55,blades=0,coarse=5,amp=.11):
    v=.5+pn(seed,coarse)*amp+pn(seed+1,1.1)*amp*.75+BAYER[Y%4,X%4]*.05; t=quant(v,ramp(base,6,ct)); r=np.random.RandomState(seed); rp=ramp(base,6,ct*1.5)
    for _ in range(blades):
        x,y=r.randint(0,64,2); h=r.randint(2,5); q=rp[4 if r.rand()<.6 else 1]
        for k in range(h): t[(y-k)%64,(x+(k//2)*(1 if r.rand()<.5 else 0))%64]=q
    return t
def bricks(base,w,h,mort,seed,ct=.6,jit=.12,off=.5,bev=.16):
    t=np.zeros((64,64)); r=np.random.RandomState(seed)
    row=Y//h; xo=(X+(row%2)*int(w*off))%64; col=xo//w; rv=r.rand(64//h+1,64//w+1); v=.52+(rv[row,col]-.5)*jit*2+pn(seed,1)*.05; ly=Y%h; lx=xo%w
    v=np.where(ly==1,v+bev,v); v=np.where(ly==h-1,v-bev,v); v=np.where(lx==1,v+bev*.6,v); t=quant(v,ramp(base,6,ct)); m=(ly==0)|(lx==0); t[m]=hx(mort); return t
def cobble(base,mort,seed,n=26,ct=.7):
    r=np.random.RandomState(seed); P=[]
    while len(P)<n:
        p=r.rand(2)*64
        if all(min(abs(p[0]-q[0]),64-abs(p[0]-q[0]))**2+min(abs(p[1]-q[1]),64-abs(p[1]-q[1]))**2>85*26/n for q in P) or r.rand()<.004: P.append(p)
    d=np.stack([np.hypot(np.minimum(abs(X-p[0]),64-abs(X-p[0])),np.minimum(abs(Y-p[1]),64-abs(Y-p[1]))*1.15) for p in P]); o=np.sort(d,0); i=d.argmin(0); e=o[1]-o[0]
    rv=r.rand(len(P)); dy=((Y-np.array([p[1] for p in P])[i]+32)%64-32); v=.52+(rv[i]-.5)*.3-dy*.028+pn(seed,1)*.05; t=quant(v,ramp(base,6,ct)); t[e<1.5]=hx(mort); return t
def planks(base,w,seed,vert=True,ct=.6):
    a,b=(X,Y) if vert else (Y,X); r=np.random.RandomState(seed); i=a//w; rv=r.rand(64//w+1); s=r.randint(0,64,64//w+1); g=gaussian_filter(r.rand(64,64),(6,.6) if vert else (.6,6),mode='wrap'); g=(g-g.mean())/g.std(); v=.5+(rv[i]-.5)*.22+g*.08; t=quant(v,ramp(base,6,ct)); m=(a%w==0)|((b+s[i])%64==0); t[m]=ramp(base,6,1.1)[0]; hl=(a%w==1)&~m; t[hl]=ramp(base,6,ct)[5]; return t
def cliff(base,seed,ct=1.0):
    st=gaussian_filter(np.random.RandomState(seed).rand(64,64),(1.4,5),mode='wrap'); st=(st-st.mean())/st.std(); v=.5+st*.14+pn(seed+3,3)*.1+pn(seed+5,.8)*.04; cr=pn(seed+9,2.6); v=np.where(abs(cr)<.09,v-.22,v); v=np.where((abs(np.roll(cr,1,0))<.09),v+.1,v); return quant(v,ramp(base,7,ct))
def rooft(base,seed,w=8,h=8):
    row=Y//h; xo=(X+(row%2)*w//2)%64; lx=(xo%w)-w/2+.5; ly=Y%h; r=np.random.RandomState(seed); rv=r.rand(9,9); edge=ly>h-1.6-(abs(lx)>w*.3)*2; v=.62-ly*.035-abs(lx)*.05+(rv[row,xo//w]-.5)*.2; v=np.where(edge,v-.38,v); v=np.where(ly==0,v+.1,v); return quant(v,ramp(base,6,.8))
def tiles():
    o=f'{A}/tiles'; os.makedirs(o,exist_ok=True); T={}
    T['grass']=ground('#6f9a45',1,.55,70); T['grassdark']=ground('#48743f',5,.6,80); T['grassdry']=ground('#b0a055',9,.5,60); T['dirt']=ground('#a07a50',11,.5,0,4); T['mud']=ground('#6a5240',12,.5,0,4)
    T['sand']=quant(.5+np.sin((Y+np.sin(X*np.pi/16)*3+pn(3,6)*2)*np.pi/8)*.12+pn(4,1)*.05,ramp('#dcb878',6,.45)); T['snow']=ground('#dfe9f4',13,.32,0,6); T['ice']=quant(.55+pn(15,4)*.12+(abs(pn(16,3))<.06)*.4,ramp('#8fc4e0',6,.6)); T['cobble']=cobble('#a59c90','#5f5a5a',2); T['cobblewarm']=cobble('#c9a878','#7a5a48',3,20); T['cobbledark']=cobble('#6a6874','#33303e',4,18); T['cobblesnow']=cobble('#b8c4d4','#e8f0f8',6,18,.5)
    T['marble']=bricks('#d9d4dc',32,32,'#a79fb4',21,.35,.1); mv=abs(pn(22,5))<.05; T['marble'][mv]=hx('#b9b0c8'); T['plank']=planks('#9a6a42',10,31,False); T['plankdark']=planks('#5f4436',10,32,False); T['cave']=ground('#6b6068',41,.7,0,3,.13); T['cavemine']=ground('#7a5f4c',42,.7,0,3,.13); T['ruin']=bricks('#8b8a80',32,16,'#4e5048',43,.6,.25); mo=pn(44,4)>1; T['ruin'][mo]=ground('#5f7f45',45)[mo]
    T['desertile']=bricks('#cf9f62',16,16,'#8a5f3a',46,.5,.2,0); T['paper']=ground('#ece6da',51,.22,0,5,.09); ln=(Y%16==0); T['paper'][ln&(pn(5,2)>-.6)]=hx('#c9c4d8'); T['paperdark']=ground('#4a4668',52,.5,0,4); T['metal']=bricks('#6e6a78',32,32,'#35323f',53,.5,.12,0); 
    for yy in(4,28,36,60):
        for xx in(4,28,36,60): T['metal'][yy,xx]=hx('#b8b4c0')
    T['carpet']=ground('#8a2f3a',54,.35,0,1,.05); T['carpet'][(X%16==(Y%16))|((X%16)==15-(Y%16))]=hx('#b8863a')
    T['c_rock']=cliff('#8a7a6a',61); T['c_forest']=cliff('#6a6450',62); T['c_sand']=cliff('#c98f55',63); T['c_snow']=cliff('#8fa0b8',64); T['c_mine']=cliff('#6a4c40',65); T['c_cave']=cliff('#5a5060',66); T['c_paper']=cliff('#d8d2e0',67,.6); T['c_coast']=cliff('#b8a68a',68)
    T['w_plaster']=quant(.6+pn(71,4)*.07+pn(72,1)*.04,ramp('#e6d4b0',6,.4)); T['w_stone']=bricks('#a09a94',16,8,'#5a5560',73,.6,.25); T['w_marble']=bricks('#dcd6e2',32,16,'#a8a0b8',74,.3,.1); T['w_brick']=bricks('#9a5444',16,8,'#5a3a38',75,.6,.25); T['w_adobe']=quant(.55+pn(76,5)*.08+pn(77,1.2)*.05,ramp('#dba86a',6,.5)); T['w_log']=quant(.75-abs((Y%8)-3)*.14+gaussian_filter(np.random.RandomState(7).rand(64,64),(.5,5),mode='wrap')*.4-.2,ramp('#8a5f3f',6,.9)); T['w_bark']=planks('#7a5a40',8,78,True,.8); T['w_metal']=T['metal'].copy(); T['w_ruin']=bricks('#8f8d84',32,16,'#4a4a48',79,.7,.3); T['w_white']=bricks('#ece8f2',32,16,'#c0b8d4',80,.25,.1); T['w_blue']=planks('#5f8fa8',8,81,True,.5)
    T['r_red']=rooft('#c05a3c',1); T['r_blue']=rooft('#44608f',2); T['r_thatch']=planks('#c79f55',4,82,True,.8); T['r_snow']=ground('#e6eef8',83,.3,0,6); T['r_green']=rooft('#5a7a45',3); T['r_dark']=rooft('#4d4658',4); T['r_teal']=rooft('#3f8a88',5); T['r_white']=rooft('#dcd6ea',6); T['beam']=planks('#5f3f2c',8,84,True)
    for k,t in T.items(): Image.fromarray(t.astype(np.uint8)).save(f'{o}/{k}.png')
    # window & door decals
    def deco(fr,gl,name,arch=0):
        c=C(24,28); c.part(c.rect(1,2,22,26),fr,3); g=c.rect(4,5,19,23); c.fill(g,gl); c.fill(c.rect(11,5,12,23),mixc(fr,'#201020',.2)); c.fill(c.rect(4,13,19,14),mixc(fr,'#201020',.2)); c.tint(c.poly([(4,14),(4,8),(12,5),(16,5)]),'#ffffff',.35); c.part(c.rect(0,24,23,27),mixc(fr,'#fff',.15),2); return c.img().save(f'{o}/{name}.png')
    deco('#7a5236','#5a7a9a','win'); deco('#7a5236','#ffd98a','win_lit'); deco('#cfc6e0','#6a86b8','winm'); deco('#cfc6e0','#ffe2a0','winm_lit')
    def door(col,name,fr):
        c=C(32,46); c.part(c.rect(0,0,31,45),fr,4); c.part(c.rect(4,5,27,45),col,8,tex=np.where(np.mgrid[0:46,0:32][1]%6==0,-.3,0)); [c.fill(c.rect(4,y,27,y+2),'#3a3440') for y in(12,32)]; c.part(c.ell(23,26,2,2),'#e0b04a',2); c.img().save(f'{o}/{name}.png')
    door('#8a5a35','door','#5f3f2c'); door('#3f5f8a','doorb','#cfc6e0'); door('#6a2f2f','doorr','#4a3a3a')
# ---------------------------------------------------------------- props
PR={}
def prop(name,w,h):
    def d(f): c=C(w,h); f(c); c.outline(); PR[name]=c.img(); return f
    return d
def nz(c,s,a=.1): n=gaussian_filter(np.random.RandomState(s).rand(c.h,c.w),.9); return (n-n.mean())/n.std()*a
def leafy(name,w,h,col,trunk,blobs,tr,extra=None,seed=1):
    @prop(name,w,h)
    def f(c):
        cx=w/2; c.part(c.poly([(cx-tr*1.5,h-2),(cx-tr*.8,h*.5),(cx+tr*.8,h*.5),(cx+tr*1.6,h-2)]),trunk,tr,tex=nz(c,seed,.08)); [c.part(c.path([(cx,h*.62),(cx+s*w*.15,h*.5),(cx+s*w*.24,h*.4)],tr*.5,tr*.3),trunk,2) for s in(-1,1)]
        for i,(x,y,r) in enumerate(blobs): c.part(c.ell(x*w,y*h,r*w,r*w*.82),col,r*w*.8,tex=nz(c,seed+i,.15),edge=True,contrast=1.1)
        if extra: extra(c)
B1=[(.24,.42,.2),(.76,.42,.2),(.5,.46,.24),(.32,.27,.21),(.68,.27,.21),(.5,.18,.23),(.5,.33,.2)]
def dots(cols,n,seed,y1=.55):
    def f(c):
        r=np.random.RandomState(seed)
        for _ in range(n): x,y=r.randint(4,c.w-4),r.randint(4,int(c.h*y1)); (c.a[y,x,3] and c.part(c.ell(x,y,1.8,1.8),cols[r.randint(len(cols))],2,edge=False))
    return f
def props():
    leafy('oak',88,112,'#5f9440','#7a5538',B1,5,None,1); leafy('oak2',76,96,'#7ca648','#84603e',B1[:5]+[(.5,.22,.22)],4,dots(['#f0d060'],10,3),5); leafy('apple',84,104,'#5a8f45','#7a5538',B1,5,dots(['#d8453a','#e86a4a'],16,5),9); leafy('autumn',84,108,'#cc7a34','#6a4a38',B1,5,dots(['#e8b04a'],14,4),13); leafy('deep',112,152,'#3a6b45','#5a4636',B1,9,dots(['#bfe07a'],12,6),17); leafy('whitetree',88,112,'#e4def0','#a59cc0',B1,5,dots(['#8f86c8'],10,7),21); leafy('sakura',92,112,'#e79ab0','#6a4a40',B1,5,dots(['#fff0f4'],22,8),25)
    leafy('olive',72,80,'#8a9a55','#8a6a4a',B1,5,dots(['#4a4a5a'],10,9),29)
    def pine(name,col,snow):
        @prop(name,72,120)
        def f(c):
            c.part(c.rect(32,100,40,118),'#6a4a35',4); 
            for i in range(5): y=108-i*20; w=33-i*5.4; m=c.poly([(36,y-34),(36+w,y-2),(36+w*.6,y+2),(36+w*.3,y-3),(36,y+4),(36-w*.3,y-3),(36-w*.6,y+2),(36-w,y-2)]); c.part(m,col,12,tex=nz(c,i+3,.13)); snow and c.part(c.poly([(36,y-34),(36+w*.72,y-12),(36+w*.3,y-14),(36+w*.1,y-9),(36-w*.25,y-15),(36-w*.72,y-11)]),'#f0f6fc',5,contrast=.6)
    pine('pine','#3f6f4c',0); pine('pinesnow','#4a7068',1)
    @prop('palm',96,112)
    def f(c):
        c.part(c.path([(44,110),(48,80),(54,54),(50,34)],5,3.4),'#a07a4a',4,tex=np.where(np.mgrid[0:112,0:96][0]%6==0,-.25,.03)); [c.part(c.blob([(50,32),(50+s*18,18+d),(50+s*42,30+d*2.4),(50+s*22,29+d*1.6)]),'#5f9a48',5,tex=nz(c,i,.07)) for i,(s,d) in enumerate(((-1,-10),(1,-10),(-1,2),(1,2),(-1,12),(1,12)))]; [c.part(c.ell(x,38,4,4),'#8a5a35',3) for x in(46,54)]
    @prop('dead',72,96)
    def f(c): m='#7a6a60'; c.part(c.path([(36,94),(34,66),(38,44)],6,3.4),m,4,tex=nz(c,2,.08)); [c.part(c.path(p,3,1),m,2) for p in([(35,64),(20,48),(10,46),(4,34)],[(37,56),(54,42),(60,26)],[(38,46),(32,28),(36,12)],[(20,49),(18,34)],[(54,42),(66,40)])]
    @prop('cactus',44,64)
    def f(c): m='#5f9a5a'; t=np.where(np.mgrid[0:64,0:44][1]%5==0,-.2,.05); c.part(c.cap(22,60,22,12,7),m,7,tex=t); c.part(c.path([(22,42),(8,42),(8,26)],4.4,4),m,4,tex=t); c.part(c.path([(22,34),(36,34),(36,20)],4.4,4),m,4,tex=t); c.part(c.ell(22,5,4,3),'#e86a8a',3)
    def bush(name,col,ex=None):
        @prop(name,44,32)
        def f(c): [c.part(c.ell(x,y,r,r*.85),col,r*.8,tex=nz(c,int(x),.15)) for x,y,r in((11,21,10),(33,21,10),(22,14,12),(22,23,10))]; ex and ex(c)
    bush('bush','#5a9142'); bush('bushberry','#4a7f45',dots(['#d8453a'],10,2,1)); bush('bushsnow','#e4edf6'); bush('bushdry','#a88a4a'); bush('bushwhite','#dcd6ea'); bush('hydrangea','#4f8250',dots(['#8a9ae8','#b48ae0'],26,4,1))
    def flower(name,cols,st='#5a8a3f'):
        @prop(name,24,20)
        def f(c):
            for i,(x,y) in enumerate(((5,10),(12,5),(18,9),(9,13),(15,14))): c.fill(c.line([(x,y),(x+(i%2),19)]),st); q=cols[i%len(cols)]; [c.px(x+a,y+b,q) for a,b in((1,0),(-1,0),(0,1),(0,-1))]; c.px(x,y,'#ffe88a')
    flower('flowerr',['#e0503f','#f08a6a']); flower('flowery',['#f4d04a','#ffffff']); flower('flowerb',['#6a8ae8','#b08af0']); flower('flowerw',['#ffffff','#d8d0f0'],'#9a92b8')
    def tuft(name,col,h=16):
        @prop(name,24,h)
        def f(c): [c.fill(c.line([(12+d*.5,h-1),(12+d,h-3-abs(9-abs(d))*.9)]),ramp(col)[2+(i%3)]) for i,d in enumerate((-9,-6,-4,-1,2,4,7,10))]
    tuft('tuft','#6f9a45'); tuft('tuftdark','#47733f'); tuft('tuftdry','#c0a555'); tuft('reed','#8a9a4a',30); tuft('tuftwhite','#cfc8e0'); tuft('wheat','#e0b84a',24)
    @prop('fern',36,24)
    def f(c): [c.part(c.path([(18,23),(18+s*8,10),(18+s*(12+i*4),12+i*5)],2,.7),'#4f8a4a',2) for s in(-1,1) for i in range(3)]
    @prop('bigshroom',64,72)
    def f(c): c.part(c.path([(32,70),(30,50),(33,34)],8,6),'#e6d8bc',7); c.part(c.blob([(3,38),(10,18),(32,5),(54,18),(61,38),(32,44)]),'#c8503f',16); [c.part(c.ell(x,y,r,r*.7),'#fbf0da',3) for x,y,r in((18,24,5),(36,14,5),(48,28,5),(30,32,4))]
    @prop('glowshroom',32,28)
    def f(c): [ (c.part(c.cap(x,26,x,y+4,2),'#cfe8e0',2),c.part(c.blob([(x-r,y+3),(x-r*.6,y-r*.6),(x+r*.6,y-r*.6),(x+r,y+3)]),'#5ae0d0',r*.8,amb=.2)) for x,y,r in((9,14,7),(21,9,9),(27,19,5))]
    def rock(name,col,ex=0):
        @prop(name,48,36)
        def f(c): c.part(c.blob([(3,34),(6,18),(18,6),(32,8),(44,20),(46,34)],3),col,13,contrast=1.2,tex=nz(c,4,.07)); c.part(c.blob([(26,34),(30,22),(42,22),(46,34)],3),col,7,contrast=1.2); ex==1 and c.part(c.blob([(7,18),(18,5),(32,7),(40,16),(28,14),(18,16)]),'#f2f7fc',4,contrast=.5); ex==2 and [c.part(c.ell(x,y,5,3),'#6a9a45',2) for x,y in((14,12),(28,10),(38,24))]
    rock('rock','#8f8a84'); rock('rockmoss','#7f7f74',2); rock('rocksnow','#8f9cb0',1); rock('rocksand','#c8925a'); rock('rockdark','#5c5060'); rock('rockwhite','#d8d2e4')
    def crys(name,col):
        @prop(name,44,52)
        def f(c): [c.part(c.poly([(x-w,50),(x-w,50-h*.7),(x+k*.3,50-h),(x+w,50-h*.7),(x+w,50)]),col,w,contrast=1.4,amb=a) for x,w,h,k,a in((12,5,26,-4,-.1),(32,5,30,4,-.1),(22,7,48,0,.1),(38,3,16,4,0),(6,3,14,-3,0))]
    crys('crystalb','#6ac0f0'); crys('crystalo','#f0a040'); crys('crystalv','#a07af0')
    @prop('barrel',28,34)
    def f(c): c.part(c.blob([(5,4),(23,4),(26,18),(23,32),(5,32),(2,18)]),'#a06a3c',10,tex=np.where(np.mgrid[0:34,0:28][1]%5==0,-.2,.04)); [c.fill(c.rect(3,y,25,y+2)&(c.a[...,3]>0),'#5a5664') for y in(8,25)]; c.part(c.ell(14,4,9,2.6),'#7a4f2e',3)
    @prop('crate',32,32)
    def f(c): c.part(c.rect(1,1,30,30),'#b0804a',4); c.part(c.rect(5,5,26,26),'#94683a',3); c.part(c.line([(6,25),(25,6)],4),'#b0804a',2)
    @prop('cratestack',52,56)
    def f(c):
        for x,y,q in((1,30,'#a87844'),(26,30,'#b8884e'),(13,5,'#b0804a')): c.part(c.rect(x,y,x+24,y+24),q,4); c.part(c.rect(x+4,y+4,x+20,y+20),mixc(q,'#3a2010',.2),3); c.part(c.line([(x+5,y+19),(x+19,y+5)],3),q,2)
    @prop('pot',22,26)
    def f(c): c.part(c.blob([(6,5),(16,5),(20,15),(15,24),(7,24),(2,15)]),'#b8683c',8); c.part(c.ell(11,5,6,2.4),'#8a4a2c',2); c.fill(c.path([(3,14),(11,17),(19,14)],.8,.8),'#f0d8a0')
    @prop('sign',34,40)
    def f(c): c.part(c.rect(15,16,18,39),'#6b4a30',2); c.part(c.poly([(2,5),(28,5),(33,12),(28,19),(2,19)]),'#b08350',4); [c.fill(c.line([(6,y),(25-y%3*3,y)]),'#5a3a24') for y in(9,12,15)]
    @prop('board',56,48)
    def f(c): [c.part(c.rect(x,8,x+4,47),'#6b4a30',2) for x in(5,46)]; c.part(c.rect(3,8,52,34),'#9a6f42',5); [ (c.part(c.rect(x,y,x+w,y+h),'#f2e6c8',4,contrast=.6),[c.fill(c.line([(x+2,y+3+j*3),(x+w-3,y+3+j*3)]),'#8a7a6a') for j in range((h-3)//3)]) for x,y,w,h in((8,12,14,18),(26,11,11,13),(40,14,10,15))]; c.part(c.poly([(0,8),(28,0),(55,8),(55,11),(0,11)]),'#b04a38',3)
    @prop('lamp',24,64)
    def f(c): c.part(c.rect(10,18,13,63),'#4a4654',2); c.part(c.rect(6,59,17,63),'#4a4654',2); c.part(c.poly([(5,6),(19,6),(17,20),(7,20)]),'#ffe08a',5,amb=.3); c.part(c.poly([(3,6),(12,0),(21,6)]),'#4a4654',2); c.part(c.rect(6,19,18,21),'#4a4654',1)
    @prop('torch',16,48)
    def f(c): c.part(c.rect(6,18,9,47),'#6b4a30',2); c.part(c.rect(3,15,12,20),'#4a4654',2); c.part(c.blob([(2,16),(5,8),(7,0),(12,8),(13,16)]),'#ff9a3a',5,amb=.25); c.fill(c.ell(7.5,12,2.4,3.4),'#fff2b0')
    def stall(name,col):
        @prop(name,84,72)
        def f(c): [c.part(c.rect(x,20,x+3,71),'#7a5236',2) for x in(5,75)]; c.part(c.rect(3,44,80,70),'#a87648',6,tex=np.where(np.mgrid[0:72,0:84][1]%8==0,-.25,.02)); [c.part(c.ell(12+i*7.6,43-(i%2)*2,4,4),['#d8503f','#e8a83a','#7aa845','#b87ae0'][i//3%4],3) for i in range(9)]; [c.part(c.poly([(i*10.5,22),(8+i*8.6,3),(16+i*8.6,3),((i+1)*10.5,22),((i+.5)*10.5,28)]),col if i%2 else '#f6efdc',5) for i in range(8)]
    stall('stallr','#c8453a'); stall('stallb','#3f6fa8'); stall('stallg','#4f8a4a')
    @prop('well',56,64)
    def f(c): c.part(c.rect(6,36,50,60),'#8f8a90',8,tex=np.where((np.mgrid[0:64,0:56][0]%8==0)|((np.mgrid[0:64,0:56][1]+np.mgrid[0:64,0:56][0]//8*5)%11==0),-.3,.03)); c.part(c.ell(28,37,22,5),'#b0abb0',4); c.fill(c.ell(28,37,17,3),'#1c2a40'); [c.part(c.rect(x,14,x+3,38),'#7a5236',2) for x in(8,45)]; c.part(c.poly([(0,16),(28,1),(55,16),(50,19),(6,19)]),'#b04a38',4)
    @prop('statue',48,88)
    def f(c): m='#b8b2bc'; c.part(c.rect(5,68,43,86),m,6); c.part(c.rect(9,62,39,69),m,3); c.part(c.poly([(15,62),(18,30),(30,30),(34,62)]),m,9); c.part(c.ell(24,20,7.5,8.5),m,7); c.part(c.path([(18,33),(10,44),(18,50)],3.4,3),m,3); c.part(c.path([(30,33),(38,42),(30,49)],3.4,3),m,3); c.part(c.poly([(13,44),(24,48),(35,44),(35,53),(24,57),(13,53)]),mixc(m,'#fff',.3),4)
    @prop('knightstatue',48,92)
    def f(c): m='#9aa0ac'; c.part(c.rect(5,74,43,90),m,6); [c.part(c.rect(x,52,x+7,75),m,3) for x in(15,26)]; c.part(c.blob([(12,30),(24,25),(36,30),(33,54),(15,54)]),m,9); c.part(c.ell(24,18,7,8),m,6); c.part(c.poly([(23,30),(25,30),(26,72),(22,72)]),'#d0d8e4',2); c.part(c.cap(16,38,32,38,2.6),m,2)
    @prop('grave',28,34)
    def f(c): c.part(c.blob([(3,33),(3,12),(14,2),(25,12),(25,33)],5),'#9a96a0',8,tex=nz(c,2,.06)); [c.fill(c.line([(8,y),(20,y)]),'#5a5664') for y in(13,17,21)]
    @prop('minecart',48,40)
    def f(c): [c.part(c.ell(x,20-(i%2)*4,8,7),'#f0a03a' if i%2 else '#6a5a58',5) for i,x in enumerate((12,20,28,36))]; c.part(c.poly([(3,18),(45,18),(40,34),(8,34)]),'#6e6a78',6); [c.part(c.ell(x,35,4.4,4.4),'#3a3644',3) for x in(13,35)]
    @prop('anvil',36,28)
    def f(c): c.part(c.poly([(2,6),(34,4),(30,12),(22,14),(22,20),(28,26),(8,26),(14,20),(14,14)]),'#5c5a68',5)
    @prop('gear',48,48)
    def f(c): [c.part(c.cap(24+math.cos(i*.785)*15,24+math.sin(i*.785)*15,24+math.cos(i*.785)*20,24+math.sin(i*.785)*20,3.4),'#c08a3a',3) for i in range(8)]; c.part(c.ell(24,24,17,17),'#c08a3a',8); c.fill(c.ell(24,24,6,6),'#2c2430'); c.part(c.ell(24,24,10,10)&~c.ell(24,24,6,6),'#8a5f2a',3)
    @prop('coral',40,44)
    def f(c): [c.part(c.path(p,4,2.4),q,3) for p,q in(([(14,43),(10,26),(4,14)],'#e8705a'),([(14,40),(18,22),(14,6)],'#f08a6a'),([(28,43),(30,26),(36,16)],'#d85a8a'),([(29,30),(24,18)],'#d85a8a'))]
    @prop('boat',96,64)
    def f(c): c.part(c.rect(46,2,49,42),'#7a5236',2); c.part(c.blob([(51,4),(80,24),(82,38),(51,38)],4),'#f3ead2',14,contrast=.7); c.part(c.poly([(4,38),(92,38),(80,60),(18,60)]),'#8a5a38',9,tex=np.where(np.mgrid[0:64,0:96][0]%6==0,-.2,.03)); c.fill(c.line([(5,40),(91,40)],2),'#c0443c')
    @prop('anchor',32,44)
    def f(c): c.part(c.rect(14,8,17,40),'#6a6876',2); c.part(c.ell(16,6,5,5)&~c.ell(16,6,2,2),'#6a6876',2); c.part(c.path([(3,28),(8,40),(16,42),(24,40),(29,28)],2.2,2.2),'#6a6876',2); c.part(c.rect(8,13,24,15),'#6a6876',2)
    @prop('bookshelf',56,72)
    def f(c):
        c.part(c.rect(1,1,54,71),'#6e4a32',5); r=np.random.RandomState(5)
        for s in range(4):
            y=5+s*16; c.fill(c.rect(4,y,51,y+13),'#2f2028'); x=5
            while x<49: w=r.randint(2,5); h=r.randint(8,12); c.part(c.rect(x,y+13-h,x+w-1,y+13),['#a8453a','#3f6a9a','#5a8a4a','#c89a3a','#7a4a8a','#d8ccb0'][r.randint(6)],2,edge=False); x+=w+(r.rand()<.15)*2
    @prop('table',56,36)
    def f(c): [c.part(c.rect(x,14,x+3,35),'#6b4a30',2) for x in(6,46)]; c.part(c.rect(1,6,54,17),'#a5743f',4); c.part(c.ell(18,7,5,3),'#e8e0d0',2); c.part(c.rect(34,1,38,8),'#c0443c',2)
    @prop('desk',56,44)
    def f(c): c.part(c.rect(1,14,54,43),'#7a5236',6); c.part(c.rect(5,20,24,38),'#8f6240',3); c.part(c.rect(31,20,50,38),'#8f6240',3); c.part(c.poly([(8,12),(26,12),(28,17),(6,17)]),'#f2e6c8',2); c.part(c.ell(42,11,3.4,3.4),'#2a2a4a',3); c.fill(c.line([(42,9),(49,0)]),'#f4f0e4')
    @prop('chair',22,34)
    def f(c): c.part(c.rect(3,2,18,20),'#8a5f3a',4); c.fill(c.rect(7,6,14,16),'#5a3a24'); c.part(c.rect(2,18,19,23),'#a5743f',2); [c.part(c.rect(x,23,x+2,33),'#6b4a30',1) for x in(3,16)]
    @prop('bed',48,60)
    def f(c): c.part(c.rect(1,4,46,58),'#7a5236',5); c.part(c.rect(4,10,43,54),'#f0ead8',6); c.part(c.rect(4,26,43,54),'#a8453a',7); c.part(c.rect(10,12,37,22),'#ffffff',4); c.fill(c.rect(4,26,43,28),'#e8b04a')
    @prop('fireplace',64,64)
    def f(c): c.part(c.rect(4,14,59,63),'#8f8580',8,tex=np.where(np.mgrid[0:64,0:64][0]%9==0,-.25,.04)); c.part(c.rect(0,9,63,16),'#6b4a30',3); c.fill(c.blob([(16,63),(16,34),(32,26),(48,34),(48,63)]),'#1c1018'); c.part(c.blob([(22,62),(24,48),(31,34),(39,47),(43,62)]),'#ff9a3a',8,amb=.25); c.fill(c.ell(32,56,5,6),'#fff2b0'); c.part(c.rect(20,2,30,9),'#d8ccb0',2); c.part(c.ell(45,5,4,5),'#5a8a9a',3)
    @prop('counter',88,44)
    def f(c): c.part(c.rect(1,14,86,43),'#8a5f3a',6,tex=np.where(np.mgrid[0:44,0:88][1]%11==0,-.25,.03)); c.part(c.rect(0,9,87,16),'#b8834c',3); c.part(c.rect(10,2,18,10),'#5a8a9a',3); c.part(c.rect(24,4,30,10),'#c0443c',3); c.part(c.ell(70,8,7,3),'#e8b84a',3)
    @prop('cauldron',44,44)
    def f(c): c.part(c.blob([(4,18),(40,18),(42,30),(32,41),(12,41),(2,30)]),'#4a4654',11); c.part(c.ell(22,18,18,5),'#6a6676',3); c.fill(c.ell(22,18,14,3),'#6ac85a'); [c.part(c.ell(x,y,2.4,2.4),'#9ae88a',2) for x,y in((17,12),(26,8),(21,4))]
    @prop('globe',32,44)
    def f(c): c.part(c.rect(8,39,24,43),'#7a5236',2); c.part(c.rect(14,30,17,40),'#c89a3a',2); c.part(c.ell(16,17,13,13),'#4a86b8',11); [c.part(c.ell(x,y,rx,ry),'#7aa85a',3,edge=False) for x,y,rx,ry in((11,13,5,4),(20,20,5,6))]; c.fill(c.path([(28,4),(31,17),(22,30)],1,1),'#e0b04a')
    @prop('telescope',52,60)
    def f(c): [c.part(c.path([(24,34),(24+d,58)],1.6,1.4),'#6b4a30',1) for d in(-12,0,12)]; c.part(c.poly([(6,36),(10,42),(48,14),(42,4)]),'#c89a3a',6); c.part(c.poly([(40,5),(46,16),(51,12),(45,1)]),'#8a5f2a',3)
    def banner(name,col):
        @prop(name,28,60)
        def f(c): c.part(c.rect(1,2,26,5),'#8a5f3a',2); c.part(c.poly([(4,5),(23,5),(23,52),(13.5,44),(4,52)]),col,7); c.part(c.ell(13.5,22,5,6),'#e8c04a',3); c.fill(c.line([(6,8),(6,46)]),'#e8c04a'); c.fill(c.line([(21,8),(21,46)]),'#e8c04a')
    banner('bannerb','#3f5f9a'); banner('bannerr','#a83a3a'); banner('bannerv','#6a4a9a')
    @prop('hay',44,34)
    def f(c): c.part(c.ell(22,18,20,15),'#dcb04a',13,tex=nz(c,3,.16)); c.part(c.ell(22,18,8,6.4)&~c.ell(22,18,6,4.6),'#a87a2a',2,edge=False)
    @prop('snowman',32,48)
    def f(c): c.part(c.ell(16,36,13,11),'#f0f6fc',10,contrast=.6); c.part(c.ell(16,17,9,9),'#f0f6fc',8,contrast=.6); c.part(c.rect(8,3,24,9),'#3a3a4a',3); [c.px(x,15,'#201828') for x in(12,20)]; c.part(c.cap(16,19,24,20,1.4),'#e8803a',1); c.part(c.path([(7,24),(16,27),(26,24)],2.4,2.4),'#c0443c',2)
    @prop('totem',32,72)
    def f(c): [ (c.part(c.rect(5,y,27,y+20),q,6),[c.fill(c.rect(x,y+6,x+3,y+9),'#201018') for x in(9,19)],c.fill(c.rect(10,y+14,21,y+15),'#201018')) for y,q in((4,'#a8683a'),(26,'#5a8a8a'),(48,'#a84a3a'))]; [c.part(c.poly([(16+s*11,8),(16+s*15,2),(16+s*11,18)]),'#e0b04a',2) for s in(-1,1)]
    @prop('bones',44,28)
    def f(c): c.part(c.ell(14,14,10,9),'#e8e0cc',8); [c.fill(c.ell(x,14,2.6,3),'#2a2028') for x in(10,18)]; c.part(c.rect(9,20,19,25),'#e8e0cc',3); c.part(c.cap(26,24,40,16,2),'#e8e0cc',2)
    # interactables
    def chest(name,op,col='#a8683a'):
        @prop(name,36,34)
        def f(c):
            c.part(c.rect(2,15,33,32),col,6); 
            if op: c.fill(c.rect(4,13,31,18),'#2a1820'); c.part(c.blob([(2,13),(3,3),(18,0),(33,3),(33,13)],5),mixc(col,'#301820',.35),5)
            else: c.part(c.blob([(1,16),(3,7),(18,4),(33,7),(34,16)],5),col,6)
            [c.part(c.rect(x,6 if not op else 15,x+3,32),'#e0b04a',1.6) for x in(5,27)]; c.part(c.rect(15,14,20,21),'#ffe08a',2)
    chest('chest',0); chest('chestopen',1); chest('chestrare',0,'#4a5a9a'); chest('chestrareopen',1,'#4a5a9a')
    @prop('inkwell',40,56)
    def f(c): c.part(c.rect(4,40,36,54),'#8f8a9c',5); c.part(c.blob([(9,41),(9,28),(16,22),(24,22),(31,28),(31,41)]),'#2f3a78',9,contrast=1.3); c.part(c.ell(20,22,6,2.4),'#e4c05a',2); c.part(c.path([(20,22),(25,10),(34,1)],1.4,3.4),'#f8f4ea',2.6); c.fill(c.line([(20,22),(33,2)]),'#b8b0c8'); c.part(c.ell(20,33,4,4),'#e4c05a',3)
    @prop('shrine',56,72)
    def f(c): c.part(c.rect(4,60,52,71),'#a8a2b4',5); c.part(c.rect(12,26,44,61),'#bab4c6',8); c.part(c.poly([(6,27),(28,8),(50,27)]),'#8f88a4',6); c.fill(c.blob([(20,58),(20,40),(28,33),(36,40),(36,58)]),'#241c40'); c.part(c.poly([(22,46),(28,43),(34,46),(34,54),(28,57),(22,54)]),'#ffe7a0',4,amb=.3); c.part(c.ell(28,8,4,4),'#e4c05a',3)
    @prop('stele',40,60)
    def f(c): c.part(c.blob([(4,58),(6,12),(20,2),(34,12),(36,58)],4),'#8a8698',11,tex=nz(c,2,.06)); [c.fill(c.line([(11,y),(11+(y*7)%16+4,y)],1),'#ffe08a') for y in range(16,50,5)]
    for i,(a) in enumerate(((-1,'mirrorA'),(1,'mirrorB'))):
        @prop(a[1],40,52)
        def f(c,s=a[0]): c.part(c.rect(14,38,26,51),'#7a7488',4); c.part(c.rect(8,47,32,51),'#7a7488',3); c.part(c.poly([(20-s*14-3,8 if s<0 else 26),(20-s*14+3,4 if s<0 else 20),(20+s*14+3,20 if s<0 else 4),(20+s*14+3,34 if s<0 else 18),(20-s*14-3,22 if s<0 else 40)]),'#d9a441',5); c.part(c.poly([(20-s*11,10 if s<0 else 25),(20+s*11,22 if s<0 else 9),(20+s*11,31 if s<0 else 18),(20-s*11,19 if s<0 else 34)]),'#c8f0ff',6,amb=.15)
    @prop('receptor',36,52)
    def f(c): c.part(c.rect(6,34,30,51),'#7a7488',5); c.part(c.poly([(18,2),(28,16),(18,34),(8,16)]),'#6a6a8a',8,contrast=1.3)
    @prop('receptoron',36,52)
    def f(c): c.part(c.rect(6,34,30,51),'#7a7488',5); c.part(c.poly([(18,2),(28,16),(18,34),(8,16)]),'#ffe07a',8,contrast=1.3,amb=.25)
    @prop('lens',36,52)
    def f(c): c.part(c.rect(10,30,26,51),'#7a7488',4); c.part(c.ell(18,17,14,14),'#d9a441',5); c.part(c.ell(18,17,10,10),'#fff2b0',8,amb=.25)
    @prop('scale',64,60)
    def f(c): c.part(c.rect(29,12,34,56),'#c89a3a',3); c.part(c.rect(18,54,46,59),'#c89a3a',3); c.part(c.cap(8,16,56,16,2),'#c89a3a',2); [ (c.fill(c.line([(x,17),(x-7,34)]),'#8a6a2a'),c.fill(c.line([(x,17),(x+7,34)]),'#8a6a2a'),c.part(c.blob([(x-10,33),(x+10,33),(x+5,41),(x-5,41)]),'#e0b85a',4)) for x in(10,54)]; c.part(c.ell(31.5,10,4,4),'#5fb8d8',3)
    for nm,on in(('pillar',0),('pillaron',1)):
        @prop(nm,28,56)
        def f(c,on=on): c.part(c.rect(3,46,25,55),'#8a8698',4); c.part(c.rect(6,8,22,47),'#a29cb0',7); c.part(c.rect(3,3,25,10),'#8a8698',3); c.part(c.ell(14,26,5,7),'#ffe07a' if on else '#3a3458',4,amb=.25*on); 
    @prop('gate',72,72)
    def f(c): [c.part(c.rect(x,2,x+11,71),'#8a8698',5) for x in(1,59)]; [c.part(c.rect(x,8,x+4,71),'#5a5668',2) for x in range(15,58,9)]; c.part(c.rect(1,2,70,11),'#a29cb0',4); c.part(c.ell(36,34,11,12),'#e4c05a',6); c.fill(c.ell(36,34,5,6),'#2a2040')
    @prop('page',20,24)
    def f(c): c.part(c.poly([(3,3),(16,1),(18,20),(5,23)]),'#fbf4dc',5,contrast=.6,amb=.1); [c.fill(c.line([(6,y+1),(14,y)]),'#6a5a9a') for y in(6,10,14)]
    @prop('sparkle',16,16)
    def f(c): c.part(c.poly([(8,0),(9.6,6.4),(16,8),(9.6,9.6),(8,16),(6.4,9.6),(0,8),(6.4,6.4)]),'#fff0a8',4,amb=.35)
    @prop('herb',22,22)
    def f(c): [c.part(c.path([(11,21),(11+d*.5,12),(11+d,5)],1.6,1.6),'#5aa85a',2) for d in(-7,0,7)]; [c.part(c.ell(11+d,5,3,3),'#f2a0c8',2) for d in(-7,0,7)]
    @prop('ore',34,28)
    def f(c): c.part(c.blob([(2,27),(5,12),(16,4),(28,9),(32,27)],3),'#6a5a58',9,contrast=1.2); [c.part(c.poly([(x-3,y),(x,y-5),(x+4,y),(x,y+3)]),'#f0b03a',2,contrast=1.4) for x,y in((11,15),(21,12),(24,21),(13,23))]
    @prop('footprint',16,12)
    def f(c): [c.fill(c.ell(x,y,2.4,1.8),'#3a2a28') for x,y in((4,4),(11,8))]
    @prop('emote_q',18,20)
    def f(c): c.part(c.blob([(1,1),(16,1),(16,13),(10,13),(8,18),(6,13),(1,13)],3),'#fffaf0',5,contrast=.4); [c.px(8+a,3+b,'#3a4aa8') for a,b in((-1,0),(0,0),(1,0),(2,1),(2,2),(1,3),(0,4),(0,5),(0,7),(-2,1))]
    @prop('emote_x',18,20)
    def f(c): c.part(c.blob([(1,1),(16,1),(16,13),(10,13),(8,18),(6,13),(1,13)],3),'#fffaf0',5,contrast=.4); c.fill(c.rect(7,3,9,8),'#c8382f'); c.fill(c.rect(7,10,9,11),'#c8382f')
    @prop('emote_t',18,20)
    def f(c): c.part(c.blob([(1,1),(16,1),(16,13),(10,13),(8,18),(6,13),(1,13)],3),'#fffaf0',5,contrast=.4); [c.fill(c.rect(x,6,x+1,7),'#4a4458') for x in(4,8,12)]
    # pack atlas (skyline by rows)
    items=sorted(PR.items(),key=lambda kv:-kv[1].height); WW=1024; x=y=rh=0; pos={}
    for k,im in items:
        if x+im.width+2>WW: x=0; y+=rh+2; rh=0
        pos[k]=[x,y,im.width,im.height]; x+=im.width+2; rh=max(rh,im.height)
    HH=1
    while HH<y+rh: HH*=2
    at=Image.new('RGBA',(WW,HH)); [at.paste(PR[k],tuple(pos[k][:2])) for k in pos]; os.makedirs(f'{A}/props',exist_ok=True); at.save(f'{A}/props/atlas.png'); json.dump({'w':WW,'h':HH,'f':pos},open(f'{A}/props/atlas.json','w')); print('props',len(pos),WW,HH)
# ---------------------------------------------------------------- VFX: 8 frames of 96px
def fx():
    o=f'{A}/fx'; os.makedirs(o,exist_ok=True); S=96; r=np.random.RandomState(9)
    def mk(name,fn,ol=False):
        fr=[]
        for i in range(8): c=C(S,S); fn(c,i/7,i); ol and c.outline(); fr.append(c.img())
        sheet(fr,8).save(f'{o}/{name}.png')
    def arc(c,cx,cy,R_,a0,a1,w,col):
        P=[]; n=22
        for k in range(n+1): a=a0+(a1-a0)*k/n; P.append((cx+math.cos(a)*R_,cy+math.sin(a)*R_*.8))
        Q=[]
        for k in range(n,-1,-1): a=a0+(a1-a0)*k/n; q=R_-w*math.sin(math.pi*k/n); Q.append((cx+math.cos(a)*q,cy+math.sin(a)*q*.8))
        c.fill(c.poly(P+Q),col)
    def slash(c,t,i):
        e=min(1,t*1.8); s=max(0,t*1.6-.6); [arc(c,44,60,46-j*3,-2.6+s*2.4,-2.6+e*3.0,(12-j*4)*(1-t*.6),q) for j,q in enumerate(('#5aa8e8','#bfe6ff','#ffffff'))]; [c.px(48+math.cos(k)*t*44,46+math.sin(k*1.7)*t*40,'#ffffff') for k in range(14)]
    mk('slash',slash)
    def pierce(c,t,i): L=min(1,t*2.2)*80; x0=max(0,t-.45)*150; [c.fill(c.poly([(6+x0,48),(6+L*.6,48-w*(1-t)),(8+L,48),(6+L*.6,48+w*(1-t))]),q) for w,q in((11,'#e8b84a'),(6,'#fff0b0'),(3,'#ffffff'))] if x0<L else 0; [c.fill(c.line([(70,48),(70+math.cos(k)*t*26,48+math.sin(k)*t*30)]),'#ffe9a0') for k in np.arange(0,6.2,.8)] if .2<t<.8 else 0
    mk('pierce',pierce)
    def impact(c,t,i):
        q=(1-t); [c.fill(c.poly([(48+math.cos(a)*(8+t*34),48+math.sin(a)*(8+t*34)),(48+math.cos(a+.16)*(4+t*20),48+math.sin(a+.16)*(4+t*20)),(48+math.cos(a-.16)*(4+t*20),48+math.sin(a-.16)*(4+t*20))]),'#fff2c0' if k%2 else '#ffb04a') for k,a in enumerate(np.arange(0,6.28,.63))]; t<.45 and c.fill(c.ell(48,48,20*q,20*q),'#ffffff')
    mk('impact',impact)
    P=[(r.rand(),r.rand(),r.rand()) for _ in range(40)]
    def fire(c,t,i):
        for a,b,s in P[:26]: x=48+(a-.5)*56*(.5+t); y=88-((t*1.3+b*.8)%1.15)*78; rr=(4+s*11)*max(0,math.sin(min(1,(t+.08)*1.1)*math.pi)); rr>1 and c.fill(c.blob([(x-rr,y+rr*.6),(x-rr*.6,y-rr*.7),(x,y-rr*1.8),(x+rr*.7,y-rr*.6),(x+rr,y+rr*.6),(x,y+rr)]),['#d8382a','#f07a2a','#ffc84a','#fff4b8'][min(3,int(s*4))])
    mk('fire',fire)
    def ice(c,t,i): g=min(1,t*2.4); br=max(0,t-.65)*3; [c.part(c.poly([(x-w+d*br*26,84-br*10*abs(d)),(x+k*g+d*br*30,84-h*g-br*20),(x+w+d*br*26,84-br*10*abs(d))]),'#9adcff',w,contrast=1.4,amb=.1) for x,w,h,k,d in((26,7,38,-6,-1),(68,7,42,6,1),(48,10,72,0,.1),(37,6,52,-3,-.6),(58,6,56,4,.6))] if t<.97 else 0; [c.px(48+(a-.5)*90*t,80-b*70*t,'#ffffff') for a,b,_ in P]
    mk('ice',ice)
    def bolt(c,t,i):
        if i in(3,7): return
        rr=np.random.RandomState(i); x=48; pts=[(x+rr.randint(-14,14),0)]; [pts.append((48+rr.randint(-16,17)*(1-y/100),y)) for y in range(12,90,13)]; [c.fill(c.line(pts,w),q) for w,q in((9,'#7a5af0'),(5,'#ffe45a'),(2,'#ffffff'))]; [c.fill(c.line([(48,86),(48+math.cos(a)*30,86+math.sin(a)*10)],2),'#ffe45a') for a in np.arange(0,6.2,.9)]
    mk('bolt',bolt)
    def wind(c,t,i): [arc(c,48,20+j*13,(16+j*5)*(.5+t*.6),t*9+j,t*9+j+3.6,5*(1-t*.5),['#bff0d0','#e8fff0','#7ad0a8'][j%3]) for j in range(6)]
    mk('wind',wind)
    def light(c,t,i): s=math.sin(t*math.pi); [c.fill(c.rect(48-w*s,0,48+w*s,90),q) for w,q in((22,'#ffe9a0'),(13,'#fff6d0'),(6,'#ffffff'))]; c.fill(c.ell(48,88,34*s,7*s),'#fff6d0'); [c.px(48+(a-.5)*70,90-((b+t)%1)*88,'#fffbe0') for a,b,_ in P]
    mk('light',light)
    def dark(c,t,i): s=math.sin(t*math.pi); [arc(c,48,48,(12+j*7)*s+2,-t*8+j*1.05,-t*8+j*1.05+4,7*s+1,['#2a1048','#6a2fb0','#b07af0'][j%3]) for j in range(5)]; c.fill(c.ell(48,48,11*s,11*s),'#12061f')
    mk('dark',dark)
    def heal(c,t,i): [ (c.fill(c.rect(48+(a-.5)*66-1,88-((b*.6+t)%1)*80-4,48+(a-.5)*66+1,88-((b*.6+t)%1)*80+4),q:='#a8ffb0' if s<.5 else '#ffffff'),c.fill(c.rect(48+(a-.5)*66-4,88-((b*.6+t)%1)*80-1,48+(a-.5)*66+4,88-((b*.6+t)%1)*80+1),q)) for a,b,s in P[:12]] if t<.95 else 0; ring=c.ell(48,86,38*t+4,9*t+1)&~c.ell(48,86,34*t+2,7*t); c.fill(ring,'#7af0a0')
    mk('heal',heal)
    def buff(c,t,i): [c.fill(c.poly([(x-7,y+9),(x,y),(x+7,y+9),(x+7,y+14),(x,y+5),(x-7,y+14)]),'#ffd060' if k%2 else '#fff0b0') for k,(x,y) in enumerate(((26,70-t*50),(48,84-t*72),(70,74-t*54)))] if t<.95 else 0
    mk('buff',buff)
    def debuff(c,t,i): [c.fill(c.poly([(x-7,y-9),(x,y),(x+7,y-9),(x+7,y-14),(x,y-5),(x-7,y-14)]),'#8a5ae0' if k%2 else '#5a8ae8') for k,(x,y) in enumerate(((26,24+t*50),(48,18+t*70),(70,26+t*50)))] if t<.95 else 0
    mk('debuff',debuff)
    def unravel(c,t,i): [c.fill(c.path([(48,48),(48+math.cos(a)*22*t,48+math.sin(a)*22*t+math.sin(t*9+a)*6),(48+math.cos(a+.5)*50*t,48+math.sin(a+.5)*46*t)],3.2*(1-t)+.6,1),'#ffd86a' if k%2 else '#ff7a5a') for k,a in enumerate(np.arange(0,6.28,.7))]; [c.fill(c.poly([(48+math.cos(a)*46*t-4,48+math.sin(a)*46*t),(48+math.cos(a)*46*t,48+math.sin(a)*46*t-5),(48+math.cos(a)*46*t+4,48+math.sin(a)*46*t),(48+math.cos(a)*46*t,48+math.sin(a)*46*t+5)]),'#ffffff') for a in np.arange(.3,6.5,.9)]; t<.35 and c.fill(c.ell(48,48,26*(1-t*2),26*(1-t*2)),'#fff6d0')
    mk('unravel',unravel)
    def insight(c,t,i):
        s=min(1,t*2); R1=40*s; c.fill(c.ell(48,48,R1,R1)&~c.ell(48,48,R1-2,R1-2),'#8ac8ff'); c.fill(c.ell(48,48,R1*.72,R1*.72)&~c.ell(48,48,R1*.72-1.5,R1*.72-1.5),'#ffffff'); [c.fill(c.line([(48+math.cos(a+t)*R1*.7,48+math.sin(a+t)*R1*.7),(48+math.cos(a+t+2.693)*R1*.7,48+math.sin(a+t+2.693)*R1*.7)]),'#ffe08a') for a in np.arange(7)*.8976]
        for a,b,q in P[:14]: c.px(48+math.cos(a*6.28+t*2)*R1*.86,48+math.sin(a*6.28+t*2)*R1*.86,'#ffffff')
    mk('insight',insight)
    def ink(c,t,i): s=min(1,t*1.8); f=1-max(0,t-.6)*2.4; [c.fill(c.ell(48+math.cos(a*6.28)*36*s*b,50+math.sin(a*6.28)*30*s*b+t*t*16,max(.8,(3+q*10)*f),max(.8,(3+q*9)*f)),'#1a1438' if q>.3 else '#4a4aa8') for a,b,q in P[:30]] if f>0 else 0
    mk('ink',ink)
    def white(c,t,i): s=math.sin(t*math.pi); [c.fill(c.poly([(48+(a-.5)*80-6*q,60-(b-.5)*70-t*24),(48+(a-.5)*80+5*q,54-(b-.5)*70-t*24),(48+(a-.5)*80+7*q,64-(b-.5)*70-t*24),(48+(a-.5)*80-4*q,70-(b-.5)*70-t*24)]),'#ffffff' if q>.4 else '#c8b8f0') for a,b,q in P[:int(30*s)+1]]; c.fill(c.ell(48,48,22*s,22*s),'#ffffff')
    mk('erase',white)
    def note(c,t,i): [ (c.fill(c.ell(x,y,4,3),q),c.fill(c.rect(x+3,y-14,x+4,y),q),c.fill(c.line([(x+4,y-14),(x+9,y-10)],2),q)) for k,(a,b,_) in enumerate(P[:8]) for x,y,q in((14+a*64,84-((b+t)%1)*70,['#ffe08a','#7ae0d0','#ffffff','#ff9ab0'][k%4]),)] if t<.96 else 0
    mk('note',note)
# ---------------------------------------------------------------- UI
def ui():
    o=f'{A}/ui'; os.makedirs(o,exist_ok=True)
    def frame(name,bg,bd,hi,al=236):
        c=C(48,48); c.a[...]=0; m=c.rect(3,3,44,44); c.a[m]=(*hx(bg),al); n=pn(3,2)[:48,:48]; c.a[m,:3]=np.clip(c.a[m,:3]+(n[m]*2.2)[:,None],0,255).astype(np.uint8)
        for a,b,q in((2,45,bd),(3,44,hi),(4,43,bd)): c.fill(c.rect(a,a,b,b)&~c.rect(a+1,a+1,b-1,b-1),q)
        c.fill(c.rect(7,7,40,40)&~c.rect(8,8,39,39),hi,110)
        for x in(4,43):
            for y in(4,43): c.fill(c.poly([(x-4,y),(x,y-4),(x+4,y),(x,y+4)]),bd); c.fill(c.poly([(x-3,y),(x,y-3),(x+3,y),(x,y+3)]),hi); c.px(x,y,'#fff8e0')
        c.img().save(f'{o}/{name}.png')
    frame('panel','#1b2140','#0c0e20','#c9a35a'); frame('paper','#efe3c6','#5a4030','#a8844a',250); frame('panelred','#3a1a28','#140810','#d86a4a')
    IC={}
    def ic(n):
        def d(f): c=C(20,20); f(c); c.outline(); IC[n]=c.img(); return f
        return d
    @ic('sword')
    def f(c): c.part(c.poly([(17,1),(18,3),(8,13),(6,11)]),'#dce8f4',2); c.part(c.line([(4,9),(10,15)],2),'#d9a441',1); c.part(c.line([(2,17),(6,13)],2),'#7a4a2a',1)
    @ic('spear')
    def f(c): c.part(c.line([(2,17),(13,6)],2),'#a06a3c',1); c.part(c.poly([(18,1),(17,8),(11,3)]),'#dce8f4',2)
    @ic('bow')
    def f(c): c.part(c.path([(4,2),(14,4),(17,16)],1.4,1.4),'#b0733c',1); c.fill(c.line([(4,2),(17,16)]),'#f0e8d8'); c.fill(c.line([(3,17),(13,7)]),'#e8d8b0')
    @ic('dagger')
    def f(c): c.part(c.poly([(15,3),(16,5),(9,12),(7,10)]),'#dce8f4',2); c.part(c.line([(5,9),(10,14)],2),'#c8453a',1); c.part(c.line([(4,15),(7,12)],2),'#5a3a2a',1)
    @ic('axe')
    def f(c): c.part(c.line([(4,17),(14,4)],2),'#a06a3c',1); c.part(c.blob([(8,2),(15,1),(18,6),(17,12),(13,8)]),'#c4d0dc',3)
    @ic('staff')
    def f(c): c.part(c.line([(3,17),(12,8)],2),'#a06a3c',1); c.part(c.ell(14,5,4,4),'#7ae0d0',3)
    @ic('fire')
    def f(c): c.part(c.blob([(3,13),(6,7),(9,1),(13,7),(17,12),(14,18),(6,18)]),'#f0692a',5); c.fill(c.ell(10,14,3,3.6),'#ffe08a')
    @ic('ice')
    def f(c): [c.fill(c.line([(10-math.cos(a)*8,10-math.sin(a)*8),(10+math.cos(a)*8,10+math.sin(a)*8)],2),'#8adcff') for a in(0,1.047,2.094)]; c.fill(c.ell(10,10,2.6,2.6),'#fff')
    @ic('bolt')
    def f(c): c.part(c.poly([(12,1),(4,11),(9,11),(6,19),(16,8),(11,8),(15,1)]),'#ffd83a',3)
    @ic('wind')
    def f(c): [c.part(c.path(p,1.4,1),'#8ae0b0',1) for p in([(2,7),(11,7),(15,3),(11,1)],[(2,11),(15,11),(18,14),(15,17)],[(2,15),(8,15),(10,18)])]
    @ic('light')
    def f(c): [c.fill(c.line([(10,10),(10+math.cos(a)*9,10+math.sin(a)*9)],1),'#ffe9a0') for a in np.arange(0,6.2,.785)]; c.part(c.ell(10,10,4.6,4.6),'#fff0a8',4,amb=.2)
    @ic('dark')
    def f(c): c.part(c.ell(10,10,8,8)&~c.ell(14,7,6.4,6.4),'#8a5ae0',4); c.px(15,6,'#fff'); c.px(13,9,'#e0c8ff')
    @ic('knot')
    def f(c): c.part(c.blob([(3,4),(10,1),(17,4),(16,12),(10,18),(4,12)]),'#d8b04a',5); c.fill(c.path([(6,6),(14,12)],1,1),'#7a4a1a'); c.fill(c.path([(14,6),(6,12)],1,1),'#7a4a1a')
    @ic('potion')
    def f(c): c.part(c.rect(8,1,11,6),'#c8d8e0',2); c.part(c.ell(10,12,6.6,6.4),'#d8453a',5); c.fill(c.rect(7,1,12,2),'#a06a3c')
    @ic('potionb')
    def f(c): c.part(c.rect(8,1,11,6),'#c8d8e0',2); c.part(c.ell(10,12,6.6,6.4),'#4a7ae8',5); c.fill(c.rect(7,1,12,2),'#a06a3c')
    @ic('herb')
    def f(c): c.part(c.blob([(10,18),(3,10),(5,3),(12,6)]),'#5aa84a',4); c.part(c.blob([(10,18),(10,8),(17,5),(16,13)]),'#7ac85a',4)
    @ic('food')
    def f(c): c.part(c.blob([(2,12),(5,5),(14,4),(18,11),(14,16),(5,16)]),'#d89a4a',5); [c.fill(c.line([(x,6),(x+2,10)]),'#8a5a24') for x in(6,10,14)]
    @ic('armor')
    def f(c): c.part(c.blob([(3,3),(8,5),(12,5),(17,3),(16,10),(14,18),(6,18),(4,10)],4),'#9ab0c8',5)
    @ic('robe')
    def f(c): c.part(c.poly([(7,2),(13,2),(18,8),(15,10),(16,18),(4,18),(5,10),(2,8)]),'#7a5ab0',5); c.fill(c.line([(10,3),(10,17)]),'#e4c05a')
    @ic('ring')
    def f(c): c.part(c.ell(10,12,6.6,6.4)&~c.ell(10,12,4,4),'#e4c05a',2); c.part(c.poly([(10,1),(14,5),(10,9),(6,5)]),'#5ad0e0',3)
    @ic('book')
    def f(c): c.part(c.poly([(3,3),(15,2),(17,15),(5,18)]),'#3f5a9a',5); c.part(c.poly([(5,16),(16,13),(17,15),(5,18)]),'#f4ead0',1); c.part(c.ell(10,8,2.4,2.4),'#e4c05a',2)
    @ic('coin')
    def f(c): c.part(c.ell(10,10,8,8),'#e8b83a',6); c.fill(c.rect(8,6,11,13),'#a87a1a')
    @ic('gem')
    def f(c): c.part(c.poly([(5,4),(14,4),(18,9),(10,18),(2,9)]),'#5ad0c0',6,contrast=1.4)
    @ic('key')
    def f(c): c.part(c.ell(6,6,4.6,4.6)&~c.ell(6,6,2,2),'#e4c05a',2); c.part(c.line([(9,9),(17,17)],2),'#e4c05a',1); c.part(c.line([(14,17),(17,14)],2),'#e4c05a',1)
    @ic('feather')
    def f(c): c.part(c.blob([(3,17),(5,8),(16,1),(15,11),(7,15)]),'#f4f0e4',4); c.fill(c.line([(2,18),(14,4)]),'#8a80a0')
    @ic('eye')
    def f(c): c.part(c.blob([(1,10),(10,4),(19,10),(10,16)]),'#fff',4,contrast=.5); c.fill(c.ell(10,10,4,4),'#3a6ad8'); c.fill(c.ell(10,10,1.8,1.8),'#101030')
    @ic('up')
    def f(c): c.part(c.poly([(10,2),(17,10),(13,10),(13,18),(7,18),(7,10),(3,10)]),'#ffb84a',4)
    @ic('down')
    def f(c): c.part(c.poly([(10,18),(17,10),(13,10),(13,2),(7,2),(7,10),(3,10)]),'#7a8ae8',4)
    @ic('poison')
    def f(c): c.part(c.blob([(10,1),(16,11),(10,18),(4,11)]),'#a05ad0',5); c.px(8,11,'#fff')
    @ic('stun')
    def f(c): [c.part(c.poly([(x,y-4),(x+1,y-1),(x+4,y),(x+1,y+1),(x,y+4),(x-1,y+1),(x-4,y),(x-1,y-1)]),'#ffe05a',2) for x,y in((6,6),(14,8),(9,14))]
    @ic('quill')
    def f(c): c.part(c.blob([(5,13),(7,6),(17,1),(14,9),(8,14)]),'#8ac8ff',4); c.fill(c.line([(2,18),(15,3)]),'#2a3a78'); c.px(2,18,'#101030')
    names=list(IC); sheet([IC[n] for n in names],8).save(f'{o}/icons.png'); json.dump(names,open(f'{o}/icons.json','w'))
if __name__=='__main__': tiles(); props(); fx(); ui()

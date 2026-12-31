"""Enemy and boss battle sprites (facing right). 2 idle frames each."""
import os, math
from px import *
R=np.random.RandomState
def eyes(c,pts,col='#ffe08a',r=1.6):
    for x,y in pts: c.fill(c.ell(x,y,r+1,r+1),'#1a0a20'); c.fill(c.ell(x,y,r,r),col); c.px(x,y,'#ffffff')
def noise(c,s,a): 
    n=gaussian_filter(R(s).rand(c.h,c.w),.8); n=(n-n.mean())/n.std(); return n*a
def blob(c,t,m,a='#fff'):
    k=t*2; c.part(c.blob([(12,74),(14,54+k),(26,38+k*1.5),(44,32+k*2),(62,40+k*1.5),(72,56+k),(76,74),(44,78)]),m,20,contrast=1.2); [c.part(c.ell(x,y+k,r,r*1.3),m,5) for x,y,r in((22,36,4),(66,30,3),(54,22,2.4))]; c.fill(c.ell(32,46+k,5,3,-.5),mixc(m,'#ffffff',.6)); eyes(c,[(50,54+k),(63,54+k)],a,2.6); c.fill(c.path([(48,66+k),(57,69+k),(66,65+k)],1.4,1.4),'#120818')
def wolf(c,t,m,a='#ffd36b',ice=0):
    n=noise(c,2,.06); k=t*1.4
    c.part(c.path([(18,48),(8,40-k),(2,28-k*2)],6,2),m,5,tex=n)
    for x,am in((26,-.2),(58,-.2),(20,0),(64,0)): c.part(c.path([(x,52),(x-3,62),(x+2,75)],5.5,3),m,4,amb=am); c.part(c.ell(x+4,76,4.4,2.4),m,2)
    c.part(c.blob([(14,46+k),(26,34+k),(50,32+k),(68,36+k),(70,52+k),(54,60+k),(28,58+k),(15,56+k)]),m,13,tex=n); c.part(c.blob([(50,30+k),(66,24+k),(76,34+k),(72,52+k),(58,56+k)]),mixc(m,'#ffffff',.18),9,tex=n)
    c.part(c.blob([(60,24+k),(72,16+k),(82,20+k),(94,30+k),(92,35+k),(78,38+k),(64,38+k)]),m,8); c.part(c.poly([(64,22+k),(64,6+k),(73,18+k)]),m,3); c.part(c.poly([(72,19+k),(76,6+k),(80,20+k)]),m,3); c.fill(c.poly([(80,34+k),(92,34+k),(84,40+k)]),'#5a1522'); [c.fill(c.poly([(x,33+k),(x+3,33+k),(x+1.5,37+k)]),'#fff') for x in(82,87)]; eyes(c,[(79,25+k)],a,1.8); c.fill(c.ell(93,30+k,2,2),'#1a1020')
    if ice: [c.part(c.poly([(x,36+k),(x+4,20-i%2*5+k),(x+8,36+k)]),'#bfeaff',3,contrast=1.3) for i,x in enumerate((22,32,42,52))]
def scarecrow(c,t,m,a='#ff9a4a'):
    k=t*1.6; c.part(c.cap(46,40,46,90,2.4),'#7a5230',2); c.part(c.cap(12,44+k,80,42-k,2.2),'#7a5230',2); c.part(c.poly([(26,38),(66,38),(72,72),(62,68),(54,76),(44,69),(34,76),(26,68),(20,72)]),m,9,tex=noise(c,4,.08)); [c.part(c.poly([(x,40),(x+d*4,54),(x+d*9,60),(x+d*2,58),(x,66)]),'#d9b45a',3) for x,d in((14,-1),(78,1))]; c.part(c.ell(47,26+k,13,13),'#c9a66a',10,tex=noise(c,5,.08)); c.part(c.blob([(26,20+k),(38,16+k),(46,-2+k),(60,4+k),(56,16+k),(70,22+k),(48,24+k)]),'#54406a',6); eyes(c,[(44,28+k),(54,28+k)],a,2); c.fill(c.line([(40,34+k),(44,37+k),(48,34+k),(52,37+k),(57,33+k)]),'#3a1a10')
def armor(c,t,m,a='#8ad8ff',cape=None,sw='#cfd8e4'):
    k=t*1.2; mt=ramp(m,6,1.3)
    if cape: c.part(c.poly([(30,32+k),(56,32+k),(50,80),(38,86),(26,80),(14,84)]),cape,9,tex=noise(c,3,.05))
    [c.part(c.cap(x,58,x+1,78,5.4,4.4),mt,5) or 0 if False else c.part(c.cap(x,58,x+1,80,5.4,4.4),mt,5) for x in(36,54)]; [c.part(c.poly([(x-5,80),(x+4,80),(x+9,87),(x-6,87)]),mt,3) for x in(37,55)]
    c.part(c.blob([(28,34+k),(46,28+k),(64,34+k),(62,52+k),(46,64+k),(31,54+k)]),mt,11,tex=noise(c,7,.05)); c.part(c.poly([(32,56),(60,56),(64,68),(46,64),(28,68)]),mt,4)
    c.part(c.poly([(74,52+k),(72,8+k),(76,0+k),(80,8+k),(79,52+k)]),sw,3,contrast=1.3); c.part(c.cap(69,53+k,84,52+k,2),'#a8843a',2); c.part(c.path([(62,38+k),(72,48+k),(76,57+k)],5,4),mt,4); [c.part(c.ell(x,36+k,8,7),mt,6) for x in(29,63)]; c.part(c.ell(27,54+k,11,14),mt,9); c.part(c.ell(27,54+k,4,5),'#b8923f',3)
    c.part(c.blob([(35,26+k),(36,10+k),(48,3+k),(60,12+k),(60,27+k),(48,31+k)]),mt,8); c.fill(c.poly([(44,15+k),(61,16+k),(61,21+k),(44,19+k)]),'#140a1c'); eyes(c,[(50,17.6+k),(57,18.4+k)],a,1); c.part(c.path([(46,5+k),(36,-1+k),(26,8+k)],4,1.5),cape or m,3)
def mushroom(c,t,m,a='#fff'):
    k=t*2; [c.part(c.ell(x,78,7,4.6),'#d9c6a0',4) for x in(34,56)]; c.part(c.blob([(30,48),(60,48),(64,68),(56,78),(34,78),(26,68)]),'#efdfc0',11); c.part(c.blob([(6,48+k),(14,26+k),(44,10+k*1.5),(74,24+k),(86,46+k),(66,54+k),(26,54+k)]),m,17,contrast=1.2); [c.part(c.ell(x,y+k,r,r*.75),'#f7ecd2',3) for x,y,r in((26,32,6),(48,22,7),(68,36,5),(44,42,4),(16,44,3))]; eyes(c,[(48,62),(60,61)],a,1.8); c.fill(c.path([(48,70),(54,68),(60,70)],1,1),'#5a2a20')
def plant(c,t,m,a='#fff27a'):
    k=t*2; [c.part(c.path([(44,84),(44+s*18,70-k*s),(44+s*34,78),(44+s*(38+k),58)],4,1.4),m,3) for s in(-1,1)]; c.part(c.path([(44,86),(38,66),(46,50),(44,34)],5,4),m,4); [c.part(c.blob([(44,74),(44+s*14,60),(44+s*30,62),(44+s*20,74)]),mixc(m,'#b8d050',.3),5) for s in(-1,1)]
    for i in range(7): an=i/7*6.28+t*.12; c.part(c.ell(48+math.cos(an)*17,28+math.sin(an)*15+k,9,6,an),'#d0507a',5)
    c.part(c.ell(49,28+k,13,12),'#7a2f55',10); c.fill(c.blob([(42,26+k),(62,22+k),(62,36+k),(46,37+k)]),'#2a0a1c'); [c.fill(c.poly([(x,24+k),(x+3,24+k),(x+1,29+k)]),'#fff4d8') for x in(46,51,56)]; [c.fill(c.poly([(x,36+k),(x+3,36+k),(x+1,31+k)]),'#fff4d8') for x in(48,54)]; eyes(c,[(47,19+k),(56,17+k)],a,1.4)
def moth(c,t,m,a='#ff7a9a'):
    f=(1 if t else -1)*5
    for s in(-1,1): c.part(c.blob([(46,42),(46+s*20,10-f),(46+s*42,14-f*1.4),(46+s*38,38),(46+s*14,48)]),m,12,tex=noise(c,1,.05)); c.part(c.blob([(46,46),(46+s*28,46),(46+s*32,64+f*.6),(46+s*14,68+f*.5)]),mixc(m,'#301840',.25),9); c.part(c.ell(46+s*27,25-f*.8,7,7),'#f2e2b0',4); c.fill(c.ell(46+s*27,25-f*.8,3.4,3.4),'#2a1430'); c.part(c.path([(46+s*3,30),(46+s*8,18),(46+s*15,13)],1.2,.6),'#e8d8b8',1)
    c.part(c.path([(46,34),(46,52),(47,70)],6,2.6),'#cbb79a',5,tex=noise(c,2,.1)); c.part(c.ell(46,32,7,6),'#e8dcc4',5); eyes(c,[(43,32),(50,32)],a,1.8)
def golem(c,t,m,a='#7affd0',gem=None):
    k=t*1.4; n=noise(c,9,.09)
    [c.part(c.blob([(x-9,64),(x+9,64),(x+11,86),(x-10,86)]),m,7,tex=n) for x in(34,60)]; c.part(c.blob([(8,44+k),(20,38+k),(26,56+k),(22,76+k),(6,76+k),(2,58+k)]),m,8,tex=n,amb=-.06)
    c.part(c.blob([(16,36+k),(34,20+k),(62,20+k),(80,36+k),(74,62+k),(48,70+k),(24,62+k)]),m,17,tex=n); c.part(c.blob([(70,40+k),(86,38+k),(94,56+k),(92,78+k),(76,80+k),(72,60+k)]),m,8,tex=n); c.part(c.blob([(36,26+k),(38,8+k),(52,3+k),(66,10+k),(66,28+k),(50,33+k)]),m,9,tex=n)
    c.fill(c.poly([(48,15+k),(66,15+k),(66,20+k),(48,19+k)]),'#120a18'); eyes(c,[(53,17+k),(61,17.5+k)],a,1.3)
    if gem: [c.part(c.poly([(x-4,y+k),(x+h*.2,y-h+k),(x+5,y+k)]),gem,3,contrast=1.4) for x,y,h in((24,34,16),(33,26,20),(72,34,14),(16,46,10),(84,44,12))]; c.part(c.poly([(48,40+k),(56,48+k),(48,58+k),(40,48+k)]),gem,5,contrast=1.4)
    else: [c.part(c.ell(x,y+k,r,r*.6),'#6a9a45',3) for x,y,r in((28,30,9),(66,28,8),(50,5,9),(12,42,7),(84,40,6))]; c.fill(c.path([(42,40+k),(48,50+k),(44,60+k)],1,1),'#1a1a20')
def crab(c,t,m,a='#fff'):
    k=t*1.5; [c.part(c.path([(48+s*20,62),(48+s*(34+i*3),58+i*7),(48+s*(36+i*2),74+i*4)],3,1.4),m,2.5,amb=-.1) for s in(-1,1) for i in range(3)]; c.part(c.blob([(18,58+k),(30,42+k),(48,37+k),(68,42+k),(80,58+k),(66,74+k),(32,74+k)]),m,16,contrast=1.15,tex=noise(c,3,.04))
    for s,y in((-1,34),(1,28-k*2)): X=48+s*36; c.part(c.path([(48+s*26,54),(48+s*38,50),(X,y+8)],4,4),m,4); c.part(c.blob([(X-10,y+4),(X-8,y-10),(X,y-4),(X+8,y-14),(X+11,y+3),(X,y+13)]),m,7,contrast=1.2)
    [ (c.part(c.cap(x,44+k,x+1,32+k,1.6),m,1.5),eyes(c,[(x+1,30+k)],a,2.4)) for x in(42,58)]; c.fill(c.path([(42,60+k),(50,63+k),(58,59+k)],1,1),'#4a1420'); [c.part(c.ell(x,y+k,3,2),mixc(m,'#ffffff',.4),2,edge=False) for x,y in((34,50),(62,48),(48,46))]
def jelly(c,t,m,a='#fff6b0'):
    k=t*2.5; [c.part(c.path([(24+i*8,44),(20+i*8+(i%2)*5,60+k),(26+i*8-(i%2)*4,78+k),(22+i*8,88-i%3*6)],2.2,.7),mixc(m,'#ffffff',.2 if i%2 else 0),2,amb=-.05) for i in range(6)]; c.part(c.blob([(12,46-k),(14,24-k*.5),(44,6),(74,24-k*.5),(76,46-k),(62,50),(44,46),(26,50)]),m,20,contrast=1.2,amb=.05); c.part(c.ell(45,30,11,11),a,8,amb=.2); c.fill(c.ell(30,20,6,3,-.6),mixc(m,'#ffffff',.7)); eyes(c,[(52,38),(63,37)],'#ffffff',1.8)
def bird(c,t,m,a='#ffc83a',owl=0):
    f=(1 if t else -1)*6; c.part(c.blob([(30,40),(12,24-f),(0,28-f*2),(6,46-f*.4),(28,56)]),mixc(m,'#203040',.18),8); c.part(c.poly([(24,54),(8,66),(12,72),(34,64)]),m,4)
    c.part(c.blob([(26,44),(42,32),(62,36),(66,52),(52,68),(32,64)]),m,13,tex=noise(c,3,.06)); c.part(c.blob([(46,40),(34,14-f),(22,-2-f*1.6),(48,8-f),(62,36)]),m,9,tex=noise(c,4,.06)); 
    if owl: c.part(c.ell(64,32,15,14),m,11); c.part(c.ell(69,33,10,9),'#fdf8ee',7); [c.part(c.poly([(x,22),(x+3,10),(x+8,20)]),m,3) for x in(52,68)]; eyes(c,[(65,32),(74,32)],a,3); c.part(c.poly([(68,36),(73,36),(71,42)]),'#e0a030',2)
    else: c.part(c.ell(66,32,10,9),m,8); c.part(c.poly([(74,28),(90,34),(74,37)]),'#e8a02c',3); eyes(c,[(69,30)],a,1.8)
    [c.part(c.path([(x,66),(x+2,76),(x+7,78)],1.4,1),'#d9902c',1) for x in(42,50)]
def ghost(c,t,m,a='#b6ffe6',pir=0):
    k=t*2; c.part(c.blob([(22,38+k),(32,16+k),(50,10+k),(66,22+k),(70,46+k),(76,70),(66,66),(60,82),(50,70),(40,86),(34,70),(20,80),(22,60)]),m,16,contrast=1.1); [c.part(c.path([(48+s*18,42+k),(48+s*30,38+k),(48+s*36,46+k*2)],5,2.4),m,4) for s in(-1,1)]; eyes(c,[(48,32+k),(61,32+k)],a,3); c.fill(c.ell(55,45+k,4,6),'#141024')
    if pir: c.part(c.blob([(18,20+k),(32,6+k),(50,0+k),(66,6+k),(80,18+k),(50,17+k)]),'#40304a',6); c.fill(c.ell(50,9+k,3,3),'#f0e8d8'); c.part(c.path([(84,46+k),(92,30),(88,14)],2.6,1),'#cfd8e4',2); c.part(c.cap(80,46+k,88,48+k,1.4),'#c89a3a',1)
def crystal(c,t,m,a='#fff'):
    k=t*2; [c.part(c.poly([(x-w,y+k*q),(x,y-h+k*q),(x+w,y+k*q),(x,y+h*.45+k*q)]),m,6,contrast=1.4,amb=am) for x,y,w,h,am,q in((16,44,6,20,-.1,-1),(78,40,6,22,-.1,1),(30,62,7,18,-.05,1),(66,64,7,18,-.05,-1),(47,46,17,42,0,.5))]; eyes(c,[(43,42+k*.5),(54,42+k*.5)],a,2.4); c.fill(c.line([(47,8),(47,62)]),mixc(m,'#ffffff',.6),110)
def scorpion(c,t,m,a='#ff8a4a'):
    k=t*2; pts=[(22,58),(10,48),(8,32),(18,18),(34,14-k),(48,20-k)]; [c.part(c.ell(x,y,7-i*.6,6.4-i*.5),m,5) for i,(x,y) in enumerate(spline(pts,False,2))]; c.part(c.path([(48,20-k),(60,18-k),(64,30-k)],4,.8),'#f0c070',2.5); [c.part(c.path([(34+i*9,62),(28+i*10,72),(32+i*10,84)],2.6,1.2),m,2) for i in range(4)]; c.part(c.blob([(20,60),(34,48),(58,48),(72,58),(64,70),(32,72)]),m,12,contrast=1.2); [c.tint(c.path([(x,49),(x+3,60),(x,70)],.6,.6),'#1a0a18',.4) for x in(36,46,56)]
    [ (c.part(c.path([(66,60+d),(80,56+d),(84,48+d)],3.6,3),m,3),c.part(c.blob([(78,48+d),(82,36+d),(87,42+d),(94,34+d),(95,48+d),(86,54+d)]),m,5)) for d in(-4,10-k)]; eyes(c,[(64,56),(70,58)],a,1.6)
def serpent(c,t,m,a='#ffe06a'):
    k=t*1.5; c.part(c.path([(6,82),(24,74),(40,84),(60,80),(72,70),(56,60),(34,62)],5,10),m,8,tex=noise(c,3,.05)); c.part(c.path([(34,62),(26,44),(40,28+k),(58,24+k)],10,8),m,8,tex=noise(c,3,.05)); c.part(c.path([(40,60),(33,45),(44,32+k)],4,4),mixc(m,'#fff0c8',.55),4,edge=False); c.part(c.blob([(44,18+k),(60,10+k),(80,18+k),(88,28+k),(74,34+k),(54,36+k)]),m,9); c.fill(c.poly([(70,29+k),(88,28+k),(76,36+k)]),'#6a1a2a'); [c.fill(c.poly([(x,28+k),(x+3,28+k),(x+2,35+k)]),'#fff') for x in(74,82)]; c.fill(c.line([(86,30+k),(94,33+k),(97,31+k)]),'#e0405a'); eyes(c,[(66,20+k)],a,2.2); [c.part(c.poly([(x,y+k),(x-6,y-9+k),(x+5,y-4+k)]),'#c8703a',3) for x,y in((50,18),(42,28),(34,40))]
def mummy(c,t,m,a='#8affc0'):
    k=t*1.2; n=np.where((np.mgrid[0:c.h,0:c.w][0]+np.mgrid[0:c.h,0:c.w][1]//4)%5==0,-.22,0.02); [c.part(c.cap(x,58,x+2,84,6,5),m,6,tex=n) for x in(38,54)]; c.part(c.blob([(30,32+k),(62,32+k),(60,62),(34,62)]),m,12,tex=n); c.part(c.path([(34,38+k),(22,52),(26,64)],5.5,4),m,5,tex=n); c.part(c.path([(60,38+k),(76,40+k),(86,34+k*2)],5.5,4),m,5,tex=n); c.part(c.path([(86,40),(90,54),(86,66)],1.8,1),m,2); c.part(c.ell(48,20+k,12,13),m,10,tex=n); c.fill(c.poly([(44,17+k),(60,16+k),(60,22+k),(45,23+k)]),'#160c18'); eyes(c,[(49,19.5+k),(56,19+k)],a,1.5); c.part(c.poly([(36,12+k),(48,0+k),(61,11+k),(48,9+k)]),'#c8963a',3); c.part(c.poly([(78,42+k),(94,40+k),(94,56+k),(79,57+k)]),'#eadfb8',4)
def whirl(c,t,m,a='#fff'):
    for i in range(7): w=10+i*5.2; y=84-i*11; x=46+math.sin(i*1.3+t*1.6)*4; c.part(c.ell(x,y,w,6+i*.5,.08*(-1)**i),m,5,amb=.02*i,contrast=1.1); c.tint(c.path([(x-w+3,y),(x,y+4),(x+w-3,y)],.8,.8),'#fff',.35)
    eyes(c,[(42,30),(58,29)],a,3.2); c.fill(c.path([(43,42),(51,46),(60,40)],1.6,1.6),'#3a2018')
def book(c,t,m,a='#ffd86a',pg='#f3e9cc'):
    f=(1 if t else -1)*4
    for s in(-1,1): c.part(c.blob([(48,54),(48+s*20,38-f),(48+s*44,34-f*2),(48+s*46,62-f),(48+s*22,68-f*.5),(48,76)]),m,9); c.part(c.blob([(48,50),(48+s*20,35-f),(48+s*41,32-f*2),(48+s*42,56-f),(48+s*20,63-f*.5),(48,70)]),pg,9,contrast=.8); [c.fill(c.line([(48+s*9,51+i*5-f*.3),(48+s*34,43+i*5-f*1.4)]),'#7a6a5a',150) for i in range(4)]
    [c.fill(c.poly([(x,49+(abs(x-48))*-.3),(x+4,48-(abs(x-48))*.3),(x+2,57-(abs(x-48))*.3)]),'#ffffff') for x in range(26,70,7)]; eyes(c,[(36,28-f),(60,28-f)],a,4); c.part(c.path([(48,68),(54,80),(50,90)],2.4,1.4),'#c03a4a',2)
def wisp(c,t,m,a='#fff'):
    k=t*2; c.part(c.blob([(30,56),(22,38+k),(34,28),(34,8+k),(48,18),(58,2+k*2),(62,24),(76,34+k),(68,58),(50,70)]),m,17,contrast=1.3,amb=.05); c.part(c.blob([(38,54),(36,40),(48,28+k),(60,40),(60,54),(49,62)]),mixc(m,'#ffffff',.65),11,amb=.15,edge=False); eyes(c,[(43,46),(55,46)],a,2.4); [c.part(c.ell(x,y-k,2.4,2.4),m,2) for x,y in((16,24),(80,18),(24,72),(72,74))]
def candle(c,t,m,a='#ffb84a'):
    k=t*2; c.part(c.poly([(26,84),(68,84),(60,74),(34,74)]),'#c0923a',6); c.part(c.cap(47,56,47,76,4),'#c0923a',4); [c.part(c.path([(47,62),(47+s*20,64),(47+s*28,48)],2.6,2.6),'#c0923a',2.5) for s in(-1,1)]
    for x,y,h in((19,46,20),(47,54,30),(75,46,20)): c.part(c.rect(x-6,y-h,x+6,y),'#f0e4cc',6); c.part(c.ell(x-5,y-h+5,2.4,5),'#fbf2dc',2); c.part(c.blob([(x-6,y-h-2),(x-3,y-h-12),(x+1,y-h-22-k*(1 if x!=47 else -1)),(x+6,y-h-10),(x+5,y-h-1)]),m,6,contrast=1.3,amb=.1); c.fill(c.ell(x,y-h-5,2.4,4),'#fff6c8')
    eyes(c,[(43,38),(52,38)],a,2); c.fill(c.path([(43,46),(48,48),(52,45)],1,1),'#4a2018')
def bat(c,t,m,a='#ff5a6a',big=0):
    f=(1 if t else -1)*7
    for s in(-1,1): c.part(c.poly([(47+s*6,40),(47+s*18,18-f),(47+s*46,16-f*1.6),(47+s*40,34-f*.5),(47+s*42,50-f),(47+s*30,44),(47+s*24,56-f*.4),(47+s*16,48),(47+s*8,56)]),mixc(m,'#180a20',.2),8); [c.tint(c.path([(47+s*18,18-f),(47+s*(22+i*9),34-f*.6),(47+s*(24+i*9),48-f*.6)],.6,.6),'#100818',.4) for i in range(2)]
    c.part(c.blob([(36,36),(47,28),(58,36),(58,56),(47,66),(36,56)]),m,10,tex=noise(c,2,.08)); [c.part(c.poly([(x-5,34),(x-2+(x-47)*.2,14),(x+5,32)]),m,3) for x in(38,56)]; eyes(c,[(43,42),(53,42)],a,2.4); c.fill(c.rect(42,49,54,52),'#2a0a18'); [c.fill(c.poly([(x,49),(x+3,49),(x+1,54)]),'#fff') for x in(43,50)]
    if big: [c.part(c.path([(47+s*5,62),(47+s*8,76),(47+s*14,80)],4,2),m,3) for s in(-1,1)]; [c.part(c.path([(47+s*8,30),(47+s*18,22),(47+s*14,10)],3,1),'#d8ccb8',2) for s in(-1,1)]
def spider(c,t,m,a='#ff6a3a'):
    k=t*2; [c.part(c.path([(46+s*10,58),(46+s*(24+i*6),36+i*8-k*(i%2)),(46+s*(30+i*5),80+i*2-(i==3)*10)],2.6,1.2),m,2) for s in(-1,1) for i in range(4)]; c.part(c.ell(38,50+k,19,16),m,13,contrast=1.3); 
    for i in range(10): an=i*.628+t*.3; c.part(c.rect(38+math.cos(an)*11-1.5,49+k+math.sin(an)*10-1.5,38+math.cos(an)*11+1.5,49+k+math.sin(an)*10+1.5),'#e0b24a',2)
    c.part(c.ell(38,50+k,7,6.5),'#e0b24a',5); c.fill(c.ell(38,50+k,2.4,2.4),'#3a2010'); c.part(c.ell(62,58+k,11,10),m,8,contrast=1.3); eyes(c,[(60,55+k),(68,56+k)],a,2.4); eyes(c,[(64,63+k)],a,1.2); [c.part(c.path([(66+d,66+k),(70+d,74+k)],2,.8),'#d8dce4',2) for d in(-4,3)]
def mole(c,t,m,a='#fff'):
    k=t*1.4; c.part(c.blob([(14,82),(16,54+k),(34,36+k),(58,36+k),(74,56+k),(76,82)]),m,18,tex=noise(c,4,.09)); c.part(c.blob([(58,50+k),(78,54+k),(90,60+k),(76,68+k),(60,66+k)]),mixc(m,'#ffcfb0',.4),7); c.part(c.ell(90,59+k,4,3.6),'#e0607a',3); eyes(c,[(62,50+k)],a,1.8); c.part(c.blob([(28,40+k),(34,24+k),(52,20+k),(68,30+k),(70,42+k),(48,38+k)]),'#d9a23a',8); c.part(c.ell(63,31+k,5.5,5.5),'#fff6c0',4,amb=.3); [ (c.part(c.path([(x,66),(x+9,72)],6,6),m,5),[c.part(c.path([(x+10,69+i*4),(x+20,71+i*5)],1.8,.7),'#efe6d2',1.5) for i in range(3)]) for x in(34,64)]
def hand(c,t,m,a='#6a4ad8'):
    k=t*2; c.part(c.path([(40,92),(42,76),(44,62)],11,10),m,9); c.part(c.blob([(28,64),(28,42+k),(44,36+k),(62,42+k),(64,60),(48,72)]),m,14); [c.part(c.path([(x,46+k),(x+dx,28+k+abs(i-1.5)*3),(x+dx*1.6,12+k*(1+i%2)+abs(i-1.5)*5)],4.6,2.6),m,4) for i,(x,dx) in enumerate(((31,-6),(41,-1),(51,4),(60,9)))]; c.part(c.path([(60,58),(74,54),(82,44+k)],5,3),m,4); c.fill(c.blob([(36,54),(47,46),(59,54),(47,62)]),'#fff'); c.fill(c.ell(48,54,5,5),a); c.fill(c.ell(48,54,2.2,2.2),'#120820')
def mask(c,t,m,a='#120820'):
    k=t*2; c.part(c.blob([(22,40),(70,38),(78,88),(62,78),(52,90),(40,78),(26,92),(14,84)]),'#4a4468',14,tex=noise(c,3,.05)); c.part(c.blob([(26,30+k),(34,10+k),(50,4+k),(66,12+k),(70,34+k),(60,54+k),(48,60+k),(36,52+k)]),m,18,contrast=.9); c.fill(c.blob([(35,30+k),(42,25+k),(47,31+k),(41,34+k)]),a); c.fill(c.blob([(53,31+k),(59,25+k),(65,30+k),(59,34+k)]),a); c.fill(c.path([(41,35+k),(40,46+k)],1,.6),'#6a5ad0'); c.tint(c.path([(50,6+k),(54,18+k),(50,28+k),(56,40+k)],.7,.7),'#201038',.7); [c.part(c.path([(48+s*24,56),(48+s*34,62),(48+s*38,52-k)],3.4,1.4),m,3) for s in(-1,1)]
E={ # name:(fn,args)
'inkdrop':(blob,('#3a3f7a','#ffe08a')),'fieldwolf':(wolf,('#8a7458','#ffd36b')),'scarecrow':(scarecrow,('#a8603a',)),'rustarmor':(armor,('#9a7a68','#ff9a5a','#7a3a32')),
'toxcap':(mushroom,('#8a4aa8',)),'vinemaw':(plant,('#4a8a48',)),'shademoth':(moth,('#5a5a8a',)),'mossgolem':(golem,('#7a7e78','#d8ff7a')),
'clawcrab':(crab,('#c8553a',)),'lampjelly':(jelly,('#5a8ad8','#ffe68a')),'gull':(bird,('#dfe6ee',)),'wrecker':(ghost,('#5a9a9a','#d6ffe6',1)),
'frostwolf':(wolf,('#a8c4dc','#6ad8ff',1)),'icegolem':(golem,('#8ab4d8','#ffffff','#d0f4ff')),'snowowl':(bird,('#d8dde8','#ffc83a',1)),'icicle':(crystal,('#7ac8f0',)),
'scorpion':(scorpion,('#b0683a',)),'sandsnake':(serpent,('#d0a050',)),'mummy':(mummy,('#d8c8a0',)),'dustdevil':(whirl,('#d8b070',)),
'wingbook':(book,('#8a3a4a',)),'inkwisp':(wisp,('#5a6ae0',)),'candelabra':(candle,('#ff9a3a',)),'gargoyle':(bat,('#8a8a9a','#ffd34a',1)),
'cavebat':(bat,('#6a4a5a',)),'oregolem':(golem,('#6a5a58','#ffb04a','#f0a03a')),'gearspider':(spider,('#7a8a9a',)),'lampmole':(mole,('#6a5040',)),
'whitehand':(hand,('#e8e4f0',)),'erasedknight':(armor,('#e6e4ee','#b06aff','#b8b0d0','#f4f2fa')),'lettereater':(moth,('#d8d4e4','#8a5aff')),'blankface':(mask,('#f2eff6',)),
}
# ---------------- bosses 176x152
def b_oath(c,t):
    k=t*1.6; mt=ramp('#6f7f9c',6,1.35); gd='#d9a441'; c.part(c.poly([(56,48+k),(112,46+k),(104,140),(84,132),(62,146),(40,136),(22,144)]),'#7a2230',20,tex=noise(c,3,.05)); c.part(c.cap(30,150,18,4,2.4),'#6a4a30',2); c.part(c.blob([(19,8),(50,4+k),(62,18+k*2),(48,30),(24,34)]),'#a8323c',9); c.part(c.ell(38,19,6,6),gd,4)
    [ (c.part(c.path([(x,96),(x+3,114),(x+2,136)],12,9),mt,9),c.part(c.poly([(x-10,134),(x+10,134),(x+20,150),(x-12,150)]),mt,5),c.part(c.ell(x+3,114,8,8),gd,5)) for x in(66,102)]
    c.part(c.blob([(48,56+k),(84,42+k),(120,54+k),(116,86+k),(86,108+k),(54,92+k)]),mt,20,tex=noise(c,7,.05)); c.part(c.poly([(54,92),(114,90),(122,114),(86,104),(46,116)]),mt,7); c.part(c.path([(60,64+k),(84,78+k),(108,62+k)],2.4,2.4),gd,2); c.part(c.ell(84,78+k,7,8),'#7ad8ff',5,amb=.2)
    c.part(c.poly([(140,96+k),(134,20+k),(141,2+k),(149,20+k),(148,94+k)]),'#c8d4e4',5,contrast=1.4); c.fill(c.line([(141,10+k),(144,92+k)]),'#7ac8ff'); c.part(c.cap(128,97+k,160,94+k,3.6),gd,3); c.part(c.path([(116,64+k),(136,80+k),(144,104+k)],10,7),mt,8); c.part(c.path([(52,64+k),(38,84+k),(34,102+k)],10,7),mt,8); [ (c.part(c.blob([(x-17,58+k),(x-8,42+k),(x+8,40+k),(x+18,56+k),(x,70+k)]),mt,11),c.part(c.poly([(x-4,42+k),(x+d*12,24+k),(x+7,42+k)]),gd,4)) for x,d in((50,-1),(118,1))]
    c.part(c.blob([(66,44+k),(66,20+k),(86,8+k),(106,20+k),(106,44+k),(86,54+k)]),mt,13); c.fill(c.poly([(80,26+k),(107,27+k),(107,34+k),(80,32+k)]),'#0c0614'); eyes(c,[(88,29+k),(100,30+k)],'#7ad8ff',2); c.fill(c.line([(94,34+k),(94,50+k)],1),'#20283c'); [c.part(c.path([(86+s*16,20+k),(86+s*32,12+k),(86+s*34,-2+k)],5,1.4),gd,4) for s in(-1,1)]
def b_root(c,t):
    k=t*2; n=noise(c,4,.1); [c.part(c.path([(88,120),(88+s*(30+i*12),126+i*6),(88+s*(50+i*16),110+i*14-k),(88+s*(60+i*14),140+i*5)],9,2.4),'#6a4a34',7,tex=n) for s in(-1,1) for i in range(3)]; [c.part(c.ell(x,y+k*.5,r,r*.8),'#4a7a3a',12,tex=noise(c,x,.16)) for x,y,r in((44,34,30),(132,32,30),(88,18,36),(62,16,24),(116,14,24))]; c.part(c.blob([(58,48),(118,48),(112,80),(124,128),(88,142),(52,128),(64,82)]),'#7a5840',24,tex=n); 
    c.part(c.blob([(66,60+k),(88,48+k),(110,60+k),(108,86+k),(88,100+k),(68,86+k)]),'#b89870',18,tex=noise(c,8,.06)); eyes(c,[(79,72+k),(98,72+k)],'#ffcf5a',4); c.fill(c.path([(78,88+k),(88,84+k),(100,89+k)],2,1.4),'#2a1410'); c.fill(c.path([(79,78+k),(78,92+k)],1.4,.8),'#e0a030'); [c.part(c.path([(88+s*28,84),(88+s*50,66+k),(88+s*66,80+k*2),(88+s*(74),64+k*2)],9,3),'#6a4a34',7,tex=n) for s in(-1,1)]; [c.part(c.ell(x,y,4,4),'#ff8aa8',3) for x,y in((36,30),(60,8),(104,8),(140,26),(120,42),(50,46))]; [c.part(c.ell(x,y,3,3),'#fff2a0',3,amb=.3) for x,y in((78,20),(98,30),(150,40),(26,44))]
def b_kraken(c,t):
    k=t*2; m='#8a3f6a'
    for i,(x,y,x2,y2,d) in enumerate(((60,110,14,70,1),(70,120,34,126,-1),(110,112,160,66,-1),(104,122,146,132,1),(80,124,60,146,1),(98,124,112,146,-1))): c.part(c.path([(x,y),((x+x2)/2,y2+18*d),(x2,y2),(x2+d*12,y2-16+k*d),(x2+d*2,y2-24+k*d)],10,2.6),m,8,amb=-.08 if i>3 else 0); [c.part(c.ell(x+(x2-x)*q,y+(y2-y)*q+9*d*q+3,2.6,2.2),'#f0b8b0',2) for q in(.35,.55,.75,.92)]
    c.part(c.blob([(50,96),(48,60+k),(62,24+k),(88,4+k),(114,24+k),(126,60+k),(124,96),(88,118)]),m,32,contrast=1.15,tex=noise(c,3,.04)); [c.part(c.ell(x,y+k,r,r*.8),'#b0608a',3,edge=False) for x,y,r in((72,30,5),(98,22,6),(84,46,4),(112,44,5),(64,54,4))]
    [(c.part(c.ell(x,76+k,12,13),'#f4d870',8),c.fill(c.ell(x+2,76+k,3,10),'#1a0a18'),c.fill(c.poly([(x-15,58+k),(x+15,58+k+(8 if x<90 else -6)),(x+15,70+k-(0 if x<90 else 6)),(x-15,64+k)])&c.ell(x,76+k,13,14),m)) for x in(72,104)]
    c.part(c.blob([(78,98+k),(88,92+k),(98,98+k),(88,110+k)]),'#e0a83a',6); [c.part(c.poly([(x-9,y-12+k*d),(x+9,y-10+k*d),(x+8,y+12+k*d),(x-10,y+10+k*d)]),'#f3e6c4',6) or 0 if False else (c.part(c.poly([(x-9,y-12+k*d),(x+9,y-10+k*d),(x+8,y+12+k*d),(x-10,y+10+k*d)]),'#f3e6c4',6),[c.fill(c.line([(x-6,y-6+j*5+k*d),(x+5,y-5+j*5+k*d)]),'#8a6a4a') for j in range(4)]) for x,y,d in((18,40,1),(160,38,-1))]; c.part(c.poly([(64,20+k),(68,2+k),(78,12+k),(88,-4+k),(98,12+k),(108,2+k),(112,20+k)]),'#e8b84a',6)
def b_stag(c,t):
    k=t*1.6; m='#c8d8ea'; n=noise(c,5,.07); [c.part(c.path([(x,96),(x-4,120),(x+3,146)],10,4.5),m,7,tex=n,amb=a) for x,a in((52,-.2),(112,-.2),(38,0),(126,0))]; [c.part(c.poly([(x-6,142),(x+6,142),(x+8,151),(x-7,151)]),'#4a5a78',3) for x in(41,55,115,129)]; c.part(c.blob([(26,76+k),(48,58+k),(92,56+k),(128,56+k),(138,84+k),(112,106+k),(52,106+k),(28,98+k)]),m,25,tex=n); c.part(c.blob([(100,50+k),(126,38+k),(146,60+k),(142,98+k),(124,116+k),(106,92+k)]),'#f2f6fb',14,tex=noise(c,6,.13)); 
    c.part(c.blob([(118,40+k),(132,30+k),(150,34+k),(168,52+k),(164,60+k),(146,62+k),(124,60+k)]),m,12); eyes(c,[(144,44+k)],'#6ae0ff',2.8); c.fill(c.ell(166,54+k,3,2.6),'#30405c')
    for s,bx in((-1,122),(1,138)): c.part(c.path([(bx,34+k),(bx+s*14,18+k),(bx+s*10-8,2+k)],4.4,1.6),'#8fd8ff',4,contrast=1.4); [c.part(c.path([(bx+s*q*14,34-q*18+k),(bx+s*(q*14+16),22-q*24+k),(bx+s*(q*14+18),6-q*18+k)],3.2,1),'#8fd8ff',3,contrast=1.4) for q in(.45,.9)]
    [c.part(c.poly([(x-5,y+k),(x+1,y-h+k),(x+7,y+k)]),'#a8e6ff',4,contrast=1.4) for x,y,h in((40,66,22),(56,60,30),(74,58,26),(92,58,20))]; c.part(c.path([(28,82+k),(12,86),(8,104+k)],8,2),'#f2f6fb',6,tex=n)
def b_sphinx(c,t):
    k=t*1.2; m='#d8ac5a'; n=noise(c,5,.05); c.part(c.blob([(12,142),(14,104),(44,88),(96,86),(120,110),(120,144)]),m,24,tex=n); c.part(c.path([(18,130),(4,112),(14,94-k*2)],5,3),m,4); [c.part(c.path([(x,120),(x+22,138),(x+44,144)],11,8),m,9,tex=n) for x in(76,98)]; [c.fill(c.line([(x+i*5,140),(x+i*5+2,150)]),'#5a3a1c') for x in(124,146) for i in range(3)]
    c.part(c.blob([(70,96),(66,40+k),(82,12+k),(108,4+k),(134,12+k),(148,42+k),(142,96),(122,106),(90,106)]),'#2f5f9a',22,tex=np.where(np.mgrid[0:c.h,0:c.w][0]%10<4,.22,-.06)); c.part(c.blob([(88,34+k),(108,22+k),(128,34+k),(127,62+k),(108,80+k),(89,62+k)]),'#e8c07a',20); eyes(c,[(99,48+k),(118,48+k)],'#7affe0',3); [c.fill(c.path([(x-7,42+k),(x,40+k),(x+7,43+k)],1.2,1),'#3a2010') for x in(99,118)]; c.fill(c.path([(100,66+k),(108,67+k),(117,65+k)],1.4,1.2),'#7a3020'); c.part(c.cap(108,78+k,108,94+k,4,3),'#2f5f9a',3); c.part(c.path([(108,20+k),(110,6+k),(122,-2+k)],4,2.4),'#f0c040',3)
    X,Y=36,46-k*2; c.part(c.rect(X-18,Y-32,X+18,Y-27),'#c08a30',3); c.part(c.rect(X-18,Y+27,X+18,Y+32),'#c08a30',3); c.part(c.poly([(X-14,Y-27),(X+14,Y-27),(X+2,Y),(X+14,Y+27),(X-14,Y+27),(X-2,Y)]),'#a8d8e8',8,contrast=.8); c.part(c.poly([(X-9,Y-16),(X+9,Y-16),(X,Y)]),'#f0d080',4,edge=False); c.part(c.poly([(X-11,Y+26),(X+11,Y+26),(X,Y+12)]),'#f0d080',4,edge=False); c.fill(c.line([(X,Y),(X,Y+20)]),'#f8e0a0')
def b_proof(c,t):
    k=t*2; cols=['#8a3a4a','#3a5a8a','#4a7a4a','#a8803a','#6a4a8a']; r=R(4)
    for s in(-1,1):
        for i in range(3): a=[(88+s*24,62+i*10),(88+s*(52+i*6),30+i*30+k*(i-1)),(88+s*(70+i*3),50+i*34-k*(i-1))]; c.part(c.path(a,4,3),'#b8923f',3); x,y=a[-1]; c.part(c.poly([(x-4,y-3),(x+4,y-3),(x+2,y+16),(x+s*1,y+26),(x-2,y+16)]),'#e8e4f0' if i else '#c83a4a',3,contrast=1.3); c.fill(c.line([(x+s*1,y+18),(x+s*1,y+26)]),'#c02038',255)
    for j in range(6):
        y=144-j*13+(k*.4 if j>2 else 0); w=[44,40,36,30,32,34][j]; x=88+r.randint(-4,5); c.part(c.rect(x-w,y-12,x+w,y),cols[j%5],7); c.part(c.rect(x-w+4,y-9,x+w+1,y-3),'#efe4c6',4,contrast=.7,edge=False); [c.fill(c.rect(x-w+2+q,y-12,x-w+4+q,y),'#e0b850') for q in(5,w*2-14)]
    c.part(c.ell(88,48+k,27,26),'#c8a050',20,contrast=1.2); c.part(c.ell(88,48+k,20,19),'#f6efda',16,contrast=.6); [c.fill(c.rect(88+math.cos(i*.5236)*16-1,48+k+math.sin(i*.5236)*15-1,88+math.cos(i*.5236)*16,48+k+math.sin(i*.5236)*15),'#4a3020') for i in range(12)]; c.fill(c.line([(88,48+k),(98,38+k)],2),'#2a1a28'); c.fill(c.line([(88,48+k),(82,36+k)],2),'#c02038'); eyes(c,[(80,52+k),(97,52+k)],'#ff5a6a',3); c.part(c.poly([(58,28+k),(118,28+k),(126,20+k),(88,6+k),(50,20+k)]),'#2f2a4a',7); c.part(c.path([(118,22+k),(128,34+k),(126,46+k)],1.4,1.4),'#e0b850',1)
def b_furnace(c,t):
    k=t*1.4; mt='#5a5664'; n=noise(c,5,.07); [c.part(c.rect(x-7,4-k*(i%2),x+7,50),mt,6,tex=n) or 0 if False else c.part(c.rect(x-7,4-k*(i%2),x+7,50),mt,6,tex=n) for i,x in enumerate((52,76,120))]; [c.part(c.ell(x+d,2-k*2+d*.4,8+d*.4,6),'#8a8494',5,amb=-.1) for x in(52,120) for d in(0,)]; [c.part(c.poly([(x-14,132),(x+14,132),(x+18,151),(x-18,151)]),mt,7,tex=n) for x in(54,118)]
    c.part(c.blob([(28,120),(26,60),(48,36),(88,28),(126,36),(148,60),(146,120),(120,138),(54,138)]),mt,30,contrast=1.2,tex=n); c.part(c.ell(90,88,33,33),'#3a3440',10); c.part(c.ell(90,88,27,27),['#7a1a18','#c83a1a','#f0782a','#ffc04a','#fff2b0'],24,amb=.12+t*.06); [c.fill(c.rect(90+x-1.5,60,90+x+1.5,116)&c.ell(90,88,28,28),'#2a2430') for x in(-16,0,16)]; eyes(c,[(74,50),(108,50)],'#ffb83a',5)
    [(c.part(c.path([(88+s*54,78),(88+s*74,70+k*s),(88+s*78,96+k*s)],9,8),mt,8),c.part(c.blob([(88+s*78-13,98+k*s),(88+s*78+13,98+k*s),(88+s*78+11,124+k*s),(88+s*78-11,124+k*s)]),'#8a6a4a',8)) for s in(-1,1)]; [c.part(c.ell(90+math.cos(i*.785+t*.2)*38,88+math.sin(i*.785+t*.2)*38,3.4,3.4),'#d9a441',3) for i in range(8)]; [c.part(c.path([(34,70),(44,46),(66,40)],3,3),'#c8763a',3)]
def b_eraser(c,t):
    k=t*2.4; m='#eeeaf6'
    for s in(-1,1):
        for i in range(6): a=-1.35+i*.38+t*.06; L=70-i*5; x0,y0=88+s*12,58+k; x1,y1=x0+s*math.cos(a)*L,y0+math.sin(a)*L; nx,ny=-math.sin(a)*8,math.cos(a)*8; c.part(c.poly([(x0,y0),(x0+s*math.cos(a)*L*.5+s*nx,y0+math.sin(a)*L*.5+ny),(x1,y1),(x0+s*math.cos(a)*L*.5-s*nx,y0+math.sin(a)*L*.5-ny)]),m,6,contrast=.9,amb=-.05*i)
    c.part(c.blob([(70,56+k),(106,56+k),(112,96),(124,148),(104,138),(92,150),(80,138),(54,148),(64,96)]),'#4a4478',18,tex=noise(c,3,.05)); c.part(c.path([(88,62+k),(88,100),(92,134)],4,1),'#d8b84a',3); c.part(c.ell(88,36+k,17,20),m,15,contrast=.85); c.fill(c.path([(76,34+k),(82,31+k),(85,36+k)],1.4,1),'#1a1030'); c.fill(c.path([(93,36+k),(97,31+k),(102,34+k)],1.4,1),'#1a1030'); c.fill(c.path([(81,38+k),(80,52+k)],1.2,.6),'#7a5af0'); ring=c.ell(88,16+k,30,9)&~c.ell(88,16+k,26,6); c.part(ring,'#f0d070',3); [c.part(c.path([(88+s*16,64+k),(88+s*36,82+k),(88+s*30,104+k)],5,3),m,4) for s in(-1,1)]; c.part(c.rect(48,104+k,66,116+k),'#f0b0b8',5); c.part(c.poly([(112,102+k),(126,102+k),(122,124+k),(116,124+k)]),'#c8c0d8',4)
def b_ivel(c,t):
    k=t*2; m='#efebf7'; r=R(6)
    for i in range(16): a=i/16*6.283+t*.08; rr=66+(i%3)*5; x,y=88+math.cos(a)*rr*1.12,66+math.sin(a)*rr*.86; ca,sa=math.cos(a+.6),math.sin(a+.6); c.part(c.poly([(x-ca*9-sa*-7,y-sa*9-ca*7),(x+ca*9-sa*-7,y+sa*9-ca*7),(x+ca*9+sa*-7,y+sa*9+ca*7),(x-ca*9+sa*-7,y-sa*9+ca*7)]),'#f3e9d2' if i%4 else '#8f86c8',5,contrast=.8); 
    c.part(c.blob([(62,30+k),(88,8+k),(114,30+k),(124,80),(136,140),(112,132),(64,132),(40,140),(52,80)]),'#d8d2ea',24,amb=-.1); c.part(c.blob([(68,62+k),(108,62+k),(112,92),(132,150),(44,150),(64,92)]),m,22,contrast=1.05); [c.fill(c.line([(88+q,74+k),(88+q*2.4,149)]),'#8f86b8',120) for q in(-14,-6,6,14)]; c.part(c.poly([(82,62+k),(94,62+k),(92,146),(84,146)]),'#4a4486',5); [c.fill(c.rect(86,78+i*12,90,80+i*12),'#e4c05a') for i in range(6)]
    [c.part(c.path([(88+s*20,68+k),(88+s*42,84+k),(88+s*(58),66+k*2)],8,5),m,6) for s in(-1,1)]; [c.part(c.ell(88+s*59,63+k*2,4,4),'#f6dcd0',3) for s in(-1,1)]; c.part(c.ell(88,40+k,16,18),'#f8e2d8',16,contrast=.6); c.part(c.blob([(68,50+k),(66,28+k),(88,12+k),(110,28+k),(108,50+k),(102,36+k),(92,28+k),(80,30+k),(73,38+k)]),'#f7f5fb',9)
    [c.fill(c.path([(x-5,42+k),(x,44+k),(x+5,42+k)],1.2,1.2),'#5a4a9a') for x in(80,97)]; [c.fill(c.path([(x,46+k),(x-1,56+k)],1,.6),'#8ac8ff') for x in(80,97)]; c.fill(c.line([(85,52+k),(91,52+k)]),'#a85a6a'); ring=c.ell(88,18+k,40,13)&~c.ell(88,18+k,36.5,10)&~c.rect(64,18,112,40); c.part(ring,'#e4c05a',3); c.part(c.ell(146,56+k*2,9,9),'#1a1030',6); c.part(c.ell(30,56+k*2,9,9),'#fff6d0',6,amb=.2)
BOSS=dict(oath=b_oath,root=b_root,kraken=b_kraken,stag=b_stag,sphinx=b_sphinx,proof=b_proof,furnace=b_furnace,eraser=b_eraser,ivelboss=b_ivel)
if __name__=='__main__':
    out='public/assets/enemies'; os.makedirs(out,exist_ok=True)
    def two(fn,w,h,oy=8):
        fr=[]
        for t in(0,1): c=C(w,h+oy); c.oy=oy; fn(c,t); c.outline(); fr.append(c.img())
        return sheet(fr,2)
    for k,(f,a) in E.items(): two(lambda c,t:f(c,t,*a),98,94).save(f'{out}/{k}.png')
    for k,f in BOSS.items(): two(f,178,154,18).save(f'{out}/{k}.png')

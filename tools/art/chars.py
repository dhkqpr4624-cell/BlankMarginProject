"""Field/battle sprites: one parametric rig, drawn per direction and pose."""
import math, random
from px import *
W,H=64,56; CX=32; G=53
P0=dict(bob=0,ll=0,lr=0,lift_l=0,lift_r=0,al=0.12,ar=0.12,lean=0,eyes='open',wep=None,wa=0,mouth=None,crouch=0,cape=0)
def pose(**k): d=dict(P0); d.update(k); return d

def hair_back(c,g,dir,hx_,hy,b,sway):
    h=g['hair']; col=g['hc']
    if h in('long','longwhite'):
        L=14 if h=='long' else 19
        if dir=='side': c.part(c.blob([(hx_-6,hy-4),(hx_+1,hy-3),(hx_-1,hy+8),(hx_-3+sway,hy+L),(hx_-8+sway,hy+L-1),(hx_-9,hy+5)]),col,4)
        elif dir=='down': c.part(c.blob([(hx_-8,hy-2),(hx_+8,hy-2),(hx_+9,hy+L-5),(hx_+6+sway,hy+L),(hx_-6+sway,hy+L),(hx_-9,hy+L-5)]),col,4,amb=-.2)
    if h=='pony':
        if dir=='side': c.part(c.path([(hx_-5,hy-6),(hx_-10,hy-3),(hx_-10+sway,hy+5),(hx_-8+sway*1.5,hy+13)],2.8,1.0),col,3)
        elif dir=='down': c.part(c.path([(hx_+5,hy-6),(hx_+10,hy-1),(hx_+9+sway,hy+9)],2.4,.9),col,3,amb=-.1)
def draw_weapon(c,kind,x,y,a):
    dx,dy=math.cos(a),math.sin(a); nx,ny=-dy,dx
    P=lambda t,o=0:(x+dx*t+nx*o,y+dy*t+ny*o)
    if kind=='sword':
        c.part(c.poly([P(3,-1.3),P(3,1.3),P(18,1.1),P(21,0),P(18,-1.1)]),'#cfe0ee',2,contrast=1.2); c.part(c.cap(*P(3,-3.2),*P(3,3.2),1),'#d9a441',1); c.part(c.cap(*P(-2),*P(2),1),'#5a3a2a',1)
    elif kind=='dagger':
        c.part(c.poly([P(2,-1.3),P(2,1.3),P(10,0)]),'#d8e2ee',2); c.part(c.cap(*P(2,-2),*P(2,2),.8),'#b07a35',1); c.part(c.cap(*P(-1),*P(1),1),'#4a2e2a',1)
    elif kind=='spear':
        c.part(c.cap(*P(-13),*P(17),.9),'#8a5a35',1); c.part(c.poly([P(16,-2.2),P(16,2.2),P(24,0)]),'#dfe6ec',2); c.part(c.cap(*P(15,-1.4),*P(15,1.4),1),'#c0392f',1)
    elif kind=='axe':
        c.part(c.cap(*P(-5),*P(14),1),'#7a4f30',1); c.part(c.poly([P(9,0),P(8,6),P(13,7),P(17,4),P(15,0)]),'#b9c4cf',3)
    elif kind=='bow':
        pts=[P(t,o) for t,o in((-1,-13),(4,-8),(6,0),(4,8),(-1,13))]; c.part(c.path(pts,1.1,1.1),'#9a6236',1); c.fill(c.line([P(-1,-13),P(-1,13)]),'#e9e2cf')
    elif kind=='staff':
        c.part(c.cap(*P(-14),*P(13),.9),'#8d6a45',1); c.part(c.ell(*P(16),3,3),'#f0c95a',2); c.px(*P(16),'#fff8d8')
    elif kind=='book':
        c.part(c.poly([(x-5,y-4),(x+5,y-4),(x+6,y+3),(x-6,y+3)]),'#3a4a86',3); c.part(c.poly([(x-4,y-5),(x,y-4),(x+4,y-5),(x+5,y+1),(x,y+2),(x-5,y+1)]),'#f4ead0',4)
    elif kind=='lute':
        c.part(c.cap(*P(2),*P(14),1),'#6b4426',1); c.part(c.ell(*P(-3),5,4.4,a),'#c9853e',4); c.px(*P(-3),'#3a2015'); c.px(*P(-2),'#3a2015')

def draw(g,dir,p):
    """g: character config; dir: down/up/side(faces right)"""
    c=C(W,H); sk=g['skin']; b=p['bob']+p['crouch']; w=g.get('wide',0); tall=g.get('tall',0); lean=p['lean']
    top=26-tall+b; hip=39-tall*0+b*0.6; sx=6+w; X=CX+lean*0.3
    hx_=CX+lean; hy=17-tall+b; leg=g['leg']; boot=g['boot']; main=g['main']; sub=g['sub']; trim=g['trim']; outfit=g['fit']
    ch=g.get('child',0)
    if ch: top+=7; hy+=8; hip+=4
    sway=p['cape']
    if g.get('cape') and dir!='up':
        cw=sx+3
        if dir=='side': c.part(c.blob([(X-3,top),(X+2,top),(X-1,hip+4),(X-5-sway,G-3),(X-11-sway*1.4,G-4),(X-8,top+8)]),g['cape'],5,amb=-.12)
        else: c.part(c.poly([(X-cw+1,top+1),(X+cw-1,top+1),(X+cw+2+sway,G-4),(X+cw-2+sway,G-2),(X,G-4),(X-cw+2+sway,G-2),(X-cw-2+sway,G-4)]),g['cape'],5,amb=-.22)
    hair_back(c,g,dir,hx_,hy,b,sway*0.6)
    if g.get('quiver') and dir!='up': c.part(c.cap(X-6,top-3,X-3,top+8,2),'#7b4a2b',2); [c.px(X-8+i*1.5,top-5-i%2,'#e8e0d0') for i in range(3)]
    # legs
    if dir=='side':
        for s,off,lf,am in((-1,p['lr'],p['lift_r'],-.22),(1,p['ll'],p['lift_l'],0)):
            fx=X+off; fy=G-1-lf; kx=(X+fx)/2+ (1.2 if lf else .3)
            c.part(c.path([(X+s*.6,hip),(kx+.4,(hip+fy)/2),(fx,fy-2)],2.6,2.1,4),leg,3,amb=am); c.part(c.poly([(fx-2.4,fy-4),(fx+1.8,fy-4),(fx+4,fy-1),(fx+4,fy),(fx-2.4,fy)]),boot,2,amb=am)
    else:
        for s,lf in((-1,p['lift_l']),(1,p['lift_r'])):
            fx=X+s*(3+w*.4); fy=G-1-lf; c.part(c.cap(fx,hip,fx,fy-2,2.4),leg,3,amb=-.12*(lf>0)); c.part(c.rect(fx-2.4,fy-4,fx+2.2,fy),boot,2.4)
    # back arm for side
    def arm(shx,shy,ang,front=True,am=0):
        L=9.5-ch*3; ex=shx+math.sin(ang)*L; ey=shy+math.cos(ang)*L
        c.part(c.path([(shx,shy),((shx+ex)/2+(.6 if front else -.4),(shy+ey)/2),(ex,ey)],2.5+w*.15,2.0,4),g.get('sleeve',main),2.6,amb=am)
        c.part(c.ell(ex+math.sin(ang)*1.4,ey+math.cos(ang)*1.4,1.9,1.9),g.get('glove',sk),2,amb=am); return ex+math.sin(ang)*1.5,ey+math.cos(ang)*1.5
    hand=None; shy=top+3
    if dir=='side':
        hb=arm(X+1.5,shy,p['al'],False,-.22)
        if p['wep'] in('bow',): draw_weapon(c,'bow',hb[0],hb[1],p['wa'])
    # torso
    hw=sx if dir!='side' else 4.5+w*.9
    c.part(c.poly([(X-hw,top+1),(X-hw+1.5,top-1),(X+hw-1.5,top-1),(X+hw,top+1),(X+hw-1+w*.35,hip+1),(X-hw+1-w*.35,hip+1)]),main,5)
    if outfit in('robe','coat','dress'):
        fl={'robe':G-3,'coat':G-6,'dress':G-8}[outfit]; f=hw+(2.4 if outfit!='coat' else 1.6); sw=sway*.5
        if outfit=='coat' and dir!='up':
            c.part(c.poly([(X-hw,hip-2),(X-1,hip-1),(X-2.5-sw,fl),(X-f-sw,fl-1)]),main,4,amb=-.05); c.part(c.poly([(X+hw,hip-2),(X+1,hip-1),(X+2.5-sw,fl),(X+f-sw,fl-1)]),main,4,amb=-.12)
        else: c.part(c.poly([(X-hw,hip-3),(X+hw,hip-3),(X+f-sw,fl-1),(X+f-2-sw,fl),(X-f+2-sw,fl),(X-f-sw,fl-1)]),main,5)
        if outfit!='coat': c.fill(c.line([(X-f+1-sw,fl-1),(X+f-1-sw,fl-1)])&(c.a[...,3]>0),trim)
        c.tint(c.line([(X,hip),(X-sw,fl-2)]),'#1a1030',.25)
    if outfit=='armor':
        c.part(c.blob([(X-hw+.5,top),(X+hw-.5,top),(X+hw-1,top+7),(X,top+10),(X-hw+1,top+7)]),g.get('metal','#aab8c8'),4,contrast=1.15)
        c.part(c.poly([(X-hw,hip-1),(X+hw,hip-1),(X+hw+1,hip+5),(X,hip+4),(X-hw-1,hip+5)]),sub,4)
    elif outfit in('vest','tunic'):
        if dir!='up': c.part(c.poly([(X-2.4,top-1),(X+2.4,top-1),(X+1.4,hip-1),(X-1.4,hip-1)]) if dir=='down' else c.poly([(X+1.5,top-1),(X+hw,top),(X+hw-1,hip-1),(X+1.8,hip-1)]),sub,3)
        c.part(c.poly([(X-hw+.5,hip-2),(X+hw-.5,hip-2),(X+hw+1,hip+4),(X-hw-1,hip+4)]),main,4)
    elif dir!='up': 
        c.part(c.poly([(X-2,top-1),(X+2,top-1),(X,top+6)]) if dir=='down' else c.poly([(X+2,top-1),(X+hw-1,top-1),(X+hw-1,top+6)]),sub,2,edge=False)
    if g.get('belt',1): c.fill(c.rect(X-hw,hip-2,X+hw-1,hip-1)&(c.a[...,3]>0),mixc(trim,'#201020',.25)); 
    if g.get('belt',1) and dir=='down': c.px(X,hip-2,'#ffe39a'); c.px(X,hip-1,trim)
    if g.get('satchel') and dir!='up': c.fill(c.line([(X-hw+1,top+1),(X+hw-1,hip)])&(c.a[...,3]>0),'#6b4226'); c.part(c.rect(X+hw-3,hip-1,X+hw+2,hip+4),'#a06a3a',2.5)
    if g.get('cape') and dir=='up':
        cw=sx+2; c.part(c.poly([(X-cw+1,top),(X+cw-1,top),(X+cw+1+sway,G-4),(X+cw-3+sway,G-2),(X,G-4),(X-cw+3+sway,G-2),(X-cw-1+sway,G-4)]),g['cape'],6)
    if g.get('quiver') and dir=='up': c.part(c.cap(X+4,top-1,X-3,top+10,2.3),'#7b4a2b',2); [c.px(X+4+i*1.5,top-4-i%2,'#efe8d8') for i in range(3)]
    if g.get('lute') and dir!='down' and p['wep'] is None: draw_weapon(c,'lute',X-(3 if dir=='side' else 0),top+9,-2.2 if dir=='side' else -1.0)
    # collar / scarf / fur
    if g.get('fur'): c.part(c.ell(X,top+.5,hw+1.5,3.4),g['fur'],3,tex=np.random.RandomState(1).rand(H,W)*.25-.1)
    if g.get('pauldron') and dir!='side': [c.part(c.ell(X+s*(sx+.3),top+2,3,2.8),g.get('metal','#aab8c8'),3,contrast=1.2) for s in(-1,1)]
    # arms
    if dir=='side':
        if p['wep'] and p['wep']!='bow':
            L=9.5; ex=X-.5+math.sin(p['ar'])*L; ey=shy+math.cos(p['ar'])*L; draw_weapon(c,p['wep'],ex+math.sin(p['ar'])*1.5,ey+math.cos(p['ar'])*1.5,p['wa'])
        arm(X-.5,shy,p['ar'])
        if g.get('pauldron'): c.part(c.ell(X-.3,top+2.4,3.2,2.8),g.get('metal','#aab8c8'),3,contrast=1.2)
    else:
        arm(X-sx,shy,-p['al']); arm(X+sx,shy,p['ar'])
    if g.get('scarf'):
        c.part(c.ell(X+(1 if dir=='side' else 0),top-.5,hw+.2,2.6),g['scarf'],2.5)
        if dir=='side': c.part(c.path([(X-3,top),(X-9-sway,top+2),(X-13-sway*1.5,top+6)],2,1.0),g['scarf'],2)
        if dir=='up': c.part(c.path([(X,top),(X+3+sway,top+7),(X+2+sway,top+13)],2,1.2),g['scarf'],2)
    # head
    hr=8 if not ch else 7.6
    if dir=='side': c.part(c.ell(hx_+.8,hy+.6,hr-1,hr-.6),sk,6,contrast=.8); c.px(hx_+8,hy+2.5,ramp(sk)[2])
    else: c.part(c.ell(hx_,hy+.6,hr-.6,hr-.6),sk,6,contrast=.8)
    head(c,g,dir,hx_,hy,p,sway)
    if g.get('rot'): pass
    c.outline(); return c

def head(c,g,dir,x,y,p,sway):
    h=g['hair']; col=g['hc']; sk=g['skin']; dk=mixc(col,'#120a20',.72); eye=g.get('eye','#3b2a4a')
    if dir!='up':
        xs=[(x-3.2,1),(x+3.2,-1)] if dir=='down' else [(x+4.6,0)]
        for ex,s in xs:
            if p['eyes']=='open':
                for k,cc in enumerate((mixc(eye,'#100818',.65),eye,mixc(eye,'#ffffff',.25))): c.px(ex,y+1+k,cc)
                c.px(ex-(1 if s>=0 else -1),y+1,mixc(eye,'#100818',.65)); c.px(ex-(1 if s>=0 else -1),y+2,'#fbf6f0')
                if dir=='down': c.px(ex-(1 if s>=0 else -1),y+3,mixc(sk,'#ffffff',.5))
            else: c.px(ex-1,y+2,dk); c.px(ex,y+2.6,dk); c.px(ex+1,y+2,dk)
            c.px(ex-(s*2 if s else -1),y+5,mixc(sk,'#e8584a',.35))
        if p['mouth']: c.px(x if dir=='down' else x+5,y+6,'#8a2f35')
        if g.get('glasses'):
            for ex,s in xs: 
                for a in range(8): c.px(ex-.4+2.4*math.cos(a*.785),y+2+2.2*math.sin(a*.785),'#e9d28a')
        if g.get('beard'): 
            bm=c.blob([(x-7,y+2),(x-4,y+4.5),(x,y+4.5),(x+4,y+4.5),(x+7,y+2),(x+5,y+9),(x,y+12),(x-5,y+9)]) if dir=='down' else c.blob([(x-1,y+2),(x+3,y+5),(x+8,y+5),(x+7,y+10),(x+2,y+11),(x-1,y+7)]); c.part(bm,g['beard'],3,edge=False)
        if g.get('stache'): c.part(c.path([(x-4,y+6),(x,y+4.6),(x+4,y+6)] if dir=='down' else [(x+3,y+6),(x+6,y+4.8),(x+8,y+5.6)],1.1,.8),g['stache'],1,edge=False)
    # hair cap
    if h=='bald': pass
    elif dir=='up':
        L={'long':13,'longwhite':19,'bob':9,'braid':8}.get(h,7)
        c.part(c.blob([(x-8,y-2),(x-5,y-8),(x,y-9.5),(x+5,y-8),(x+8,y-2),(x+8,y+L*.7),(x+4+sway*.4,y+L),(x-4+sway*.4,y+L),(x-8,y+L*.7)]),col,6)
        for k in(-4,-1,2,5): c.tint(c.line([(x+k*.5,y-7),(x+k,y+L-2)]),'#1a1030',.16)
        if h=='pony': c.part(c.path([(x,y-6),(x+1+sway,y+4),(x+sway*1.6,y+14)],3,1.1),col,3); c.px(x,y-5,'#e2b34c')
        if h=='braid': [c.part(c.path([(x+s*5,y+5),(x+s*6,y+13)],2,1.2),col,2) for s in(-1,1)]
    elif dir=='down':
        side={'long':9,'longwhite':11,'bob':8,'braid':6,'curly':6,'messy':4,'short':2,'pony':4,'crop':0}.get(h,3)
        cap=c.blob([(x-8.4,y+side*.5),(x-8.6,y-3),(x-5,y-8.6),(x,y-10),(x+5,y-8.6),(x+8.6,y-3),(x+8.4,y+side*.5),(x+6.6,y+side),(x+6.4,y-.5),(x+3,y-2.4),(x-1,y-1.6),(x-4,y-2.8),(x-6.2,y-.5),(x-6.6,y+side)])
        c.part(cap,col,5,contrast=1.1)
        if h in('messy','curly'): [c.part(c.ell(x+a,y+b_,3.2,2.8),col,3,edge=False) for a,b_ in((-7,-5),(-2,-9),(4,-8.5),(8,-4),(-8.4,0),(8.6,1))]
        c.part(c.poly([(x-5,y-4),(x-1,y-5),(x-3.4,y+1.4)]),col,3,edge=False); c.part(c.poly([(x,y-5),(x+6,y-4),(x+4.4,y+.6)]),col,3,edge=False)
        if h=='braid': [(c.part(c.path([(x+s*7,y+4),(x+s*8,y+9),(x+s*6.5,y+14)],2,1.2),col,2),c.px(x+s*7,y+12,'#d65a4a')) for s in(-1,1)]
        c.tint(c.ell(x-2.5,y-6,3.4,1.2),'#ffffff',.28)
    else:
        side={'long':9,'longwhite':12,'bob':8,'braid':6,'curly':5,'messy':3,'short':2,'pony':3,'crop':0}.get(h,3)
        c.part(c.blob([(x-7.5,y+side*.8),(x-8.4,y-3),(x-4,y-9),(x+2,y-10),(x+7,y-7),(x+8,y-2.6),(x+4,y-3.4),(x+1.4,y-1),(x+.8,y+side*.55),(x-2,y+side*.5+2)]),col,5,contrast=1.1)
        if h in('messy','curly'): [c.part(c.ell(x+a,y+b_,3,2.6),col,3,edge=False) for a,b_ in((-7,-4),(-3,-9),(3,-9),(7,-6),(-8,1))]
        if h=='braid': c.part(c.path([(x-3,y+5),(x-3.6,y+10),(x-3,y+15)],2,1.2),col,2); c.px(x-3,y+13,'#d65a4a')
        c.tint(c.ell(x-.5,y-6.4,3.6,1.2),'#ffffff',.28)
    t=g.get('hat')
    if t=='beret':
        c.part(c.blob([(x-9,y-5),(x-6,y-11),(x+3,y-12),(x+10,y-7),(x+8,y-4),(x,y-5.5)]),g['hatc'],4); f=-1 if dir=='side' else 1
        c.part(c.path([(x+f*6,y-8),(x+f*10,y-14),(x+f*14,y-14)],1.7,.6),g.get('feather','#f3efe0'),1.6)
    elif t=='turban':
        c.part(c.blob([(x-9,y-4),(x-8,y-11),(x,y-13.5),(x+8,y-11),(x+9,y-4),(x,y-6)]),g['hatc'],5); c.tint(c.line([(x-7,y-6),(x+4,y-12)]),'#fff',.3); c.tint(c.line([(x-2,y-6),(x+7,y-9)]),'#200818',.25)
        if dir!='up': c.part(c.ell(x+(4 if dir=='side' else 0),y-8,1.7,1.9),'#49c1a4',1.5)
    elif t=='hood':
        if dir=='up': c.part(c.blob([(x-9,y+7),(x-9,y-4),(x,y-12),(x+9,y-4),(x+9,y+7),(x,y+9)]),g['hatc'],6)
        elif dir=='down': c.part(c.blob([(x-9.5,y+7),(x-10,y-4),(x,y-12.5),(x+10,y-4),(x+9.5,y+7),(x+7,y+7),(x+7,y-2),(x,y-6.5),(x-7,y-2),(x-7,y+7)],6),g['hatc'],4)
        else: c.part(c.blob([(x-9,y+7),(x-10,y-4),(x-2,y-12),(x+6,y-8),(x+4,y-4),(x+1,y+1),(x,y+8)]),g['hatc'],5)
    elif t=='cap': c.part(c.blob([(x-8.6,y-3.5),(x-7,y-10),(x,y-12),(x+7,y-10),(x+8.6,y-3.5),(x,y-5)]),g['hatc'],4); dir=='side' and c.part(c.cap(x+4,y-4,x+11,y-3.6,1.1),g['hatc'],1.5)
    elif t=='helm':
        c.part(c.blob([(x-8.8,y+3),(x-9,y-5),(x,y-12),(x+9,y-5),(x+8.8,y+3),(x+6.6,y+3),(x+6,y-3),(x-6,y-3),(x-6.6,y+3)] if dir!='side' else [(x-8,y+5),(x-9,y-5),(x,y-12),(x+8,y-6),(x+8,y-3),(x+2,y-3),(x+1,y+5)]),'#aeb9c6',4,contrast=1.2); c.part(c.path([(x,y-11),(x-4 if dir=='side' else x,y-15),(x-9 if dir=='side' else x+2,y-12)],1.6,1),'#b43a3a',1.5)
    elif t=='wide':
        c.part(c.ell(x,y-5,13,3.4),g['hatc'],3); c.part(c.blob([(x-7,y-5),(x-5,y-12),(x+5,y-12),(x+7,y-5)]),g['hatc'],4); c.fill(c.line([(x-6,y-6),(x+6,y-6)]),g.get('band','#b8453a'))
    if g.get('band0') and dir!='up': c.fill(c.rect(x-7.6,y-4.4,x+7.6,y-3)&(c.a[...,3]>0),g['band0'])
    if g.get('horn'): [c.part(c.path([(x+s*5,y-8),(x+s*8,y-11),(x+s*7,y-15)],1.6,.6),'#e8dcc0',1.5) for s in(-1,1)]

def frames(g,battle=True):
    F=[]
    wk=[(3.6,-3.6,0,1.5),(0.6,-0.6,0,2.2),(-3.6,3.6,1.5,0),(-0.6,0.6,2.2,0)]
    for d in('down','up','side'):
        for i in range(2): F.append(draw(g,d,pose(bob=i*.8,al=.12+i*.05,ar=.12+i*.05,cape=i*.6)))
        for r in(0,1):  # walk then run
            for i,(a,b,l1,l2) in enumerate(wk):
                m=1+r*.75; sw=(a/3.6)*(.55+.45*r)
                if d=='side': q=pose(ll=a*m,lr=b*m,lift_l=l1*m,lift_r=l2*m,ar=-sw,al=sw,bob=[0.6,-.6][i%2]*(1+r*.6),lean=r*2.6,cape=2+r*3+(i%2))
                else: q=pose(lift_l=[0,1,3.4,1][i]*m,lift_r=[3.4,1,0,1][i]*m,ar=.15+abs(sw)*.25,al=.15+abs(sw)*.25,bob=[.4,-.5][i%2]*(1+r*.6),cape=[-1.4,0,1.4,0][i]*(1+r))
                F.append(draw(g,d,q))
        F+= [None]*2
    if battle:
        wp=g.get('wep','sword'); st=dict(ll=4,lr=-3.4,crouch=1)
        up,mid,dn=(-2.2,-.6,.5)
        B=[pose(**st,ar=.9,al=.5,wep=wp,wa=-.9,cape=1),pose(**{**st,'crouch':1.8},ar=.95,al=.55,wep=wp,wa=-.85,cape=2)]
        if wp=='bow': B=[pose(**st,ar=.5,al=1.2,wep=wp,wa=0,cape=1),pose(**{**st,'crouch':1.8},ar=.55,al=1.2,wep=wp,wa=0,cape=2)]; atk=[pose(ll=4,lr=-4,ar=1.5,al=1.55,wep=wp,wa=0,lean=-1),pose(ll=5,lr=-4,ar=-1.1,al=1.57,wep=wp,wa=0,lean=-2),pose(ll=5,lr=-4,ar=-1.9,al=1.57,wep=wp,wa=0,lean=1)]
        elif wp in('book','lute'):
            B=[pose(**st,ar=1.1,al=.9,wep=wp,wa=-.5,cape=1),pose(**{**st,'crouch':1.8},ar=1.15,al=.95,wep=wp,wa=-.45,cape=2)]; atk=[pose(ll=2,lr=-4,ar=1.9,al=.9,wep=wp,wa=-.7,lean=-2),pose(ll=6,lr=-4,ar=1.4,al=1.6,wep=wp,wa=-.3,lean=2,mouth=1),pose(ll=6,lr=-4,ar=1.2,al=1.7,wep=wp,wa=-.2,lean=3,mouth=1)]
        else: atk=[pose(ll=2,lr=-5,ar=-2.6,al=.8,wep=wp,wa=-2.2,lean=-2.5,cape=0),pose(ll=7,lr=-5,ar=1.9,al=-.4,wep=wp,wa=-.35,lean=4,cape=5,mouth=1),pose(ll=7.5,lr=-5,ar=.9,al=-.7,wep=wp,wa=.55,lean=5,cape=6,crouch=2,mouth=1)]
        B+=atk
        B+=[pose(ll=2,lr=-2,ar=1.6,al=1.5,eyes='shut',cape=3,bob=-1),pose(ll=2,lr=-2,ar=2.7,al=2.5,cape=5,bob=-2,mouth=1)]
        B+=[pose(ll=2,lr=-5,ar=-.6,al=-.9,lean=-4,eyes='shut',mouth=1,cape=-3,crouch=1)]
        for q in B: F.append(draw(g,'side',q))
        down=draw(g,'side',pose(ll=3,lr=-3,ar=.4,al=.4,eyes='shut')).img().rotate(84,resample=0,center=(32,40),translate=(2,9)); F.append(down)
        F+=[draw(g,'down',pose(ar=2.7,al=.6,bob=-1,mouth=1,cape=1)),draw(g,'down',pose(ar=2.9,al=.8,bob=.6,mouth=1,eyes='shut'))]; F+=[None]
    out=[]
    for f in F: out.append(Image.new('RGBA',(W,H)) if f is None else (f if isinstance(f,Image.Image) else f.img()))
    return sheet(out,12)

SK=dict(fair='#f2c9a4',tan='#d99c6c',dark='#8f5a3c',pale='#f7dcc8',brown='#b57a50')
HEROES=dict(
 ida=dict(skin=SK['fair'],hair='pony',hc='#d9b978',eye='#3f7fb8',fit='armor',main='#3b5488',sub='#2f4577',trim='#d9a441',leg='#4b4a5e',boot='#6a4a38',cape='#27406f',pauldron=1,glove='#6a4a38',wep='sword',tall=1),
 theo=dict(skin=SK['pale'],hair='messy',hc='#33465c',eye='#7c5ab0',fit='coat',main='#6b3f73',sub='#efe6d2',trim='#d8b45c',leg='#3a3450',boot='#40302f',glasses=1,wep='book',tall=1),
 hana=dict(skin=SK['fair'],hair='braid',hc='#a5552f',eye='#4a9a55',fit='dress',main='#4f8a52',sub='#f3e7c8',trim='#e7c667',leg='#8a6a4a',boot='#6d452c',satchel=1,sleeve='#f0e6cc',wep='staff',band0='#e7c667'),
 vasco=dict(skin=SK['tan'],hair='short',hc='#4a3026',eye='#6b4a2a',fit='vest',main='#c7782e',sub='#f5ead2',trim='#e6bf4d',leg='#5b3d58',boot='#55342a',wide=2.4,hat='turban',hatc='#b7423c',stache='#4a3026',sleeve='#f1e3c4',wep='spear'),
 zaira=dict(skin=SK['dark'],hair='bob',hc='#3b2a55',eye='#e0a63a',fit='tunic',main='#51415f',sub='#2f2740',trim='#d1913a',leg='#7a5a48',boot='#3d2a2c',scarf='#c8433b',wep='dagger',glove='#51415f'),
 ur=dict(skin=SK['brown'],hair='messy',hc='#8d8a8f',eye='#5f8fa8',fit='tunic',main='#6f5a47',sub='#8f7a62',trim='#b99a62',leg='#4e4640',boot='#5a4030',wide=2.2,tall=3,fur='#cfc6b8',beard='#8d8a8f',quiver=1,wep='bow'),
 lio=dict(skin=SK['pale'],hair='curly',hc='#e3a44b',eye='#2f9a94',fit='vest',main='#2e8f8a',sub='#f7eed8',trim='#e7c14f',leg='#e8dcc2',boot='#7b4a35',hat='beret',hatc='#26706e',feather='#f3efe0',lute=1,sleeve='#f7eed8',wep='lute'),
 noa=dict(skin=SK['pale'],hair='longwhite',hc='#dfe3ee',eye='#7a6ad8',fit='robe',main='#364089',sub='#e9e2f2',trim='#e4c05a',leg='#e8e0ea',boot='#5b5472',wep='book',child=.6),
)
def npc(seed,**k):
    r=random.Random(seed); g=dict(skin=r.choice(list(SK.values())),hair=r.choice(['short','long','bob','messy','braid','pony']),hc=r.choice(['#5b3a28','#2f2530','#a5552f','#c79a55','#77706c','#7a3b2a']),eye=r.choice(['#3f5f88','#5a3a2a','#3f7a55']),fit=r.choice(['tunic','dress','vest']),main='#7a6a50',sub='#e9dcc0',trim='#c79a45',leg='#5a4a45',boot='#4a332a'); g.update(k); return g
NPCS=dict(
 villager_m=npc(1,hair='short',main='#6d7f4a',fit='tunic'),villager_f=npc(2,hair='braid',main='#a65a4a',fit='dress',skin=SK['fair']),
 farmer=npc(3,hair='short',main='#8a7a45',hat='wide',hatc='#d9b969',fit='vest'),elder_m=npc(4,hair='bald',beard='#e2ddd6',hc='#e2ddd6',main='#5d5470',fit='robe'),
 elder_f=npc(5,hair='bob',hc='#d8d4d0',main='#7b4e66',fit='robe',skin=SK['pale'],scarf='#c9a86a'),child_m=npc(6,child=1,hair='messy',main='#4d7fa0',fit='tunic',skin=SK['fair']),
 child_f=npc(7,child=1,hair='braid',main='#d08a5a',fit='dress',skin=SK['tan'],hc='#5b3a28'),guard=npc(8,fit='armor',hat='helm',main='#7a3a3a',sub='#6a3030',hair='short',pauldron=1,wep='spear'),
 knight=npc(9,fit='armor',main='#3b5488',sub='#2f4577',hair='short',hc='#7a5a3a',cape='#27406f',pauldron=1),innkeeper=npc(10,hair='bob',main='#c9b48a',sub='#ffffff',fit='dress',skin=SK['fair'],band0='#b8453a'),
 shopkeeper=npc(11,hair='short',main='#7a5230',fit='vest',wide=2,stache='#5b3a28',hat='cap',hatc='#6a8a55'),scholar_m=npc(12,hair='short',main='#354a80',fit='robe',glasses=1,skin=SK['pale']),
 scholar_f=npc(13,hair='long',main='#5a3f86',fit='robe',skin=SK['fair'],hc='#2f2530'),sailor=npc(14,hair='short',main='#e9e4d8',sub='#3a5f90',fit='vest',band0='#c0443c',skin=SK['tan']),
 fisher=npc(15,hair='messy',main='#4f7f8a',fit='tunic',hat='wide',hatc='#c9a86a',beard='#77706c'),miner=npc(16,hair='short',main='#7d6a55',fit='vest',hat='cap',hatc='#d9a441',wide=1.6,skin=SK['brown']),
 smith=npc(17,hair='bald',main='#5b3a30',sub='#8a5a3a',fit='vest',wide=2.6,beard='#a5552f',sleeve=SK['tan'],skin=SK['tan']),desert_m=npc(18,hair='short',main='#e0cfa6',sub='#b5653a',fit='robe',hat='turban',hatc='#efe2c4',skin=SK['dark']),
 desert_f=npc(19,hair='long',main='#b5486a',fit='robe',hat='hood',hatc='#d67a8a',skin=SK['brown'],trim='#f0c95a'),snow_m=npc(20,hair='messy',main='#6a7f96',fit='tunic',fur='#efe9df',wide=1.5,skin=SK['fair']),
 snow_f=npc(21,hair='bob',main='#8a4a5a',fit='dress',fur='#f3eee6',hat='hood',hatc='#a65a6a',skin=SK['pale']),forest_m=npc(22,hair='long',main='#5a7a45',fit='tunic',skin=SK['tan'],hat='hood',hatc='#48663a'),
 forest_f=npc(23,hair='long',main='#7a9a5a',fit='dress',skin=SK['fair'],hc='#a5552f',band0='#d9c45a'),noble=npc(24,hair='curly',main='#7a2f4a',fit='coat',sub='#f5ead2',trim='#f0c95a',skin=SK['pale'],hc='#c79a55',cape='#4a2038'),
 priest=npc(25,hair='short',main='#eee6d6',fit='robe',trim='#d9a441',hat='hood',hatc='#f2ece0'),bandit=npc(26,hair='messy',main='#4a3a3a',fit='tunic',scarf='#3a5a4a',wep='dagger'),
 aldric=npc(27,hair='short',hc='#9a9aa2',main='#8a8fa0',fit='armor',sub='#5a2a34',cape='#7a2230',pauldron=1,beard='#9a9aa2',tall=2,wide=1),
 granny=npc(28,hair='bob',hc='#efeae4',main='#6a8a6a',fit='robe',skin=SK['fair'],scarf='#e2c98a'),mentor=npc(29,hair='short',hc='#cfcad0',main='#3a3460',fit='robe',glasses=1,trim='#e4c05a',skin=SK['fair'],tall=2),
 magnate=npc(30,hair='short',hc='#2a2230',main='#2f3f5f',sub='#e8dcc0',fit='coat',trim='#e6bf4d',hat='wide',hatc='#2a3550',band='#e6bf4d',skin=SK['pale'],tall=2),
 prince=npc(31,hair='long',hc='#2a2230',main='#f0e2c0',fit='robe',trim='#e0a63a',skin=SK['dark'],hat='turban',hatc='#8a3fa0',cape='#8a3fa0'),
 chief=npc(32,hair='long',hc='#d8d4d0',main='#54687e',fit='robe',fur='#e8e2d8',horn=1,skin=SK['brown'],tall=2),foreman=npc(33,hair='crop',hc='#3a2a28',main='#8a4a30',fit='coat',sub='#d8c8a0',wide=2.4,stache='#3a2a28',hat='cap',hatc='#3a3a45'),
 ivel=dict(skin=SK['pale'],hair='longwhite',hc='#f2f0f5',eye='#9a8ac8',fit='robe',main='#e6e2ee',sub='#b9b0d0',trim='#8f86b0',leg='#d8d0e0',boot='#a8a0c0',cape='#cfc8e0',tall=3,wep='book'),
 sister=npc(34,hair='curly',hc='#d9954a',main='#d8d0c0',fit='dress',skin=SK['pale'],band0='#2e8f8a'),wolfman=npc(35,hair='long',hc='#6a5a50',main='#7a6a58',fit='tunic',fur='#a89a88',skin=SK['brown'],quiver=1),
)
if __name__=='__main__':
    import sys,os; out='public/assets/sprites'; os.makedirs(out,exist_ok=True)
    for k,g in HEROES.items(): frames(g).save(f'{out}/{k}.png')
    for k,g in NPCS.items(): frames(g,k in('ivel','aldric','bandit','guard')).save(f'{out}/{k}.png')

"""Dialogue portraits, 112x128 px busts with 6 expressions, matching the field sprites' palettes."""
import os, math
from px import *
from chars import HEROES,NPCS
W,H=112,128
def eye(c,x,y,s,col,ex,scale=1.0,fem=1):
    """s: -1 left eye, 1 right eye (viewer)"""
    dk=mixc(col,'#120820',.75); w=6.2*scale; h=(6.4 if fem else 5.2)*scale
    if ex=='happy' : c.fill(c.path([(x-w,y+1),(x,y-3),(x+w,y+1)],1.1,1.1),dk); return
    if ex=='hurt': c.fill(c.path([(x-w*s,y-3),(x+w*.7*s,y),(x-w*s,y+3)],1,1),dk); return
    sq={'sad':.8,'angry':.78,'surprise':1.15}.get(ex,1); h*=sq
    wm=c.blob([(x-w,y+.5),(x-w*.5,y-h*.85),(x+w*.4,y-h*.9),(x+w,y-.5),(x+w*.6,y+h*.75),(x-w*.6,y+h*.75)])
    if ex=='angry': wm&=~c.poly([(x-w*s*1.3,y-h-4),(x+w*1.4*s,y-h-4),(x+w*1.4*s,y-h),(x-w*1.3*s,y-1)]) if True else wm
    if ex=='sad': wm&=~c.poly([(x-w*s*1.3,y-h-4),(x+w*1.4*s,y-h-4),(x+w*1.4*s,y-1.5),(x-w*1.3*s,y-h)])
    c.fill(wm,'#fbf7f4'); c.tint(wm&c.rect(x-w,y-h,x+w,y-h*.45),'#8a7fa8',.45)
    ir=3.9*scale*(.8 if ex=='surprise' else 1); im=c.ell(x+s*-.4,y+.2,ir,h*.86)&wm
    c.fill(im,mixc(col,'#1a0c28',.45)); c.fill(c.ell(x-s*.4,y+2,ir-.6,h*.55)&im,col); c.fill(c.ell(x-s*.4,y+3.4,ir-1.6,h*.28)&im,mixc(col,'#ffffff',.5))
    c.fill(c.ell(x-s*.4,y+.2,1.5*scale,2.2*scale)&im,dk); c.fill(c.ell(x-1.9,y-2,1.5,1.7),'#ffffff'); c.px(x+2,y+2.6,'#ffffff')
    top=binary_dilation(wm,iterations=1)&~wm&c.rect(0,0,W,y+(0 if fem else -2)); c.fill(top,dk); 
    if fem: c.fill(c.line([(x+s*w,y-2),(x+s*(w+2.6),y-4.4)],2),dk)
    c.fill(c.line([(x-w*.5,y+h*.8+1),(x+w*.5,y+h*.8+1)]),mixc('#a0604c',dk,.2),130)
def brow(c,x,y,s,col,ex,fem):
    a={'angry':3.2,'sad':-3,'hurt':-2.5,'surprise':-1}.get(ex,-.4); l={'surprise':-3,'happy':-1.5}.get(ex,0); w=6.4
    c.fill(c.path([(x-s*w,y+a+l),(x,y-1.4+l),(x+s*w,y-a*.45+l)],.9 if fem else 1.5,.6 if fem else 1.0),mixc(col,'#1a0c20',.45))
def portrait(g,ex='neutral'):
    c=C(W,H); f=g.get('fem',1); sk=ramp(g['skin'],6,.62); hc=g['hc']; hr=ramp(hc,6,1.15); hair=g['hair']; child=g.get('child',0)
    cx=56; fy=56+(4 if child else 0); fw=21+(0 if f else 1)+g.get('wide',0)*.9; chin=fy+(25 if f else 28)-(3 if child else 0)
    # ---- back hair
    if hair in('long','longwhite'): c.part(c.blob([(cx-26,fy-20),(cx,fy-36),(cx+26,fy-20),(cx+31,fy+20),(cx+36,H+4),(cx+10,H+6),(cx-10,H+6),(cx-36,H+4),(cx-31,fy+20)]),hr,16,amb=-.22)
    if hair=='pony': c.part(c.path([(cx+14,fy-28),(cx+36,fy-26),(cx+40,fy+6),(cx+34,fy+44)],9,2),hr,8,amb=-.08); c.part(c.ell(cx+20,fy-29,4,5),'#d9a441',3)
    if hair=='bob': c.part(c.blob([(cx-27,fy-14),(cx,fy-34),(cx+27,fy-14),(cx+29,fy+16),(cx+20,fy+28),(cx-20,fy+28),(cx-29,fy+16)]),hr,12,amb=-.25)
    if hair=='braid': [c.part(c.ell(cx+s*(27+math.sin(i)*1.5),fy+18+i*9,6.4-i*.5,5.6),hr,5,amb=-.05) for s in(-1,1) for i in range(5)]; [c.part(c.ell(cx+s*26,fy+59,5,3),'#d65a4a',3) for s in(-1,1)]
    if g.get('cape'): c.part(c.blob([(cx-24,96),(cx+24,96),(cx+50,112),(cx+56,H+6),(cx-56,H+6),(cx-50,112)]),g['cape'],14,amb=-.15)
    if g.get('quiver'): c.part(c.cap(cx+34,H,cx+42,84,7),'#7b4a2b',5); [c.part(c.path([(cx+38+i*5,84),(cx+40+i*5,70-i*2)],1,1),'#cbb89a',1) or 0 if False else c.part(c.poly([(cx+36+i*5,76),(cx+40+i*5,66),(cx+44+i*5,76)]),'#efe6d2',2) for i in range(3)]
    # ---- neck & shoulders
    c.part(c.poly([(cx-8,chin-8),(cx+8,chin-8),(cx+9,104),(cx-9,104)]),sk,9,amb=-.25)
    sw=(34 if f else 41)+g.get('wide',0)*4-(7 if child else 0); main=g['main']; sub=g['sub']; trim=g['trim']
    sy=101-(3 if g.get('tall') else 0)
    body=c.blob([(cx-10,sy-5),(cx+10,sy-5),(cx+sw*.75,sy+3),(cx+sw,sy+13),(cx+sw+5,H+8),(cx-sw-5,H+8),(cx-sw,sy+13),(cx-sw*.75,sy+3)])
    fit=g['fit']; c.part(body,g.get('sleeve',main) if fit in('vest','dress') else main,13)
    if fit in('vest','dress'): c.part(c.blob([(cx-17,sy-1),(cx-7,sy+2),(cx,sy+16),(cx+7,sy+2),(cx+17,sy-1),(cx+24,sy+10),(cx+24,H+8),(cx-24,H+8),(cx-24,sy+10)]),main,9); c.part(c.poly([(cx-8,sy-3),(cx+8,sy-3),(cx,sy+15)]),sub,4)
    elif fit=='armor':
        mt=ramp(g.get('metal','#aab8c8'),6,1.35); c.part(c.blob([(cx-22,sy),(cx,sy+7),(cx+22,sy),(cx+25,H+8),(cx-25,H+8)]),mt,14); c.tint(c.line([(cx,sy+8),(cx,H)],1),'#23304a',.6); c.part(c.path([(cx-19,sy),(cx,sy+8),(cx+19,sy)],1.8,1.8),trim,2)
        [ (c.part(c.blob([(cx+s*22,sy-1),(cx+s*(sw+2),sy+3),(cx+s*(sw+9),sy+17),(cx+s*(sw-4),sy+23),(cx+s*22,sy+16)]),mt,8),c.part(c.path([(cx+s*24,sy+16),(cx+s*(sw-3),sy+22),(cx+s*(sw+8),sy+16)],1.4,1.2),trim,1.5)) for s in(-1,1)]
    elif fit in('robe','coat'):
        [c.part(c.poly([(cx+s*3,sy+14),(cx+s*8,sy-7),(cx+s*15,sy-8),(cx+s*20,sy+2),(cx+s*10,H+4),(cx+s*1,H+4)]),mixc(main,trim,.12),6) for s in(-1,1)]; c.part(c.poly([(cx-7,sy-4),(cx+7,sy-4),(cx+2,H),(cx-2,H)]),sub,4)
        [c.fill(c.line([(cx+s*15,sy-7),(cx+s*20,sy+2),(cx+s*10,H)],1),trim) for s in(-1,1)]
    else: c.part(c.poly([(cx-9,sy-4),(cx+9,sy-4),(cx,sy+18)]),sub,4); c.fill(c.line([(cx-9,sy-4),(cx,sy+18),(cx+9,sy-4)],1),trim)
    if g.get('satchel'): c.part(c.path([(cx-26,sy+2),(cx,sy+17),(cx+20,H+4)],2.4,2.4),'#7b4a2b',2.5)
    if g.get('cape'): c.part(c.path([(cx-26,sy+1),(cx-12,sy+6),(cx-4,sy+9)],3,2),g['cape'],3); c.part(c.path([(cx+26,sy+1),(cx+12,sy+6),(cx+4,sy+9)],3,2),g['cape'],3); c.part(c.ell(cx,sy+9,4,4),trim,3); c.part(c.ell(cx,sy+9,1.8,1.8),'#5fb8d8',2)
    if g.get('fur'):
        rs=np.random.RandomState(3); n=rs.rand(H,W)*.35-.17
        for i in range(13): a=i/12*2-1; c.part(c.ell(cx+a*(sw+1),sy+4+abs(a)**2*9-(1-abs(a))*2,8,7),g['fur'],6,tex=n)
    if g.get('scarf'): c.part(c.blob([(cx-20,sy-8),(cx,sy-3),(cx+20,sy-8),(cx+22,sy+4),(cx,sy+12),(cx-22,sy+4)]),g['scarf'],6); c.tint(c.path([(cx-19,sy-2),(cx,sy+4),(cx+18,sy-3)],.8,.8),'#3a0818',.4); c.part(c.path([(cx+13,sy+4),(cx+20,sy+16),(cx+16,H+4)],6,6),g['scarf'],5)
    # ---- ears, face
    for s in(-1,1): c.part(c.ell(cx+s*(fw+.5),fy+3,3.4,6),sk,4,amb=-.05)
    jaw=.55 if f else .68
    face=c.blob([(cx-fw,fy-10),(cx-fw*.6,fy-24),(cx+fw*.6,fy-24),(cx+fw,fy-10),(cx+fw*.97,fy+6),(cx+fw*jaw,chin-5),(cx+4,chin),(cx-4,chin),(cx-fw*jaw,chin-5),(cx-fw*.97,fy+6)])
    c.part(face,sk,20,contrast=.7,amb=.12)
    c.tint(face&c.poly([(cx+fw*.55,fy-24),(cx+fw+3,fy-24),(cx+fw+3,chin+2),(cx+6,chin+2),(cx+fw*.72,fy+8)]),'#8a4a6a',.13)
    ey=fy+5+(1 if child else 0); exx=10.2; ec=g.get('eye','#5a3a2a')
    for s in(-1,1):
        c.fill(c.ell(cx+s*12.5,ey+9.5,4.6,2.3)&face,'#f0705a',70 if ex not in('happy','surprise') else 105)
        eye(c,cx+s*exx,ey,s,ec,ex,1.08 if child else (1 if f else .9),f); brow(c,cx+s*exx,ey-10.5-(0 if f else -1.4),-s,hc if hair!='bald' else '#b8b0a8',ex,f)
    c.fill(c.line([(cx+.5,ey+7),(cx+1.6,ey+9)],1),sk[1]); c.px(cx-1,ey+7,sk[5])
    my=ey+14.5+(0 if f else 1.5); mc='#8a3038'
    if ex=='happy': m=c.blob([(cx-6,my-1),(cx,my),(cx+6,my-1),(cx+3,my+4),(cx-3,my+4)]); c.fill(m,mc); c.fill(m&c.rect(cx-5,my-2,cx+5,my),'#ffffff'); c.fill(m&c.rect(cx-3,my+3,cx+3,my+5),'#e07a78')
    elif ex=='surprise': c.fill(c.ell(cx,my+1.4,2.8,3.4),mc)
    elif ex=='hurt': c.fill(c.blob([(cx-4,my+2),(cx,my-1),(cx+4,my+2),(cx+2,my+4),(cx-2,my+4)]),mc)
    elif ex=='sad': c.fill(c.path([(cx-4,my+2),(cx,my+.4),(cx+4,my+2)],.7,.7),mc)
    elif ex=='angry': c.fill(c.path([(cx-5,my+1.8),(cx,my+.2),(cx+5,my+1.4)],.9,.9),mc); c.fill(c.line([(cx-3,my+4),(cx+3,my+4)]),sk[1])
    else: c.fill(c.path([(cx-4,my+.2),(cx,my+1.2),(cx+4.5,my-.4)],.7,.6),mc); c.fill(c.line([(cx-2,my+4),(cx+2,my+4)]),sk[1])
    if ex=='sad' and g.get('tear'): c.fill(c.path([(cx-13,ey+7),(cx-14,ey+15)],1,1.8),'#bfe6ff')
    if g.get('beard'):
        n=np.random.RandomState(2).rand(H,W)*.3-.15; br=ramp(g['beard'],6,1.1)
        c.part(c.blob([(cx-fw-1,fy+4),(cx-fw*.72,fy+15),(cx-7,my-3),(cx,my-5),(cx+7,my-3),(cx+fw*.72,fy+15),(cx+fw+1,fy+4),(cx+fw*.9,chin+3),(cx+7,chin+14),(cx,chin+17),(cx-7,chin+14),(cx-fw*.9,chin+3)]),br,10,tex=n); c.fill(c.path([(cx-5,my+1),(cx,my+(3 if ex=='happy' else 1)),(cx+5,my+1)],1.1,1.1),'#5a2428')
    if g.get('stache'): [c.part(c.path([(cx+s*1,my-4),(cx+s*8,my-3.5),(cx+s*14,my-7)],2.6,.9),g['stache'],2.4) for s in(-1,1)]
    if g.get('glasses'):
        for s in(-1,1): ring=c.ell(cx+s*exx,ey+.5,9.2,9)&~c.ell(cx+s*exx,ey+.5,7.9,7.7); c.fill(ring,'#e2c36a'); c.fill(c.poly([(cx+s*exx-6,ey-2),(cx+s*exx-1,ey-7),(cx+s*exx+1,ey-7),(cx+s*exx-6,ey+1)]),'#ffffff',70)
        c.fill(c.line([(cx-1.5,ey-1),(cx+1.5,ey-1)],1),'#e2c36a')
    if g.get('mark'): c.fill(c.poly([(cx-16,ey+8),(cx-9,ey+10),(cx-15,ey+12)]),g['mark'])
    # ---- front hair
    T=fy-34
    def lock(pts,amb=0,show=None): c.part(c.blob(pts),hr,7,amb=amb,show=show)
    if hair!='bald':
        crown=c.blob([(cx-fw-5,fy+1),(cx-fw-6,fy-16),(cx-15,T-1),(cx,T-4),(cx+15,T-1),(cx+fw+6,fy-16),(cx+fw+5,fy+1),(cx+fw-1,fy-8),(cx+13,fy-17),(cx-4,fy-15),(cx-15,fy-17),(cx-fw+1,fy-8)])
        c.part(crown,hr,15)
        if hair in('long','longwhite','bob'):
            L={'bob':24,'long':46,'longwhite':58}[hair]
            for s in(-1,1): lock([(cx+s*(fw-5),fy-18),(cx+s*(fw+5),fy-14),(cx+s*(fw+8),fy+L*.6),(cx+s*(fw+4),fy+L),(cx+s*(fw-1),fy+L*.6),(cx+s*(fw-2),fy-2)])
        B={'messy':[(-16,-2,-8),(-7,1,-14),(3,-1,-3),(13,0,8),(20,3,18)],'curly':[(-15,-5,-15),(-4,-6,-5),(8,-5,6),(18,-2,18)],'short':[(-14,-6,-18),(-2,-9,-8),(10,-8,6),(18,-3,20)],'crop':[(0,-15,0)],'pony':[(-15,2,-18),(-5,-1,-10),(7,-7,12),(17,1,20)],'braid':[(-13,-3,-19),(-1,-3,-7),(9,-4,8),(16,-1,20)],'bob':[(-14,-1,-15),(-5,1,-6),(4,0,3),(13,-1,14)],'long':[(-14,1,-20),(-4,-5,-11),(8,-6,13),(16,1,21)],'longwhite':[(-14,0,-16),(-5,2,-6),(4,1,3),(13,0,15)]}[hair]
        for x,y,tx in B: lock([(cx+x-6,fy-36),(cx+x+6,fy-36),(cx+(x+tx)/2+4.5,fy-13),(cx+tx,fy+y),(cx+(x+tx)/2-4.5,fy-13)],0,crown|c.rect(0,fy-20,W,H))
        if hair in('messy','curly'):
            for i in range(9): a=math.pi*(1.05+i*.1125*.98); r=25 if hair=='messy' else 27; X,Y=cx+math.cos(a)*r*1.05,fy-13+math.sin(a)*r*.86; lock([(X-7,Y+2),(X-2,Y-6),(X+6,Y-4),(X+7,Y+4),(X,Y+7)]) if hair=='curly' else c.part(c.poly([(X-7*math.sin(-a),Y-7*math.cos(a)),(X+math.cos(a+.35)*10,Y+math.sin(a+.35)*10),(X+7*math.sin(-a),Y+7*math.cos(a))]),hr,5)
            if hair=='curly': [lock([(cx+s*(fw+1),fy-8),(cx+s*(fw+9),fy-2),(cx+s*(fw+7),fy+9),(cx+s*fw,fy+10)]) for s in(-1,1)]
        if hair in('short','pony','braid'): [lock([(cx+s*(fw-2),fy-16),(cx+s*(fw+4),fy-10),(cx+s*(fw+2),fy+(8 if hair=='short' else 18)),(cx+s*(fw-1),fy+2)]) for s in(-1,1)]
        c.part(crown,hr,15,edge=False,show=c.poly([(0,0),(W,0)]+[(W-i*4,fy-25+(6 if i%2 else 0)) for i in range(29)])); [c.tint(c.path([(cx+q*.35,T),(cx+q*.8,fy-26),(cx+q,fy-17)],.5,.5)&crown,"#1a0c28",.2) for q in(-17,-10,-3,5,12,18)]
        # sheen band
        Y,X=np.mgrid[0:H,0:W]; band=np.abs(Y-(T+13+((X-cx)/9.)**2+np.sin(X*.9)*1.6))<1.7; top=(crown)&band&(np.sin(X*.55+1)>-.45); c.tint(top,'#fff6e0',.5)
    t=g.get('hat')
    if t=='beret': c.part(c.blob([(cx-30,fy-17),(cx-25,T-9),(cx,T-17),(cx+28,T-9),(cx+36,fy-21),(cx+16,fy-24),(cx-12,fy-22)]),g['hatc'],11); c.part(c.path([(cx+20,fy-25),(cx+36,T-14),(cx+50,T-14)],5,1.5),g.get('feather','#f3efe0'),4); c.tint(c.path([(cx+20,fy-25),(cx+36,T-14),(cx+48,T-14)],.5,.5),'#8a7a60',.5); c.part(c.ell(cx+19,fy-25,3.6,3.6),trim,3)
    if t=='turban':
        c.part(c.blob([(cx-28,fy-13),(cx-30,T+2),(cx-10,T-15),(cx+14,T-14),(cx+31,T+4),(cx+28,fy-13),(cx,fy-20)]),g['hatc'],14)
        for a,b_ in(((-28,-16),(16,-46)),((-29,-26),(2,-48)),((28,-16),(-6,-34)),((30,-26),(6,-44))): c.tint(c.path([(cx+a[0],fy+a[1]),(cx+(a[0]+b_[0])/2,fy+(a[1]+b_[1])/2-4),(cx+b_[0],fy+b_[1])],.8,.8),'#28081c',.4)
        c.part(c.ell(cx,fy-24,5,5.6),trim,3); c.part(c.ell(cx,fy-24,3,3.6),'#49c1a4',3)
    if t=='hood': c.part(c.blob([(cx-34,96),(cx-34,fy-14),(cx-18,T-10),(cx,T-15),(cx+18,T-10),(cx+34,fy-14),(cx+34,96),(cx+24,100),(cx+25,fy-6),(cx+16,fy-23),(cx,fy-28),(cx-16,fy-23),(cx-25,fy-6),(cx-24,100)]),g['hatc'],9)
    if t=='cap': c.part(c.blob([(cx-27,fy-14),(cx-24,T-6),(cx,T-13),(cx+24,T-6),(cx+27,fy-14),(cx,fy-20)]),g['hatc'],11); c.part(c.path([(cx-24,fy-14),(cx,fy-18),(cx+24,fy-14)],3.4,3.4),mixc(g['hatc'],'#201020',.25),3)
    if t=='wide': c.part(c.blob([(cx-22,fy-20),(cx-17,T-14),(cx+17,T-14),(cx+22,fy-20)]),g['hatc'],9); c.part(c.ell(cx,fy-18,42,8),g['hatc'],6); c.part(c.path([(cx-20,fy-24),(cx,fy-21),(cx+20,fy-24)],2.2,2.2),g.get('band','#b8453a'),2)
    if t=='helm':
        mt=ramp('#aeb9c6',6,1.35); c.part(c.blob([(cx-27,fy+16),(cx-28,fy-16),(cx,T-12),(cx+28,fy-16),(cx+27,fy+16),(cx+20,fy+14),(cx+19,fy-9),(cx+3,fy-13),(cx,fy-3),(cx-3,fy-13),(cx-19,fy-9),(cx-20,fy+14)]),mt,10); c.part(c.path([(cx,T-8),(cx+14,T-16),(cx+32,T-2)],5,2),'#b43a3a',4)
    if g.get('band0'): c.part(c.path([(cx-fw-3,fy-14),(cx,fy-21),(cx+fw+3,fy-14)],2.4,2.4),g['band0'],2)
    if g.get('horn'): [c.part(c.path([(cx+s*18,T+4),(cx+s*30,T-6),(cx+s*28,T-20)],5,1.2),'#e8dcc0',4) for s in(-1,1)]
    c.outline(); return c.img()
MALE={'theo','vasco','ur','lio','villager_m','farmer','elder_m','child_m','guard','knight','shopkeeper','scholar_m','sailor','fisher','miner','smith','desert_m','snow_m','forest_m','noble','priest','bandit','aldric','mentor','magnate','prince','chief','foreman','wolfman'}
EX=['neutral','happy','sad','angry','surprise','hurt']
if __name__=='__main__':
    out='public/assets/portraits'; os.makedirs(out,exist_ok=True)
    HEROES['zaira']['mark']='#d1913a'
    for k,g in {**HEROES,**NPCS}.items():
        g=dict(g); g['fem']=0 if k in MALE else 1
        if k=='lio' or k=='child_m' or k=='theo': g['fem']=.0
        ex=EX if k in HEROES or k in('ivel','aldric','mentor','granny','magnate','chief','prince','foreman','sister') else EX[:1]
        sheet([portrait(g,e) for e in ex],len(ex)).save(f'{out}/{k}.png')

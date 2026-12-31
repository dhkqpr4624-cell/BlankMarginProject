"""Pixel-art drawing toolkit. Shapes are hard-edged masks; volume comes from an
inflated-height normal map quantised to a small hue-shifted colour ramp."""
import numpy as np, colorsys
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt, binary_dilation, gaussian_filter

def hx(h):
    if not isinstance(h,str): return tuple(h[:3])
    h=h.lstrip('#'); h=''.join(q*2 for q in h) if len(h)==3 else h; return tuple(int(h[i:i+2],16) for i in (0,2,4))
def ramp(base,n=5,contrast=1.0):
    r,g,b=[c/255 for c in hx(base)]; h,l,s=colorsys.rgb_to_hls(r,g,b); out=[]
    for i in range(n):
        t=(i-(n-1)*0.55)/(n-1)*contrast
        # shadows drift to violet-blue, lights drift to warm yellow
        tgt=0.70 if t<0 else 0.13; d=((tgt-h+0.5)%1)-0.5
        warm=0.02<h<0.17 and l>0.45
        hh=(h+d*min(abs(t)*0.28,0.16)*(0.22 if warm and t<0 else 1))%1
        ll=max(0.04,min(0.97,l+t*(0.62 if t<0 else 0.52)*(0.35+l*0.9 if t<0 else 1.0-l*0.45)))
        ss=max(0,min(1,s*(1.0+((-0.42 if warm else 0.15) if t<0 else -0.12)*abs(t)*2)))
        out.append(tuple(int(c*255) for c in colorsys.hls_to_rgb(hh,ll,ss)))
    return out
def mixc(a,b,t): a,b=hx(a),hx(b); return tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3))

BAYER=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-0.47
def spline(pts,closed=True,n=8):
    P=np.array(pts,float); N=len(P); out=[]
    for i in range(N if closed else N-1):
        p0=P[(i-1)%N] if closed or i>0 else P[i]; p1=P[i]; p2=P[(i+1)%N]; p3=P[(i+2)%N] if closed or i<N-2 else p2
        for k in range(n):
            t=k/n; out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    if not closed: out.append(P[-1])
    return [tuple(p) for p in out]

class C:
    """Canvas. All coords in pixels."""
    def __init__(s,w,h): s.w,s.h=w,h; s.oy=0; s.a=np.zeros((h,w,4),np.uint8)
    # masks
    def _m(s): im=Image.new('L',(s.w,s.h)); return im,ImageDraw.Draw(im)
    def poly(s,pts): im,d=s._m(); d.polygon([(float(x),float(y)+s.oy) for x,y in pts],fill=1); return np.array(im)>0
    def blob(s,pts,n=8): return s.poly(spline(pts,True,n))
    def ell(s,cx,cy,rx,ry,rot=0):
        Y,X=np.mgrid[0:s.h,0:s.w]; x=X-cx; y=Y-cy-s.oy
        if rot: c,sn=np.cos(rot),np.sin(rot); x,y=x*c+y*sn,-x*sn+y*c
        return (x/rx)**2+(y/ry)**2<=1.0
    def rect(s,x0,y0,x1,y1):
        y0+=s.oy; y1+=s.oy
        m=np.zeros((s.h,s.w),bool); m[max(0,int(round(y0))):max(0,int(round(y1))+1),max(0,int(round(x0))):max(0,int(round(x1))+1)]=1; return m
    def cap(s,x0,y0,x1,y1,r0,r1=None):
        y0+=s.oy; y1+=s.oy
        r1=r0 if r1 is None else r1
        Y,X=np.mgrid[0:s.h,0:s.w].astype(float); dx,dy=x1-x0,y1-y0; L=dx*dx+dy*dy+1e-6
        t=np.clip(((X-x0)*dx+(Y-y0)*dy)/L,0,1); return np.hypot(X-x0-dx*t,Y-y0-dy*t)<=r0+(r1-r0)*t
    def path(s,pts,r0,r1=None,n=8):
        r1=r0 if r1 is None else r1; P=spline(pts,False,n); m=np.zeros((s.h,s.w),bool); N=len(P)-1
        for i in range(N): m|=s.cap(*P[i],*P[i+1],r0+(r1-r0)*i/N,r0+(r1-r0)*(i+1)/N)
        return m
    def line(s,pts,w=1): im,d=s._m(); d.line([(float(x),float(y)+s.oy) for x,y in pts],fill=1,width=w); return np.array(im)>0
    # paint
    def part(s,m,col,R=6,edge=True,dither=0.0,light=(-0.45,-0.75,0.55),amb=0.0,contrast=1.0,tex=None,clip=None,flat=None,n=5,show=None):
        if clip is not None: m=m&clip
        if not m.any(): return m
        rp=[hx(q) for q in col] if isinstance(col,list) else ramp(col,n,contrast); n=len(rp)
        if flat is not None: idx=np.full(m.shape,flat)
        else:
            pad=np.pad(m,1); d=edt(pad)[1:-1,1:-1]; t=np.clip(d/R,0,1); h=np.sqrt(1-(1-t)**2)*R
            if R>=7: h=gaussian_filter(h,min(2.6,R/6.5))
            gy,gx=np.gradient(h); nz=1.0; L=np.sqrt(gx*gx+gy*gy+nz)
            lx,ly,lz=light; ln=(lx*lx+ly*ly+lz*lz)**.5
            v=(-gx*lx-gy*ly+nz*lz)/L/ln
            v=v*0.95+0.12+amb
            if tex is not None: v=v+tex
            Y,X=np.mgrid[0:s.h,0:s.w]; v=v+BAYER[Y%4,X%4]*dither
            idx=np.clip((v*n).astype(int),0,n-1)
        if show is not None: m=m&show
        if edge:
            # darken what lies underneath along this part's border: keeps forms legible
            ring=binary_dilation(m)&~m&(s.a[...,3]>0)
            s.a[ring,:3]=(s.a[ring,:3]*0.62).astype(np.uint8)
        pal=np.array(rp,np.uint8); s.a[m,:3]=pal[idx[m]]; s.a[m,3]=255
        return m
    def px(s,x,y,col,a=255):
        x,y=int(round(x)),int(round(y+s.oy))
        if 0<=x<s.w and 0<=y<s.h: s.a[y,x]=(*hx(col),a)
    def fill(s,m,col,a=255):
        if a==255: s.a[m]=(*hx(col),255)
        else:
            t=a/255; s.a[m,:3]=(s.a[m,:3]*(1-t)+np.array(hx(col))*t).astype(np.uint8); s.a[m,3]=np.maximum(s.a[m,3],a)
    def tint(s,m,col,t): m=m&(s.a[...,3]>0); s.a[m,:3]=(s.a[m,:3]*(1-t)+np.array(hx(col))*t).astype(np.uint8)
    def outline(s,col=None,dark=0.32):
        al=s.a[...,3]>0; st=np.array([[0,1,0],[1,1,1],[0,1,0]],bool); ring=binary_dilation(al,st)&~al
        ys,xs=np.nonzero(ring); src=s.a.copy()
        for y,x in zip(ys,xs):
            if col is not None: s.a[y,x]=(*hx(col),255); continue
            acc=[src[yy,xx,:3] for yy,xx in((y-1,x),(y+1,x),(y,x-1),(y,x+1)) if 0<=yy<s.h and 0<=xx<s.w and src[yy,xx,3]>0]
            c=np.min(np.array(acc,float),0)*dark; s.a[y,x]=(int(c[0]+8),int(c[1]+4),int(c[2]+16),255)
    def img(s): return Image.fromarray(s.a,'RGBA')
    def paste(s,o,dx=0,dy=0):
        for y in range(o.h):
            yy=y+dy
            if not 0<=yy<s.h: continue
            for x in range(o.w):
                xx=x+dx
                if 0<=xx<s.w and o.a[y,x,3]: s.a[yy,xx]=o.a[y,x]
def sheet(frames,cols):
    w,h=frames[0].size; rows=(len(frames)+cols-1)//cols; im=Image.new('RGBA',(w*cols,h*rows))
    for i,f in enumerate(frames): im.paste(f,((i%cols)*w,(i//cols)*h))
    return im

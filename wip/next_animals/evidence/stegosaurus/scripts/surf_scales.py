# Digitises the ground scales of Christiansen & Tschopp 2010 Fig. 4 and the rosette of Fig. 5.
# Hand-read centre and half-widths of every scale (native pixels); the outline is the ellipse cut where a
# neighbour comes closer (power-weighted bisector, 0.5 px kept as groove).
import json, math, sys, numpy as np
from PIL import Image, ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
IMG=B+'papers/christiansen_tschopp2010/img/'
S4=[ # cx,cy,rx,ry,clear(1)/faint(0)
(221,104,15.5,19.5,1),(247,125,17,16.5,1),(272,100,15,16,1),(302,104,14.5,18.5,1),(227,146,13,16.5,1),
(251,155,12.5,14.5,1),(275,151,13,16.5,1),(280,125,11,11.5,1),(302,141,13,16.5,1),(331,127,15.5,16,1),
(297,170,13.5,15.5,1),(331,163,18.5,18.5,1),(359,143,11.5,12.5,1),(358,107,13,13,1),(363,170,12,14,1),
(265,177,13.5,12.5,1),(233,176,14,16,1),(314,198,13.5,17,1),(286,197,14.5,14.5,1),(248,200,12,13,1),
(274,219,12.5,15.5,1),(300,220,11,11.5,1),(243,227,18,15.5,1),(117,155,12.5,15.5,1),(72,155,14.5,16.5,1),
(48,149,14,14.5,1),(27,138,8.5,12,1),(38,183,13,16,1),(21,166,9.5,13.5,0),(163,160,12,15.5,1),
(178,146,13.5,15,0),(410,222,18.5,20,1),(434,207,14,15,1),(420,147,11.5,11.5,1),(428,123,12.5,14,1),
(411,104,14.5,14,0),(91,250,13.5,14.5,1),(120,264,14,11.5,1),(376,188,9,11.5,1),(386,162,9,14,0),
(139,71,13.5,16,1),(147,101,14.5,16,1),(120,90,13.5,14,1),(97,76,14,16,1),(97,107,15,14.5,1),
(69,97,13.5,15.5,0),(69,124,15,15,1),(95,138,13,16,1),(121,120,14,15.5,1),(146,140,12.5,18,1),
(161,119,14.5,17.5,1),(184,101,12,15,1),(204,130,14.5,18.5,1),(163,81,11,16.5,1),(183,75,10,14.5,0),
(96,46,14.5,15.5,0),(68,43,12.5,14.5,1),(40,28,15.5,16.5,1),(34,55,12.5,12,1),(93,172,13,17,0),
(66,185,14,14,0),(208,187,11.5,13,0),(252,93,10.5,15,0),(190,160,11,13,0),(118,185,13,14,0),
(339,200,13,13,0),(355,193,8,8,0),(150,170,9,10,0)]

PX4=296-148; MM4=20.0  # replaced by measured bar below
def bar(im,thr=250):
    a=np.asarray(im).astype(int); m=a>=thr
    best=None
    for y in range(a.shape[0]):
        r=np.where(m[y])[0]
        if len(r)<20: continue
        run=np.split(r,np.where(np.diff(r)>1)[0]+1); L=max(run,key=len)
        if best is None or len(L)>best[0]: best=(len(L),L[0],L[-1],y)
    return best
def cells(S,n=40,groove=0.6):
    out=[]
    for i,(cx,cy,rx,ry,c) in enumerate(S):
        pts=[]
        for k in range(n):
            t=2*math.pi*k/n; ux,uy=math.cos(t),math.sin(t)
            r=1/math.sqrt((ux/rx)**2+(uy/ry)**2)
            # reduce r until this point is not closer (relative to size) to a neighbour
            for j,(dx,dy,sx,sy,_) in enumerate(S):
                if j==i or abs(dx-cx)>60 or abs(dy-cy)>60: continue
                lo,hi=0,r
                def f(q):
                    x,y=cx+ux*q,cy+uy*q
                    return math.hypot((x-cx)/rx,(y-cy)/ry)-math.hypot((x-dx)/sx,(y-dy)/sy)
                if f(r)>0:
                    for _ in range(25):
                        m=(lo+hi)/2
                        if f(m)>0: hi=m
                        else: lo=m
                    r=max(lo-groove,2)
            pts.append((cx+ux*r,cy+uy*r))
        out.append(pts)
    return out
def area(p):
    a=np.array(p); x,y=a[:,0],a[:,1]; return 0.5*abs(np.dot(x,np.roll(y,-1))-np.dot(y,np.roll(x,-1)))
def feret(p):
    a=np.array(p); best=(1e9,0,0); mx=0
    for k in range(0,180,3):
        t=math.radians(k); d=a@np.array([math.cos(t),math.sin(t)]); w=d.max()-d.min()
        best=min(best,(w,k)); mx=max(mx,w)
    return mx,best[0]
if __name__=='__main__':
    im=Image.open(IMG+'f-003.jpg').convert('L'); b=bar(im); print('bar fig4',b); s4=b[0]/20.0
    C=cells(S4)
    Z=5; o=im.resize((im.width*Z,im.height*Z),Image.LANCZOS).convert('RGB'); d=ImageDraw.Draw(o)
    for (p,s,i) in zip(C,S4,range(len(C))):
        q=[(x*Z,y*Z) for x,y in p]; d.line(q+[q[0]],fill=(255,60,40) if s[4] else (80,170,255),width=3); d.text((s[0]*Z-8,s[1]*Z-6),str(i),fill=(255,255,0))
    o.save(B+'work_surface/ct/ov4.png'); print(o.size)
    A=[area(p)/s4**2 for p in C]; eq=[2*math.sqrt(a/math.pi) for a in A]; F=[feret(p) for p in C]
    print('n',len(C),'eq diam mm: median %.2f mean %.2f sd %.2f min %.2f max %.2f'%(np.median(eq),np.mean(eq),np.std(eq),min(eq),max(eq)))
    print('long mm median %.2f, short %.2f, ratio %.2f'%(np.median([f[0] for f in F])/s4,np.median([f[1] for f in F])/s4,np.median([f[0]/f[1] for f in F])))
    P=np.array([(s[0],s[1]) for s in S4],float); D=np.hypot(*(P[:,None]-P[None]).transpose(2,0,1)); np.fill_diagonal(D,1e9)
    print('nearest neighbour centre distance mm median %.2f'%(np.median(D.min(1))/s4))

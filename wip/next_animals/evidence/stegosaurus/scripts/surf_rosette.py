import sys, math, numpy as np
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from surf_scales import *
BIG=[(141,176),(141,164),(147,153),(158,146),(172,139),(186,132),(200,126),(216,123),(232,126),(246,132),(262,141),(278,151),(292,162),(305,174),(315,187),(322,201),(325,215),(323,230),(317,243),(307,252),(294,257),(278,259),(260,259),(242,257),(224,252),(206,247),(190,241),(174,234),(161,225),(151,214),(144,202),(141,189)]
RING=[ # cx,cy,rx,ry,angle deg (image y down), clear
(84,112,17,17,0,1),(120,98,22.5,18,25,1),(164,110,20,14.5,12,1),(209,106,25,12,8,1),(257,119,24,13,33,1),(302,143,24,13.5,38,1),
(343,184,23,15,42,1),(351,222,22,15,30,0),(338,262,20,15,30,0),(290,278,24,13.5,10,0),(240,275,22,13.5,12,0),(190,262,24,14.5,22,1),
(143,239,21,14,38,1),(122,212,19,15,15,1),(109,180,27,16,8,0),(113,151,27,13,8,1)]
def poly(e,n=28):
    cx,cy,rx,ry,a,_=e; a=math.radians(a); P=[]
    for k in range(n):
        t=2*math.pi*k/n; x,y=rx*math.cos(t),ry*math.sin(t); P.append((cx+x*math.cos(a)-y*math.sin(a),cy+x*math.sin(a)+y*math.cos(a)))
    return P
def clip(P,big,others,c,gap=0.8):
    # pull every point towards the centre until it is outside the large scale and nearer to its own ellipse than to others'
    out=[]
    A=np.array(big,float); Bn=np.roll(A,-1,0)
    def near(x,y):   # signed distance to the large scale, negative inside
        ab=Bn-A; ap=np.array([x,y])-A; t=np.clip((ap*ab).sum(1)/(ab**2).sum(1),0,1); q=A+ab*t[:,None]; dd=np.hypot(*(np.array([x,y])-q).T).min()
        ins=False
        for (x1,y1),(x2,y2) in zip(A,Bn):
            if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: ins=not ins
        return -dd if ins else dd
    def rel(e,x,y):
        cx,cy,rx,ry,a,_=e; a=math.radians(a); dx,dy=x-cx,y-cy; u=dx*math.cos(a)+dy*math.sin(a); v=-dx*math.sin(a)+dy*math.cos(a); return math.hypot(u/rx,v/ry)
    for x,y in P:
        q=1.0
        while q>0.3:
            X=c[0]+(x-c[0])*q; Y=c[1]+(y-c[1])*q
            if near(X,Y)>gap and all(rel(e,X,Y)>rel(c,X,Y)+0.03 for e in others): break
            q-=0.02
        out.append((X,Y))
    return out
if __name__=='__main__':
    im=Image.open(IMG+'f-004.jpg').convert('L'); b=bar(im); print('bar fig5',b); s5=b[0]/10.0
    R=[clip(poly(e),BIG,[o for o in RING if o is not e],e) for e in RING]
    Z=4; o=im.resize((im.width*Z,im.height*Z),Image.LANCZOS).convert('RGB'); d=ImageDraw.Draw(o)
    d.line([(x*Z,y*Z) for x,y in BIG+BIG[:1]],fill=(255,60,40),width=4)
    for i,(p,e) in enumerate(zip(R,RING)):
        d.line([(x*Z,y*Z) for x,y in p+p[:1]],fill=(255,170,0) if e[5] else (80,170,255),width=3); d.text((e[0]*Z-6,e[1]*Z-6),str(i),fill=(255,255,0))
    o.save(B+'work_surface/ct/ov5.png')
    f=feret(BIG); print('large scale mm long %.1f short %.1f area %.0f'%(f[0]/s5,f[1]/s5,area(BIG)/s5**2))
    for p in R:
        f=feret(p); print('ring %.1f x %.1f'%(f[0]/s5,f[1]/s5),end='; ')
    print()

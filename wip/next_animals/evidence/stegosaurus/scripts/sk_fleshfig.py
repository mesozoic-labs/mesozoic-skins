"""Recommended skin over the standing bones: side, top, front view and all sections."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
from sk_lib import E
from sk_flesh import STN,XS,TOPS,BOTS,HWS,outline,area,hw,limb_edge
from sk_body import HEAD
from sk_flesh import HIND,FORE
z=np.load(E+'standing_bones_sophie.npz'); v,f,b,n=z['v'].astype(float),z['f'],z['bone'],[str(q) for q in z['names']]
T=v[f]; a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); g=np.random.default_rng(1); k=g.choice(len(T),900000,p=a/a.sum()); u=g.random((900000,2)); s=np.sqrt(u[:,:1]); Q=(1-s)*T[k,0]+s*(1-u[:,1:])*T[k,1]+s*u[:,1:]*T[k,2]; L=b[k]
grp=np.array([0 if not q.startswith(('plate','spike','femur','shin','foot','humerus','forearm','hand','scapula')) else 1 if q.startswith(('plate','spike')) else 2 if q.startswith('scapula') else 3 for q in n])[L]
COL=[(176,150,105),(140,170,200),(60,150,80),(205,130,95)]; F=ImageFont.load_default(15); R=(200,0,0); G=(0,110,0)
S=430; X0=-3.05; W=int(6.0*S); H1=int(2.62*S); H2=int(1.5*S); I=Image.new('RGB',(W+int(1.75*S),H1+H2),'white'); d=ImageDraw.Draw(I); fx=lambda x:(x-X0)*S; fz=lambda q:(2.55-q)*S; fy=lambda y:H1+(.75-y)*S; ox=W+.87*S
for x in np.arange(-3,3,.25): d.line([(fx(x),0),(fx(x),H1+H2)],fill=(228,228,245)); d.text((fx(x)+2,2),'%.2f'%x,fill=(0,0,150),font=F)
for q in np.arange(0,2.6,.25): d.line([(0,fz(q)),(I.size[0],fz(q))],fill=(228,228,245)); d.text((2,fz(q)-16),'%.2f'%q,fill=(0,0,150),font=F)
for i in range(4):
    p=Q[grp==i][::2]
    for r in p: d.point((fx(r[0]),fz(r[2])),fill=COL[i]); d.point((fx(r[0]),fy(r[1])),fill=COL[i])
    for r in p[::2]: d.point((ox+r[1]*S,fz(r[2])),fill=COL[i])
hd=np.array(HEAD); xs=np.r_[XS,hd[1:,0]]; tp=np.r_[TOPS,hd[1:,1]]; bt=np.r_[BOTS,hd[1:,2]]; wd=np.r_[HWS.max(1),hd[1:,3]]
for q in (tp,bt): d.line([(fx(x),fz(y)) for x,y in zip(xs,q)],fill=R,width=2)
for sg in (1,-1): d.line([(fx(x),fy(sg*y)) for x,y in zip(xs,wd)],fill=R,width=2)
for LL in (HIND,FORE):
    A=np.array(LL)
    for sg in (1,-1):
        d.line([(fx(q[0]+sg*q[3]),fz(q[2])) for q in A],fill=G,width=2)
        for m in (1,-1): d.line([(ox+m*(q[1]+sg*q[4])*S,fz(q[2])) for q in A],fill=G,width=2)
g2=np.linspace(.0,1.9,400); 
for m in (1,-1): d.line([(ox+m*max(0,float(hw(XS,np.full(len(XS),q)).max()))*S,fz(q)) for q in np.linspace(.70,1.895,160)],fill=R,width=2)
d.text((ox-60,H1-30),'front view',fill=(0,0,0),font=F); I.save(E+'figures/computed_skin_over_bones_three_views.png'); print(I.size)
# sections
sc=250; cw=360; ch=330; nc=7; X=[q for q in XS if q>-2.0]; nr=-(-len(X)//nc); I=Image.new('RGB',(nc*cw,nr*ch),'white'); d=ImageDraw.Draw(I)
for i,x in enumerate(X):
    cx=(i%nc)*cw+cw//2; cy=(i//nc+1)*ch-8; z0=.66 if x>-.5 else 1.0; m=np.abs(Q[:,0]-x)<.016
    for j in range(4):
        for r in Q[m&(grp==j)]:
            if r[2]>z0-.02: d.point((cx+r[1]*sc,cy-(r[2]-z0)*sc),fill=COL[j])
    o=outline(x); d.line([(cx+y*sc,cy-(q-z0)*sc) for y,q in np.r_[o,o[:1]]],fill=R,width=1)
    for LL in (HIND,FORE):
        A=np.array(LL)[::-1]; pts=[]
        for q in np.linspace(max(A[0,2],z0),min(A[-1,2],1.36),40):
            c=[np.interp(q,A[:,2],A[:,j]) for j in (0,1,3,4)]; e=(x-c[0])/c[2]
            if abs(e)<1: pts.append((c[1]+c[3]*np.sqrt(1-e*e),q))
        for sg in (1,-1):
            if len(pts)>1: d.line([(cx+sg*y*sc,cy-(q-z0)*sc) for y,q in pts],fill=G)
    d.text((cx-cw//2+6,cy-ch+12),'x %.2f  %.3f m2'%(x,float(area(x)[0])),fill=(0,0,0),font=F)
    for q in np.arange(np.ceil(z0*5)/5,2,.2): d.line([(cx-cw//2+2,cy-(q-z0)*sc),(cx-cw//2+12,cy-(q-z0)*sc)],fill=(0,0,200)); d.text((cx-cw//2+14,cy-(q-z0)*sc-8),'%.1f'%q,fill=(0,0,200),font=ImageFont.load_default(11))
I.save(E+'figures/computed_skin_sections_over_bones.png'); print(I.size)

import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np, json; from scipy.spatial import ConvexHull; from scipy.optimize import least_squares
import mv_render as M
from PIL import Image,ImageDraw,ImageFont
A,R=M.A,M.R; F=ImageFont.load_default(size=13)
def long_axis(p,up):
    """line through the middles of the shaft slices between 25 and 75 % of the length"""
    o=p.mean(0); w,e=np.linalg.eigh(np.cov((p-o).T)); a=e[:,2]; a=a if a@up>0 else -a
    for _ in range(3):
        h=(p-o)@a; lo,hi=h.min(),h.max(); c=[]
        for f in np.linspace(.25,.75,11):
            m=np.abs(h-(lo+f*(hi-lo)))<0.02*(hi-lo); q=p[m]; c.append((np.percentile(q,2,0)+np.percentile(q,98,0))/2 if m.sum()>20 else None)
        c=np.array([x for x in c if x is not None]); o=c.mean(0); w,e=np.linalg.eigh(np.cov((c-o).T)); b=e[:,2]; a=b if b@up>0 else -b
    return o,a
def endpts(p,a,end,frac): 
    h=p@a; L=np.ptp(h); return p[h<h.min()+frac*L] if end=='low' else p[h>h.max()-frac*L]
def widest(q,a,want=None):
    """widest direction of a joint end in the plane across a (largest caliper)"""
    e1=np.cross(a,[0,0,1.]); 
    if np.linalg.norm(e1)<.1: e1=np.cross(a,[0,1.,0])
    e1/=np.linalg.norm(e1); e2=np.cross(a,e1); best=(0,None)
    for t in np.radians(np.arange(0,180,2)):
        d=np.cos(t)*e1+np.sin(t)*e2; w=np.percentile(q@d,99)-np.percentile(q@d,1)
        if w>best[0]: best=(w,d)
    d=best[1]; 
    if d[1]<0: d=-d
    return best[0],d
def fitcircle(P,r0=.04):
    f=lambda x: np.hypot(P[:,0]-x[0],P[:,1]-x[1])-x[2]
    r=least_squares(f,[np.median(P[:,0]),np.median(P[:,1]),r0],loss='soft_l1',f_scale=0.003,bounds=([-2,-2,.012],[2,2,.12])); return r.x,float(np.sqrt(np.mean(f(r.x)**2)))
def outline_low(q,nb=60):
    """lower edge of a cloud in (u,h): for each u bin the lowest h"""
    u,h=q[:,0],q[:,1]; bins=np.linspace(np.percentile(u,1),np.percentile(u,99),nb+1); out=[]
    for i in range(nb):
        m=(u>=bins[i])&(u<bins[i+1]); 
        if m.sum()>2: k=np.argsort(h[m])[:2]; out.append((u[m][k].mean(),h[m][k].mean()))
    return np.array(out)
def sphere(P,r0=.045):
    f=lambda x: np.linalg.norm(P-x[:3],axis=1)-x[3]
    r=least_squares(f,np.r_[P.mean(0),r0],loss='soft_l1',f_scale=0.003); return r.x,float(np.sqrt(np.mean(f(r.x)**2)))
def picture(q,marks,title,res=700,segs=()):
    lo,hi=q.min(0)-.03,q.max(0)+.03; W,H=((hi-lo)*res).astype(int); I=np.full((H,W,3),255,np.uint8)
    x=((q[:,0]-lo[0])*res).astype(int); y=((hi[1]-q[:,1])*res).astype(int); I[y,x]=(150,140,120); I=Image.fromarray(I); d=ImageDraw.Draw(I)
    for cx,cy,r,col in marks:
        X,Y=(cx-lo[0])*res,(hi[1]-cy)*res; d.ellipse([X-r*res,Y-r*res,X+r*res,Y+r*res],outline=col,width=2); d.line([X-6,Y,X+6,Y],fill=col,width=2); d.line([X,Y-6,X,Y+6],fill=col,width=2)
    d.text((2,H-16),title,fill=(200,0,0),font=F); return I
def sheet(panels,path,per=8):
    rows=[panels[i:i+per] for i in range(0,len(panels),per)]; W=max(sum(i.size[0]+8 for i in r) for r in rows); H=sum(max(i.size[1] for i in r)+8 for r in rows); S=Image.new('RGB',(W,H),'white'); y=0
    for r in rows:
        h=max(i.size[1] for i in r); x=0
        for i in r: S.paste(i,(x,y+h-i.size[1])); x+=i.size[0]+8
        y+=h+8
    S.save(path); print(path,S.size)

import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np; from mv_unroll import *; from splat import zbuf,fill,shade
from PIL import Image,ImageDraw,ImageFont
import colorsys
z=np.load(M.OUT+'column_curve2.npz'); s,p=z['s'],z['p']; t,u,l=frame(s,p)
sel=np.isin(R,NECK+TAIL+[0]+list(PL.values())+list(SP.values()))
Q=A[sel]; Rk=R[sel]; S,W,V=project(Q,s,p,t,u,l); np.savez(M.OUT+'unrolled.npz',S=S,W=W,V=V,R=Rk)
def view(s0,s1,v0,v1,res,out,ranks=None,step=0.1):
    m=(S>s0)&(S<s1); 
    if ranks is not None: m&=np.isin(Rk,ranks)
    P=np.stack([S[m],W[m],V[m]],1); X,Y,Zz=np.eye(3)
    zz,ii=zbuf(P,X,Zz,Y,s0,s1,v0,v1,res); zz,ii=fill(zz,ii,1); im=shade(zz,res).astype(float)
    rk=Rk[m]; hue={r:colorsys.hsv_to_rgb((i*0.381966)%1,0.45,1.0) for i,r in enumerate(np.unique(rk))}
    col=np.ones(im.shape); 
    for r,h in hue.items(): col[(ii>=0)&(rk[np.maximum(ii,0)]==r)]=h
    I=Image.fromarray((im*col).astype(np.uint8)); dr=ImageDraw.Draw(I); f=ImageFont.load_default(size=14)
    for g in np.arange(np.ceil(s0/step)*step,s1,step):
        x=(g-s0)*res; dr.line([(x,0),(x,I.size[1])],fill=(150,190,230)); dr.text((x+2,2),'%.2f'%g,fill=(0,0,160),font=f)
    for g in np.arange(np.ceil(v0/step)*step,v1,step):
        y=(v1-g)*res; dr.line([(0,y),(I.size[0],y)],fill=(150,190,230)); dr.text((2,y+2),'%.2f'%g,fill=(0,0,160),font=f)
    I.save(M.OUT+out); print(out,I.size)
if __name__=='__main__':
    col=NECK+TAIL+[0]
    view(0.2,1.9,-0.12,0.32,1100,'unr_1.png',col); view(1.8,3.5,-0.15,0.35,1100,'unr_2.png',col); view(3.3,5.0,-0.12,0.3,1100,'unr_3.png',col); view(4.8,6.3,-0.1,0.25,1200,'unr_4.png',col)

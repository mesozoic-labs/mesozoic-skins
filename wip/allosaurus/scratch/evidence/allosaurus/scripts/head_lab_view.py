# shaded picture of the tooth edge of V2315 from above and from the outer side, with mm marks (own drawing of the scan's triangles)
import numpy as np, sys
from PIL import Image, ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_head/'
d=np.load(B+'lab.npz'); v=d['v']*1000; f=d['f']
c=v-v.mean(0); w,E=np.linalg.eigh(np.cov(c[::20].T)); E=E[:,::-1]; q=c@E
a=q[:,0]-q[:,0].min(); b=q[:,1]-q[:,1].min(); cc=q[:,2]
th=np.radians(-12.9); X=a*np.cos(th)+b*np.sin(th); Z=-(-a*np.sin(th)+b*np.cos(th)); X-=X.min(); Z-=Z[(X>70)&(X<280)].max(); P=np.stack([X,cc-cc.mean(),Z],1)
def view(P,u,vv,w,s,name):
    A=P[f]; n=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    dep=(A@w).mean(1); o=np.argsort(dep); U=A@u; V=A@vv; W=int((U.max()-U.min())*s)+60; H=int((V.max()-V.min())*s)+50
    L=np.array([.35,.5,.8]); L=L[0]*u+L[1]*vv+L[2]*w; L/=np.linalg.norm(L); sh=np.clip(np.abs(n@L)*.85+.12,0,1)
    im=Image.new('RGB',(W,H),'white'); D=ImageDraw.Draw(im); x=(U-U.min())*s+30; y=(V.max()-V)*s+15
    for k in o: g=int(sh[k]*255); D.polygon([(x[k,0],y[k,0]),(x[k,1],y[k,1]),(x[k,2],y[k,2])],fill=(g,g,g))
    for t in range(0,430,10):
        xx=30+(t-U.min())*s
        if 0<xx<W: D.line([(xx,H-4),(xx,H-(12 if t%50 else 24))],fill=(255,0,0)); 
        if t%50==0 and 0<xx<W: D.text((xx+3,H-24),str(t),fill=(255,0,0),font_size=16)
    im.save(B+name); print(name,im.size)
e=np.eye(3)
if sys.argv[1]=='top': view(P,e[0],-e[1],e[2],2.9,'lab_v_top.png')
else: view(P,e[0],e[2],e[1]*float(sys.argv[2]),2.7,'lab_v_side%s.png'%('A' if float(sys.argv[2])>0 else 'B'))

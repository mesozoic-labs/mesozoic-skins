# side outline, depth, thickness and tooth places of the scanned left dentary USNM V2315 ("Labrosaurus ferox"), in mm
import numpy as np
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_head/'
d=np.load(B+'lab.npz'); v=d['v']*1000; f=d['f']; print('points',len(v),'faces',len(f),'box',np.round(np.ptp(v,axis=0),1))
c=v-v.mean(0); w,E=np.linalg.eigh(np.cov(c[::20].T)); E=E[:,::-1]; q=c@E; print('spread along the main axes',np.round(np.ptp(q,axis=0),1))
np.savez_compressed(B+'lab_axes.npz',q=q[::4].astype(np.float32))
from PIL import Image, ImageDraw
s=3.0; a,b=q[:,0],q[:,1]; W=int(np.ptp(a)*s)+80; H=int(np.ptp(b)*s)+80; im=np.zeros((H,W),np.uint16); 
px=((a-a.min())*s+40).astype(int); py=((b.max()-b)*s+40).astype(int); dep=q[:,2]
img=np.full((H,W),-1e9,np.float32); np.maximum.at(img,(py,px),dep.astype(np.float32)); m=img>-1e8
g=np.where(m,(img-dep.min())/np.ptp(dep)*200+40,255).astype(np.uint8); I=Image.fromarray(g).convert('RGB'); D=ImageDraw.Draw(I)
for k in range(0,400,20):
    x=40+k*s
    if x<W: D.line([(x,H-14),(x,H-(26 if k%100 else 36))],fill=(255,0,0)); D.text((x+2,H-14),str(k),fill=(255,0,0))
for k in range(0,300,20):
    y=H-40-k*s
    if y>0: D.line([(4,y),(14,y)],fill=(255,0,0)); D.text((16,y-6),str(k),fill=(255,0,0))
I.save(B+'lab_axes.png'); print(I.size)

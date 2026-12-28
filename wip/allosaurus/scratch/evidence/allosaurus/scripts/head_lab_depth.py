# depth and thickness of the scanned dentary V2315 square to its tooth row, and a picture of its tooth edge from above
import numpy as np
from PIL import Image, ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_head/'
q=np.load(B+'lab_axes.npz')['q'].astype(float)
a=q[:,0]-q[:,0].min(); b=q[:,1]-q[:,1].min(); c=q[:,2]-q[:,2].min()      # a along bone from the front tip, b up in the picture (teeth down), c across
# picture coordinates: b grows upward, teeth at small b. Turn so that the tooth edge between a=70 and a=280 is level, teeth up
ed=[]
for x in np.arange(65,290,5):
    m=(a>x-2.5)&(a<x+2.5); ed.append((x,b[m].min()))
ed=np.array(ed); k,b0=np.polyfit(ed[:,0],ed[:,1],1); th=np.arctan(k); print('slope of the tooth edge in the main axes %.1f deg'%np.degrees(th))
X=a*np.cos(th)+b*np.sin(th); Z=-(-a*np.sin(th)+b*np.cos(th)); Z-=np.percentile(Z[(X>X.min()+70)&(X<X.min()+280)],99.7); X-=X.min()
np.savez_compressed(B+'lab_level.npz',X=X,Z=Z,C=c)
print('length along the tooth row %.0f, height of box %.0f, across %.0f'%(np.ptp(X),np.ptp(Z),np.ptp(c)))
print('  x   top  bottom depth thick')
for x in range(5,int(X.max()),15):
    m=abs(X-x)<2.0
    if m.sum()>20: print('%4d %6.1f %6.1f %6.1f %6.1f'%(x,Z[m].max(),Z[m].min(),np.ptp(Z[m]),np.ptp(c[m])))
s=4; W=int(np.ptp(X)*s)+60; H=int(np.ptp(c)*s)+60
img=np.full((H,W),-1e9); px=(X*s+30).astype(int); py=((c.max()-c)*s+20).astype(int); up=Z>-60; np.maximum.at(img,(py[up],px[up]),Z[up]); m=img>-1e8
g=np.where(m,np.clip((img+45)/50,0,1)*225+15,255).astype(np.uint8); I=Image.fromarray(g).convert('RGB'); D=ImageDraw.Draw(I)
for k_ in range(0,440,10):
    x=30+k_*s; D.line([(x,H-12),(x,H-(24 if k_%50 else 34))],fill=(255,0,0)); 
    if k_%50==0: D.text((x+2,H-14),str(k_),fill=(255,0,0))
I=I.resize((W*3//4,H*3//4),Image.LANCZOS); I.save(B+'lab_top.png'); print(I.size)

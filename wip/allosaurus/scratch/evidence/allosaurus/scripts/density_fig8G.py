# how much of the skin the 143 digitised scales cover, and how many lie on a square centimetre (inner part of the field only)
import json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
R=json.load(open(B+'work_surface/fig8G_rings.json')); K=20
P=[np.array(r['points']) for r in R]; mn=np.min([p.min(0) for p in P],0)-1; mx=np.max([p.max(0) for p in P],0)+1
W,H=((mx-mn)*K).astype(int); m=Image.new('L',(W,H)); d=ImageDraw.Draw(m)
for p in P: d.polygon([tuple(a) for a in (p-mn)*K],fill=255)
m=np.asarray(m)>0
# the field: scales closed over gaps up to 1.4 mm, then pulled in by 0.7 mm
r=int(0.7*K); y,x=np.ogrid[-r:r+1,-r:r+1]; disk=x*x+y*y<=r*r
f=nd.binary_closing(np.pad(m,r+2),disk)[r+2:-r-2,r+2:-r-2]; inner=nd.binary_erosion(f,disk)
c=np.array([p.mean(0) for p in P]); ci=((c-mn)*K).astype(int); n=inner[ci[:,1],ci[:,0]].sum()
print('field cm2 %.2f'%(f.sum()/K/K/100),'inner cm2 %.2f'%(inner.sum()/K/K/100),'covered share inner %.2f'%(m&inner).sum().__truediv__(inner.sum()),'scales per cm2 inner %.1f'%(n/(inner.sum()/K/K/100)),'whole field %.1f'%(len(P)/(f.sum()/K/K/100)),'cell mm2 %.2f'%((inner.sum()/K/K)/n))
gap=nd.distance_transform_edt(~m)/K; ridge=(gap==nd.maximum_filter(gap,5))&(gap>0)&inner; print('gap width between neighbours, median mm %.2f'%(2*np.median(gap[ridge])),np.percentile(2*gap[ridge],[10,25,75,90]).round(2))

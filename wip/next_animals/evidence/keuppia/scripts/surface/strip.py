import numpy as np
from PIL import Image
from scipy import ndimage as ndi
base='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/f21/'
m=np.asarray(Image.open(base+"k_mask.png"))>0; m=m.copy(); m[:12]=0; m[-12:]=0; m[:,:12]=0; m[:,-14:]=0
m=ndi.binary_fill_holes(m)
PX=43.6; u=np.array([0.97744,0.21120]); n=np.array([-u[1],u[0]])
# walk along the arm through the outer file line, go up (minus n) and find the strip's near and far edge
for s in range(-650,1250,150):
    p=np.array([683,893.])+s*u
    ts=np.arange(0,900)
    q=p[None]-ts[:,None]*n[None]
    ok=(q[:,0]>=0)&(q[:,0]<m.shape[1])&(q[:,1]>=0)&(q[:,1]<m.shape[0])
    v=np.zeros(len(ts),bool); v[ok]=m[q[ok,1].astype(int),q[ok,0].astype(int)]
    if v.any():
        i=np.where(v)[0]; lab,k=ndi.label(v); sz=ndi.sum(v,lab,range(1,k+1)); j=np.argmax(sz)+1; r=np.where(lab==j)[0]
        inside=ok[r[-1]+1] if r[-1]+1<len(ok) else False
        print('along %6.1f mm  gap file-strip %.2f mm  strip width %.2f mm %s'%(s/PX,r[0]/PX,len(r)/PX,'' if inside else '(cut by the picture edge)'))

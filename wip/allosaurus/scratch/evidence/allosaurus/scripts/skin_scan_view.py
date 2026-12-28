import numpy as np
from scipy import ndimage as ndi
from PIL import Image
d=np.load('papers/morphomuseum162/scan/full.npz'); H=d['H'].astype(float); M=d['M']; px=float(d['px'])
def nsm(H,M,s):
    a=ndi.gaussian_filter(np.where(M,H,0.0),s); b=ndi.gaussian_filter(M.astype(float),s); return a/np.maximum(b,1e-6)
# best window: middle of the patch (in the picture x 360-700, y 90-400 of 909x641, picture is flipped up-down)
h,w=H.shape
def win(x0,x1,y0,y1): return slice(h-y1,h-y0), slice(x0,x1)
W=win(330,720,90,420)
B=nsm(H,M,1.0)-nsm(H,M,12)   # 0.1 to 1.2 mm sigma band
b=B[W]; print('band std mm',b.std(),'skew',((b-b.mean())**3).mean()/b.std()**3,'p1,p99',np.percentile(b,[1,5,50,95,99]).round(3))
L=ndi.laplace(nsm(H,M,1.5))[W]/px**2; print('laplacian skew',((L-L.mean())**3).mean()/L.std()**3)
def shade(B,L):
    gy,gx=np.gradient(B,px); L=np.array(L,float); L/=np.linalg.norm(L)
    N=np.stack([-gx,-gy,np.ones_like(gx)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); return np.clip(N@L,0,1)
B2=nsm(H,M,0.9)-nsm(H,M,30)
s1=shade(1.6*B2,[-0.6,0.6,0.55])[W][::-1]; s2=shade(1.6*B2,[0.7,0.5,0.55])[W][::-1]
bb=np.clip((B[W][::-1]+0.22)/0.44,0,1)
for n,a in (('l1',s1),('l2',s2),('band',bb)):
    Image.fromarray((a*255).astype(np.uint8)).resize((a.shape[1]*4,a.shape[0]*4),Image.BICUBIC).save(f'work_surface/scan_{n}.png')
print(s1.shape)

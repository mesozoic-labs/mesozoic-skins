# All scan points (also those without faces) as a height map, 0.1 mm per pixel; frame of the faced part.
import sys, numpy as np
from scipy import ndimage as ndi
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
d = np.load(src); V = d['v'].astype(np.float64); F = d['f']
used = np.unique(F); c = V[used].mean(0)
U,S,Vt = np.linalg.svd((V[used]-c)[::20], full_matrices=False)
A = np.cross(V[F[:,1]]-V[F[:,0]], V[F[:,2]]-V[F[:,0]]); n = A.sum(0); n/=np.linalg.norm(n)
z = Vt[2] if np.dot(Vt[2],n)>0 else -Vt[2]
# image x axis = scan z axis direction laid into the plane, so that the view is reproducible
x = np.array([1.0,0,0]); x -= z*np.dot(x,z); x/=np.linalg.norm(x); y = np.cross(z,x)
P = (V-c)@np.stack([x,y,z],1)
print('extent all', P.min(0), P.max(0))
px=0.1; x0,y0=P[:,0].min(),P[:,1].min()
w=int((P[:,0].max()-x0)/px)+1; h=int((P[:,1].max()-y0)/px)+1
ix=((P[:,0]-x0)/px).astype(int); iy=((P[:,1]-y0)/px).astype(int)
s=np.bincount(iy*w+ix,P[:,2],minlength=w*h); k=np.bincount(iy*w+ix,minlength=w*h)
H=np.where(k>0,s/np.maximum(k,1),0).reshape(h,w); M=(k>0).reshape(h,w)
s2=np.bincount(iy*w+ix,P[:,2]**2,minlength=w*h).reshape(h,w); sd=np.sqrt(np.maximum(s2/np.maximum(k.reshape(h,w),1)-H**2,0))
print('filled',M.mean(),'mean sd in pixel',sd[M].mean(), np.percentile(sd[M],[50,95,99]))
M2=ndi.binary_closing(np.pad(M,10),iterations=6)[10:-10,10:-10]; M2=ndi.binary_fill_holes(M2)
def nsm(H,M,s):
    a=ndi.gaussian_filter(np.where(M,H,0.0),s); b=ndi.gaussian_filter(M.astype(float),s); return a/np.maximum(b,1e-6)
G=np.where(M,H,nsm(H,M,1.0))
np.savez_compressed(out,H=G.astype(np.float32),M=M2,px=px,frame=np.stack([x,y,z,c]),x0y0=np.array([x0,y0]))
def shade(B,L):
    gy,gx=np.gradient(B,px); L=np.array(L,float); L/=np.linalg.norm(L)
    N=np.stack([-gx,-gy,np.ones_like(gx)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)
    return np.clip(N@L,0,1)
B=nsm(G,M2,0.8)-nsm(G,M2,60)
sh=shade(B,[-0.5,0.5,0.7]); sh[~M2]=1
Image.fromarray((sh[::-1]*255).astype(np.uint8)).save(out.replace('.npz','_shade.png')); print(w,h, 'mask area cm2', M2.sum()*px*px/100)

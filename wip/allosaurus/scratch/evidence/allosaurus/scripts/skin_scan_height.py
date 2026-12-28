# Flatten the scanned skin patch: plane fit, height map at 0.1 mm per pixel, remove the slow curve, save npy + png.
import sys, numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import griddata
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
d = np.load(src); V = d['v'].astype(np.float64); F = d['f']
used = np.unique(F); V0 = V[used]
c = V0.mean(0); U,S,Vt = np.linalg.svd((V0-c)[::20], full_matrices=False)
print('spread', S/np.sqrt(len(V0)/20))
# area weighted normal to orient outward
A = np.cross(V[F[:,1]]-V[F[:,0]], V[F[:,2]]-V[F[:,0]])
area = 0.5*np.linalg.norm(A,axis=1).sum(); n = A.sum(0); n/=np.linalg.norm(n)
print('area mm2', area, 'mean normal', n, 'vt2', Vt[2])
z = Vt[2] if np.dot(Vt[2],n)>0 else -Vt[2]
x = Vt[0]; y = np.cross(z,x)
P = (V0-c)@np.stack([x,y,z],1)
print('extent', P.min(0), P.max(0))
px = 0.1
x0,y0 = P[:,0].min(), P[:,1].min()
w = int((P[:,0].max()-x0)/px)+1; h = int((P[:,1].max()-y0)/px)+1
ix = np.clip(((P[:,0]-x0)/px).astype(int),0,w-1); iy = np.clip(((P[:,1]-y0)/px).astype(int),0,h-1)
s = np.bincount(iy*w+ix, P[:,2], minlength=w*h); k = np.bincount(iy*w+ix, minlength=w*h)
H = np.where(k>0, s/np.maximum(k,1), np.nan).reshape(h,w); M = (k>0).reshape(h,w)
print('filled', M.mean())
M2 = ndi.binary_closing(M, iterations=4); M2 = ndi.binary_fill_holes(M2)
# fill small holes by normalised smoothing
def nsm(H,M,s):
    a = ndi.gaussian_filter(np.where(M,H,0.0),s); b = ndi.gaussian_filter(M.astype(float),s)
    return a/np.maximum(b,1e-6)
G = np.where(M, H, nsm(H,M,1.0)); 
np.savez_compressed(out, H=G.astype(np.float32), M=M2, px=px, frame=np.stack([x,y,z,c]))
# shaded relief of band-passed height
B = nsm(G,M2,0.8) - nsm(G,M2,25)
gy,gx = np.gradient(B, px)
L = np.array([-0.6,0.6,0.55]); L/=np.linalg.norm(L)
N = np.stack([-gx,-gy,np.ones_like(gx)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)
sh = np.clip((N@L),0,1); sh[~M2]=1
im = Image.fromarray((sh[::-1]*255).astype(np.uint8)); im = im.resize((w*2,h*2), Image.LANCZOS); im.save(out.replace('.npz','_shade.png')); print(im.size)
b = np.clip((B+0.6)/1.2,0,1); b[~M2]=1
Image.fromarray((b[::-1]*255).astype(np.uint8)).resize((w*2,h*2)).save(out.replace('.npz','_height.png'))

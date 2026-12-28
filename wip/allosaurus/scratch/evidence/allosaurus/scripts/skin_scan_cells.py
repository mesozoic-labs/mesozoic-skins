import numpy as np, json
from scipy import ndimage as ndi
from skimage import morphology, segmentation, measure
from PIL import Image, ImageDraw
d=np.load('papers/morphomuseum162/scan/full.npz'); H=d['H'].astype(float); M=d['M']; px=float(d['px'])
def nsm(H,M,s):
    a=ndi.gaussian_filter(np.where(M,H,0.0),s); b=ndi.gaussian_filter(M.astype(float),s); return a/np.maximum(b,1e-6)
h,w=H.shape
def win(x0,x1,y0,y1): return slice(h-y1,h-y0), slice(x0,x1)
W=win(400,640,170,410)
raw=nsm(H,M,1.0); B=nsm(H,M,2.2)-nsm(H,M,14)
for sign,name in ((1,'bumps'),(-1,'pits')):
    b=sign*B[W]; r=sign*(raw-nsm(H,M,14))[W]
    mk=measure.label(morphology.h_maxima(b,0.02)); lab=segmentation.watershed(-b,mk)
    lab=segmentation.clear_border(lab)
    rows=[]
    for p in measure.regionprops(lab,intensity_image=r):
        a=p.area*px*px; m=lab==p.label
        edge=m & ~ndi.binary_erosion(m); top=np.percentile(r[m],95); rel=top-np.median(r[edge])
        if 0.4<a<14: rows.append((2*np.sqrt(a/np.pi), p.axis_major_length*px, p.axis_minor_length*px, rel, np.degrees(p.orientation)))
    R=np.array(rows); print(name,len(R),'eqd',np.percentile(R[:,0],[5,25,50,75,95]).round(2),'l/w',np.median(R[:,1]/R[:,2]).round(2),'relief mm',np.percentile(R[:,3],[5,25,50,75,95]).round(3))
    np.savez_compressed(f'work_surface/scan_cells_{name}.npz',lab=lab.astype(np.int16),b=b,r=r)
    # picture
    gy,gx=np.gradient(raw-nsm(H,M,30),px); L=np.array([-0.6,0.6,0.55]);L/=np.linalg.norm(L)
    N=np.stack([-1.6*gx,-1.6*gy,np.ones_like(gx)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True); sh=np.clip(N@L,0,1)[W]
    k=5; im=Image.fromarray((sh[::-1]*255).astype(np.uint8)).resize((sh.shape[1]*k,sh.shape[0]*k),Image.BICUBIC).convert('RGB')
    bd=segmentation.find_boundaries(np.kron(lab[::-1],np.ones((k,k),int)),mode='inner'); a=np.asarray(im).copy(); a[bd]=[255,60,0]
    Image.fromarray(a).save(f'work_surface/scan_cells_{name}.png')
print(raw[W].shape)

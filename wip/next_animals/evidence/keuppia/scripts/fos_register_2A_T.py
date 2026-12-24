"""Register Fuchs et al. 2009 fig. 2A (web copy) on the Treatise Online 138 fig. 31,2a photograph (same fossil): ORB features + RANSAC affine/similarity."""
import numpy as np, json
from PIL import Image
from skimage import io, color, feature, transform, measure, exposure
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
A=Image.open(K+'papers/pharyngula2009/i-b968a0c8d751e5c216402f356d677757-keuppia_lg.jpeg').convert('L').crop((3,5,422,885))
T=Image.open(K+'work_fossils/t138/holo_overview_600.png').convert('L')
z=2.0; a=np.asarray(A.resize((int(A.width*z),int(A.height*z)),Image.LANCZOS))/255.
s=0.72; t=np.asarray(T.resize((int(T.width*s),int(T.height*s)),Image.LANCZOS))/255.
a=exposure.equalize_adapthist(a); t=exposure.equalize_adapthist(t)
def feats(im):
    o=feature.ORB(n_keypoints=3000,fast_threshold=0.05); o.detect_and_extract(im); return o.keypoints,o.descriptors
ka,da=feats(a); kt,dt=feats(t)
m=feature.match_descriptors(da,dt,cross_check=True,max_ratio=0.85)
src=ka[m[:,0]][:,::-1]/z+np.array([3,5]); dst=kt[m[:,1]][:,::-1]/s
print(len(m))
for M,name in ((transform.SimilarityTransform,'sim'),(transform.AffineTransform,'aff')):
    mod,inl=measure.ransac((src,dst),M,min_samples=4,residual_threshold=6,max_trials=5000,rng=0)
    r=np.linalg.norm(mod(src[inl])-dst[inl],axis=1)
    print(name,inl.sum(),'rms',np.sqrt((r**2).mean())); print(mod.params)
    if name=='sim': print('scale',mod.scale,'rot',np.degrees(mod.rotation))
    np.save(K+f'work_fossils/holo/A2T_{name}.npy',mod.params)

import numpy as np
from PIL import Image
from skimage import feature, transform, measure, exposure
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
def L(p,z):
    i=Image.open(p).convert('L'); return exposure.equalize_adapthist(np.asarray(i.resize((int(i.width*z),int(i.height*z)),Image.LANCZOS))/255.)
a=L(K+'work_fossils/t73/holo_gladius_300.png',0.8); b=L(K+'work_fossils/t138/holo_gladius_900.png',0.42)
def F(im):
    s=feature.ORB(n_keypoints=3000,fast_threshold=0.04); s.detect_and_extract(im); return s.keypoints,s.descriptors
ka,da=F(a); kb,db=F(b); m=feature.match_descriptors(da,db,cross_check=True,max_ratio=0.85)
src=ka[m[:,0]][:,::-1]/0.8; dst=kb[m[:,1]][:,::-1]/0.42
for M in (transform.SimilarityTransform,transform.AffineTransform):
    mod,inl=measure.ransac((src,dst),M,min_samples=4,residual_threshold=8,max_trials=10000,rng=1); r=np.linalg.norm(mod(src[inl])-dst[inl],axis=1)
    print(len(m),inl.sum(),'rms',np.sqrt((r**2).mean())); print(mod.params)
np.save(K+'work_fossils/holo/G73_to_G138.npy',mod.params)

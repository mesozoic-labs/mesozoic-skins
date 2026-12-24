"""Register the close-up of the shell remnants (Treatise 138 fig 31,2b; Treatise 73 fig 13c) on the overview (31,2a)."""
import numpy as np
from PIL import Image, ImageDraw
from skimage import feature, transform, measure, exposure
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
T=Image.open(K+'work_fossils/t138/holo_overview_600.png').convert('L'); x0,y0=380,2100; Tc=T.crop((x0,y0,790,2352))
zt=4; t=np.asarray(Tc.resize((Tc.width*zt,Tc.height*zt),Image.LANCZOS))/255.
def go(path,zg,name):
    G=Image.open(path).convert('L'); g=np.asarray(G.resize((int(G.width*zg),int(G.height*zg)),Image.LANCZOS))/255.
    from scipy import ndimage as ni
    g=ni.gaussian_filter(g,2.5)
    a=exposure.equalize_adapthist(g); b=exposure.equalize_adapthist(t)
    def F(im):
        s=feature.SIFT(); s.detect_and_extract(im); return s.keypoints,s.descriptors
    ka,da=F(a); kb,db=F(b); m=feature.match_descriptors(da,db,cross_check=True,max_ratio=0.9)
    src=ka[m[:,0]][:,::-1]/zg; dst=kb[m[:,1]][:,::-1]/zt+np.array([x0,y0])
    mod,inl=measure.ransac((src,dst),transform.SimilarityTransform,min_samples=3,residual_threshold=2.0,max_trials=20000,rng=1)
    r=np.linalg.norm(mod(src[inl])-dst[inl],axis=1); print(name,len(m),'inliers',inl.sum(),'rms',np.sqrt((r**2).mean()),'scale',mod.scale,'1/scale',1/mod.scale,'rot',np.degrees(mod.rotation),mod.translation)
    if inl.sum()>8:
        ma,ia=measure.ransac((src,dst),transform.AffineTransform,min_samples=4,residual_threshold=2.0,max_trials=20000,rng=1); print(ma.params,ia.sum())
    np.save(K+f'work_fossils/holo/{name}.npy',mod.params)
go(K+'work_fossils/t138/holo_gladius_900.png',0.42,'G138_to_T')
go(K+'work_fossils/t73/holo_gladius_300.png',0.8,'G73_to_T')

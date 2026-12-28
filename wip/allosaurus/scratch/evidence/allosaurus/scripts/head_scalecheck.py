# compares the scale of MOR 693 in Evers et al. 2020 Fig. 5B with Chure & Loewen 2020 Fig. 5A by matching image features
import numpy as np
from PIL import Image
from skimage.feature import SIFT, match_descriptors
from skimage.measure import ransac
from skimage.transform import SimilarityTransform
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
a=Image.open(B+'papers/evers2020/peerj-08-8493-g005.jpg').convert('L'); s=719/1000
a=a.crop((int(528*s),int(2*s),int(998*s),int(425*s)))
b=Image.open(B+'papers/chure_loewen2020_fig/hi/p10-000.png').convert('L'); k=1/0.38580246913580246
b=b.crop((int(520*k),int(150*k),int(860*k),int(560*k))); f=.45; b=b.resize((int(b.width*f),int(b.height*f)))
def feat(im):
    d=SIFT(upsampling=2); d.detect_and_extract(np.asarray(im).astype(float)/255); return d.keypoints,d.descriptors
ka,da=feat(a); kb,db=feat(b); print(a.size,b.size,len(ka),len(kb))
m=match_descriptors(da,db,max_ratio=.82,cross_check=True); print('matches',len(m))
src=ka[m[:,0]][:,::-1]; dst=kb[m[:,1]][:,::-1]
best=None
for seed in range(6):
    M,inl=ransac((src,dst),SimilarityTransform,min_samples=2,residual_threshold=4,max_trials=4000,rng=seed)
    if best is None or inl.sum()>best[1].sum(): best=(M,inl)
M,inl=best; print('inliers',inl.sum(),'scale b/a',M.scale,'rot',np.degrees(M.rotation))
bar_a=(974-742)*s   # px per 100 mm in Evers 5B
bar_in_b=bar_a*M.scale/f  # px per 100 mm in full res of Fig 5
print('100 mm by Evers bar =',bar_in_b,'px in Fig 5A; printed bar =',(1247-1057)*k)

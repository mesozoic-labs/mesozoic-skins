"""Maps that make the fossil's arms visible on the Treatise 138 photograph: local colour (Lab b*, a*), brightness and roughness, smoothed."""
import numpy as np
from PIL import Image
from scipy import ndimage as ni
from skimage import color
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
im=np.asarray(Image.open(K+'work_fossils/t138/holo_overview_600.png').convert('RGB'))/255.
lab=color.rgb2lab(im)
L,a,b=lab[...,0],lab[...,1],lab[...,2]
def norm(x,lo=2,hi=98):
    p,q=np.percentile(x[:, 60:],[lo,hi]); return np.clip((x-p)/(q-p),0,1)
hp=L-ni.gaussian_filter(L,4); rough=np.sqrt(ni.gaussian_filter(hp**2,7))
bs=ni.gaussian_filter(b,6)-ni.gaussian_filter(b,90); as_=ni.gaussian_filter(a,6)-ni.gaussian_filter(a,90)
Ls=ni.gaussian_filter(L,5)-ni.gaussian_filter(L,70)
r=norm(np.log(rough+0.3)-ni.gaussian_filter(np.log(rough+0.3),110)); 
out=[('rough',1-r),('b',1-norm(bs)),('a',1-norm(as_)),('L',norm(Ls))]
for n,x in out: Image.fromarray((x*255).astype('uint8')).save(K+f'work_fossils/holo/map_{n}.png')
c=0.45*(1-r)+0.35*(1-norm(bs))+0.2*norm(Ls)
Image.fromarray((norm(c)*255).astype('uint8')).save(K+'work_fossils/holo/map_comb.png')
S=Image.new('L',(4*610,1176))
for k,(n,x) in enumerate(out): S.paste(Image.fromarray((x*255).astype('uint8')).resize((609,1176)),(k*610,0))
S.save(K+'work_fossils/holo/maps.png')

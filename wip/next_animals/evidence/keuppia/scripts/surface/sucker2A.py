"""sucker2A.py: trace the lumen of the Octopus vulgaris sucker section, Tramacere et al. 2013 Fig. 2A (bar 2.5 mm)."""
import numpy as np, json
from PIL import Image, ImageDraw
from skimage import measure, morphology, color
from scipy import ndimage as ndi
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
im=np.asarray(Image.open(b+'papers/tramacere2013/img/t13-001.png').convert('RGB'))[8:566,8:485].astype(float)
H,W=im.shape[:2]
# scale bar: black run near the bottom
pass
for y in range(536,556):
    r=im[y-8].mean(1); kk=np.where(r<60)[0]
    if len(kk)>50:
        k=kk; print("bar row",y,kk.min(),kk.max(),len(kk)); break
px=(k.max()-k.min()+1)/2.5
lab=color.rgb2lab(im/255.)
# lumen colour: sample
samp=lab[250:330,225:300].reshape(-1,3); c=samp.mean(0); print('lumen lab',c,samp.std(0))
d=np.sqrt((((lab-c)/np.array([12,6,6]))**2).sum(-1))
m=d<1.6
# letters and box are black: treat black as lumen when surrounded
blk=im.max(-1)<90
m=m|blk
m=ndi.binary_closing(m,iterations=3)
m=morphology.remove_small_holes(m,1200)
m=ndi.binary_opening(m,iterations=3)
lab_,n=ndi.label(m); 
lum=lab_==lab_[290,260]
np.save(b+'work_surface/sucker/lumen.npy',lum)
o=Image.fromarray(im.astype(np.uint8)).resize((W*3,H*3),Image.LANCZOS); dr=ImageDraw.Draw(o)
for cnt in measure.find_contours(lum.astype(float),0.5):
    if len(cnt)>100: dr.line([(p[1]*3+1,p[0]*3+1) for p in cnt],fill=(0,60,255),width=3)
o.save(b+'work_surface/sucker/lumen_overlay.png'); print(o.size,px)

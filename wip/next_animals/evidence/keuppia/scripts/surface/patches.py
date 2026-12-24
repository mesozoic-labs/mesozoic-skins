"""patches.py: size of the pale patches between the dark grooves on a living Octopus bimaculoides (Allen et al. 2014, Fig. 9A), in fractions of mantle length."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage import segmentation, measure, color, filters
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/allen/'
im=Image.open(b+'c11A.png').convert('RGB'); a=np.asarray(im).astype(float); g=color.rgb2lab(a/255)[...,0]
# mantle polygon (in this 1252x1108 picture)
poly=[(95,420),(150,310),(240,240),(330,190),(420,180),(500,220),(530,300),(540,380),(545,480),(560,560),(540,640),(480,700),(400,750),(300,780),(200,770),(110,720),(60,640),(65,520)]
m=Image.new('L',im.size,0); ImageDraw.Draw(m).polygon(poly,fill=1); m=np.asarray(m).astype(bool)
s=ndi.gaussian_filter(g,3.0); bg=ndi.gaussian_filter(g,30)
d=s-bg
pk=measure.label(ndi.maximum_filter(d,15)==d)*m*(d>0)
mk=measure.label(pk>0)
ws=segmentation.watershed(-d,mk,mask=m)
rp=measure.regionprops(ws,intensity_image=d)
area=np.array([r.area for r in rp]); 
# patch = part of each cell brighter than half-way between cell max and the groove level
pd=[]
for r in rp:
    c=d[ws==r.label]; hi=c.max(); lo=np.percentile(c,3); k=(c>(hi+lo)/2).sum(); pd.append(2*np.sqrt(k/np.pi))
pd=np.array(pd); cd=2*np.sqrt(area/np.pi)
ML=748.
print('cells',len(rp),'mask area (ML^2)',m.sum()/ML**2)
print('cell diameter px p10/50/90',np.percentile(cd,[10,50,90]),' /ML',np.percentile(cd,[10,50,90])/ML)
print('bright patch diameter px p10/50/90',np.percentile(pd,[10,50,90]),' /ML',np.percentile(pd,[10,50,90])/ML)
o=im.copy(); bd=segmentation.find_boundaries(ws,mode='inner'); A=np.asarray(o).copy(); A[bd]=(255,0,0); Image.fromarray(A).crop((0,130,660,830)).save(b+'patches_overlay.png')

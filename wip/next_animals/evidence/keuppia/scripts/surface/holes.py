# find dark holes inside the bright arm strip in both photographs of the Linz Keuppia
from PIL import Image
import numpy as np
from skimage import measure, morphology, filters
base='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/'
def holes(path, thr, minA, box=None):
    a=np.asarray(Image.open(path).convert('RGB')).astype(float)
    g=a[...,1]
    g=filters.gaussian(g,1.0,preserve_range=True)
    m=g>thr
    m=morphology.remove_small_objects(m,500)
    f=morphology.remove_small_holes(m,200000)
    h=f&~m
    h=morphology.remove_small_objects(h,minA)
    lab=measure.label(h)
    out=[]
    for r in measure.regionprops(lab):
        out.append((round(r.centroid[1],1),round(r.centroid[0],1),int(r.area),round(r.major_axis_length,1),round(r.minor_axis_length,1)))
    return m,out
m,o=holes(base+'f21/fig1k.png',120,250)
print('fig1k'); [print(x) for x in o]
Image.fromarray((m*255).astype('uint8')).save(base+'f21/k_mask.png')
im=Image.open(base+'t73/p17-000.png').convert('RGB').crop((1050,1350,1500,2220)); im.save(base+'t73/fig8c_rightarm.png')
m,o=holes(base+'t73/fig8c_rightarm.png',120,60)
print('fig8c right arm crop origin 1050,1350'); [print(x) for x in o]
Image.fromarray((m*255).astype('uint8')).save(base+'t73/r_mask.png')

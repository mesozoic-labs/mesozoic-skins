from PIL import Image, ImageDraw
import numpy as np
from skimage import filters, exposure
base='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/f21/'
im=Image.open(base+'fig1k.png').convert('RGB')
a=np.asarray(im).astype(float)
box=(540,740,1880,1240)
c=a[box[1]:box[3],box[0]:box[2]]
g=filters.gaussian(c,2.0,channel_axis=2,preserve_range=True)
# local contrast on the blue-green, where the sucker film is brighter
lum=0.2*g[...,0]+0.4*g[...,1]+0.4*g[...,2]
lum=np.clip(lum,0,110)
bg=filters.gaussian(lum,70,preserve_range=True)
d=lum-bg
e=np.clip((d+22)/50,0,1)
Image.fromarray((e*255).astype('uint8')).save(base+'band_local.png')
# ratio of blue-green to red: colour of the sucker film against the brown rock
r=(g[...,1]+g[...,2])/(2*g[...,0]+6)
r=np.clip((r-0.7)/0.9,0,1)
Image.fromarray((r*255).astype('uint8')).save(base+'band_ratio.png')
v=np.clip((g/110.0)**0.8,0,1); Image.fromarray((v*255).astype('uint8')).save(base+'band_colour.png')

"""K. hyperbolaris: emphasise large relief (low-pass shading) and colour to find the mantle outline."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_fossils/hyp/'
im=np.asarray(Image.open(K+'left_600.png').convert('RGB')).astype(float)
g=im.mean(2)
a=nd.gaussian_filter(g,6)-nd.gaussian_filter(g,70)
a=np.clip(128+a*2.2,0,255).astype('uint8')
sat=(im.max(2)-im.min(2)); s=nd.gaussian_filter(sat,8); s=np.clip(s*3.0,0,255).astype('uint8')
o=Image.fromarray(np.hstack([a,s])); o=o.convert('RGB'); d=ImageDraw.Draw(o)
for x in range(0,2040,100):
    d.line([(x,0),(x,2220)],fill=(0,170,255)); d.text((x+3,3),str(x%1020),fill=(255,60,0))
for y in range(0,2220,100):
    d.line([(0,y),(2040,y)],fill=(0,170,255)); d.text((3,y+2),str(y),fill=(255,60,0))
o=o.resize((1470,1600)); o.save(K+'relief.png')

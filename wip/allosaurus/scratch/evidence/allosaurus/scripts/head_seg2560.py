# Segment the line drawing of DINO 2560 (Chure & Loewen 2020 Fig. 16A) into bone, openings and background.
import numpy as np, json
from PIL import Image
from skimage import measure, morphology
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS=None
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
im=np.asarray(Image.open(B+'papers/chure_loewen2020_fig/hi/p21-000.png').convert('RGB')).astype(int)[0:1660,0:2240]
im[1570:,1230:]=255  # skull B begins here
im[200:330,30:130]=255 # letter A
r,g,b=im[...,0],im[...,1],im[...,2]
white=(im.min(axis=2)>225)
orange=(abs(r-233)<22)&(abs(g-180)<25)&(abs(b-73)<40)
yellow=(r>225)&(abs(g-217)<25)&(b<190)&(b>70)
black=(im.max(axis=2)<110)
lw=measure.label(white,connectivity=1)
out=lw[0,2239]
print('counts',white.sum(),orange.sum(),yellow.sum(),black.sum())
for p in measure.regionprops(lw):
    if p.area>1500: print('white',p.label,p.area,p.bbox)
lo=measure.label(orange,connectivity=1)
for p in measure.regionprops(lo):
    if p.area>1500: print('orange',p.label,p.area,p.bbox)
np.savez_compressed(B+'work_head/dig/seg2560.npz',lw=lw,lo=lo,yellow=yellow,black=black,out=out)

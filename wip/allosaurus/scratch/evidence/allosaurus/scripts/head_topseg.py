# silhouette of the top view (Madsen 1976 Plate 2A) by closing + opening; writes half widths per x and an overlay
import numpy as np, json
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
im=Image.open(B+'work_head/m76/pl2_300.png').convert('L'); a=np.asarray(im).astype(float)
s=3150/1250
y0,y1,x0,x1=int(70*s),int(512*s),int(40*s),int(1110*s)
c=a[y0:y1,x0:x1]
ink=c<215
lab=np.ones_like(ink)
cl=ndi.binary_closing(ink,iterations=7)
cl=ndi.binary_fill_holes(cl)
op=ndi.binary_opening(cl,iterations=9)
L,n=ndi.label(op); sz=ndi.sum(op,L,range(1,n+1)); m=L==(1+int(np.argmax(sz)))
Image.fromarray((m*255).astype(np.uint8)).resize((m.shape[1]//3,m.shape[0]//3)).save(B+'work_head/m76/pl2A_mask.png')
np.savez_compressed(B+'work_head/m76/pl2A_mask.npz',m=m,x0=x0,y0=y0)
rgb=np.stack([c]*3,-1).astype(np.uint8); e=m^ndi.binary_erosion(m,iterations=3); rgb[e]=[255,0,0]
im2=Image.fromarray(rgb); im2.resize((im2.width//2,im2.height//2)).save(B+'work_head/m76/pl2A_ov.png'); print(im2.size,sz.max())

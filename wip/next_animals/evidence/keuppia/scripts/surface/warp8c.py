# bring Fig. 8c of Donovan & Fuchs 2016 into the frame of Fig. 1k of Fuchs et al. 2021 (43.6 px per mm), wider window
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
exec(open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface/register.py').read().split("res=R-")[0])
base='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/'
src=np.asarray(Image.open(base+'t73/p17-000.png').convert('RGB')).astype(float)
org=np.array([1050,1350])   # crop origin used for R
x0,x1,y0,y1=-1500,3000,-900,2300
step=1.0
W,H=int((x1-x0)/step),int((y1-y0)/step)
X,Y=np.meshgrid(x0+np.arange(W)*step,y0+np.arange(H)*step)
P=(s*(Rm@np.c_[X.ravel(),Y.ravel()].T)).T+t+org
out=np.zeros((H,W,3))
for k in range(3):
    out[...,k]=ndi.map_coordinates(src[...,k],[P[:,1],P[:,0]],order=1,mode='constant',cval=0).reshape(H,W)
# keep only what lies in fig 8c (rows 895..2220)
ok=((P[:,1]>897)&(P[:,1]<2218)&(P[:,0]>2)&(P[:,0]<1497)).reshape(H,W); out[~ok]=0
im=Image.fromarray(np.clip(out,0,255).astype('uint8')); im.save(base+'f21/fig8c_in_1k_frame.png'); print(im.size,'origin',x0,y0)
v=np.clip(out/150.0,0,1)**0.8
Image.fromarray((v*255).astype('uint8')).resize((W//3,H//3),Image.LANCZOS).save(base+'f21/fig8c_in_1k_frame_s.png')

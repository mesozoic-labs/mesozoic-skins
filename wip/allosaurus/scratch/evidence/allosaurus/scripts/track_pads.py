# Outlines of the pads of Megalosauripus transjuranicus, holotype TCH1030-T6-L1 (left foot), Razzolini et al. 2017 Fig. 5C, scale bar 20 cm
import json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage import measure
im=Image.open('papers/razzolini2017/pone.0180289.g005.jpg').convert('L'); C=(545,35,745,275); S=6
c=im.crop(C).resize(((C[2]-C[0])*S,(C[3]-C[1])*S),Image.BICUBIC); g=np.asarray(c).astype(float)/255
bar=np.asarray(im)[145:265,728:738]<128; r=np.where(bar.any(1))[0]; print('bar rows',r.min()+145,r.max()+145)
px_per_mm=(r.max()-r.min()+1)/200.0; print('px/mm native',px_per_mm)
dark=g<0.62; lab,n=ndi.label(~dark); out=[]
ov=c.convert('RGB'); d=ImageDraw.Draw(ov)
for i,p in enumerate(measure.regionprops(lab)):
    if p.area<1500 or p.area>60000: continue
    print(p.label,p.area,[round(v/S) for v in p.centroid])
    d.text((p.centroid[1],p.centroid[0]),str(p.label),fill=(0,0,255))
ov.save('work_surface/track_labels.png'); np.save('work_surface/track_lab.npy',lab.astype(np.int16)); print(ov.size)

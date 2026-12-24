# chromatophores on the arm tip of O. vulgaris (Imperadore et al. 2022 Fig. 1B; bar in 1C, same scale, 150 um)
import numpy as np
from PIL import Image, ImageDraw
from skimage import feature, filters, color
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/arms/'
im=Image.open(b+'imp1-000.png').convert('RGB'); a=np.asarray(im).astype(float)
bar=a[600:618,1560:1712].mean(axis=2); xs=np.where(bar.max(axis=0)>240)[0]; L=xs.max()-xs.min()+1; print("bar px",L,"-> px/mm",L/0.150)
ppmm=L/0.150
# dark spots in the red channel (all chromatophores darken red, green ones shine)
r=filters.gaussian(a[...,0],1.5); g=filters.gaussian(a[...,1],1.5)
sig=np.maximum((filters.gaussian(a[...,0],12)-r)/60.0,(g-filters.gaussian(g,12))/60.0)
box=(600,70,835,330)
s=sig[box[1]:box[3],box[0]:box[2]]
bl=feature.blob_log(np.clip(s,0,1.5),min_sigma=3.5,max_sigma=8,num_sigma=8,threshold=0.16,overlap=0.4)
d=2*np.sqrt(2)*bl[:,2]
A=(box[2]-box[0])*(box[3]-box[1])/ppmm**2
print('count',len(bl),'area mm2 %.4f'%A,'density per mm2 %.0f'%(len(bl)/A),'mean spacing um %.0f'%(1000/np.sqrt(len(bl)/A)),'diameter um median %.1f p10 %.1f p90 %.1f'%tuple(np.percentile(d,[50,10,90])/ppmm*1000))
o=im.crop(box).resize(((box[2]-box[0])*4,(box[3]-box[1])*4),Image.LANCZOS); dr=ImageDraw.Draw(o)
for y,x,sg in bl:
    R=np.sqrt(2)*sg*4; dr.ellipse([x*4-R,y*4-R,x*4+R,y*4+R],outline=(255,255,255))
o.save(b+'imp1_blobs.png')
# width of the arm along the tip: rows through the free tip in 1B (right limb) 
m=(a[...,0]>60)
for y in range(140,440,30):
    row=np.where(m[y,880:1095])[0]
    if len(row): print('y',y,'right limb width um %.0f'%((row.max()-row.min()+1)/ppmm*1000))

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage.segmentation import watershed
from skimage.feature import peak_local_max
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_check/c98/'
im=np.array(Image.open(B+'i15-000.png').convert('L')).astype(float)
print(im.shape)
# figure window at 400 dpi (300-dpi crop 290..1370, 1690..2410)
k=400/300; x0,y0,x1,y1=[int(v*k) for v in (304,1712,1345,2388)]
a=im[y0:y1,x0:x1]; print(a.shape)
g=ndi.gaussian_filter(a,5.0)
bar=ndi.gaussian_filter(im[y0:y0+36,x0:x1],3)
row=bar[12:26].mean(0)
np.save(B+'fig6_gray.npy',g)
Image.fromarray(np.clip(g,0,255).astype('uint8')).resize((a.shape[1],a.shape[0])).save(B+'fig6_blur.png')
# scale bar edges
s=(row>128).astype(int); e=np.where(np.diff(s)!=0)[0]; print('bar edges px',e)
P=3.28  # px per mm (295 px over 9 boxes of 1 cm)
loc=ndi.gaussian_filter(a,45); sd=np.sqrt(ndi.gaussian_filter((g-loc)**2,45)); n=(g-loc)/sd
n2=ndi.gaussian_filter(n,3)
# clear zone (polygon, in px of the figure window): the lower middle part where every ossicle can be seen
zone=Image.new('L',(a.shape[1],a.shape[0]),0)
Z=[(560,480),(760,420),(860,400),(1000,520),(1120,640),(1150,760),(1000,880),(600,890),(520,760)]
ImageDraw.Draw(zone).polygon(Z,fill=1); zone=np.array(zone).astype(bool)
mk=peak_local_max(-ndi.gaussian_filter(n,11),min_distance=20,threshold_abs=0.0,labels=ndi.binary_dilation(zone,iterations=25).astype(int))
m=np.zeros(a.shape,int); 
for i,(r,c) in enumerate(mk): m[r,c]=i+1
W=watershed(n2,m,mask=n2<0.25)
rows=[]
for i in range(1,len(mk)+1):
    q=W==i; A=q.sum()
    if A<60: continue
    r,c=ndi.center_of_mass(q)
    if not zone[int(r),int(c)]: continue
    rows.append((i,c/P,r/P,2*np.sqrt(A/np.pi)/P))
rows=np.array(rows); az=zone.sum()/P**2
print('zone area mm2 %.0f, ossicles %d, per m2 %.0f'%(az,len(rows),len(rows)/az*1e6))
d=rows[:,3]; print('diameter mm: median %.1f mean %.1f, 10-90 %% %.1f-%.1f, min %.1f max %.1f'%(np.median(d),d.mean(),*np.percentile(d,[10,90]),d.min(),d.max()))
cov=(np.isin(W,rows[:,0].astype(int))&zone).sum()/zone.sum(); print('share of the area covered',round(cov,2))
from scipy.spatial import cKDTree
t=cKDTree(rows[:,1:3]); dd,_=t.query(rows[:,1:3],k=7); print('nearest centre mm median %.1f; mean of six nearest %.1f'%(np.median(dd[:,1]),np.median(dd[:,1:7].mean(1))))
o=np.stack([np.clip(a*0.6+g*0.4,0,255).astype('uint8')]*3,2); 
from skimage.segmentation import find_boundaries
b=find_boundaries(np.where(np.isin(W,rows[:,0].astype(int)),W,0),mode='outer'); o[b]=(255,40,40)
O=Image.fromarray(o); dr=ImageDraw.Draw(O); dr.line(Z+[Z[0]],fill=(40,160,255),width=3)
for q in rows: dr.text((q[1]*P-8,q[2]*P-6),'%.0f'%q[3],fill=(255,255,0))
O=O.crop((430,330,1230,902)); O=O.resize((O.width*2,O.height*2),Image.LANCZOS); O.save(B+'../look/c98_oss_overlay.png'); print(O.size)
np.save(B+'oss_rows.npy',rows)

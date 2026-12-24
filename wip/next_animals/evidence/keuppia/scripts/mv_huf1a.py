import numpy as np, json
from PIL import Image, ImageDraw
from scipy.ndimage import binary_fill_holes,label,binary_closing
from skimage.measure import find_contours, approximate_polygon
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/ol/'
im=Image.open(R+'huf1Afull-03.png').convert('L'); a=np.array(im); print(a.shape)
m=a<150; m=binary_closing(m,np.ones((5,5))); lab,n=label(m,np.ones((3,3))); sz=np.bincount(lab.ravel()); sz[0]=0
order=np.argsort(sz)[::-1][:8]
for k in order:
    if sz[k]: ys,xs=np.nonzero(lab==k); print(k,sz[k],xs.min(),xs.max(),ys.min(),ys.max())
k=order[0]; f=binary_fill_holes(lab==k); c=max(find_contours(np.pad(f,2).astype(float),0.5),key=len)-2; p=approximate_polygon(c,1.2)[:, ::-1]
o=im.convert('RGB').resize((im.width*2,im.height*2)); d=ImageDraw.Draw(o); d.line([(x*2+1,y*2+1) for x,y in p],fill=(255,0,0),width=2); o.save(R+'huf1A_trace.png'); json.dump(p.round(1).tolist(),open(R+'huf1A.json','w')); print(len(p),o.size)

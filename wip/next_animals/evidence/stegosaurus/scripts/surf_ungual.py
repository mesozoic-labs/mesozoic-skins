import json, numpy as np, sys
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage import measure
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
im=Image.open(b+'work_surface/maid/pes-000.jpg').convert('L'); k=2102/1960
a=np.asarray(im).astype(int)
# bar
r=[len(np.where(a[y,1650:2000]<40)[0]) for y in range(500,560)]; print('bar px',max(r)); s=max(r)/50.0
def mask(box):
    x0,y0,x1,y1=[int(v*k) for v in box]; q=a[y0:y1,x0:x1]<225; q=ndi.binary_fill_holes(ndi.binary_closing(np.pad(q,10),iterations=3))[10:-10,10:-10]; l,n=ndi.label(q); m=l==1+np.argmax(ndi.sum(q,l,range(1,n+1))); c=max(measure.find_contours(np.pad(m,2).astype(float),.5),key=len)-2; p=measure.approximate_polygon(c,2.0)[:-1]; return [(x+x0,y+y0) for y,x in p]
res={}
D=mask((60,1565,300,1875)); X=[p[0] for p in D]; Y=[p[1] for p in D]
res['ungual_dorsal']=[[round((y-min(Y))/s,1),round((x-(min(X)+max(X))/2)/s,1)] for x,y in D]
L=mask((775,1640,1075,1810)); X=[p[0] for p in L]; Y=[p[1] for p in L]
res['ungual_side']=[[round((x-min(X))/s,1),round((max(Y)-y)/s,1)] for x,y in L]
for n in res:
    q=np.array(res[n]); print(n,len(q),np.ptp(q,0))
json.dump(res,open(b+'work_surface/outl_ungual.json','w'))
o=im.convert('RGB'); d=ImageDraw.Draw(o)
for P in (D,L): d.line(P+P[:1],fill=(255,0,0),width=3)
o.crop((0,int(1550*k),int(1120*k),2013)).save(b+'figures/overlay_ungual_hindfoot_NHMUK_R36730.png')

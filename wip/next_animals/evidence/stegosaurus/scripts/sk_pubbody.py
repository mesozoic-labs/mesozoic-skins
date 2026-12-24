"""Digitise the published bodies: Brassey 2015 Fig 1d hull (side, top, front) and the skeleton in Dempsey 2025 Fig S2 (silhouette parts, spine line)."""
import json,numpy as np
from PIL import Image,ImageDraw
from skimage import measure,morphology
from skimage.measure import approximate_polygon
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; OUT=E+'work_skel/'; FIG=E+'figures/'; R={}
im=Image.open(E+'papers/brassey2015/sup/rsbl20140984-g1.jpg').convert('RGB'); I=np.asarray(im).astype(int); mx=I.max(2); sat=mx-I.min(2)
def big(mask,box):
    x0,y0,x1,y1=box; m=np.zeros(mask.shape,bool); m[y0:y1,x0:x1]=mask[y0:y1,x0:x1]; l=measure.label(m,connectivity=2); r=max(measure.regionprops(l),key=lambda q:q.area); return l==r.label
# coloured hull: colour or dark shade of the same hue (red above blue)
hue=(I[:,:,0]-I[:,:,2]>28)
sc=22.4
hull={'side':big(hue,(395,215,666,312)),'top':big(hue,(395,320,666,385)),'front':big(hue,(705,222,770,315))}
ov=im.resize((im.size[0]*4,im.size[1]*4),Image.LANCZOS); d=ImageDraw.Draw(ov)
for k,m in hull.items():
    m=morphology.closing(m,morphology.disk(2)); from scipy.ndimage import binary_fill_holes; m=binary_fill_holes(m); c=max(measure.find_contours(np.pad(m,1).astype(float),.5),key=len)-1; c=approximate_polygon(c,.7); 
    d.line([((p[1]+.5)*4,(p[0]+.5)*4) for p in c],fill=(0,0,255),width=2); R['B15_'+k]=dict(px=c[:,::-1].round(2).tolist(),mmpp=sc); print(k,'px box',c[:,1].min(),c[:,1].max(),c[:,0].min(),c[:,0].max(),'mm',(np.ptp(c[:,1])*sc).round(),(np.ptp(c[:,0])*sc).round())
ov.crop((390*4,190*4,779*4,390*4)).save(FIG+'overlay_brassey2015_fig1d_hull_body.png')
# trunk measures in the hull: width in top and front view, depth in side view per column
m=hull['front']; cols=np.where(m.any(0))[0]; rows=np.where(m.any(1))[0]; print('front: width per row (mm):',[(int((r-rows[0])*sc),int(np.ptp(np.where(m[r])[0])*sc)) for r in rows[::6]])
m=hull['side']; print('side: height per column:',[(int(c),int(np.ptp(np.where(m[:,c])[0]+0)*sc)) for c in range(405,662,12)])
m=hull['top']; print('top: width per column:',[(int(c),int(np.ptp(np.where(m[:,c])[0])*sc)) for c in range(405,662,12)])
# skeletons a c e: width of hips and ribs
for k,(x0,y0,x1,y1) in {'a':(35,124,247,176),'c':(12,324,267,376),'e':(40,525,293,583)}.items():
    b=mx[y0:y1,x0:x1]<120; w=[(x0+c,int(np.ptp(np.where(b[:,c])[0]))) for c in range(0,x1-x0,6) if b[:,c].any()]; print(k,'top view, black width per column in px',w)
json.dump(R,open(OUT+'pubbody.json','w'))

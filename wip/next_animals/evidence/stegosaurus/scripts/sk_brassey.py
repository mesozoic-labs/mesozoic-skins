"""Published hull body of Brassey et al. 2015 Fig 1b, d, f: outline of the coloured body in three views; scale from the straight tail (2.73 m, Dempsey 2025) and plate 13."""
import json,numpy as np
from PIL import Image,ImageDraw
from skimage import measure
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; I=np.asarray(Image.open(E+'papers/brassey2015/sup/rsbl20140984-g1.jpg').convert('RGB')).astype(int)
sat=I.max(2)-I.min(2); dark=I.max(2)<90; col=(sat>55)
boxes={'b':(395,5,779,185),'d':(395,195,779,385),'f':(385,400,779,610)}; out={}
sk={'a':(20,5,395,185),'c':(0,195,395,385),'e':(0,400,392,600)}
def comps(m,mn=40):
    l=measure.label(m,connectivity=2); return sorted([r for r in measure.regionprops(l) if r.area>=mn],key=lambda r:-r.area),l
for k,(x0,y0,x1,y1) in sk.items():
    d=(I[y0:y1,x0:x1].max(2)<110); 
    side=d[:, :int(.76*(x1-x0))]; 
    print(k,'panel',d.shape)
    r,l=comps(d,15)
    for q in r[:14]: print('   ',q.area,[q.bbox[1]+x0,q.bbox[0]+y0,q.bbox[3]+x0,q.bbox[2]+y0])
for k,(x0,y0,x1,y1) in boxes.items():
    c=col[y0:y1,x0:x1]; r,l=comps(c,40)
    print(k)
    for q in r[:14]: print('   ',q.area,[q.bbox[1]+x0,q.bbox[0]+y0,q.bbox[3]+x0,q.bbox[2]+y0])

# Gilmore 1920 Fig. 15 C (from above) and A (outer side): rear half of the right lower jaw of USNM 4734
import numpy as np, json
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage import measure
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
im=Image.open(B+'work_head/g20/h45s.png').convert('L'); a=np.asarray(im).astype(float); k=1.1; s=.79; out={}
rgb=im.convert('RGB'); D=ImageDraw.Draw(rgb)
def seg(name,x0,y0,x1,y1,cl,op):
    x0,y0,x1,y1=[int(v*k) for v in (x0,y0,x1,y1)]; c=a[y0:y1,x0:x1]; bg=ndi.gaussian_filter(ndi.maximum_filter(c,45),20); ink=c<bg-30
    m=ndi.binary_closing(np.pad(ink,20),iterations=cl)[20:-20,20:-20]; m=ndi.binary_fill_holes(m); m=ndi.binary_opening(m,iterations=op); L,n=ndi.label(m); sz=ndi.sum(m,L,range(1,n+1)); m=L==(1+int(np.argmax(sz)))
    con=max(measure.find_contours(np.pad(ndi.gaussian_filter(m.astype(float),1),2),.5),key=len)-2; P=measure.approximate_polygon(con,1.1); P=[(x+x0,y+y0) for y,x in P]
    D.line(P+[P[0]],fill=(255,0,0),width=2); return P
C=seg('C',225,372,700,515,5,2); A=seg('A',245,755,680,1012,5,2)
def drop(P,boxes):
    f=1.2212; return [(x,y) for x,y in P if not any(a<=(x-143)*f<=c and b<=(y-396)*f<=d for a,b,c,d in boxes)]
C=drop(C,[(463,46,508,63),(543,148,558,166),(686,163,712,194)]); A=drop(A,[(150,788,176,803),(277,855,336,878),(656,628,678,652),(590,733,626,752),(478,608,502,619)])
D.line(C+[C[0]],fill=(0,120,255),width=2); D.line(A+[A[0]],fill=(0,120,255),width=2)
jx=min(p[0] for p in C)+343/s; D.line([(jx,400),(jx,560)],fill=(0,0,255),width=2)
o=[p for p in C if abs(p[0]-jx)<8]; ytop=min(p[1] for p in o)
out['jaw_above']=[[round((jx-x)*s,1),round((ytop-y)*s,1)] for x,y in C]    # y outward from the outer edge at the joint (0 there), inward negative
jA=min(p[0] for p in A)+51/s; out['jaw_side']=[[round((x-jA)*s,1),round(-y*s,1)] for x,y in A]
zz=[z for x,z in out['jaw_side'] if abs(x)<8]; print('jaw side at joint: z range',min(zz),max(zz))
top=max(zz); out['jaw_side']=[[x,round(z-top-2,1)] for x,z in out['jaw_side']]
json.dump(out,open(B+'work_head/dig/jaw4734.json','w'))
c=rgb.crop((int(130*k),int(360*k),int(800*k),int(1015*k))); c.resize((900,int(c.height*900/c.width))).save(B+'figures/jaw_rear_USNM4734_gilmore_outline.png')
for n in out: q=np.array(out[n]); print(n,len(q),q.min(0),q.max(0))

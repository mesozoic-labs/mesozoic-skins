"""Take the small letter and arrow marks of the printed plates off the digitised bone outlines (opening and closing of the filled shape), only where the line really runs out and back.
Writes work_check/outlines_clean.json {id: points}; the source files stay as they are."""
import json,numpy as np
from skimage.draw import polygon2mask
from skimage.morphology import disk
from skimage.measure import find_contours,approximate_polygon
from scipy import ndimage as ni
F='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
S=json.load(open(F+'skeleton.json'))['outlines']; H=json.load(open(F+'head.json'))['outlines']; S.update(H)
R={'ilium_left_below_CLQ_scaled_to_USNM4734':6,'rib_1_CLQ':4.5,'rib_9_CLQ':5.5,'rib_11_CLQ':3.5,'rib_3_CLQ':3.5,'rib_13_CLQ':3.5,'rib_5_CLQ':3.5,'rib_7_CLQ':3.5,'tibia_left_front_CLQ_scaled_to_USNM4734':7,'tibia_left_outer_CLQ_scaled_to_USNM4734':4,
   'femur_left_front_CLQ_scaled_to_USNM4734':4,'femur_left_inner_CLQ_scaled_to_USNM4734':4,'femur_left_outer_CLQ_scaled_to_USNM4734':4,'femur_left_rear_CLQ_scaled_to_USNM4734':4,'humerus_left_front_CLQ_scaled_to_USNM4734':3,'humerus_left_rear_CLQ_scaled_to_USNM4734':3,
   'top_Madsen_composite':6,'back_USNM4734_occiput':4,'scapulocoracoid_left_edge_CLQ':4,'ilium_left_outer_CLQ_scaled_to_USNM4734':3,'hand_mc_II_CLQ':2,'metatarsal_II_side_CLQ':3,'metatarsal_III_side_CLQ':3,'tibia_fibula_ankle_front_CLQ':4}
def clean(P,r):
    mm=.5; sc=1/mm; pad=4*r; lo=P.min(0)-pad; hi=P.max(0)+pad; sh=tuple(((hi-lo)*sc).astype(int)+1)
    M=polygon2mask(sh,(P-lo)*sc); se=disk(int(round(r*sc)))
    A=ni.binary_closing(ni.binary_opening(M,se),se)
    # only where the change is a real run-out: keep corner roundings of the original
    def pick(D,ref):
        lab,n=ni.label(D); out=np.zeros_like(D); d=ni.distance_transform_edt(~ref)*mm
        for i in range(1,n+1):
            q=lab==i
            if d[q].max()>.62*r and q.sum()*mm*mm>2: out|=q
        return out
    off=pick(M&~A,A); on=pick(A&~M,M); N=(M&~off)|on
    lab,n=ni.label(N); 
    if n>1: N=lab==1+np.argmax([ (lab==i).sum() for i in range(1,n+1)])
    N=ni.binary_fill_holes(N)
    c=max(find_contours(N.astype(float),.5),key=len); c=approximate_polygon(c,.8)*mm+lo
    return c[:-1],off.sum()*mm*mm,on.sum()*mm*mm
out={}
for k,r in R.items():
    P=np.array(S[k]['points'],float); c,a,b=clean(P,r)
    if (np.sum((P[1]-P[0])*0)==0):
        sa=lambda Q:.5*np.sum(Q[:,0]*np.roll(Q[:,1],-1)-np.roll(Q[:,0],-1)*Q[:,1])
        if sa(P)*sa(c)<0: c=c[::-1]
        i=np.argmin(np.hypot(*(c-P[0]).T)); c=np.roll(c,-i,axis=0)
        e0=np.ptp(P,axis=0); e1=np.ptp(c,axis=0)
        print(f"{k:48s} n {len(P):4d}->{len(c):4d}  taken off {a:6.0f} mm2, filled {b:6.0f} mm2, area {abs(sa(P)):8.0f}->{abs(sa(c)):8.0f}, size {e0.round(0)}->{e1.round(0)}")
    out[k]=c.round(1).tolist()
json.dump(out,open(F+'work_check/outlines_clean.json','w'))
from PIL import Image,ImageDraw
ids=list(R); W=1800; cols=6; cell=420; rows=(len(ids)+cols-1)//cols; im=Image.new('RGB',(W,rows*cell),'white'); d=ImageDraw.Draw(im); cw=W//cols
for i,k in enumerate(ids):
    P=np.array(S[k]['points'],float); C=np.array(out[k]); lo=P.min(0); e=np.ptp(P,axis=0); sc=min((cw-24)/e[0],(cell-40)/e[1]); x0=(i%cols)*cw+12; y0=(i//cols)*cell+cell-10
    f=lambda Q:[(x0+(a-lo[0])*sc,y0-(b-lo[1])*sc) for a,b in Q]
    q=f(P); d.line(q+[q[0]],fill=(220,40,40),width=1); q=f(C); d.line(q+[q[0]],fill=(0,60,0),width=2); d.text((x0,(i//cols)*cell+3),k[:40],fill=(0,0,160))
im.save(F+'work_check/pages/ol_clean.png')

"""Last touches by hand on three cleaned outlines (rib 1: lower tip back, letter knob off; rib 9: letter knob off). Writes work_check/outlines_final.json = {id: points} of the three changed outlines."""
import json,numpy as np
from skimage.draw import polygon2mask
from skimage.measure import find_contours,approximate_polygon
from scipy import ndimage as ni
from PIL import Image,ImageDraw
F='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
S=json.load(open(F+'skeleton.json'))['outlines']; C=json.load(open(F+'work_check/outlines_clean.json')); out={}
sa=lambda Q:.5*np.sum(Q[:,0]*np.roll(Q[:,1],-1)-np.roll(Q[:,0],-1)*Q[:,1])
def ras(P,lo,sh): return polygon2mask(sh,(P-lo)*2)
def go(k,tip_below=None,knob=None):
    P=np.array(S[k]['points'],float); Q=np.array(C[k],float); lo=P.min(0)-10; sh=tuple(((P.max(0)+10-lo)*2).astype(int)+1); M=ras(P,lo,sh); N=ras(Q,lo,sh); X=np.arange(sh[0])/2+lo[0]; Z=np.arange(sh[1])/2+lo[1]
    if tip_below is not None: N[:,Z<tip_below]|=M[:,Z<tip_below]
    if knob is not None: x0,x1,z0=knob; N[np.ix_((X>=x0)&(X<=x1),Z>z0)]=False
    N=ni.binary_opening(N,np.ones((3,3))); lab,n=ni.label(N); N=lab==1+np.argmax([(lab==i).sum() for i in range(1,n+1)]); N=ni.binary_fill_holes(N)
    c=max(find_contours(N.astype(float),.5),key=len); c=(approximate_polygon(c,.8)/2+lo)[:-1]
    if sa(P)*sa(c)<0: c=c[::-1]
    i=np.argmin(np.hypot(*(c-P[0]).T)); c=np.roll(c,-i,axis=0); print(k,len(P),'->',len(c),'area',round(abs(sa(P))),'->',round(abs(sa(c))),'size',np.ptp(P,axis=0).round(),'->',np.ptp(c,axis=0).round()); out[k]=c.round(1).tolist(); return P,c
L=[go('rib_1_CLQ',tip_below=float(np.array(S['rib_1_CLQ']['points'])[:,1].min()+30),knob=(100,124,473)),go('rib_9_CLQ',knob=(145,171,666))]
k='ilium_left_below_CLQ_scaled_to_USNM4734'; out[k]=C[k]; L.append((np.array(S[k]['points'],float),np.array(C[k])))
im=Image.new('RGB',(1500,900),'white'); d=ImageDraw.Draw(im)
for i,(P,c) in enumerate(L):
    lo=P.min(0); e=np.ptp(P,axis=0); s=min(480/e[0],860/e[1]); f=lambda Q:[(10+i*500+(a-lo[0])*s,880-(b-lo[1])*s) for a,b in Q]; q=f(P); d.line(q+[q[0]],fill=(220,40,40),width=1); q=f(c); d.line(q+[q[0]],fill=(0,70,0),width=2)
im.save(F+'work_check/pages/ol_final.png'); json.dump(out,open(F+'work_check/outlines_final.json','w'))

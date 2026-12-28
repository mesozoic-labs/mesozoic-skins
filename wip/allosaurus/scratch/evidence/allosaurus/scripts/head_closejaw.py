# close the lower jaw of DINO 2560 about the jaw joint: find the angle at which the tips of the dentary teeth reach the edge of the upper jaw
import numpy as np, json, sys
from PIL import Image, ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
o=json.load(open(B+'work_head/dig/out2560.json'))
S=np.load(B+'work_head/dig/seg2560.npz'); lw,lo,yel=S['lw'],S['lo'],S['yellow']; H,W=lw.shape
MM=100/253.0; X0,Y0=2045.0,1045.0
# tooth edge = lowest yellow bone pixel per column in the tooth region of the upper jaw ; upper edge of the dentary = highest yellow pixel
def edge(xmm,upper):
    c=int(round(X0-xmm/MM)); col=np.where(yel[:,c])[0]
    if upper:
        r=col[(col>700)&(col<1010)]; return None if len(r)==0 else (Y0-r.max())*MM
    r=col[(col>1230)&(col<1640)]; return None if len(r)==0 else (Y0-r.min())*MM
xs=np.arange(420,800,10); U=[(x,edge(x,True)) for x in xs]; xl=np.arange(420,755,10); L=[(x,edge(x,False)) for x in xl]
U=np.array([p for p in U if p[1] is not None]); L=np.array([p for p in L if p[1] is not None])
jaw=np.array(o['jaw_with_teeth'])
def rot(p,a):
    a=np.radians(a); c,s=np.cos(a),np.sin(a); p=np.atleast_2d(p); return np.c_[p[:,0]*c-p[:,1]*s,p[:,0]*s+p[:,1]*c]
# tips: local maxima of the jaw outline above the edge line
for a in np.arange(10,21,1.0):
    q=rot(jaw,a); lq=rot(L,a); t=q[(q[:,0]>470)]; gaps=[]
    for x in range(480,760,40):
        s=t[(t[:,0]>x)&(t[:,0]<x+40)]; 
        if len(s)==0: continue
        gaps.append((x+20,s[:,1].max()-np.interp(x+20,U[:,0],U[:,1])))
    d=np.interp(U[:,0],lq[:,0],lq[:,1],left=np.nan,right=np.nan)-U[:,1]
    print('%4.1f tip above upper edge:'%a,' '.join('%d:%+.0f'%g for g in gaps),'| dentary edge below upper edge %.0f..%.0f'%(np.nanmin(d),np.nanmax(d)),'tip x %.0f'%q[:,0].max())
json.dump(dict(upper_edge=U.round(1).tolist(),dentary_edge_drawn=L.round(1).tolist()),open(B+'work_head/dig/edges2560.json','w'))

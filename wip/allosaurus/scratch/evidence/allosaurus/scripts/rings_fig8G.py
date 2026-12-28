# Ring outlines: for every cell that holds a drawn ring, follow the middle of the drawn line round the centre (24 rays).
import json, numpy as np, sys
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
d = np.load('work_surface/fig8G_cells.npz'); lab=d['lab'].astype(int); g=d['g']; px=float(d['pxmm']); S=int(d['S'])
merge = {3:2,37:2,230:2,239:2,135:32,35:33,203:70,139:84,122:89,128:119,142:132,233:137,113:58,151:151}
for a,b in merge.items(): lab[lab==a]=b
good = [1,2,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,30,31,32,33,34,36,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,61,62,64,65,66,67,68,69,70,71,72,73,74,75,76,77,79,80,81,82,83,84,85,87,88,89,90,91,92,95,96,97,98,99,100,101,102,103,104,105,106,107,108,109,110,111,115,116,117,118,119,120,121,123,124,125,127,130,131,132,133,136,137,138,141,143,145,149,150,151,153,154,155,158,160,161,163,166,167,168,171,179,180,182,186,192,196,218]
s = ndi.gaussian_filter(g, 0.35*S)
out=[]; ov=Image.fromarray((np.clip(g,0,1)*255).astype(np.uint8)).convert('RGB'); dr=ImageDraw.Draw(ov)
for L in good:
    m = lab==L
    if m.sum()<50: print('missing',L); continue
    # centre = centroid of the bright interior
    b = m & (s>0.8); 
    if b.sum()<30: b=m
    cy,cx = ndi.center_of_mass(b)
    N=32; ang=np.arange(N)*2*np.pi/N; R=[]
    for a in ang:
        r=np.arange(0.3*px*0.5, 5*px, 1.0); y=cy+r*np.sin(a); x=cx+r*np.cos(a)
        ok=(y>0)&(x>0)&(y<g.shape[0]-1)&(x<g.shape[1]-1); y=y[ok];x=x[ok];rr=r[ok]
        inside=ndi.map_coordinates(m.astype(float),[y,x],order=0)>0.5
        k=np.argmax(~inside) if (~inside).any() else len(rr)-1
        k=min(len(rr)-1, k+int(0.12*px))   # search a little beyond the cell border
        v=ndi.map_coordinates(s,[y[:k+1],x[:k+1]],order=1)
        # darkest point in the outer half of the ray
        lo=int(0.45*(k+1)); j=lo+int(np.argmin(v[lo:]+0.0008*np.arange(len(v)-lo)))
        R.append(rr[j])
    R=np.array(R); R3=np.concatenate([R[-3:],R,R[:3]]); Rm=np.array([np.median(R3[i:i+7]) for i in range(N)])
    R=np.where(np.abs(R-Rm)>0.28*Rm, Rm, R)
    Rf=np.concatenate([R[-2:],R,R[:2]]); R=np.convolve(Rf,[0.1,0.2,0.4,0.2,0.1],'valid')
    P=np.c_[cx+R*np.cos(ang), cy+R*np.sin(ang)]
    A=0.5*abs(np.dot(P[:,0],np.roll(P[:,1],-1))-np.dot(P[:,1],np.roll(P[:,0],-1)))/px**2
    Q=(P-P.mean(0))/px; 
    # least width and length by turning
    th=np.radians(np.arange(0,180,3)); w=[np.ptp(Q@[np.cos(t),np.sin(t)]) for t in th]; i=int(np.argmax(w)); ln=w[i]; wd=min(w)
    out.append(dict(id=L, cx_mm=round(cx/px,2), cy_mm=round(-cy/px,2), length_mm=round(float(ln),2), width_mm=round(float(wd),2), long_axis_deg=round(float(-np.degrees(th[i])%180),0), area_mm2=round(float(A),2), eqd_mm=round(float(2*np.sqrt(A/np.pi)),2), points=[[round(float(x/px),2),round(float(-y/px),2)] for x,y in P]))
    dr.line([tuple(p) for p in P]+[tuple(P[0])], fill=(255,0,0), width=2)
ov.save('figures/overlay_scales_allosaurus_juvenile_WDC-DMQ-A053_hendrickx2022_fig8G.png')
e=np.array([o['eqd_mm'] for o in out]); ln=np.array([o['length_mm'] for o in out]); wd=np.array([o['width_mm'] for o in out])
print(len(out),'eqd',np.percentile(e,[0,5,25,50,75,95,100]).round(2),'len',np.percentile(ln,[0,5,50,95,100]).round(2),'width',np.percentile(wd,[0,5,50,95,100]).round(2),'l/w',np.median(ln/wd).round(2), np.percentile(ln/wd,[10,90]).round(2))
json.dump(out, open('work_surface/fig8G_rings.json','w'))
C=np.array([[o['cx_mm'],o['cy_mm']] for o in out]); from scipy.spatial import cKDTree
t=cKDTree(C); dd,_=t.query(C,k=7); print('nearest',np.median(dd[:,1]).round(2),'mean of 6 neighbours',np.median(dd[:,1:].mean(1)).round(2))

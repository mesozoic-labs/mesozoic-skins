"""Outline of the web edges and arm sides of a smooth-skinned octopus seen from below (Zheng et al. 2022 Fig. 2C, male, mantle 63.2 mm, bar 10 mm)."""
import numpy as np, json
from PIL import Image, ImageDraw
from skimage import measure
from scipy.ndimage import binary_opening, gaussian_filter
f='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/zheng2C.png'
im=Image.open(f).convert('RGB'); a=np.asarray(im).astype(float)
bar=a[1405:1435,1100:1330].mean(2)<100; c=np.where(bar.any(0))[0]; PX=(c.max()-c.min()+1)/10.; print('bar px',c.max()-c.min()+1,'px/mm',PX)
g=gaussian_filter(a.min(2),1.5); mask=g<235; mask[1390:]=False; mask[:12]=False; lab=measure.label(mask); mask=lab==lab[655,710]
cs=max(measure.find_contours(mask.astype(float),.5),key=len); m=np.array([710.,655.])
p=cs[:,::-1]-m; r=np.hypot(p[:,0],p[:,1])/PX; th=np.degrees(np.arctan2(-p[:,1],p[:,0]))
# web edge between two arms = local minimum of the distance from the mouth
from scipy.signal import argrelmin
rr=np.convolve(np.r_[r[-40:],r,r[:40]],np.ones(41)/41,'same')[40:-40]
mins=[i for i in argrelmin(rr,order=60)[0] if rr[i]<60]
out=[]
for i in mins: print('web edge middle at',round(th[i]),'deg, ',round(r[i],1),'mm from the mouth'); 
# take a stretch of 25 mm of outline to both sides of the minimum
d=np.hypot(*np.diff(cs[:,::-1],axis=0).T)/PX; s=np.r_[0,np.cumsum(d)]
im2=im.copy(); D=ImageDraw.Draw(im2); res={}
for i in mins:
    k=(s>s[i]-24)&(s<s[i]+24); q=cs[k][:,::-1]; q=q[::max(1,len(q)//36)]
    D.line([tuple(v) for v in q],fill=(0,255,255),width=2)
    u=(q-m)/PX; ang=np.radians(th[i]); R=np.array([[np.cos(ang),np.sin(ang)],[-np.sin(ang),np.cos(ang)]]); v=np.c_[u[:,0],-u[:,1]]@R.T
    res[int(round(th[i]))]=dict(middle_mm=round(float(r[i]),1),points=[[round(float(x),1),round(float(y),1)] for x,y in v])
im2.save('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/figures/surface/web_edge_callistoctopus_zheng2022_fig2C_traced.png')
json.dump(dict(px_per_mm=PX,web=res),open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/webedge.json','w'))

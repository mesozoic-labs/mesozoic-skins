# profile across parallel grooves: img cx cy angle(deg, direction of the grooves, counter-clockwise, picture) half_len_across half_len_along mm_per_px
import sys, numpy as np, math
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import find_peaks
f,cx,cy,ang,ha,hl,k=sys.argv[1:8]; cx,cy,ang,ha,hl,k=map(float,(cx,cy,ang,ha,hl,k))
a=np.asarray(Image.open(f).convert('L')).astype(float); a=ndi.gaussian_filter(a,0.6)
t=math.radians(ang); u=np.array([math.cos(t),-math.sin(t)]); v=np.array([math.sin(t),math.cos(t)])
best=None
for da in np.arange(-14,15,2):
    t=math.radians(ang+da); u=np.array([math.cos(t),-math.sin(t)]); v=np.array([math.sin(t),math.cos(t)])
    s=np.arange(-ha,ha+.5,0.5); l=np.arange(-hl,hl+1)
    X=cx+s[:,None]*v[0]+l[None]*u[0]; Y=cy+s[:,None]*v[1]+l[None]*u[1]
    p=ndi.map_coordinates(a,[Y,X],order=1).mean(1); p=p-ndi.gaussian_filter1d(p,30); e=p.std()
    if best is None or e>best[0]: best=(e,ang+da,p,s)
e,A,p,s=best
pk,pr=find_peaks(-p,prominence=max(6,0.5*e)); d=np.diff(s[pk])*k
w=[]
for i in pk:
    h=(p[i]+max(p[max(0,i-12):i+13]))/2; j=i
    while j>0 and p[j]<h: j-=1
    q=i
    while q<len(p)-1 and p[q]<h: q+=1
    w.append((s[q]-s[j])*k)
pk2,_=find_peaks(-p,prominence=2.0*e); d2=np.diff(s[pk2])*k
print('direction %.0f deg, contrast %.1f; grooves %d, spacing median %.1f mm (10-90 %%: %.1f-%.1f), width at half depth median %.1f; strong grooves %d spacing median %.1f'%(A,e,len(pk),np.median(d),np.percentile(d,10),np.percentile(d,90),np.median(w),len(pk2),np.median(d2) if len(d2) else -1))

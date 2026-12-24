"""Where do neighbouring arms of the holotype separate? (upper limit of a preserved web) distances from the mouth in mm."""
import sys,io,contextlib; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from fos_holo_mm import mm,dens
from fos_drawing import A
from scipy.spatial import cKDTree
order=['III_left','II_left','IV_left','IV_right','I_left','I_right','II_right','III_right']
for a,b in zip(order,order[1:]):
    P=mm(dens(A[a]['inner'],400)); Q=mm(dens(A[b]['outer'],400)); t=cKDTree(Q); d,j=t.query(P)
    r=np.hypot(*P.T); 
    print(a,'|',b,'closest',round(d.min(),2),'at',np.round(P[d.argmin()],1),'r',round(r[d.argmin()],1),'; gap >1 mm from r =',[round(float(r[k]),1) for k in range(len(P)) if d[k]>1][:1],' gap >3 mm from r=',[round(float(r[k]),1) for k in range(len(P)) if d[k]>3][:1], 'gap at r 40,60,80:',[round(float(d[np.argmin(abs(r-q))]),1) for q in (30,40,50,60,80)])

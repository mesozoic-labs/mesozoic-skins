# top view outline of DINO 2560 (cheeks and roof edges) from the front photograph through the fitted camera -> mm, frame of DINO 2560
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from head_camroof import *
b=fit(LM,1200); q=b.x; rv,c=look(q[1]*10,q[0]*10,1200,(400,q[5]*100,q[4]*100),q[2]*10); v=np.r_[q[3],rv,c/1000]
f=lambda P,z:[[round(float(a),1) for a in back(v,p,z)[:2]] for p in P]
o=dict(cheeks=f(R[::-1],z_wide)+f(Lft,z_wide),roof_right=f(Rr,z_roof)[::-1],roof_left=f(Lr,z_roof)[::-1]); 
# image left = animal's right (y negative)
json.dump(o,open(B+'work_head/dig/top2560photo.json','w')); print({k:len(p) for k,p in o.items()}, o['cheeks'][:3],o['cheeks'][-3:])

"""Eye capsules, buccal mass and ink sac of the holotype of Keuppia levante in mm (labelled drawing, fig. 2B of the original description), with the fossil colleague's px -> mm function."""
import sys, io, contextlib, json; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from fos_holo_mm import mm
    from fos_drawing import D
def box(p):
    q=np.array(mm(p)); c=q.mean(0); u,s,v=np.linalg.svd(q-c); a=(q-c)@v[0]; b=(q-c)@v[1]
    return q,dict(centre=[round(float(x),1) for x in (q.min(0)+q.max(0))/2],bbox_mm=[round(float(x),1) for x in np.ptp(q,axis=0)],long_axis=round(float(np.ptp(a)),1),short_axis=round(float(np.ptp(b)),1))
out={}
for k in ['eye_left','eye_right','buccal_mass','ink_sac','leaked_ink','ink_duct','body','imprint_left','imprint_right','muscle_left','muscle_right']:
    q,b=box(D[k]); out[k]=dict(b,points=[[round(float(x),1),round(float(y),1)] for x,y in q]); print(k,b)
eL,eR=np.array(out['eye_left']['points']),np.array(out['eye_right']['points']); print('outer edges of the capsules apart',round(float(np.ptp(np.r_[eL[:,0],eR[:,0]])),1),round(float(np.ptp(np.r_[eL[:,1],eR[:,1]])),1))
json.dump(out,open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/holo_eye.json','w'))

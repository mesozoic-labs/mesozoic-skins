"""All holotype outlines of fossils.json turned back to photo pixels and into millimetres of the ruler (lens distortion fitted). Compared with the uniform scale of the pack."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/check'); sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import json,io,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    from holo_mm_ruler import T2mm
    from fos_tps import warp
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
f=json.load(open(K+'fossils.json')); O=warp([(645,512)])[0]; MM=0.1388
def toT(p): p=np.array(p,float); return np.c_[O[0]-p[:,1]/MM,O[1]-p[:,0]/MM]
def L(p): return np.hypot(*np.diff(p,axis=0).T).sum()
mouth=T2mm([O])[0]
for k,v in f['outlines'].items():
    if not k.startswith('holotype'): continue
    p=np.array(v['points'],float); q=T2mm(toT(p))
    if 'arm' in k:
        a=np.r_[[[0,0]],p]; b=np.r_[[mouth],q]; print('%-36s pack %.1f  ruler %.1f mm (from the mouth, straight to the first point then along the line)  tip straight %.1f'%(k,L(a),L(b),np.hypot(*(q[-1]-mouth))))
    else:
        print('%-36s pack %.1f x %.1f  ruler %.1f x %.1f (along x across)'%(k,np.ptp(p[:,0]),np.ptp(p[:,1]),np.ptp(q[:,1]),np.ptp(q[:,0])))

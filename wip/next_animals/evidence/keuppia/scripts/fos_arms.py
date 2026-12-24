"""Arm centrelines, lengths and widths of the holotype MSNM i26320a: drawing 2B warped onto the photograph, millimetres by the published mantle (63 mm wide, 112 mm long)."""
import sys,json; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import numpy as np
from fos_drawing import D,A
from fos_tps import warp
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
MM=0.1400   # mm per photo pixel (see scale note)
def res(p,n=400):
    p=np.array(p,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.linspace(0,s[-1],n); return np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])],s[-1]
def warp_line(p): q,_=res(p,300); return warp(q)
tip_T=warp([(658,891)])[0]; mouth=warp([(645,512)])[0]; bm=warp([(645,533)])[0]; eyeL=warp([(603.5,558)])[0]; eyeR=warp([(687.5,558)])[0]
eyes=(eyeL+eyeR)/2
print('tip',tip_T,'mouth',mouth,'buccal centre',bm,'eyes',eyeL,eyeR,eyes)
print('ML tip->eyes mm at 0.14:',np.hypot(*(tip_T-eyes))*MM,' at bar 0.1302:',np.hypot(*(tip_T-eyes))*0.1302)
w=warp_line(D['body']); print('mantle width px',w[:,0].max()-w[:,0].min(),'->',(w[:,0].max()-w[:,0].min())*MM,(w[:,0].max()-w[:,0].min())*0.1302)
out={}
for n,a in A.items():
    o=warp_line(a['outer']); i=warp_line(a['inner'])
    if n=='I_right':   # extend its left edge below: shares the edge of I left; the distal part only one line
        pass
    # medial line: march along: for t in 0..1 use closest pairs
    from scipy.spatial import cKDTree
    # start level: y where both exist
    y0=min(o[0,1],i[0,1]) # smaller y = more distal
    oo=o[o[:,1]<=o[0,1]]; ti=cKDTree(i); 
    dd,jj=ti.query(o); mid=[];wid=[]
    for k in range(len(o)):
        # keep pairs that are mutual-ish and not clamped to the ends
        if jj[k] in (0,) : continue
        mid.append((o[k]+i[jj[k]])/2); wid.append(dd[k])
    mid=np.array(mid); wid=np.array(wid)
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(mid,axis=0).T))]
    out[n]=dict(mid=mid,wid=wid,s=s)
    base_gap=np.hypot(*(mid[0]-mouth))
    print(f"{n:9s} visible/drawn {s[-1]*MM:6.1f} mm; gap to mouth {base_gap*MM:5.1f}; mouth to tip {(s[-1]+base_gap)*MM:6.1f}; widths(mm) at 0,20,40..:",' '.join(f"{np.interp(q/MM,s,wid)*MM:.1f}" for q in range(0,int(s[-1]*MM)+1,20)))
np.save(K+'work_fossils/holo/arms.npy',out,allow_pickle=True)

import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_straight import *
rows=S['rows']; mm=1e4
Vm=V*mm
ranks=[int(r) for r in rows[:,0]]
hipk=locate(P0[:2]*mm); hdh=np.degrees(np.arctan2(FH[1],FH[0]))
plates={r:n for n,r in PL.items()}; spikes=set(SP.values())
limb={5,27,6,20,37,34,51,55,19,21,43,66,59,80,14,23,49}|{91,99,100,101,102,108,109,110,113,114,115,118,122,124,131,137,143,150,161,162,163,164,165,166,168,172,173,174,178,186,188,192,196,200,202,207,208,209,213,218,221,222,224}
out=np.zeros_like(Vm); info={}
import json
def move(P,k,h):
    a=np.radians(-h); c,s_=np.cos(a),np.sin(a); d=P[:,:2]-np.array([PX[k],PY[k]]); q=np.empty_like(P)
    q[:,0]=(s[hipk]-s[k])+c*d[:,0]-s_*d[:,1]; q[:,1]=s_*d[:,0]+c*d[:,1]; q[:,2]=P[:,2]; return q
for r in ranks:
    m=vr==r
    if not m.any(): continue
    P=Vm[m]
    if r in (0,5,27,6,20,37,34,51,55) or (r in limb and P[:,0].mean()<400): k,h=hipk,hdh
    elif r in limb:      # fore limbs and shoulder girdle: move with the front of the chest (D2)
        k=locate(np.array([1150,171.])); h=hd[k]
    elif r in plates or r in spikes:
        lo=P[P[:,2]<np.quantile(P[:,2],0.12)]; k=locate(lo.mean(0)[:2]); h=hd[k]
    else:
        # ribs: use their upper (head) end; others centroid
        top=P[P[:,2]>np.quantile(P[:,2],0.93)] if np.ptp(P[:,2])>380 and np.ptp(P[:,2])>1.3*np.ptp(P[:,0]) else P
        k=locate(top.mean(0)[:2]); h=hd[k]
    if r in (11,28): 
        k=locate(np.array([2070,-330.])); h=hd[k]
    out[m]=move(P,k,h); info[r]=(float(s[hipk]-s[k]),float(h))
np.savez(OUT+'straight0.npz',V=out,F=F,vr=vr,fr=frk); json.dump({str(k):v for k,v in info.items()},open(OUT+'straight0.json','w'))
from sk_render import *
rng=np.random.default_rng(3); cols=rng.integers(110,235,(300,3)); cf=cols[np.clip(frk,0,299)]
def pic(right,up,res,box,name,sel=None,step=250):
    f_=F if sel is None else F[sel]; c_=cf if sel is None else cf[sel]
    im,inf=render(out,f_,right,up,res,box=box,colors=c_); g=grid(im,inf,step,1,fs=12); g.save(OUT+name); print(name,g.size)
zg=-1400
pic((-1,0,0),(0,0,1),0.35,(-3300,3000,-1500,1450),'st_left.png')
pic((1,0,0),(0,1,0),0.35,(-3000,3300,-800,800),'st_top.png')
pic((0,1,0),(0,0,1),0.6,(-900,900,-1500,1450),'st_front.png')

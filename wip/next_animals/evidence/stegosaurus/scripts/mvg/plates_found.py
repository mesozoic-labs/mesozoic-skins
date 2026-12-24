"""Plates of the recommended skeleton (shapes, rows and outward lean of the bone researcher) moved to the vertebrae where the two finds had them:
does that fit in the standing pose, and what do the recommended limits do? Also: do plate numbers of both animals match by size? (own code)"""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg']
from plates_rec import *
from PIL import Image
T=np.gradient(P,axis=0); T[:,1]=0; T/=np.linalg.norm(T,axis=1)[:,None]      # points backward along the column
N_=np.stack([T[:,2],np.zeros(len(T)),-T[:,0]],1)                              # square to it, upward
N_*=np.sign(N_[:,2:3])
ax=[k for k,n in enumerate(names) if n.split('_')[0][:2] in('C1','CD','CV') or n[0]=='D' or 'acr' in n.lower() or 'pelvi' in n.lower() or 'ilium' in n.lower()]
VX=V[np.unique(F[np.isin(bone,ax)])]; VX=VX[np.abs(VX[:,1])<.045]
def spine_top(i):
    h=[]
    for lo,hi in((-.05,.05),(-.09,.09)):
        q=(VX-P[i])@T[i]; m=(q>lo)&(q<hi)&(np.linalg.norm(VX-P[i],axis=1)<.42)
        if m.sum()>5: h.append(((VX[m]-P[i])@N_[i]).max()); break
    return h[0] if h else np.nan
TOP=np.array([spine_top(i) for i in range(len(P))]); good=np.isfinite(TOP); TOP=np.interp(np.arange(len(P)),np.arange(len(P))[good],TOP[good]); TOPs=np.convolve(np.pad(TOP,1,mode='edge'),[.25,.5,.25],'valid')
FOUND={1:'C2',2:'CV3',3:'CV4',4:'CV5',5:'CV6',6:'CV7',7:'CV8',8:'CV10',9:'CV13',10:'D4',11:'D7',12:'D11',13:'CD2',14:'CD8',15:'CD15',16:'CD21',17:'CD26',18:'CD31',19:'CD34'}
def move(x,k,to,extra_out=0.):
    i=seat(np.array(rec[k]['base_middle_bone'])); j=COL.index(to) if isinstance(to,str) else to; b=np.array(rec[k]['base_middle_bone']); c=(b-P[i])@N_[i]-TOPs[i]; along=(b-P[i])@T[i]
    a0,a1=np.arctan2(T[i][2],-T[i][0]),np.arctan2(T[j][2],-T[j][0]); R=Ry(a0-a1) if False else Ry(-(a1-a0)*-1)
    # rotation about y that turns T[i] into T[j]
    ang=np.arctan2(T[i][2]*T[j][0]-T[i][0]*T[j][2],T[i][0]*T[j][0]+T[i][2]*T[j][2]); R=Ry(ang)
    if np.linalg.norm(R@T[i]-T[j])>1e-6: R=Ry(-ang)
    assert np.linalg.norm(R@T[i]-T[j])<1e-6
    nb=P[j]+N_[j]*(TOPs[j]+c); nb[1]=b[1]; return (x-b)@R.T+nb,nb
if __name__=='__main__':
    # size match by number
    typ={5:76,6:191,7:323,8:430,10:535,11:560,12:610,13:695,14:785,15:630,16:410,17:290}; so={k:1000*p['length_m'] for k,p in rec.items()}
    for off in(-1,0,1):
        ks=[k for k in range(6,18) if k+off in typ and k!=14 and k in so]; r=np.array([np.log(so[k]/(.804*typ[k+off])) for k in ks]); print('offset',off,'plates',ks,'rms of log ratio %.3f'%np.sqrt((r**2).mean()),np.round(r,2))
    print('spine tops above the centres (m):',{c:round(float(t),3) for c,t in zip(COL,TOPs)})
    X={num(n):pts(n,24000) for n in pl}; which=sys.argv[1]
    M={}; base={}
    for k,x in X.items(): M[k],base[k]=move(x,k,FOUND[k])
    seats={k:COL.index(FOUND[k]) for k in X}; trees={k:cKDTree(v) for k,v in M.items()}; Qs={k:v[:6000] for k,v in M.items()}
    P0={'rest':({},{}),**{k:POSES[k] for k in('neck 6 left','neck 6 right','neck up 2/4','trunk up 2','trunk 2 left','trunk 2 right','tail limit left','tail limit right','tail up 2 deg','strike left','strike right')}}; res={}
    for nm,(u,s_) in P0.items():
        o={}
        for a in range(1,19):
            for b in(a+1,a+2):
                if b not in M: continue
                R,t=relt(seats[a],seats[b],u,s_); q=trees[a].query(Qs[b]@R.T+t,distance_upper_bound=.06 if nm=='rest' else .025)[0].min()
                if np.isfinite(q): o['%d-%d'%(a,b)]=round(1000*float(q))
        res[nm]=o; print(nm,o,flush=True)
    json.dump(dict(base={k:[round(float(c),3) for c in v] for k,v in base.items()},seats=FOUND,clearance=res),open(R0+'work/plates_found.json','w'))
    # picture: side view
    from rig import draw,Q,PT,RK
    keep=(PT=='axial')|np.isin(PT,['skull','jaw','femur_L','shin_L','foot_L','humerus_L','forearm_L','hand_L']); arm=[n for n in np.unique(RK[PT=='axial'])]
    plate_r={v['rank'] for v in json.load(open(R0+'work_skel/armour.json')).values() if 'rank' in v}; keep&=~np.isin(RK,list(plate_r))
    draw(np.concatenate([Q[keep]]+[M[k] for k in M]),'right',(-3.,3.,-.05,2.65),230,R0+'work/plates_found_side.png',text='plates over the vertebrae where the two finds had them')

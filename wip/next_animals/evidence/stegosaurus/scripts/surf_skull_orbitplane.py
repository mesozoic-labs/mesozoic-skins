import numpy as np, json
W='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_surface/'
P=np.load(W+'skull_cloud.npy'); X0=P[:,0].max(); Z0=-14.3; J=json.load(open(W+'sophie_head.json')); P=P-[X0,0,Z0]
for nm,sg in(('right',-1),('left',1)):
    c=np.array(J['orbit_'+nm]); s=P[:,1]*sg; R=[]
    for u,w in c:
        k=np.hypot(P[:,0]-u,P[:,2]-w)<6
        if k.sum()>3: q=s[k]; R.append([u,q.max(),w])
    R=np.array(R); o=R.mean(0); w,e=np.linalg.eigh(np.cov((R-o).T)); n=e[:,0]; n=n if n[1]>0 else -n
    print(nm,'rim centre',o.round(1),'outward normal',n.round(3),'turned forward %.0f deg, up %.0f deg'%(np.degrees(np.arctan2(n[0],n[1])),np.degrees(np.arcsin(n[2]))),'rim y front %.0f rear %.0f top %.0f bottom %.0f'%tuple(R[f][:,1].mean() for f in(R[:,0]>np.quantile(R[:,0],.85),R[:,0]<np.quantile(R[:,0],.15),R[:,2]>np.quantile(R[:,2],.85),R[:,2]<np.quantile(R[:,2],.15))))
# beak: width of the premaxillae near the tip, notch
for u in(-3,-6,-10,-15,-20,-30,-40,-50,-60):
    k=abs(P[:,0]-u)<2.5; q=P[k]; lo=q[q[:,2]<np.percentile(q[:,2],35)]; print(u,'y %.0f..%.0f width %.0f; z %.0f..%.0f'%(q[:,1].min(),q[:,1].max(),np.ptp(q[:,1]),q[:,2].min(),q[:,2].max()),'gap in middle', np.round(np.diff(np.sort(q[:,1])).max(),1))

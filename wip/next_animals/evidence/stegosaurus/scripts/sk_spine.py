"""Ventral rims of every vertebral body from the scan: bridging edge of the convex hull of the lateral silhouette."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from scipy.spatial import ConvexHull; import json
S=load(True); C,cr=S['C']*1e4,S['cr']      # mm
# order from the head to the tail. (rank, number of vertebrae, names)
SEQ=[(92,['CV4']),(85,['CV5']),(83,['CV6']),(35,['CV7','CV8']),(82,['CV9']),(68,['CV10']),(67,['CV11']),(57,['CV12']),(44,['CV13']),
(47,['D1']),(31,['D2']),(36,['D3']),(29,['D4']),(32,['D5']),(15,['D6']),(24,['D7']),(3,['D8','D9','D10']),(22,['D11']),(26,['D12']),(30,['D13']),(0,['HIP']),
(8,['CDa','CDb','CDc']),(41,['CDd']),(45,['CDe']),(52,['CDf']),(17,['CDg','CDh']),(53,['CDi']),(70,['CDj']),(33,['CDk','CDl']),(84,['CDm']),(87,['CDn']),(95,['CDo']),(96,['CDp']),(94,['CDq']),(54,['CDr','CDs']),(25,['CDt','CDu','CDv']),(106,['CDw']),(105,['CDx']),(74,['CDy','CDz','CDaa']),(111,['CDab']),(120,['CDac']),(125,['CDad']),(128,['CDae']),(139,['CDaf']),(144,['CDag']),(148,['CDah']),(170,['CDai']),(129,['CDaj','CDak']),(146,['CDal']),(203,['CDam']),(206,['CDan']),(215,['CDao']),(204,['CDap']),(216,['CDaq']),(223,['CDar']),(225,['CDas'])]
cen=[C[cr==r].mean(0) for r,_ in SEQ]
if __name__=='__main__':
    n=sum(len(b) for a,b in SEQ if a not in(0,)); print('vertebra slots',n)
    for i,(r,nm) in enumerate(SEQ):
        a=cen[max(0,i-1)]; b=cen[min(len(SEQ)-1,i+1)]
        t=(a-b)/np.linalg.norm(a-b); lat=np.cross([0,0,1.],t); lat/=np.linalg.norm(lat); up=np.cross(t,lat)
        P=C[cr==r]; q=P-cen[i]; s=q@t; h=q@up
        H=ConvexHull(np.c_[s,h]); v=np.c_[s,h][H.vertices]; w=np.roll(v,-1,0); e=w-v; L=np.linalg.norm(e,axis=1)
        nrm=np.stack([e[:,1],-e[:,0]],1)/L[:,None]     # outward normal for ccw hull
        ok=nrm[:,1]<-np.cos(np.radians(40)); k=np.argsort(-np.where(ok,L,0))[:2]
        print('%-14s rank %3d  extent along %.0f, edges: %s'%('/'.join(nm),r,np.ptp(s),'; '.join('%.0f mm @%.0fdeg'%(L[j],np.degrees(np.arctan2(nrm[j,0],-nrm[j,1]))) for j in k)))

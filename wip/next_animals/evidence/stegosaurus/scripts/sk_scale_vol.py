"""Scale of the scan from published volumes: Brassey et al. 2015 suppl. Table S1 (plates) and Table 1 (convex hulls of segments, preferred pose)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from scipy.spatial import ConvexHull; import statistics as st
S=load(True); V,F,fr,vr=S['V'],S['F'],S['fr'],S['vr']; C,cr=S['C'],S['cr']
def vol(r):
    T=V[F[fr==r]]; T=T-T.mean((0,1)); return abs(np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])).sum()/6)
tab=[0.000023,0.000031,0.000035,0.000036,0.000209,0.000168,0.000291,0.000623,0.001120,0.001914,0.001374,0.001801,0.003087,0.002467,0.001515,0.001428,0.000441,0.000287,0.000057]
s=[]
for n in range(1,20):
    v=vol(PL[n]); k=(tab[n-1]/v)**(1/3)*1000; s.append(k); print('plate %2d mesh vol %.3e unit3, table %.6f m3 -> %.0f mm/unit; at 10000: %.6f m3'%(n,v,tab[n-1],k,v*1000))
print('plates median %.0f mean %.0f sd %.0f'%(st.median(s),st.mean(s),st.pstdev(s)))
def hull(rs): return ConvexHull(np.vstack([C[cr==r] for r in rs])).volume
seg={'femur R':([5],.0166),'femur L':([27],.0159),'shank R':([6],.0091),'shank L':([20],.0084),'humerus R':([19],.0084),'humerus L':([21],.0098),'forearm R':([43,59],.0042),'forearm L':([66,80],.0046),'skull+jaw':([11,28],.0056),'skull only':([11],.0056)}
for n,(rs,t) in seg.items():
    v=hull(rs); print('%-11s hull %.4e -> %.0f mm/unit'%(n,v,(t/v)**(1/3)*1000))

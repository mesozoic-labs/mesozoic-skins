import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *
S=load(True); C,cr,rows=S['C'],S['cr'],S['rows']
used={0:'hip block'}
for n,r in PL.items(): used[r]='plate %d'%n
for n,r in SP.items(): used[r]='spike '+n
for r,n in {5:'femur R',27:'femur L',6:'shin R',20:'shin L',37:'pubis R',34:'pubis L',51:'ischium R',55:'ischium L',23:'scap L',14:'scap R',49:'coracoid R?',19:'humerus R',21:'humerus L',43:'ulna R',66:'ulna L',59:'radius R',80:'radius L',11:'skull',28:'jaw'}.items(): used[r]=n
for r in rows:
    k=int(r[0]); P=C[cr==k]
    if len(P)==0: continue
    if P[:,2].max()<-0.112: continue
    m=P.mean(0)
    print('%3d n%6d  x %.4f y %.4f z %.4f  z %.4f..%.4f x %.4f..%.4f  ext %.4f %.4f %.4f  %s'%(k,len(P),*m,P[:,2].min(),P[:,2].max(),P[:,0].min(),P[:,0].max(),*r[4:7],used.get(k,'')))

import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *
S=load(True); C=S['C']; cr=S['cr']; rows=S['rows']
# feet and hands: every piece with top below z=-0.115
for r in rows:
    k=int(r[0]); P=C[cr==k]
    if len(P)<50: continue
    if P[:,2].max()<-0.112: print('%3d x %.4f y %.4f z %.4f..%.4f  size %.4f %.4f %.4f'%(k,P[:,0].mean(),P[:,1].mean(),P[:,2].min(),P[:,2].max(),*r[4:7]))

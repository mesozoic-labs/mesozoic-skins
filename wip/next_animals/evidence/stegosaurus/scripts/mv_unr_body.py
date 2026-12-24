import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import mv_unroll_view as U, numpy as np
m=np.abs(U.W)<0.04
U.S,U.W,U.V,U.Rk=U.S[m],U.W[m],U.V[m],U.Rk[m]
col=U.NECK+U.TAIL+[0]
U.view(0.0,1.0,-0.08,0.2,1800,'unb_1.png',col,0.05); U.view(1.3,2.3,-0.08,0.28,1800,'unb_2.png',col,0.05); U.view(2.2,3.2,-0.12,0.3,1800,'unb_3.png',col,0.05)

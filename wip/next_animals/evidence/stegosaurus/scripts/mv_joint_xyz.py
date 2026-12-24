"""3D centres of the joints between vertebral bodies in the scan's mount, from the straightened coordinates (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np, json; from mv_unroll import *
z=np.load(M.OUT+'column_curve.npz'); s,p=z['s'],z['p']; t,u,l=frame(s,p)
J=[('skull-atlas',.200),('atlas-axis',.231),('axis-C3',.306),('C3-C4',.380),('C4-C5',.468),('C5-C6',.560),('C6-C7',.649),('C7-C8',.731),('C8-C9',.818),('C9-C10',.916),('C10-C11',1.022),('C11-C12',1.114),('C12-C13',1.224),('C13-D1',1.324),('D1-D2',1.413),('D2-D3',1.501),('D3-D4',1.600),('D4-D5',1.7035),('D5-D6',1.816),('D6-D7',1.930),('D7-D8',2.060),('D8-D9',2.166),('D9-D10',2.272),('D10-D11',2.374),('D11-D12',2.476),('D12-D13',2.576),('D13-D14',2.685),('S4-Cd1',3.026),('Cd1-Cd2',3.088),('Cd2-Cd3',3.152)]
P=np.array([[np.interp(a,s,p[:,k]) for k in range(3)] for _,a in J])
d=np.linalg.norm(np.diff(P,axis=0),axis=1)
for (n,a),q,dd in zip(J,P,np.r_[d,np.nan]): print(f'{n:12s} s {a:.3f}  xyz {q.round(3)}  to next {1000*dd:.0f} mm straight')
# curve length per 5 cm of chord : wiggle check
for a in np.arange(1.3,2.7,0.1):
    q=np.array([[np.interp(b,s,p[:,k]) for k in range(3)] for b in (a,a+0.1)]); print('s %.1f chord/arc %.3f'%(a,np.linalg.norm(q[1]-q[0])/0.1),q[0].round(3))

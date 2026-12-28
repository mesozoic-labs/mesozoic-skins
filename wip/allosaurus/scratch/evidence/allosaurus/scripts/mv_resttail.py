# tail of the resting pose: slopes so that the underside lies on the ground from about Ca18 on, turns of at most 3 deg per joint
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from mv_pose3 import *
from scipy.optimize import minimize
P=ry(-12); q0=np.array([0,0,.665])+P@np.array([-.290,0,.095])
D=np.array([SK.station(float(SK.CV['Ca%d'%i][3][0])) for i in range(1,49)]); dep=np.array([d['line_z']-d['bottom'] for d in D])
def und(s):
    z=q0[2]+np.r_[0,np.cumsum(TL*np.sin(s*R))]; m=(z[1:]+z[:-1])/2; return m-dep*np.cos(s*R)
def cost(k):
    s=np.interp(np.arange(48),KN,k); u=und(s); d=np.diff(s); w=np.r_[np.zeros(14),np.ones(34)]
    pen=5*(max(-15-k[0],0)**2+max(k[0]+13,0)**2)
    return pen+2e3*(w*(u-.012)**2).sum()+4e4*(np.minimum(u-.004,0)**2).sum()+.02*(np.maximum(np.abs(d)-2.4,0)**2).sum()*50+.002*(np.diff(d)**2).sum()
KN=np.array([0,3,6,10,14,18,23,31,47]); k=np.array([-14,-21,-20,-12,-6,-4,-4,-3,-3.])
for _ in range(3): k=minimize(cost,k,method='Nelder-Mead',options=dict(maxiter=6000,maxfev=6000,xatol=1e-3,fatol=1e-9)).x
s=np.interp(np.arange(48),KN,k); print(np.round(k,2)); print('slopes',np.round(s,1).tolist()); print('underside',np.round(und(s),3).tolist()); print('largest turn',np.abs(np.diff(s)).max())
json.dump(np.round(s,2).tolist(),open(W0+'rest_tail.json','w'))

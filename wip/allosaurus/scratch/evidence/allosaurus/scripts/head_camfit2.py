import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from head_camfit import *
def fit(LM,dist,free=True,x0=None):
    best=None
    def rs(q):   # q: el,az,roll, target x,z , y , f , widths ; distance fixed
        rv,c=look(q[1]*10,q[0]*10,dist,(400,q[5]*100,q[4]*100),q[2]*10); w=np.r_[q[3],rv,c/1000,q[6],q[7]]
        return resid(w,LM)
    for el in (4.5,6,7):
        q0=np.array([el,-.8,.8,dist*1.25/1000/1000*1000/1000*1.0,2.5,0,1.1,1.4]); q0[3]=dist/1000*1.3
        r=least_squares(rs,q0,x_scale='jac',max_nfev=300)
        if best is None or r.cost<best.cost: best=r
    return best
for zc,xc in ((404,238),(385,226),(409,250)):
    L=list(LM); L[2]=((xc,-1,zc),'crest',(68,252)); L[3]=((xc,1,zc),'crest',(378,193))
    for dist in (900,1100,1400,2000,3000):
        b=fit(L,dist); q=b.x; print('crest at',xc,zc,'dist',dist,'cost %.0f'%b.cost,'elev %.0f az %.0f roll %.0f'%(q[0]*10,q[1]*10,q[2]*10),'half widths x0.81: crest %.0f po %.0f'%(q[6]*81,q[7]*81))

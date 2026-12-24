"""Holotype lengths in millimetres straight from the ruler in the uncropped photograph (lens distortion fitted), against the uniform 0.1388 mm per px of the pack."""
import numpy as np, json, sys, io, contextlib
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
sys.path.insert(0,K+'scripts')
from scipy.optimize import least_squares
z=np.load(K+'work_check/ruler.npz'); ys,N=z['ys'],z['N']; m=(ys>210)&(ys<1080)
ys,N=ys[m][::20],N[m][::20]
xr=860.5+(842-860.5)*(ys-200)/(1090-200)+5; cx,cy=461.5,615.
r2=(xr-cx)**2+(ys-cy)**2
def f(p,rob=False): m0,k,c=p; return (ys-cy)*(1+k*1e-7*r2)/m0+c-N
s=least_squares(f,(3.7,0.5,160),loss='soft_l1',f_scale=0.3); m0,k,c=s.x; print('m0 px/mm %.3f  k %.3e  rms %.2f mm'%(m0,k*1e-7,np.sqrt(np.mean(f(s.x)**2))))
s0=least_squares(lambda p:(ys-cy)/p[0]+p[1]-N,(3.7,160),loss='soft_l1',f_scale=0.3); print('uniform px/mm %.3f rms %.2f'%(s0.x[0],np.sqrt(np.mean((( ys-cy)/s0.x[0]+s0.x[1]-N)**2))))
OFF=np.array([215.726923,0.0436975]); S=np.array([0.5002167791515727,0.5003660548785401])
def T2mm(p):
    q=np.asarray(p,float)*S+OFF-np.array([cx,cy]); r2=(q**2).sum(1); return q*(1+k*1e-7*r2)[:,None]/m0
def T2mm_u(p):
    q=np.asarray(p,float)*S+OFF-np.array([cx,cy]); return q/s0.x[0]
if __name__=='__main__':
    with contextlib.redirect_stdout(io.StringIO()):
        from fos_tps import warp
        from fos_drawing import D,A
    def dens(p,n=300):
        p=np.array(p,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.linspace(0,t[-1],n); return np.c_[np.interp(u,t,p[:,0]),np.interp(u,t,p[:,1])]
    for name,F in (('distortion fitted',T2mm),('uniform ruler',T2mm_u),('pack 0.1388',lambda p:np.asarray(p,float)*0.1388)):
        b=F(warp(dens(D['body']))); tip=b[np.argmax(b[:,1])]
        el=F(warp(dens(D['eye_left']+[D['eye_left'][0]]))); er=F(warp(dens(D['eye_right']+[D['eye_right'][0]])))
        eye=(0.5*(el.min(0)+el.max(0))+0.5*(er.min(0)+er.max(0)))/2
        bm=F(warp(dens(D['buccal_mass']+[D['buccal_mass'][0]]))); mouth=F(warp([(645,512)]))[0]
        width=b[:,0].max()-b[:,0].min()
        print('%-18s rear-eyes %.1f  rear-mouth %.1f  width %.1f  buccal %.1f x %.1f  eyes apart %.1f'%(name,tip[1]-eye[1],tip[1]-mouth[1],width,np.ptp(bm[:,1]),np.ptp(bm[:,0]), (er[:,0].min()+er[:,0].max()-el[:,0].min()-el[:,0].max())/2))

"""Independent force balance of the mean jet of the recommendation: speed, swing of speed, heave. Uses only the jet table of the pack."""
import json, numpy as np
from scipy.interpolate import CubicSpline
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
T=json.load(open(B+'movement.json'))['recommendation']['jet_cycle_table']; R=np.array(T['rows'],float)
ph,w,ln,fun,mouth=R[:,0],R[:,1],R[:,2],R[:,3],R[:,4]
rho=1027.0; P=1.35; V0=110.6e-6; A0=np.pi/4*0.009**2; S=np.pi/4*0.050*0.042; m0=0.170; Vw0=33e-6
def per(y): 
    y=np.array(y); x=ph.copy(); 
    if abs(x[-1]-1)>1e-9: x=np.r_[x,1.0]; y=np.r_[y,y[0]]
    y=y.copy(); y[-1]=y[0]; return CubicSpline(x,y,bc_type='periodic')
W,Lf,Mo,Pi=per(w),per(ln),per(mouth),per(R[:,8]); 
def run(Cd,ca=0.10,share=(1.0,1.0),n=4000,cyc=14):
    dt=P/n; v=0.12; z=0.0; vz=0.0; out=[]; Z=[]; th=[]
    for k in range(cyc*n):
        p=(k%n)/n; V=lambda q: V0*float(W(q))**2*float(Lf(q))
        if k<n: pre.append(((V((p+1/n)%1)-V(p))/dt, max(float(Mo(p)),0.12), float(W(p)), float(Pi(p)), V(p)))
        dV,mo,ww,pi_,VV=pre[k%n]; m=m0+rho*(Vw0+VV-V0); ma=ca*rho*0.195e-3
        F=0.0
        if dV<0: Q=-dV; F=rho*Q*Q/(A0*mo)
        D=0.5*rho*Cd*S*ww*ww*v*abs(v); I=rho*max(dV,0)*v
        a=np.radians(20+pi_-0.0); ax=(F*np.cos(np.radians(30))-D-I)/(m+ma); v+=ax*dt
        if k>=(cyc-1)*n: out.append(v); th.append(F); Z.append(F*np.sin(np.radians(30)))
    out=np.array(out); th=np.array(th); Z=np.array(Z); f=Z-Z.mean(); vz=np.cumsum(f)*dt/(0.204*1.6); vz-=vz.mean(); z=np.cumsum(vz)*dt; z-=z.mean()
    return out,th,z
for Cd in (0.6,0.8,1.0):
    pre=[]; v,th,z=run(Cd); x=np.arange(len(v))/len(v)
    print(f'Cd {Cd}: mean {v.mean():.3f} m/s, {v.mean()*P/0.112:.2f} mantle lengths per jet, lowest {v.min()/v.mean():.2f} at {x[v.argmin()]:.2f}, highest {v.max()/v.mean():.2f} at {x[v.argmax()]:.2f}; thrust mean {th.mean()*1e3:.1f} mN, peak {th.max()*1e3:.0f} mN; heave {z.min()*1e3:.1f} to {z.max()*1e3:.1f} mm')
print('table: mean 0.124, lowest',R[:,6].min(),'highest',R[:,6].max())

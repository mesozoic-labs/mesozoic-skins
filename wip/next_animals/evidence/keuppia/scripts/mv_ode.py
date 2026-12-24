"""Force balance of one jet cycle. Checks whether the recommended squeeze of the mantle carries the recommended speed, and how
strongly the speed swings. All body numbers are estimated; the shape of the squeeze is the one measured on the video of amodio2021."""
import json, numpy as np
W='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/'
a=json.load(open(W+'amodio_cycle.json')); P=np.array(a['phase']); w=np.array(a['width']); s=(1-w)/(1-w.min())   # 0 = widest, 1 = narrowest
RHO=1027.0
OPEN=np.array([.25,.55,.85,.97,1,1,.95,.90,.82,.75,.66,.56,.42,.20,.12,.12,.12,.12,.12,.15,.25])                # share of the widest funnel mouth
def per(x,xp,fp): return np.interp(x%1.0,xp,fp)
def run(V0,mt,Vfull,full,loss,T,dj, Cd,A,added=0.1,dir_deg=30.0,pitch=10.0,n=4000,cyc=30):
    """V0 outer volume of the mantle at rest (m3), mt mass without the mantle water, Vfull water in the full mantle, full = widest width over rest, loss of width, period, widest funnel mouth, drag coefficient on frontal area A"""
    ph=np.arange(n)/n; wd=full*(1-loss*per(ph,P,s)); V=V0*wd**2; k=np.ones(41)/41; V=np.convolve(np.r_[V[-20:],V,V[:20]],k,'valid'); Q=-np.gradient(np.r_[V[-1],V,V[0]])[1:-1]/(T/n)
    Af=np.pi/4*(dj*per(ph,P,np.sqrt(OPEN)))**2; m=mt+RHO*(Vfull-(V.max()-V))+added*RHO*(V+mt/1050*0.4)
    F=np.where(Q>0,RHO*Q**2/Af,0); jet=np.where(Q>0,Q/Af,0); th=np.radians(dir_deg)
    u=0.1; U=np.zeros(n)
    for c in range(cyc):
        for i in range(n):
            ram=RHO*max(-Q[i],0)*u
            u+=(F[i]*np.cos(th)-0.5*RHO*Cd*A*u*abs(u)-ram)/m[i]*(T/n)
            U[i]=u
    return dict(ph=ph,U=U,mean=U.mean(),lo=U.min()/U.mean(),hi=U.max()/U.mean(),phlo=ph[U.argmin()],phhi=ph[U.argmax()],out=(V.max()-V.min())*1e6,Fmean=F.mean(),Fmax=F.max(),jet=jet.max(),lift=(F*np.sin(th)).mean(),m=m.mean(),way=U.mean()*T,F=F)
def show(t,r,L): print(f"{t:46s} squeezed out {r['out']:.1f} cm3, mean thrust {r['Fmean']*1e3:.1f} mN, peak {r['Fmax']*1e3:.0f} mN, jet {r['jet']:.2f} m/s, mean speed {r['mean']:.3f} m/s = {r['mean']/L:.2f} mantle lengths/s, swing {r['lo']:.2f} to {r['hi']:.2f}, slowest at {r['phlo']:.2f}, fastest at {r['phhi']:.2f}, way per jet {r['way']/L:.2f} mantle lengths, mean lift of the jet {r['lift']*1e3:.1f} mN")
if __name__=='__main__':
    # the filmed animal: 6.5 cm, 125 g; mantle 0.55 x 0.46 x 1 mantle lengths, funnel mouth 0.08 mantle lengths, arms raised (large drag)
    L=.065; V=np.pi/6*L*(.55*L)*(.46*L); A=np.pi/4*(.55*L)*(.46*L)
    for Cd in (.6,1.0,1.5,2.0,2.5): show(f'Octopus vulgaris 6.5 cm, 0.77 s, Cd {Cd}',run(V,.125-.010,1.3*V*(1-w.min()**2),1.0,1-w.min(),.77,.08*L,Cd,A),L)
    L=.112; V=110.3e-6; A=np.pi/4*.050*.042
    for Cd in (.4,.6,.8,1.2):
        for loss in (.11,.13,.15): show(f'Keuppia, 1.35 s, loss {loss}, Cd {Cd}',run(V,.16,40e-6,1.03,loss,1.35,.0095,Cd,A),L)

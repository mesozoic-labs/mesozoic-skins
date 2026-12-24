"""Sideways swing of a limp but springy tail behind a walking pelvis: harmonic response of a chain (own code)."""
import numpy as np
from math import pi
n=15; L=2.65; dl=L/n; s=(np.arange(n)+.5)*dl
flesh=(1-s/L)**1.7+.02; flesh*=196./flesh.sum()                      # kg, flesh and bone of the tail (Dempsey 249 - 53 armour)
arm=np.interp(s,[0,.2,.55,.9,1.3,1.7,2.0,2.25,2.6],[4,8,9,8,5,2,1.5,6,1]); arm*=53./arm.sum(); m=flesh+arm
# absolute heading th_j of link j (positive: tail points to the left); node j centre: y_j = y0 + sum_{k<j} dl*th_k + dl/2*th_j ; th_j = psi + sum_{i<=j} d_i
A=np.zeros((n,n))
for j in range(n):
    A[j,:j]=dl; A[j,j]=dl/2
T1=np.tril(np.ones((n,n))); B=A@T1; M=B.T@np.diag(m)@B; 
stiff=(1-np.arange(n)*dl/L+.05)**2.2
def modes(k): 
    w=np.linalg.eigvals(np.linalg.solve(M,np.diag(k*stiff))); return np.sqrt(np.sort(w.real))/(2*pi)
def response(f1,zeta,T,psi,y0,cy=0.):
    k=1.; f=modes(1.)[0]; k=(f1/f)**2; K=np.diag(k*stiff); w=2*pi/T; C=2*zeta/(2*pi*f1)*K
    one=np.ones(n); base=y0+ (A@one)*psi                                   # rigid motion of the tail with the pelvis
    d=np.linalg.solve(K+1j*w*C-w*w*M, w*w*B.T@(m*base)); th=psi+T1@d; tip=y0+dl*th.sum(); 
    return d,th,tip
if __name__=='__main__':
    # pelvis: heading of the tail base +2.5 deg to the left when the left foot lands (t=0): psi=cos(2 pi t); sway of the pelvis Y = .085 m, furthest left at .46
    psi=np.radians(2.5); y0=.085*np.exp(-1j*2*pi*.46)
    print('first own frequencies for unit stiffness',modes(1.)[:3])
    for T in(1.8,2.0,2.4):
        for f1 in(.3,.45,.6,.9,2.):
            for z in(.3,.6):
                d,th,tip=response(f1,z,T,psi,y0)
                rel=tip-y0*1.0
                lag=lambda c:(-np.angle(c)/(2*pi))%1
                print('T %.1f own freq %.2f damping %.1f | tip swing in space +-%.3f m, lag %.2f | relative to pelvis middle +-%.3f lag %.2f | bend sum front/mid/rear deg %s | joint lag %s'%(T,f1,z,abs(tip),lag(tip),abs(rel),lag(rel),[round(float(np.degrees(abs(d[a:b].sum()))),1) for a,b in((0,5),(5,10),(10,15))],[round(float(lag(d[a:b].sum())),2) for a,b in((0,5),(5,10),(10,15))]))

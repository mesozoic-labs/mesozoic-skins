"""Independent volume, weight and balance of the recommended body. Reads json only."""
import json, sys, math
import numpy as np
from math import gamma
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
R=json.load(open(P+'skeleton.json'))['recommendation']
def se(n): return 4*gamma(1+1/n)**2/gamma(1+2/n)     # area factor of a super-ellipse with half axes 1,1
def body(R,n=2.25,dens=(740,1060,1060)):
    st=R['body_stations']; x=np.array([s['x'] for s in st]); t=np.array([s['top'] for s in st]); b=np.array([s['bottom'] for s in st]); w=np.array([s['half_width'] for s in st])
    o=np.argsort(x); x,t,b,w=x[o],t[o],b[o],w[o]
    X=np.linspace(x[0],x[-1],4000); A=se(n)*np.interp(X,x,w)*np.interp(X,x,(t-b)/2); Z=np.interp(X,x,(t+b)/2)
    out={}
    for name,lo,hi,rho in (('tail',-9,-0.29,dens[2]),('hip part',-0.29,0.28,dens[1]),('chest and belly',0.28,9,dens[0])):
        m=(X>=lo)&(X<hi); V=np.trapezoid(A[m],X[m]); out[name]=(V,rho,np.trapezoid(A[m]*X[m],X[m])/V,np.trapezoid(A[m]*Z[m],X[m])/V)
    return out
def limb(L,n=2.0,cut=None):
    a=np.array(L['from_joint']); c=np.array(L['to_joint']); H=np.linalg.norm(c-a)
    s=np.array([q['at'] for q in L['slices']]); fr=np.array([q['front']+q['rear'] for q in L['slices']]); io=np.array([q['inner']+q['outer'] for q in L['slices']])
    off=np.array([ (q['front']-q['rear'])/2 for q in L['slices']]); offy=np.array([(q['outer']-q['inner'])/2 for q in L['slices']])
    T=np.linspace(s[0],s[-1],2000); A=se(n)*np.interp(T,s,fr)/2*np.interp(T,s,io)/2
    fd=np.array(L['front_direction']); cen=a+T[:,None]*(c-a)+np.interp(T,s,off)[:,None]*fd; cen[:,1]+=np.interp(T,s,offy)
    V=np.trapezoid(A,T)*H; return V,(cen*A[:,None]).sum(0)/A.sum()
if __name__=='__main__':
    for n in (2.0,2.25,2.4):
        o=body(R,n); print('exponent',n,{k:(round(v[0],4),round(v[0]*v[1],1),round(v[2],3),round(v[3],3)) for k,v in o.items()})
    ls=R['limb_slices']
    for k in ('thigh','shank','metatarsus','upper_arm','forearm'):
        for n in (2.0,2.25):
            V,c=limb(ls[k],n); print(k,n,'m3',round(V,4),'kg',round(V*1060,1),'centre',np.round(c,3))
    ns=R['neck_slices']['slices']; c=np.array([q['centre'] for q in ns]); u=np.array([q['top_point'] for q in ns]); b=np.array([q['bottom_point'] for q in ns])
    for n in (2.0,2.25):
        V=0; M=np.zeros(3)
        for i in range(len(ns)-1):
            A1=se(n)*ns[i]['half_width']*(ns[i]['above']+ns[i]['below'])/2; A2=se(n)*ns[i+1]['half_width']*(ns[i+1]['above']+ns[i+1]['below'])/2
            m1=(u[i]+b[i])/2; m2=(u[i+1]+b[i+1])/2; h=np.linalg.norm(m1-m2); v=(A1+A2)/2*h; V+=v; M+=v*(m1+m2)/2
        print('neck',n,round(V,4),'m3',round(V*930,1),'kg','centre',np.round(M/V,3))
    print([ (q['at'],q['centre'],q['above'],q['below'],q['half_width']) for q in ns])
    print(json.dumps(ls['toes'])[:1500])

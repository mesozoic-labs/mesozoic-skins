"""The flesh of the evidence as functions: how far outside is a point (0 when inside)?  World frame of the evidence, m."""
import json, os, numpy as np
S=os.environ['S']
E=json.load(open(S+'/evidence/allosaurus/evidence.json'))['recommendation']
BS=np.array(E['body_stations']['rows'],float); BS=BS[np.argsort(BS[:,0])]
NK=np.array(E['neck']['same_neck_cut_upright']['rows'],float); NK=NK[np.argsort(NK[:,0])]
def superellipse(hw,low,wid,high,n,m=181,ridge=False):
    a=np.linspace(0,2*np.pi,m)
    c,s=np.cos(a),np.sin(a)
    y=hw*np.sign(c)*np.abs(c)**(2/n); u=np.sign(s)*np.abs(s)**(2/n)
    z=np.where(u>0,wid+u*(high-wid),wid+u*(wid-low))
    if ridge: y=y*np.where(u>.55,1-.28*(np.clip((u-.55)/.45,0,1))**1.5,1)
    return np.c_[y,z]
def axial_params(x):
    if x<=1.497:
        r=[np.interp(x,BS[:,0],BS[:,k]) for k in (3,2,4,1)]
    else:
        t=np.vstack([[1.497,1.982,1.461,.19,1.696],NK])
        r=[np.interp(x,t[:,0],t[:,k]) for k in (3,2,4,1)]
    return r   # hw, low, widest, high
def poly_out(p,poly):
    """distance of 2D points outside a closed polygon (0 inside)"""
    a=poly[:-1]; b=poly[1:]; d=b-a
    t=np.clip(((p[:,None]-a)*d).sum(-1)/np.maximum((d**2).sum(-1),1e-18),0,1)
    q=a+t[...,None]*d; dist=np.sqrt(((p[:,None]-q)**2).sum(-1)).min(1)
    x,y=p[:,0,None],p[:,1,None]
    cross=((a[:,1]>y)!=(b[:,1]>y)) & (x < d[:,0]*(y-a[:,1])/np.where(d[:,1]==0,1e-30,d[:,1])+a[:,0])
    inside=cross.sum(1)%2==1
    return np.where(inside,0,dist)
def axial_out(P,n=2.25,ridge=True):
    out=np.zeros(len(P))
    xs=np.round(P[:,0],3)
    for x in np.unique(xs):
        k=xs==x
        hw,lo,wi,hi=axial_params(x)
        out[k]=poly_out(P[k][:,1:],superellipse(hw,lo,wi,hi,n,ridge=ridge and -2.4<x<1.5))
    return out
def area(poly): 
    x,y=poly[:,0],poly[:,1]; return .5*abs(np.sum(x[:-1]*y[1:]-x[1:]*y[:-1]))
if __name__=='__main__':
    xs=np.linspace(-4.929,2.21,4000)
    for lab,n,r in (('2.25+ridge',2.25,True),('2.25',2.25,False),('2.0',2.0,False)):
        A=np.array([area(superellipse(*axial_params(x),n,ridge=r and -2.4<x<1.5)) for x in xs])
        def V(a,b): k=(xs>=a)&(xs<=b); return np.trapezoid(A[k],xs[k])
        print(lab,'tail',round(V(-4.93,-.29),4),'base',round(V(-1.787,-.29),4),'distal',round(V(-4.93,-1.787),4),'trunk',round(V(-.29,1.497),4),'neck to 2.21',round(V(1.497,2.21),4))
def axial_out2(P):
    """outside of the evidence's section and of the plain ellipse between the same lowest, highest and widest point"""
    out=np.zeros(len(P)); xs=np.round(P[:,0],3)
    for x in np.unique(xs):
        k=xs==x; hw,lo,wi,hi=axial_params(x)
        a=poly_out(P[k][:,1:],superellipse(hw,lo,wi,hi,2.25,ridge=-2.4<x<1.5))
        b=poly_out(P[k][:,1:],superellipse(hw,lo,(lo+hi)/2,hi,2.0))
        out[k]=np.minimum(a,b)
    return out

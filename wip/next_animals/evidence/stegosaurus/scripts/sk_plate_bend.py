"""Which way is each plate bent in the mount? Fits w = a + b f + c u + d f^2 + e f u + g u^2 on the mid surface (w to the animal's left)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from sk_common import *
S=load(True); V,vr=S['V'],S['vr']; C,cr=S['C'],S['cr']
T={9:'left convex',10:'left convex',13:'right convex',15:'left convex',16:'left convex',18:'left convex'}
fit=json.load(open(OUT+'plate_fit.json')) if 'json' in globals() else None
for n in (5,6,7,8,9,10,11,12,13,15,16,17,18):
    P=C[cr==PL[n]]; o,f,u,nn=plane(P); nn=nn if nn[1]>0 else -nn; q=P-o; x,y,w=[(q@k)*1e4 for k in (f,u,nn)]
    # mid surface on a 25 mm grid
    k=(x//25).astype(int)*10000+(y//25).astype(int); G=[]
    for kk in np.unique(k):
        s=k==kk
        if s.sum()>=8: G.append((x[s].mean(),y[s].mean(),(w[s].max()+w[s].min())/2,np.ptp(w[s])))
    G=np.array(G); X,Y,W=G[:,0]-G[:,0].mean(),G[:,1]-G[:,1].mean(),G[:,2]; A=np.c_[np.ones(len(X)),X,Y,X*X,X*Y,Y*Y]; c=np.linalg.lstsq(A,W,rcond=None)[0]; L=np.ptp(X)/2; H=np.ptp(Y)/2
    low=G[:,1]<np.quantile(G[:,1],.2); top=G[:,1]>np.quantile(G[:,1],.8)
    print('%2d bend front-back: centre stands %+.0f mm to the left of the ends; up-down %+.0f mm; thickness low %.0f high %.0f | paper: %s'%(n,-c[3]*L*L,-c[5]*H*H,np.median(G[low,3]),np.median(G[top,3]),T.get(n,'-')))

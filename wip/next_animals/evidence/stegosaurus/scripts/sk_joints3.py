import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from sk_joints import *
def arc(L,lat,cond,name):
    """fit circle to outer profile (f,a) of a slab lat[0]<l<lat[1], restricted to hull points satisfying cond"""
    s=(L[:,1]>lat[0])&(L[:,1]<lat[1]); q=L[s][:,(0,2)]
    from scipy.spatial import ConvexHull
    h=q[ConvexHull(q).vertices]; h=np.r_[h,h[:1]]
    d=np.linalg.norm(np.diff(h,axis=0),axis=1); t=np.r_[0,np.cumsum(d)]; n=int(t[-1]/3); u=np.linspace(0,t[-1],n,endpoint=False)
    r=np.stack([np.interp(u,t,h[:,k]) for k in(0,1)],1); r=r[cond(r)]
    c,rad,e=circle(r,tr=0.1); print('  %-26s n%3d centre f %.0f a %.0f radius %.0f err %.1f'%(name,len(r),c[0],c[1],rad,e)); return c,rad
P_,o,f,l,a,L=fr([19]); print('humerus R; l range of the distal end',np.percentile(L[L[:,2]<-150][:,1],[0,100]).round(),'proximal head l range',np.percentile(L[(L[:,2]>150)&(L[:,0]<-40)][:,1],[0,100]).round())
for la in ((-70,-20),(-20,15),(15,80)):
    arc(L,la,lambda r:(r[:,1]<-160),'distal slab l %s all<-160'%(la,))
    arc(L,la,lambda r:(r[:,1]<-175)&(r[:,0]>-20),'distal slab l %s front'%(la,))
for la in ((20,60),(40,90),(60,110)):
    arc(L,la,lambda r:(r[:,1]>150)&(r[:,0]<10),'head slab l %s'%(la,))
s=(L[:,2]>155)&(L[:,0]<-20)&(L[:,1]>20); c,r,e,n=sphere(L[s]); print('  head sphere centre f %.0f l %.0f a %.0f r %.0f err %.1f'%(*c,r,e))
P_,o,f,l,a,L=fr([6]); print('shin R; l range',L[:,1].min(),L[:,1].max())
for la in ((-40,0),(0,40),(40,80)): arc(L,la,lambda r:(r[:,1]<-245),'astragalus slab l %s'%(la,))
P_,o,f,l,a,L=fr([20]); print('shin L; a range',L[:,2].min(),L[:,2].max())
for la in ((-80,-40),(-40,0),(0,40)): arc(L,la,lambda r:(r[:,1]<L[:,2].min()+35),'astragalus slab l %s'%(la,))

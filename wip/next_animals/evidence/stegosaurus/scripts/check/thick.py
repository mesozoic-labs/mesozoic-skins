# plate thickness taken again from the scanned plates (own cells of 12 mm, difference of the two faces along the plate normal)
import numpy as np, json
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
z=np.load(B+'standing_bones_sophie.npz',allow_pickle=True); v=z['v'].astype(float); f=z['f']; b=z['bone']; N=[str(n) for n in z['names']]
R=json.load(open(B+'skeleton.json'))['recommendation']
def surf(P,F,n=40):   # points on the triangles
    a,bb,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; out=[]
    A=np.linalg.norm(np.cross(bb-a,c-a),axis=1)/2; rng=np.random.default_rng(1); k=rng.choice(len(F),60000,p=A/A.sum()); u=rng.random((60000,2)); s=np.sqrt(u[:,:1]); return a[k]*(1-s)+bb[k]*s*(1-u[:,1:])+c[k]*s*u[:,1:]
for p in R['plates']:
    n='plate_%02d'%p['number']
    if n not in N: continue
    F=f[b==N.index(n)]; X=surf(v,F); fu,uu=np.array(p['forward_unit']),np.array(p['up_unit']); nr=np.cross(fu,uu); o=np.array(p['base_middle_bone']); L=(X-o)*1000; x,y,q=L@fu,L@uu,L@nr
    h=y.max(); T=[]
    for lo,hi in ((.03,.15),(.45,.55),(.85,.95)):
        m=(y>lo*h)&(y<hi*h); t=[]
        for cx in np.arange(x[m].min(),x[m].max(),12):
            for cy in np.arange(lo*h,hi*h,12):
                c=m&(x>=cx)&(x<cx+12)&(y>=cy)&(y<cy+12)
                if c.sum()>25: w=q[c]; t.append(np.percentile(w,97)-np.percentile(w,3))
        t=np.array(t) if len(t) else np.array([np.nan]); T.append('%.0f (max %.0f)'%(np.nanmedian(t),np.nanpercentile(t,90)))
    print(p['number'],'height %.0f'%h,'own base, middle, top:',T,'| pack',p['thickness_mm_base_middle_top'])

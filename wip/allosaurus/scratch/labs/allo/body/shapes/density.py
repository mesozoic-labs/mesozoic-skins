"""density.py MODEL.xml : mass / volume of the contact shapes of each body, summed and as a union (grid)."""
import sys, numpy as np, mujoco
from scipy.spatial import ConvexHull, Delaunay
def main(path):
    m=mujoco.MjModel.from_xml_path(path); d=mujoco.MjData(m)
    mujoco.mj_resetDataKeyframe(m,d,0); mujoco.mj_forward(m,d)
    T=mujoco.mjtGeom
    rng=np.random.default_rng(0)
    out={}
    for b in range(1,m.nbody):
        gs=[g for g in range(m.ngeom) if m.geom_bodyid[g]==b and (m.geom_contype[g] or m.geom_conaffinity[g])]
        if not gs: print(f'{m.body(b).name:14s} mass {m.body_mass[b]:7.1f}  no contact shape'); continue
        tests=[]; vols=[]; los=[]; his=[]
        for g in gs:
            R=d.geom_xmat[g].reshape(3,3); c=d.geom_xpos[g]; s=m.geom_size[g]; t=m.geom_type[g]
            if t==T.mjGEOM_ELLIPSOID:
                vols.append(4/3*np.pi*s.prod()); ext=np.sqrt(((R*s)**2).sum(1))
                f=lambda p,R=R,c=c,s=s: (((p-c)@R/s)**2).sum(1)<=1
            elif t==T.mjGEOM_CAPSULE:
                r,h=s[:2]; vols.append(np.pi*r*r*(2*h+4/3*r)); ext=np.abs(R[:,2])*h+r
                def f(p,R=R,c=c,r=r,h=h):
                    q=(p-c)@R; q[:,2]-=np.clip(q[:,2],-h,h); return (q**2).sum(1)<=r*r
            elif t==T.mjGEOM_MESH:
                k=m.geom_dataid[g]; v=m.mesh_vert[m.mesh_vertadr[k]:m.mesh_vertadr[k]+m.mesh_vertnum[k]].astype(float)
                h=ConvexHull(v); vols.append(h.volume); eq=h.equations; w=v@R.T+c; ext=None
                f=lambda p,R=R,c=c,eq=eq: ((p-c)@R@eq[:,:3].T+eq[:,3]<=1e-9).all(1)
                los.append(w.min(0)); his.append(w.max(0)); tests.append(f); continue
            else: raise SystemExit(t)
            tests.append(f); los.append(c-ext); his.append(c+ext)
        lo=np.min(los,0); hi=np.max(his,0); n=400000
        p=lo+(hi-lo)*rng.random((n,3)); inside=np.zeros(n,bool)
        for f in tests: inside|=f(p)
        union=inside.mean()*np.prod(hi-lo); tot=sum(vols); M=m.body_mass[b]
        out[m.body(b).name]=(M,tot,union)
        print(f'{m.body(b).name:14s} mass {M:7.1f}  shapes {len(gs)}  sum {tot:.5f} m3 -> {M/tot:7.0f} kg/m3   union {union:.5f} -> {M/union:7.0f}')
    return out
if __name__=='__main__': main(sys.argv[1])

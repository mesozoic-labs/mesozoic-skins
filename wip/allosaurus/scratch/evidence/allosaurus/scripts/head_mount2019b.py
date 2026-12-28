# step 1: camera of each photograph alone, landmarks fixed at my tables: which bones sit elsewhere in the 2019 mount?
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from head_mount2019 import *
def fit1(side,skip=(),prior=P0,fix_f=None):
    k=1 if side==1 else 2; fk=3 if side==1 else 4
    idx=[i for i,n in enumerate(N) if L[n][k] is not None and n not in skip]; far=[i for i,n in enumerate(N) if L[n][fk] is not None and n not in skip]
    X=np.vstack([prior[idx]*[1,side,1],prior[far]*[1,-side,1]]); U=np.array([L[N[i]][k] for i in idx]+[L[N[i]][fk] for i in far],float)
    def rs(c): 
        r=((cam(c,X)-U)/6.).ravel(); return np.r_[r,(c[6]-(0 if fix_f is None else np.log(fix_f/1500)))/(.2 if fix_f is None else 1e-3)]
    best=None
    for az in (25,40,55,70,85):
        for el in (-10,5,20):
            for d in (.8,1.2,1.8):
                r=least_squares(rs,start(az,el,d,side),x_scale='jac',loss='soft_l1',f_scale=2,max_nfev=300)
                if best is None or r.cost<best.cost: best=r
    c=best.x; R=Ro.from_rotvec(c[:3]).as_matrix(); pos=-R.T@c[3:6]
    e=cam(c,X)-U; mpp=[1000*(R@(x/1000)+c[3:6])[2]/(1500*np.exp(c[6])) for x in X]
    return c,best.cost,pos*1000,[(N[i]+('' if j<len(idx) else ' FAR'),np.round(e[j]).astype(int).tolist(),np.round(e[j]*mpp[j]).astype(int).tolist()) for j,i in enumerate(idx+far)]
if __name__=='__main__':
    for side,name in ((1,'left photo'),(-1,'right photo')):
        c,cost,pos,E=fit1(side); print(name,'cost',round(cost,1),'f',round(1500*np.exp(c[6])),'camera',np.round(pos))
        for n,e,m in E: print('   %-26s tables minus photo: px %s = about mm (right,down) %s'%(n,e,m))

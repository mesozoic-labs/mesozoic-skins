# two-view reconstruction of the 2019 mount (mirror symmetry), better landmarks; prior widths +-py, x and z +-pxz
import numpy as np, json, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
#   name: tables (x,|y|,z), left photo near, right photo near, left far, right far, pixel error
L={
'tooth1_base':((642,8,68),(133,1085),(1178,843),None,None,6),
'tooth5_base':((593,50,72),(261,1053),(1074,822.5),None,None,7),
'premax_rear_low':((566,60,82),(277.5,1043.6),(1040.6,804.4),None,None,4),
'max_front_low':((564,60,84),(282.9,1040),(1035,801.7),None,None,4),
'max_front_top':((566,52,150),(286.4,858.6),(1051.7,696),None,None,6),
'nasal_lower_tip':((565,42,192),(370.4,817.5),(1003.9,667),None,None,4),
'nasal_front_tip':((601,14,210),(232.9,781.8),(1095,638),None,None,6),
'antorbital_front':((430,66,178),(542,792),(902.7,665),None,None,6),
'crest_top':((196,103,333),(946.7,455.6),(642.6,462.1),(791,492.8),(797.9,471.6),7),
'lacrimal_foot':((265,85,115),(868.4,873.7),(715.9,745.9),None,None,8),
'jugal_hump':((255,100,128),(902.6,853.7),(677.9,742.4),None,None,8),
'orbit_floor':((197,112,77),(1023.7,902.6),(646.9,790.7),None,None,9),
'temporal_floor':((93,137,40),(1168,934),(572.8,820.7),None,None,5),
'qj_top':((60,130,160),(1247,751),(531.4,701),None,None,6),
'postorbital_tip':((140,118,110),(1094.7,781.6),(621,737.9),None,None,6),
'postorbital_rear_top':((85,125,318),(1163.3,526),(519,545),None,None,12),
'parietal_top':((68,20,342),(1088,483.3),(582,498),None,None,10)}
N=list(L); P0=np.array([L[n][0] for n in N],float)
def cam(c,P):
    R=Ro.from_rotvec(c[:3]).as_matrix(); q=(P/1000)@R.T+c[3:6]; f=1500*np.exp(c[6]); return np.c_[750+f*q[:,0]/q[:,2],1000+f*q[:,1]/q[:,2]]
def start(az,el,d,side,f=0):
    t=np.array([.33,0,.17]); a=np.radians(az); e=np.radians(el); pos=t+d*np.array([np.cos(a)*np.cos(e),side*np.sin(a)*np.cos(e),np.sin(e)])
    z=(t-pos)/np.linalg.norm(t-pos); up=np.array([0,0,1.]); x=np.cross(z,up); x/=np.linalg.norm(x); y=np.cross(z,x); R=np.array([x,y,z]); return np.r_[Ro.from_matrix(R).as_rotvec(),-R@pos,f]
def res(v,sx,sy,sz,sf,parts=False):
    c1,c2=v[:7],v[7:14]; P=v[14:].reshape(-1,3)*10; M=P*[1,-1,1]; r=[]
    Q=(cam(c1,P),cam(c2,M),cam(c1,M),cam(c2,P))
    for i,n in enumerate(N):
        for k in (1,2,3,4):
            if L[n][k] is not None: r+=list((Q[k-1][i]-np.array(L[n][k]))/L[n][5])
    if parts: return np.array(r)
    r+=list(((P-P0)/[sx,sy,sz]).ravel()); r+=[c1[6]/sf,c2[6]/sf,(c1[6]-c2[6])/.02]
    return np.array(r)
def run(sx=30,sy=15,sz=30,sf=.05,verbose=True):
    best=None
    for a1 in (45,65):
        for a2 in (45,65):
            for d in (1.0,1.5):
                v=np.r_[start(a1,8,d,1),start(a2,8,d,-1),P0.ravel()/10]
                r=least_squares(res,v,args=(sx,sy,sz,sf),loss='soft_l1',f_scale=2,x_scale='jac',max_nfev=200)
                if best is None or r.cost<best.cost: best=r
    v=best.x; P=v[14:].reshape(-1,3)*10; C=np.linalg.pinv(best.jac.T@best.jac); sd=np.sqrt(np.diag(C))[14:].reshape(-1,3)*10
    if verbose:
        print('prior',sx,sy,sz,'cost',round(best.cost,1),'f',[round(1500*np.exp(v[i])) for i in (6,13)])
        for c in (v[:7],v[7:14]):
            R=Ro.from_rotvec(c[:3]).as_matrix(); pos=-R.T@c[3:6]; print('camera at',np.round(pos*1000))
        rr=res(v,sx,sy,sz,sf,True); k=0
        for i,n in enumerate(N):
            e=[]
            for j in (1,2,3,4):
                if L[n][j] is not None: e.append((rr[k:k+2]*L[n][5]).round().astype(int).tolist()); k+=2
            print('%-22s mount %5.0f %5.0f %5.0f (+-%2.0f %2.0f %2.0f) tables %4.0f %4.0f %4.0f  diff %4.0f %4.0f %4.0f  px %s'%(n,*P[i],*sd[i],*P0[i],*(P[i]-P0[i]),e))
    return v,P,best.cost
if __name__=='__main__':
    for a in ((30,15,30),(20,10,20)): v,P,c=run(*a)
    np.save(B+'work_head/mount2019c.npy',v)

# 3D places of skull landmarks of USNM 4734 as mounted in 2019 (Smithsonian "Deep Time"), from two photographs (left side 16571088, right side 16571087), assuming the skull is mirror symmetric.
# unknown: 2 pinhole cameras, focal lengths, x y z of every landmark. Weak prior = my tables, to fix origin, scale and turning.
import numpy as np, json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
# name: prior (x,|y|,z), pixel in left photo (left member), pixel in right photo (right member), far member left photo, far member right photo
L={
'premaxilla_front_low':((650,3,70),(79,1058),(1193,840),None,None),
'suture_low':((565,61,80),(280,1044),(1040,804),None,None),
'suture_top':((570,48,150),(284,871),(1054,707),None,None),
'nasal_lower_process_tip':((565,42,192),(371,824),(1006,667),None,None),
'nasal_front_tip':((601,14,210),(234,780),(1100,638),None,None),
'antorbital_front':((430,66,178),(542,792),(903,665),None,None),
'maxilla_rear_tip':((250,88,90),(847,946),(731,797),None,None),
'nasal_hump':((480,30,287),(530,577),(993,534),None,None),
'crest_top':((196,103,333),(950,454),(640,463),(794,491),(804,472)),
'lacrimal_foot':((265,85,115),(866,871),(717,747),None,None),
'orbit_floor':((197,112,77),(1037,902),(640,783),None,None),
'temporal_floor':((93,137,40),(1165,931),(576,818),None,None),
'qj_top':((60,130,160),(1244,752),(531,706),None,None),
'quadrate_condyle_low':((0,140,-5),(1309,945),(488,838),None,None),
'postorbital_tip':((140,115,110),(1091,781),(620,738),None,None),
'postorbital_rear_top':((85,125,318),(1162,531),(510,552),None,None),
'parietal_top':((68,20,342),(1075,484),(590,497),None,None),
'paroccipital_tip':((-35,116,145),(1287,765),(467,688),None,None)}
N=list(L); P0=np.array([L[n][0] for n in N],float)
def cam(c,P):   # c: rotvec(3), t(3) in metres, log f
    R=Ro.from_rotvec(c[:3]).as_matrix(); q=(P/1000)@R.T+c[3:6]; f=1500*np.exp(c[6]); return np.c_[750+f*q[:,0]/q[:,2],1000+f*q[:,1]/q[:,2]]
def start(az,el,d,side):
    # camera looks at (330,0,170); az = angle from straight ahead toward the side (deg)
    t=np.array([.33,0,.17]); a=np.radians(az); e=np.radians(el); pos=t+d*np.array([np.cos(a)*np.cos(e),side*np.sin(a)*np.cos(e),np.sin(e)])
    z=(t-pos)/np.linalg.norm(t-pos); up=np.array([0,0,1.]); x=np.cross(z,up); x/=np.linalg.norm(x); y=np.cross(z,x); R=np.array([x,y,z]); return np.r_[Ro.from_matrix(R).as_rotvec(),-R@pos,0]
def res(v,sp,full=False,use=None):
    c1,c2=v[:7],v[7:14]; P=v[14:].reshape(-1,3)*10; M=P*[1,-1,1]; r=[]
    A,Bb,C,D=cam(c1,P),cam(c2,M),cam(c1,M),cam(c2,P)
    for i,n in enumerate(N):
        for k,q in ((1,A),(2,Bb),(3,C),(4,D)):
            if L[n][k] is not None: r+=list((q[i]-np.array(L[n][k]))/6.)
    r+=list(((P-P0)/sp).ravel()); r+=[c1[6]/.15,c2[6]/.15]
    return np.array(r)
if __name__=='__main__':
    best=None
    for a1 in (40,60,75):
        for a2 in (40,60,75):
            for d in (1.0,1.6):
                v=np.r_[start(a1,10,d,1),start(a2,5,d,-1),P0.ravel()/10]
                r=least_squares(res,v,args=(40,),loss='soft_l1',x_scale='jac',max_nfev=200)
                if best is None or r.cost<best.cost: best=r
    v=best.x; P=v[14:].reshape(-1,3)*10; print('cost',round(best.cost,1),'f',[round(1500*np.exp(v[i])) for i in (6,13)])
    for c in (v[:7],v[7:14]):
        R=Ro.from_rotvec(c[:3]).as_matrix(); pos=-R.T@c[3:6]; print('camera at',np.round(pos*1000),'distance to middle',round(float(np.linalg.norm(pos-[.33,0,.17])),2),'m')
    rr=res(v,40); k=0
    for i,n in enumerate(N):
        e=[]
        for j in (1,2,3,4):
            if L[n][j] is not None: e.append(tuple(np.round(rr[k:k+2]*6).astype(int))); k+=2
        print('%-24s mount %5.0f %5.0f %5.0f | tables %4.0f %4.0f %4.0f | diff %4.0f %4.0f %4.0f | px err %s'%(n,*P[i],*P0[i],*(P[i]-P0[i]),[(int(a),int(b)) for a,b in e]))
    np.save(B+'work_head/mount2019.npy',v)

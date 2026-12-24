"""Measure the main project's Keuppia model with MuJoCo (read only)."""
import mujoco, numpy as np, json, sys
P='/home/user/mesozoic-labs/proportions/examples/keuppia_levante/model.xml'
m=mujoco.MjModel.from_xml_path(P); d=mujoco.MjData(m); mujoco.mj_forward(m,d)
N=lambda t,i: mujoco.mj_id2name(m,t,i)
O=mujoco.mjtObj
def skins():
    out={}
    for s in range(m.nskin):
        n=N(O.mjOBJ_SKIN,s); a=m.skin_vertadr[s]; k=m.skin_vertnum[s]
        fa=m.skin_faceadr[s]; fn=m.skin_facenum[s]
        out[n]=(m.skin_vert[a:a+k]*1000.0, m.skin_face[fa:fa+fn], m.skin_boneadr[s], m.skin_bonenum[s])
    return out
def vol(v,f):
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]
    return float(np.einsum('ij,ij->i',a,np.cross(b,c)).sum()/6)
if __name__=='__main__':
    S=skins()
    for n,(v,f,ba,bn) in S.items():
        print(n,len(v),len(f),'min',v.min(0).round(1),'max',v.max(0).round(1),'vol cm3',round(vol(v,f)/1000,2),'bones',[N(O.mjOBJ_BODY,m.skin_bonebodyid[i]) for i in range(ba,ba+min(bn,2))])

def section(v,x0,dx=0.8):
    k=np.abs(v[:,0]-x0)<dx; q=v[k]
    return q[:,1].min(),q[:,1].max(),q[:,2].min(),q[:,2].max()

def measure():
    S=skins(); R={}
    crown=d.xpos[mujoco.mj_name2id(m,O.mjOBJ_BODY,'arm_crown')]*1000
    R['crown_z']=float(crown[2])
    mv,mf,_,_=S['mantle_head_and_crown_mantle']
    R['rear_x']=float(mv[:,0].min()); R['front_x']=float(mv[:,0].max())
    xs=np.arange(-113,10,1.0); prof=[]
    for x in xs:
        a=section(mv,x); prof.append((x,(a[1]-a[0])/2,a[2]-crown[2],a[3]-crown[2]))
    prof=np.array(prof); R['profile']=prof.round(2).tolist()
    w=2*prof[:,1]; h=prof[:,3]-prof[:,2]
    i=int(np.argmax(w)); j=int(np.argmax(h))
    R['width_max']=[float(w[i]),float(prof[i,0])]; R['height_max']=[float(h[j]),float(prof[j,0])]
    a,b=w[i]/2,h[i]/2; R['girth_max']=float(np.pi*(3*(a+b)-np.sqrt((3*a+b)*(a+3*b))))
    R['axis_z_above_crown_at_widest']=float((prof[i,2]+prof[i,3])/2)
    R['body_volume_cm3']=vol(mv,mf)/1000
    ir=S['irises_iris'][0]; pu=S['horizontal_pupils_eye'][0]; fo=S['orbital_folds_mantle'][0]
    L=ir[ir[:,1]>0]; Rr=ir[ir[:,1]<0]
    cL,cR=L.mean(0),Rr.mean(0); R['iris_centres']=[cL.round(2).tolist(),cR.round(2).tolist()]
    R['eye_x']=float((cL[0]+cR[0])/2); R['iris_distance']=float(np.linalg.norm(cL-cR)); R['eye_z_above_crown']=float((cL[2]+cR[2])/2-crown[2])
    R['iris_width_x']=float(np.ptp(L[:,0])); R['iris_height']=float(np.hypot(np.ptp(L[:,1]),np.ptp(L[:,2])))
    pL=pu[pu[:,1]>0]; R['pupil_width']=float(np.ptp(pL[:,0])); 
    n=np.array([0,0.855,0.519]); u=np.array([-1,0,0]); vv=np.cross(n,u); R['pupil_height']=float(np.ptp(pL@vv)); R['iris_height']=float(np.ptp(L@vv))
    fL=fo[fo[:,1]>0]; R['fold_width']=float(np.ptp(fL[:,0])); R['fold_height']=float(np.ptp(fL@vv)); R['width_over_eyes']=float(np.ptp(fo[:,1]))
    a=section(mv,-24); R['neck_width']=float(a[1]-a[0]); a=section(mv,-16); R['head_width']=float(a[1]-a[0]); R['head_height']=float(a[3]-a[2])
    fu=S['funnel_mantle'][0]; q=fu.reshape(-1,24,3).mean(1)-crown; R['funnel_centres']=q.round(1).tolist()
    R['funnel_length']=float(np.linalg.norm(q[5]-q[0])); R['funnel_mean_y']=float(q[:6,1].mean())
    R['funnel_widths']=[float(np.linalg.norm(r.max(0)-r.min(0))) for r in fu.reshape(-1,24,3)[:6]]
    arms=[]
    for k in range(8):
        b=[mujoco.mj_name2id(m,O.mjOBJ_BODY,f'arm{k}_{i}') for i in range(10)]
        p=d.xpos[b]*1000; t=d.site_xpos[mujoco.mj_name2id(m,O.mjOBJ_SITE,f'arm{k}_tip')]*1000
        P=np.vstack([p,t]); seg=np.linalg.norm(np.diff(P,axis=0),axis=1)
        root=P[0]-crown; ang=np.degrees(np.arctan2(*(P[1]-P[0])[[1,0]]))
        arms.append(dict(arm=k,root=root.round(2).tolist(),angle=float(ang),length=float(seg.sum()),segments=seg.round(2).tolist(),tip=(P[-1]-crown).round(1).tolist(),reach=float(np.linalg.norm(P[-1]-P[0])),zspread=float(np.ptp(P[:,2]))))
    R['arms']=arms
    av,af,_,_=S['arm0_mantle']; av=av-np.array([0,0,crown[2]])
    st=av.reshape(-1,18,3); aw=[(float(s[:,0].mean()),float(np.ptp(s[:,1])),float(np.ptp(s[:,2]))) for s in st]
    R['arm_profile']=[[round(q,2) for q in r] for r in aw]
    R['arm_volume_cm3']=vol(av,af)/1000
    # volume beyond the root only
    x=np.array([r[0] for r in aw]); A=np.array([np.pi/4*r[1]*r[2] for r in aw]); k=x>=0
    R['arm_volume_from_root_cm3']=float(np.trapezoid(A[k],x[k])/1000)
    su=S['arm0_suckers_cup'][0]-crown; c=su.reshape(-1,60,3)
    cen=c.mean(1); dia=np.array([np.ptp(q[10:20][:,0]) for q in c])
    left=cen[:,1]>0; pos=cen[left][:,0]; D=dia[left]; pos2=cen[~left][:,0]
    R['suckers_per_row']=int(left.sum()); R['sucker_positions']=pos.round(2).tolist(); R['sucker_diameters']=D.round(2).tolist()
    R['sucker_row_shift']=float(np.abs(pos-pos2).max()); R['sucker_rows_apart']=(cen[left][:,1]-cen[~left][:,1]).round(2).tolist()
    R['arm_mass_g']=float(sum(m.body_mass[mujoco.mj_name2id(m,O.mjOBJ_BODY,f'arm0_{i}')] for i in range(10))*1000); R['mass_total_g']=float(m.body_mass.sum()*1000)
    R['joint_range_deg']=float(np.degrees(m.jnt_range[0][1]))
    return R
if __name__=='__main__':
    R=measure(); json.dump(R,open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_check/model.json','w'),indent=1)
    for k,v in R.items():
        if k in ('profile','sucker_positions','sucker_diameters','sucker_rows_apart','arm_profile'): 
            print(k,v[::max(1,len(v)//12)])
        elif k=='arms':
            for a in v: print(a)
        else: print(k,v)

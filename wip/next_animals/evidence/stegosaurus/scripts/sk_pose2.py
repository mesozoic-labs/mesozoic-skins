"""Adds skull, girdles and limbs to the pose and saves posed.npz (metres). Right limb bones are the originals; the left side is their mirror image."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from sk_pose import *; import sk_joints as SJ; from sk_straight import locate,PX,PY,s as SS,hd,P0,FH; mm=1e4
    from sk_joints import fr as FR
kf=locate(np.array([1150,171.])); hf=hd[kf]; hipk=locate(P0[:2]*mm)
def mv(P,k,h):
    P=np.atleast_2d(P); a=np.radians(-h); c,s_=np.cos(a),np.sin(a); d=P[:,:2]-np.array([PX[k],PY[k]]); return np.c_[(SS[hipk]-SS[k])+c*d[:,0]-s_*d[:,1],s_*d[:,0]+c*d[:,1],P[:,2]]
def gl(rs,x,y,z): P_,o,f_,l_,a_,L=FR(rs); return mv(o+f_*x+l_*y+a_*z,kf,hf)[0]
wristL=gl([66,80],-5,0,-205); 
GND=np.array([0,0,HZ]); up=np.array([0,0,1.])
# ---- target joints of the right side (mm, ground = 0)
sh0=tr(J['shoulder_R'][None],0)[0]+GND
A=dict(hip=[0,-HY,HZ],ankle=[-45,-285,205],shoulder=[sh0[0],-280,sh0[2]],wrist=[sh0[0]-150,-270,175]); A={k:np.array(v,float) for k,v in A.items()}
def ik(a,b,L1,L2,fwd,yk):
    v=b-a; d=np.linalg.norm(v); c=(L1**2-L2**2+d*d)/(2*d); h=np.sqrt(max(L1**2-c*c,0)); u=v/d; n=np.array([1.,0,0])*fwd; n-=u*(n@u); n/=np.linalg.norm(n); k=a+u*c+n*h; k[1]+=yk; return k,d,np.degrees(np.arccos(np.clip(((L1**2+L2**2-d*d)/(2*L1*L2)),-1,1)))
A['knee'],dh,ka=ik(A['hip'],A['ankle'],766,520,+1,-25); A['elbow'],df,ea=ik(A['shoulder'],A['wrist'],355,383,-1,-25)
def frame(a,b):
    d=(b-a)/np.linalg.norm(b-a); f=np.array([1.,0,0]); f-=d*(f@d); f/=np.linalg.norm(f); return np.stack([f,np.cross(d,f),d],1)
def seg(rs,a,b,A_,B_,sc=None,mirror=False):
    P=V[np.isin(vr,rs)].copy(); a=a.copy(); b=b.copy()
    if mirror: P[:,1]*=-1; a[1]*=-1; b[1]*=-1
    s=np.linalg.norm(B_-A_)/np.linalg.norm(b-a) if sc is None else sc
    return (P-a)@frame(a,b)*s@frame(A_,B_).T+A_, s
D={}   # name -> (vertices, faces, source ranks)
def add(nm,P,rs):
    m=np.isin(vr,rs); idx=np.full(len(V),-1); idx[np.where(m)[0]]=np.arange(m.sum()); k=np.isin(fr,rs); D[nm]=(P,idx[F[k]],fr[k])
f1,s1=seg([5],J['hip_R'],J['knee_R'],A['hip'],A['knee']); add('femur_R',f1,[5])
dk=(A['ankle']-A['knee'])/np.linalg.norm(A['ankle']-A['knee']); f2,s2=seg([6],J['tibtop_R'],J['ankle_R'],A['knee']+dk*53,A['ankle']); add('shin_R',f2,[6])
def drop(rs,piv,tgt,low,mirror=False,rngdeg=range(-40,41,2)):
    P=V[np.isin(vr,rs)].copy(); p=piv.copy()
    if mirror: P[:,1]*=-1; p[1]*=-1
    best=min(rngdeg,key=lambda a:abs(((P-p)@rot(a).T)[:,2].min()+tgt[2]-low)+.02*abs(a)); Q=(P-p)@rot(best).T+tgt; return Q,best
f3,a3=drop(limbR['foot'],J['ankle_R'],A['ankle'],15.); add('foot_R',f3,limbR['foot'])
f4,s4=seg([19],J['shoulder_R'],J['elbow_R'],A['shoulder'],A['elbow']); add('humerus_R',f4,[19])
f5,s5=seg([43,59],J['elbow_fore_R'],J['wrist_R'],A['elbow'],A['wrist']); add('forearm_R',f5,[43,59])
HL=[91,99,100,102,108,109,110,114,115,122,124,162,186]; f6,a6=drop(HL,wristL,A['wrist'],15.,mirror=True); add('hand_R',f6,HL)
# girdle: left scapula+coracoid (original, joined), turned with the trunk, moved so that the shoulder socket meets the joint; mirrored for the right
g=V[vr==23]; shL=J['shoulder_R']*[1,-1,1]; gl_raw=gl([21],-25,-75,181); q=tr(g)+GND; soc=tr(gl_raw[None])[0]+GND
shift=np.array([0,280-abs(soc[1]),0.]); print('left shoulder joint as mounted (posed)',soc.round(),'right',sh0.round(),'shift',shift.round())
q=q+shift+np.array([A['shoulder'][0]-soc[0],0,A['shoulder'][2]-soc[2]])*1.0; add('scapula_L',q,[23])
for nm in list(D):
    P,f,r=D[nm]; o=nm[:-1]+('L' if nm.endswith('R') else 'R'); D[o]=(P*[1,-1,1],f[:,::-1],r)
# skull
sf=np.load(OUT+'skull_frames.npz'); SPIT=-20.; SSC=375/364.; occ=np.array([-128.,3,8]); Qj=np.array([-90.,0,-80.]); Gj=np.array([-125.,0,42.]); aj=np.radians(31.); Rj=np.array([[np.cos(aj),0,-np.sin(aj)],[0,1,0],[np.sin(aj),0,np.cos(aj)]])
def sk(r): p,x,y,u=[sf['%d_%s'%(r,k)] for k in 'pxyz']; q=V[vr==r]-p; return np.c_[q@x,q@y,q@u]
hj=headA+GND+np.array([6,0,0]); place=lambda Q:(Q-occ)*SSC@rot(SPIT).T+hj
add('skull',place(sk(11)),[11]); add('jaw',place((sk(28)-Gj)@Rj.T+Qj),[28])
# axial
ax=np.isfinite(Vn[:,0]); VV=[Vn[ax]+GND]; idx=np.full(len(V),-1); idx[ax]=np.arange(ax.sum()); k=ax[F].all(1); FF=[idx[F[k]]]; RR=[fr[k]]; NM=['axial']*k.sum(); off=ax.sum()
for nm,(P,f,r) in D.items(): VV.append(P); FF.append(f+off); RR.append(r); NM+= [nm]*len(f); off+=len(P)
VV=np.concatenate(VV)/1000; FF=np.concatenate(FF); RR=np.concatenate(RR); NM=np.array(NM)
np.savez(OUT+'posed.npz',V=VV,F=FF,fr=RR,part=NM)
jt={k:(v/1000).round(3).tolist() for k,v in A.items()}; jt['head_joint']=(hj/1000).round(3).tolist(); jt['jaw_joint']=(place(Qj[None])[0]/1000).round(3).tolist(); jt['beak_tip']=(place(np.array([[213.,0,-22]]))[0]/1000).round(3).tolist()
if __name__=='__main__':
    print(jt); print('scales femur %.3f shin %.3f humerus %.3f forearm %.3f; foot turn %d hand turn %d; knee angle %.0f elbow angle %.0f; hip-ankle %.0f shoulder-wrist %.0f'%(s1,s2,s4,s5,a3,a6,ka,ea,dh,df))
    json.dump(jt,open(OUT+'posed_joints.json','w'),indent=1)
    import sk_render; from sk_render import render,grid
    pal={'axial':(222,205,170),'scapula_L':(170,200,150),'scapula_R':(170,200,150),'humerus_R':(200,150,120),'humerus_L':(200,150,120),'femur_R':(200,150,120),'femur_L':(200,150,120),'skull':(225,190,140),'jaw':(170,195,225)}
    col=np.array([pal.get(n,(190,185,210)) for n in NM]); pr=np.isin(RR,list(plates|spikes)); col[pr]=(160,190,205); col[RR==0]=(230,170,150)
    def pic(right,up_,res,box,name,m=None): 
        m=np.ones(len(FF),bool) if m is None else m; im,inf=render(VV,FF[m],right,up_,res,box=box,colors=col[m]); G=grid(im,inf,.1 if res>500 else .25,1000,fs=11); G.save(OUT+name); print(name,G.size)
    pic((1,0,0),(0,0,1),380,(-2.95,3.0,-.05,2.6),'posed_side.png',~np.char.endswith(NM,'_L')); pic((1,0,0),(0,1,0),380,(-2.95,3.0,-.75,.75),'posed_top.png'); pic((0,1,0),(0,0,1),520,(-.8,.8,-.05,2.6),'posed_front.png')

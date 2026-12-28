"""The main project's present model (orange, its compiled skins in the home pose, read only) against evidence.json (blue)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'); sys.dont_write_bytecode=True
from draw_lib import *
import mujoco
NEW=len(sys.argv)>1 and sys.argv[1]=='new'
XML=F+'work_check/model_try/new/allosaurus_fragilis_anatomical.xml' if NEW else '/home/user/mesozoic-labs/proportions/environments/allosaurus_fragilis/anatomical/assets/allosaurus_fragilis_anatomical.xml'
m=mujoco.MjModel.from_xml_path(XML); d=mujoco.MjData(m); mujoco.mj_resetDataKeyframe(m,d,0); mujoco.mj_forward(m,d)
tris=[]
for s in range(m.nskin):
    va,vn=m.skin_vertadr[s],m.skin_vertnum[s]; V=m.skin_vert[va:va+vn]; W=np.zeros((vn,3)); tot=np.zeros(vn)
    for b in range(m.skin_boneadr[s],m.skin_boneadr[s]+m.skin_bonenum[s]):
        R0=np.zeros(9); mujoco.mju_quat2Mat(R0,m.skin_bonebindquat[b].astype(float)); R0=R0.reshape(3,3); body=m.skin_bonebodyid[b]; Rb=d.xmat[body].reshape(3,3); a,n=m.skin_bonevertadr[b],m.skin_bonevertnum[b]; ids=m.skin_bonevertid[a:a+n]; w=m.skin_bonevertweight[a:a+n]
        W[ids]+=w[:,None]*(d.xpos[body]+((V[ids]-m.skin_bonebindpos[b])@R0)@Rb.T); tot[ids]+=w
    W/=np.maximum(tot,1e-9)[:,None]; fa,fn=m.skin_faceadr[s],m.skin_facenum[s]; tris.append(W[m.skin_face[fa:fa+fn]])
T=np.concatenate(tris); print('triangles',len(T),'x',T[...,0].min().round(3),T[...,0].max().round(3),'z',T[...,2].min().round(3),T[...,2].max().round(3))
jt={mujoco.mj_id2name(m,mujoco.mjtObj.mjOBJ_JOINT,i):d.xanchor[i].copy() for i in range(m.njnt)}
print({k:v.round(3).tolist() for k,v in jt.items()})
from PIL import ImageFilter,ImageChops
def shadow(v,ax,c,alpha,w=1.6):
    lay=Image.new('L',v.b.im.size,0); dr=ImageDraw.Draw(lay)
    for t in T: dr.polygon(v.p(t[:,ax]),fill=255,outline=255)
    v.b.im.paste(Image.new('RGB',v.b.im.size,c),(0,0),lay.point(lambda q:int(q*alpha))); r=2*round(w*v.b.ss/2)+1; v.b.im.paste(Image.new('RGB',v.b.im.size,c),(0,0),ImageChops.subtract(lay,lay.filter(ImageFilter.MinFilter(max(3,r)))))
b=Board(2400,2160,2); K=285.; blue=(0,85,200); orange=(225,110,0); br=(120,72,20)
v=b.view(5.05*K,3.02*K,K); shadow(v,[0,2],orange,.22); v.union(side_polys(),blue,.20,blue,1.8)
chain=lambda s:[('hip','knee'),('knee','ankle'),('ankle','toe_III_base'),('shoulder','elbow'),('elbow','wrist')]
for a,e in chain(1): v.line([J[a+'_L'][[0,2]],J[e+'_L'][[0,2]]],blue,4); v.dots([J[a+'_L'][[0,2]],J[e+'_L'][[0,2]]],blue,6)
mj=[jt[k] for k in('left_hip_pitch','left_knee','left_ankle','left_toe') if k in jt] or [p for k,p in jt.items() if k.startswith(('l_','left'))]
if mj: v.line([p[[0,2]] for p in mj],orange,4); v.dots([p[[0,2]] for p in mj],orange,6)
s=tab(R['spine_centres']); v.line([[q['x'],q['z']] for q in s],blue,1.4); v.dots([[p[0],p[2]] for k,p in jt.items() if not k.startswith(('l_','r_','left','right')) and 'root' not in k],(160,60,0),7); v.dots([[r['pivot'][0],r['pivot'][2]] for r in R['small_rig']['rows'][1:-1]],blue,3.6)
c=R['masses']['centre_of_mass']['place_m']; cm=d.subtree_com[1]; v.dots([[c[0],c[2]]],(0,130,0),7); v.dots([cm[[0,2]]],(200,0,0),7); print('model centre of mass',cm.round(3))
v.line([[-5.03,0],[3.3,0]],(60,60,60),1.2); v.scale(-4.6,.15,5,.2,lab='1 m')
b.text(14,8,('Trial: the project\'s own two builder files with the proposed numbers' if NEW else 'Main project\'s model')+' (orange, its skin in the home pose; red dot: its centre of mass) against this pack (blue; green dot: centre of mass). Same scale, hip joints at x 0, same ground',17)
b.text(14,32,'Large dots: joints of the legs, tail, neck and head',17)
y=3.02*K+30+1.0*K*.62+20; t=b.view(5.05*K,y,K); shadow(t,[0,1],orange,.22)
xx,w=curve(X,BT['half_width']); P=[np.vstack([np.c_[xx,w],np.c_[xx,-w][::-1]]),np.vstack([np.c_[np.append(NC[:,0],X[-1]),np.append(NW,BT['half_width'][-1])],np.c_[np.append(NC[:,0],X[-1]),-np.append(NW,BT['half_width'][-1])][::-1]])]
hw=np.nanmax(np.fmax(HU,HL),axis=1); hx_=world(np.c_[gx,0*gx,0*gx+150])[:,0]; P.append(np.vstack([np.c_[hx_,hw/1000],np.c_[hx_,-hw/1000][::-1]]))
for sg in(1,-1):
    for k in('thigh','shank','metatarsus','upper_arm','forearm'):
        f_=np.array(R['limb_slices'][k]['front_direction'])
        for q in tab(R['limb_slices'][k],LC): a=np.linspace(0,2*math.pi,40,endpoint=False); P.append(np.c_[q['x']+np.where(np.cos(a)>=0,q['front'],q['rear'])*np.cos(a)*f_[0],sg*(q['y']+np.where(np.sin(a)>=0,q['outer'],q['inner'])*np.sin(a))])
    for g in('II','III','IV','I'):
        q=TF['toes'][g]; c_=[np.array(z['centre'])[:2]*[1,sg] for z in q]; P+=[capsule(c_[i],c_[i+1],q[i]['half_width'],q[i+1]['half_width']) for i in range(len(q)-2)]+[capsule(c_[-2],np.array(CT[g])[:2]*[1,sg],.7*q[-2]['half_width'],.004)]
t.union(P,blue,.20,blue,1.8); b.text(14,y-.62*K,'From above',17)
f=b.view(1250,2140,290.); shadow(f,[1,2],orange,.22)
P=[sec_outline(*at(x)) for x in X if x>=-.6]+[sec_outline(NU[i][1],ND[i][1],NW[i],ND[i][1]+.45*(NU[i][1]-ND[i][1])) for i in range(len(NK))]; hf=np.array(O['front_recommended_whole_head_skin']['points'],float); hz_=world(np.c_[0*hf[:,0]+200,hf[:,0],hf[:,1]]); P.append(np.vstack([hz_[:,1:],(hz_[:,1:]*[-1,1])[::-1]]))
for sg in(1,-1):
    P+=[seg_front(k)*[sg,1] for k in('thigh','shank','metatarsus','upper_arm','forearm')]
    for g in('II','III','IV'):
        for z in TF['toes'][g][:-1]: cy,cz=z['centre'][1:]; P.append(np.array([[cy-z['half_width'],0],[cy-.8*z['half_width'],cz+.6*z['above']],[cy,cz+z['above']],[cy+.8*z['half_width'],cz+.6*z['above']],[cy+z['half_width'],0]])*[sg,1])
f.union(P,blue,.20,blue,1.8)
for sg in(1,-1): f.line([J[k+'_L'][1:]*[sg,1] for k in('hip','knee','ankle','toe_III_base')],blue,4)
if mj:
    for sg in(1,-1): f.line([p[1:]*[sg,1] for p in mj],orange,4)
f.line([[-1.0,0],[1.0,0]],(60,60,60),1.2); b.text(560,1300,'From the front (same scale)',17)
b.save(F+'figures/'+('checked_proposed_training_model.png' if NEW else 'checked_model_against_evidence.png'))

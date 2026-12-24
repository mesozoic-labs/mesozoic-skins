"""Side, top and front view: main project model (grey) against the recommended animal (coloured lines)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import json,numpy as np,mujoco
from PIL import Image,ImageDraw,ImageFont
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; d=json.load(open(E+'skeleton.json')); R=d['recommendation']; O=d['outlines']
m=mujoco.MjModel.from_xml_path('/home/user/mesozoic-labs/proportions/examples/stegosaurus_stenops/model.xml'); D=mujoco.MjData(m); mujoco.mj_forward(m,D); T=[]
for g in range(m.ngeom):
    if m.geom_type[g]!=mujoco.mjtGeom.mjGEOM_MESH: continue
    k=m.geom_dataid[g]; a,n=m.mesh_vertadr[k],m.mesh_vertnum[k]; fa,fn=m.mesh_faceadr[k],m.mesh_facenum[k]
    v=m.mesh_vert[a:a+n]@D.geom_xmat[g].reshape(3,3).T+D.geom_xpos[g]+[.62,0,0]; T.append(v[m.mesh_face[fa:fa+fn]])
from sk_modelskin import skins
for v,f in skins(m,D): T.append(v[f])
T=np.concatenate(T); print(len(T),'triangles',T.reshape(-1,3).min(0).round(2),T.reshape(-1,3).max(0).round(2))
s=330; Wd,Ht=2160,1000; I=Image.new('RGB',(Wd,Ht+680),'white'); dr=ImageDraw.Draw(I); F=ImageFont.load_default(26)
fs=lambda x,z:(1085+x*s,950-z*s); ft=lambda x,y:(1085+x*s,Ht+330-y*s); ff=lambda y,z:(0,0)
for i in range(-13,13): dr.line([fs(i*.25,0),fs(i*.25,2.8)],fill=(236,236,236)); dr.line([ft(i*.25,-.9),ft(i*.25,.9)],fill=(236,236,236))
for j in range(0,12): dr.line([fs(-3.2,j*.25),fs(3.2,j*.25)],fill=(236,236,236)); 
for j in range(-3,4): dr.line([ft(-3.2,j*.25),ft(3.2,j*.25)],fill=(236,236,236))
for t in T: dr.polygon([fs(p[0],p[2]) for p in t],fill=(196,196,196)); dr.polygon([ft(p[0],p[1]) for p in t],fill=(196,196,196))
L=lambda q,f,c,w=4: dr.line([f(*p) for p in q]+[f(*q[0])],fill=c,width=w,joint='curve')
red,grn,blu=(200,30,30),(20,130,60),(30,70,200)
for k in ('skin_side_outline',): L(np.array(O[k]['points'])/1000,fs,red)
for k in ('skin_hind_limb_side_L','skin_fore_limb_side_L'): L(np.array(O[k]['points'])/1000,fs,grn)
for q in R['plates']:
    o=np.array(O[q['outline']]['points'],float); W=np.array(q['base_middle_bone'])+o[:,:1]/1000*np.array(q['forward_unit'])+o[:,1:]/1000*np.array(q['up_unit']); L(W[:,[0,2]],fs,blu,3); L(W[:,[0,1]],ft,blu,3)
for q in R['spikes']: dr.line([fs(q['base'][0],q['base'][2]),fs(q['tip_bone'][0],q['tip_bone'][2])],fill=blu,width=7); dr.line([ft(*q['base'][:2]),ft(*q['tip_bone'][:2])],fill=blu,width=7)
L(np.array(O['skin_top_outline']['points'])/1000,ft,red)
sk=np.array(O['bone_hip_block_top']['points'])/1000; L(sk,ft,(150,90,30),3)
for q in R['joints']:
    if q['name'] in('hip joint','knee','ankle','shoulder joint','elbow','wrist'): x,y=fs(q['position'][0],q['position'][2]); dr.ellipse([x-8,y-8,x+8,y+8],fill=(0,0,0))
for b in ('lh_upper','lh_lower','lh_foot','lf_upper','lf_lower','lf_foot'): p=D.body(b).xpos+[.62,0,0]; x,y=fs(p[0],p[2]); dr.ellipse([x-9,y-9,x+9,y+9],outline=(90,90,90),width=4)
dr.text((20,14),'grey: main project model. Lines: evidence (red body, green limbs, blue plates and spikes, brown hip bones). Black dots: joints of the evidence; grey rings: joints of the model. Grid 0.25 m',fill=(0,0,0),font=ImageFont.load_default(23)); dr.text((20,Ht+20),'from above',fill=(0,0,0),font=F)
I.save(E+'figures/compare_project_model_against_evidence.png'); print(I.size)

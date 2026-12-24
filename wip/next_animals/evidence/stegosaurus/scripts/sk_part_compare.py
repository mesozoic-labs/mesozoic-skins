"""Part 07: the main project's model against the evidence."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import json,numpy as np,mujoco
from sk_lib import Part,E
from sk_flesh import at,XS,TOPS,BOTS,HWS,area
W=E+'work_skel/'; p=Part('07_comparison'); J=json.load(open(W+'posed_joints.json')); arm=json.load(open(W+'parts/02_armour.json'))['recommendation']
m=mujoco.MjModel.from_xml_path('/home/user/mesozoic-labs/proportions/examples/stegosaurus_stenops/model.xml'); d=mujoco.MjData(m); mujoco.mj_forward(m,d); off=np.array([.62,0,0])
B=lambda n:d.body(n).xpos+off; S=lambda n:d.site(n).xpos+off
TRUNK=[(-1.30,.285,1.112,1.721),(-1.18,.340,1.079,1.815),(-.99,.415,.975,1.938),(-.69,.482,.795,2.010),(-.31,.505,.650,1.984),(.06,.498,.601,1.875),(.39,.460,.580,1.711),(.67,.380,.586,1.527),(.87,.310,.631,1.356),(1.04,.225,.710,1.203),(1.17,.164,.755,1.115)]
NECK=[(1.00,.211,.740,1.185),(1.12,.188,.742,1.145),(1.29,.148,.734,1.049),(1.48,.119,.702,.966),(1.64,.096,.702,.900),(1.745,.083,.690,.873)]
TAIL=[(-3.730,.004,1.270,1.280),(-3.555,.036,1.235,1.322),(-3.295,.054,1.190,1.320),(-3.080,.069,1.158,1.317),(-2.750,.089,1.119,1.342),(-2.440,.113,1.091,1.379),(-2.050,.145,1.088,1.450),(-1.690,.194,1.100,1.552),(-1.365,.261,1.126,1.674),(-1.180,.318,1.145,1.784),(-1.070,.328,1.169,1.825)]
def mod(T,x): A=np.array(T); return [float(np.interp(x-.62,A[:,0],A[:,k])) for k in (1,2,3)]     # half width, bottom, top at hip based x
def own(x): t,b,w=at(x); return [float(w.max()),float(b[0]),float(t[0])]
R=[]
def row(q,a,b,unit,status,src,advice='',dec=3):
    dd=None if a is None or b is None else round(a-b,dec); R.append(dict(quantity=q,model=None if a is None else round(float(a),dec),evidence=None if b is None else round(float(b),dec),unit=unit,difference=dd,percent=None if dd is None or not b else round(100*dd/b,1),evidence_status=status,source=src,advice=advice))
hip,kn,an,sh,el,wr=[np.array([J[k][0],abs(J[k][1]),J[k][2]]) for k in ('hip','knee','ankle','shoulder','elbow','wrist')]
H,K,A_,SH,EL,WR=B('lh_upper'),B('lh_lower'),B('lh_foot'),B('lf_upper'),B('lf_lower'),B('lf_foot'); n=lambda a,b:float(np.linalg.norm(a-b))
ang=lambda a,b,c:float(np.degrees(np.arccos(np.dot(a-b,c-b)/n(a,b)/n(c,b))))
SC='M15-S1 (posed scan)'
row('total length, level, beak to tail tip',S('snout')[0]-S('tail_tip')[0],2.815+2.885,'m','estimated',SC+'; M15 5.5 to 6 m','keep')
row('height of the hip joint',H[2],hip[2],'m','estimated',SC,'keep (1.45 to 1.51 defensible)')
row('height of the shoulder joint',SH[2],sh[2],'m','estimated',SC,'lower to 0.84 to 0.90')
row('hip joint to shoulder joint, forward',SH[0]-H[0],sh[0]-hip[0],'m','estimated',SC+'; D25 1.280','shorten to 1.28 to 1.34')
row('hip joint to shoulder joint, down',H[2]-SH[2],hip[2]-sh[2],'m','estimated',SC+'; D25 0.522','')
row('distance between the two hip joints',2*H[1],2*hip[1],'m','estimated',SC,'narrow to 0.52')
row('distance between the two shoulder joints',2*SH[1],2*sh[1],'m','estimated',SC,'')
row('hip joint to knee joint',n(H,K),n(hip,kn),'m','measured',SC,'the model uses the whole bone length: shorten to 0.766')
row('knee joint to ankle joint',n(K,A_),n(kn,an),'m','measured',SC,'')
row('shoulder joint to elbow joint',n(SH,EL),n(sh,el),'m','measured',SC,'whole bone length used: shorten to 0.355')
row('elbow joint to wrist joint',n(EL,WR),n(el,wr),'m','measured',SC,'length of the radius used: lengthen to 0.383')
row('inside angle of the knee, standing',ang(H,K,A_),ang(hip,kn,an),'degrees','chosen',SC,'straighten the leg',0)
row('inside angle of the elbow, standing',ang(SH,EL,WR),ang(sh,el,wr),'degrees','chosen',SC,'',0)
row('knee in front of the hip joint',K[0]-H[0],kn[0]-hip[0],'m','estimated',SC,'0.25 m makes a crouched leg; use 0.05')
row('elbow behind the shoulder joint',SH[0]-EL[0],sh[0]-el[0],'m','estimated',SC,'upper arm slopes more')
row('height of the ankle joint',A_[2],an[2],'m','estimated',SC,'keep')
row('height of the wrist joint',WR[2],wr[2],'m','estimated',SC,'lower a little')
row('ankle beside the midline',A_[1],an[1],'m','estimated',SC,'keep')
row('wrist beside the midline',WR[1],wr[1],'m','estimated',SC,'keep')
row('sole of the hind foot, length',.39,.33,'m','estimated',SC+'; surface.json 0.38','shorten a little')
row('sole of the hind foot, width',.28,.285,'m','estimated',SC,'keep')
row('sole of the fore foot, length',.16,.205,'m','estimated',SC+'; surface.json 0.177','')
row('sole of the fore foot, width',.25,.30,'m','estimated',SC+'; surface.json 0.27','widen')
i=int(np.argmax([q[3] for q in TRUNK])); row('highest point of the back without plates',TRUNK[i][3],float(TOPS.max()),'m','estimated',SC,'lower: spine tops reach 1.877 m only')
row('lowest point of the belly',min(q[2] for q in TRUNK),float(BOTS[(XS>.2)&(XS<1.4)].min()),'m','chosen','ribs of the scan; D25 drawing','raise')
for x,t in ((-.20,'behind the hip joints'),(.05,'at the hip joints'),(.50,'at the front tips of the hip blades'),(.95,'over the ribs'),(1.25,'at the shoulders')):
    a,b=mod(TRUNK,x),own(x); row('half width of the trunk %s (x %.2f)'%(t,x),a[0],b[0],'m','estimated',SC,'widen: the hip blade itself reaches 0.63' if x==.5 else ''); row('depth of the trunk %s (x %.2f)'%(t,x),a[2]-a[1],b[2]-b[1],'m','estimated' if x<0 else 'chosen',SC,'')
for x in (-.60,-1.0,-1.6,-2.2): a,b=mod(TAIL,x),own(x); row('tail, half width at x %.1f'%x,a[0],b[0],'m','estimated',SC,'slimmer' if x>-1.7 else ''); row('tail, height at x %.1f'%x,a[2]-a[1],b[2]-b[1],'m','estimated',SC,'')
row('tail: height of the middle of the tail at x -1.24',B('tail_2')[2],1.613,'m','chosen','vertebrae of the scan, tail held level (ML10)','raise the tail by about 0.3 m')
row('tail: height of the tip',S('tail_tip')[2],1.529,'m','chosen','as above','raise')
row('tail: tip behind the hip joint',-S('tail_tip')[0],2.885,'m','measured',SC+'; D25 2.729 long from the last hip vertebra','shorten by 0.2 m')
row('neck: joint at the base, forward',B('neck')[0],1.455,'m','estimated',SC+' (between D1 and the 13th neck vertebra)','')
row('neck: joint at the base, height',B('neck')[2],1.168,'m','estimated',SC,'raise')
for x in (1.86,2.15): a,b=mod(NECK,x),own(x); row('neck, half width at x %.2f'%x,a[0],b[0],'m','estimated',SC,''); row('neck, height at x %.2f'%x,a[2]-a[1],b[2]-b[1],'m','chosen',SC,'')
row('beak tip, forward of the hip joint',S('snout')[0],2.815,'m','estimated',SC,'')
row('beak tip, height',S('snout')[2],1.085,'m','chosen','neck in the pose of the mount, 0.7 to 1.5 m defensible','feeding pose is low, standing pose 1.0 to 1.2 m')
row('length of the skull with beak',.375,.375,'m','measured','L16','keep')
row('greatest half width of the head',.106,.098,'m','estimated','M15-S1 bone half width 0.077 plus skin','')
row('weight',float(m.body_mass.sum()),1600,'kg','chosen','B15 1560; D25 1676 and 2063; own outline 1613','keep',0)
row('centre of mass in front of the hip joint',d.subtree_com[0][0]+.62,json.load(open(W+'union.json'))['com'][0],'m','estimated','own outline; D25 0.381 to 0.428','move forward by 0.1 m')
row('part of the weight on the hind feet',80.5,100*(1-(json.load(open(W+'union.json'))['com'][0]+.03)/(1.2525+.03)),'percent','estimated','centre of mass between the middles of the soles (x -0.03 and 1.2525); D25 66 to 68; ML14 82 for a composite animal','shift weight forward',1)
MP=[(1.548,.10,.095),(1.392,.13,.115),(1.214,.17,.155),(1.039,.21,.216),(.857,.26,.274),(.678,.30,.332),(.481,.34,.386),(.278,.39,.448),(.059,.42,.500),(-.167,.46,.545),(-.397,.49,.575),(-.640,.52,.639),(-.889,.53,.785),(-1.161,.49,.559),(-1.416,.43,.488),(-1.698,.38,.408),(-1.985,.31,.305),(-2.242,.245,.222),(-2.492,.175,.150)]
for k,(q,a) in enumerate(zip(arm['plates'],MP),1):
    row('plate %d, place along the back (middle of the base, x)'%k,a[0]+.62,q['skin_middle'][0],'m',q['status'],'finds of USNM 4934 and of Sophie','')
    row('plate %d, height of the bone'%k,a[2],q['height_m'],'m','measured' if k!=14 else 'estimated','scan and photographs; Table 4' if k!=14 else 'type USNM 4934, scaled',''); row('plate %d, length of the bone'%k,a[1],q['length_m'],'m','measured' if k!=14 else 'estimated','as above','')
row('highest point of the animal (tip of a plate)',S('plate_apex')[2],max(q['highest_point'][2] for q in arm['plates']),'m','estimated','scan, placed on the back','0.35 m lower')
row('plates on the left with odd number (1 = yes)',1,0,'','chosen','mount and quarry: even numbers left','swap sides if the model shall follow this individual',0)
for i,(a,v) in enumerate((((-3.095),(-.135,.251,.236)),((-3.360),(-.178,.242,.213)))):
    q=arm['spikes'][2*i]; v=np.array(v); w=np.array(q['tip_bone'])-np.array(q['base']); nm='tail spikes, %s pair'%('front','rear')[i]
    row(nm+', place of the base, x',a+.62,q['base'][0],'m','estimated','two real pairs, place after the mount','closer to the tip region of the shorter tail'); row(nm+', length of the bone',np.linalg.norm(v),q['length_m'],'m','measured','Table 5 and scan','keep'); row(nm+', rise from the level',np.degrees(np.arcsin(v[2]/np.linalg.norm(v))),q['rise_deg'],'degrees','estimated','mount; DMNH 2818 sideways and slightly back','flatter',0); row(nm+', angle out from the tail, seen from above',np.degrees(np.arctan2(v[1],-v[0])),np.degrees(np.arctan2(w[1],-w[0])),'degrees','estimated','as above','',0)
P=[]
for g in range(m.ngeom):
    nm=mujoco.mj_id2name(m,mujoco.mjtObj.mjOBJ_GEOM,g)
    if nm in('plate_10','plate_13'):
        k=m.geom_dataid[g]; v=m.mesh_vert[m.mesh_vertadr[k]:m.mesh_vertadr[k]+m.mesh_vertnum[k]]; c=v-v.mean(0); ev=np.linalg.eigh(c.T@c)[1]; P.append((nm,float(np.ptp(c@ev[:,0]))))
for nm,t in P: row(nm.replace('_',' ')+', greatest thickness with the ridge',t,.028,'m','measured','scan: 28 mm at the base, 7 to 17 in the middle','thinner' if t>.035 else '')
from sk_modelskin import skins,slicez
from sk_flesh import HIND_S,FORE_S
SK=skins(m,d); side=lambda lo: [q for q in SK if len(q[0])==1056 and q[0][:,1].mean()>0 and (q[0][:,0].mean()>.8)==lo][0]
for nm,L,fr,zs in (('hind leg',HIND_S,False,(.72,.40,.22)),('fore leg',FORE_S,True,(.72,.40,.19))):
    A=np.array(L,float); A=A[np.argsort(A[:,0])]; v,f=side(fr)
    for z in zs:
        q=slicez(v,f,z); e=[float(np.interp(z,A[:,0],A[:,k])) for k in range(1,5)]
        row('%s at z %.2f, front to back'%(nm,z),q[1]-q[0],e[1]-e[0],'m','estimated',SC,''); row('%s at z %.2f, side to side'%(nm,z),q[3]-q[2],e[3]-e[2],'m','estimated',SC,'')
p.fig(E+'figures/compare_project_model_against_evidence.png','main project model (grey) against the evidence (lines) from the side and from above, joints of both','see at one look what must change')
p.d['comparison']=R; p.save(); print(len(R),'rows')
for q in R:
    if not q['quantity'].startswith('plate '): print('%-70s %8s %8s %7s %s %s'%(q['quantity'][:70],q['model'],q['evidence'],q['difference'],q['unit'],q['percent']))

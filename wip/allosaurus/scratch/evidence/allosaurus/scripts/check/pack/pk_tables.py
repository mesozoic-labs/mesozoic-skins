"""Numbers for the main project's training model, in the form its own builder uses. Everything comes from the tables of the pack; the constants of the leg, the holding torques and the damping come from the test in MuJoCo (model_test.py)."""
import json,sys,math
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'); sys.dont_write_bytecode=True
import numpy as np
from pk_body import R as B,W,F
from pk_head import R as HD,f as hf
HIP=1.703
P={k:json.load(open(F+'work_check/model_test/%s.json'%k)) for k in('pose_of_the_pack','turned_back')}
def world(hx,hy,hz,a=math.radians(2.5)): return np.array([2.245+((hx-15)*math.cos(a)+(hz-196)*math.sin(a))/1000,hy/1000,2.114+(-(hx-15)*math.sin(a)+(hz-196)*math.cos(a))/1000])
r3=lambda v: [round(float(x),3) for x in v]
# ---- axial stations: x, half width, underside, back (z from the hip joints)
ax=[]
for x,t,b,w,c,_ in B['body_stations']['rows']: ax.append((x,w,b-HIP,t-HIP))
for x,t,b,w,c in B['neck']['same_neck_cut_upright']['rows']: ax.append((x,w,b-HIP,t-HIP))
hx=np.arange(0,653,2.); top=np.array([world(x,0,hf('top_midline_skin',x)) for x in hx]); bot=np.array([world(x,0,hf('jaw_skin_lower_edge_z',x)) for x in hx]); wid=np.array([[world(x,0,130)[0],hf('widest_skin_y',x)/1000] for x in hx])
for x in(2.262,2.30,2.34,2.38,2.43,2.48,2.54,2.60,2.66,2.72,2.77,2.81,2.84,2.86): ax.append((x,float(np.interp(x,wid[:,0],wid[:,1])),float(np.interp(x,bot[:,0],bot[:,2]))-HIP,float(np.interp(x,top[:,0],top[:,2]))-HIP))
tip=world(652,0,100); ax.append((float(tip[0]),.006,float(tip[2])-HIP-.03,float(tip[2])-HIP+.03))
ax=[r3(a) for a in sorted(ax)]
assert all(a[0]<b[0] for a,b in zip(ax,ax[1:])),'stations must rise'
vol=lambda lo,hi: float(np.trapezoid([math.pi*np.interp(x,[a[0] for a in ax],[a[1]*(a[3]-a[2])/2 for a in ax]) for x in np.linspace(lo,hi,600)],np.linspace(lo,hi,600)))
# ---- rings of the legs and arms: middle x, y, z, half width across, half depth front to rear
def turn(p,deg):
    a=math.radians(deg); return (p[0]*math.cos(a)+p[2]*math.sin(a),p[1],-p[0]*math.sin(a)+p[2]*math.cos(a))
def rings(seg,origin,deg=0,share=(0,1.01)):
    q=B['limb_slices'][seg]; f=np.array(q['front_direction']); out=[]
    for at,x,y,z,fr,re,inn,o in q['rows']:
        if not share[0]<=at<=share[1]: continue
        c=np.array([x,y,z])+f*(fr-re)/2+np.array([0,(o-inn)/2,0])-np.array(origin); out.append(r3(turn(c,deg))+r3([(inn+o)/2,(fr+re)/2]))
    return out
J=B['joints']['points']; legs={}
for k in P:
    d=P[k]['turned_back_deg']; legs[k]={'thigh':rings('thigh',J['hip_L'],d),'shin':rings('shank',J['knee_L'],d),'metatarsus':rings('metatarsus',J['ankle_L'],d)}
arm={'brachium':rings('upper_arm',(0,0,HIP)),'antebrachium':rings('forearm',(0,0,HIP))}
rel=lambda n,o: r3(np.array(J[n])-np.array(o))
hand={n[:-2]:rel(n,(0,0,HIP)) for n in J if n.startswith('finger') and n.endswith('_L')}; hand['wrist']=rel('wrist_L',(0,0,HIP))
toes={n[:-2]:rel(n,J['toe_III_base_L']) for n in J if n.startswith(('toe_II_','toe_III_','toe_IV_')) and n.endswith('_L')}
o=np.array([2.245,0,2.114]); loc=lambda p: r3(world(*p)-o)
lip=HD['head']['lips']['line_mouth_shut_xz']; yl=lambda x: hf('widest_skin_y',x)*.93
head={'origin of the body head':'(0.75, 0, 0.323) in the body neck','eyeball, middle':loc((162,78,251)),'eyeball, diameter':.055,'opening of the lids, middle':loc((164,105,250)),'opening of the lids, length x height':[.038,.030],'nostril, middle':loc((608,26,169)),'nostril, length x height':[.028,.013],'ear, middle':loc((-10,127,150)),
 'top of the left crest (horn)':loc((200,97,341)),'crest':'two crests, one before each eye: 46 mm above the roof between them, high part 90 mm long, with the slope in front 165 mm; leaning 11 to 20 degrees outward','head_tip':loc((652,0,100)),
 'line of the mouth, left, front to corner':[loc((x,yl(x),z)) for x,z in lip[::3]]+[loc((262,104,64))]}
T={'what':'numbers for environments/allosaurus_fragilis/scripts/build_anatomy.py and surface.py of the main project, in the form of those files; made from the tables of this pack',
 'recommended_home_pose':'turned_back','why':'same skeleton as in this pack; the whole leg is turned 1.76 degrees back about the hip, foot flat. The feet then stand 50 mm farther back, the centre of mass 79 instead of 32 mm ahead of the bases of toe III, and all contact surfaces share the load as they do in the present model (heel pad 32, toe II 31, III 15, IV 22 percent). In the pose of the pack the model also stands, but nearly on the heel pads alone (81 percent), with 2 to 6 mm of reserve',
 'tested':'MuJoCo, project builder with these numbers, no control but the home targets: both poses stand still for 40 to 60 s, joints move less than 0.6 degrees; script model_test.py','poses':P,
 'bodies':{k:{'mass':v['mass'],'centre_from_origin':v['centre_from_origin'],'inertia_about_own_centre':v['inertia_about_own_centre'],'density':v['density'],'origin_world':v['origin']} for k,v in W['bodies'].items()},'total':W['total'],
 'body_places_in_the_parent':{'neck in pelvis':[1.495,0,.088],'head in neck':[.75,0,.323],'tail_base in pelvis':[-.29,0,.095],'tail_distal in tail_base':[-1.497,0,-.113],'thigh in pelvis':[0,.12,0]},
 'axial_stations':{'columns':['x','half width','underside','back'],'z_from':'hip joints','rows':ax,'note':'form of axial_surface; volumes with its ellipses: trunk %.3f, neck %.3f, head %.3f, tail %.3f m3'%(vol(-.29,1.495),vol(1.495,2.245),vol(2.245,2.87),vol(-4.92,-.29))},
 'leg_rings':{'columns':['x','y (outer +)','z','half width across','half depth front to rear'],'from':'own joint','poses':legs},'arm_rings':{'columns':['x','y','z (from the hip joints)','half width across','half depth front to rear'],**arm},
 'hand_joints_from_the_hip_joints':hand,'toe_joints_from_the_base_of_toe_III':toes,'head_features_from_the_neck_joint_of_the_skull':head,'unit':'m, kg, kg m2, rad','status':'estimated','source':'tables of this pack','check':'confirmed','check_note':'loaded and stood up in MuJoCo; stations rise in order'}
T['tested_skin']={'files':[F+'work_check/model_try/build_anatomy.py',F+'work_check/model_try/surface.py'],'script':F+'scripts/check/pack/model_skin_try.py','picture':F+'figures/checked_proposed_training_model.png','what':'copies of the two builder files of the main project with the numbers of this block, run in the folder of this pack; the project itself was not touched',
 'results':'skin from x -4.929 to 2.877 m, highest place of neck and head 2.270 m, trunk 0.624 m wide, crest top at (2.430, 0.089, 2.249) m (pack: 2.436, 0.097, 2.251); outline from the side, from above and from the front within about 10 mm of the tables apart from the leg, which is turned back on purpose; toes II to IV end 1.0 to 1.2 mm and their claws 1.6 to 2.5 mm above the ground, heel pad 0.6 mm below it, claw of the first toe 41 mm above it (a test of the project asks for more than 80)',
 'still_rough':'a trial, not a finished model: the pattern of the hide is tied to the old heights (surface.py lines 121, 198 and 201), so thighs and arms come out too pale; rings of arm and fingers meet with open ends; the mouth line stands out 5 mm at the snout','status':'computed','check':'confirmed','check_note':'run and looked at'}
if __name__=='__main__':
    print(T['axial_stations']['note'],len(ax)); print(ax[:3],ax[-6:]); print(legs['turned_back']); print(arm); print(json.dumps(head)); print(hand); print(toes)

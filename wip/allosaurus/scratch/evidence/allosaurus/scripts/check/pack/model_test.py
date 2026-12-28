"""Test of the proposed training-model numbers: the project's builder is read as text, the numbers are exchanged, the surface is left out, MuJoCo loads it, the holding torques are computed and the animal stands for 20 s. Nothing in the project's folder is changed."""
import json,sys,types,math
import numpy as np, mujoco
from xml.etree import ElementTree as ET
SRC='/home/user/mesozoic-labs/proportions/environments/allosaurus_fragilis/scripts/build_anatomy.py'
OUT='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_check/model_test/'
text=open(SRC).read()
def make(reps):
    t=text
    for a,b in reps:
        assert t.count(a)>=1,('not found',a); t=t.replace(a,b)
    t=t.replace('if TYPE_CHECKING or __package__:\n    from .surface import add_surface\nelse:  # Allow a direct, standard-library-only invocation.\n    from surface import add_surface','def add_surface(*a): pass')
    m=types.ModuleType('b'); m.__file__=SRC; exec(compile(t,'builder','exec'),m.__dict__); root,asset,bodies=m.make_model()
    s=ET.tostring(root,encoding='unicode'); return s,m
def hold(model,data,limits):
    """joint torques of the LEFT leg that hold the home pose, half the weight on each foot straight under the centre of mass"""
    mujoco.mj_resetDataKeyframe(model,data,0); mujoco.mj_forward(model,data)
    W=model.body_mass.sum()*9.81; com=data.subtree_com[1].copy(); fb=model.body('l_foot').id; y=data.xpos[fb][1]
    p=np.array([com[0],y,0.]); J=np.zeros((3,model.nv)); mujoco.mj_jac(model,data,J,None,p,fb)
    data.qvel[:]=0; mujoco.mj_forward(model,data); M=np.zeros((model.nv,model.nv)); mujoco.mj_fullM(model,data,M)
    out=[];I=[]
    for n in('hip_roll','hip_pitch','knee','ankle','mtp'):
        d=model.joint('l_'+n).dofadr[0]; out.append(float(data.qfrc_bias[d]-J[2,d]*W/2)); I.append(float(M[d,d]))
    return out,I,com
NOW=[]
s,_=make(NOW); m=mujoco.MjModel.from_xml_string(s); d=mujoco.MjData(m); h,I,c=hold(m,d,None); print('now: hold',np.round(h,1),'I',np.round(I,3),'com',np.round(c,4))
W=json.load(open('/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_check/train.json')); B=W['bodies']
v=lambda a,n=4: '('+', '.join('%g'%round(float(x),n) for x in a)+')'
f=1229*1.564/(1482.2*1.838)
lim=[6700,8800,7800,6000,2800]
A=math.radians(float(sys.argv[1]) if len(sys.argv)>1 else 0); NAME='turned_back' if A else 'pose_of_the_pack'
def turn(p): x,y,z=p; return (x*math.cos(A)+z*math.sin(A),y,-x*math.sin(A)+z*math.cos(A))
def turnI(I,P):
    M=np.array([[I[0],P[0],P[1]],[P[0],I[1],P[2]],[P[1],P[2],I[2]]]); c,s=math.cos(A),math.sin(A); Q=np.array([[c,0,s],[0,1,0],[-s,0,c]]); return np.diag(Q@M@Q.T)
for n in('thigh','shin','metatarsus'):
    B[n]['centre_from_origin']=turn(B[n]['centre_from_origin']); B[n]['inertia_about_own_centre']=turnI(B[n]['inertia_about_own_centre'],[-q for q in B[n]['products_xy_xz_yz']]) if A else B[n]['inertia_about_own_centre']
R=dict(FEMUR=turn((.282,.072,-.604)),TIBIA=turn((-.312,-.002,-.668)),METATARSUS=turn((.082,0,-.356)))
R['HIP_Z']=round(.0745-R['FEMUR'][2]-R['TIBIA'][2]-R['METATARSUS'][2],4)
a=math.degrees(A); LIM=dict(hip=(round(math.radians(-58-a),2),round(math.radians(65-a),2)),mtp=(round(math.radians(-28+a),2),round(math.radians(87+a),2)))
def CAP(p,q):
    f=lambda w: ', '.join(['%.4g'%w[0],'%.4g * sign'%w[1],'%.4g'%w[2]]); return '('+f(turn(p))+', '+f(turn(q))+')'
HAL='('+(lambda w: ', '.join(['%.4g'%w[0],'%.4g * sign'%w[1],'%.4g'%w[2]]))(turn((-.013,-.156,-.383)))+')'
def reps(hold_,kv):
    b=B; o=lambda n: b[n]['centre_from_origin']; i=lambda n: b[n]['inertia_about_own_centre']
    r=[('FEMUR = (0.30, -0.015, -0.835)','FEMUR = '+v(R['FEMUR'])),('TIBIA = (-0.34, -0.035, -0.66)','TIBIA = '+v(R['TIBIA'])),('METATARSUS = (0.115, -0.01, -0.36)','METATARSUS = '+v(R['METATARSUS'])),('HIP_Z = 1.8995','HIP_Z = %g'%R['HIP_Z']),
     ('(0, 0.25 * sign, 0), 139, mirror((0.106, 0.02, -0.27), sign), (9.3, 10.8, 4.0)','(0, 0.12 * sign, 0), %g, mirror(%s, sign), %s'%(b['thigh']['mass'],v(o('thigh')),v(i('thigh')))),
     ('femur, 35, mirror((-0.135, -0.014, -0.26), sign), (2.15, 2.30, 0.90)','femur, %g, mirror(%s, sign), %s'%(b['shin']['mass'],v(o('shin')),v(i('shin')))),
     ('tibia, 8, mirror((0.051, -0.005, -0.157), sign), (0.098, 0.128, 0.052)','tibia, %g, mirror(%s, sign), %s'%(b['metatarsus']['mass'],v(o('metatarsus')),v(i('metatarsus')))),
     ('mt, 5.6, (0.1, 0, -0.006), (0.028, 0.077, 0.092)','mt, %g, mirror(%s, sign), %s'%(b['foot']['mass'],v(o('foot')),v(i('foot')))),
     ('(-0.38, 0.38), 110, 2.4, 9500, 6390','(-0.20, 0.42) if sign > 0 else (-0.42, 0.20), 110, 2.4, %g, %g'%(lim[0],kv[0])),('(-0.76, 0.76), 100, 3.5, 12500, 7510','(%g, %g), 100, 3.5, %g, %g'%(LIM['hip']+(lim[1],kv[1]))),('(-0.55, 1.08), 80, 2.5, 11000, 2970','(-0.79, 1.48), 80, 2.5, %g, %g'%(lim[2],kv[2])),
     ('(-1.10, 0.60), 48, 1.3, 8500, 964','(-1.40, 0.57), 48, 1.3, %g, %g'%(lim[3],kv[3])),('(-0.95, 0.95), 18, 0.48, 4000, 313','(%g, %g), 18, 0.48, %g, %g'%(LIM['mtp']+(lim[4],kv[4]))),
     ('(0.03, 0.02 * sign, -0.09, 0.23, 0, -0.67)',CAP((.042,.011,-.09),(.24,.061,-.513))),('size=".13"','size=".125"'),
     ('(-0.045, 0, -0.1, -0.29, -0.025 * sign, -0.56)',CAP((-.047,0,-.1),(-.265,-.002,-.568))),('(0, 0, -0.04, 0.09, -0.005 * sign, -0.28)',CAP((.009,0,-.04),(.068,0,-.29))),('size=".041"','size=".055"'),
     ('pos=".014 0 -.002",\n            size=".082 .072 .043"','pos=vec((-0.020, 0.064 * sign, -0.035)),\n            size=".064 .071 .040"'),
     ('(2, (0.048, -0.036), (0.221, -0.141), 0.030)','(2, (0.108, -0.102), (0.197, -0.126), 0.029)'),('(3, (0.058, 0.0), (0.295, 0.0), 0.031)','(3, (0.115, 0.0), (0.287, 0.014), 0.035)'),('(4, (0.044, 0.038), (0.204, 0.14), 0.030)','(4, (0.059, 0.095), (0.170, 0.138), 0.030)'),
     ('z = -0.045 + radius','z = -0.075 + radius'),('end[1] * sign, -0.045)','end[1] * sign, -0.075)'),('(-0.05, -0.10 * sign, -0.29)',HAL),('pos=".105 0 -.0445"','pos=".17 0 -.07"'),
     ('(0, 0, HIP_Z), 621, (0.64, 0, 0.025), (88, 234, 218)','(0, 0, HIP_Z), %g, %s, %s'%(b['pelvis']['mass'],v(o('pelvis')),v(i('pelvis')))),
     ('pos=".49 0 .06", size="1.05 .34 .43"','pos=".80 0 -.13", size=".70 .29 .45"'),('pos="-.1 0 .11", size=".53 .38 .39"','pos="0 0 -.13", size=".42 .24 .48"'),
     ('(1.20, 0, 0.21), 104, (0.44, 0, 0.18), (2.3, 9.1, 8.5)','(1.495, 0, 0.088), %g, %s, %s'%(b['neck']['mass'],v(o('neck')),v(i('neck')))),('(0.82, 0, 0.42), 61, (0.36, 0, 0.013), (1.7, 4.4, 4.1)','(0.75, 0, 0.323), %g, %s, %s'%(b['head']['mass'],v(o('head')),v(i('head')))),
     ('pos=".40 0 .02", size=".42 .115 .15"','pos=".31 0 -.10", size=".31 .09 .17"'),('pos=".84 0 .025"','pos=".632 0 -.124"'),
     ('(-0.52, 0, 0.15), 233, (-0.62, 0, -0.075), (8.3, 57, 55)','(-0.29, 0, 0.095), %g, %s, %s'%(b['tail_base']['mass'],v(o('tail_base')),v(i('tail_base')))),('(-1.53, 0, -0.135), 88, (-0.73, 0, -0.065), (1.5, 30.4, 30.1)','(-1.497, 0, -0.113), %g, %s, %s'%(b['tail_distal']['mass'],v(o('tail_distal')),v(i('tail_distal')))),
     ('fromto="-.04 0 -.015 -1.43 0 -.14", size=".125"','fromto="-.10 0 -.15 -1.45 0 -.14", size=".12"'),('fromto="0 0 0 -2.22 0 .015", size=".034"','fromto="0 0 -.03 -3.05 0 -.02", size=".03"'),('pos="-2.35 0 .035"','pos="-3.142 0 -.012"'),
     ('stiffness="9600"','stiffness="10900"'),('damping="490"','damping="555"'),('stiffness="2500"','stiffness="3630"'),('damping="175"','damping="254"'),
     ('left_hold = (445.91355, 995.32260, -898.16436, 1481.98689, 656.235045)','left_hold = '+v(hold_,3)),('limits = (9500, 12500, 11000, 8500, 4000)','limits = '+v(lim))]
    return r
s,_=make(reps([0]*5,[1]*5)); m=mujoco.MjModel.from_xml_string(s); d=mujoco.MjData(m); h,I,c=hold(m,d,None)
kv=[float('%.3g'%(2*math.sqrt(10*l*i))) for l,i in zip(lim,I)]
print('new: hold',np.round(h,2),'share of the limit',np.round(np.array(h)/lim,3),'\n I',np.round(I,3),'kv',kv,'com',np.round(c,4),'mass',m.body_mass.sum())
s,_=make(reps(h,kv)); open(OUT+NAME+'.xml','w').write(s); m=mujoco.MjModel.from_xml_string(s); d=mujoco.MjData(m); mujoco.mj_resetDataKeyframe(m,d,0); mujoco.mj_forward(m,d)
P={n:d.xanchor[m.joint(n).id].round(4).tolist() for n in('l_hip_pitch','l_knee','l_ankle','l_mtp','tail_base_yaw','tail_distal_yaw')}; print(P)
fl=m.geom('floor').id; print('touch',sorted({m.geom(g).name for q in d.contact[:d.ncon] for g in q.geom if g!=fl}))
c0=d.subtree_com[1].copy(); q0=d.qpos.copy(); worst=0; mn=1
for k in range(10000):
    mujoco.mj_step(m,d)
    if k%50==0: worst=max(worst,float(np.abs(d.qpos[7:]-q0[7:]).max()))
print('after 20 s: hips',np.round(d.qpos[:3],4),'com',np.round(d.subtree_com[1],4),'largest joint change deg',round(math.degrees(worst),2),'speed',round(float(np.abs(d.qvel).max()),5))
names=[m.geom(i).name for i in range(m.ngeom)]; F={}
for k in range(d.ncon):
    g=[x for x in d.contact[k].geom if x!=fl][0]; fr=np.zeros(6); mujoco.mj_contactForce(m,d,k,fr); F[names[g]]=F.get(names[g],0)+fr[0]
T=sum(F.values()); print('load shares',{k:round(v_/T,3) for k,v_ in F.items()},'total/weight',round(T/(m.body_mass.sum()*9.81),3))
json.dump({'hold':[round(x,3) for x in h],'limits':lim,'kv':kv,'I':[round(x,3) for x in I],'com':c.round(4).tolist(),'load':{k:round(v_/T,3) for k,v_ in F.items()},'after_20_s':{'hip_height':round(float(d.qpos[2]),4),'largest_joint_change_deg':round(math.degrees(worst),2)},'turned_back_deg':round(a,2),'vectors':{k:([round(float(x),4) for x in v_] if not isinstance(v_,float) else v_) for k,v_ in R.items()},'limits_rad':{'hip_pitch':LIM['hip'],'mtp':LIM['mtp'],'knee':(-.79,1.48),'ankle':(-1.40,.57),'hip_roll_left':(-.20,.42),'hip_roll_right':(-.42,.20)},'leg_bodies':{n:{'centre':[round(float(x),4) for x in B[n]['centre_from_origin']],'inertia':[round(float(x),4) for x in B[n]['inertia_about_own_centre']],'mass':B[n]['mass']} for n in('thigh','shin','metatarsus','foot')},'capsules':{'thigh':CAP((.042,.011,-.09),(.24,.061,-.513)),'shin':CAP((-.047,0,-.1),(-.265,-.002,-.568)),'metatarsus':CAP((.009,0,-.04),(.068,0,-.29)),'hallux':HAL},'joints_m':P,'mgh':round(float(m.body_mass.sum()*9.81*c[2]))},open(OUT+NAME+'.json','w'),indent=1); print(json.dumps({k:([round(float(x),4) for x in v_] if not isinstance(v_,float) else v_) for k,v_ in R.items()}),LIM); print(CAP((.042,.011,-.09),(.24,.061,-.513)),CAP((-.047,0,-.1),(-.265,-.002,-.568)),CAP((.009,0,-.04),(.068,0,-.29)),HAL); print({n:[v(B[n]['centre_from_origin']),v(B[n]['inertia_about_own_centre'],3)] for n in('thigh','shin','metatarsus')})

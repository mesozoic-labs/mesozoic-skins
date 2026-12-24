"""Applies the proposed numbers to a private COPY of the main project's model and measures old and new with mujoco. The repository is only read."""
import sys, os, re, json, importlib, numpy as np
sys.dont_write_bytecode=True
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; W=P+'work_check/model_new/'; REPO='/home/user/mesozoic-labs/proportions'
which=sys.argv[1]; sys.path[:0]=[W if which=='new' else REPO, REPO]
E=json.load(open(P+'evidence.json')); Q=E['recommendation']
if which=='new':
    b=open(REPO+'/examples/keuppia_levante/build.py').read()
    b=b.replace('ARM_LENGTH = 0.202','ARM_LENGTH = 0.188').replace('pos="-.058 0 .019",\n        size=".056 .0315 .025"','pos="-.064 0 .015",\n        size=".064 .025 .021"').replace('pos="-.114 0 .019"','pos="-.128 0 .015"'); open(W+'examples/keuppia_levante/build.py','w').write(b)
    s=open(REPO+'/examples/keuppia_levante/surface.py').read()
    a=s.index('BODY_SECTIONS = ('); e=s.index(')\n\n\ndef join_rings'); s=s[:a]+'''BODY_SECTIONS = (
    (-128, 0.1, 14.8, 15.2),
    (-125, 11.1, 5.7, 24.3),
    (-118, 17.7, 0.1, 29.9),
    (-106, 22.0, -3.5, 33.5),
    (-88, 25.0, -6.0, 36.0),
    (-68, 22.7, -6.3, 31.9),
    (-48, 19.6, -6.7, 26.3),
    (-32, 18.2, -7.2, 24.0),
    (-24, 17.7, -7.5, 23.1),
    (-16, 18.2, -7.7, 23.7),
    (-8, 17.1, -7.5, 19.5),
    (0, 16.4, -6.3, 12),
    (7, 9.0, -4.8, 6.1),
    (11, 0.3, -0.2, 0.4),
'''+s[e:]
    s=s.replace('''    distance = 6.0
    while distance < length - 1.8:''','''    distance = 8.0
    while distance < length - 3.8:''').replace('''        cup_radius = 0.50 * r
''','''        cup_radius = 0.5 * cup_diameter(distance)
''').replace('''        distance += 1.50 * r + 0.60
''','''        distance += 1.2 * cup_diameter(distance)
''').replace('def arm_surface(','''CUPS = ((8, 3.75), (18.6, 4.94), (27.8, 4.56), (37, 4.1), (46, 3.7), (55, 3.3), (65, 2.8), (74, 2.45), (83, 2.2), (92, 2.0), (101, 1.8), (120, 1.55), (147, 1.15), (166, 0.85), (184, 0.35))


def cup_diameter(distance):
    return float(np.interp(distance, *zip(*CUPS)))


def arm_surface(''')
    s=s.replace('patch_x = rng.uniform(-113, 10, 1100)','patch_x = rng.uniform(-127, 10, 1100)'); open(W+'examples/keuppia_levante/surface.py','w').write(s)
import mujoco
from examples.keuppia_levante import build, swim, surface
assert (W in build.__file__)==(which=='new'), build.__file__
if which=='new': build.write_model(build.MODEL_PATH)
m=mujoco.MjModel.from_xml_path(str(build.MODEL_PATH)); d=mujoco.MjData(m); mujoco.mj_forward(m,d)
o={'rear_to_tip_mm':round(1000*float(d.site('arm0_tip').xpos[0]-d.site('mantle_rear').xpos[0]),2)}
def verts(k):
    i=m.skin(k).id; a,n=m.skin_vertadr[i],m.skin_vertnum[i]; sc=mujoco.MjvScene(m,maxgeom=1000); mujoco.mjv_updateScene(m,d,mujoco.MjvOption(),None,mujoco.MjvCamera(),mujoco.mjtCatBit.mjCAT_ALL,sc); return 1000*sc.skinvert.reshape(-1,3)[a:a+n]
names=[m.skin(i).name for i in range(m.nskin)]
v=verts([n for n in names if 'mantle_head' in n][0]); o['body_x']=[round(float(v[:,0].min()),1),round(float(v[:,0].max()),1)]; o['width']=round(float(np.ptp(v[:,1])),1); o['height']=round(float(np.ptp(v[:,2])),1); o['widest_at_x']=round(float(v[v[:,1].argmax(),0]),1)
rs=sorted({round(float(x),3) for x in v[:,0]}); A=[]
for x in rs:
    q=v[np.abs(v[:,0]-x)<0.002]; A.append(np.pi/4*np.ptp(q[:,1])*np.ptp(q[:,2]))
o['body_volume_cm3']=round(float(np.trapezoid(A,rs))/1000,1)
o['cups_per_row_arm0']=len([1 for _ in range(1)]) and int(m.skin_vertnum[m.skin([n for n in names if n.startswith('arm0_suckers')][0]).id]//60//2)
o['mass_tabletop_g']=round(1000*float(m.body_mass.sum()),1)
w=swim.load_swimmer(); wd=mujoco.MjData(w); mujoco.mj_forward(w,wd); o['mass_open_water_g']=round(1000*float(w.body_mass.sum()),2); c=1000*(wd.subtree_com[1]-wd.body('mantle').xpos); o['centre_of_mass_from_the_crown_mm']=[round(float(k),2) for k in c]; o['inertia_yaw_g_cm2']=None
o['weight_in_water_mN_at_0.05_percent']=round(9.81*0.0005*o['mass_open_water_g'],2); o['xml_MB']=round(os.path.getsize(build.MODEL_PATH)/1e6,2); o['guide_7_from_root_mm']=round(1000*float(np.linalg.norm(d.site('guide_7_A').xpos-d.body('arm0_0').xpos)),1)
json.dump(o,open(P+f'work_check/model_measured_{which}.json','w'),indent=1); print(which,json.dumps(o))

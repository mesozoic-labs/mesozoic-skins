"""Do the models settle? The project's present model and the proposed one, 40 s each, standing still with the home control."""
import sys,types,math
import mujoco,numpy as np
from xml.etree import ElementTree as ET
SRC='/home/user/mesozoic-labs/proportions/environments/allosaurus_fragilis/scripts/build_anatomy.py'
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/work_check/model_test/proposed.xml'
t=open(SRC).read().replace('if TYPE_CHECKING or __package__:\n    from .surface import add_surface\nelse:  # Allow a direct, standard-library-only invocation.\n    from surface import add_surface','def add_surface(*a): pass')
b=types.ModuleType('b'); b.__file__=SRC; exec(compile(t,'builder','exec'),b.__dict__); now=ET.tostring(b.make_model()[0],encoding='unicode')
def run(name,m,T=40,ctrl=None):
    d=mujoco.MjData(m); mujoco.mj_resetDataKeyframe(m,d,0); mujoco.mj_forward(m,d); q0=d.qpos.copy(); c0=d.subtree_com[1].copy(); f0=d.xpos[m.body('l_foot').id].copy()
    print(name,'start: com ahead of toe base',round(float(c0[0]-f0[0]),4),'height',round(float(c0[2]),3)); n=int(round(10/m.opt.timestep)); fl=m.geom('floor').id
    for k in range(int(T/10)):
        for _ in range(n): mujoco.mj_step(m,d)
        f=d.xpos[m.body('l_foot').id]; R=d.xmat[1].reshape(3,3); pitch=math.degrees(math.asin(-R[2,0])); F={}
        for i in range(d.ncon):
            g=[x for x in d.contact[i].geom if x!=fl][0]; fr=np.zeros(6); mujoco.mj_contactForce(m,d,i,fr); nm=m.geom(g).name[2:]; F[nm]=F.get(nm,0)+fr[0]
        s=sum(F.values()) or 1
        print('  %3.0f s com ahead of toe base %.4f  trunk pitch %.2f deg  joints %.2f deg  speed %.4f'%(d.time,d.subtree_com[1][0]-f[0],pitch,math.degrees(np.abs(d.qpos[7:]-q0[7:]).max()),np.abs(d.qvel).max()),{k:round(float(v/s),2) for k,v in F.items()})
run('present model',mujoco.MjModel.from_xml_string(now)); run('proposed',mujoco.MjModel.from_xml_path(P))

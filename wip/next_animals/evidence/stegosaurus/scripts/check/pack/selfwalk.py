"""The recommended walk on a stand-in rig of boxes. Everything about the animal comes from evidence.json ALONE:
joints, small_rig, starting_values (limits, walk), masses, soles. walk.py of the shared kit does the walking (read only)."""
import sys; sys.dont_write_bytecode=True
import json, os, time, pathlib
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import mujoco, numpy as np
sys.path[:0]=['/home/user/mesozoic-skins/tools']
from sculptkit import joints, rig, walk
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
def build(E):
    R=E['recommendation']; V=R['starting_values']; LIM=V['limits']; J={k:np.array(v,float) for k,v in R['joints'].items()}; mass={q[0]:q[1] for q in R['masses']['rows']}; bones={}
    def bone(name,parent,at,lim,m,middle,size,mirrored=False): bones[name]=rig.Bone(parent,tuple(np.round(at,4)),joints.joints(name,lim,mirrored),mass=m,middle=tuple(np.asarray(middle,float)-at),size=size)
    HIP=J['hip_L']; bone('trunk',None,np.array((0,0,HIP[2])),{},mass['trunk with hips and shoulders']-40,(.62,0,1.33),(1.9,.65,.95)); G=R['small_rig']['rows']
    neck=[q for q in G if q['part']=='neck']; tail=[q for q in G if q['part']=='tail']; NECK=tuple(q['body'] for q in neck); TAIL=tuple(q['body'] for q in tail); skull=J['skull_on_neck']; last='trunk'
    P=[np.array(q['pivot'],float) for q in neck]+[skull]
    for i,q in enumerate(neck): bone(q['body'],last,P[i],LIM[q['body']],mass['neck']/len(neck),(P[i]+P[i+1])/2,(.18,.25,.3)); last=q['body']
    bone('skull',last,skull,LIM['skull'],mass['head'],skull+(.15,0,-.06),(.35,.12,.15)); last='trunk'
    P=[np.array(q['pivot'],float) for q in tail]; P.append(P[-1]+(-.3,0,-.01)); sh=np.linspace(1.6,.15,len(tail))**1.5; sh/=sh.sum()
    for i,q in enumerate(tail): bone(q['body'],last,P[i],LIM[q['body']],mass['tail']*sh[i],(P[i]+P[i+1])/2,(.2,.25,.35)); last=q['body']
    at={q['body']:np.array(q['pivot'],float) for q in R['small_rig']['head_and_limbs']}
    ch={'hind':[('hind_upper','each thigh',(.25,.2,.7)),('hind_lower','each shank',(.16,.14,.5)),('pes','each foot',(.15,.15,.15)),('toes',None,(.12,.2,.05))],'fore':[('fore_upper','each upper arm',(.15,.12,.35)),('fore_lower','each forearm',(.12,.12,.35)),('manus','each hand',(.12,.15,.12)),('fingers',None,(.08,.2,.05))]}
    for side,sg in(('left',1),('right',-1)):
        w=np.array((1,sg,1.)); bone(side+'_scapula','trunk',at['left_scapula']*w,LIM['scapula'],20,(at['left_scapula']+J['shoulder_L'])/2*w,(.2,.1,.5),sg<0)
        for kind,chain in ch.items():
            par='trunk' if kind=='hind' else side+'_scapula'
            for i,(n,pt,size) in enumerate(chain):
                p=at['left_'+n]; end=at['left_'+chain[i+1][0]] if i<3 else p+(.05,0,-.03); bone(side+'_'+n,par,p*w,LIM[n],mass[pt] if pt else 1.,(p+end)/2*w,size,sg<0); par=side+'_'+n
    return rig.ordered(bones),NECK,TAIL,at
def run(E,change={},say=lambda *a:None):
    """walk the animal of the pack; returns the greatest miss of each foot in mm, the ranges of the joints, the walk"""
    import copy
    bones,NECK,TAIL,at=build(E); out=pathlib.Path(B+'work_check/part4/standin_self.xml'); rig.write_model(out,'next','A stand-in.',bones); model=rig.load(out); c=copy.deepcopy(E['recommendation']['starting_values']['walk'])
    for k,v in change.items():
        *ks,fin=k.split('.'); a=c
        for q in ks: a=a[q]
        a[fin]=v
    def pad(name,h=.10):
        p=np.array(E['outlines'][name]['points'],float)/1000; m=(p.max(0)+p.min(0))/2; q=p-m; return np.vstack([np.column_stack([w*q+m,np.full(len(q),z)]) for z,w in((0,.3),(0,.6),(0,.93),(.004,.97),(.015,1.),(.05,1.),(h,.9))])
    feet={'hind':pad('left_hind_sole'),'fore':pad('left_fore_sole')}
    names=walk.Names(legs={'hind':walk.Leg(('hind_upper','hind_lower','pes','toes'),('hind_upper_swing','hind_upper_spread','hind_upper_turn','hind_lower_knee','pes_ankle','pes_tilt'),(2,2,2,1,.7,1,.6)),'fore':walk.Leg(('fore_upper','fore_lower','manus','fingers'),('fore_upper_swing','fore_upper_spread','fore_upper_turn','fore_lower_elbow','manus_wrist','manus_tilt'),(2,2,2,1,.7,1,.6))},neck=NECK,tail=TAIL,head='skull',blade='scapula_swing')
    w=walk.Walk(model,bones,names,c,feet,.08); q=w((.2,.8),say=say); d=mujoco.MjData(model); off={}; rng={}; low=9.
    for foot,(course,toes,_,down) in w.feet.items():
        side,kind=foot.split('_'); leg=names.legs[kind]; g=np.zeros(len(q))
        for i in range(len(q)):
            d.qpos[:]=q[i]; mujoco.mj_kinematics(model,d)
            if down[i]: g[i]=1000*np.linalg.norm(d.body(side+'_'+leg.toes).xpos-course[i])
        off[foot]=round(float(g.max()),3)
    for j in range(model.njnt):
        n=model.joint(j).name; x=np.degrees(q[:,model.jnt_qposadr[j]]) if model.jnt_type[j]==3 else None
        if x is None: continue
        lo,hi=np.degrees(model.jnt_range[j]); rng[n]=[round(float(x.min()),1),round(float(x.max()),1),round(float(lo),1),round(float(hi),1)]
    return off,rng,c,model,q
if __name__=='__main__':
    t=time.time(); E=json.load(open(sys.argv[1] if len(sys.argv)>1 else B+'evidence.json')); off,rng,c,model,q=run(E); print('feet off by mm',off,'%.0f s'%(time.time()-t)); bad=0
    for n,(a,b,lo,hi) in rng.items():
        if a<lo-.05 or b>hi+.05: bad+=1; print('OUTSIDE',n,a,b,lo,hi)
        if n.startswith('left') or n.startswith('skull'): print('  ',n,a,b,'limits',lo,hi)
    print(len(rng),'joints,',bad,'outside their limits'); json.dump({'off_mm':off,'ranges':rng,'outside':bad},open(B+'work_check/part4/selfwalk.json','w'),indent=1)

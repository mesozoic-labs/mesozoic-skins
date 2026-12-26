"""Does the recommended walk fit inside the joint limits? A stand-in rig of boxes is built from the checked tables and walked
with walk.py of the shared kit (read only). Usage: walk_try.py [limits.manus.tilt=[-8,8]] [fore.aside=0.25] ... [--full]"""
import sys; sys.dont_write_bytecode=True
import json, os, copy, time, io, contextlib
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import mujoco, numpy as np
sys.path[:0]=['/home/user/mesozoic-skins/tools']
from sculptkit import joints, rig, walk
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
OLD=json.load(open('/home/user/mesozoic-skins/triceratops_horridus/sculpt/adult.json'))['movement']['walk']
S,M,F=(json.load(open(B+n+'.json')) for n in('skeleton','movement','surface')); X=json.load(open(B+'work_check/fixed.json'))['rec']; RG=json.load(open(B+'work_check/rig.json')); FT=json.load(open(B+'work_check/feet_final.json'))
def inputs():
    P={j['name']:np.array(j['position'],float) for j in X['joints'] if j.get('side','left')!='right'}
    for k,n in (('toe base II (inner)','toe base II (inner)'),('toe base III (middle)','toe base III (middle)'),('toe base IV (outer)','toe base IV (outer)')): P[k]=np.array(FT['joints'][n])
    return P
def run(limits,c_change={},say=lambda *a:None,full=False,feet_turned=True):
    st=copy.deepcopy(M['recommendation']['starting_values_in_the_form_of_triceratops_adult_json']); LIM=st['limits']
    for k,v in limits.items(): a,b=k.split('.'); LIM[a][b]=v
    P=inputs(); parts={r[0]:r[1] for r in M['recommendation']['masses']['rows']}; bones={}
    def bone(name,parent,at,lim,mass,middle,size,mirrored=False): bones[name]=rig.Bone(parent,tuple(np.round(at,4)),joints.joints(name,lim,mirrored),mass=mass,middle=tuple(np.asarray(middle,float)-at),size=size)
    HIP,SH=P['hip joint'],P['shoulder joint']
    bone('trunk',None,np.array((0,0,HIP[2])),{},parts['trunk with hips and shoulders']-40,(.62,0,1.33),(1.9,.65,.95))
    rows={p:[r for r in RG['rows'] if r[0]==p] for p in('neck','back','tail')}; neck=[np.array((r[2],0,r[3])) for r in rows['neck']][::-1]; tail=[np.array((r[2],0,r[3])) for r in rows['tail']]
    NECK,TAIL=tuple('neck_%d'%(i+1) for i in range(len(neck))),tuple('tail_%d'%(i+1) for i in range(len(tail))); last='trunk'; skull=np.array((2.483,0,1.239))
    for n,at,end,r in zip(NECK,neck,[*neck[1:],skull],rows['neck'][::-1]): bone(n,last,at,{'pitch':(-r[7],r[8]),'yaw':(-r[6],r[6])},parts['neck']/len(neck),(at+end)/2,(.18,.25,.3)); last=n
    bone('skull',last,skull,LIM['skull'],parts['head'],skull+(.15,0,-.06),(.35,.12,.15)); last='trunk'
    sh=np.linspace(1.6,.15,len(tail))**1.5; sh/=sh.sum()
    for n,at,end,r,pt in zip(TAIL,tail,[*tail[1:],tail[-1]+(-.3,0,-.01)],rows['tail'],sh): bone(n,last,at,{'pitch':(-r[8],r[7]),'yaw':(-r[6],r[6])},parts['tail']*pt,(at+end)/2,(.2,.25,.35)); last=n
    TOE=P['toe base III (middle)']; FIN=(P['finger base II']+P['finger base III'])/2; BL=SH+(-.25,-.08,.32)
    ch={'hind':[('hind_upper',HIP,'each thigh',(.25,.2,.7)),('hind_lower',P['knee'],'each shank',(.16,.14,.5)),('pes',P['ankle'],'each foot',(.15,.15,.15)),('toes',TOE,None,(.12,.2,.05))],
        'fore':[('fore_upper',SH,'each upper arm',(.15,.12,.35)),('fore_lower',P['elbow'],'each forearm',(.12,.12,.35)),('manus',P['wrist'],'each hand',(.12,.15,.12)),('fingers',FIN,None,(.08,.2,.05))]}
    for side,sg in(('left',1),('right',-1)):
        w=np.array((1,sg,1.)); bone(side+'_scapula','trunk',BL*w,{'swing':LIM['scapula']['swing']},20,(BL+SH)/2*w,(.2,.1,.5),sg<0)
        for kind,chain in ch.items():
            par='trunk' if kind=='hind' else side+'_scapula'
            for i,(n,at,pt,size) in enumerate(chain):
                end=chain[i+1][1] if i<3 else at+(.05,0,-.03); bone(side+'_'+n,par,at*w,LIM[n],parts[pt] if pt else 1.,(at+end)/2*w,size,sg<0); par=side+'_'+n
    bones=rig.ordered(bones); out=B+'work_check/part4/standin.xml'; rig.write_model(__import__('pathlib').Path(out),'next','A stand-in.',bones); model=rig.load(__import__('pathlib').Path(out))
    c,s=copy.deepcopy(st['walk']),.69
    for k in('hind','fore'):
        c[k]={q:copy.deepcopy(OLD[k][q]) for q in('tips','loads','unloads','fold','lag','stray')}|c[k]; c[k]['lag']*=s; c[k]['stray']*=s
    # skins of the left foot and the left hand: the checked outlines of the soles, a little rounded below
    def pad(pts,h=.10):
        p=np.array(pts,float); p=p/1000 if np.abs(p).max()>10 else p; m=(p.max(0)+p.min(0))/2; q=p-m
        return np.vstack([np.column_stack([w*q+m,np.full(len(q),z)]) for z,w in((0,.3),(0,.6),(0,.93),(.004,.97),(.015,1.),(.05,1.),(h,.9))])
    ol={k:(v['points'] if isinstance(v,dict) else v) for k,v in FT['outlines'].items()}; feet={'hind':pad(ol['left_hind_sole']),'fore':pad(ol['left_fore_sole'])}
    for k,j in(('hind',TOE),('fore',FIN)):
        lo,hi=feet[k][:,0].min()-j[0],feet[k][:,0].max()-j[0]; mid=(feet[k][:,1].min()+feet[k][:,1].max())/2; c[k]['push_inward']=float(j[1]-mid)
        r=np.array(OLD[k]['push'],float)*(1,s); r[:,1]=np.interp(r[:,1],(r[0,1],0,r[-1,1]),(.8*lo,0,.8*hi)); c[k]['push']=r.tolist()
    c['head']={k:OLD['head'][k] for k in('look','neck_nods','steady')}|c['head']; n=len(TAIL)
    c['tail']={'swing':np.column_stack([np.linspace(.3,.8,n),np.linspace(.05,.2,n),np.linspace(.04,.34,n)]).tolist(),'lift':[.42,.5],'level':.8,'drift':[.3,.1]}; c['uneven']=copy.deepcopy(OLD['uneven'])|{'prints':OLD['uneven']['prints']*s}
    for k,v in c_change.items():
        *ks,fin=k.split('.'); a=c
        for q in ks: a=a[q]
        a[fin]=v
    names=walk.Names(legs={'hind':walk.Leg(('hind_upper','hind_lower','pes','toes'),('hind_upper_swing','hind_upper_spread','hind_upper_turn','hind_lower_knee','pes_ankle','pes_tilt'),(2,2,2,1,.7,1,.6)),'fore':walk.Leg(('fore_upper','fore_lower','manus','fingers'),('fore_upper_swing','fore_upper_spread','fore_upper_turn','fore_lower_elbow','manus_wrist','manus_tilt'),(2,2,2,1,.7,1,.6))},neck=NECK,tail=TAIL,head='skull',blade='scapula_swing')
    w=walk.Walk(model,bones,names,c,feet,.08); q=w((.2,.8),say=say); d=mujoco.MjData(model); off={}; rngs={}
    for foot,(course,toes,_,down) in w.feet.items():
        side,kind=foot.split('_'); leg=names.legs[kind]; g=np.zeros(len(q))
        for i in range(len(q)):
            d.qpos[:]=q[i]; mujoco.mj_kinematics(model,d)
            if down[i]: g[i]=1000*np.linalg.norm(d.body(side+'_'+leg.toes).xpos-course[i])
        off[foot]=round(float(g.max()),2)
        for n in(*leg.joints,leg.toes+'_bend'):
            j=model.joint(side+'_'+n).id; x=np.degrees(q[:,model.jnt_qposadr[j]]); lo,hi=np.degrees(model.jnt_range[j]); a=rngs.setdefault(n,[999,-999,round(lo),round(hi)]); a[0]=min(a[0],round(float(x.min()),1)); a[1]=max(a[1],round(float(x.max()),1))
            a=rngs.setdefault(n+' on the ground',[999,-999]); a[0]=min(a[0],round(float(x[down].min()),1)); a[1]=max(a[1],round(float(x[down].max()),1))
    return off,rngs,c,(model,bones,names,q,w)
if __name__=='__main__':
    lim={}; ch={}
    for a in sys.argv[1:]:
        if a.startswith('--'): continue
        k,v=a.split('=')
        if k.startswith('limits.'): lim[k[7:]]=json.loads(v)
        else: ch[k]=json.loads(v)
    t=time.time(); off,r,c,_=run(lim,ch,say=print); print('feet off by mm',off,'%.0f s'%(time.time()-t))
    for k,v in r.items():
        if 'fore' in k or 'manus' in k or 'finger' in k or 'tilt' in k or 'spread' in k or '--full' in sys.argv: print('   ',k,v)

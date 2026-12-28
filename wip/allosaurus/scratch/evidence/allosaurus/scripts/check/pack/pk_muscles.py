"""Muscles, tendons and bone edges that show through the skin, LEFT side, laid on the skin of the tables (y is computed, not guessed). All forms are chosen; the ends sit on the bone landmarks of the pack."""
import json,sys
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'); sys.dont_write_bytecode=True
import numpy as np
from geom import *
def table(S,H):
    A=Animal(S,H); s=A.neck; e=sorted(S['body_stations'],key=lambda q:-q['x'])[0]
    A.neck=s+[dict(at='trunk',centre=[e['x'],0,e['centre_of_vertebrae_z']],top_point=[e['x'],0,e['top']],bottom_point=[e['x'],0,e['bottom']],half_width=e['half_width'])]
    Y=np.arange(0,.42,.001)
    def skin(x,z,parts):
        P=np.c_[np.full(len(Y),x),Y,np.full(len(Y),z)]; g=np.zeros(len(Y),bool)
        for p in parts: g|=A.in_trunk(P) if p=='trunk' else A.in_neck(P) if p=='neck' else A.in_seg(P,p)
        return float(Y[g].max()) if g.any() else None
    def m(name,parts,xz,half,rise,out=(0,1,0),blend=60,ends='',what='muscle'):
        L=[]
        for x,z in xz:
            y=skin(x,z,parts); assert y is not None,(name,x,z,'no flesh there'); L.append([round(1000*x),round(1000*y),round(1000*z)])
        return dict(name=name,what=what,line=L,half=half,rise=rise,out=list(out),blend=blend,ends_on=ends,status='chosen')
    def on(seg,at,f):
        L=S['limb_slices'][seg]; a=np.array(L['from_joint'],float); b=np.array(L['to_joint'],float); k=[q['at'] for q in L['slices']]; d=np.interp(at,k,[q['front' if f>=0 else 'rear'] for q in L['slices']]); c=a+at*(b-a)+f*d*np.array(L['front_direction'],float); return float(c[0]),float(c[2])
    T=('trunk','thigh','shank'); R=[]
    R.append(m('hip_blade_rim',('trunk',),[(.262,1.955),(.11,2.030),(-.10,2.030),(-.26,1.995),(-.374,1.945)],[18,22,22,20,16],[2,4,4,4,2],blend=40,ends='upper rim of the hip blade of this animal (ilium)',what='bone edge, soft'))
    R.append(m('thigh_front',T,[(.235,1.80),(.27,1.62),(.295,1.42),(.315,1.25),(.33,1.13)],[60,70,70,55,40],[2,8,12,10,3],ends='front hook of the hip blade to the front of the knee'))
    R.append(m('thigh_middle',T,[(.06,1.83),(.10,1.60),(.16,1.38),(.22,1.20),(.26,1.08)],[105,105,90,65,42],[2,7,11,8,2],ends='upper rim of the hip blade to the outer side of the knee'))
    R.append(m('thigh_rear',T,[(-.23,1.66),(-.15,1.47),(-.04,1.32),(.08,1.19),(.16,1.09)],[70,75,68,52,38],[2,8,11,9,3],ends='rear end of the hip blade and seat bone to the rear of the shin below the knee'))
    R.append(m('furrow_thigh_middle_rear',T,[(-.05,1.66),(.02,1.47),(.09,1.30),(.16,1.15)],[14,16,16,12],[-1,-4,-5,-2],blend=30,ends='between the two',what='furrow'))
    R.append(m('tail_to_thigh',('trunk',),[(-1.75,1.62),(-1.35,1.62),(-.95,1.60),(-.62,1.56),(-.34,1.49)],[42,72,98,112,100],[1,6,10,13,10],blend=90,ends='sides of the first 14 tail vertebrae and their chevrons to the inner rear of the thigh bone; the largest muscle of the animal; slides under the rear edge of the thigh'))
    R.append(m('tail_upper_band',('trunk',),[(-.42,1.94),(-.90,1.87),(-1.40,1.815),(-1.90,1.755),(-2.40,1.715)],[45,42,36,28,20],[3,5,5,4,2],blend=50,ends='beside the spines of the tail'))
    R.append(m('furrow_tail_side',('trunk',),[(-.45,1.80),(-.90,1.76),(-1.35,1.72),(-1.80,1.685),(-2.20,1.665)],[12,14,14,12,8],[-2,-4,-4,-3,-1],blend=30,ends='along the tips of the side processes, which end behind about Ca16',what='furrow'))
    R.append(m('calf',('shank',),[on('shank',a,f) for a,f in((.05,-.6),(.2,-.68),(.34,-.68),(.47,-.65),(.58,-.6))],[52,60,56,44,28],[4,10,11,7,2],ends='rear of the knee to the heel tendon; thickest at 0.25 of the shank'))
    q=[r for r in S['limb_slices']['shank']['slices'] if r['at'] in(.6,.7,.8,.9,1)]
    R.append(dict(name='heel_tendon',what='tendon',line=[[round(1000*v) for v in r['rear_point']] for r in q],half=[18,17,16,17,19],rise=[2,4,5,5,2],out=[-.9,0,.42],blend=26,ends_on='calf to the heel, on the rear edge of the shank; beside it on each side a hollow 4 to 6 mm deep',status='chosen'))
    R.append(m('shin_front',('shank',),[on('shank',a,f) for a,f in((.12,.6),(.3,.62),(.5,.62),(.7,.6),(.88,.55))],[40,44,37,27,18],[3,7,7,4,2],ends='front of the shin to the front of the ankle'))
    a=[r for r in S['limb_slices']['thigh']['slices'] if r['at'] in(.75,1)]; b=[r for r in S['limb_slices']['shank']['slices'] if r['at'] in(.12,.25)]
    R.append(dict(name='knee_tendon',what='tendon and bone crest',line=[[round(1000*v) for v in r['front_point']] for r in a+b],half=[30,32,24,14],rise=[2,6,6,2],out=[.96,0,.0],blend=36,ends_on='over the front of the knee to the crest of the shin bone (0.367, 0.192, 1.004)',status='chosen'))
    R.append(m('breast',('trunk',),[(1.40,1.47),(1.31,1.385),(1.19,1.315),(1.05,1.265)],[46,66,62,38],[3,9,8,2],blend=70,ends='coracoid and belly ribs to the crest of the upper arm'))
    R.append(m('shoulder_cap',('trunk','upper_arm'),[(1.33,1.60),(1.275,1.51),(1.21,1.41),(1.165,1.36)],[42,58,54,34],[4,10,11,4],blend=55,ends='front edge of the shoulder blade over the shoulder joint to the outer side of the upper arm'))
    R.append(m('upper_arm_rear',('trunk','upper_arm'),[(1.215,1.49),(1.14,1.42),(1.085,1.35),(1.05,1.305)],[36,46,40,26],[3,8,9,3],blend=45,ends='shoulder blade behind the joint to the point of the elbow (1.044, 0.260, 1.304)'))
    R.append(m('upper_arm_front',('upper_arm',),[on('upper_arm',a,.75) for a in(.2,.5,.85)],[24,32,24],[2,6,3],out=(.4,.6,-.7),blend=36,ends='coracoid to the forearm just below the elbow'))
    R.append(m('forearm_outer',('forearm',),[on('forearm',a,.2) for a in(.15,.42,.72)],[34,30,22],[4,5,2],blend=34,ends='elbow to the wrist'))
    R.append(m('shoulder_blade',('trunk',),[(1.26,1.625),(1.10,1.655),(.93,1.70),(.79,1.735)],[38,34,38,46],[3,4,5,3],blend=60,ends='the blade itself, lying at 30 degrees over ribs 2 to 7, under a sheet of muscle: a broad soft swelling, no sharp edge',what='bone under muscle'))
    # neck: bands on its side, from the slices
    nk=S['neck_slices']['slices']; top=[]; low=[]
    for q in nk:
        c=np.array(q['centre'])[[0,2]]; t=np.array(q['top_point'])[[0,2]]; b=np.array(q['bottom_point'])[[0,2]]; top.append(c+.55*(t-c)); low.append(c+.45*(b-c))
    use=[1,3,5,7,8]; R.append(m('neck_upper_band',('neck','trunk'),[tuple(top[i]) for i in use],[34,38,40,44,46],[2,4,5,4,2],ends='back of the skull along the spines of the neck to B3 (muscles that lift the head)'))
    R.append(m('neck_side_band',('neck','trunk'),[tuple(low[i]) for i in use],[40,46,50,54,56],[2,4,5,4,2],ends='side of the back of the skull to the side processes of C5 to B1 (muscles that turn the head)'))
    # wind pipe under the neck, on the middle line
    P=[nk[i]['bottom_point'] for i in(1,3,5,7,8)]; R.append(dict(name='windpipe',what='tube under the skin',line=[[round(1000*v) for v in p] for p in P],half=[26,26,28,30,32],rise=[3,6,6,5,2],out=[.35,0,-.94],blend=45,ends_on='from between the lower jaws along the middle line under the neck to the wishbone',status='chosen'))
    # ribs
    for k in range(6,13):
        rb=S['ribs']['lines'][str(k)]; R.append(m('rib_%d'%k,('trunk',),[(q[0],q[2]) for q in (rb[2],rb[4],rb[6],rb[7])],[14,14,13,10],[0.5,2,2.5,1],blend=26,ends='rib %d of the pack (centre line)'%k,what='rib, faint'))
    R.append(m('belly_rib_edge',('trunk',),[(1.06,1.31),(.88,1.245),(.72,1.23),(.60,1.325)],[20,22,22,16],[1,3,3,1],blend=45,ends='lower ends of ribs 3 to 9, where the belly begins',what='soft edge'))
    R.append(dict(name='pubic_boot',what='bone edge, soft',line=[[434,60,round(1000*A.sec(.434)[1])+8],[330,60,round(1000*A.sec(.33)[1])+8],[200,45,round(1000*A.sec(.2)[1])+8],[80,30,round(1000*A.sec(.08)[1])+8]],half=[38,40,34,26],rise=[2,5,4,2],out=[0,.25,-.97],blend=50,ends_on='boot of the pubis of this animal, 370 mm long and 185 mm wide over both sides: a flat keel between the thighs',status='chosen'))
    return R
if __name__=='__main__':
    S=json.load(open(F+'skeleton.json'))['recommendation']; H=json.load(open(F+'head.json'))['recommendation']; R=table(S,H)
    for r in R: print(r['name'],r['line'],r['half'],r['rise'])

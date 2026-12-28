"""Trial of the proposed tables with the main project's own two builder files. Both files are read as text, copied, the numbers are exchanged, and the copies are run in work_check/model_try. Nothing in the project's folder is changed."""
import sys,json,math,types,os
sys.dont_write_bytecode=True; HERE='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'; sys.path.insert(0,HERE)
import numpy as np
F='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'; OUT=F+'work_check/model_try/'; SRC='/home/user/mesozoic-labs/proportions/environments/allosaurus_fragilis/scripts/'
E=json.load(open(F+'evidence.json')); R=E['recommendation']; T=R['training_model_tables']; P=T['poses']['turned_back']; LR=T['leg_rings']['poses']['turned_back']; AR=T['arm_rings']; HF=T['head_features_from_the_neck_joint_of_the_skull']; TF=R['toes_and_fingers_flesh']; CT={k:v['tip_with_horn_xyz_m'] for k,v in R['hands']['claws'].items() if isinstance(v,dict) and 'tip_with_horn_xyz_m' in v}
# ---- builder: numbers exchanged with the list of model_test.py
mt=open(HERE+'/model_test.py').read(); mt=mt[:mt.index("s,_=make(reps([0]*5")]; sys.argv=['x','1.76']; ns={}; exec(compile(mt,'model_test','exec'),ns)
b=ns['text']
for x,y in ns['reps'](P['hold'],[float(k) for k in P['kv']]): assert b.count(x)>=1,x; b=b.replace(x,y)
b=b.replace('A 1482 kg animal standing 1.9 m','A 1229 kg animal standing 1.7 m').replace('mgh = 27 kN.m/rad','mgh = 19 kN.m/rad').replace('(kp = limit / 0.17 rad, 24 kN.m/rad at the\n# MTP, tips backward as a rigid body)','(kp = limit / 0.17 rad at the MTP tips backward as a rigid body)').replace('home keyframe (107.4, 112.8, 20.0, 2.73\n        # and 0.613 kg m2)','home keyframe (%s kg m2)'%', '.join('%g'%x for x in P['I']))
open(OUT+'build_anatomy.py','w').write(b)
# ---- surface
s=open(SRC+'surface.py').read(); n3=lambda v: '('+', '.join('%g'%round(float(q),3) for q in v)+')'
def between(a,z,new):
    global s
    i=s.index(a)+len(a); k=s.index(z,i); s=s[:i]+new+s[k:]
def rep(a,z,c=1):
    global s
    assert s.count(a)==c,(a,s.count(a)); s=s.replace(a,z)
between("    stations = [\n","    ]\n    hip_z",''.join('        '+n3(r)+',\n' for r in T['axial_stations']['rows']))
rep('"tail_base": (-0.52, 0, hip_z + 0.15), "tail_distal": (-2.05, 0, hip_z + 0.015)','"tail_base": (-0.29, 0, hip_z + 0.095), "tail_distal": (-1.787, 0, hip_z - 0.018)')
rep('transition(x, -2.05, 0.40)','transition(x, -1.787, 0.40)'); rep('transition(x, -0.52, 0.56)','transition(x, -0.29, 0.40)')
rep('if axial and center[0] > 1.92:','if axial and center[0] > 2.255:'); rep('x = center[0] - 2.02','x = center[0] - 2.245')
rep('crest = 0.133 * exp(-(((x - 0.218) / 0.102) ** 2)) * exp(-(((d - 0.74) / 0.18) ** 2))','crest = 0.105 * exp(-(((x - 0.195) / 0.060) ** 2)) * exp(-(((d - 0.70) / 0.12) ** 2))')
rep('muzzle = exp(-(((x - 0.42) / 0.15) ** 2)) * exp(-(((d - 0.15) / 0.42) ** 2))','muzzle = exp(-(((x - 0.325) / 0.075) ** 2)) * exp(-(((d - 0.25) / 0.35) ** 2))')
rep('point[1] * (1 - 0.20 * muzzle + 0.07 * cheek + 0.047 * bridge)','point[1] * (1 - 0.08 * muzzle)'); between("                cheek = exp","                point = (point[0]",""); s=s.replace("                cheek = exp","")
g=lambda k: HF[k]; ey=g('eyeball, middle'); ld=g('opening of the lids, middle'); na=g('nostril, middle'); ea=g('ear, middle')
between('        s.oval(head, side + "_eyelid"','        line(',f''', "orbit", ({ld[0]}, {ld[1]-.006:.3f} * sign, {ld[2]}), (0.027, 0.010, 0.022))
        s.oval(head, side + "_eye", "iris", ({ey[0]+.001:.3f}, {ld[1]-.004:.3f} * sign, {ey[2]}), (0.017, 0.011, 0.014))
        s.oval(head, side + "_pupil", "pupil", ({ey[0]+.001:.3f}, {ld[1]+.004:.3f} * sign, {ey[2]}), (0.006, 0.004, 0.006))
        s.oval(head, side + "_naris", "nostril", ({na[0]}, {na[1]+.030:.3f} * sign, {na[2]}), (0.014, 0.006, 0.0065), euler="0 -.52 0")
        s.oval(head, side + "_ear", "fold", ({ea[0]}, {ea[1]} * sign, {ea[2]}), (0.011, 0.006, 0.008))
''')
lip=g('line of the mouth, left, front to corner'); wd=lambda i: (0.001,0.001) if i in(0,len(lip)-1) else (0.003,0.0035)
between('            "gape",\n            [\n','            ],\n            "fold",',''.join('                ('+', '.join('%g'%q for q in (*p,*wd(i)))+'),\n' for i,p in enumerate(lip[::-1])))
W1={'t':['{"pelvis": 0.42, tb: 0.58}','{"pelvis": 0.16, tb: 0.84}','{tb: 1}','{tb: 1}','{tb: 1}'],'s':['{tb: 0.42, sb: 0.58}','{tb: 0.12, sb: 0.88}','{sb: 1}','{sb: 1}','{sb: 1}','{sb: 1}','{sb: 1}','{sb: 1}','{sb: 0.97, mb: 0.03}'],'m':['{sb: 0.45, mb: 0.55}','{sb: 0.10, mb: 0.90}','{mb: 1}','{mb: 1}','{mb: 1}']}
row=lambda r,w: '                ('+', '.join('%g'%q for q in r)+', '+w+'),\n'
body=''.join(row(r,w) for r,w in zip([[-.02,-.03,.21,.09,.15],[-.02,.01,.11,.14,.24]],['{"pelvis": 0.88, tb: 0.12}','{"pelvis": 0.66, tb: 0.34}']))+''.join(row(r,w) for r,w in zip(LR['thigh'][:5],W1['t']))
between("            tb,\n            [\n","            ],\n        )\n        section(\n            sb",body)
between("            sb,\n            [\n","            ],\n        )\n        section(\n            mb",''.join(row(r,w) for r,w in zip(LR['shin'][:9],W1['s'])))
between("            mb,\n            [\n","            ],\n        )\n        smooth_skin",''.join(row(r,w) for r,w in zip(LR['metatarsus'],W1['m'])))
# first toe: from the ankle, turned with the metatarsus
a=math.radians(1.76); tb=lambda p: (p[0]*math.cos(a)+p[2]*math.sin(a),p[1],-p[0]*math.sin(a)+p[2]*math.cos(a)); ank=np.array(R['joints']['points']['ankle_L']); I=[np.array(q['centre'])-ank for q in TF['toes']['I']]; tipI=np.array([-.046,.031,.040])-ank
ring=lambda p,w,r: '                ('+', '.join('%g'%round(float(q),4) for q in (*tb(p),w,r))+'),\n'
between('            "hallux_hide",\n            [\n','            ],\n            "toe"',ring(I[0]+[.022,.030,.03],.026,.028)+ring(I[0],.022,.024)+ring((I[0]+I[1])/2,.018,.020)+ring(I[1],.018,.020))
between('            "hallux_claw",\n            [\n','            ],\n            "claw"',ring(I[1]+[.004,.004,.008],.014,.017)+ring(I[1]+.25*(tipI-I[1])+[.004,0,0],.013,.017)+ring(I[1]+.65*(tipI-I[1])+[.006,0,0],.008,.011)+ring(tipI,.002,.002))
rep('"sole", (0.014, 0, -0.002), (0.082, 0.073, 0.043))','"sole", (-0.020, 0.064 * sign, -0.035), (0.064, 0.071, 0.040))')
# toes II to IV: rings of flesh and horn from the tables, from the base of toe III
o=np.array(R['joints']['points']['toe_III_base_L']); toe={}
for k,g_ in((2,'II'),(3,'III'),(4,'IV')):
    q=TF['toes'][g_]; rows=[]
    for i,z in enumerate(q[:-1]):
        c=np.array(z['centre'])-o; lift=.015 if i==0 else .001; lo,hi=-o[2]+lift,c[2]+z['above']; w=z['half_width']*(.72 if i==0 else 1); rows.append([c[0],c[1],(lo+hi)/2,w,(hi-lo)/2])
        if i<len(q)-2:
            c2=np.array(q[i+1]['centre'])-o; m=(c+c2)/2; hi2=(c[2]+z['above']+c2[2]+q[i+1]['above'])/2-.004; rows.append([m[0],m[1],(-o[2]+.002+hi2)/2,min(w,q[i+1]['half_width'])*.90,(hi2+o[2]-.002)/2])
    j=np.array(q[-2]['centre'])-o; t=np.array({'II':(.351,.037,.001),'III':(.438,.220,.002),'IV':(.318,.364,.002)}[g_])-o; u=(t-j); w0=q[-2]['half_width']; rows.append([*(j+[.012,0,-.004]+np.array([0,u[1]*.1,0])),w0*.62,w0*.62])
    claw=[[*(j+f_*u*[1,1,0]+[0,0,dz]),w_*w0,r_*w0] for f_,dz,w_,r_ in((.02,-.004,.55,.62),(.25,-.003,.52,.62),(.55,-.012,.36,.44),(.82,-.024,.2,.24))]+[[*(t+[0,0,.003]),.002,.002]]; toe[k]=(rows,claw)
txt='        for digit, digit_rows, claw_rows in [\n'+''.join('            (\n                %d,\n                [\n%s                ],\n                [\n%s                ],\n            ),\n'%(k,*(''.join('                    ('+', '.join('%g'%round(float(v),4) for v in r)+'),\n' for r in x) for x in toe[k])) for k in(2,3,4))+'        ]:\n            loft(foot, f"digit_{digit}", digit_rows, "toe", 14)\n            loft(foot, f"ungual_{digit}", claw_rows, "claw", 12)\n'
i=s.index('        for digit, ex, ey in ['); k=s.index('        arm = bodies["pelvis"]'); s=s[:i]+txt+s[k:]
# arm and hand
r5=lambda r: '                ('+', '.join('%g'%round(float(q),4) for q in r)+'),\n'
between('            "brachium",\n            [\n','            ],\n            n=16',r5([1.330,.150,-.225,.05,.07])+''.join(map(r5,AR['brachium'])))
between('            "antebrachium",\n            [\n','            ],\n            n=14',''.join(map(r5,AR['antebrachium'])))
H=np.array([0,0,1.703]); w=np.array(R['joints']['points']['wrist_L'])-H; f={g_:[np.array(q['centre'])-H for q in TF['fingers'][g_]] for g_ in('I','II','III')}; kn=(f['I'][0]+f['II'][0]+f['III'][0])/3
between('            "manus",\n            [\n','            ],\n            "toe"',r5([*w,.034,.044])+r5([*(w+(kn-w)*.5),.028,.055])+r5([*kn,.028,.060]))
i=s.index('        for digit, startx, startz, length, y, thick in ['); k=s.index('def add_surface(')
ft=''
for d_,g_ in((1,'I'),(2,'II'),(3,'III')):
    q=TF['fingers'][g_]; rows=[[*(f[g_][0]*.55+w*.45),q[0]['half_width']*.9,q[0]['half_height']*.9]]+[[*c,z['half_width'],z['half_height']] for c,z in zip(f[g_][:-1],q[:-1])]
    j=f[g_][-2]; t=np.array(CT[g_])-H; L=np.linalg.norm(t-j); back=np.array([-.5,0,.0]); d0=R['hands']['claws'][g_]; r0=d0['depth_at_root_with_horn']/2000; wd_=d0['width_middle']/2000; up=np.cross((t-j)/L,[0,1,0]); fw=np.array([.55,0,.12])
    claw=[[*(j+f__*(t-j)+fw*L*b_),w_,r_] for f__,b_,w_,r_ in((.0,0,wd_*1.35,r0*.95),(.22,.10,wd_*1.25,r0*.80),(.50,.14,wd_,r0*.52),(.80,.08,wd_*.6,r0*.27))]+[[*t,.002,.002]]
    ft+='            (\n                %d,\n                [\n%s                ],\n                [\n%s                ],\n            ),\n'%(d_,*(''.join('                    ('+', '.join('%g'%round(float(v),4) for v in r)+'),\n' for r in x) for x in(rows,claw)))
s=s[:i]+'        for digit, finger_rows, claw_rows in [\n'+ft+'        ]:\n            loft(arm, f"finger_{digit}", finger_rows, "toe", 10)\n            loft(arm, f"hand_claw_{digit}", claw_rows, "claw", 10)\n\n\n'+s[k:]
open(OUT+'surface.py','w').write(s)
# ---- run the two copies
import importlib.util; sys.path.insert(0,OUT)
sp=importlib.util.spec_from_file_location('surface',OUT+'surface.py'); sf=importlib.util.module_from_spec(sp); sys.modules['surface']=sf; sp.loader.exec_module(sf)
sp=importlib.util.spec_from_file_location('build_new',OUT+'build_anatomy.py'); bn=importlib.util.module_from_spec(sp); sp.loader.exec_module(bn)
from pathlib import Path; bn.write(Path(OUT+'new')); print('written',os.path.getsize(OUT+'new/'+bn.MODEL_NAME)//1000,'KB')

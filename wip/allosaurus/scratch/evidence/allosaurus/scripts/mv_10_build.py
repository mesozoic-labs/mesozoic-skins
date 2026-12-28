"""Puts the movement part together from its pieces, checks it and writes movement.json."""
import json,os,sys,shutil
EV='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'; sys.path.insert(0,EV+'scripts/mv_parts')
from measure import M; from sources import SOURCES; from statements import S; from conflicts import C,NOT_FOUND,F; from recommend import R
shutil.copyfile(EV+'work_move/poses3.png',EV+'figures/own_named_poses_stick_figures.png')
NP=json.load(open(EV+'papers/snively2013/neck_poses.json')); O={}
K=836/835.1  # mm per picture point: neck of USNM 4734 (skeleton.json) over the length in the picture
for key,name,sc in (('neutral (=12.2)','neck_neutral',1.),('12.1 retracted','neck_drawn_back',1.),('10.1 up','neck_raised',.84),('10.2 down','neck_lowered',.84)):
    p=NP[key]['points']; order=['C9 rear','C8/C9','C7/C8','C6/C7','C5/C6','C4/C5','C3/C4','C2/C3','skull/C1']; x0,y0=p['C9 rear']
    O[name+'_centre_line_MOR693']=dict(source='snively2013',figure='Fig. 11 (figures/neck_four_poses_MOR693_snively2013_fig11.png)',scale='no scale bar in the figure: scaled so that the neutral neck has the 836 mm of USNM 4734 (skeleton.json)',points=[[round((x0-p[k][0])/sc*K,1),round((y0-p[k][1])/sc*K,1)] for k in order],point_names=order,status='estimated',note='joint centres, mm, x forward, y up, 0 = rear end of C9. The shape is measured: each vertebra of the neutral picture was laid over the same vertebra in the other pictures. C9 keeps its 19.7 deg slope in all of them')
meta=dict(animal='Allosaurus fragilis, USNM 4734 (neotype; femur 770 mm)',part='posture, joint ranges, masses, walk, behaviour',
 axes='x forward with x = 0 under the hip joints, y to the animal\'s LEFT, z up from the ground; metres and degrees unless a unit is given',
 sides='left and right are always the animal\'s own',
 joint_names='a joint is named by the two bones it joins; neck vertebrae C1 to C9, back B1 to B14, hip block S1 to S5, tail Ca1 to Ca48, all counted from the head backward; toes II, III, IV from the inside outward, first toe = I',
 limb_angles='side view: thigh, shank, metatarsus = angle of the line between two joint centres against the vertical, plus = lower end ahead of the upper end. Bend of knee and ankle = departure from straight; inside angle = 180 minus bend',
 bend_words='up = front end of neck or skull or rear end of the tail rises; forward = +x, back = -x, out = away from the middle line, turned out = front turned away from the middle line',
 vocabulary='measured = printed in the named work or measured by me on its figure or data file; estimated = computed or scaled; chosen = no evidence settles it',
 individuals='MOR 693, SMA 0005 and DINO 11541 are Allosaurus jimmadseni; HS0387 is A. fragilis. Coelophysis, Daspletosaurus, birds and elephants are named as such and never stand for numbers of Allosaurus',
 built_on='skeleton.json of 28 December 2026, 02:20 UTC, its final version (joints, weights) and head.json, 02:07 UTC (head points)',
 how_the_walk_and_the_poses_were_made='scripts/mv_walk2.py, mv_walk3.py, mv_walk6.py (walk); mv_pose3.py, mv_poses_run3.py, mv_resttail.py (poses); mv_extremes.py (limits); mv_10_build.py (this file)')
D=dict(meta=meta,measurements=M,outlines=O,statements=S,sources=SOURCES,figures=F,not_found=NOT_FOUND,conflicts=C,recommendation=R)
# checks
ok={'measured','estimated','chosen'}; ids={s['id'] for s in SOURCES}; bad=[]
def walkit(o,path=''):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=='status' and isinstance(v,str) and v not in ok: bad.append((path,v))
            walkit(v,path+'/'+str(k))
    elif isinstance(o,list):
        for i,v in enumerate(o): walkit(v,path+'/%d'%i)
    elif isinstance(o,float) and o!=o: bad.append((path,'nan'))
walkit(D)
for m in M+S:
    for y in m['source'].split('+'):
        if y.strip() not in ids: bad.append((m.get('id') or m['topic'],y))
for f in F:
    if not os.path.exists(f['path']): bad.append(('figure',f['path']))
for s in SOURCES:
    p=s.get('local_path')
    if p and not os.path.exists(p if p.startswith('/') else EV+p): bad.append(('path',s['id'],p))
used={y.strip() for m in M+S for y in m['source'].split('+')}
for s in SOURCES:
    if s['id'] not in used: s['used_for']='read for comparison; no number in the tables rests on it'
print('sources never quoted:',sorted(ids-used)); print('problems:',bad)
txt=json.dumps(D,ensure_ascii=False,indent=1); json.loads(txt)
tmp=EV+'movement.json.tmp'; open(tmp,'w').write(txt); os.replace(tmp,EV+'movement.json')
print({k:len(v) for k,v in D.items()},len(txt),'characters')

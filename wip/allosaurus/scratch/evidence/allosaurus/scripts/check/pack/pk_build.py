"""Merges the four parts, the check log and the tables into evidence.json."""
import json,sys,os,re,copy,math
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'); sys.dont_write_bytecode=True
import numpy as np
from pk_body import R as BODY,F,S,H,U,M,tag
from pk_head import R as HEAD,FACE
from pk_move import R as MOVE
from pk_feet import F as FEET,OUT as PADS
from pk_tables import T as TABLES
import pk_compare as CMP, pk_checks as C, pk_text as X
P={'head':H,'skeleton':S,'surface':U,'movement':M}; DATE='2026-12-28'
# ------------------------------------------------ sources: one entry per work, all old spellings as aliases
EQUAL={'chureloewen2020':'chure_loewen2020','marugan_lobon2013':'marugan2013','headpart':'head_part','head_model':'head_part','skeletonpart':'skeleton_part','movementpart':'movement_part','individualfile':'individual_file','velociraptorpack':'velociraptor_pack'}
canon=lambda i: EQUAL.get(i.lower(),i.lower()); SRC={}
rank=lambda o: 0 if str(o).startswith(('full','data','own')) else 1 if 'only' in str(o) or 'secondary' in str(o) or 'news' in str(o) else 2
for part,d in P.items():
    for s in d['sources']:
        k=canon(s['id']); n=SRC.setdefault(k,{'id':k,'aliases':[],'citation':'','doi':'','url_opened':'','opened':'','local_path':'','license':'','used_by':[]})
        if s['id']!=k and s['id'] not in n['aliases']: n['aliases'].append(s['id'])
        if len(str(s.get('citation') or ''))>len(n['citation']): n['citation']=s['citation']
        if not n['opened'] or rank(s.get('opened'))<rank(n['opened']): n['opened']=s.get('opened') or 'not opened'
        for f in('doi','url_opened','license'):
            if s.get(f) and not n[f]: n[f]=s[f]
        lp=s.get('local_path')
        if lp and lp not in n['local_path']: n['local_path']=lp if n['local_path'] and lp.startswith(n['local_path']) else (n['local_path']+' ; ' if n['local_path'] else '')+lp
        n['used_by'].append(part)
SRC['movement_part']['citation']=SRC['movement_part']['citation'] or 'movement part of this pack'
ALIAS={a:k for k,s in SRC.items() for a in s['aliases']}; ALIAS.update({k:k for k in SRC})
AL=sorted(ALIAS,key=len,reverse=True); RX=re.compile(r'(?<![A-Za-z0-9_])('+'|'.join(map(re.escape,AL))+r')(?![A-Za-z0-9_])')
fixsrc=lambda s: RX.sub(lambda m: ALIAS[m.group(1)],s) if isinstance(s,str) else s
def walk_src(o):
    if isinstance(o,dict): return {k:(fixsrc(v) if k=='source' and isinstance(v,str) else walk_src(v)) for k,v in o.items()}
    if isinstance(o,(list,tuple)): return [walk_src(v) for v in o]
    return o
# ------------------------------------------------ measurements
meas=[]; opened_again=set(); cnt=lambda L,w: sum(q['check']==w for q in L)
for part,d in P.items():
    for m in d['measurements']:
        q=copy.deepcopy(m); k=(part,m['id']); q['pack']=part
        if k in C.FIX: ch,note=C.FIX[k]; q.update(ch); q['check']='corrected'; q['check_note']=note; q['first_version']={f:m.get(f) for f in ch}
        elif k in C.NO: q['check']='not checkable'; q['check_note']=C.NO[k]
        else: q.update(C.UPD.get(k,{})); q['check']='confirmed'; q['check_note']=C.OK[k]
        if m['id']=='ring_ml415' and part=='surface': q['id']='ring_ml415_eye'
        q['source']=fixsrc(q.get('source')); meas.append(q)
        if re.search('again|page image|opened',q['check_note']) and q['check']!='not checkable': opened_again|={canon(t) for t in re.findall(r'[A-Za-z0-9_]+',str(q['source'])) if canon(t) in SRC}
assert len({m['id'] for m in meas})==len(meas),'ids of measurements'
# ------------------------------------------------ outlines
FIN=json.load(open(F+'work_check/outlines_final.json')); outl={}
for part,d in P.items():
    for i,o in d['outlines'].items():
        q=copy.deepcopy(o); k=(part,i); q['pack']=part
        if i in FIN: q['points']=FIN[i]
        if i=='face_map_left_side': q=copy.deepcopy(FACE); q['pack']=part
        q['check'],q['check_note']=('corrected',C.OUT_FIX[k]) if k in C.OUT_FIX else ('confirmed',C.OUT_NOTE)
        q['source']=fixsrc(q.get('source')); assert i not in outl,i; outl[i]=q
PADS=copy.deepcopy(PADS); PADS.update(pack='second reader',check='corrected',check_note='takes the place of pads_left_foot_of_this_animal for this foot: sizes from the track, places from the joints',source=fixsrc(PADS['source'])); outl['pads_left_foot_on_the_joints']=PADS
outl['pads_left_foot_of_this_animal']['check_note']+='. Good for the shapes only: laid down as a whole it does not fit the joints of this foot, use pads_left_foot_on_the_joints'
# ------------------------------------------------ statements, conflicts, rejected
stat=[]
for part,d in P.items():
    for i,s in enumerate(d['statements']):
        q=copy.deepcopy(s); k=(part,i); q['pack']=part; q['source']=fixsrc(q['source'])
        if k in X.STATE: q['statement'],q['check_note']=X.STATE[k]; q['check']='not checkable' if k in X.STATE_NC else 'corrected'
        else: q['check']='confirmed'; q['check_note']=X.ABSTRACT.get(k,'read against its source or followed from the tables')
        stat.append(q)
conf=[]
for part,d in P.items():
    for i,s in enumerate(d['conflicts']):
        q={'what':s.get('what') or s.get('topic')}
        if 'values' in s:
            v=['%s: %s'%(a,b) for a,b in s['values'].items()]; q['a']=v[0]; q['b']='; '.join(v[1:])
        else: q['a']=s['one']; q['b']=s['other']
        q['use']=s['use']; q['why']=s['why']; q['check']='confirmed'; q['check_note']='both sides read; choice followed'; q['pack']=part
        if (part,i) in X.CONF: ch,note=X.CONF[part,i]; q.update(ch); q['check']='corrected'; q['check_note']=note
        conf.append(q)
conf+=[dict(q,check='confirmed',check_note='found by the second reader',pack='second reader') for q in X.NEWCONF]
rej=[{'what':a,'use_instead':b,'source':fixsrc(c),'why':d,'check':'rejected'} for a,b,c,d in X.REJ]
for s in SRC.values():
    if str(s['opened']).startswith('not opened'): s['check'],s['check_note']='not checkable','could not be opened; nothing rests on it alone'
    elif 'abstract' in str(s['opened']) and 'only' in str(s['opened']) or 'secondary' in str(s['opened']): s['check'],s['check_note']='not checkable','full text could not be opened: '+str(s['opened'])
    elif s['id'] in opened_again: s['check'],s['check_note']='confirmed','opened again by the second reader for the numbers that shape the model'
    else: s['check'],s['check_note']='confirmed','read by the first researcher; its use was followed, the file is at local_path'
# ------------------------------------------------ figures
figs=[]; seen=set()
for part,d in P.items():
    for f in d['figures']:
        n=os.path.basename(f['path'])
        if n in seen: continue
        seen.add(n); assert os.path.exists(F+'figures/'+n),n
        old=n in X.FIGNOTE and X.FIGNOTE[n].startswith(('first state','replaced')); figs.append({'path':F+'figures/'+n,'shows':f['shows'],'use':f.get('use',''),'pack':part,'check':'corrected' if old else 'confirmed','check_note':X.FIGNOTE.get(n,'opened and looked at')})
for n,a,b in X.NEWFIG: figs.append({'path':F+'figures/'+n,'shows':a,'use':b,'pack':'surface','check':'confirmed','check_note':'opened and looked at; was missing in the list'}); seen.add(n)
for n,a,b in X.OWNFIG: figs.append({'path':F+'figures/'+n,'shows':a,'use':b,'pack':'second reader','check':'confirmed','check_note':'drawn from evidence.json, looked at'}); seen.add(n)
rest=[n for n in os.listdir(F+'figures') if n not in seen]; assert not rest,rest
nf=[{'what':w if isinstance(w,str) else json.dumps(w),'pack':part} for part,d in P.items() for w in d['not_found']]
# ------------------------------------------------ recommendation
REC={}
for blk in(BODY,HEAD): REC.update(copy.deepcopy(blk))
mv=copy.deepcopy(MOVE); order=['standing_pose','joint_limits','walk','named_poses','showing_the_limits','starting_values','body_coordinates','skin_map_how_to_read','skin_map','skin_pattern','muscle_forms','folds','colours_table','colour_pattern','roughness','horn_lips_eyes','hands','feet']
for k in order: REC[k]=mv.pop(k)
REC['feet_on_the_ground']=FEET; REC['feet']['sole_two_ways']='0.426 x 0.335 m by the pads under the joints (feet_on_the_ground, use this), about 0.44 x 0.305 m if the type track is scaled as a whole'
for _k in('I','II','III'):      # places of the claw tips with horn, along the line joint to tip of the bone
    _j=np.array(BODY['joints']['points'][f'finger_{_k}_claw_joint_L']); _b=np.array(BODY['joints']['points'][f'finger_{_k}_claw_tip_bone_L']); _c=REC['hands']['claws'][_k]; _u=(_b-_j)/np.linalg.norm(_b-_j)
    _c['tip_with_horn_xyz_m']=[round(float(v),3) for v in _b+_u*(_c['living_joint_to_tip']-_c['bone_joint_to_tip'])/1000]
REC['hands']['claws']['how_the_lengths_run']='joint_to_tip runs from the hollow of the joint face of the claw to its tip; the turning point of the joint lies 3 to 10 mm behind that hollow, inside the bone before it, so the distances between the joints in the joint table are that much longer (thumb 128 instead of 118 mm)'
REC['hands']['widths_that_count']='where a width differs from toes_and_fingers_flesh, that table counts (first joint of the thumb 56 mm wide, not 48)'
REC.update(mv); REC['how_sure'].setdefault('check','confirmed')
REC['limb_slices']['bends']='where two segments meet (knee, ankle, elbow, wrist) a ball with the mean radius of the slices at that joint fills the bend; without it the point of the elbow and the front of the knee would stick out'
REC['training_model_tables']=TABLES
REC['project_comparison']={'model':'/home/user/mesozoic-labs/proportions/environments/allosaurus_fragilis','state':'read and measured 2026-12-28, nothing changed there','axes':'same as here; both have x = 0 under the hip joints','how':'measured with MuJoCo from the compiled model (model_measured.json) and read in build_anatomy.py and surface.py','verdict_rule':'fits: inside the range (1 percent tolerance). off: outside by up to 10 percent of the value (angles: up to 5 degrees). clearly wrong: outside by more. Limits and walk are matters of control: never more than off','counts':CMP.cnt,'rows':CMP.rows,'check':'confirmed','check_note':'verdicts computed from the ranges, not set by hand'}
REC=walk_src(REC)
# ------------------------------------------------ whole file
nm={w:cnt(meas,w) for w in('confirmed','corrected','not checkable')}; no={w:cnt(list(outl.values()),w) for w in('confirmed','corrected','not checkable')}
a,b,c=nm['confirmed']+no['confirmed'],nm['corrected']+no['corrected'],nm['not checkable']+no['not checkable']
old=json.load(open(F+'evidence.json')) if os.path.exists(F+'evidence.json') else {}
E={'about':{'animal':'Allosaurus fragilis, the individual USNM 4734 (neotype), Felch Quarry 1, Garden Park, Colorado; nearly grown','made_from':['head.json','skeleton.json','surface.json','movement.json','individual.json','work_check/'],'date':DATE,
  'status_words':{'measured':'a paper, a data file or a scan gives the number, or it was measured on a figure with a scale','estimated':'scaled from another animal, read off a drawing without a scale, or computed from measured numbers','chosen':'no evidence settles it; the range is what can be defended'},
  'check_words':{'confirmed':'the second reader opened the source again, or repeated the measurement or the arithmetic, and agrees','corrected':'value, label, place or meaning changed; check_note says what, first_version keeps the old content','not checkable':'the source could not be opened; check_note says why','rejected':'list rejected: claims that must not be used'},
  'axes':BODY['how_to_read']['axes'],'start_here':['BRIEF.md','figures/checked_animal_three_views.png','recommendation (all tables to build from)','MODEL_COMPARISON.md for the training model'],
  'which_file_rules':'this file. head.json, skeleton.json, surface.json, movement.json and individual.json are the first versions of the researchers and hold superseded values',
  'composite_warning':BODY['individual']['composite'],'sources_note':'every source key in this file is an id of the list sources; old spellings are kept there as aliases','built_by':'scripts/check/pack/pk_build.py','units':'metres in the tables of the body, millimetres in head tables, outlines and where a name ends in _mm; degrees; kilograms',
  'private':'the pictures in figures/ are private working references and are never published'},
 'check_summary':{'numbers_and_shapes':{'what_is_counted':'measurements and digitised outlines; claims turned down are in the list rejected','checked':a+b+len(rej),'confirmed':a,'corrected':b,'rejected':len(rej),'could_not_check':c},'measurements':nm,'measurements_by_part':{p:{w:cnt([m for m in meas if m['pack']==p],w) for w in nm} for p in P},'outlines':no,
  'statements':{w:cnt(stat,w) for w in nm},'conflicts':{w:cnt(conf,w) for w in('confirmed','corrected')},'sources':{w:cnt(list(SRC.values()),w) for w in('confirmed','not checkable')},'figures':len(figs),'labels':{w:sum(str(m['status']).startswith(w) for m in meas) for w in('measured','estimated','chosen')},
  'training_model_test':{'script':'scripts/check/pack/model_test.py','results':'work_check/model_test/*.json','what':TABLES['tested']},'self_check':old.get('check_summary',{}).get('self_check',{})},
 'recommendation':REC,'measurements':meas,'outlines':outl,'statements':stat,'skin_map':REC['skin_map'],'colours':REC['colours_table'],'conflicts':conf,'rejected':rej,'sources':sorted(SRC.values(),key=lambda s:s['id']),'figures':figs,'not_found':nf}
class Enc(json.JSONEncoder):
    def default(self,o):
        if isinstance(o,np.generic): return o.item()
        if isinstance(o,np.ndarray): return o.tolist()
        return super().default(o)
s=json.dumps(E,ensure_ascii=False,indent=1,cls=Enc,allow_nan=False)
s=re.sub(r'\[\s+((?:-?[\d.e+-]+|null|"[^"\n]{0,60}")(?:,\s+(?:-?[\d.e+-]+|null|"[^"\n]{0,60}"))*)\s+\]',lambda m:'['+re.sub(r',\s+',', ',m.group(1))+']',s)      # short lists on one line
assert json.loads(s)==json.loads(json.dumps(E,cls=Enc)); open(F+'evidence.json','w').write(s+'\n')
print(len(s)//1024,'KB'); print(json.dumps(E['check_summary'],ensure_ascii=False)[:1800]); print(list(REC))

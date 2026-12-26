"""Builds evidence.json from the three parts of the researchers and the results of the check.
build_pack.py draft   writes work_check/part4/draft.json (without gaps and places), then run gaps_run.py
build_pack.py         writes evidence.json"""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack']
from lib import *; import os, collections, numpy as np
import part1, part2, part3, part4a, part4b, part4c
def cnt(L): return dict(collections.Counter(q.get('check') for q in L))
def clean(o):
    if isinstance(o,dict): return {str(k):clean(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)): return [clean(v) for v in o]
    if isinstance(o,np.ndarray): return clean(o.tolist())
    if isinstance(o,(np.floating,np.integer)): return o.item()
    return o
def main(draft):
    ME,RJ=part1.build(); OL,log=part2.build(); R=part4a.build(OL); R.update(part4b.build()); top,R2=part4c.build(); R.update(R2); POS=R.pop('_poses')
    R['starting_values']=part4b.starting(R)
    E=dict(about={},check_summary={},recommendation=R,measurements=ME,outlines=OL,statements=part3.statements(),skin_map=top['skin_map'],colours=top['colours'],conflicts=part3.conflicts(),rejected=RJ,sources=part3.sources(),figures=part3.figures(),not_found=part3.not_found(),bone_files={})
    E['bone_files']={'use_this_one':B+'standing_bones_checked.npz','what':'numpy file: v (125,120 points, metres), f (257,292 triangles), bone (index of the bone for each triangle), names (186 names). The bones of a surface scan of the mounted skeleton (Maidment et al. 2015, supplement S1, CC BY 4.0), taken apart and put into the standing pose of this file, hips at x 0, ground at z 0',
      'changed_by_the_check':['both shoulder blades with coracoids turned 8 degrees inward about the shoulder joint','lower ends of ribs D3 to D9 bent in until they lie under the skin','hind feet turned 20 degrees outward about the ankle'],
      'real_and_not':'real: right limbs, skull, most of the backbone, plates 1 to 13 and 15 to 19, spikes. Mirror images: left limb bones. Replicas in the mount: left fore leg, both hands, left hip blade, tail vertebrae 4 to 19. plate_14_AFTER_THE_TYPE is a plain sheet with the outline of the largest plate of the type','resized':'hip block, skull, thigh, upper arm and shin are brought to the printed sizes','names':'names of the vertebrae follow the older spelling: CV3 = C3, CD1 = Cd1; _L and _R = left and right of the animal','older_file':'standing_bones_sophie.npz (and _lite) is the state before the check: ribs, blades and feet as in the mount. Do not build on it'}
    E['recommendation']=R=r3(walk(R)); E['skin_map']=walk(E['skin_map']); E['colours']=walk(E['colours'])
    import geo
    if draft: json.dump(E,open(B+'work_check/part4/draft.json','w')); print('draft written'); return
    A=geo.Animal(E); cache=json.load(open(B+'work_check/part4/gaps.json')); part4b.finish(A,R,cache)
    # where blades and spikes leave the plain sections
    g=np.arange(0,300,.5)
    for q in R['plates']['rows']: t=A.plate(q['number'],False); d=A.body_sd(A.lay(t,np.c_[np.zeros(len(g)),g])); q['depth_to_the_plain_section_mm']=int(round(float(g[np.argmax(d>0)])))
    for q in R['spikes']['rows']: b=np.array(q['base'],float); u=np.array(q['direction'],float); u/=np.linalg.norm(u); d=A.body_sd(b+g[:,None]/1000*u); q['leaves_the_plain_section_mm']=int(round(float(g[np.argmax(d>0)])))
    # the chains of the outlines come from the same poses
    P={q['key']:q for q in part4b.POSES}
    def chain(key,part,ax):
        T=A.pose(**part4b.args(P[key])); ap=lambda n,p: T[n][0]@np.array(p,float)+T[n][1]
        pts=[ap('Cd%d'%k,A.C['Cd%d'%k]) for k in range(1,47)]+[ap('tail tip',(-2.885,0,1.527))] if part=='tail' else [ap('D1',A.C['D1'])]+[ap('C%d'%k,A.C['C%d'%k]) for k in range(13,0,-1)]+[ap('skull',R['head']['neck_joint_world']),ap('skull',R['joints']['beak_tip_bone'])]
        return [[round(1000*float(p[ax[0]]),1),round(1000*float(p[ax[1]]),1)] for p in pts]
    for k,a in dict(tail_top_limit_left=('tail_left','tail',(0,1)),tail_top_strike=('striking','tail',(0,1)),tail_side_strike=('striking','tail',(0,2)),tail_side_limit_up=('tail_up','tail',(0,2)),tail_side_limit_down=('tail_down','tail',(0,2)),neck_side_head_high=('watching','neck',(0,2))).items(): E['outlines'][k]['points']=chain(*a)
    # volume and cover of the bones (measure.py), ready tables and comparison for the training model
    import compare, modeltables; ck=part4a.ck; V=json.load(open(B+'work_check/part4/volume.json')); CV=json.load(open(B+'work_check/part4/cover.json')); W=V['with_plates']; pr=V['parts']
    R['volume_and_mass']=ck({'volume_without_plates_and_spikes_m3':1.81,'range_m3':[1.60,2.05],'parts_m3':{k:v for k,v in pr.items() if k!='total'},'how':'sections of this file on a grid of 10 mm: %.3f m3; areas of the stations by the trapezoid rule plus head and limbs: %.3f m3'%(pr['total'],V['trunk_neck_tail_by_areas_of_stations']+pr['body, head (x 2.48 to 2.84)']+pr['hind limbs outside the trunk, both']+pr['fore limbs outside the trunk, both']),
      'weight_kg':1680,'weight_range_kg':[1560,2120],'weight_from':'sum of the published parts of this very skeleton (D25, isometric model, 1,675.7 kg); 1,560 kg is the published best value of the hull model (B15). Both may be used; say which',
      'weight_from_this_volume_kg':{'950 kg/m3 throughout':V['mass_kg']['950 kg/m3'],'1000 kg/m3 throughout':V['mass_kg']['1000 kg/m3'],'published densities (neck 800, trunk 850, rest 1000) without plates':V['mass_with_published_densities_kg'],'the same with the free part of plates and spikes at 2000':W['mass_with_plates_and_spikes_kg']},
      'plates_and_spikes':{'free_part_of_the_plates_m3':W['plates_free_part_m3'],'whole_plates_m3':W['plates_whole_m3'],'free_part_of_the_spikes_m3':W['spikes_free_part_m3'],'free_part_kg':W['mass_plates_and_spikes_kg']},
      'centre_ahead_of_and_below_the_hip_joints_m':{'even density':[V['centre_even_density'][0],round(1.48-V['centre_even_density'][2],3)],'published densities with plates and spikes':[W['centre_with_plates_and_spikes'][0],round(1.48-W['centre_with_plates_and_spikes'][2],3)],'published for this skeleton':'0.381 and 0.134 (isometric), 0.428 and 0.178 (allometric)'},'status':'estimated'},'corrected','weight 1,680 instead of 1,600 kg; volume integrated anew in two ways','M15-S1 D25 B15')
    small=sorted(CV.items(),key=lambda q:q[1]['nearest_to_the_skin_mm'])
    R['bones_under_the_skin']=ck({'result':'all %d bones of standing_bones_checked.npz lie inside the skin sections of this file (plates and spikes not counted)'%len(CV),'least_cover_mm':{k.replace('CD','Cd'):[v['nearest_to_the_skin_mm'],v['at']] for k,v in small[:20]},'columns':'bone: distance to the skin in mm, [x, y, z] of that place','note':'at these places the skin lies on the bone: brow and cheek corners, front corners of the hip blades, ends of the toes and fingers, lower ends of the tail chevrons. Do not cut anything off there when you smooth the sections','status':'estimated'},'confirmed','measured with the bones of the scan','M15-S1')
    for q in E['measurements']:
        if q['id']=='BODY_volumes': q['value']=dict({'all without plates and spikes':1.81},**{k:round(v,3) for k,v in pr.items() if k!='total'}); q['note']='parts cut at the given places along the body; both limbs of a pair together'
    R['training_model_tables']=ck(clean(modeltables.block(E)),'confirmed','computed from the tables of this file; model read again, unchanged','MODEL'); R['project_comparison']=ck(clean(compare.block(E)),'corrected','masses compared at the joints of the present model: the tail of 185 kg fits (older verdict: too light)','MODEL')
    import wording; wording.run(E)
    M,O=E['measurements'],E['outlines'].values(); num=list(M)+list(O); c=cnt(num); rj=len(E['rejected'])
    kinds={k:cnt([q for q in M if q['pack']==k]) for k in('skeleton','movement','surface','checker')}
    E['check_summary']={'numbers_and_shapes':{'what_is_counted':'measurements and digitised outlines','checked':c.get('confirmed',0)+c.get('corrected',0)+rj,'confirmed':c.get('confirmed',0),'corrected':c.get('corrected',0),'rejected':rj,'could_not_check':c.get('not checkable',0)},'measurements':cnt(M),'measurements_by_part':kinds,'outlines':cnt(O),'statements':cnt(E['statements']),'conflicts':cnt(E['conflicts']),'sources':dict(collections.Counter(q['opened'] for q in E['sources'])),'figures':cnt(E['figures']),'labels':dict(collections.Counter(q['status'] for q in M)),'second_test':'after the work changed hands ten of the most important numbers were tested again against their sources: hip height, joint spacings of hind and fore leg, plate 13, front spikes, skull length, limits of the tail, size of the throat grains, volume. All held. On the way three errors were found and corrected: the length along the backbone (5.84, not 5.56 m), three wrong table numbers in notes, and the front spike tips in the pose table that the check had made itself (up to 0.10 m)'}
    E['about']={'animal':'Stegosaurus stenops, the individual NHMUK PV R36730 ("Sophie"), young adult','made_from':['skeleton.json','movement.json','surface.json','work_check/'],'date':'2026-12-26','status_words':R['how_to_read']['status_words'],'check_words':{'confirmed':'the checker opened the source again, or repeated the measurement or the arithmetic, and agrees','corrected':'value, label or place changed; check_note says what','not checkable':'the source could not be opened; check_note says why','rejected':'list rejected: claims that must not be used'},'axes':R['how_to_read']['axes'],
      'start_here':['BRIEF.md','figures/checked_animal_three_views.png','recommendation (all tables to build from)','standing_bones_checked.npz','MODEL_COMPARISON.md for the training model'],'which_file_rules':'this file. skeleton.json, movement.json and surface.json are the first versions of the researchers and hold superseded values','composite_warning':'one real animal, but: hands, left fore leg, left hip blade, right coracoid, tail vertebrae 4 to 19 and some small bones of the mount are replicas; plate 14 was never found; skin comes from relatives; colours are chosen','built_by':'scripts/check/pack/build_pack.py','units':'metres in recommendation and measurements with unit m, millimetres in outlines and where a name ends in _mm'}
    for k,t in (('how_to_read','words and axes read again'),('frames','each frame tested by drawing the parts into the pose'),('skin_map_how_to_read','polygons drawn over the sections'),('horn','list of places only')): R[k].setdefault('check','confirmed'); R[k].setdefault('check_note',t)
    f=B+'work_check/part4/selfcheck.json'
    if os.path.exists(f):
        o=json.load(open(f)); fw=B+'work_check/part4/selfwalk.json'
        if os.path.exists(fw): w=json.load(open(fw)); o['walk']=[['the walk of recommendation.walk and starting_values on a stand-in body with the joints of small_rig: feet on their places while they carry (0.05 mm)',max(w['off_mm'].values())<.05,'largest miss %.3f mm'%max(w['off_mm'].values())],['no joint leaves its limits in the walk',w['outside']==0,'%d joints'%len(w['ranges'])]]
        E['check_summary']['self_check']={'what':'tests of this file against itself, from its own numbers alone; only the bones come from the scan','script':'scripts/check/pack/selfcheck.py and selfwalk.py','tests':sum(len(v) for v in o.values()),'failed':[q for v in o.values() for q in v if not q[1]],'results':{k:[[q[0],'pass' if q[1] else 'FAIL',q[2]] for q in v] for k,v in o.items()}}
    import corrections; E['check_summary']['main_corrections']=corrections.block(E)
    wording.go(E); assert not wording.left(E),wording.left(E)[:12]
    s=json.dumps(E,ensure_ascii=False,indent=1); json.loads(s); open(B+'work_check/part4/evidence_new.json','w').write(s); os.replace(B+'work_check/part4/evidence_new.json',B+'evidence.json'); print('evidence.json',len(s)//1024,'KB',json.dumps(E['check_summary']['numbers_and_shapes'])); print({k:(len(v) if hasattr(v,'__len__') else v) for k,v in E.items()}); return E
if __name__=='__main__': main(len(sys.argv)>1 and sys.argv[1]=='draft')

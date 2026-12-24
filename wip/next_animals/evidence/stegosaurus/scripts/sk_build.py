"""Merge work_skel/parts/*.json into skeleton.json, clean text values, check everything."""
import json,glob,os,collections,re
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; out=dict(about={},measurements=[],outlines={},statements=[],sources=[],figures=[],not_found=[],conflicts=[],recommendation={},comparison=[])
for p in sorted(glob.glob(E+'work_skel/parts/*.json')):
    d=json.load(open(p))
    for k,v in d.items():
        if isinstance(v,list): out[k]+=v
        else: assert not set(v)&set(out[k]),(p,k,set(v)&set(out[k])); out[k].update(v)
# text in number fields of the printed tables
M=[]; gone=[]
for m in out['measurements']:
    if m['id'].startswith('T') and isinstance(m['value'],str) and m['id'][:3] in('T1_','T2_','T3_','T4_','T5_'):
        t=m['value'].strip(); n=re.match(r'^(\d+(?:\.\d+)?)\s*\(?(.*?)\)?$',t)
        if n: m['value']=float(n[1]) if '.' in n[1] else int(n[1]); m['note']=(m['note']+'; ' if m['note'] else '')+'printed with the remark: '+n[2]
        else: gone.append(m['id']); continue
    M.append(m)
out['measurements']=M
rec=out['recommendation']; ST=collections.Counter(m['status'] for m in M)
out['about']=dict(animal='Stegosaurus stenops',part='skeleton, armour as bone, proportions, body outline, weight',individual='NHMUK PV R36730 "Sophie", young adult, Natural History Museum London; every number names its individual in the field specimen',
 axes='Recommendation, comparison and all points in metres: x forward with 0 under the hip joints, y to the animal\'s LEFT, z up from the ground. The main project model has its hip joints at x = -0.62: add 0.62 to its x values. Outlines are in millimetres; each names its two axes in the field axes.',
 head_axes='mm; origin at the ball at the rear of the skull, hx forward, hy left, hz up. World: x = 2.483 + (hx cos20 + hz sin20)/1000; y = hy/1000; z = 1.239 + (-hx sin20 + hz cos20)/1000',
 words=dict(front='toward the beak',rear='toward the tail tip',upper_lower='up and down in the standing animal',inner_outer='toward and away from the middle plane',left_right='of the animal, not of the picture',plate_height='square to the line of the back, from the lowest to the highest bone point',plate_length='along the line of the back, greatest',plate_base='rough lower edge that sat in the skin',plate_numbers='1 = first behind the head, 19 = last before the spikes; 14 is the lost one'),
 vertebra_names='C1, C2, CV3 to CV13 neck; D1 to D14 back; S1 to S4 hips; CD1 to CD46 tail',
 labels='measured = printed in the opened source, or measured by me on a figure with a bar or on the scan; estimated = computed, scaled, or measured on the posed skeleton (the pose is a choice); chosen = no evidence settles it, range given',
 files=dict(bones=E+'standing_bones_sophie.npz',bones_light=E+'standing_bones_sophie_lite.npz',bones_how='numpy file: v (points, metres), f (triangles), bone (index per triangle), names. Right limb bones are real, left ones are their mirror images; hands are replicas; plate_14_AFTER_THE_TYPE is a plain sheet; hip block, skull, thigh, upper arm and shin are resized to the printed sizes (statement "accuracy of the scan")',own_scripts=E+'scripts/sk_*.py',working_files=E+'work_skel/'),
 neighbours='surface.json (skin, horn, hooves, throat buttons, eye, mouth, colour) and movement.json (joint ranges, poses, walk) of the same folder',
 counts=dict(measurements=len(M),**ST,outlines=len(out['outlines']),comparison_rows=len(out['comparison'])))
ids=collections.Counter(m['id'] for m in M); dup=[i for i,c in ids.items() if c>1]; assert not dup,dup
src={s['id'] for s in out['sources']}; miss=collections.Counter()
for m in M+out['statements']:
    assert m['status'] in('measured','estimated','chosen'); assert m.get('value',0) is not None and m.get('value',0)!='',m
    for t in str(m['source']).replace(',',' ').replace('+',' ').split():
        if t not in src: miss[t]+=1
for k in ('id','what','value','unit','specimen','source','where','status'):
    for m in M: assert k in m and (m[k]!='' or k in('unit',)),(k,m['id'])
for f in out['figures']:
    if not os.path.exists(f['path']): print('missing figure',f['path'])
for s in out['sources']:
    if s['local_path'] and not os.path.exists(str(s['local_path']).split(' ')[0]): print('missing local copy',s['id'],s['local_path'])
for k,o in out['outlines'].items():
    assert len(o['points'])>=5 and all(len(q)==2 and all(abs(c)<9000 for c in q) for q in o['points']),k; assert o['status'] in('measured','estimated','chosen')
json.dump(out,open(E+'skeleton.json','w'),indent=1); json.load(open(E+'skeleton.json'))
print({k:len(v) for k,v in out.items()},'bytes',os.path.getsize(E+'skeleton.json')); print('source ids without an entry:',dict(miss)); print(ST); print('text values left:',[(m['id'],m['value']) for m in M if isinstance(m['value'],str)][:40]); print('recommendation keys:',list(rec)); print('table fields without a number, listed in not_found:',gone)

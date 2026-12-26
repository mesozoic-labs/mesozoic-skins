"""Writes MODEL_COMPARISON.md from evidence.json alone (project_comparison, training_model_tables). The sources of the training model are only read: for line numbers."""
import sys, json, math; sys.dont_write_bytecode=True
sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack']
from geo import *
MODEL='/home/user/mesozoic-labs/stego/examples/stegosaurus_stenops/'; REPO='/home/user/mesozoic-labs/stego/'; WEB='/home/user/website/'
E=evidence(); R=E['recommendation']; C=R['project_comparison']; T=R['training_model_tables']; ROWS=C['rows']; TRY=json.load(open(B+'work_check/part4/try_tables.json')); L=[]
def w(*a): L.extend(a)
def row(t): q=[r for r in ROWS if r['quantity'].startswith(t)]; assert len(q)==1,(t,len(q)); return q[0]
def num(v):
    if v is None: return '-'
    if isinstance(v,str): return v
    s='%.4f'%v; s=s.rstrip('0').rstrip('.'); return '0' if s in('-0','') else s
def m(t): return num(row(t)['model'])
def e(t): return num(row(t)['evidence'])
def rng(t): a,b=row(t)['range']; return '%s to %s'%(num(a),num(b))
def pc(t): return '%+d %%'%row(t)['difference_percent']
def line(f,text,nth=1):
    n=0
    for i,s in enumerate(open(f,encoding='utf-8'),1):
        if text in s:
            n+=1
            if n==nth: return i
    raise SystemExit('not found: %s in %s'%(text,f))
AX,LI,WA=MODEL+'axial.py',MODEL+'limbs.py',MODEL+'walk.py'
def tup(r,nd=3): return '('+', '.join('%.*f'%(nd,v) for v in r)+')'
def block(name,rows,per): return ['%s = ['%name]+['    '+', '.join(rows[i:i+per])+',' for i in range(0,len(rows),per)]+[']']
w('# Main project model of Stegosaurus stenops against the evidence','',
  'Model: `%s` (state of 2026-12-24, nothing was changed there). Measured with mujoco from the compiled model (`work_check/model_measured.json`) and read in its source tables. Evidence: `evidence.json`, blocks `recommendation.project_comparison` (all rows) and `recommendation.training_model_tables` (all tables below). This page is written by `scripts/check/pack/write_comparison.py` from that file.'%MODEL.rstrip('/'),'',
  'Axes: the hip joints of the model stand at x = -0.62, those of the evidence at 0: **model x = evidence x - 0.62**. Heights and y are the same.','',
  'Words: **fits** = %s. **off** = %s. **clearly wrong** = %s. Exception: %s. Ranges: %s.'%(C['verdict_rule']['fits'],C['verdict_rule']['off'],C['verdict_rule']['clearly wrong'],C['verdict_rule']['simplifications'],C['what_the_ranges_are']),'',
  'Labels: measured = the bone, the scan or a table gives the number; estimated = scaled, computed or drawn round the bones; chosen = nothing settles it.','',
  'Picture: `figures/chk_model_against_evidence.png` (blue = evidence, orange = model, from the side, from above and from the front).','',
  'Count: %d rows, %d fit, %d are off, %d are clearly wrong (%d of these are lengths, heights, places and thicknesses of single plates).'%(len(ROWS),C['counts']['fits'],C['counts']['off'],C['counts']['clearly wrong'],sum(1 for r in ROWS if r['verdict']=='clearly wrong' and r['quantity'].startswith(('plate ','thickness of plate')))),'')
pl=[r for r in ROWS if r['quantity'].startswith('plate ')]; px={int(r['quantity'].split()[1].strip(',')):r for r in pl if 'place' in r['quantity']}; pw={int(r['quantity'].split()[1].strip(',')):r for r in pl if r['quantity'].endswith('length')}
early=[-px[n]['difference'] for n in range(1,13)]; late=[px[n]['difference'] for n in range(14,20)]; ratio=[pw[n]['model']/pw[n]['evidence'] for n in range(1,9)]; assert min(early)>0 and min(late)>0
w('## In short','',
  '1. **Whole bones were used as distances between joints.** Hip to knee %s instead of %s m (%s), shoulder to elbow %s instead of %s (%s), elbow to wrist %s instead of %s (%s). That is why the model crouches behind (knee %s instead of %s degrees) and stands too straight in front (elbow %s instead of %s). Its shoulder joints are %s instead of %s m above the ground.'%(m('hip joint to knee'),e('hip joint to knee'),pc('hip joint to knee'),m('shoulder joint to elbow'),e('shoulder joint to elbow'),pc('shoulder joint to elbow'),m('elbow joint to wrist'),e('elbow joint to wrist'),pc('elbow joint to wrist'),m('knee, inside'),e('knee, inside'),m('elbow, inside'),e('elbow, inside'),m('shoulder joints above'),e('shoulder joints above')),
  '2. **The trunk is too deep, and the shelf of the hip blades is missing.** Depth at the hip joints %s instead of %s m (%s); lowest place of the belly %s instead of %s m above the ground. The hip blades spread to %s m half a metre in front of the hip joints; the model is %s m wide there.'%(m('depth of the trunk at the hip joints'),e('depth of the trunk at the hip joints'),pc('depth of the trunk at the hip joints'),m('lowest place'),e('lowest place'),e('greatest width, over'),m('greatest width, over')),
  '3. **Neck and tail leave the trunk too low.** Joint at the root of the neck %s instead of %s m high and %s m too far forward; middle of the tail %s instead of %s m high; tail tip %s m too far back. The tail is about a third too wide and hangs %.1f m too low.'%(m('joint at the root of the neck above'),e('joint at the root of the neck above'),num(row('joint at the root of the neck ahead')['difference']),m('middle of the tail'),e('middle of the tail'),num(row('tail tip behind')['difference']),-row('middle of the tail')['difference']),
  '4. **The plates have other sizes, shapes and places than the bones.** Plates 1 to 8 are %.1f to %.1f times as long as the bones; plate 13 is %s instead of %s m high (0.785 is its longest slanting measure, not its height on the back); plates 1 to 12 stand %.2f to %.2f m too far back, 14 to 19 %.2f to %.2f m too far forward; only number 13 stands in its place. They are up to %d mm thick, the bones %d to %d at the base. The highest tip is %s instead of %s m.'%(min(ratio),max(ratio),m('plate 13, height'),e('plate 13, height'),min(early),max(early),min(late),max(late),round(1000*row('thickness of plate 13')['model']),min(q['thickness_mm_base_middle_top'][0] for q in T['plates'] if q['number']!=14),max(q['thickness_mm_base_middle_top'][0] for q in T['plates'] if q['number']!=14),m('highest place of the animal'),e('highest place of the animal')),
  '5. **The spikes rise too steeply** (front %s instead of %s, rear %s instead of %s degrees), and the rear pair points too far outward (%s instead of %s). Their lengths are nearly right.'%(m('front pair, rise'),e('front pair, rise'),m('rear pair, rise'),e('rear pair, rise'),m('rear pair, outward'),e('rear pair, outward')),
  '6. **The weight lies too far back.** Centre of mass %s instead of %s m ahead of the hip joints; %s instead of %s %% (%s) of the weight on the hind feet. The four fifths of the project text come from an older model of a mount put together from several animals, with the plates of this one, whose trunk its author calls undersized (Mallison 2014); the newest study is of this very skeleton (D25). The head weighs %s instead of %s kg, each fore limb %s instead of %s.'%(m('centre of mass ahead'),rng('centre of mass ahead'),m('share of the weight'),e('share of the weight'),rng('share of the weight'),m('mass of the head'),e('mass of the head'),m('mass of each fore'),rng('mass of each fore')),
  '7. **Right and to be kept:** total length (%s against %s m), height of the hip joints, length of the head, weight of 1,560 kg, length of the front spikes, width of the neck, masses of trunk, tail and neck with head as wholes, time for a stride and share of the stride on the ground.'%(m('total length'),e('total length')),'')
LG=T['legs']; F,H=LG['fore'],LG['hind']; J=T['joints_of_neck_and_tail']; tm={q['body']:q['mass_at_1560_kg'] for q in T['masses']['rows']}; sp={q['name']:q for q in T['spikes']}
rad3=lambda d: num(round(math.radians(d),3))
f0,h0=F['elbow_inside_deg_in_the_flat_leg'],H['knee_inside_deg_in_the_flat_leg']
def spk(n): q=sp[n]; b,t=q['base'],q['tip_bone']; return '(%.3f, %.3f, %.3f, %.3f)'%(b[0],t[0]-b[0],abs(t[1]-b[1]),t[2]-b[2])
w('## Proposed numbers','',
  'Tried with the functions of the model itself (`scripts/check/pack/try_tables.py`: `_loft_surface` and `link_angles`, read only): the stations rise in order, the hide runs from x %.3f to %.3f, is %.3f m wide at the hip blades and %.3f m high at its highest place; the flat legs give a knee of %.1f and an elbow of %.1f degrees and end %.3f and %.3f m above the ground.'%(*TRY['new_box']['x'],2*TRY['new_box']['half_width'],TRY['new_box']['top'],TRY['hind']['inside_angle_deg'],TRY['fore']['inside_angle_deg'],TRY['hind']['foot_height_check'],TRY['fore']['foot_height_check']),'',
  '| where | what | now | proposed |','|---|---|---|---|',
  '| `limbs.py` line %d | shoulder joint; upper arm, forearm; wrist height | (0.80, 0.255, 0.95); 0.450, 0.312; 0.216 | **(%.2f, %.3f, %.3f); %.3f, %.4f; %.3f** |'%(line(LI,'(0.450, 0.312)'),*F['joint'],*F['lengths'],F['wrist_height']),
  '| `limbs.py` line %d | hip joint; thigh, shin; ankle height | (-0.62, 0.30, 1.49); 0.868, 0.498; 0.228 | **(%.2f, %.3f, %.3f); %.3f, %.3f; %.3f** |'%(line(LI,'(0.868, 0.498)'),*H['joint'],*H['lengths'],H['ankle_height']),
  '| `limbs.py` line %d, `walk.py` | place of the foot at rest | straight below the joint | **wrist %.3f m behind the shoulder joint, ankle %.3f m behind the hip joint** (first value of `link_angles`): knee %.1f, elbow %.1f degrees. Straight below them it would be %.1f and %.1f |'%(line(LI,'link_angles(0, z - height'),-F['wrist_x_minus_shoulder_x'],-H['ankle_x_minus_hip_x'],h0,f0,TRY['hind']['inside_angle_if_the_foot_stood_straight_below_deg'],TRY['fore']['inside_angle_if_the_foot_stood_straight_below_deg']),
  '| `limbs.py` line %d | limits of knee and elbow, counted from rest | hind (-0.50, 1.6), fore (-1.5, 0.50) rad | knee 60 to 175 and elbow 60 to 170 degrees inside angle: **hind (-%s, %s), fore (-%s, %s) rad** |'%(line(LI,'limit = (-1.5, 0.50)'),rad3(175-h0),rad3(h0-60),rad3(f0-60),rad3(170-f0)),
  '| `axial.py` lines %d to %d | TRUNK, NECK, SKULL, DENTARY, TAIL | see file | **tables below**; line %d joins the lists with fixed x limits (-1.30, 1.17, 1.685) and a fixed span: with these tables simply TAIL + TRUNK + NECK + SKULL |'%(line(AX,'TRUNK = ['),line(AX,'def _vec')-3,line(AX,'body_stations = [')),
  '| `axial.py` line %d | joint of the neck | (1.058, 0, 0.956) | **(%.3f, 0, %.3f)**, between %s |'%(line(AX,'neck_origin = np.array'),J['neck']['pivot'][0],J['neck']['pivot'][2],J['neck']['between']),
  '| `axial.py` lines %d to %d | joints of the tail (x, z) | (-1.195, 1.46) (-1.860, 1.31) (-2.623, 1.24) (-3.121, 1.24) | **%s**, between %s |'%(line(AX,'(-1.195, 1.46'),line(AX,'(-3.121, 1.24'),' '.join('(%.3f, %.3f)'%(J['tail_%d'%i]['pivot'][0],J['tail_%d'%i]['pivot'][2]) for i in range(1,5)),', '.join(J['tail_%d'%i]['between'] for i in range(1,5))),
  '| `axial.py` lines %d and %d | sites snout and tail_tip | (2.060, 0, 0.677) and (-3.730, 0, 1.275) | **(%.3f, 0, %.3f) and (%.3f, 0, %.3f)** |'%(line(AX,'"snout"'),line(AX,'"tail_tip"'),T['tips']['beak tip with horn'][0],T['tips']['beak tip with horn'][2],T['tips']['tail tip'][0],T['tips']['tail tip'][2]),
  '| `axial.py` lines %d to %d | the 19 plates | (x, width, height) and one common shape | **table below, outlines `plate_NN_side` of evidence.json** |'%(line(AX,'plates = ['),line(AX,'(-2.492, 0.175, 0.150)')+1),
  '| `axial.py` line %d | spikes (x, dx, dy, dz) | (-3.095, -0.135, 0.251, 0.236) and (-3.360, -0.178, 0.242, 0.213) | **%s and %s**, bases at y %.3f, z %.3f and y %.3f, z %.3f; all on tail_4 |'%(line(AX,'for pair, (x, dx, dy, dz)'),spk('left front'),spk('left rear'),sp['left front']['base'][1],sp['left front']['base'][2],sp['left rear']['base'][1],sp['left rear']['base'][2]),
  '| `axial.py` lines %d to %d, %d, %d | masses of torso, neck, skull, tail (kg) | 1,123 (with 30 of armour); 29; 19; 115, 48, 17, 5 | **%.0f; %.1f; %.1f; %.1f, %.1f, %.1f, %.1f** |'%(line(AX,'"pelvis"'),line(AX,'"chest"'),line(AX,'_proxy(neck, "neck"'),line(AX,'_proxy(neck, "skull"'),tm['torso'],tm['neck'],tm['skull'],*[tm['tail_%d'%i] for i in range(1,5)]),
  '| `limbs.py` line %d | masses of a limb (kg) | fore 16, 6, 3; hind 54, 17, 6 | **fore %.1f, %.1f, %.1f; hind %.1f, %.1f, %.1f** |'%(line(LI,'masses = (16, 6, 3)'),tm['each upper arm'],tm['each forearm'],tm['each hand'],tm['each thigh'],tm['each shank'],tm['each foot']),
  '| `limbs.py` line %d | skin of the legs, soles | generic rings | **rings below**; soles %d x %d mm behind, %d x %d mm in front |'%(line(LI,'def _outline'),R['feet_on_the_ground']['hind']['length_mm'],R['feet_on_the_ground']['hind']['width_mm'],R['feet_on_the_ground']['fore']['length_mm'],R['feet_on_the_ground']['fore']['width_mm']),'')
body=T['body']['rows']; el=TRY['ellipse_area_against_true_area_percent']; hi=max(el.items(),key=lambda q:q[1])
w('### Trunk, neck, tail, head','',
  'Columns: x, half width, bottom, top (the form of `axial.py`), then height of the widest place, exponent below and above it. A direct paste needs the first four columns only: `_profile` hands back as many values as the table has columns, and its callers expect three. The builder of the model draws ellipses about the middle height. With them the volume of trunk, neck and tail comes out nearly right (%.2f instead of %.2f m3), but the shape does not: sections up to %d %% too large (x %s) and the half width up to %d mm off, because the back is a roof and the hip blades are a shelf. Better: two halves of superellipses that meet at the widest place, half width(t) = half_width (1 - t^n)^(1/n), t = distance from the widest place divided by the distance to bottom or top. That stays within 30 mm everywhere except at the hips and the shoulders (x -0.82 to 0.04, 0.40 to 0.88: up to %d mm); there take `half_widths` of `recommendation.body_stations`. Head: exponent 3.2, about the middle height.'%(TRY['trunk_neck_tail_ellipses_m3'],TRY['trunk_neck_tail_true_areas_m3'],hi[1],hi[0],TRY['plain_ellipse_worst_half_width_mm'],max(r[8] for r in body)),'','```python')
for n in('TAIL','TRUNK','NECK'): w(*block(n,[tup(r[:5])[:-1]+', %.2f, %.2f)'%(r[5],r[6]) for r in body if r[9]==n],2))
for n,k in(('SKULL','skull'),('DENTARY','dentary')): w(*block(n,[tup(r) for r in T[k]['rows']],4))
w('```','','SKULL: %s. DENTARY: %s.'%(T['skull']['how'],T['dentary']['how']),'')
w('### Legs','','%s: z, half length (front to back), half width (side to side), offset of the middle from the joint line in x and y. All in metres.'%T['leg_rings']['how'],'','```python')
for n,k in(('HIND_RINGS','hind'),('FORE_RINGS','fore')): w(*block(n,['(%.3f, %.3f, %.3f, %.3f, %.3f)'%(r[0],r[5],r[6],r[3],r[4]) for r in T['leg_rings'][k]],3))
w('```','')
def units(p,l,sd): c,s,cl,sl=math.cos(rad(p)),math.sin(rad(p)),math.cos(rad(l)),math.sin(rad(l)); return np.array([c,0,s]),np.array([-s*cl,sd*sl,c*cl])
w('### Plates','','`base` = middle of the lowest edge of the bone, model axes. Direction along the foot = (cos p, 0, sin p); direction upward = (-sin p cos l, side sin l, cos p cos l), with pitch p, lean l, side +1 left, -1 right. Outline point (x, y in mm) of `plate_NN_side`: base + x/1000 along + y/1000 upward. The bases already stand 5 to 10 mm farther out than in the mount so that nothing touches: do not move them again. Even numbers left, odd right, as plate 13 stands in the mount (the model has it the other way round; a mirror image is as good). The longer slope and the overhang point to the rear. Number 14 was never found (chosen).','',
  '| no. | body | side | over | base x, y, z (m) | pitch p | lean l | length x height, bone (mm) | in the skin (mm) | thickness base, middle, top (mm) | height with horn (mm) |','|---|---|---|---|---|---|---|---|---|---|---|')
RP={q['number']:q for q in R['plates']['rows']}
for q in T['plates']:
    n=q['number']; p,l,sd=RP[n]['base_line_pitch_deg'],q['lean_outward_deg'],1 if q['side']=='left' else -1; a,b=units(p,l,sd); d=max(np.abs(a-q['forward_unit']).max(),np.abs(b-q['up_unit']).max()); assert d<.012,(n,d)
    w('| %d | %s | %s | %s | %.3f, %.3f, %.3f | %s | %s | %d x %d | %d | %s | %d |'%(n,q['body'],q['side'],q['vertebra'],*q['base'],num(p),num(l),q['width_mm'],q['height_mm'],q['depth_in_the_skin_mm'],', '.join(str(v) for v in q['thickness_mm_base_middle_top']),q['height_with_horn_mm']))
w('','The model may keep the plain bone sizes. If the horn is drawn, use `plate_NN_living_horn`: 8 to %d mm higher, 4 to 15 mm wider in front and behind, 3 to 4 mm thicker on each face (chosen).'%max(q['height_with_horn_mm']-q['height_mm'] for q in T['plates']),'')
w('### Masses at 1,560 kg','','Volumes of the body above, cut at the new joints, times the published densities (neck 800, trunk 850, everything else 1,000 kg/m3, plates and spikes 2,000), times one common factor of %.4f. Before the factor: %.0f kg. The centre of mass then lies %.3f m ahead of the hip joints and %.3f m below them. Published for this skeleton: 0.381 and 0.428 ahead, 0.134 and 0.178 below (D25; two models). The model may also be brought to 1,680 kg, the sum of the published parts.'%(T['masses']['factor_to_1560'],T['masses']['total_kg'],T['masses']['centre_ahead_of_the_hip_joints'],T['masses']['centre_below_the_hip_joints']),'',
  '| body | mass (kg) | of it plates and spikes (kg) | centre x, y, z (m, model axes) | published part at 1,560 kg |','|---|---|---|---|---|')
k=T['masses']['factor_to_1560']
for q in T['masses']['rows']: w('| %s | %.1f | %s | %.3f, %.3f, %.3f | %s |'%(q['body'],q['mass_at_1560_kg'],num(round(q['plates_and_spikes_kg']*k,1)),q['centre_model_x'],q['centre_y'],q['centre_z'],num(q['published_at_1560_kg'])))
old=T['masses']['with_the_joints_of_the_present_model_at_1560_kg']; vis=T['masses']['limb_parts_outside_the_trunk_at_1560_kg']
w('','The thigh and the upper arm count here with the muscle up to their joints inside the trunk; only %.1f and %.1f kg of them lie outside the trunk. The published parts are cut elsewhere: neck %s kg without the shoulders, thigh %s kg with all muscle from the hip blade. The published tail of %.0f kg (at 1,560) begins at the hips; behind the new first joint lie %.0f kg. Cut at the joints of the PRESENT model the new body gives tail %.0f, trunk %.0f, neck and head %.0f kg: the present 185, 1,123 and 48 fit.'%(vis['each thigh'],vis['each upper arm'],num(next(q for q in T['masses']['rows'] if q['body']=='neck')['published_at_1560_kg']),num(next(q for q in T['masses']['rows'] if q['body']=='each thigh')['published_at_1560_kg']),next(q[1] for q in R['masses']['rows'] if q[0]=='tail')*1560/R['masses']['total_kg'],sum(tm['tail_%d'%i] for i in range(1,5)),old['tail'],old['torso'],old['neck and head']),'')
W={q['what']:q for q in R['walk']['summary']}
w('## Open points, not proportions','',
  '- **Walk.** %s m a stride in %s s is slow and short for a living animal: %s m (%s) in %s s, %s m/s (estimated from tracks and from living heavy animals). Order of the feet and share of the stride on the ground are right. It is a matter of control: name it, do not change it with the body.'%(m('stride'),m('time for a stride'),num(W['stride']['value']),rng('stride'),num(W['time for a stride']['value']),num(W['speed']['value'])),
  '- **Feet point straight ahead** in the model and its legs bend in one upright plane. In the evidence hands and feet turn 20 degrees outward (10 to 35, chosen) and the knee stands %.0f mm farther out than the hip joint. Say so in the text of the model.'%(1000*(R['joints']['knee_L'][1]-R['joints']['hip_L'][1])),
  '- **Range of neck and tail.** One joint of 16.6 degrees and four of 12 are enough for the walk, not for a strike or for looking back (evidence, chosen: %s and %s degrees to each side over all joints).'%(e('neck, all joints'),e('tail, all joints')),
  '- **Plate 14.** 18 plates were found. Maidment et al. 2015 infer a nineteenth from a gap, Galton 2020 holds the 18 for the whole series. Keep 19 and say that number 14 is a choice.',
  '- Springs of neck and tail follow the new masses and lengths; no evidence sets them.','')
w('## All rows','')
g=None
for q in ROWS:
    if q['group']!=g:
        if g is not None: w('')
        g=q['group']; w('### '+g,'','| quantity | unit | model | evidence | range | label | difference | verdict | what to change | source |','|---|---|---|---|---|---|---|---|---|---|')
    dp=q['difference_percent']; dif='%+d %%'%dp if dp is not None else '%+.3f %s'%(q['difference'],q['unit'])
    if q['unit']=='deg' and q['model']==0: dif='%+d deg'%q['difference']
    w('| %s | %s | %s | %s | %s to %s | %s | %s | **%s** | %s | %s |'%(q['quantity'],q['unit'] or 'share',num(q['model']),num(q['evidence']),num(q['range'][0]),num(q['range'][1]),q['status'],dif,q['verdict'],q['what_to_change'],q['source']))
def cite(f,text,nth=1): return line(f,text,nth)
RM=MODEL+'README.md'; TS=REPO+'environments/shared/tests/test_stegosaurus_reference.py'; FO=WEB+'docs/fossil-record/stegosaurus_stenops.md'; TX=WEB+'src/pages/animals/stegosaurus.tsx'; SO=WEB+'static/img/animals/SOURCES.md'; MD=WEB+'src/data/modelDimensions.generated.json'
w('','## Texts and tests that repeat the old numbers','',
  '- `examples/stegosaurus_stenops/README.md` line %d and line %d: 5.79 m becomes 5.70 m; line %d: the head is then 6.6 %% of the length.'%(cite(RM,'5.79 m MuJoCo'),cite(RM,'| Snout to tail tip'),cite(RM,'| Head |')),
  '- Same file, lines %d and %d: 0.450 / 0.312 and 0.868 / 0.498 m are lengths of whole bones (humerus, radius, femur, tibia) and right as such. As distances between joints they are wrong: 0.355 / 0.385 and 0.767 / 0.520 m.'%(cite(RM,'| Humerus / radius'),cite(RM,'| Femur / tibia')),
  '- Same file, line %d: joint heights 0.95 / 1.49 m become 0.842 / 1.480 m. Line %d: "tallest nominal blade 0.785 m" becomes 0.616 m; 0.785 m is the greatest slanting measure of plate 13 in Table 4. Line %d: soles become 0.195 x 0.290 and 0.330 x 0.297 m.'%(cite(RM,'| Shoulder / hip joint height'),cite(RM,'| Armour |'),cite(RM,'| Forefoot / hindfoot')),
  '- Same file, line %d: "roughly four-fifths of the standing load on the hindlimbs" comes from an older reconstruction (Mallison 2014). For this skeleton 61 to 70 %% follow from Dempsey et al. 2025. Lines %d to %d are measured results of the old body.'%(cite(RM,'four-fifths'),cite(RM,'| Standing balance'),cite(RM,'| Joint and surface checks')),
  '- `environments/shared/tests/test_stegosaurus_reference.py` line %d locks 0.450, 0.312, 0.868, 0.498. Its other tests hold with the new numbers: length between 5.5 and 6.0 m, plates in order from front to rear, sides alternating, 19 plates, 4 spikes, a broader fore sole and a longer hind sole. Ratio of the soles %.2f: the limit of 0.50 in line %d must become 0.65.'%(cite(TS,'(0.868, 0.498)'),R['feet_on_the_ground']['fore']['length_mm']/R['feet_on_the_ground']['hind']['length_mm'],cite(TS,'< 0.50')),
  '- `validation.json`, `anatomy.jpg`, `gait.png` and every film belong to the old body.',
  '- `/home/user/website/docs/fossil-record/stegosaurus_stenops.md` line %d: 5.79 m. Line %d ("Eighteen plates and four tail spikes were found in place"): plate 15 lay about 2 m from the tail (Galton 2020, p. 333); one sentence about his 18 would be fair.'%(cite(FO,'5.79 m'),cite(FO,'Eighteen plates')),
  '- `/home/user/website/src/pages/animals/stegosaurus.tsx` line %d (5.79 m) and lines %d to %d (0.25 m/s, 0.46 m, 80.5 %%). `src/data/modelDimensions.generated.json` line %d and `static/img/animals/SOURCES.md` line %d must be made again with the new body.'%(cite(TX,'5.79 m'),cite(TX,'Walking speed'),cite(TX,'Weight on hindfeet'),cite(MD,'stegosaurus_stenops-anatomical'),cite(SO,'Stegosaurus')),'')
A=lambda k: R['feet_on_the_ground'][k]['length_mm']*R['feet_on_the_ground'][k]['width_mm']; assert abs(A('fore')/A('hind')-.58)<.006,A('fore')/A('hind')
w('## Not worth changing','',
  '- total length by itself: 5.70 or 5.79 m, both inside 5.5 to 6.0. It follows from neck, trunk and tail',
  '- the height of the hip joints: 1.48 or 1.49 m',
  '- the weight: 1,560 kg is published for this individual (Brassey et al. 2015); 1,680 kg follows from the newer study',
  '- the length of the head and of the front spikes, the width of the neck',
  '- the distance between the shoulder joints (0.51 against 0.56, range 0.46 to 0.60), as long as the chest is not made narrower',
  '- the width of the trunk over the ribs and at the hip joints',
  '- a horn cover on the plates: %d to %d mm beyond the tips of the bones, not known from any stegosaur'%(min(q['horn_beyond_bone_mm']['apex'] for q in R['plates']['rows']),max(q['horn_beyond_bone_mm']['apex'] for q in R['plates']['rows'])),
  '- rhythm and order of the walk',
  '- which side the odd plates stand on, unless the plates are built anew anyway',
  '- skin and colours: nothing is known for this animal')
s='\n'.join(L)+'\n'; open(B+'MODEL_COMPARISON.md','w').write(s); print(len(L),'lines',len(s)//1024,'KB')

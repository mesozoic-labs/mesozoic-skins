"""The training model of the main project against the pack. rows(E) gives the comparison as a list; the model was measured with mujoco."""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack']
from geo import *
MODEL='/home/user/mesozoic-labs/stego/examples/stegosaurus_stenops'
# plates of the model: x of the middle in model axes, length, height
MP=[(1.548,.10,.095),(1.392,.13,.115),(1.214,.17,.155),(1.039,.21,.216),(.857,.26,.274),(.678,.30,.332),(.481,.34,.386),(.278,.39,.448),(.059,.42,.500),(-.167,.46,.545),(-.397,.49,.575),(-.640,.52,.639),(-.889,.53,.785),(-1.161,.49,.559),(-1.416,.43,.488),(-1.698,.38,.408),(-1.985,.31,.305),(-2.242,.245,.222),(-2.492,.175,.150)]
def SRC(g,w):
    """source of the evidence of a row that names none itself"""
    if g=='Size and posture': return 'M15 M15-S1' if 'length' in w else 'M15-S1 ML10' if 'angle' in w or 'knee' in w or 'elbow' in w else 'M15-S1'
    if g=='Distances between joints': return 'M15-S1'
    if g=='Trunk without plates': return 'M15-S1 ML11 D25 B15' if 'volume' in w else 'M15-S1 ML11 D25'
    if g=='Tail and neck': return 'M15-S1 C98' if 'ground' in w and 'tail' in w else 'M15-S1 ML11' if 'width' in w or 'height' in w else 'M15-S1'
    if g=='Head': return 'L16 M15-S1'
    if g=='Plates (bone)': return 'M15 M15-S1 GA20'
    if g=='Spikes (bone)': return 'M15-S1 C98 GA20'
    if g=='Legs and feet': return 'M15-S1 Guillaume2022 Castanera2024 Mateus2011' if 'sole' in w or 'feet' in w else 'M15-S1'
    if g=='Walk': return 'Castanera2024 hutchinson2006 dePolo2020'
    if g=='Joint limits': return 'ML11 C98' if 'tail' in w else 'ML11'
    return ''
def rows(E):
    R=E['recommendation']; J={k:np.array(v,float) for k,v in R['joints'].items()}; S={q['x']:q for q in R['body_stations']['rows']}; M=json.load(open(B+'work_check/model_measured.json')); pr=np.array(M['profile'],float); out=[]
    m=lambda x,k: float(np.interp(x,pr[:,0],pr[:,k])); A=Animal(E)
    def add(group,what,model,ev,lo,hi,unit,status,change,source='',nd=3,far=None,simple=False):
        model,ev=float(model),float(ev); d=100*(model-ev)/abs(ev) if ev and far is None else None; w=0.01*abs(ev) if ev else 0; beyond=max(lo-model,model-hi,0); beyond=0 if beyond<=w else beyond; v='fits' if beyond==0 else 'off' if beyond<=(.10*abs(ev) if far is None else far) else 'clearly wrong'; v='off' if simple and v!='fits' else v
        out.append(dict(group=group,quantity=what,unit=unit,model=round(model,nd),evidence=round(ev,nd),range=[round(lo,nd),round(hi,nd)],status=status,difference=round(round(model,nd)-round(ev,nd),nd),difference_percent=None if d is None else round(d),verdict=v,what_to_change=change,source=source or SRC(group,what)))
    d=lambda a,b: float(np.linalg.norm(J[a+'_L']-J[b+'_L'])); L=R['size']['rows']; sz=lambda t: next(q for q in L if q['what'].startswith(t))
    g='Size and posture'
    add(g,'total length, level, beak to tail tip',5.79,sz('length from beak')['value'],5.5,6.0,'m','estimated','keep')
    add(g,'hip joints above the ground',1.49,J['hip_L'][2],1.45,1.51,'m','estimated','1.48; keep if easier')
    add(g,'shoulder joints above the ground',.95,J['shoulder_L'][2],.76,.90,'m','estimated','0.842')
    add(g,'shoulder joints ahead of the hip joints',1.42,J['shoulder_L'][0],1.27,1.42,'m','estimated','1.34')
    add(g,'distance between the two hip joints',.60,2*J['hip_L'][1],.50,.54,'m','estimated','0.518')
    add(g,'distance between the two shoulder joints',.51,2*J['shoulder_L'][1],.46,.60,'m','estimated','0.56, together with the wider chest')
    add(g,'knee, inside angle at rest',133.1,165,160,172,'deg','estimated','follows from the joint spacings and the place of the ankle; straighten',nd=0)
    add(g,'elbow, inside angle at rest',148.3,135,110,145,'deg','estimated','follows; bend a little more',nd=0)
    add(g,'knee ahead of the hip joint',.25,J['knee_L'][0],0,.10,'m','estimated','0.05: 0.25 makes a crouched leg')
    add(g,'elbow behind the shoulder joint',.101,J['shoulder_L'][0]-J['elbow_L'][0],.16,.25,'m','estimated','0.207: the upper arm slopes 36 degrees back')
    add(g,'ankles beside the midline',.30,J['ankle_L'][1],.21,.29,'m','estimated','follows from the narrower hips'); add(g,'wrists beside the midline',.255,J['wrist_L'][1],.25,.31,'m','estimated','keep')
    g='Distances between joints'
    add(g,'hip joint to knee joint',.868,d('hip','knee'),.75,.78,'m','measured','0.767: 0.868 is the whole thigh bone','M15-S1, M15 Table 3')
    add(g,'knee joint to ankle joint',.498,d('knee','ankle'),.515,.537,'m','measured','0.520: 0.498 is the shin bone without the ankle bones','M15-S1, M15 Table 3')
    add(g,'shoulder joint to elbow joint',.450,d('shoulder','elbow'),.345,.365,'m','measured','0.355: 0.450 is the whole upper arm bone','M15-S1, M15 Table 3')
    add(g,'elbow joint to wrist joint',.312,d('elbow','wrist'),.375,.395,'m','measured','0.3845: 0.312 is the radius alone','M15-S1, M15 Table 3',nd=4)
    add(g,'ankle joint above the ground',.228,J['ankle_L'][2],.18,.21,'m','estimated','0.205'); add(g,'wrist joint above the ground',.216,J['wrist_L'][2],.155,.18,'m','estimated','0.175')
    g='Trunk without plates'
    add(g,'highest place of the back',2.010,sz('highest place of the back')['value'],1.86,1.92,'m','estimated','1.895 at x -0.20 (model -0.82); the tops of the spines reach 1.877 m')
    add(g,'lowest place of the belly',.580,sz('lowest place of the belly')['value'],.62,.80,'m','chosen','0.70 between the elbows, rising to 0.81 at the hip blades and 0.97 at the hip joints')
    add(g,'greatest width, over the front corners of the hip blades',1.010,sz('greatest width')['value'],1.28,1.36,'m','estimated','1.32 half a metre in front of the hip joints: the shelf is missing','M15, M15-S1')
    for x,t,r in((-.2,'behind the hip joints (x -0.20)',.08),(.05,'at the hip joints (x 0.05)',.08),(.5,'at the front corners of the hip blades (x 0.50)',.08),(.95,'over the ribs (x 0.95)',.08),(1.25,'at the shoulders (x 1.25)',.08)):
        h=S[x]['top']-S[x]['bottom']; add(g,'depth of the trunk '+t,m(x,1)-m(x,2),h,h*(1-r),h*(1+r),'m','chosen' if x>0 else 'estimated','from the table of sections'); w=2*S[x]['half_width']; add(g,'width of the trunk '+t,2*m(x,3),w,w*.95,w*1.05,'m','estimated','from the table of sections')
    add(g,'volume of the whole body without plates',1.987,1.81,1.60,2.05,'m3','estimated','follows',nd=2)
    g='Tail and neck'
    for x in(-.6,-1.,-1.6,-2.2):
        w=2*S[x]['half_width']; add(g,'width of the tail at x %.1f'%x,2*m(x,3),w,w*.88,w*1.12,'m','estimated','slimmer; from the table of sections'); h=S[x]['top']-S[x]['bottom']; add(g,'height of the tail at x %.1f'%x,m(x,1)-m(x,2),h,h*.9,h*1.1,'m','estimated','from the table of sections')
    t=A.C['Cd15']; c=float(np.interp(-1.24,[A.C['Cd%d'%k][0] for k in range(46,0,-1)],[A.C['Cd%d'%k][2] for k in range(46,0,-1)])); add(g,'middle of the tail above the ground at x -1.24',1.31,c,1.50,1.72,'m','chosen','raise by 0.3 m: the tail leaves the hips level')
    add(g,'tail tip above the ground',1.275,1.529,1.3,1.9,'m','chosen','1.53'); add(g,'tail tip behind the hip joints',3.11,2.885,2.80,2.95,'m','estimated','2.885'); 
    nb=next(q for q in R['small_rig']['rows'] if q['body']=='cervicals_1')['pivot']; add(g,'joint at the root of the neck ahead of the hip joints',1.678,nb[0],1.40,1.51,'m','estimated','1.455, between C13 and D1'); add(g,'joint at the root of the neck above the ground',.956,nb[2],1.10,1.24,'m','estimated','1.168')
    for x in(1.86,2.15): w=2*S[x]['half_width']; add(g,'width of the neck at x %.2f'%x,2*m(x,3),w,w*.88,w*1.12,'m','estimated','keep')
    g='Head'
    add(g,'length, bone to the tip of the beak (the horn adds 6 to 12 mm)',.375,.375,.37,.39,'m','measured','keep','L16, M15-S1'); add(g,'greatest width with skin',.212,2*max(q['half_width'] for q in R['head']['stations']['rows']),.176,.196,'m','estimated','0.184')
    add(g,'beak tip ahead of the hip joints',2.68,2.815,2.70,2.85,'m','estimated','2.815 with horn'); add(g,'beak tip above the ground at rest',.677,1.085,.6,1.3,'m','chosen','inside the range, but 0.68 is a feeding pose; 1.085 for a relaxed stand')
    g='Weight and balance'
    add(g,'weight',1560,1680,1560,2120,'kg','estimated','keep: published for this individual (B15)','B15, D25',nd=0); add(g,'centre of mass ahead of the hip joints',.282,.40,.38,.43,'m','estimated','0.38 to 0.43','D25',nd=3); add(g,'centre of mass below the hip joints',.26,.18,.13,.25,'m','estimated','0.13 to 0.25: published 0.134 and 0.178, own outline with the published densities 0.23','D25',nd=2)
    add(g,'share of the weight on the hind feet at rest',80.5,67,61,70,'%','estimated','61 to 70 per cent. Four fifths belongs to an older model of a mount put together from several animals (ML14)','D25',nd=1)
    import modeltables; mt=modeltables.masses(E); old=mt['with_the_joints_of_the_present_model_at_1560_kg']; mr={q['body']:q['mass_at_1560_kg'] for q in mt['rows']}; vis=mt['limb_parts_outside_the_trunk_at_1560_kg']; k=1560/R['masses']['total_kg']; pub={q[0]:q[1]*k for q in R['masses']['rows']}
    cut='body of the pack cut at the joints of the present model, published densities, total 1,560 kg'
    add(g,'mass of neck and head, ahead of the present neck joint',48,old['neck and head'],old['neck and head']*.85,old['neck and head']*1.15,'kg','estimated','fits; moves with the new joint, see the ready table',cut,nd=0)
    add(g,'mass of the trunk between the present joints',1123,old['torso'],old['torso']*.9,old['torso']*1.1,'kg','estimated','fits; see the ready table',cut,nd=0)
    add(g,'mass of the tail with plates and spikes, behind the present tail joint',185,old['tail'],old['tail']*.85,old['tail']*1.15,'kg','estimated','fits. The published 249 kg count the tail from the hips on; the first joint of the model lies 0.58 m farther back',cut,nd=0)
    add(g,'mass of the head alone',19,mr['skull'],5.3,7.5,'kg','estimated','6 kg; the other 13 kg belong to the neck','D25',nd=0); ps=sum(q['plates_and_spikes_kg'] for q in mt['rows'])*mt['factor_to_1560']
    add(g,'mass of all plates and spikes',35,ps,34,97.1*k,'kg','estimated','fits: 34 kg is the bone alone (Brassey et al. 2015), %.0f the free part with horn, %.0f the published model of 2025'%(ps,97.1*k),'B15 D25',nd=0)
    hl=sum(mr['each '+n] for n in('thigh','shank','foot')); fl=sum(mr['each '+n] for n in('upper arm','forearm','hand')); hp=sum(pub['each '+n] for n in('thigh','shank','foot')); fp=sum(pub['each '+n] for n in('upper arm','forearm','hand')); hv=sum(vis['each '+n] for n in('thigh','shank','foot')); fv=sum(vis['each '+n] for n in('upper arm','forearm','hand'))
    add(g,'mass of each hind limb',77,hl,min(hv,hl,hp),max(hv,hl,hp),'kg','estimated','a matter of where the thigh ends: %.0f kg outside the trunk, %.0f with the muscle up to the hip joint, %.0f published'%(hv,hl,hp),'D25',nd=0)
    add(g,'mass of each fore limb',25,fl,min(fv,fl,fp),max(fv,fl,fp),'kg','estimated','a third too light: %.0f kg outside the trunk, %.0f with the shoulder muscle, %.0f published'%(fv,fl,fp),'D25',nd=0)
    g='Plates (bone)'
    for (x,w,h),p in zip(MP,R['plates']['rows']):
        n=p['number']; O=A.outline(p['bone_outline']); mid=p['skin_middle'][0]; st='chosen' if n==14 else 'estimated'; s2='chosen' if n==14 else 'measured'
        add(g,'plate %d, place along the back (x)'%n,x+.62,mid,mid-.10,mid+.10,'m',st,'model x %.3f'%(mid-.62),far=.15); add(g,'plate %d, height'%n,h,p['bone_height_mm']/1000,p['bone_height_mm']/1000*.97-.003,p['bone_height_mm']/1000*1.03+.003,'m',s2,'%.3f'%(p['bone_height_mm']/1000),'M15, M15-S1'); add(g,'plate %d, length'%n,w,p['bone_length_mm']/1000,p['bone_length_mm']/1000*.97-.003,p['bone_length_mm']/1000*1.03+.003,'m',s2,'%.3f'%(p['bone_length_mm']/1000),'M15, M15-S1')
    P={q['number']:q for q in R['plates']['rows']}; add(g,'highest place of the animal, bone of plate 13',2.729,P[13]['highest_point_bone'][2],2.30,2.45,'m','estimated','2.38'); add(g,'thickness of plate 13 in its lower half',.087,P[13]['bone_thickness_mm_base_middle_top'][0]/1000,.012,.030,'m','measured','17 mm at the base, 12 in the middle, 6 near the top; with horn 23, 20, 14','M15-S1'); add(g,'thickness of plate 10 in its lower half',.076,P[10]['bone_thickness_mm_base_middle_top'][0]/1000,.020,.032,'m','measured','28 mm at the base, 14 in the middle, 10 near the top','M15, M15-S1')
    g='Spikes (bone)'
    sp={q['name']:q for q in R['spikes']['rows']}; F,H=sp['left front'],sp['left rear']
    add(g,'front pair, base (x)',-2.485,F['base'][0],-2.46,-2.36,'m','estimated','model x %.3f'%(F['base'][0]-.62),far=.15); add(g,'front pair, length',.371,F['bone_length_mm']/1000,.370,.385,'m','measured','keep','M15 Table 5'); add(g,'front pair, rise above level',40,F['rise_deg'],20,30,'deg','estimated','25','C98, M15-S1',nd=0); add(g,'front pair, outward from the tail, seen from above',62,F['outward_from_the_tail_deg'],50,72,'deg','estimated','57','C98, M15-S1',nd=0)
    add(g,'rear pair, base (x)',-2.751,H['base'][0],-2.65,-2.55,'m','estimated','model x %.3f'%(H['base'][0]-.62),far=.15); add(g,'rear pair, length',.370,H['bone_length_mm']/1000,.340,.356,'m','measured','0.348','M15 Table 5'); add(g,'rear pair, rise above level',35,H['rise_deg'],23,33,'deg','estimated','28','C98, M15-S1',nd=0); add(g,'rear pair, outward from the tail, seen from above',54,H['outward_from_the_tail_deg'],31,45,'deg','estimated','41','C98, M15-S1',nd=0)
    g='Legs and feet'
    LM={('hind',.72):(.246,.225),('hind',.40):(.176,.175),('hind',.22):(.164,.171),('fore',.72):(.210,.176),('fore',.38):(.152,.139),('fore',.19):(.123,.135)}
    for (k,z),(a,b) in LM.items():
        q=min(R['limb_slices'][k+'_left'],key=lambda q:abs(q['z']-z)); fa,fb=q['x_front']-q['x_rear'],q['y_outer']-q['y_inner']; add(g,'%s leg at z %.2f, front to back'%(k,z),a,fa,fa*.88,fa*1.12,'m','estimated','%.3f'%fa); add(g,'%s leg at z %.2f, side to side'%(k,z),b,fb,fb*.88,fb*1.12,'m','estimated','%.3f'%fb)
    f=R['feet_on_the_ground']; add(g,'hind sole, length',.389,f['hind']['length_mm']/1000,.30,.38,'m','estimated','0.330'); add(g,'hind sole, width',.271,f['hind']['width_mm']/1000,.25,.30,'m','estimated','0.297'); add(g,'fore sole, length',.174,f['fore']['length_mm']/1000,.177,.205,'m','estimated','0.195'); add(g,'fore sole, width',.254,f['fore']['width_mm']/1000,.24,.30,'m','estimated','0.290')
    add(g,'feet turned outward',0,20,10,35,'deg','chosen','a simplification of the model; say so in its text',nd=0,simple=True)
    g='Walk'
    w={q['what']:q for q in R['walk']['summary']}; add(g,'stride',.46,w['stride']['value'],1.05,1.30,'m','estimated','the walk is a matter of control, not of proportion: name it as an open point',nd=2,simple=True); add(g,'time for a stride',1.85,w['time for a stride']['value'],1.8,2.6,'s','estimated','keep',nd=2); add(g,'speed',.249,w['speed']['value'],.45,.75,'m/s','estimated','as the stride',nd=3,simple=True); add(g,'share of the stride on the ground',.77,.74,.68,.78,'','estimated','keep',nd=2)
    g='Joint limits'
    T=R['small_rig']['totals']; add(g,'tail, all joints together, to each side',48,T['tail']['sideways each way'],85,187,'deg','chosen','four joints of 12 degrees; enough for the walk, not for a strike',nd=1,simple=True); add(g,'neck, all joints together, to each side',16.6,T['neck']['sideways each way'],70,91,'deg','chosen','one joint; enough for the walk',nd=1,simple=True); add(g,'knee, smallest bend from straight',5,5,5,15,'deg','estimated','stop at 5 degrees from straight, or the straighter leg snaps through',nd=0)
    out.pop()   # the present stop of the knee was not measured from straight
    return out
RULE={'fits':'inside the range of the evidence (1 per cent tolerance)','off':'outside it by up to 10 per cent of the value (places of plates and spikes: up to 0.15 m)','clearly wrong':'outside it by more','simplifications':'stride, speed, ranges of neck and tail and the direction of the feet are matters of control or simplifications of the model, no proportions: never more than off'}
def block(E):
    r=rows(E); import collections
    return dict(model=MODEL,axes='x of the model = x of this file - 0.62 (hip joints of the model at x -0.62); y and z are the same',how='the model was measured with mujoco (model.xml) and read in its source tables axial.py, limbs.py, walk.py; unchanged since 24 December 2026',verdict_rule=RULE,what_the_ranges_are='published or measured ranges where they exist; else 8 per cent on depths of the trunk (gut and its fill are unknown), 5 per cent on its widths (ribs and hip blades set them), 12 per cent on the flesh of tail, neck and limbs, 3 per cent plus 3 mm on plates, 0.10 m on places of plates',counts=dict(collections.Counter(q['verdict'] for q in r)),rows=r)
if __name__=='__main__':
    E=evidence(sys.argv[1] if len(sys.argv)>1 else B+'evidence.json'); r=rows(E); print(len(r))
    for q in r: print(q['group'],'|',q['quantity'],'|',q['model'],'|',q['evidence'],q['range'],q['unit'],'|',q['difference_percent'],'|',q['verdict'],'|',q['what_to_change'])
    import collections; print(collections.Counter(q['verdict'] for q in r),len(r))

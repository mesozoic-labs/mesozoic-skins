"""Part 4 of the pack, posture and motion: joint limits, walk, masses, named poses, starting values.
Numbers that follow from the geometry (places, gaps, small-rig angles) are filled in by finish()."""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack']
from lib import *; import numpy as np
from part4a import ck
# limits of the real joints. Neck joint k = Ck/Ck+1 (13 = C13/D1), tail joint k = Cdk/Cdk+1: first, last, sideways, up, down
NECK=[[1,4,6,4,4],[5,7,6,2,4],[8,13,6,1,7]]; BACK=[[1,13,2,2,3]]; TAIL=[[1,5,1.5,2,1.8],[6,19,2,2,1.8],[20,45,4,2,1.8]]
# named poses: rows of first joint, last joint, degrees to the left, degrees up
POSES=[
 dict(key='standing',name='standing at rest',use='recommended, first picture',status='chosen',trunk=0,neck=[[1,13,4/13,-2/13]],tail=[[1,45,-6/45,0]],skull=[4,-2],jaw=0,limbs={'lower the body by':'0.01 m','feet moved ahead (m): left hind, left fore, right hind, right fore':[.10,-.05,-.08,.10]},reason='small unevenness, so that it does not look like a mount; all feet within reach'),
 dict(key='feeding',name='feeding low',use='recommended',status='estimated',trunk=3,neck=[[1,7,0,-3],[8,13,0,-6]],tail=[[1,6,0,-.5]],skull=[0,15],jaw=12,limbs={'shoulder joint height':'0.773 m','upper arm':'47 back','forearm':'22 forward','elbow inside':111},reason='computed with the real bones. To touch the ground (beak 0.03 m): trunk 5, neck 7 and 3, skull straight, elbow 98'),
 dict(key='striking',name='tail raised to strike',use='recommended',status='estimated',trunk=1.5,neck=[[1,7,5,.6],[8,13,5,0]],tail=[[1,5,1.05,1.5],[6,13,1.4,1.5],[14,19,1.4,.7],[20,45,2.8,.7]],skull=[15,0],jaw=0,limbs={'shoulder joint height':'0.807 m','fore legs':'12 outward','upper arm':'38 back','forearm':'17 forward','elbow inside':124,'hind legs':'as in standing','body':'may move 0.04 m to the right to balance the tail'},reason='0.7 of the sideways limit = 98 degrees; a strike starts with the tail bent to one side (Mallison 2011; Carpenter 1998 draws 85 degrees). Left or right is free to choose'),
 dict(key='watching',name='head high, watching',use='recommended',status='estimated',trunk=0,neck=[[1,4,0,3],[5,7,0,2],[8,13,0,1]],tail=[],skull=[0,10],jaw=0,limbs={},reason='a little inside the limits'),
 dict(key='looking_back',name='looking back',use='optional',status='estimated',trunk=0,neck=[[1,13,6,0]],tail=[],skull=[15,0],jaw=0,limbs={},reason='neck at its sideways limit; the animal sees past its own hips'),
 dict(key='highest',name='highest reach inside the limits',use='test of the limits, not a picture',status='estimated',trunk=0,neck=[[1,4,0,4],[5,7,0,2],[8,13,0,1]],tail=[],skull=[0,15],jaw=0,limbs={},reason='neck and skull at their upper limits'),
 dict(key='neck_down',name='neck at its lower limit, skull straight',use='test of the limits, not a picture',status='estimated',trunk=0,neck=[[1,7,0,-4],[8,13,0,-7]],tail=[],skull=[0,0],jaw=0,limbs={},reason=''),
 dict(key='tail_left',name='tail at its left limit',use='test of the limits, not a picture',status='estimated',trunk=0,neck=[],tail=[[1,5,1.5,0],[6,19,2,0],[20,45,4,0]],skull=[0,0],jaw=0,limbs={},reason='right limit: the mirror image'),
 dict(key='tail_up',name='tail at its upper limit',use='test of the limits, not a picture',status='estimated',trunk=0,neck=[],tail=[[1,45,0,2]],skull=[0,0],jaw=0,limbs={},reason=''),
 dict(key='tail_down',name='tail at its lower limit',use='test of the limits, not a picture',status='estimated',trunk=0,neck=[],tail=[[1,45,0,-1.8]],skull=[0,0],jaw=0,limbs={},reason='2 per joint would push the tip into the ground')]
def piece(rows,k,i): return next((float(r[i]) for r in rows if r[0]<=k<=r[1]),0.)
def args(p): return dict(trunk=p['trunk'],neck=lambda k:(piece(p['neck'],k,2),piece(p['neck'],k,3)),tail=lambda k:(piece(p['tail'],k,2),piece(p['tail'],k,3)),skull=tuple(p['skull']))
SUM={'cervicals_6':[(1,1),(2,1),(3,1),(4,1)],'cervicals_5':[(5,1),(6,1)],'cervicals_4':[(7,1),(8,1)],'cervicals_3':[(9,1),(10,1)],'cervicals_2':[(11,1),(12,.5)],'cervicals_1':[(12,.5),(13,1)]}
TS={1:(1,2),2:(3,4),3:(5,6),4:(7,9),5:(10,12),6:(13,15),7:(16,18),8:(19,21),9:(22,26),10:(27,30),11:(31,32),12:(33,35),13:(36,38),14:(39,45)}
def rig_angles(p):
    """degrees to the left and up for each body of the small rig, and the same with the signs of the shared kit"""
    o={}; kit={}
    for b,l in SUM.items(): o[b]=[round(sum(w*piece(p['neck'],k,i) for k,w in l),1) for i in(2,3)]
    for n,(a,z) in TS.items(): o['caudals_%d'%n]=[round(sum(piece(p['tail'],k,i) for k in range(a,z+1)),1) for i in(2,3)]
    o={k:v for k,v in sorted(o.items(),key=lambda q:(q[0].split('_')[0],int(q[0].split('_')[1]))) if any(v)}
    for b,(l,u) in o.items():
        t=b.startswith('caud')
        if l: kit[b+'_yaw']=-l if t else l
        if u: kit[b+'_pitch']=u if t else -u
    if p['skull'][0]: kit['skull_yaw']=p['skull'][0]
    if p['skull'][1]: kit['skull_pitch']=-p['skull'][1]
    if p['jaw']: kit['dentary_open']=p['jaw']
    return o,kit
def build():
    M=load('movement.json')['recommendation']; o={}
    # ---- standing pose
    SP=copy.deepcopy(M['standing_pose'])
    for q in SP:
        q.update(check='confirmed',check_note='computed again from the joint table')
        if q['what']=='knee, inside angle': q['value']=165; q.update(check='corrected',check_note='164.8 from the joint table')
        if q['what']=='elbow, inside angle': q['value']=135; q.update(check='corrected',check_note='135.1 from the joint table')
        q['reason']=q['reason'].replace('with a knee of 166 deg','with a knee of 165 deg')
        if q['what'].startswith('head joint'): q['value']='1.239; 1.195; 1.089'
        if q['what'].startswith('elbow farther'): q['value']=.02; q['range']='0.02 to 0.10'; q['reason']='joint table: 0.021 m. Up to 0.06 m if the plane of the bent arm is turned 15 deg outward, between 30 deg (Maidment and Barrett 2012) and nearly 0 (Dempsey et al. 2023, tracks)'; q.update(check='corrected',check_note='0.05 did not agree with the joint table (0.301 against 0.280 m)')
        if q['what'].startswith('tail: centre'): q['value']='1.545; 1.616; 1.529'
        # one range for one thing: the two researchers gave slightly different ones
        for t,rg in (('hip joints above','1.45 to 1.51'),('shoulder joints above','0.76 to 0.90'),('shoulder joints ahead','1.27 to 1.42'),('wrist above','0.155 to 0.18'),('neck: lowest centre','atlas 0.95 to 1.50')):
            if q['what'].startswith(t): q['range']=rg; q.update(check='corrected',check_note='value computed again from the joint table; range made the same as in the size table and the joint list')
        if q['what'].startswith('shoulder joints above'): q['reason']+='; elbow at 110 degrees 0.76'
        if q['what'].startswith('ankle above'): q['status']='estimated'
        if q['what'].startswith('feet and hands turned'): q['status']='chosen'
    o['standing_pose']=ck({'rows':SP,'where_sources_disagree':M['standing_disagreements'],'status':'estimated'},'corrected','knee, elbow and the place of the elbow brought in line with the joint table; ranges made the same as in the size table')
    # ---- joint limits
    J=copy.deepcopy(M['joint_limits']); out=[]
    def new(joint,motion,limit,frm,walk,pub,status,reason,check='corrected',note='',**k): out.append(dict(joint=joint,motion=motion,limit=limit,unit='deg',counted_from=frm,used_in_the_walk=walk,published=pub,status=status,reason=reason,check=check,check_note=note,**k))
    sp='standing pose'
    for q in J:
        a,m=q['joint'],q['motion']
        if a.startswith('6 rear neck'): new('6 rear neck joints (C8/C9 to C13/D1)',m,[-7,1],sp,'+-0.2','none in numbers','chosen','the standing pose already bends them up 4 to 8 each; with the horn on, plates 6 to 9 come close at more than 1','corrected','2 up would let plates 6 and 8 cut into each other'); continue
        if a.startswith('7 front neck'):
            new('3 middle neck joints (C5/C6 to C7/C8)',m,[-4,2],sp,'+-0.2','none in numbers','chosen','plates 6 to 8 again','corrected','was 4 up'); new('4 front neck joints (atlas/axis to C4/C5)',m,[-4,4],sp,'+-0.2','none in numbers','chosen','the mount shows up to 6.9 up from straight','confirmed','free of contact'); continue
        if a.startswith('tail joints Cd1/'): new('tail joints Cd1/Cd2 to Cd5/Cd6','sideways',[-1.5,1.5],sp,'0.1','Kentrosaurus 5 to 15 per joint; drawing of Carpenter 1998 with plates about 0.9','chosen','tight joints of the tail root (Gilmore 1914); long plate feet tie the vertebrae together (Carpenter 1998)','corrected','was 2.5'); continue
        if a.startswith('tail joints Cd6/'): new('tail joints Cd6/Cd7 to Cd19/Cd20','sideways',[-2,2],sp,'0.1','as above','chosen','under the largest plates; at 4 the skin would slide 3 to 4.5 cm under the ends of their feet','corrected','was 4'); continue
        if a.startswith('tail joints Cd20'): new('tail joints Cd20/Cd21 to Cd45/Cd46','sideways',[-4,4],sp,'0.1','Kentrosaurus 5 to 15; Carpenter 1998 about 3 in the last third','chosen','the most mobile part. Sum of the whole tail 139.5 each way; as defensible: 85 (Carpenter 1998, drawn with plates) up to 187','corrected','was 5 and 4'); continue
        if a.startswith('tail joints Cd35'): continue
        if a.startswith('each tail joint'): new('each tail joint Cd1/Cd2 to Cd45/Cd46','down / up',[-1.8,2],sp,'+-0.05','Kentrosaurus: 4 down, 5 up','chosen','1.8 down leaves the tip 8 cm above the ground, 2 up lifts it to 3.2 m; twist minimal, at most 0.3 per joint','corrected','2 down put the tip into the ground'); continue
        if a=='upper arm' and 'in / out' in m: new('upper arm','in / out',[-22,30],'vertical plane','17 in, 18 out in the rig (whole limb +-9 against the vertical)','Kentrosaurus: about 50 in, 45 out with the arm forward, 90 out with it back (Mallison 2010 p. 227)','estimated','well inside the relative; more than 22 in would press the arm against the ribs. The older 15 in was too narrow: the hands of a walking rig missed their prints by 10 to 27 mm. Twist about its own axis +-10, chosen','corrected','anatomy, no technical margin needed',anatomy=[-22,30],technical_margin=0); continue
        if a.startswith('wrist'): 
            q['reason']='needed: 45 back in the swing and while the forearm leans forward at landing'; q.update(check='confirmed',check_note='enough for the walk (11 forward to 48 back)'); out.append(q)
            new('wrist (hand against forearm)','sideways tilt',[-20,22],'in line with the forearm','16 in, 15 out in the rig','none for a stegosaur; Mallison 2010 p. 227: difficult, because good material is missing; the wrist bones form a level table (Senter 2010)','chosen','ANATOMY: +-8. The rest up to -20 and 22 is a TECHNICAL margin: a rig has one stiff hand on flat ground, while in the animal five separate hand bones, a soft pad and soft ground take up the lean, and the hand rolls to its inner edge at the end of the step (Chasmosaurus, Thompson and Holmes 2007). It also covers the 3 degrees that the walk keeps free','corrected','with +-8 as the rig limit the hands miss their prints',anatomy=[-8,8],technical_margin='12 in, 14 out',show_in_a_film_of_the_limits=[-8,8]); continue
        if a.startswith('ankle'):
            q['reason']='total from Kentrosaurus, its split chosen'; q.update(check='confirmed',check_note='enough for the walk'); out.append(q)
            new('ankle (foot against the shank)','sideways tilt',[-10,10],'standing pose','7 each way in the rig','none','chosen','ANATOMY: +-8; 2 more as a technical margin','corrected','was 8',anatomy=[-8,8],technical_margin=2,show_in_a_film_of_the_limits=[-8,8]); continue
        if a.startswith('elbow'): q['kit']='elbow [-75, 35] from the standing 135'
        if a.startswith('knee'): q['kit']='knee [-10, 105] from the standing 165'
        q.update(check='confirmed',check_note='enough for the walk and all named poses' if 'joint' not in a else 'free of contact with the plates'); out.append(q)
    o['joint_limits']=ck({'rows':out,'backbone_per_real_joint':{'columns':['first joint','last joint','sideways each way, deg','up, deg','down, deg'],'neck, joint k = Ck/Ck+1, 13 = C13/D1':NECK,'back, joint k = Dk/Dk+1':BACK,'tail, joint k = Cdk/Cdk+1':TAIL},
      'neck_rule':'for the whole neck: angle sideways / 78 + angle up / 28 at most 1; down is free together with any side','tail_rule':'none needed: all combinations of the limits are free of contact',
      'what_is_anatomy_and_what_is_technique':'All limits here are what the animal could do, with two exceptions: the sideways tilt of wrist (anatomy 8, rig 20 to 22) and ankle (anatomy 8, rig 10). Use the wider numbers only to let the feet of a stiff-handed rig lie flat on their prints; never show them as a movement of the animal','status':'chosen and estimated, see each row'},'corrected','neck up, tail sideways and down, upper arm in, wrist and ankle tilt changed after the contact test, Carpenter 1998 and a walk with a stand-in rig','ML10 ML11 S10 C98 G14')
    # ---- walk
    W=copy.deepcopy(M['walk']); 
    o['walk']=ck({'summary':W['summary'],'hind_leg':W['hind_leg'],'fore_leg':W['fore_leg'],'whole_body':W['whole_body'],'two_legs_one_stride':W['two_legs_one_stride'],'balance':W['balance'],'vertical':W['vertical'],'head':W['head'],'tail':W['tail'],'uneven':W['uneven'],'status':W['status'],'reason':W['reason'].replace(' (figures/computed_walk_eight_moments_from_left.png)','; picture figures/computed_walk_eight_moments_from_left.png')},'confirmed','tables computed again: angles, heights and loads agree; the fore toe joint differs by up to 0.037 m in x with the hand length assumed','Castanera2024 dePolo2020 hutchinson2006 usherwood2017 loscher2016 genin2010')
    # ---- masses
    MS=copy.deepcopy(M['masses'])
    o['masses']=ck({'columns':MS['columns'],'rows':MS['rows'],'total_kg':1675.7,'total_note':'sum of head, neck, trunk, tail and twice each limb part (Dempsey et al. 2025, isometric model of this very skeleton). Use about 1,680 kg; range 1,560 to 2,120 kg. Scale all parts by one factor for another total (1,560 kg: 0.931)',
      'centre_of_mass':{'ahead_of_the_hip_joints_m':[.38,.43],'below_the_hip_joints_m':[.13,.25],'published':'isometric model 0.381 ahead and 0.134 below, allometric 0.428 and 0.178; six models 0.090 to 0.178 below','own_estimate':'the sections of this file with the published densities, plates and spikes: 1,665 kg, 0.38 m ahead and 0.23 m below','why_the_window_is_wider_than_published':'the published hull puts the belly higher; both are models','status':'estimated'},
      'share_on_the_hind_legs_standing':{'value':.67,'range':[.61,.70],'status':'estimated','reason':'hands 1.20 m ahead of the feet, centre of mass 0.38 to 0.43 m ahead. NOT the 0.80 of the training model'},
      'use':'multiply the volumes of the finished sculpture by these densities; plates and spikes count 2,000 kg/m3 and hang on the body that carries them','status':'measured (published model of this skeleton)'},'corrected','centre of mass and load share read again in D25; the older 0.42 / 0.12 mixed two models','D25 B15')
    o['named_poses']=[]; o['_poses']=POSES
    o['showing_the_limits']=ck({'order':'one joint group at a time, 1 to 2 s each way: skull, jaw, neck (down, up, left, right), trunk, tail (left, right, up, down), then each leg in the air','legs':'Before a HIND foot leaves the ground the body must move at least 0.11 m, better 0.13 m, to the other side, or the animal falls; a fore foot can be lifted without this (0.09 m to spare).','combinations':'not together: neck fully up and fully to one side (plates 6 and 8). Neck fully down with the skull 25 down turns the face backward: use it only as a test. Everything else may be combined','sideways_tilt':'show wrist and ankle only to 8 degrees','status':'estimated','reason':'support triangle of the standing pose: feet at x 0, y +-0.285, hands at x 1.20, y +-0.27, centre of mass 0.38 to 0.43 m ahead of the hips'},'corrected','tail rule dropped with the new limits; sway computed again')
    P=M['plates_and_motion']
    o['plates_and_motion']=ck({'rule':P['rule'],'follows':P['follows'],'spikes':{'front pair':'Cd35','rear pair':'Cd39'},'bases':'recommendation.plates already holds the final places. They stand 0 to 10 mm farther from the midline than in the older tables; do not move them again','skin':P['skin'],'sides':P['sides'],
      'what_the_plates_allow':['neck sideways: free at the limit of 6 per joint','neck up: 1, 2 and 4 per joint from the shoulders to the head; plates 6 to 9 set this limit once the horn is on','back: free','tail: free in every combination of its limits','bending down never closes a gap'],
      'gaps_mm':{},'under_the_skin':'the feet of neighbouring plates may come closer inside the back than the gaps say; nobody sees it','status':'estimated'},'corrected','contact of all neighbouring plates computed again by the checker with their thickness and horn, moved bases and final limits, full chain and small rig')
    return o
WALK={"stride":1.15,"frames":48,"strides":3,"down":{"hind":.74,"fore":.70},"order":{"left_hind":0,"left_fore":.23,"right_hind":.5,"right_fore":.73},
 "body":{"hip":1.435,"shoulder":.793,"bob":[.022,.018],"yaw":[2.5,0.],"roll":[-2.2,.37]},
 "hind":{"ahead":.43,"aside":.21,"lands":-6,"flat":.1,"heel":[.62,1.16,50],"tips":[.722,1.237,48],"loads":.17,"unloads":.51,"push":[[0,-.174],[.26,-.105],[.5,.005],[.72,.066],[1,.083]],"push_inward":.016,"clear":.05,"lag":.035,"stray":.021,"fold":{}},
 "fore":{"ahead":.345,"aside":.285,"lands":-6,"flat":.1,"heel":[.62,1.24,58],"tips":[.598,1.302,47.4],"loads":.34,"unloads":.19,"push":[[0,-.127],[.26,-.076],[.46,.005],[.7,.046],[1,.058]],"push_inward":.05,"blade":4,"clear":.05,"lag":.069,"stray":.021,"fold":{"manus_wrist":48}},
 "head":{"look":7,"nod":[1.0,.35],"neck_nods":.6,"steady":[.38,.6]},
 "tail":{"swing":[[round(float(a),2),round(float(b),2),round(float(c),2)] for a,b,c in zip(np.linspace(.3,.8,14),np.linspace(.05,.2,14),np.linspace(.04,.34,14))],"lift":[.42,.5],"level":.8,"drift":[.3,.1]},
 "uneven":{"tempo":.03,"body":.12,"prints":.017,"lift":.1,"own":{"left_hind":0,"left_fore":.35,"right_hind":.6,"right_fore":.15}}}
def starting(R):
    """the block movement of adult.json; R = the recommendation so far"""
    L={}; r3_=lambda v:[round(float(a),2) for a in v]
    for q in R['small_rig']['rows']: L[q['body']]={'pitch':r3_(q['kit_pitch']),'yaw':r3_(q['kit_yaw'])}
    for q in R['small_rig']['head_and_limbs']: L[q['body'].replace('left_','')]={k:v for k,v in q['moves'].items()}
    kit={p['key']:rig_angles(p)[1] for p in POSES}
    return ck({'form':'the block "movement" of triceratops_horridus/sculpt/adult.json: degrees from the standing pose for the left side, the right side mirrors them. Down, back, outward, a turn to the left and a roll to the right are positive, but for the tail up is. "down" of the walk has one value for the hind and one for the fore feet. For the sculpture units see adult.json: meters and degrees here',
      'limits':L,'limits_note':'manus tilt 20 in and 22 out and pes tilt 10 contain a technical margin (anatomy 8), see joint_limits. back_1 to back_5 may be left out (trunk in one piece)',
      'blade':{'turns_at':.3,'status':'chosen, carried over from the Triceratops of this project'},'masses':{'plates_and_spikes_kg_m3':2000,'trunk_kg_m3':850,'neck_kg_m3':800,'everything_else_kg_m3':1000,'on_blade':.2,'status':'estimated (densities, D25), chosen (on_blade, carried over)'},
      'walk':WALK,'walk_basis':{'from the walk tables of this file':['stride','frames','strides','down','order','body','ahead','aside','lands','flat','heel','clear','blade','nod'],'chosen, carried over from the finished Triceratops, lengths scaled by the size of the foot (0.69)':['tips','loads','unloads','push','push_inward','lag','stray','fold','look','neck_nods','steady','tail','uneven']},
      'standing':{'lower':.01,'pitch':0,'feet':{'left_hind':[.10,0],'left_fore':[-.05,0],'right_hind':[-.08,0],'right_fore':[.10,0]},'turns':kit['standing']},
      'feeding':{'lower':0.0,'pitch':3,'feet':{'left_hind':[.10,0],'left_fore':[.12,.02],'right_hind':[-.08,0],'right_fore':[-.05,.02]},'turns':kit['feeding']},
      'watching':{'lower':0.0,'pitch':0,'feet':{'left_hind':[.05,0],'left_fore':[.05,0],'right_hind':[-.05,0],'right_fore':[-.03,0]},'turns':kit['watching']},
      'striking':{'lower':.01,'pitch':1.5,'feet':{'left_hind':[.05,.02],'left_fore':[.02,.12],'right_hind':[-.05,.02],'right_fore':[0.,.12]},'turns':kit['striking']},
      'status':'estimated (limits, rhythm), chosen (the rest)'},'corrected','limits and complete walk tested with a stand-in rig of boxes and walk.py of the shared kit','movement.json')
def swing(A,R):
    """speed of the tips of the spikes (with horn) in a swing from side to side at one height, angle over time a cosine; everything from the tables of this file"""
    import geo
    def run(S):
        P=[]
        for t in np.linspace(0,1,401): T=A.pose(**geo.limit_args(R,tail=(S*np.cos(np.pi*t),0))); P.append([T[q['vertebra']][0]@np.array(q['tip_with_horn'],float)+T[q['vertebra']][1] for q in R['spikes']['rows']])
        d=np.linalg.norm(np.diff(np.array(P),axis=0),axis=2); v=d.max(0)*400; way=d.sum(0)
        return dict({'path of the tips, m':{'front spikes':round(float(way[0]),1),'rear spikes':round(float(way[2]),1)}},**{'%.1f s'%z:{'front spike tips m/s':round(float(v[0]/z),1),'rear spike tips m/s':round(float(v[2]/z),1)} for z in(.6,.8,1.,1.5)})
    return {'from 98 degrees on one side to 98 on the other (use this)':run(98/139.5),'from limit to limit, 279 degrees':run(1.),'use':'1.0 s from side to side (0.6 to 1.5), back in 1 to 4 s; slow at both ends, fastest in the middle','published':'3.3 to 15.9 m/s for the tail of Kentrosaurus (Mallison 2011)','note':'largest speed in the middle of the swing, at the tips of the horn','status':'estimated'}
def finish(A,R,cache):
    """fill places, small-rig angles and gaps; A = geo.Animal of the draft, cache = gaps computed by gaps_run.py"""
    N=[]; eye=R['face']['eye']['ball_centre_world']
    ap=lambda T,n,p: [round(float(a),3) for a in T[n][0]@np.array(p,float)+T[n][1]]
    for p in POSES:
        T=A.pose(**args(p)); g,kit=rig_angles(p); pl={'beak tip, bone':ap(T,'skull',R['joints']['beak_tip_bone']),'left eye':ap(T,'skull',eye),'right eye':ap(T,'skull',[eye[0],-eye[1],eye[2]]),'tail tip':ap(T,'tail tip',(-2.885,0,1.527))}
        for q in R['spikes']['rows']: pl['spike tip with horn, '+q['name']]=ap(T,q['vertebra'],q['tip_with_horn'])
        s={'neck to the left':round(sum(piece(p['neck'],k,2) for k in range(1,14)),1),'neck up':round(sum(piece(p['neck'],k,3) for k in range(1,14)),1),'tail to the left':round(sum(piece(p['tail'],k,2) for k in range(1,46)),1),'tail up':round(sum(piece(p['tail'],k,3) for k in range(1,46)),1)}
        f=lambda rows,n:[dict(joints='%d to %d'%(r[0],r[1]) if r[0]!=r[1] else str(r[0]),left=round(r[2],3),up=round(r[3],3)) for r in rows]
        N.append(dict(key=p['key'],name=p['name'],use=p['use'],trunk_front_down_deg=p['trunk'],neck_per_joint=f(p['neck'],0),tail_per_joint=f(p['tail'],1),skull={'left':p['skull'][0],'up':p['skull'][1]},jaw_open=p['jaw'],limbs=p['limbs'],sums_deg=s,small_rig_left_up=g,kit_turns=kit,places=pl,gaps_mm=cache.get('named '+p['key'],{}),status=p['status'],reason=p['reason'],check='corrected',check_note='places and gaps computed again with the final limits; joint numbers: neck k = Ck/Ck+1 (13 = C13/D1), tail k = Cdk/Cdk+1'))
    R['named_poses']={'rows':N,'strike_as_a_movement':swing(A,R),
      'not_shown':'rearing: hypothesis only, no track or bone shows it; Carpenter 1998 p. 142 calls standing on hind legs and tail very improbable','check':'corrected','check_note':'in the older tables the tail limits were wider (187 instead of 139.5 degrees) and the front spikes followed Cd36 instead of Cd35','source':'ML11 C98 M15-S1'}
    R['plates_and_motion']['gaps_mm']={'how':'smallest distance between two plates, all neighbours up to the third tested, bone / with horn; above 0 = free','full_chain':{k:v for k,v in cache.items() if not k.startswith(('named','rig '))},'small_rig':{k[4:]:v for k,v in cache.items() if k.startswith('rig ')}}
    R.pop('_poses',None); return R

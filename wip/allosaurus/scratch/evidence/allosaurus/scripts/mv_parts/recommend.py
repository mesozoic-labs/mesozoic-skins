import json,numpy as np
EV='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'; W=EV+'work_move/'
walk=json.load(open(W+'walk_table.json'))['rows']; poses=json.load(open(W+'poses3.json'))
f1=lambda v:round(float(v),1)+0.0
f3=lambda v:round(float(v),3)+0.0
R={}
R['how_to_read']=['Sizes are for USNM 4734 (thigh bone 770 mm, hip joints 1.703 m above the ground). For another animal multiply all lengths by its thigh bone / 770; angles stay.',
 'Joint places are those of skeleton.json (saved on 28 December 2026 at 02:20 UTC, its final version), head points those of head.json (02:07 UTC). If they change a little, keep the ANGLES and let the heights follow.',
 'Side view: thigh, shank and metatarsus are angles against the vertical, plus = lower end ahead of the upper end. Bend of knee and ankle = departure from a straight leg; inside angle = 180 minus bend. Toe base angle = angle on the upper side between metatarsus and first toe bone: 180 = straight, 90 + lean of the metatarsus when the toes lie flat.',
 'Hip: forward = lower end of the thigh forward; out = the line hip joint to knee joint leans outward; turned out = front of the thigh turned outward. All against the pelvis.',
 'Neck: slope of the line between the two joint centres of a vertebra, plus = front end up; a turn is plus when it lifts the front end.',
 'measured, estimated and chosen mean what the task says. Most of this part is estimated or chosen: nobody has measured a moving Allosaurus.']
sp=[]
def row(what,value,unit,rng,status,reason): sp.append(dict(what=what,value=value,unit=unit,range=rng,status=status,reason=reason))
row('height of the hip joints',1.703,'m',[1.63,1.79],'estimated','sum of the leg at these angles; 1.68 to 1.72 is what the size rule of living birds gives')
row('thigh, knee forward of the vertical',25,'deg',[15,32],'estimated','20 in the solved pose of Daspletosaurus; a little more because this animal weighs half as much; brings the feet under the centre of mass')
row('shank, ankle behind the knee',-25,'deg',[-30,-18],'estimated','follows from thigh and knee; -20 in Daspletosaurus')
row('metatarsus, toe base ahead of the ankle',13,'deg',[8,20],'estimated','14 in Daspletosaurus')
row('knee bend (inside angle 130)',50,'deg',[35,58],'estimated','40 in Daspletosaurus; small birds 60 to 90')
row('ankle bend (inside angle 142)',38,'deg',[30,48],'estimated','34 in Daspletosaurus')
row('toe base angle, toes flat on the ground',103,'deg',[98,110],'estimated','90 + 13; toes lie as in skeleton.json')
row('thigh in the front view: line hip joint to knee joint leans outward',6.2,'deg',[4,9],'estimated','the same as a shaft that leans 3 deg inward going down (-4 in Daspletosaurus); knee centre 0.192 m beside the middle, just clear of the pubic boot')
row('thigh turned outward',5,'deg',[0,15],'estimated','7.4 in Daspletosaurus')
row('shank in the front view',0,'deg, upright',[-4,4],'chosen','feet under the knees when standing')
row('toe III direction',0,'deg outward',[0,8],'chosen','straight ahead in skeleton.json; 2 deg outward in trackways')
row('distance between the two toe III lines',0.38,'m',[0.24,0.42],'chosen','a standing animal may set the feet wider than a walking one; in the walk 0.16')
row('base of toe III ahead of the hip joints',0.052,'m',[-0.03,0.09],'estimated','follows from the angles')
row('pelvis',0,'deg, front up +',[-5,10],'chosen','hip vertebrae level')
row('back','as in skeleton.json: level at the hips, falling 2 to 5 deg toward B6, rising 4 to 15 deg at B3 to B1','deg',None,'estimated','built there from the bones')
row('neck, slope of each vertebra C9 to C2',[20,17,35,46,30,24,10,7],'deg above horizontal','each +-6','estimated','neutral neck of MOR 693 plus 0.6 of the published drawn-back turn plus 0.25 of the raised turn; every joint inside the published poses')
row('skull, tooth row snout-down, alert',2.5,'deg',[0,10],'estimated','level canal of the inner ear')
row('skull, tooth row snout-down, walking calmly',8,'deg',[0,20],'chosen','inside the scatter of living birds')
row('snout tip; eye; skull joint above the ground',[1.98,2.16,2.11],'m',None,'estimated','joint chain with the head of head.json')
row('tail','base level with the hips, 3 to 5 deg down in the front half, level behind; tip 1.67 m high','','tip 1.2 to 2.1 m','chosen','held off the ground as a counterweight')
row('upper arm against the shoulder blade',75,'deg',[53,81],'estimated','inside the bone-on-bone range; 54 (47 to 61) in articulated skeletons. With a blade at 45 deg the upper arm then points 60 deg behind straight down')
row('elbow, inside angle',94,'deg',[79,110],'estimated','articulated skeletons, as in skeleton.json; bone-on-bone range 72 to 146')
row('wrist and hand','hand in line with the forearm or bent 10 to 20 deg downward, PALM FACING INWARD, fingers half bent: 15 to 25 deg at each joint, thumb claw apart','',None,'estimated','palms cannot face down; finger angles chosen in the middle of the ranges')
row('jaws',0,'deg open',[0,8],'chosen','shut; 3 to 8 when breathing hard (head.json)')
row('centre of mass ahead of the hip joints',0.054,'m',[0.05,0.31],'estimated','volumes of skeleton.json; published models of other animals of this kind 0.18 to 0.31. 0.12 to 0.14 with a 10 % slimmer or shorter tail (see decide)')
row('centre of mass above the ground',1.56,'m',[1.45,1.60],'estimated','0.14 m below the hip joints; 0.14 to 0.26 in published models')
row('support under it','soles reach from about x = 0.00 (rear pads) to 0.42 m (claw tips), y = -0.36 to 0.36','m',None,'estimated','0.054 m of sole behind the centre of mass and 0.36 m ahead of it: balanced here and for every published value too, but with little to spare at the rear')
R['standing_pose']=sp
R['balance_rule']=dict(rule='After the mesh is finished compute its centre of mass. The base of toe III should lie 0.02 to 0.15 m BEHIND it. If not, turn the whole leg about the hip: 1 deg moves the foot 30 mm; keep the turn within 4 deg. With the weights of skeleton.json that means 1 to 2 deg back (thigh 23 to 24, shank -26 to -27, metatarsus 11 to 12). Do not tilt the body to repair the balance.',status='estimated',reason='a standing foot carries the weight between its rear pads and the middle of toe III')
R['standing_disagreements']=[
 dict(what='bent or straight legs',one='knee 130 deg, hips 0.96 x leg length (here; rule of birds, struts of Daspletosaurus)',other='older mounts and drawings: straighter legs, knee 145 to 160 (my impression of the pictures, not measured)',status='estimated'),
 dict(what='angle of the pelvis',one='level (here)',other='30 to 37 deg front up in the old mount of USNM 4734 (measured by the researcher of the skeleton)',status='chosen'),
 dict(what='centre of mass',one='0.054 m ahead of the hips (this body)',other='0.18 to 0.31 m (Bates, Dempsey)',status='estimated')]
# ------------------------------------------------ limits
L=[]
def lim(joint,motion,limit,counted,standing,used,pub,status,reason='',unit='deg'): L.append(dict(joint=joint,motion=motion,limit=limit,unit=unit,counted_from=counted,standing=standing,used_in_the_walk=used,published=pub,status=status,reason=reason))
rg=lambda k:[f1(min(x[k] for x in walk)),f1(max(x[k] for x in walk))]
d21=[x['toe2']-x['toe1'] for x in walk]; d32=[x['toe3']-x['toe2'] for x in walk]
CO='Coelophysis, bones only: '
lim('hip','back (-), forward (+)',[-40,83],'thigh square to the line of the hip vertebrae',25,rg('hip_flex'),CO+'-60 to +83','estimated','forward the published end, needed by the resting pose (82); back less than the bones allow because thigh muscles and tail muscle fill the space')
lim('hip','in (-), out (+)',[-5,30],'line hip joint to knee joint straight down',6.2,rg('hip_abd'),CO+'-21 to +62','chosen','while the thigh points 0 to 45 deg forward the inner limit is +5.5: there the pubic boot stops the knee')
lim('hip','front of the thigh turned in (-), out (+)',[-25,32],'front of the thigh straight ahead',5.3,rg('hip_out'),CO+'-60 to +37','chosen','inside the bones of Coelophysis')
lim('knee','bend',[5,135],'straight leg',50.4,rg('knee'),CO+'0 to 144; guineafowl 162 to 176 deg of travel','estimated','calf and thigh touch before the bones do; the resting pose needs 128')
lim('ankle','bend',[5,118],'straight',37.7,rg('ankle'),CO+'0 to 119','estimated','the resting pose needs 118')
lim('ankle','lower end of the metatarsus in (-), out (+)',[-12,8],'in the plane of the leg',-4.9,rg('ankle_tilt'),'none for theropods','chosen','small play only')
lim('ankle','front of the foot turned in (-), out (+) against the shank',[-27,10],'in the plane of the leg',-6.5,rg('ankle_twist'),'guineafowl 36 to 46 deg of travel','estimated','THIS JOINT IS NEEDED: it lets the foot point ahead while the knee points outward past the pubic boot')
lim('toe base (toes II, III, IV)','toe base angle',[75,190],'180 = toes in line with the metatarsus',103,rg('toebase'),CO+'smallest 73; no useful upper end','chosen','skin and pads stop the rest')
lim('toe III, joint 1','down (-), up (+)',[-45,15],'lying flat',0,[f1(-max(d21)),f1(-min(d21))],'none','chosen','rolling joint, more down than up')
lim('toe III, claw joint','down (-), up (+)',[-60,25],'lying flat',0,[f1(-max(d32)),f1(-min(d32))],'none','chosen')
lim('toes II and IV: angle to toe III','closer (-), wider (+) than standing',[-14,10],'standing: II 15 inward, IV 21 outward',0,[-11,0],'II to IV in tracks 36.8 deg on average (measured), 14 to 30 for IV, 5 to 29 for II','chosen','closed while the foot is in the air')
lim('first toe','down (-), up (+)',[-30,15],'as drawn',0,[0,0],'none','chosen','does not reach the ground')
lim('jaw','open',[0,79],'shut',0,[0,5],'79 to 92 at the most; best pull up to 28 to 32','measured','in poses at most 55 (head.json: skin at the corner of the mouth); 79 is where the first muscle tears')
lim('back, each of its 13 joints','down (-), up (+)',[-1.5,1.5],'standing',0,[-0.1,0.1],'none','chosen','a deep chest with belly ribs bends little')
lim('back, each of its 13 joints','sideways',[-2,2],'standing',0,[-0.3,0.3],'none','chosen')
lim('back, each of its 13 joints','twist',[-1,1],'standing',0,[-0.05,0.05],'none','chosen')
lim('tail joints 1 to 15','down (-), up (+)',[-4,5],'standing',0,[-0.1,0.1],'none for theropods; Kentrosaurus 5 up, 4 down (Mallison 2010)','chosen')
lim('tail joints 1 to 15','sideways',[-6,6],'standing',0,[-0.4,0.4],'none for theropods; Kentrosaurus 5 to 15 likely, crocodiles and monitor lizards just under 11 (Mallison 2010)','chosen')
lim('tail joints 16 to 48','down (-), up (+)',[-3,3],'standing',0,[-0.05,0.05],'none','chosen','long front processes lock the rear tail up and down')
lim('tail joints 16 to 48','sideways',[-4,4],'standing',0,[-0.1,0.1],'none','chosen')
lim('shoulder','upper arm against the shoulder blade, back along the blade (small), forward (large)',[3,81],'along the blade = 0',75,[73,77],'HS0387 3 to 81 (left), 15 to 80 (right); USNM 4734 53 to 74','measured','cartilage may add a few degrees')
lim('shoulder','upper arm out from the body',[0,45],'hanging along the chest',0,[0,0],'45 to 47 deg of swing','measured','no turning about its long axis')
lim('elbow','inside angle',[72,146],'180 = straight',94,[91,97],'HS0387 72 to 146; USNM 4734 63 to 136','measured','the forearm cannot roll')
lim('wrist','down toward the palm (-), up (+)',[-40,20],'in line with the forearm',-15,[-15,-15],'cannot be judged (Liang et al. 2024); 85 deg between forearm and hand in an articulated A. jimmadseni (DINO 11541, see skeleton.json)','chosen')
FI=dict(zip(['I-1','I-2 (claw)','II-1','II-2','II-3 (claw)','III-1','III-2','III-3','III-4 (claw)'],[(42,32),(17,58),(25,38),(23,41),(12,69),(28,32),(31,31),(26,46),(12,85)]))
for k,(e,b) in FI.items(): lim('finger joint '+k,'bent toward the palm (-), stretched back (+)',[-b,e],'straight finger',-20,[-20,-20],'mean of left and right hand of HS0387','measured','the thumb claw spreads away from the others when stretched' if k=='I-1' else '')
R['joint_limits']=L
JN=['C9/C8','C8/C7','C7/C6','C6/C5','C5/C4','C4/C3','C3/C2','C2/skull (with C1)']; UP=[12,14.5,12,5.5,8.5,5,5,20]; DN=[-4.5,-7.5,-5.5,-13,-9.5,-10.5,-10.5,-35.9]; ST=[8.2,10.3,8.6,-6.2,-4.1,-5.2,-4.9,9.1]
SI=[12.5,12.5,15.6,15.6,15.6,15.6,15.6,18.8]
R['neck_joint_limits']=dict(columns=['joint','lowest against the neutral neck','highest against the neutral neck','standing pose against the neutral neck','down from standing','up from standing','sideways each way','twist or roll each way','status'],unit='deg',
 rows=[['B1/C9 (neck base)',None,None,0.0,-6,5,12.5,2,'chosen']]+[[j,d,u,s,f1(d-s),f1(u-s),w,(20 if 'skull' in j else 2),('chosen' if 'skull' in j else 'estimated')] for j,u,d,s,w in zip(JN,UP,DN,ST,SI)])
# correct the sums from the numbers
_dn=[f1(d-s) for d,s in zip(DN,ST)]; _up=[f1(u-s) for u,s in zip(UP,ST)]
R['neck_joint_limits']['reason']='up and down: largest turns used by Snively et al. 2013 in their poses of MOR 693, measured by me on Fig. 11; skull down 45 from standing, of the 54 seen in Fig. 13; skull up, twist and roll chosen. Sideways: 122 to 126 deg for neck and head in their picture from above, shared out with more at the front'
R['neck_joint_limits']['sums']=f'the seven joints C9/C8 to C3/C2 together: {f1(sum(_dn[:7]))} down, +{f1(sum(_up[:7]))} up from standing, sideways 103; with the skull 122 sideways'
RJ=[]
def rj(name,between,stands,down,up,side,twist,status,reason=''): RJ.append(dict(rig_joint=name,between=between,stands_for=stands,down=-abs(down),up=up,sideways=side,twist=twist,unit='deg',status=status,reason=reason))
u=_up; d=[-x for x in _dn]
rj('neck 1 (base)','C9|B1','B1/C9',6,5,12.5,2,'chosen')
rj('neck 2','C8|C9','C9/C8, C8/C7',f1(d[0]+d[1]),f1(u[0]+u[1]),25,4,'estimated','sum of the real joints')
rj('neck 3','C6|C7','C7/C6, C6/C5',f1(d[2]+d[3]),f1(u[2]+u[3]),31,4,'estimated','sum of the real joints')
rj('neck 4','C4|C5','C5/C4, C4/C3',f1(d[4]+d[5]),f1(u[4]+u[5]),31,4,'estimated','sum of the real joints')
rj('neck 5','C2|C3','C3/C2',f1(d[6]),f1(u[6]),15.6,2,'estimated')
rj('skull on neck','skull|C1','C2/skull',45,f1(u[7]),18.8,20,'chosen','down from the face-down pose; up and roll chosen')
for n,b,s in (('back 3','B3|B4','joints B1 to B5'),('back 2','B7|B8','joints B5 to B9'),('back 1','B11|B12','joints B9 to hip')): rj(n,b,s,5,5,7,4,'chosen','3 to 4 real joints each')
TA=[('tail 1','S5|Ca1',3),('tail 2','Ca3|Ca4',3),('tail 3','Ca6|Ca7',3),('tail 4','Ca9|Ca10',4),('tail 5','Ca13|Ca14',4),('tail 6','Ca17|Ca18',4),('tail 7','Ca21|Ca22',4),('tail 8','Ca25|Ca26',5),('tail 9','Ca30|Ca31',5),('tail 10','Ca35|Ca36',6),('tail 11','Ca41|Ca42',7)]
for i,(n,b,k) in enumerate(TA): fr=i<4; rj(n,b,'%d real joints'%k,k*(3 if fr else 2.5),k*(4 if fr else 2.5),k*(5 if fr else 3.5),k*1,'chosen','a little below the sum of the real joints, so that no kink shows')
R['limits_for_the_joints_of_skeleton_json']=dict(note='all counted from the standing pose, deg; up = front end up for neck, back and skull, rear end up for the tail; sideways and twist hold for both directions',rows=RJ)
# ------------------------------------------------ walk
cols=['percent of stride','hip forward','hip out','hip turned out','knee bend','ankle bend','ankle: lower end out','ankle: foot turned out','toe base angle','toe III part 1 tips down','toe III part 2 tips down','claw tips down','thigh from vertical','shank from vertical','metatarsus from vertical','hip joint height m','toe base height m','lowest point of the foot m','toe base ahead of the hips m','toe base beside the middle line m','knee beside the middle line m','ankle beside the middle line m','pelvis yaw (+ front to the left)','pelvis roll (+ left side up)','pelvis pitch (+ front down)','body sway (+ left) m']
rows=[]
for i in list(range(0,100,5)):
    x=walk[i]; rows.append([i,f1(x['hip_flex']),f1(x['hip_abd']),f1(x['hip_out']),f1(x['knee']),f1(x['ankle']),f1(x['ankle_tilt']),f1(x['ankle_twist']),f1(x['toebase']),f1(x['toe1']),f1(x['toe2']),f1(x['toe3']),f1(x['thigh']),f1(x['shank']),f1(x['meta']),f3(x['hipz']),f3(x['base']),f3(max(0,x['low'])),f3(x['bx']),f3(x['by']),f3(x['kneey']),f3(x['ankley']),f1(x['yaw']),f1(x['roll']),f1(x['pitch']),f3(x['sway'])])
rows.append([100]+rows[0][1:])
def w_(what,value,unit,rng,status,reason): return dict(what=what,value=value,unit=unit,range=rng,status=status,reason=reason)
WK={}
WK['summary']=[
 w_('speed',1.33,'m/s (4.8 km/h)',[0.95,1.6],'estimated','trackway VM3 of Vale de Meios brought to this foot gives 1.34; Froude number 0.108; between the walk that T. rex would have with its tail beat (0.95 at this size) and the slowest Swiss trackways (1.5)'),
 w_('Froude number v^2/(g h)',0.108,'',[0.06,0.17],'estimated','elephants and birds are clearly walking here; the change to running lies near 0.5'),
 w_('stride (left print to next left print)',2.00,'m',[1.8,2.4],'estimated','4.76 x foot length as in the slow walk VM3 of Vale de Meios; 1.90 m in a trackway with the same foot length (Four Corners); 1.19 x hip height, where birds have 1.13 and elephants 1.35 at this speed'),
 w_('step',1.00,'m',[0.9,1.2],'estimated','half a stride'),
 w_('time of a stride',1.5,'s (90 frames at 60 per second)',[1.4,2.2],'chosen','take 1.8 s (1.1 m/s) for a heavier look'),
 w_('share of the stride that each foot is on the ground',0.70,'',[0.65,0.78],'estimated','0.69 elephants, 0.79 birds at this speed'),
 w_('both feet on the ground','two times 20 % of the stride = 0.30 s each','',None,'estimated','follows'),
 w_('one foot on the ground','two times 30 % = 0.45 s each','',None,'estimated','follows'),
 w_('distance between the lines of left and right toe III',0.16,'m',[0.08,0.27],'estimated','9.5 % of hip height, mean of 31 Swiss trackways of this foot size; 0.20 in the slowest six, 0.27 in VM3 of Vale de Meios: 0.16 to 0.20 is equally good. The hip joints are 0.24 m apart, the knees 0.30 to 0.48: the feet are the narrowest part'),
 w_('pace angle',162,'deg',[150,176],'estimated','follows; 166 mean in the Swiss trackways, 150 in VM3 of Vale de Meios'),
 w_('direction of toe III on the ground',2.5,'deg outward',[-8,12],'estimated','+2.3 mean in the Swiss trackways'),
 w_('height of the lowest point of the foot in the air','27 mm just after lift-off, 57 to 60 mm in the middle, 33 mm before landing','',[30,100],'chosen','enough for a level floor; the claws nearly brush it, as in birds')]
WK['hind_leg']=dict(note='LEFT leg; it lands at 0 % and leaves the ground at 70 %. The right leg does the same 50 % later (mirror y, yaw, roll, sway). All angles in degrees. Standing pose in the same columns: hip 25, 6.2, 5.3; knee 50.4; ankle 37.7, -4.9, -6.5; toe base 103',columns=cols,rows=rows,status='estimated',reason='solved from the ground up: foot fixed on the ground, body carried on both legs like an upside-down pendulum, joints as smooth as possible, every joint inside the middle 75 % of its published range, knee never closer than 0.192 m to the middle plane of the pelvis (pubic boot). On the ground the angles are safe to +-6 deg, in the air to +-12 deg',file=W+'walk_table.json (every 1 %, all values)')
WK['key_moments']=[
 dict(moment='landing, 0 %',look='leg reaches forward but the knee stays bent by 31 deg; thigh 38 forward; metatarsus leans back-to-front by 25; toes 6 deg up'),
 dict(moment='weight taken over, 10 %',look='hips lowest; knee gives way to 48, foot flat'),
 dict(moment='one leg, 35 %',look='hips highest and farthest to the side of the standing foot; thigh 19 forward, shank 32 back, metatarsus 12: NOT a straight column'),
 dict(moment='other foot lands, 50 %',look='rear pads leave the ground; metatarsus upright'),
 dict(moment='take-off, 70 %',look='thigh still 4 deg FORWARD of the vertical, never behind it; shank 55 back; metatarsus 19 back; claw tip of toe III last'),
 dict(moment='middle of the air, 82 to 85 %',look='knee and ankle most bent (84 and 85), toes hanging and closed, foot passes 0.15 m beside the middle line'),
 dict(moment='before landing, 95 %',look='leg opens, toes spread')]
for _k in WK['key_moments']: _k['status']='estimated'
WK['whole_body']=[
 dict(what='hips up and down',size=0.018,unit='m each way',when='highest at 35 % and 85 % (one leg under the body), lowest at 10 % and 60 % (both feet down)',formula='1.675 + 0.018 cos(4 pi (t - 0.35))',status='estimated',reason='elephants 28 to 38 mm in all; timing of a slow theropod walk after Bishop et al. 2017'),
 dict(what='sway to the side',size=0.028,unit='m each way',when='farthest left at 35 %, over the left foot',formula='0.028 sin(2 pi (t - 0.10)), close to it',status='estimated',reason='computed from the track width and the time of a step'),
 dict(what='forward and back against even speed',size=0.018,unit='m each way',when='fastest when both feet are down, speed +-13 %',formula='',status='estimated',reason='same computation'),
 dict(what='pelvis yaw',size=3.0,unit='deg each way',when='at the landing of the left foot (0 to 4 %) the front points 3 deg to the RIGHT, so the left hip is ahead; farthest left at 52 %',formula='-3 cos(2 pi (t - 0.02))',status='estimated',reason='3.3 in running Coelophysis (computed), 2.5 as turn of the hip joint in walking emus'),
 dict(what='pelvis roll',size=1.2,unit='deg each way',when='the side of the carrying leg is HIGH: left side up most at 31 %',formula='1.2 sin(2 pi (t - 0.06))',status='chosen',reason='2.3 in running Coelophysis; more would press the pubic boot against the knee'),
 dict(what='pelvis pitch',size=0.7,unit='deg each way',when='front end lowest at 12 % and 62 %, just after each landing',formula='0.7 cos(4 pi (t - 0.12)), plus = front down',status='chosen',reason='a long body with large turning inertia hardly nods')]
WK['feet']=[
 dict(when='landing, 0 %',what='metatarsus leans 25 deg, toes held 4 to 6 deg up; rear pads of toes III and IV touch first, then II, then the toes lie flat at 9 %',status='chosen',reason='birds land with the toes stretched and nearly flat; the outer toe first because the leg comes in from outside'),
 dict(when='9 to 40 %',what='whole foot flat; metatarsus turns from 20 to 8 deg',status='estimated',reason='ostrich keeps the toe base steady until 80 % of stance'),
 dict(when='40 to 70 %',what='rear pads lift first (part 1 of toe III 9 deg at 50 %, 24 at 60 %, 36 at 70 %), then the middle pad, the claw tip of toe III leaves last',status='estimated',reason='toe III of birds tips over its claw'),
 dict(when='70 to 80 %',what='toes hang 55 to 60 deg down and close: toes II and IV swing 10 to 12 deg toward toe III',status='estimated',reason='X-ray films of guineafowl; early theropod tracks show the same'),
 dict(when='80 to 95 %',what='foot passes the standing leg 0.15 m beside the middle line, toes come up to level',status='chosen',reason='must clear the other foot, whose inner toe crosses the middle line by 7 cm'),
 dict(when='95 to 100 %',what='toes spread again, foot reaches the ground with almost no speed against it',status='estimated',reason='no scraping')]
WK['balance']=dict(note='Place of the push under the left foot, ahead of the base of toe III: -20 mm at landing, 70 at 8 %, 160 at 35 %, 260 at 60 %, 330 at 70 %. With these the centre of mass, taken 0.13 m ahead of the hips, stays over the push on average',status='estimated',reason='rear pads to claw as in birds',if_the_mass_centre_differs='turn every row of the leg table at the hip by 1 deg back for each 30 mm that the centre lies farther back than 0.13 m. For 0.054 m (skeleton.json as drawn): 2.5 deg back, the foot then lands 0.60 m ahead of the hips and leaves 0.75 m behind them')
WK['tail']=[
 dict(part='front third (tail 1 to 4)',sideways=3.5,unit='deg each way, shared by its joints',when='rear end farthest LEFT at 57 %, when the left leg pushes off; farthest right at 7 %',status='estimated',reason='cancels the yaw of the pelvis and gives about 1 deg of counter-swing; half of the running model'),
 dict(part='middle third (tail 5 to 7)',sideways=1.5,unit='deg each way',when='7 % of a stride later',status='estimated',reason='delay of 6 to 8 % in the running model'),
 dict(part='rear third (tail 8 to 11)',sideways=1.5,unit='deg each way',when='another 8 % later',status='estimated',reason='same'),
 dict(part='whole tail up and down',sideways=0,up_down=1.0,unit='deg each way per third',when='twice per stride, lowest shortly after the hips are lowest, rear part later',status='chosen',reason='a tail of 300 to 390 kg follows with a delay'),
 dict(part='tip in all',what='moves about +-0.12 m sideways and +-0.05 m up and down',status='estimated',reason='follows')]
WK['back_neck_head']=[
 dict(part='chest',what='turns against the pelvis by 3 deg so that it points straight ahead within +-1 deg; half of the roll',status='estimated',reason='back of the running model turns the same way'),
 dict(part='neck',what='each joint +-0.5 to 1 deg, up and down twice per stride, so that the head follows only half of the hips\' up and down',status='chosen',reason='heavy head on a flexible neck'),
 dict(part='head',what='no bird-like bobbing; up and down +-9 mm, yaw within +-0.5 deg, tooth row 8 deg snout-down; one slow look aside of 10 to 15 deg in a loop is fine',status='chosen',reason='no evidence for bobbing in animals of this size; a steady gaze is common to walking animals')]
WK['arms']=dict(what='hang passively: shoulder +-2 deg, elbow +-3 deg, one quarter stride behind the chest; palms inward',status='chosen',reason='too short to matter for balance')
WK['uneven']=dict(what='differences of the prints from an even track, for a loop of four strides (eight steps, L R L R L R L R)',along_mm=[20,-25,30,-15,10,-20,15,-15],aside_mm=[10,-15,20,-10,5,-20,15,-5],turn_deg=[1.5,-2,3,-1,0.5,-2.5,1,-0.5],status='estimated',reason='about half of the scatter inside real trackways (stride 1.8 %, sideways 5.7 cm, direction 5 to 7 deg), because prints on a level floor scatter less than prints in mud; each row adds up to zero')
R['walk']=WK
# ------------------------------------------------ masses
T=1320.0; sh=lambda k:round(100*k/T,1)
R['masses']=dict(columns=['part','kg for USNM 4734','share %','Bates 2009 share % (MOR 693)','Dempsey 2025 share % (SMA 0005)','density kg/m3','note'],rows=[
 ['head',41.6,sh(41.6),4.6,4.7,990,'the sections of head.json give 47 kg'],['neck',82.7,sh(82.7),7.6,6.1,930,'air sacs'],['chest and belly',368.7,sh(368.7),25.8,'49.8 with the hip part',740,'lungs and air sacs'],['hip part',229.5,sh(229.5),12.5,'in the line above',1060,'with the upper ends of the thigh muscles'],
 ['tail',387.4,sh(387.4),21.2,19.1,1060,'heavy; see decide'],['both arms',15.6,sh(15.6),1.4,1.1,1060,'7.8 kg each: upper arm 3.7, forearm 2.1, hand 2.0'],['both thighs, outside the trunk',114.5,sh(114.5),19.5,13.9,1060,'57.3 kg each; 77 kg each when the part hidden in the trunk is counted. For a physics model give each thigh 77 kg and take 20 kg each from the hip part'],
 ['both shanks',54.1,sh(54.1),5.5,4.3,1060,'27.1 kg each'],['both metatarsi',14.8,sh(14.8),1.2,'1.2 with toes',1060,'7.4 kg each'],['all toes',11.0,sh(11.0),0.8,'in the line above',1060,'5.5 kg each foot']],
 total=dict(value=1320,unit='kg',range=[1000,1700],volume_m3=1.41),
 centre_of_mass=dict(ahead_of_hips_m=0.054,below_hips_m=0.141,range_ahead_m=[0.05,0.31],used_for_the_walk_m=0.13,with_a_tail_10_percent_slimmer_m=0.137,with_a_tail_of_21_percent_m=0.22),
 turning_inertia=dict(about_the_length_axis=176,about_the_cross_axis=1965,about_the_upright_axis=1834,unit='kg m2, standing pose, about the centre of mass',compare='USNM 4734 in Snively et al. 2019: 1,662 to 1,982 about the upright axis; MOR 693 without legs in Bates et al. 2009: 127, 1,924, 1,816'),
 status='estimated',reason='volumes of the cross-sections in skeleton.json x densities of Snively et al. 2019; the hind leg numbers named "each" there are for both sides together')
# ------------------------------------------------ named poses
ARMS={'standing alert':(75,94,'half bent, 15 to 25 deg each'),'threat, jaws wide open':(80,120,'stretched: thumb 30 back, finger II 15, 15, 8 back; upper arms 15 deg out from the body'),'feeding low':(55,90,'half bent, arms drawn up under the chest'),'looking back to the left':(75,94,'half bent'),'neck drawn back before the strike':(80,125,'spread wide: thumb 40 and 17 back, finger II 25, 22, 12 back; ready to grip'),'resting on the ground':(81,135,'hands on the ground on the OUTER edge of the fingers, palms facing each other')}
WHY={'standing alert':('first pose, also for the physics model','all angles as in standing_pose','skeleton_part + snively2013 + witmer_ridgely2009'),
 'threat, jaws wide open':('head high, mouth wide open toward the viewer','gape 55 of 79 possible (head.json: more would tear the skin at the corner of the mouth); neck raised and drawn back inside the published turns; threat behaviour itself is only guessed from living birds and crocodiles','lautenschlager2015 + snively2013'),
 'feeding low':('snout at a carcass on the ground','neck alone brings the snout down to 0.95 m; the ground is reached only when hips, back and neck share the way: hips 0.14 m lower, trunk 16 to 23 deg front down, neck 0.95 of the published lowered pose, tail raised as counterweight; pull with neck and legs, not with shaking','snively2013'),
 'looking back to the left':('looks past its own flank','neck at 71 % of its sideways limit (95 of 134 deg with the neck base), back 10 deg; tail swings to the other side','snively2013'),
 'neck drawn back before the strike':('moment before the head shoots forward and down','neck in the published drawn-back pose, trunk 2 deg front up','snively2013 + liang2024'),
 'resting on the ground':('for a quiet scene','posture of the only good resting trace of a theropod with hand prints; seat bone and whole metatarsi carry the weight, pubic boot 9 cm above the ground (bone), tail on the ground from about Ca14 on; hip 82 forward, knee 127 and ankle 118 bent, all at the edge of what bones allow','milner2009')}
NP=[]
for k,v in poses.items():
    p=v['p']; Lg,Rg=v['legs']; q=v['neck_vs_standing']; a=ARMS[k]; use,why,src=WHY[k]; ty=p.get('tail_yaw'); pit=p.get('pitch',0)
    leg=lambda g:dict(thigh=f1(g['thigh']),shank=f1(g['shank']),metatarsus=f1(g['meta']),knee_bend=f1(180-g['knee_inside']),ankle_bend=f1(180-g['ankle_inside']),hip_forward_against_the_pelvis=f1(g['thigh']-pit),toe_base_angle=(f1(90+g['meta']) if g['meta']<60 else 175))
    ny=p.get('neck_yaw',0); fr=lambda z:f1(ny*z/134.2)
    ne=p.get('neck',[20,17,35,46,30,24,10,7,-2.5])
    if ty is not None: tail='turned to the RIGHT by %.1f deg at each of the first %d joints, %.0f in all'%(max(ty),sum(1 for z in ty if z>0),sum(ty))
    else: tail='straight'
    if k=='resting on the ground': tail='slopes going back (deg): %s ... then 3 down: the front part arches above the ground, from Ca14 on the underside lies on it'%', '.join('%.0f'%z for z in p['tail_slope'][:16:3])
    elif pit: tail+='; follows the pelvis by the share %.2f, spread over the first 4 joints; tip %.2f m high'%(p.get('tail_follow',1),v['tail_tip'][2])
    NP.append(dict(name=k,use=use,body=dict(hip_height_m=p['hip'],pelvis_front_up_deg=pit,back_front_end_up_deg=p.get('back_up',0),back_turned_left_deg=p.get('back_yaw',0)),
      feet=dict(left=dict(base_of_toe_III_m=p['feet'][0][:2],toes_outward_deg=p['feet'][0][2]),right=dict(base_of_toe_III_m=p['feet'][1][:2],toes_outward_deg=p['feet'][1][2])),
      joints=dict(left_leg=leg(Lg),right_leg=leg(Rg),
        neck_slopes_C9_to_C2=[f1(z) for z in ne[:8]],tooth_row_snout_down=f1(-ne[8]),
        turns_against_standing_up_plus=dict(neck_2=f1(q[0]+q[1]),neck_3=f1(q[2]+q[3]),neck_4=f1(q[4]+q[5]),neck_5=f1(q[6]),skull=f1(q[7])),neck_and_head_turned_left_in_all=ny,
        turned_left_by_rig_joint=(dict(neck_1=fr(12.5),neck_2=fr(28.1),neck_3=fr(31.2),neck_4=fr(31.2),neck_5=fr(12.4),skull=fr(18.8)) if ny else 0),
        jaw_open=p.get('jaw',0),tail=tail,upper_arm_to_blade=a[0],elbow_inside=a[1],fingers=a[2]),
      places_m=dict(snout_tip=v['snout'],left_eye=v['eye'],lower_jaw_tip=v['chin'],tail_tip=v['tail_tip'],shoulder_height=v['shoulder'][2],centre_of_mass=v['cm']),
      status='chosen' if k!='standing alert' else 'estimated',reason=why,source=src))
R['named_poses']=NP
R['named_poses_note']='Joint chain and weights of skeleton.json, head of head.json, solved so that both feet stand flat and the centre of mass lies over them (scripts/mv_poses_run3.py; picture figures/own_named_poses_stick_figures.png). Neck turns are inside the published poses of MOR 693 in every case. Places are good to +-0.03 m.'
from limits_show import SHOW,START,CONTRA,DECIDE
R['showing_the_limits']=SHOW; R['starting_values_in_the_form_of_velociraptor_adult_json']=START(walk,_dn,_up); R['contradictions_of_the_main_project_model']=CONTRA; R['decide']=DECIDE

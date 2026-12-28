"""Recommendation, third part: standing pose, limits, walk, poses, surface map, colours, folds, muscles, breathing, choices and mistakes."""
import json,copy,sys
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'); sys.dont_write_bytecode=True
from pk_body import Hr,Ur,Sr,Mr,S,H,U,M,P,W,KG,COM,tag,F
import pk_muscles
R={}; m=copy.deepcopy(Mr)
# standing pose
CH={'distance between the two toe III lines':dict(range=[.24,.50],reason='a standing animal may set the feet wider than a walking one; in the walk 0.16'),
 'upper arm against the shoulder blade':dict(value=60,range=[47,81],reason='54 (47 to 61) in articulated skeletons, limits of the bare bones 3 to 81. With a blade that slopes 30 deg the upper arm points 60 deg behind straight down'),
 'centre of mass ahead of the hip joints':dict(value=COM[0],range=[0,.31],reason='volumes of the flesh of this file, every place counted once; published models of other Allosaurus 0.02 to 0.35 (best 0.18), 0.28 to 0.31'),
 'centre of mass above the ground':dict(value=1.56,range=[1.44,1.60],reason='0.14 m below the hip joints; 0.14 to 0.26 in published models'),
 'snout tip; eye; skull joint above the ground':dict(value=[1.99,2.16,2.11]),
 'support under it':dict(value='soles reach from x = -0.03 (rear end of the heel) to 0.40 m (front pad of toe III; claw tips to 0.44), y = -0.36 to 0.36',reason='pads of feet_on_the_ground: 0.115 m of sole behind the centre of mass and 0.31 m ahead of it: balanced here and for every published value')}
CN={'snout tip':'the snout was given 10 mm too low against the formula of the head frame','support':'was 0.00 to 0.42 m, now the pads as they lie under the joints','distance between':'value kept, range and reason added'}
sp=[]
for q in m['standing_pose']:
    q=dict(q); q['check'],q['check_note']='confirmed','computed again from the joint table'
    if q['what'] in CH: q.update(CH[q['what']]); q['check'],q['check_note']=('corrected','follows from the corrected weights and the shoulder blade at 30 degrees')
    for k_,n_ in CN.items():
        if q['what'].startswith(k_): q['check_note']=n_
    sp.append(q)
assert all(any(q['what']==k for q in sp) for k in CH)
R['standing_pose']=tag({'rows':sp,'balance_rule':{'rule':'After the mesh is finished compute its centre of mass with the densities of masses. The base of toe III should lie 0.02 to 0.15 m BEHIND it. With the flesh of this file it lies 0.032 m behind: no turning needed. If your mesh differs turn the whole leg about the hip (1 deg moves the foot 30 mm), at most 4 deg. Do not tilt the body to repair the balance','status':'estimated','reason':m['balance_rule']['reason']},
 'where_sources_disagree':[m['standing_disagreements'][0],m['standing_disagreements'][1],{'what':'centre of mass','one':'0.084 m ahead of the hips (this body: narrow chest, long heavy tail)','other':'0.18 m (Bates et al. 2009, best model), 0.28 to 0.31 (Dempsey et al. 2025)','status':'estimated'}],'status':'estimated','source':'bishop2018_part3, bates2009, dempsey2025, snively2013, senter_robins2015, liang2024'},'corrected','shoulder angle, centre of mass and support changed; the rest computed again and confirmed')
jl=[]
for q in m['joint_limits']:
    q=dict(q); q['check'],q['check_note']='confirmed','standing and walking values lie inside'
    if q['joint']=='shoulder' and q['motion'].startswith('upper arm against'): q.update(standing=60,used_in_the_walk=[58,62],check='corrected',check_note='standing angle 60 with the blade at 30 degrees; the arm can reach forward to 39 degrees behind straight down, never in front of it')
    if q['joint']=='shoulder' and 'out from the body' in q['motion']: q.update(published='45 left, 47 right (Liang et al. 2024)')
    jl.append(q)
R['joint_limits']=tag({'signs':'forward, up, out and more bent as written in motion; limit = [least, most]','rows':jl,'neck_joints':m['neck_joint_limits'],'where_the_rig_joints_stand':'small_rig','collisions':m['showing_the_limits']['collisions'],'status':'see each row','source':'manafzadeh2021, kambic2017, liang2024, lautenschlager2015, snively2013, mallison2010'},'confirmed','all standing and walking angles lie inside; shoulder row corrected; published ranges are those of bare bones of other animals (Coelophysis, HS0387)')
# walk
w=copy.deepcopy(m['walk']); wt=json.load(open(F+'work_move/walk_table.json'))
w['balance'].update(note='Place of the push under the left foot, ahead of the base of toe III: -20 mm at landing, 70 at 8 %, 160 at 35 %, 260 at 60 %, 330 at 70 %. Solved with the centre of mass 0.13 m ahead of the hips; the flesh of this file puts it at 0.084 m',if_the_mass_centre_differs='for 0.084 m keep the leg table and let the push lie 45 mm farther back (it stays inside the sole), or turn every row at the hip by 1.5 deg back. More than that is not needed',check='corrected',check_note='was written for 0.054 m')
for q in w['tail']:
    if 'tail of 300 to 390 kg' in str(q.get('reason')): q['reason']='a tail of about 356 kg (300 to 390) follows with a delay'
cols=w['hind_leg']['columns']; key=[k for k in wt['rows'][0]]
w['hind_leg'].pop('file',None)
w['hind_leg_every_percent']={'columns':key,'unit':'deg and m, names as in the walk script: t share of the stride; hip_flex, hip_abd, hip_out = forward, out, turned out; meta = metatarsus from the vertical; toe1 to toe3 tips down','rows':[[round(float(q[k]),4 if k in('t','hipz','hipy') or abs(float(q[k]))<3 else 2) if not isinstance(q[k],(list,dict,str)) else q[k] for k in key] for q in wt['rows']]}
R['walk']=tag(dict(w,status='estimated',source='razzolini2017, razzolini2016, lockley_mickelson1997, bishop2018_part3, bishop2021, kambic2017, grossi2014, ren_hutchinson2008, vanbijlert2021'),'confirmed','leg table put through the joint chain again: toe base within 1.2 mm of its line, all angles inside the limits, feet never cross; balance text corrected')
# poses
ARM={'standing alert':60,'threat, jaws wide open':65,'feeding low':40,'looking back to the left':60,'neck drawn back before the strike':65,'resting on the ground':66}
np_=[]
for q in m['named_poses']:
    q=copy.deepcopy(q); q['joints']['upper_arm_to_blade']=ARM[q['name']]; q['places_m']['centre_of_mass']=P[q['name']]['cm']; q['centre_of_mass_ahead_of_the_toe_bases_m']={'left':P[q['name']]['ahead_of_toe_bases'][0],'right':P[q['name']]['ahead_of_toe_bases'][1]}
    q['check'],q['check_note']='corrected','centre of mass with the corrected weights, still over the feet; shoulder angle counted from the blade at 30 degrees'
    if q['name'].startswith('resting'): q['check_note']='centre of mass with the corrected weights: 0.48 m behind the toe bases, over the metatarsi and the seat bone that lie on the ground; shoulder angle as above'
    if q['name']=='standing alert':      # this IS the standing pose: same numbers as in standing_pose and joints
        for l_ in('left_leg','right_leg'): q['joints'][l_].update(thigh=25.0,shank=-25.0,metatarsus=13.0,knee_bend=50.4,ankle_bend=37.7,hip_forward_against_the_pelvis=25.0)
        for l_,y_ in(('left',.19),('right',-.19)): q['feet'][l_]['base_of_toe_III_m']=[.052,y_]
        q['places_m'].update(snout_tip=[2.88,0.0,1.99],lower_jaw_tip=[2.85,0.0,1.94],tail_tip=[-4.93,0.0,1.67],centre_of_mass=[COM[0],0.0,round(COM[2],3)]); q['centre_of_mass_ahead_of_the_toe_bases_m']={'left':round(COM[0]-.052,3),'right':round(COM[0]-.052,3)}
        q['check_note']='numbers made the same as in standing_pose and the joint table; shoulder angle counted from the blade at 30 degrees'
    np_.append(q)
R['named_poses']=tag({'rows':np_,'note':'joint chain of this file, solved so that both feet stand flat and the centre of mass lies over them; places good to +-0.03 m; picture figures/own_named_poses_stick_figures.png','status':'chosen','source':'snively2013, lautenschlager2015, milner2009, liang2024'},'corrected','weights and shoulder angles')
sl=copy.deepcopy(m['showing_the_limits']); half=P['tail half sideways']
sl['legs']='A leg weighs 118 kg (9.6 % of the animal). Before a foot leaves the ground move the hips 0.17 m to the other side (0.12 m at least), so that the centre of mass lies over the standing foot (toe III at 0.19 m). A leg swung fully forward moves the centre of mass 0.024 m (knee bent 110) to 0.043 m (knee bent 20) forward, fully back 0.053 m back: it then lies 0.03 m ahead of the hips, close to the rear end of the heel (x -0.03), so set the standing foot 0.05 m farther back first. Tipping the trunk does not help: the centre of mass lies below the hips.'
sl['tail'][0]['use']='half of every rig limit at once: tail tip then 3.1 m to the side, centre of mass 0.10 m to the same side (still between the feet); the full limits curl it round to hip level'
R['showing_the_limits']=tag(dict(sl,source='joint chain of this file'),'corrected','weight of a leg and shifts of the centre of mass computed anew')
sv=copy.deepcopy(m['starting_values_in_the_form_of_velociraptor_adult_json']); sv['limits']['shoulder_pitch']=[-21,57]
sv['standing']['note']='weight a little more on the right leg; the hips lie about 84 mm behind the balance point, so the legs can stand as in the joint table'
R['starting_values']=tag(dict(sv,source='walk and joint_limits of this file'),'corrected','shoulder limits for the blade at 30 degrees; standing note')
# surface
u=copy.deepcopy(Ur); bc=u['body_coordinates']
bc['places']={'status':'estimated','unit':'m, final joint table','hip':[0,1.703],'knee':[.282,1.099],'ankle':[-.030,.431],'base_of_toe_III':[.052,.075],'shoulder_joint':[1.310,1.423],'front_of_first_back_vertebra':[1.495,1.791],'back_of_skull':[2.245,2.114],'snout_tip':[2.877,1.990],'tail_length':4.62,'tail_tip':[-4.929,1.673]}; bc.pop('metres_now')
bc['why']='All places of the skin map, the folds and the bars are given in shares of body parts, so that they fit any final outline'
R['body_coordinates']=tag(dict(bc,source='joint table'),'corrected','provisional metres replaced by the final joints')
R['skin_map_how_to_read']=tag(dict(u['skin_map_how_to_read'],status='estimated or chosen, see each region',source='Hendrickx2022, Enriquez2025'),'confirmed','')
sk=[]
for q in u['skin_map']:
    q=dict(q); q['check'],q['check_note']='confirmed','sizes lie inside the measured or published ranges; labels are honest'
    if q['region']=='skin before the eye': q['where']='face map: patch_before_eye; sunken about 8 mm (5 to 14) in the middle'
    if q['region']=='side of the snout': q['where']='face map: from the nasal rim down to the upper lip root, x 262 to 650, without the patch before the eye'
    if 'KingCharlesWeb' in str(q.get('source')): q['check'],q['check_note']='not checkable','rests in part on quotes of an appendix that could not be opened'
    sk.append(q)
R['skin_map']=sk
R['skin_pattern']=tag(dict(u['skin_pattern'],image_note='skin of about 11.5 m2 (0.1 x 1230 kg to the power 2/3; estimated) carries about 1.15 million scales. A 4096 x 4096 image on the whole body has pixels of about 1 mm, too coarse for 3 mm scales. Then do not blow the scales up: paint wrinkles and the soft net of groups 10 to 15 mm wide, and lay the scales in a second fine image that repeats, or give head, hands and feet their own images'),'corrected','area and count follow the corrected weight')
fd=u['folds']; fd['rule']='number and depth for an animal of 1.2 to 1.5 t: the depths of the finished Stegosaurus (5 t) x (1.23/5)^(1/3) = 0.63; the depths of the list were made with 0.67 and lie inside the ranges'
R['folds']=tag(dict(fd,source='rhinoceros photographs, crocodiles and monitors; RhinoSkin'),'confirmed','rule rewritten for the corrected weight; depths unchanged inside their ranges')
R['colours_table']=tag(dict(u['colours'],source='none: living models named in each row'),'confirmed','all chosen, and said so')
R['colour_pattern']=tag(dict(u['colour_pattern'],source='Smithwick2017 and Vinther2016 (abstracts only), living animals'),'confirmed','chosen; not one colour of Allosaurus is known')
R['roughness']=tag(dict(u['roughness'],source='finished animals of this project'),'confirmed','chosen')
R['horn_lips_eyes']=tag(dict(u['table_horn_lips_eyes'],status='see each row',source='gilmore1920, Brown2017horn, Hieronymus2009'),'confirmed','')
R['hands']=tag(dict(u['hands'],status='see each row',source='gilmore1920, CobbSellers2020, VelociraptorPack'),'confirmed','')
ft=u['feet']; ft['toes']='I short, on the inner rear side of the metatarsus, does not reach the ground (claw tip 48 mm up: estimated; 40 to 120 defensible); II, III, IV carry the animal; no toe V'
ft['spread']['of_the_standing_bones']='toe II 15 degrees inward, toe IV 21 outward (joint table); whole angles of the track 29 and 22'
R['feet']=tag(dict(ft,status='see each row',source='razzolini2017, gilmore1920, madsen1976'),'corrected','height of the first toe taken from the joint table')
R['scars']=tag(dict(u['scars'],status='estimated',source='gilmore1920 p. 72, Fig. 48; foth2015'),'confirmed','bone swelling measured on Fig. 48; the skin over it is estimated')
fe=u['feathers']; fe['reason']=fe['reason'].replace('at 1.5 t it needs','at 1.2 t it needs'); R['feathers']=tag(fe,'confirmed','')
R['setting']=tag(u['setting'],'confirmed','ground and plants from pages that were opened; four papers only as abstracts')
R['scaling']=tag(dict(u['scaling'],source='sections of this file'),'confirmed','')
R['how_sure']=u['how_sure']
# muscles, breathing
R['muscle_forms']=tag({'what':'forms that show through the skin, LEFT side; the format of the block muscles in sculpt/adult.json of the finished animals','unit':'mm: line = points ON the skin of the tables, half = half width, rise = height above the skin (negative = furrow), out = direction of the rise, blend = soft edge','rows':pk_muscles.table(Sr,Hr),'how_strong':'lean but not starved: take 100 percent; 60 to 130 is defensible','not':'no ribs as bars, no hollow of the hip bones, no hollow before the thigh deeper than the flank fold','status':'chosen','source':'bone landmarks of this file; neck after snively2013, thigh and tail after the outlines of dempsey2025, living birds and crocodiles'},'confirmed','added by the checker: the four parts had no muscle table; all points computed to lie on the skin')
R['breathing']=tag({'time_of_a_breath_s':8,'range_s':[5,30],'chest_sides_out_mm':6,'belly_down_mm':8,'throat_mm':2,'form':'in 40 percent, out 60 percent of the time, soft ends; the widest move at ribs 6 to 9 and the belly behind them; shoulders and hips stay still','walking':'one breath to 2 or 3 strides','status':'chosen','source':'no source with numbers for an animal of this kind could be opened (Frappell et al. 2001: abstract without numbers)'},'not checkable','added by the checker because a still animal needs it')
R['choices']=tag({'columns':['what','recommended','defensible','why it is open'],'rows':[['thigh bone length',770,'750 to 805 mm','Gilmore printed 850 along the curve or by mistake; his plate gives 779 to 806, Persons and Currie 753'],['slope of the shoulder blade','30 degrees','15 to 60','21 in articulated skeletons, 45 to 60 in drawings'],['upper arm','60 degrees behind straight down','39 to 80','joint range of the bones'],['number of tail vertebrae',48,'45 to 51','no complete tail of the species'],['tail length','4.62 m','3.7 to 4.85','same'],['trunk width','0.62 m','0.54 to 0.76','ribs of other animals; hang of the ribs'],['weight','1,230 kg','1,000 to 1,700','width and air sacs'],['shape of the neck','S with the head at 2.1 m','head 1.8 to 2.4 m high','inside the published poses'],['skull length','677 mm','650 to 700','crushed bones, front of the lower jaw missing'],['lips','closed, no tooth visible','teeth visible (Carr et al. 2017)','no skin of the mouth known'],['horn on the crest','8 mm on the edge','4 to 20','no horn known'],['lower teeth',16,'14 to 17','front of the lower jaw lost'],['size of the scales','3 mm on the side','1.7 to 4','only the juvenile of the sister species measured'],['feathers','none','thin bristles on the nape','no skin of the ridge known'],['colours','sand yellow with dark broken bars','anything of living dry country hunters','nothing known'],['stride time','1.5 s','1.4 to 2.2','no trackway of Allosaurus with speed'],['width of the stance','0.38 m standing, 0.16 walking','0.24 to 0.50, 0.08 to 0.27','tracks of relatives'],['muscle forms','table muscle_forms','60 to 130 percent of its heights','no soft parts known'],['breathing','8 s','5 to 30 s','no numbers for such an animal']],'status':'chosen','source':'see the blocks'},'corrected','collected again: the last word on every open question')
R['common_mistakes']=tag({'rows':[
 {'mistake':'calling "Big Al" (MOR 693), "Big Al 2" (SMA 0005) or DINO 11541 Allosaurus fragilis, or copying their skulls','right':'they are A. jimmadseni: narrow raised crest along the nose (up to 22 mm), taller crest in front of the eye, straight lower edge of the cheek bone. A. fragilis: thick blunt nose rims that hang over the side, lower crests, S-shaped lower edge of the cheek bone, skull wider behind (Chure and Loewen 2020)'},
 {'mistake':'whole bone lengths used as distances between joints','right':'hip to knee 0.670 m though the thigh bone is 0.770 m long'},
 {'mistake':'thigh bone of USNM 4734 taken as 850 mm','right':'about 770 mm straight; 850 is a curve length or a slip'},
 {'mistake':'skull 640 mm long with a nose falling at 32 degrees','right':'677 mm, nose 14.5 degrees: the bones were first put together with the premaxilla too low'},
 {'mistake':'legs apart like pillars','right':'hip joints only 0.24 m apart; walking feet nearly on one line (0.16 m)'},
 {'mistake':'knee straight','right':'inside angle 130 standing, never above 151 in the walk'},
 {'mistake':'thigh swinging behind the vertical','right':'still 4 degrees ahead of it at take-off'},
 {'mistake':'palms facing the ground, arms reaching forward','right':'palms face each other; the upper arm never points ahead of straight down (at best 39 degrees behind it)'},
 {'mistake':'chest as a barrel as wide as deep','right':'0.62 m wide, 1.09 deep'},
 {'mistake':'thigh parts inside the trunk weighed twice','right':'every place once: 1,230 kg'},
 {'mistake':'holes of the skull drawn as pits in the skin','right':'only a soft hollow of 8 mm before the eye'},
 {'mistake':'eye in the middle of the eye socket','right':'in its upper third, 55 mm across, only 38 x 30 mm open'},
 {'mistake':'scales as large as fingernails','right':'3 mm on the side of the body'},
 {'mistake':'20 mm scales quoted for SMA 0005','right':'not supported by an opened source: not used'},
 {'mistake':'first toe on the ground','right':'its claw tip hangs 48 mm up'},
 {'mistake':'tail hanging or whipping','right':'level, stiff in its rear two thirds, tip 1.67 m high'},
 {'mistake':'lips that snarl','right':'no muscles in the lips; they stay still'},
 {'mistake':'grass, flowers or jungle','right':'dry sand river with horsetails, ferns, ginkgos and conifers'}],'status':'from the check','source':'see the blocks'},'confirmed','collected by the checker')
if __name__=='__main__':
    print(list(R)); print(len(json.dumps(R))); print(json.dumps(w['hind_leg_every_percent']['rows'][0])); print(key)

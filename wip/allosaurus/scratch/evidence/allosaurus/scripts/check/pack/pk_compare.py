"""The main project's training model against the evidence: rows, verdicts, proposed numbers."""
import json,sys,math
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'); sys.dont_write_bytecode=True
import numpy as np
from pk_body import R as B,W,KG,F,tag
from pk_head import R as HD,f as headf
from pk_feet import F as FT
MM=json.load(open(F+'model_measured.json')); Q={q['id']:q['value'] for q in MM['quantities']}; from pk_tables import T
J=B['joints']['points']; pt=lambda n: np.array(J[n]); dist=lambda a,b: float(np.linalg.norm(pt(a)-pt(b)))
st=np.array(B['body_stations']['rows'])[::-1]; S=lambda x,k: float(np.interp(x,st[:,0],st[:,{'top':1,'bottom':2,'half':3}[k]]))
ms=np.array(MM['station_table']['rows']); MS=lambda x,k: float(np.interp(x,ms[:,0],ms[:,{'top':1,'bottom':2,'half':3}[k]]))
up=np.array(B['neck']['same_neck_cut_upright']['rows'])[::-1]; N=lambda x,k: float(np.interp(x,up[:,0],up[:,{'top':1,'bottom':2,'half':3}[k]]))
L=lambda seg,at: next(r for r in B['limb_slices'][seg]['rows'] if abs(r[0]-at)<1e-6)
th=lambda seg,at: (L(seg,at)[4]+L(seg,at)[5],L(seg,at)[6]+L(seg,at)[7])
rows=[]
def add(g,q,u,m,e,rg,st_,change,src,kind='size',nd=3):
    """kind: size = verdict by percent; angle = by degrees; control = never worse than off"""
    d=m-e; lo,hi=rg; tol=.01*max(abs(lo),abs(hi)) if kind!='angle' else .5
    out=max(lo-m,m-hi,0)
    if out<=tol: v='fits'
    elif kind=='angle': v='off' if out<=5 else 'clearly wrong'
    elif kind=='control': v='off'
    else: v='off' if out<=.10*abs(e) else 'clearly wrong'
    rows.append({'group':g,'quantity':q,'unit':u,'model':round(m,nd),'evidence':round(e,nd),'range':[round(lo,nd),round(hi,nd)],'status':st_,'difference':round(d,nd),'difference_percent':None if kind=='angle' or e==0 else round(100*d/abs(e),1),'verdict':v,'what_to_change':change if v!='fits' else ('keep' if not change.startswith('*') else change[1:]),'source':src})
g='whole animal'
add(g,'total length, snout to tail tip along x','m',Q['total_length'],7.806,[6.88,8.04],'estimated','keep','gilmore1920, madsen1976')
add(g,'height of the hip joints','m',Q['height_hip'],1.703,[1.63,1.79],'estimated','1.703: follows from the shorter thigh','gilmore1920, bishop2018_part3')
add(g,'height of the back over the hips','m',Q['height_back_over_hips'],S(0,'top'),[2.01,2.19],'estimated','2.09','gilmore1920 plates 10, 13')
add(g,'highest point of the animal','m',Q['total_height'],2.264,[1.95,2.55],'chosen (pose of the neck)','lower with hips and neck base; crest top at 2.25','snively2013, gilmore1920')
add(g,'greatest width over the thighs','m',Q['total_width'],.682,[.60,.80],'estimated','0.68: hips closer together','gilmore1920, bates2009')
add(g,'hip height as share of the length','1',Q['hip_height_over_length'],1.703/7.806,[.204,.259],'estimated','follows','computed')
g='legs, joint to joint'
add(g,'hip to knee','m',Q['hip_knee'],dist('hip_L','knee_L'),[.655,.695],'estimated from measured bones','0.670 (0.70 if you keep the larger animal DINO 2560). The present 0.887 is the whole bone, and even that length was taken along its curve','gilmore1920, madsen1976 table 5 and plate 50')
add(g,'knee to ankle','m',Q['knee_ankle'],.737,[.715,.750],'estimated from measured bones','keep','gilmore1920, madsen1976 plate 51')
add(g,'ankle to base of toe III','m',Q['ankle_mtp'],dist('ankle_L','toe_III_base_L'),[.350,.375],'estimated from measured bones','keep','gilmore1920, madsen1976 plate 54')
add(g,'sum of the three','m',Q['leg_sum'],1.773,[1.72,1.82],'estimated','1.773','computed')
add(g,'shank as share of the thigh','1',Q['tibia_over_femur'],.7373/.6705,[1.03,1.14],'estimated','1.10: the shank must be the longest part of the leg','computed; whole bones 0.90 (0.87 to 0.96)')
add(g,'foot as share of the thigh','1',Q['metatarsus_over_femur'],.3653/.6705,[.51,.57],'estimated','0.545','computed')
add(g,'distance between the hip joints','m',Q['width_hip_pitch'],.24,[.22,.27],'measured','0.24: middles of the sockets 0.238 to 0.243 on the sacrum of this animal (plate 10)','gilmore1920 plate 10')
add(g,'distance between the knees','m',Q['width_knee'],.384,[.368,.46],'estimated','0.384: just clear of the pubic boot (185 mm wide)','gilmore1920 plate 46')
add(g,'distance between the ankles, standing','m',Q['width_ankle'],.38,[.24,.50],'chosen','keep','skeleton tables')
add(g,'distance between the bases of toe III, standing','m',Q['width_mtp'],.38,[.24,.50],'chosen','keep','skeleton tables')
g='standing angles'
add(g,'thigh ahead of straight down','deg',Q['angle_thigh_from_vertical'],25,[15,32],'estimated','keep','bishop2018_part3','angle',1)
add(g,'shank behind straight down','deg',Q['angle_shank_from_vertical'],-25,[-30,-18],'estimated','keep','bishop2018_part3','angle',1)
add(g,'metatarsus ahead of straight down','deg',Q['angle_metatarsus_from_vertical'],13,[8,20],'estimated','keep','bishop2018_part3','angle',1)
add(g,'knee, inside angle','deg',Q['angle_knee_inside'],129.6,[122,145],'estimated','keep','bishop2018_part3','angle',1)
add(g,'ankle, inside angle','deg',Q['angle_ankle_inside'],142.3,[132,150],'estimated','keep','bishop2018_part3','angle',1)
add(g,'thigh leaning outward in the front view','deg',-Q['angle_thigh_inward'],6.2,[4,9],'estimated','6: comes with hips at 0.12 and knees at 0.192 m','bishop2018_part3','angle',1)
add(g,'hip height as share of the leg sum','1',Q['hip_height_over_leg_sum'],1.703/1.773,[.92,.99],'estimated','keep','computed')
g='feet'
c={r[0]:r for r in FT['claws_with_horn']['rows']}
tl=lambda t: float(np.linalg.norm(np.array(c[t][4])-pt('toe_%s_base_L'%t)))
add(g,'toe II, base joint to claw tip','m',Q['toe_ii_length_skin'],tl('II'),[.30,.35],'estimated','keep','gilmore1920 p. 75, madsen1976 plate 54')
add(g,'toe III, base joint to claw tip','m',Q['toe_iii_length_skin'],tl('III'),[.375,.42],'estimated','0.39','gilmore1920 p. 75, madsen1976 plate 54')
add(g,'toe IV, base joint to claw tip','m',Q['toe_iv_length_skin'],tl('IV'),[.28,.33],'estimated','keep','gilmore1920 p. 75, madsen1976 plate 54')
add(g,'toe II, turned inward','deg',-Q['toe_ii_direction_skin'],15,[10,30],'estimated','keep','razzolini2017','angle',1)
add(g,'toe IV, turned outward','deg',Q['toe_iv_direction_skin'],21,[14,31],'estimated','keep','razzolini2017','angle',1)
add(g,'sole with the claw of toe III, rear pad to claw tip','m',Q['foot_length_skin'],.469,[.44,.50],'estimated','0.47','razzolini2017, gilmore1920')
add(g,'width over the claw tips II to IV','m',Q['foot_width_skin'],.327,[.29,.36],'estimated','keep','joint table')
for t,k in(('II','claw_toe_ii'),('III','claw_toe_iii'),('IV','claw_toe_iv'),('I','claw_toe_i')): add(g,'claw of toe %s with horn, joint to tip'%t,'m',Q[k][0],c[t][2]/1000,[c[t][1]*1.1/1000,c[t][1]*1.3/1000],'bone estimated, horn chosen','%.3f'%(c[t][2]/1000),'madsen1976 plate 54')
add(g,'base of toe III above the ground','m',.0445,.075,[.065,.085],'estimated','0.075: middle of the joint over a pad 20 to 25 mm thick','gilmore1920, madsen1976 plate 54')
add(g,'claw tip of the first toe above the ground','m',Q['hallux_height'],.040,[.03,.12],'estimated','keep','joint table')
g='trunk and hips'
add(g,'greatest depth of the trunk','m',Q['trunk_depth_max'],1.086,[1.05,1.13],'estimated','keep','chure_loewen2020 Fig. 3E, gilmore1920')
add(g,'greatest width of the trunk without limbs','m',Q['trunk_width_max'],.624,[.54,.76],'estimated','0.62: too much of a barrel','madsen1976 plates 39, 40; bates2009, dempsey2025')
add(g,'depth divided by width of the trunk','1',Q['trunk_depth_max']/Q['trunk_width_max'],1.086/.624,[1.42,2.0],'estimated','1.74','computed')
add(g,'back above the hip joints','m',Q['height_back_over_hips']-Q['height_hip'],S(0,'top')-1.703,[.35,.42],'estimated','0.383: spine tips of the hip vertebrae 0.36 m above the joints, + 15 to 25 mm','gilmore1920 plates 10, 13')
add(g,'lowest point of the trunk below the hip joints','m',Q['height_hip']-Q['height_belly_min'],1.703-.996,[.67,.74],'estimated','0.71: the pubic boot hangs 0.68 m below the hip joints and shapes the belly line','gilmore1920 Fig. 46, plate 13')
add(g,'width of the body at the hip joints, without thighs','m',2*MS(0,'half'),2*S(0,'half'),[.46,.58],'estimated','0.50','gilmore1920 plate 10')
add(g,'hip joints to the base of the neck, along x','m',Q['hips_to_neck_base_x'],1.495,[1.45,1.54],'estimated from measured vertebrae','1.495: 14 back vertebrae and the front of the sacrum','gilmore1920 p. 43 to 46')
add(g,'neck base above the hip joints','m',.21,1.791-1.703,[.03,.16],'estimated','0.088','gilmore1920, snively2013')
g='shoulder and arm (skin only in the model)'
add(g,'shoulder joint ahead of the hip joints','m',Q['arm_shoulder'][0],1.310,[1.24,1.36],'estimated','1.31','senter_robins2015, dempsey2025, chure_loewen2020')
add(g,'shoulder joint against the hip joints, up','m',Q['arm_shoulder'][2]-Q['height_hip'],1.423-1.703,[-.31,-.24],'estimated','0.28 m BELOW the hip joints; the model has it 0.145 m above them','senter_robins2015, dempsey2025')
add(g,'distance between the shoulder joints','m',Q['shoulders_apart'],.37,[.32,.44],'estimated','keep','skeleton tables')
add(g,'shoulder to elbow','m',Q['arm_upper_length'],.272,[.262,.282],'estimated from the measured bone (310 mm)','0.272: the arm is twice too long','gilmore1920 p. 61')
add(g,'elbow to wrist','m',Q['arm_forearm_length'],.248,[.238,.258],'estimated from the measured bones','0.248','gilmore1920 p. 61, 62')
add(g,'elbow, inside angle','deg',Q['arm_elbow_angle'],94,[79,110],'estimated','94','senter_robins2015, liang2024','angle',1)
add(g,'hand, wrist to claw tip of finger II along the bones','m',Q['hand_palm_length']+Q['finger_2_length'],.125+.0953+.0878+.113,[.40,.45],'estimated from measured bones','0.42','gilmore1920 p. 63')
add(g,'thumb claw with horn, joint to tip','m',Q['claw_finger_1'][0],.140,[.129,.171],'bone measured (118 mm), horn chosen','0.14: it must be the largest claw of the animal','gilmore1920 plate 7')
add(g,'claw of finger II with horn, joint to tip','m',Q['claw_finger_2'][0],.113,[.104,.138],'bone measured, horn chosen','0.113','gilmore1920 p. 63')
add(g,'claw of finger III with horn, joint to tip','m',Q['claw_finger_3'][0],.073,[.066,.088],'bone measured, horn chosen','keep','gilmore1920 p. 63')
g='neck'
add(g,'neck base to skull joint, straight','m',Q['neck_chord'],dist('skull_on_neck','jaw')*0+float(np.hypot(2.245-1.495,2.114-1.791)),[.78,.85],'estimated from measured vertebrae','0.817','gilmore1920 p. 43')
add(g,'neck along its curve','m',Q['neck_length_along_curve'],.836,[.80,.87],'estimated from measured vertebrae','0.84','gilmore1920 p. 43')
add(g,'slope of the neck as a whole','deg',Q['neck_chord_angle'],23.3,[10,40],'estimated (pose)','keep','snively2013','angle',1)
nb=Q['neck_base_height_width']; nm=Q['neck_middle_height_width']; nh=Q['neck_behind_head_height_width']
add(g,'depth at the neck base','m',nb[0],S(1.497,'top')-S(1.497,'bottom'),[.48,.57],'estimated','0.52','chure_loewen2020 Fig. 3E')
add(g,'width at the neck base','m',nb[1],2*S(1.497,'half'),[.32,.44],'chosen','0.38','skeleton tables')
add(g,'depth at the middle of the neck','m',nm[0],N(1.84,'top')-N(1.84,'bottom'),[.49,.58],'estimated','keep','chure_loewen2020 Fig. 3E')
add(g,'width at the middle of the neck','m',nm[1],2*N(1.84,'half'),[.24,.34],'chosen','0.30','skeleton tables')
add(g,'depth right behind the head','m',nh[0],N(2.20,'top')-N(2.20,'bottom'),[.38,.45],'estimated','keep','snively2013')
add(g,'width right behind the head','m',nh[1],2*N(2.20,'half'),[.24,.30],'estimated','keep','gilmore1920 p. 25')
g='head'
add(g,'skull joint to snout tip','m',Q['head_length_to_neck_joint'],.637,[.61,.66],'estimated from measured bones','0.637','gilmore1920 p. 25, madsen1976')
add(g,'head as share of the total length','1',Q['head_length_to_neck_joint']/Q['total_length'],.637/7.806,[.076,.096],'estimated','0.082','computed')
add(g,'greatest depth with crest and lower jaw','m',Q['head_height_max'],.447,[.42,.47],'estimated','0.45','gilmore1920, madsen1976')
add(g,'greatest width','m',Q['head_width_max'],.314,[.30,.335],'estimated','0.314','gilmore1920 plate 3')
for k,s_,x in((2,25,493),(3,50,333.5),(4,75,174)):
    add(g,'depth at %d percent from snout to skull joint'%s_,'m',Q['head_height_%d'%k],(max(headf('top_midline_skin',x),headf('roof_edge_skin_z',x))-headf('jaw_skin_lower_edge_z',x))/1000,[(max(headf('top_midline_skin',x),headf('roof_edge_skin_z',x))-headf('jaw_skin_lower_edge_z',x))/1000*i for i in(.94,1.06)],'estimated','narrower and shorter head: tables head.*','head tables')
    add(g,'width at %d percent from snout to skull joint'%s_,'m',Q['head_width_%d'%k],2*headf('widest_skin_y',x)/1000,[2*headf('widest_skin_y',x)/1000*i for i in(.93,1.07)],'estimated','%.2f'%(2*headf('widest_skin_y',x)/1000),'head tables')
add(g,'snout tip to middle of the eye','m',Q['snout_to_eye'],.490,[.475,.505],'estimated','0.49','gilmore1920, chure_loewen2020')
add(g,'snout tip to middle of the nostril','m',Q['snout_to_nostril'],.044,[.03,.06],'estimated','0.044: the nostril sits at the front corner of its opening','witmer2001')
add(g,'snout tip to ear','m',Q['snout_to_ear'] if 'snout_to_ear' in Q else Q['head_length_to_ear'],.662,[.64,.69],'estimated','0.66','head tables')
add(g,'mouth line, corner to front','m',Q['mouth_line_length'],.394,[.371,.426],'chosen','0.39: the corner lies 26 mm behind the last upper tooth, not under the ear','head tables')
add(g,'outer face of one eye to the other','m',Q['eyes_apart'],.210,[.19,.23],'estimated','0.21','head tables')
add(g,'visible eye, length','m',Q['eye_width_height'][0],.038,[.032,.048],'chosen','keep','chure_loewen2020')
g='tail'
add(g,'first tail joint behind the hip joints','m',-Q['joint_tail_base'][0],.290,[.27,.31],'estimated from measured vertebrae','0.29: end of the sacrum','gilmore1920 p. 46')
add(g,'tail from its first joint to the tip','m',Q['tail_length_from_joint'],4.639,[3.70,4.86],'estimated','*4.64 if the hips move forward to their place; 3.88 is inside the range','madsen1976, gilmore1920')
add(g,'tail tip against the hip joints, up','m',Q['height_tail_tip']-Q['height_hip'],1.673-1.703,[-.5,.4],'chosen','keep','skeleton tables')
for x,a,b_ in((-.52,.08,.15),(-1.2,.08,.15),(-2.05,.09,.15),(-3.0,.10,.18),(-4.0,.12,.20)):
    e1=S(x,'top')-S(x,'bottom'); e2=2*S(x,'half')
    add(g,'depth of the tail %.2f m behind the hips'%-x,'m',MS(x,'top')-MS(x,'bottom'),e1,[e1*(1-a),e1*(1+a)],'estimated','%.2f: spines above and chevrons below set it'%e1,'madsen1976 plates 28 to 36')
    add(g,'width of the tail %.2f m behind the hips'%-x,'m',2*MS(x,'half'),e2,[e2*(1-b_),e2*(1+b_)],'estimated','%.2f'%e2,'madsen1976, bates2009, dempsey2025')
g='flesh of the leg'
def leg(n,key,seg,at,r1,r2,note):
    a,b_=Q[key]; e1,e2=th(seg,at); add(g,n+', front to rear','m',a,e1,[e1*(1-r1),e1*(1+r1)],'estimated',('%.3f'%e1)+note,'chure_loewen2020 Fig. 3E, dempsey2025'); add(g,n+', side to side','m',b_,e2,[e2*(1-r2),e2*(1+r2)],'estimated',('%.3f'%e2)+note,'gilmore1920, madsen1976, dempsey2025')
leg('middle of the thigh','leg_thigh_thickness','thigh',.5,.10,.15,''); leg('knee','leg_knee_thickness','thigh',1,.10,.15,''); leg('calf','leg_shank_calf_thickness','shank',.25,.10,.15,''); leg('middle of the shank','leg_shank_thickness','shank',.5,.10,.12,''); leg('shank above the ankle','leg_shank_low_thickness','shank',.8,.10,.12,''); leg('middle of the metatarsus','leg_metatarsus_thickness','metatarsus',.5,.10,.10,': the three bones side by side are 118 mm wide, the skin of the model only 82')
g='weight'
add(g,'whole animal','kg',Q['mass_total'],1230,[1000,1700],'estimated','*1,229 with the tables of this pack','sections; bates2009, snively2019, dempsey2025',nd=1)
add(g,'trunk with arms','kg',Q['mass_pelvis'],508.6,[400,640],'estimated','*509','sections',nd=1)
add(g,'neck','kg',Q['mass_neck'],85.4,[65,110],'estimated','*85','sections; snively2013',nd=1)
add(g,'head','kg',Q['mass_head'],42.4,[36,50],'estimated','42','head volume 0.043 m3 x 990; snively2013',nd=1)
add(g,'tail','kg',Q['mass_tail'][0],356.4,[230,390],'estimated','*356','sections; bates2009, dempsey2025',nd=1)
add(g,'one thigh','kg',Q['mass_l_thigh'],78.9,[62,120],'estimated','79','sections; bates2009, dempsey2025',nd=1)
add(g,'one shank','kg',Q['mass_l_shin'],27.5,[21,38],'estimated','*27.5','sections',nd=1)
add(g,'one metatarsus','kg',Q['mass_l_metatarsus'],7.5,[6,9.5],'estimated','*7.5','sections',nd=1)
add(g,'toes of one foot','kg',Q['mass_l_foot'],4.1,[3.2,6],'estimated','*4.1','sections',nd=1)
add(g,'density that trunk weight and trunk skin give','kg/m3',Q['volume_trunk'][1],811,[740,1000],'estimated','811: comes with the narrower trunk','snively2019, bates2009','size',0)
add(g,'density of the rear tail','kg/m3',Q['volume_tail_distal'][1],1060,[1000,1100],'estimated','1,060: 1,849 is denser than flesh and bone can be','snively2019','size',0)
add(g,'density of the neck','kg/m3',Q['volume_neck'][1],930,[850,1000],'estimated','930','snively2019','size',0)
add(g,'centre of mass ahead of the hip joints','m',Q['com_from_hips'][0],.084,[0,.31],'estimated','*0.084 with the tables of this pack','sections; bates2009, dempsey2025')
add(g,'centre of mass below the hip joints','m',-Q['com_from_hips'][1],.139,[.10,.26],'estimated','0.139: weight sits lower once neck, tail base and thighs are right','sections; bates2009 0.141')
add(g,'centre of mass ahead of the base of toe III','m',Q['com_ahead_of_toe_base'],.032,[.02,.15],'estimated','*0.032; stands (tested)','sections')
g='joint limits (control)'
add(g,'thigh farthest back','deg',Q['range_thigh_from_vertical'][0],-40,[-45,-35],'chosen','-40','manafzadeh2021 (Coelophysis, bones only -60)','control',1)
add(g,'thigh farthest forward','deg',Q['range_thigh_from_vertical'][1],83,[75,90],'estimated','+83 (90 from straight down only when resting)','manafzadeh2021','control',1)
add(g,'knee most bent, inside angle','deg',Q['range_knee_inside'][0],45,[36,55],'estimated','45','manafzadeh2021','control',1)
add(g,'knee straightest, inside angle','deg',Q['range_knee_inside'][1],175,[165,180],'estimated','keep','manafzadeh2021','control',1)
add(g,'ankle most bent, inside angle','deg',Q['range_ankle_inside'][0],62,[55,75],'estimated','keep','manafzadeh2021','control',1)
add(g,'ankle straightest, inside angle','deg',Q['range_ankle_inside'][1],175,[165,180],'estimated','keep','manafzadeh2021','control',1)
add(g,'leg swung inward from standing','deg',21.8,11.2,[9,13],'chosen','11: farther in the knee meets the pubic boot','gilmore1920 plate 46','control',1)
add(g,'leg swung outward from standing','deg',21.8,23.8,[20,45],'chosen','keep','manafzadeh2021','control',1)
g='walk (control)'
add(g,'speed','m/s',.349,1.33,[.95,1.6],'estimated','1.0 to 1.4; 0.35 is creeping','razzolini2016, bishop2017, vanbijlert2021','control')
add(g,'stride, left print to left print','m',.350,2.0,[1.8,2.4],'estimated','2.0','razzolini2016, lockley_mickelson1997','control')
add(g,'time of a stride','s',1.0,1.5,[1.4,2.2],'chosen','1.5','computed','control')
add(g,'share of the stride on the ground','1',.816,.70,[.65,.78],'estimated','0.70','ren_hutchinson2008, grossi2014','control')
add(g,'distance between the lines of the feet','m',.422,.16,[.08,.27],'estimated','0.16 to 0.25, possible only with hips 0.24 m apart','razzolini2017','control')
add(g,'height of the swinging foot','m',.062,.058,[.03,.10],'chosen','keep','movement tables','control')
add(g,'hips up and down, in all','m',.0018,.036,[.024,.04],'estimated','0.036','ren_hutchinson2008','control',4)
cnt={v:sum(r['verdict']==v for r in rows) for v in('fits','off','clearly wrong')}; cnt['all']=len(rows)
if __name__=='__main__':
    print(cnt)
    for r in rows: print(r['group'][:12],'|',r['quantity'],'|',r['model'],'|',r['evidence'],r['range'],'|',r['difference_percent'],'|',r['verdict'],'|',r['what_to_change'][:60])

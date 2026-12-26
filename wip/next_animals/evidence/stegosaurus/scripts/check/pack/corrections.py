"""List of the main things that the check changed: part, first version, now, why, source. The numbers under "now" are read from the tables of the pack."""
def block(E):
    R=E['recommendation']; S={q['what']:q for q in R['size']['rows']}; F=R['feet_on_the_ground']; V=R['volume_and_mass']; T=R['small_rig']['totals']; P=R['plates']['rows']; K=R['spikes']['rows']
    J={(q['joint'],q['motion']):q['limit'] for q in R['joint_limits']['rows']}; com=R['masses']['centre_of_mass']; sh=R['masses']['share_on_the_hind_legs_standing']; Z={q['zone']:q for q in R['small_armour']['zones']}
    pose={q['what']:q for q in R['standing_pose']['rows']}; five=[q['number'] for q in P if q['number'] in(1,2,3,4,7,8)]
    o=[]
    def a(part,was,now,why,source,kind='corrected'): o.append(dict(part=part,first_version=was,now=now,why=why,source=source,check=kind))
    side=round(sum(w*n for w,n in((1.5,5),(2,14),(4,26))),1); strike=[q for q in R['named_poses']['rows'] if q['key']=='striking'][0]['sums_deg']['tail to the left']
    a('tail, limit to each side','187.5 deg','%.1f deg; %.0f for a strike'%(side,strike),'at 187 deg no plate touches another, but the skin would slide 3 to 4.5 cm under the long plate feet; the only drawing with plates bends 85 deg','C98 Fig. 5B; own contact test')
    a('neck up; tail down','40; 90 deg','%.0f; %.0f deg'%(4*4+3*2+6*1,45*1.8),'with the horn on, plates 6 and 8 cut into each other above that; the same limit keeps the tail plates free','own contact test')
    a('weight','1,600 kg (1,500 to 2,060)','{:,} kg ({:,} to {:,})'.format(V['weight_kg'],*V['weight_range_kg']),'sum of the published parts of this very skeleton; the 1,560 kg of the older study may stay','D25, B15')
    a('centre of mass; weight on the hind legs','0.42 m ahead, 0.12 below; 65 %%'.replace('%%','%'),'%.2f to %.2f m ahead, %.2f to %.2f below; %.0f %% (%.0f to %.0f)'%(*com['ahead_of_the_hip_joints_m'],*com['below_the_hip_joints_m'],100*sh['value'],100*sh['range'][0],100*sh['range'][1]),'two models had been mixed','D25')
    a('length along the backbone','5.56 m','%.2f m'%S['length along the backbone, beak tip to tail tip']['value'],'shorter than the straight length: added up again','M15-S1')
    a('soles, length x width','hind 380 x 285, fore 177 x 270 mm','hind %d x %d, fore %d x %d mm'%(F['hind']['length_mm'],F['hind']['width_mm'],F['fore']['length_mm'],F['fore']['width_mm']),'bones with horn, side cover and pad; the older ones followed rules for track makers (hip height divided by 4)','M15, G14')
    a('hind feet in the bone file and the sections','straight ahead','turned %d deg outward'%F['hind']['turned_outward_deg'],'the text said so, the tables did not','Castanera2024')
    a('shoulder blades','8 to 12 cm off the ribs, as in the mount','turned 8 deg inward about the shoulder joint, upper end at (1.144, 0.302, 1.540)','they stuck out of the skin','M15-S1')
    a('ribs D3 to D9','lower ends up to 21 cm out of the skin','bent in','straightened by crushing','B15')
    a('sections of the body','37 stations','%d stations, seven changed'%len(R['body_stations']['rows']),'bones stood out at shoulders and hip blades','M15-S1')
    a('sections of the head','plain ellipses','exponent %.1f; tops at the rear up to 22 mm higher'%R['head']['stations']['exponent'],'brow and cheek corners lay bare','M15-S1')
    a('feet of the plates','base middle 7 to 14 mm from the midline','5 mm farther out (1 to 4, 7, 8), 10 mm (5, 6, 13 to 19)','smallest move that keeps all limits free with the horn on','own contact test')
    a('plate 14','taken as certain ("19 plates", labelled measured)','chosen, a separate object','18 plates were found; one of two studies takes them for the whole series','GA20 p. 333')
    a('horn of the spikes','90 mm beyond the bone, 466 to 490 mm long','%d mm beyond the bone, %d to %d mm long'%(K[0]['horn_beyond_the_bone_tip_mm'],min(q['living_length_mm'] for q in K),max(q['living_length_mm'] for q in K)),'the only argument from Stegosaurus itself says less than 10 mm, the old drawings about 40','GA20 p. 362, G14')
    a('bony grains of throat and neck','one kind, 13 mm','throat %d mm, close; sides of the neck %.1f mm'%(Z['throat']['median_mm'],Z['sides of the neck']['median_mm']),'two finds from two places of the body','C98 p. 142, G14 pl. 22')
    a('knee; elbow; elbow beside the shoulder joint','166; 136 deg; 0.05 m','%d; %d deg; %.2f m'%(pose['knee, inside angle']['value'],pose['elbow, inside angle']['value'],pose['elbow farther from the midline than the shoulder joint']['value']),'did not agree with the table of joints','M15-S1')
    a('upper arm, inward','15 deg','%d deg'%-J[('upper arm','in / out')][0],'the walk needs 17; the relative Kentrosaurus had about 50','ML10 p. 227')
    a('face','"too short": eye socket 210 to 215 mm behind the beak tip','the scan is right: 182 to 185 mm','the long face came from photographs taken 30 to 40 deg from the front','M15-S1, L16','rejected')
    a('front spikes move with','Cd36','Cd35','the vertebra on which the pair stands','M15-S1')
    a('weight of adults','2.4 to 2.9 t','2.6 to 3.1 t','follows from the new weight','B15')
    a('height of the shoulder joints, range','0.80 to 0.90 in one table, 0.76 to 0.86 m in another','0.76 to 0.90 m everywhere','one range for one thing','M15-S1')
    return o

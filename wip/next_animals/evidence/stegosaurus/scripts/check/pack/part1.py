# measurements: merge, check labels, corrections, additions, rejected list
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack')
from lib import *
def build():
    S=load('skeleton.json'); M=load('movement.json'); F=load('surface.json'); X=load('work_check/fixed.json')['rec']
    out=[]; rejected=[]; C=lambda n: ('confirmed',n); K=lambda n: ('corrected',n); N=lambda n: ('not checkable',n)
    # the sums of the printed vertebra lengths are added up again here
    sm={'sum_neck_bodies':r'T1_(Atlas|Axis|CV\d+)_centrum_length$','sum_back_bodies_D1_D13':r'T1_D\d+_centrum_length$','sum_tail_bodies_measured':r'T1_CD\d+_centrum_length$'}
    val={q['id']:q['value'] for q in S['measurements']}
    def total(p): return sum(v for k,v in val.items() if re.match(p,k) and isinstance(v,(int,float)))
    for q in S['measurements']:
        q=copy.deepcopy(q); i=q['id']; q['pack']='skeleton'
        if re.match(r'T[1-5]_',i):
            c=C('printed table of M15 read again (527 values compared, all agree)')
            if i in('T4_plate_12_height','T4_plate_13_height'): c=C('the printed value is right, but it is the greatest measure of the bone in any direction, NOT the standing height: use P%s_height'%i[8:10])
            elif i in('T4_plate_5_height','T4_plate_11_height','T4_plate_11_length_front_to_back','T4_plate_18_length_front_to_back'): c=C('printed value read again; the photograph differs by 4 to 10 per cent, see conflicts')
        elif i in sm:
            t=total(sm[i]); c=C('added up again: %d mm'%t) if abs(t-q['value'])<.6 else K('added up again: %d instead of %s mm'%(t,q['value'])); q['value']=round(t) if c[0]=='corrected' else q['value']
        elif i.startswith('B15'): c=C('read again in the paper or its tables S1 to S4')
        elif i.startswith('D25'): c=C('read again in the paper and its data file (74 values)')
        elif i.startswith('SCAN'): c=C('bone lengths measured again on the scan')
        elif i in('P14_height','P14_length','P14_thickness_by_height','P14_thickness_from_edge'): c=C('right as the size of the REPLICA; not a fossil: do not use as evidence'); 
        elif re.match(r'P\d\d_(height|length|apex|ends)',i): c=C('overlay on the photograph looked at; within 4 per cent of Table 4 except where the table gives a slanting measure')
        elif re.match(r'P\d\d_thickness',i): c=C('measured again on the scan by a second method (base, middle, top): agrees within 2 to 5 mm')
        elif re.match(r'P\d\d_mount_place',i): c=C('seen on the scan; it is the place in the MOUNT, not the recommended one')
        elif i.startswith('SP_'): c=C('outline looked at; length agrees with Table 5 within 4 mm')
        elif i=='G14_positions':
            q['value']=[str(v).replace(' (plate shifted)','') for v in q['value']]; c=K('the words "(plate shifted)" at plate 14 are not in Gilmore: removed. The vertebra numbers are as printed')
        elif i.startswith('G14'): c=C('read again on the page image')
        elif i=='plate_places':
            c=K('recommended places kept; bases moved 0 to 10 mm outward, see recommendation.plates')
        elif i=='plate_14_recommended':
            q['status']='chosen'; q['note']='this plate was never found. M15 infer it from a gap; Galton 2020 holds that it never existed (18 plates). If it is put on: defensible 510 x 470 (museum replica) to 690 x 670'; c=K('label changed from estimated to chosen: the plate itself is in dispute')
        elif i=='SK_toothrow_type': q['where']='G14 pp. 35 and 38 (upper tooth row 129 mm, lower 114 mm, No. 4935)'; c=K('value right, page corrected')
        elif i=='SK_length': c=C('L16 text: 375 mm')
        elif i.startswith('SK_'): c=C('skull views of the scan and Gilmore\'s pages looked at again')
        elif i.startswith('SPN_'): c=C('vertebra middles taken again from the scan; beak tip to tail tip along the backbone 5.84 m, straight 5.70 m')
        elif i=='GIR_scapula_place':
            q['value']='upper end of the blade at (1.144, +-0.302, 1.540) m after a turn of 8 degrees inward about the shoulder joint'; q['unit']='m'; c=K('the place given before left the coracoids 51 mm and the upper blades up to 24 mm outside the skin; turned 8 degrees inward (chosen) and the skin widened')
        elif i.startswith('GIR_'): c=C('joint centres and points found again on the scan (ball fit on the thigh bone: hip to knee 0.760 to 0.767 m)')
        elif i=='RIB_ends':
            q['note']=(q.get('note','')+' Checker: in standing_bones_checked.npz the lower ends are bent in: D3 208, D4 184, D5 96-136, D6 76-88, D7 16-20, D8 48, D9 20 mm').strip(); c=K('the ribs are bent in the checked bone file so that none stands out of the skin')
        elif i.startswith('RIB_'): c=C('read again (Table 2 and p. 40 ff. of M15; rib list of G14)')
        elif i in('LIMB_slices_hind','LIMB_slices_fore'): c=K('widened where bones stood out (shin, ankle, foot; crest of the upper arm, wrist, hand): use recommendation.limb_slices'); q['value']='see recommendation.limb_slices'
        elif i.startswith('LIMB_bone_cover'): q['value']='see recommendation.bones_under_the_skin'; c=K('computed again over the corrected skin')
        elif i.startswith('LIMB_'): c=C('computed again from the scan and from Table 3 of M15')
        elif i=='FOOT_sole': q['value']=[330,297]; q['unit']='mm (length, width) before the turn of 20 degrees'; c=K('width 285 changed to 297 mm: the bones with horn did not fit; range 300-380 x 250-300')
        elif i=='HAND_sole': q['value']=[195,290]; q['unit']='mm (length, width) before the turn of 20 degrees'; c=K('205 x 300 changed to 195 x 290 mm after joining with the track evidence; range 177-205 x 240-300')
        elif i.startswith(('FOOT_','HAND_','TAIL_','COM_','MASS_','GIR')): c=C('read again in the named source or measured again on the scan')
        elif i=='BODY_stations': q['value']='see recommendation.body_stations'; c=K('39 stations: two new (x 1.02, 1.18), seven changed (0.32, 0.42, 0.50, 1.10, 1.25, 1.38, 1.50)')
        elif i=='HEAD_stations': q['value']='see recommendation.head.stations'; c=K('sections are superellipses of exponent 3.2, not ellipses: the brow and cheek corners stood out')
        elif i=='BODY_volumes': q['value']={'all without plates':1.8096,'tail':.2335,'hips':.7261,'ribs':.5124,'shoulders':.0951,'neck':.0442,'each hind limb outside the trunk':.0566,'each fore limb outside the trunk':.0388}; q['unit']='m3'; c=K('integrated again over the corrected sections')
        elif i=='BODY_mass_recommended': q['value']=1680; q['note']='sum of the published segments of this animal (D25, 1,675.7 kg) = 0.93 times the skin volume here; range 1,560 to 2,120 kg (all published estimates for this animal); the 1,560 kg of the main project may stay'; c=K('1,600 changed to 1,680 kg')
        elif i=='BODY_centre_of_mass': q['value']={'ahead of the hip joints':[.38,.43],'below them':[.13,.18]}; q['unit']='m'; c=K('0.384 / 0.23 changed: D25 gives 0.381 and 0.428 m ahead, 0.134 and 0.178 m below')
        elif i=='BODY_mass_own': c=C('computed again: 1,719 kg at 950 and 1,810 kg at 1,000 kg/m3; with the densities of D25 about 1,613 kg')
        elif i=='BODY_weight_share': c=C('computed again from the centre of mass and the middles of the soles: 61 to 70 per cent on the hind legs')
        else: raise SystemExit('no rule for '+i)
        q['check'],q['check_note']=c; out.append(q)
    for q in M['measurements']:
        q=copy.deepcopy(q); i=q['id']; q['pack']='movement'
        if i=='com_dempsey_height': q['value']=[.134,.178]; q['unit']='m below the hip joints (isometric, allometric)'; q['note']='0.090 to 0.178 m over all six models of D25'; c=K('isometric 0.134, allometric 0.178 m; the older value mixed the models')
        elif i=='chasmo_elbow': q['note']=(q.get('note','')+' Checker: late upper arm 24 degrees, not 25').strip(); c=K('24 degrees instead of 25 for the late position of the upper arm')
        elif i in('plate_contact_recommended','plate_rest_gap','plate_clearance_poses','plate_contact_moved','plate_clearance_moved'): c=K('replaced by the contact test of the checker with the moved bases, horn and final limits: recommendation.plates_and_motion.gaps_mm')
        elif i=='plate_base_move': q['value']='outward by 5 mm (plates 1-4, 7, 8), 10 mm (5, 6), 0 (9-12), 10 mm (13-19)'; c=K('5 and 6 need 10 mm, not 5')
        elif i in('tail_side_reach','tail_up_reach','tail_down_reach','strike_speed','feed_high_quad','neck_side_reach'): c=K('computed again with the final joint limits: recommendation.named_poses'); q['value']='see recommendation.named_poses and recommendation.joint_limits'
        elif i=='feed_low_pose': c=C('computed again with an own chain: beak tip at z 0.204 m, eye 0.43 m')
        elif i=='eleph_joint_share': c=N('only the abstract could be opened')
        elif i=='alexander_speed': c=C('formula read as printed in Castanera2024; Alexander 1976 itself was not opened')
        elif i.startswith('kentro'): c=C('read again in the paper; Kentrosaurus, not Stegosaurus')
        elif i.startswith('track') or i in('phase_from_tracks','stride_scatter','hands_wider_ratio'): c=C('read again in the paper or its data table')
        elif i.startswith('proj_'): c=C('measured again with mujoco')
        elif i.startswith(('eleph','mammal','hippo','horse')): c=C('read again in the paper; living model, not a stegosaur')
        elif i.startswith(('joint_','spacing_','bone_','straight','ankle','hand_height','mount_','stand_','wheelbase','reach_','stride_vs','elbow_out','facet','rear_','feed_','strike_com')): c=C('found or computed again from the scan and the recommended pose')
        elif i.startswith('plate_') or i in('gilmore_plate_sizes','spike_break_own'): c=C('read or measured again')
        else: c=C('read again in the named source')
        q['check'],q['check_note']=c; out.append(q)
    for q in F['measurements']:
        q=copy.deepcopy(q); i=q['id']; q['pack']='surface'
        if i=='sole_hind_recommended': q['value']='330 x 297 (300-380 x 250-300)'; q['unit']='mm'; c=K('380 x 285 changed: the bones with horn and pad reach 330 mm; 380 would need a heel pad of 0.15 m')
        elif i=='sole_fore_recommended': q['value']='195 x 290 (177-205 x 240-300)'; q['unit']='mm'; c=K('177 x 270 changed to the middle between tracks and the posed hand')
        elif i=='beak_len': q['where']='G14 pp. 34-35 (beak edge 61 mm, premaxillae 59 mm)'; c=K('value right, page corrected')
        elif i=='predentary_width': q['where']='G14 p. 40'; c=K('value right, page corrected')
        elif i=='toothrow': q['where']='G14 pp. 35 and 38'; c=K('value right, page corrected')
        elif i=='ossicle_DMNH2818': q['source']='C98'; q['value']='4-27'; q['unit']='mm across'; q['where']='p. 142 and Fig. 6'; q['note']='about 5 mm apart, somewhat hexagonal, in rosettes'; c=K('now read in Carpenter 1998 itself, not second hand')
        elif i=='hoof_edmontosaurus': c=C('same value as in the checked Triceratops pack; duck-bill, upper limit only')
        elif i=='spike_broken_share': c=C('5 of 51 (McWhinney et al. 2001, quoted by ML11 and GA20)')
        elif i=='sheath_spike_predicted': c=C('fit computed again; one nodosaur, not a stegosaur: see conflict on the horn of the spikes')
        elif q['source'].startswith(('Benz','Plochocki','Rhino','Sereno')): c=C('read again; living or other animal, not a stegosaur')
        else: c=C('read again in the named source or measured again on the figure')
        q['check'],q['check_note']=c; out.append(q)
    new=[
     meas('C98_ossicle_size','throat ossicles of the Denver skeleton: diameter; distance between them','4-27; about 5','mm','DMNH 2818','C98','p. 142','measured','printed','somewhat hexagonal, grouped in rosettes; lay beside the skull, still as a group'),
     meas('C98_ossicles_fig6','throat ossicles in the photograph: count; per m2; equal-area diameter median (10-90 %); share of the area covered; nearest neighbour centre to centre','36 in 216 cm2; 1,665; 22 (15-28, largest 29); 60 %; 20','mm','DMNH 2818','C98','Fig. 6, bar of ten 1 cm boxes','measured','outlines cut by brightness, overlay looked at (figures/chk_throat_ossicles_DMNH2818.png)','the upper left of the photograph has smaller ones (12-20 mm) with wider gaps'),
     meas('C98_patch','throat pavement in the quarry map: width and height','about 0.4 x 0.45','m','DMNH 2818','C98','Fig. 2, no scale','estimated','taken as 0.45 thigh lengths in the drawing, both ways',''),
     meas('C98_skin_depth','depth to which the largest plates sat in the skin of the back','up to 100','mm','DMNH 2818 and others','C98','p. 136','measured','printed: from the height of the rough scars on the bone','the plates sat in skin, not in muscle'),
     meas('C98_spike_thickness','first spike: thickness top to bottom, about 80 mm above its base',65,'mm','DMNH 1438 (animal of about the same size)','C98','p. 132','measured','printed','Sophie: 61 mm at 57 mm and 52 mm at 113 mm from the lowest point: agrees'),
     meas('C98_spike_angles','spikes in the drawings: outward from the tail axis, front; rear pair; rise above the tail','56-72; 31-38; 23-28','deg','DMNH 2818','C98','Figs 3, 5B, 5C','estimated','angles read on the drawings','text: they point backward and sideways'),
     meas('C98_tail_bend','sideways bend of the tail as drawn with plates: in all; front two thirds; last third','85; 22; 63','deg','Stegosaurus stenops, drawing','C98','Fig. 5B','estimated','centre line of the drawing digitised (figures/chk_tail_bend_carpenter1998.png)','0.9 per joint to Cd25, 3.0 per joint behind it. The drawing without plates (Fig. 5A, "hypothetical") bends about 200 deg'),
     meas('GA20_plate_count','number of plates of this animal',18,'plates','NHMUK PV R36730','GA20','pp. 332-333, Fig. 7','measured','printed: "the preserved 18 plates represent the complete series"','against M15 (19); the type USNM 4934 and DMNH 2818 have 17'),
     meas('GA20_spike_horn','horn of the tail spikes beyond the bone tip','less than 10','mm','51 Stegosaurus spikes','GA20','p. 362, quoting McWhinney et al. 2001','measured','printed; the argument: bone tips broke and healed, so the horn cannot have stood far beyond them','an argument, not a find; McWhinney et al. itself could not be opened'),
     meas('GA20_plate_depth','share of a plate that sat in the skin','basal third','of the height','Stegosaurus','GA20','p. 354, after Buffrenil et al. 1986','measured','printed','M15: lowest fifth on plate 13 of this animal; C98: up to 100 mm'),
     meas('CHK_plate_spacing','distance between neighbouring plates divided by their mean length, plates 10 to 16: with 19 plates; with 18; the type USNM 4934 (plates 10 to 14)','0.96; 1.20; 0.85-0.91','','NHMUK PV R36730 and USNM 4934','M15 G14','quarry map, tables','estimated','path along the back between the found places divided by the sum of the mean lengths','below 1 = the plates overlap in side view, as they do in every skeleton found in place: speaks for 19 plates'),
     meas('CHK_plate_facing','which way round the plates stand: outline of the pack against Galton 2020 Fig. 7B (left side view), equal sizes','same way round: 7, 11, 12, 13, 16; not to be told: 8, 9; the other way round: 10','','NHMUK PV R36730','GA20','Fig. 7B','measured','overlap of the outlines for every turn between -60 and 60 deg, straight and mirrored (0.90 to 0.95 for the best)','plate 13 stands turned by 9 to 12 deg against the pack'),
     meas('CHK_snout','front rim of the eye socket behind the beak tip, share of the head length','0.49-0.50 (182-185 mm)','','NHMUK PV R36730','M15-S1','true side view of the scanned skull','measured','measured on the straight side projection','the photographs that seem to show a longer snout are taken 30 to 40 deg from the front; type skull, crushed, 0.56'),
     meas('CHK_plate_thickness','plate thickness at base; middle; top','9-29; 7-20; 4-11','mm','NHMUK PV R36730','M15-S1','scan','measured','distance between the two faces on a 12 mm grid, plates turned base down','agrees with the pack within 2 to 5 mm'),
     meas('CHK_length_along_backbone','length along the backbone from the beak tip to the tail tip',5.84,'m','NHMUK PV R36730','M15-S1','vertebra middles of the posed scan','estimated','beak tip to neck joint 0.353, neck joint to C1 0.034, C1 to Cd46 5.402, rest of the tail 0.054 m','replaces 5.56 m, which was shorter than the straight length of 5.70 m','corrected','an older sum left out the gaps between neck, back, hips and tail'),
     meas('CHK_knee_to_ankle','knee joint to ankle joint, axes found by an own fit','0.520-0.537','m','NHMUK PV R36730','M15-S1','shin and thigh bone of the scan','measured','rolls of the thigh bone and of the ankle bones fitted by cylinders in two ways','the pack uses 0.520; all values lie within 3 per cent'),
     meas('CHK_front_spike_tips','bone tips of the front spikes with the tail raised to strike: left; right','see recommendation.named_poses','m','NHMUK PV R36730','M15-S1','own chain of all 71 joints','estimated','front pair carried by Cd35','the first version hung the front pair on Cd36 (1 to 2 cm off in the strike), a table made during the check on Cd39 (up to 0.10 m off)','corrected','carried by the vertebra on which the pair stands'),
     meas('CHK_walk_standin','what the walk of this pack asks of the arm: sideways spread of the upper arm (in, out); sideways tilt of the wrist (in, out); turn; elbow against standing','-17, 18; -16, 15; +-6; 37 more bent to 1 less','deg','stand-in rig of boxes with the joints, masses and soles of this pack','movement.json','walk.py of the shared kit','estimated','whole walk of three strides computed; every foot within 0.01 mm of its print','with the older limits (15 in, tilt +-8) the hands missed their prints by 10 to 27 mm'),
     meas('CHK_volume','volume inside the recommended skin without plates and spikes',1.81,'m3','NHMUK PV R36730','M15-S1','recommendation.body_stations and limb_slices','estimated','sections integrated along the body','1,719 kg at 950, 1,810 kg at 1,000 kg/m3'),
    ]
    for q in new: q['pack']='checker'
    out+=new
    rejected=[
     ('Table 4 "height" 785 mm for plate 13 and 535 mm for plate 12 as standing height','greatest slanting measure of the bone; standing height 616 and 487 mm','M15 Table 4 against Fig. 82 and the scan','the main project model builds plate 13 0.785 m tall from it'),
     ('scale bars of Figs 78 to 84 of M15 = 10 cm','5 cm','M15 captions against Table 4, Table 5 and the scan','with 10 cm all plates and spikes come out twice too large'),
     ('scale bar 50 mm in Fig. S4 of L16','not usable: the picture is an oblique view','L16','no length was taken from it'),
     ('replica plate 14 (514 x 466 mm) as a fossil measure','no fossil exists','M15','modelled by the museum'),
     ('"too short a face" of the skull on the mount','the scanned skull is right: front rim of the eye socket at 0.49 to 0.50 of the head','own side projection of the scan','the longer snout came from oblique photographs'),
     ('1.19 m (width of the hull of B15) as the width of the ribs','0.98 m over the ribs with skin, 1.32 m over the hip blades','B15 Fig. 1 against the scan','the hull is the convex wrap of all trunk bones'),
     ('shoulder joint 0.95 m above the ground','0.842 m; a fully straight fore leg reaches 0.88 to 0.90 m','M15-S1','would need a straight elbow'),
     ('whole bone lengths 868, 498, 450 and 312 mm as joint spacing','767, 520, 355 and 385 mm','M15 Table 3 against the scan','joint centres lie inside the bones; the forearm hinges on the longer ulna and the wrist bones'),
     ('"(plate shifted)" at plate 14 in Gilmore\'s list','not in the printed table','G14 p. 100','removed'),
     ('tail bend of 187 deg to each side as an everyday limit','139.5 deg (85 deg after C98 is as defensible)','C98 Fig. 5B, own contact test','the plates do not touch at 187, but the skin would slide 3 to 4.5 cm under the ends of the long bases'),
     ('neck fully up (2 and 4 deg per joint) with the horn on','1, 2 and 4 deg per joint from the shoulders to the head','own contact test','plates 6 and 8 cut into each other'),
     ('horn 90 mm beyond the bone of the spikes','40 mm chosen, range 5 to 130','GA20 p. 362, G14, Brown2017peerj','the only argument from Stegosaurus itself says less than 10 mm'),
    ]
    rejected=[dict(what=a,use_instead=b,source=c,why=d,check='rejected') for a,b,c,d in rejected]
    for q in out:
        if q['id']=='LIMB_angles': q['note']='knee 160 to 172 and elbow 110 to 145 defensible; the hind leg stands almost like a column, the fore leg is bent'
    return walk(out),walk(rejected)
if __name__=='__main__':
    import collections; o,rj=build(); print(len(o),collections.Counter(q['check'] for q in o),collections.Counter((q['pack'],q['check']) for q in o),len(rj)); print([ (q['id'],q['check_note']) for q in o if q['check']=='corrected'][:60])

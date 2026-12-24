from base import *
import json,os
def add():
    D['meta'].update(dict(animal='Stegosaurus stenops, NHMUK PV R36730',part='posture, joint ranges, armour against motion, walk, masses, behaviour',
      axes='x forward with x = 0 under the hip joints, y to the animal\'s LEFT, z up; metres and degrees unless a unit is given',
      sides='left and right are always the animal\'s own; plates and vertebrae are counted from the head backward: C1 atlas to C13, D1 to D14 (D14 fused to the sacrum), Cd1 to Cd46; atlas = C1, axis = C2, so the joint atlas/axis is C1/C2',
      joint_names='a joint is named by the two vertebrae it joins, e.g. C13/D1; Cd2 joint = Cd1/Cd2',
      limb_angles='upper and lower limb segments: angle from straight down, forward positive; knee, elbow: inside angle, 180 = straight; sole: heel up positive',
      bend_words='up = front end of the neck or rear end of the tail rises; down = it sinks; one word per thing: "ahead" = +x, "behind" = -x, "out" = away from the midline',
      vocabulary='measured = printed in the named work or measured by me on a scaled figure or the scan; estimated = computed or scaled; chosen = no evidence settles it',
      standing_skeleton='all computed poses use the standing skeleton of the bone researcher as saved on 24 December 2026, 21:39 UTC (skeleton.json and standing_bones_sophie.npz; copy in work/used_from_bone_researcher): if plate places or vertebra centres are changed there later, run scripts/mvg/plates_now.py, rigtable.py, plates_rec.py and plates_out.py again',
      individuals='every row names its individual; numbers of Kentrosaurus, elephants, horses and trackways are never numbers of Stegosaurus'))
    F=ROOT+'figures/'
    for n,s_,u in(('kentrosaurus_standing_posture_mallison2010_fig8.png','Kentrosaurus: neutral pose, preferred standing pose, neck raised; bar 50 cm','standing posture, level tail'),
      ('overlay_kentrosaurus_standing_posture.png','my digitised column and limb joints over Fig. 8b','check of the outline kentrosaurus_standing_column'),
      ('kentrosaurus_neck_rom_mallison2010_fig2.png','Kentrosaurus neck, sideways limits seen from above','neck range'),
      ('kentrosaurus_tail_sideways_mallison2010_fig9.png','Kentrosaurus tail bent sideways','tail range'),
      ('kentrosaurus_tail_vertical_mallison2010_fig10.png','Kentrosaurus tail raised and lowered','tail range up and down'),
      ('kentrosaurus_hindlimb_rom_mallison2010_fig11.png','Kentrosaurus hind limb range, rearing pose','hip and knee range; the 60 deg arc is the inside angle of the knee'),
      ('kentrosaurus_forelimb_rom_mallison2010_fig7.png','Kentrosaurus fore limb range','shoulder and elbow range'),
      ('kentrosaurus_shoulder_blade_and_ulna_mallison2010_fig3.png','Kentrosaurus shoulder-blade positions, ulnae','place of the shoulder'),
      ('stance_and_predicted_trackways_maidment_barrett2012_fig3.png','stance sketch and predicted trackway of stegosaurs (a to d)','elbows out; predicted hands inside the feet, contradicted by trackway 1CA'),
      ('overlay_trackway_1CA_deltapodus_ibericus.png','my points on the map of trackway 1CA','stride, pace, width, turn-out'),
      ('quarry_map_neck_and_back_NHMUK_R36730.png','quarry map, neck and back, enlarged from Maidment et al. 2015 Fig. 3','plates over which vertebra'),
      ('quarry_map_tail_NHMUK_R36730.png','quarry map, tail','plates over which vertebra'),
      ('overlay_backbone_and_joints_mount_right_NHMUK_R36730.png','scan of the mount from the right with the centre line of the backbone and my joint centres','joint centres, slope of the back; the right knee of the drawing uses the shank fit'),
      ('overlay_backbone_and_joints_mount_top_NHMUK_R36730.png','the same from above','sideways bend of neck and tail in the mount'),
      ('computed_walk_eight_moments_from_left.png','recommended walk drawn with the real bones, 8 moments of a stride','check of the walk by eye'),
      ('computed_walk_stick_figures.png','the same as stick figures, every 10 percent (blue hind, red fore, pale = right side)','check of the walk'),
      ('computed_pose_feeding_low.png','recommended pose: feeding low','named pose'),('computed_pose_head_high.png','recommended pose: head high','named pose'),
      ('computed_pose_tail_strike_top.png','recommended pose: tail bent to strike, from above','named pose'),('computed_pose_tail_strike_left.png','the same from the left','named pose'),
      ('computed_tail_limit_left_top.png','tail at its recommended sideways limit','joint limit'),('computed_neck_limit_left_top.png','neck at its recommended sideways limit','joint limit'),
      ('computed_rearing_45deg_not_recommended.png','rearing with the body at 45 deg, feet under the centre of mass (red circle in the trunk)','geometry only, a hypothesis'),
      ('sections_trunk_and_tail_gilmore1914_fig62_63.png','cross-sections of trunk and front of the tail with the plates, drawings modified from Lull','how far from the midline the bases may stand; the width of the flesh is not evidence'),
      ('skeleton_recommended_side_NHMUK_R36730.png','the recommended standing skeleton of the bone researcher (his figure)','the standing pose from which all angles here are counted')):
        assert os.path.exists(F+n),n; fig(F+n,s_,u)
    # outlines
    k=json.load(open(ROOT+'work/kentro_posture.json')); c=json.load(open(ROOT+'work/curves.json')); P=json.load(open(ROOT+'work/side_profile.json')); O=D['outlines']
    O['kentrosaurus_standing_column']=dict(source='mallison2010',figure='Fig. 8b',scale='bar 50 cm = 98 px (5.10 mm per pixel)',points=k['column'],status='measured',note='middle of the centra from the atlas to the last tail bone but the tip; [x forward, z up] in mm from the hip joint; overlay_kentrosaurus_standing_posture.png')
    O['kentrosaurus_standing_hind']=dict(source='mallison2010',figure='Fig. 8b',scale='as above',points=k['hind'],status='measured',note='hip, knee, ankle')
    O['kentrosaurus_standing_fore']=dict(source='mallison2010',figure='Fig. 8b',scale='as above',points=k['fore'],status='measured',note='shoulder, elbow, wrist')
    O['mount_backbone_side']=dict(source='maidment2015',figure='S1 3D PDF (scan of the mount)',scale='10 m per file unit, checked with printed bone lengths',points=[[round(1000*a),round(1000*b)] for a,b in zip(P['x'],P['z'])],status='measured',note='joint in front of each vertebra, atlas to Cd46, sideways bends taken out; [x forward from the hips, z] mm; striding mount with raised tail')
    def o(n,k_,fg,note): O[n]=dict(source='maidment2015',figure=fg,scale='1 : 1, mm',points=c[k_],status='estimated',note=note)
    o('neck_side_standing','neck_stand','computed on the posed skeleton','centres D1, C13 ... C1, then head joint, beak tip; [x, z]')
    o('neck_side_feeding_low','neck_feeding','computed_pose_feeding_low.png','the same points, trunk 3 deg front-down, neck 6 and 3 deg per joint down, skull 15 deg up')
    o('neck_side_head_high','neck_high','computed_pose_head_high.png','the same points, neck 1 and 3 deg per joint up, skull 10 deg up')
    o('neck_top_limit_left','neck_limit_left_top','computed_neck_limit_left_top.png','[x, y left], 6 deg per joint + skull 15 deg')
    o('tail_side_standing','tail_stand_side','posed skeleton','centres Cd1 to Cd46, [x, z]')
    o('tail_top_strike','tail_strike_top','computed_pose_tail_strike_top.png','centres Cd1 to Cd46, [x, y left], 0.7 of the limit = 131 deg')
    o('tail_height_strike','tail_strike_height','computed_pose_tail_strike_left.png','[number of the tail vertebra, z in mm]')
    o('tail_top_limit_left','tail_limit_top','computed_tail_limit_left_top.png','centres Cd1 to Cd46, [x, y left], limit table = 187 deg')
    # not found
    for t in ('Range of motion of Stegosaurus itself, joint by joint: no published study found; everything per joint is Kentrosaurus (Mallison 2010) or my choice.',
      'Up and down range of the neck in degrees for any stegosaur: Mallison 2010 gives none (only pictures, and the remark that the raised head could look over back and tail).',
      'Largest opening of the jaw of a stegosaur: not in Lautenschlager et al. 2016 (jaw is a simple hinge there); nor in Reichel 2010 (bite forces only).',
      'Range of the wrist and finger joints and of the toe joints of a stegosaur: no numbers found.',
      'Carpenter 1998 (Modern Geology 23, armour and tail of Stegosaurus): not opened; cited through Mallison 2010 and 2011.',
      'Carpenter, Sanders, McWhinney and Wood 2005 (The Carnivorous Dinosaurs, pp. 325-350): not opened; cited through Mallison 2011. A news article that I could not open is quoted by a search service as saying that the tail could flex "about 13" (degrees, probably) to each side: unverified, not used.',
      'McWhinney, Rothschild and Carpenter 2001 (The Armored Dinosaurs, pp. 141-156): not opened; "about 10 %" of 51 spikes through Mallison 2011.',
      'Milan and Chiappe 2009 (Journal of Vertebrate Paleontology 29: 1262-1268, Deltapodus from Utah), Gierlinski and Sabath 2008 (Oryctos 8: 29-46), Whyte and Romano 1994 and 2001, Cobos et al. 2010, Lockley and Hunt 1998: not opened; their prints are known here only through Castanera et al. 2024, Mateus et al. 2011 and Guillaume et al. 2022.',
      'Fujiwara 2009 (olecranon orientation as indicator of the elbow angle, Journal of Morphology 270: 1107-1121): not opened; it would give a measured standing elbow angle.',
      'Fujiwara and Hutchinson 2012: opened, no stegosaur in the sample (Triceratops, Anhanguera and desmostylians come out as upright).',
      'Ren et al. 2008, full text (joint angles of elephants over the stride): abstract only.',
      'A measured vertical and sideways motion of hips and shoulders of a walking rhinoceros; Alexander and Pond 1992 only as an abstract (white rhinoceros uses the duty factor and relative stride of other mammals at equal Froude number).',
      'The true side (left or right row) of every plate of NHMUK PV R36730 (the paper says it cannot be determined).',
      'Hand bones of this individual (carpals, metacarpals were not recovered): the hands of the mount are models.',
      'Any trackway or bone evidence of rearing, lying down or running in stegosaurs.'): nf(t)
    # conflicts of the literature
    cf('weight on the hind legs','61 to 70 % (Dempsey et al. 2025, this individual: centre of mass 30 to 39 % of the way from hip to shoulder); 62 to 71 % in the walk (my moment balance)','82 % (Mallison 2014), 80 to 96 % (Maidment et al. 2014), 80 % (main project)','65 % standing, 68 % on average in the walk (centre of mass 0.42 m ahead of the hips, 0.12 to 0.13 m below them)','the 2025 model is built from the scan of this very individual with plates and spikes; the older ones are coarser or other species')
    cf('elbow: how far out','about 30 deg outward plane of the arm, "press-up" position (Maidment and Barrett 2012): elbow 0.10 m outside the shoulder joint','nearly parallel to the direction of travel: posed skeleton 0.02 m out; Dempsey et al. 2023: fully sprawling unlikely, less sprawl than Kentrosaurus; Mallison 2010: nearly upright in the walk','15 deg: elbow 0.05 to 0.06 m outside the shoulder joint (chosen, range 5 to 30 deg)','tracks have the hands 0.29 m (scaled) beside the midline, just outside the shoulder joints: no room for a wide press-up stance, but only the two inner fingers bear hoofs')
    cf('hands inside or outside the feet','predicted trackway: hands slightly inside the feet (Maidment and Barrett 2012, Fig. 3d); main project: hands 0.51 m, feet 0.60 m apart','measured trackway 1CA: hands 0.11 m farther out than the feet','the trackway: hands +-0.285 m, feet +-0.21 m from the midline in the walk','a measured print beats a prediction')
    cf('shoulder blade','"rigid" in the step cycle (Maidment et al. 2012)','movement "almost certainly occurred" (Thompson and Holmes 2007, Chasmosaurus); no motion modelled, "arbitrary decision" (Mallison 2010)','small swing: +-35 mm at the shoulder joint = +-4 deg (chosen)','it lengthens the step of the short fore leg by about 5 cm')
    cf('stiffness of the tail','stiff, "cumbersome lateral movements" (Gilmore 1914), five near-rigid sections (Carpenter 1998; Carpenter et al. 2005)','Kentrosaurus 5 to 15 deg per joint, smooth curve (Mallison 2010); museum mount bent by 85 to 90 deg; spike wounds in Allosaurus need a fast swing','2.5 to 5 deg per joint sideways, 187 deg in all','the plates do not touch each other in this range once their bases stand 0.5 to 1 cm farther from the midline (scan computation); the values stay below those of Kentrosaurus because the tail joints of Stegosaurus are tight')
    cf('place of the plates','museum mount: plate 8 over D2, 9 D4 to D5, 10 D7 to D8, 11 D11, 12 D14 to S1, 13 Cd4, 14 Cd9, 16 Cd19, 17 Cd24, 18 Cd29 to Cd30','quarry map of the same individual and the holotype USNM 4934, both found lying in order: plate 8 over C10, 9 C13, 10 D4, 11 D7, 12 D11 (to the sacrum on the map), 13 Cd2, 14 Cd8, 16 Cd21, 17 Cd26, 18 Cd31','skeleton.json of the bone researcher, which follows the finds within 0 to 2 vertebrae: 8 C11, 9 D1, 10 D5, 11 D9, 12 D13, 13 Cd3, 14 Cd10, 15 Cd16, 16 Cd22, 17 Cd27, 18 Cd31','the two finds agree within one or two vertebrae and the plates of both match in size number by number (17 % scatter against 32 to 39 % when shifted by one). Exactly over the found vertebrae plates 5 to 8 would run into each other in the bent-up neck base, so the places are evened out')
    cf('how far from the midline the plate bases stand','skeleton.json: base middle 7 to 14 mm from the midline, after Gilmore 1914 p. 98 (bases on the neck and the front of the back reached or crossed the midline)','the motion: 5-6, 13-14 and 17-18 then meet at 3 to 5 deg per joint; Gilmore Fig. 63 draws the bases of the tail apart, beside the forked spine top','5 mm farther out on the neck (plates 1 to 8), 10 mm on the tail (13 to 19)','smallest move that frees all recommended limits; the evidence does not settle single millimetres')
    cf('knee range of Kentrosaurus','text of Mallison 2010 p. 228: flexion "at least 60"','Fig. 11b: the 60 deg arc is the inside angle','inside angle down to 60 deg = 120 deg of bend','figure looked at')
    cf('head nod of horses','text of Loscher et al. 2016: trunk lowest in single support','Fig. 1 of the same paper: withers highest (161.7 cm) and head lowest (165.9 cm) in single support','the figure','an inverted pendulum is highest over the standing leg; the figure carries the numbers')
    cf('which foot stays longer on the ground','elephants: fore foot 0.03 longer than the hind foot (Hutchinson et al. 2006)','this animal: the fore leg is only 0.60 as long as the hind leg','fore 0.70, hind 0.74','with equal duty the short fore leg would have to reach farther than its bones allow')
    cf('speed for an easy walk','Froude number 0.05 to 0.1 (task) = 0.85 to 1.2 m/s, stride 1.75 to 2.1 m for an elephant of this hip height','reach of the fore leg: at most about 1.25 m stride; large stegosaur trackways 0.40 and 0.76 m/s, Froude 0.023 and 0.033','0.575 m/s, stride 1.15 m, Froude 0.023','at Froude 0.05 the stride time would fall to 1.35 s with this stride: hurried for 1.6 t')

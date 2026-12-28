"""What the second reader found for every measurement and outline of the four parts: check word, note and, where wrong, the new content."""
G='page image of Gilmore 1920 opened again and read'
OK={}      # id -> note (confirmed)
FIX={}     # id -> (changes, note)
NO={}      # id -> note (not checkable)
UPD={}     # id -> changes of a confirmed entry
def ok(part,note,*ids):
    for i in ids: OK[part,i]=note
def fix(part,i,cn,/,**ch): FIX[part,i]=(ch,cn)
def upd(part,i,cn,/,**ch): OK[part,i]=cn; UPD[part,i]=ch      # number confirmed, note or range extended
def no(part,i,note): NO[part,i]=note
# ---------------------------------------------------------------- skeleton
S='skeleton'
ok(S,G,*'''presacral_total_height_4734 presacral_least_width_4734 presacral_centrum_length_8367 presacral_rear_width_8367 presacral_total_height_8367 presacral_least_width_8367
sacral_centrum_length_4734 sacral_centrum_length_8423 sacral_centrum_length_8405 sacral_centrum_length_8367 caudal_centrum_length_8367 caudal_front_width_8367 caudal_front_height_8367 chevron_longest_8367 tail_count_4734
neck_rib_C3_4734 back_rib_count belly_ribs_4734 scapulocoracoid_4734 scapula_4734 coracoid_4734 humerus_4734 ulna_4734 radius_4734 metacarpals_4734 metacarpals_width_4734 finger_bones_4734 ilium_4734 pubis_4734 pubis_8367 ischium_8367
femur_8423 femur_2323 tibia_4734 fibula_4734 calcaneum_4734 metatarsals_width_4734 metatarsals_8423 metatarsals_width_8423 toe_bones_8423 skull_4734 hand_text belly_rods'''.split())
fix(S,'presacral_centrum_length_4734','one of the numbers is Gilmore\'s own estimate and was not marked: B8 (81 mm)',note='GREATEST length: in the neck the front ball (about 10 mm) sits inside the vertebra ahead, so the joint spacing is shorter, see spine_lengths_4734. B8 = 81 mm is an estimate of Gilmore himself (marked e in his table)')
fix(S,'presacral_rear_width_4734','the width of B13 is Gilmore\'s own estimate and was not marked',note='B13 = 127 mm is an estimate of Gilmore himself (marked e in his table)')
fix(S,'ischium_4734','value right; what the length means was not said',note='the length runs from the middle of the hip socket border to the lower end, not over the whole bone')
upd(S,'femur_4734_printed','label of the printed number confirmed on the page image; the length must not be used, not even as "along the curve" for other bones',note='printed so, but the LENGTH CANNOT BE THE STRAIGHT LENGTH: on plate 13 the same bone measures 779 to 806 mm, Persons and Currie found 753 mm. 850 fits a tape laid along the outer curve. Use 770 (750 to 805)')
fix(S,'astragalus_4734','the three numbers belonged to USNM 7336, one line below in the table',what='ankle bone (astragalus): height with the rising blade, at least; width, at least; fore-aft',value={'height_at_least':115,'width_at_least':132,'fore_aft':90},how='read on the page image',note='125 / 155 / 88 mm, given here before, is USNM 7336')
fix(S,'metatarsals_4734','the first digit is from the other foot (footnote p. 75)',what='foot bones: length; II to IV of the LEFT foot, I (only the lower half exists) of the RIGHT foot')
fix(S,'toe_bones_4734','the first digit is from the other foot (footnote p. 75)',what='toe bones, II to IV of the LEFT foot, I of the RIGHT foot: length from the base outward; e = estimated by Gilmore; claw cores missing except toe I')
ok(S,'page image of Madsen 1976 opened again; every row compared',*'tibia_length_girth_madsen metatarsal_III_length_girth_madsen humerus_length_girth_madsen'.split())
fix(S,'femur_length_girth_madsen','numbers right; what the length means was missing and is decisive',note='the table says "Measured along outer (superior) curve": these are NOT straight lengths. A bone of Madsen plate 50 is 1.05 to 1.115 times as long along its curve as straight, so 880 mm in this table means about 800 mm straight',where='table 5, printed p. 43 (heading of the column read)')
fix(S,'girth_femur_4734','curve lengths of the table had been fitted as if they were straight lengths',value={'value':300,'range':[291,312],'length_used_along_the_curve':[810,860]},where='fit through the table; Gilmore p. 69',how='straight 770 mm = 810 to 860 mm along the curve; girth = 0.1207 x length^1.163 gives 291 to 312 mm. Second way: Gilmore\'s mid-shaft diameter 95 mm x 3.11 (girth / width of Madsen\'s bones) = 296 mm',note='275 mm, given here before, is wrong')
ok(S,'fit repeated from the table: same curve, same scatter',*'girth_tibia_4734 girth_metatarsal_III_4734 girth_humerus_4734'.split())
fix(S,'mass_from_femur_girth_4734','wrong girth used',value={'value':1300,'with_girth_291_to_312':[1208,1466],'with_the_error_of_the_formula_25_percent':[975,1625]},how='log10 weight in g = 2.749 x log10(girth in mm x 1.414) - 1.104; repeated on AMNH 680: 2540 kg, data file 2541.8. With 291, 301, 312 mm: 1208, 1330, 1466 kg; with 296 mm (Gilmore\'s diameter) 1267 kg',note='1036 kg, given here before, came from a girth of 275 mm')
ok(S,'data file opened again',*'MOR693_femur_tibia AMNH680_femur'.split())
fix(S,'persons_currie_legs','rows compared with their sources: two of them cannot be used',note='for USNM 4734 all three are 2 to 5 % below Gilmore (tibia 690, metatarsal III 327). REJECTED: the row "AMNH 324" (850 / 738 / 327) repeats the numbers printed for USNM 4734. The rows of DINO 2560 = UUVP 6000 repeat Madsen\'s bones; his femora are measured along the curve, so 865 and 880 mm are about 800 mm straight')
ok(S,'paper opened again, number found in the text',*'SMA0005_size DINO11541_length'.split())
upd(S,'bates_mass','plausible range of the authors added',note='chest ribs swung 10 degrees out or in: 1564 or 1412 kg. The authors call 1350 to 1850 kg plausible')
ok(S,'tables and text of Bates et al. 2009 opened again',*'bates_centre_of_mass bates_flesh_over_ribs bates_gaps bates_chest_section'.split())
fix(S,'bates_segments','the misprint of the tail centre had been resolved wrongly: -1.93',value={"head":[68.3,2.397,2.52],"neck":[114.5,1.758,2.16],"chest_and_belly":[386.6,0.917,1.796],"hip_part":[187.5,-0.041,1.766],"tail":[317.5,-1.294,1.644],"arm_each":[10.5,1.716,1.57,"y 0.211"],"thigh_each":[146.2,0.002,1.606,"y 0.268"],"shank_each":[41.4,-0.152,0.839,"y 0.293"],"metatarsus_each":[9.2,-0.18,0.301,"y 0.313"],"foot_each":[6.0,-0.026,0.103,"y 0.316"]},note='the tail centre is printed as -0.193. The tables of their lighter and heavier tails give -1.286 to -1.302, and only -1.294 yields their own centre of mass (0.184 m ahead of the hips); -1.93, given here before, would yield 0.05 m')
ok(S,'data file s006 opened again',*'dempsey_model_masses dempsey_lengths dempsey_shoulder_from_hip dempsey_hulls dempsey_other_weights'.split())
for i,k in(('snively_4734',2.72),('snively_MOR693',2.64)): fix(S,i,'the centre of mass belongs to the body WITHOUT legs, this was not said',note='CAREFUL: the centre of mass %.2f m behind the snout is that of head, neck, trunk and tail WITHOUT the legs. '%k+('Table 5 of the same paper gives 1356 kg for USNM 4734 alone (1456 with a tail 1.4 times as heavy). ' if i=='snively_4734' else '')+'Densities head 990, neck 930, trunk 740, rest 1060 kg/m3; cross sections as super-ellipses with exponent 2.3')
ok(S,'table opened again',*'cartilage_limb_ends cartilage_neck_joints'.split())
upd(S,'femur_4734_from_plate13','measured a second time',value={'against_ilium_720':800,'against_tibia_plus_ankle':'768 to 776','tibia_by_the_same_scale':'674 to 689 (table 690)','second_reader':'779 to 806, best 789 +-15'},note='850 mm (table p. 69) would need a scale at which the tibia is 740 mm and the hip blade 765 mm: excluded. The leg stands nearly square to the camera; what error is left makes the bone look shorter, not longer')
fix(S,'femur_4734_use','value kept, upper end of the range 10 mm higher',value={'value':770,'range':[750,805]},how='between the callipers of Persons and Currie (753) and the photograph (789 +-15); shares of the leg: tibia 0.90, metatarsal III 0.42, both normal for the species (0.87 to 0.96; 0.41 to 0.45)')
ok(S,'photograph looked at again; good to +-20 mm',*'femur_4734_from_mount_1981 ribs_8367_photos ischia_8367_photo wishbone_4734'.split())
ok(S,'arithmetic repeated from the bones; joint table of the pack gives the same distances within 0.2 %',*'spacing_hip_knee spacing_knee_ankle spacing_ankle_toe spacing_leg_sum toe_joint_spacing finger_joint_spacing spacing_arm spine_lengths_4734 cartilage_use tail_4734_use'.split())
ok(S,'sampled: several of these numbers were taken again from the printed plate with its scale bar and agree within 1 to 5 %',*'''hand_bones_madsen foot_bones_madsen rib_lengths_madsen rib_centre_lines_madsen rib_facets_madsen neck_spine_tips_madsen side_process_width_madsen total_height_madsen centrum_height_madsen
back_arch_madsen tail_length_madsen tail_height_madsen tail_width_madsen tail_body_width_madsen tail_body_height_madsen chevron_drop_madsen femur_head_place toe_IV_II_share metatarsal_offsets'''.split())
ok(S,'taken again from the figure at several places, within 1 to 3 %',*'flesh_above_below_line_MOR693 limb_thickness_MOR693 rib_slope_MOR693 rib_lower_ends_MOR693 belly_ribs_place_MOR693 first_toe_place ribs_8367 belly_basket_8367 tail_bones_4734 tail_lengths_others'.split())
ok(S,'plate looked at again; distances between the marks measured on the scan, within 2 %',*'hip_socket_distance ilia_apart hip_joint_on_sacrum ilium_from_hip_joint spines_of_hip pelvis_tilt_plate13 pubis_ischium_places test_shoulder_plate5 scapula_upper_end test_hand_plate7 claw_length_meaning test_radius_fig43 test_pubis_fig47 test_pelvis_fig46 pelvis_places_fig46 ilium_rear_part first_toe_AMNH324'.split())
ok(S,'arithmetic and reasons followed; the result lies inside the published models',*'rib_longest_4734 ribcage_half_width chest_depth_4734 spine_tips_4734 shoulder_place'.split())
upd(S,'arm_joint_angles','paper opened again, numbers right; the advice of its authors added',note='authors\' advice for theropods without a half-moon wrist bone: blade 21 degrees to the line of the hips, shoulder 54, elbow 106, wrist 158. Blades at 57 to 60 degrees stand only in drawings')
# ---------------------------------------------------------------- head
H='head'
ok(H,G,*'''u_condyle_pmx u_pmx_quadrate u_quadrate_top u_parietal_quadrate u_width_parietals u_width_parocc u_width_orbits u_width_nares u_orbit_pmx u_orbit_squam u_h_maxilla u_h_nares u_condyle_w u_orbit_ap u_naris_l u_naris_h u_quadrate_l u_quadrate_w u_maxilla_l u_maxilla_row
u_premax_l u_premax_h u_nasal_l u_nasal_w u_lacrimal u_frontals u_parietal u_postorbital u_jugal u_qj u_squamosal u_ltf u_denticles u_tooth4 u_teeth amnh600_len amnh666_len'''.split())
fix(H,'u_jaw','page image opened: the number stands in the text of p. 25, not in the table',where='text p. 25')
fix(H,'u8335_dentary','page image opened: wrong page given',where='text p. 25')
ok(H,'table of Madsen 1976 opened again (page image)',*'d_premax d_maxilla_row d_maxilla_depth d_dentary cl_maxilla_teeth cl_dentary_teeth'.split())
fix(H,'cl_premax_teeth','table counted again',what='sockets in the premaxilla, 45 bones of Allosaurus',note='49 rows in the table, 45 of them Allosaurus; all have 5')
ok(H,'numbers behind the ratio found again in both sources; ratio computed again',*['cmp_%02d'%i for i in range(16)])
for i in('row_drop_gilmore','nasal_pitch'): upd(H,i,'the reading is right, the thing it shows is not: Gilmore\'s skull was assembled with plaster; not to be used',note='CORRECT READING OF A WRONG ASSEMBLY: do not use for the animal'+(' (its nose slopes 14.5 degrees)' if i=='nasal_pitch' else ''))
ok(H,'figure measured again on its scale bar at several places, within 2 %',*'row_drop_d2560 d2560_upper d2560_lower tooth_lean maxilla_spacing foramina_count foramina_size foramina_rows overbite d2560_halfwidth d2560_roof_halfwidth ring_outer ring_drawn ring_ml415 u_ring'.split())
fix(H,'d2560_skull','numbers right; the ratio to the thigh bone was made with a length along the curve',note='880 mm in the literature is the length along the curve; straight about 800 mm: skull 1.03 x femur')
ok(H,'scan opened again: length, heights and thicknesses sampled, within 2 mm',*'v8335_len v8335_outer v8335_h v8335_t v8335_row v8335_fen v8335_crown10 v8335_foramina v8335_slices v8335_centres v8335_section v2315_len v2315_depth v2315_thick v2315_notch'.split())
ok(H,G,*'v2315_teeth v2315_tooth_base'.split())
ok(H,'plate looked at again with the points laid on it',*'plate2b_teeth_a plate2b_teeth_b plate2b_inset plate2b_suture madsen_surangular madsen_dentary madsen_halfwidth cheek_share u_jaw_rear jaw_converge u_quadrates u_crests u_back_heights u_back_halfwidths ypm_premax_front ypm_premax_side u_maxilla_tooth_places premax_ratio'.split())
ok(H,'supplement opened again, numbers found',*'v8335_hendrickx1 v8335_hendrickx10 lei_table lei_rear lei_width denticles foramina_neovenator'.split())
fix(H,'tooth_largest','found in the text; what "largest" means added',what='largest well preserved crown of Allosaurus in the study',note='a badly preserved crown of SMA 0005 (rmx6) is given as 68.85 mm')
fix(H,'crest_drawn','WRONG SOURCE: the photograph is Plate 3 fig. 2 of Gilmore 1920 and shows USNM 4734 itself',specimen='USNM 4734 (Felch Quarry 1), right side',source='gilmore1920',where='Plate 3 fig. 2',note='so the 39 mm are a measurement on this very animal, not on a composite')
ok(H,'paper opened again, number found',*'gape_optimal gape_max ear_canal head_mass hyoid_gap'.split())
ok(H,'photograph with the outline on it looked at again; good to +-2 % (perspective)',*'mount_points mount_nose_profile mount_front_profile mount_nostril mount_notch mount_widths mount_length crest_lean'.split())
ok(H,'arithmetic repeated; agrees with the head tables',*'gum jaw_check jaw_scale jaw_total u_snout_half u_condyle_place u_crest_top neck_depth_mor mor_len'.split())
upd(H,'head_volume','computed again from the skin grid: 42.8 litres in front of the jaw joint',value='42.8 / 47',note='at 990 kg/m3 (Snively et al. 2019) 42 / 47 kg')
# ---------------------------------------------------------------- surface
U='surface'
ok(U,'paper and figure opened again; sizes of the scales measured again on a sample of the 143 polygons',*'skin_scale_eqd skin_scale_len_wid skin_scale_spacing skin_density skin_gap skin_folds_slab'.split())
ok(U,'text opened again, number found',*'skin_scale_text skin_scale_abstract skin_patch skin_juvenile_size skin_gorgosaurus skin_albertosaurus skin_trex skin_carnotaurus skin_growth_r2 scale_growth_living scale_growth_chasmosaurus horn_low_plates horn_keels horn_hornbill horn_sheath_test lip_scales_monitor pupil_shape eye_size_words sheath_raptor sheath_ground quarry_beds quarry_drought colour_known sole_scales_tracks track_pads_table'.split())
ok(U,'figure or scan looked at again with the marks on it',*'skin_relief skin_relief_ratio skin_conc_plate_height crest_edge crest_grooves crest_ribs_inner crest_bone_height crest_bone_length crest_height_dino2560 crest_mor693 nasal_rim maxillary_opening ring_ml415 sheath_concavenator foot_plates_concavenator foot_ankle_concavenator foot_sole_concavenator track_size track_pads scar_fibula scar_scapula'.split())
upd(U,'skin_sma0005','number right, but it must not be used',note='REJECTED FOR USE: the authors say the piece may belong to a sauropod such as a diplodocid lying with it')
no(U,'skin_adult_neck','second-hand: Appendix S3.4 of Hendrickx et al. 2022 was refused by its host; only word-for-word quotes on two web pages were read. The main text confirms broad plates under the neck, not their size')
no(U,'skin_conc_belly_tail','second-hand: same appendix; own measure on Fig. 9B gives 7.8 mm if its bar is 1 cm, 15.6 if it is 2 cm')
fix(U,'skin_adult_jaw','main text opened: below 2 mm. The lower end of 1 mm is second-hand',value='below 2 (quoted appendix: 1 to 2)')
no(U,'sheath_microraptor','taken from tables of another pack of this project; their paper was not opened again')
fix(U,'growth_factor','two of the inputs were older values of this pack',value='1.70 / 1.88 / 1.97',how='1.703 m / 1.0 m; 677 mm / 360 mm; 7.88 m / 4 m',note='middle about 1.84 instead of 1.75: scales of 3.2 instead of 3.0 mm on the flank; 3.0 kept, far inside its range')
upd(U,'scale_adult','factor of the note brought up to date',how='1.72 mm x 1.75; with the corrected factor of 1.84 it is 3.2 mm: 3.0 kept')
ok(U,'choice; reasons followed',*'crest_horn_thickness nasal_rim_horn lip_scales sheath_hand_use sheath_toe_use'.split())
upd(U,'lip_root','choice of the head part goes first where they differ',note='the nerve openings of the dentary lie higher, about one tooth width (15 to 22 mm) below its edge: see conflicts. The line of the mouth and its corner are those of recommendation.head.lips')
fix(U,'tooth_below_bone','page image opened: wrong page given',where='p. 30')
fix(U,'eye_opening','the ball belongs to the head part',value='38 x 30 / 55 (46 to 66)',note='ball 55 mm as in recommendation.head.eye')
for i in('claw_thumb_curve','claw_thumb_depth','claw_II_photo'): fix(U,i,'the caption (p. 150) says RIGHT fore foot',specimen='USNM 4734, RIGHT hand')
ok(U,G,'claw_hand_bones'); ok(U,'arithmetic repeated',*'claws_hand_living foot_factor_concavenator track_factor foot_length_living colour_distance_trex'.split())
# ---------------------------------------------------------------- movement
M='movement'
ok(M,'paper or data file opened again, number found',*'''stance_daspletosaurus stance_daspletosaurus_crouch stance_daspletosaurus_com stance_crouch_by_leg_length stance_crouch_by_mass stance_chicken_tail stance_chicken_tail_ankle stance_middle_of_range neck_sideways_total neck_mass_snively head_mass_snively ostrich_neck_up
head_posture_ear head_posture_ear_error jaw_gape_best jaw_gape_most bite_force hip_range_coelophysis knee_range_coelophysis ankle_range_coelophysis toe_base_range_coelophysis guineafowl_ranges mass_bates_total mass_bates_parts mass_bates_densities mass_bates_com mass_bates_hat
mass_dempsey mass_dempsey_shares mass_dempsey_centres mass_dempsey_com mass_snively_4734 mass_snively_inertia track_four_corners track_swiss_unevenness track_swiss_width track_step_width track_tyrannosaur walk_trex walk_elephant_stride walk_elephant_heave walk_bird_stride walk_emu walk_ostrich_toe walk_pelvis_runner run_top_speed rest_trace
arm_range_HS0387_left arm_range_HS0387_right'''.split())
ok(M,'angles measured again on the figure at two poses, within 2 degrees',*'neck_poses_turns neck_neutral_slopes neck_head_down'.split())
fix(M,'stance_height_from_leg_length','computed with the final weight',what='hip height of this animal from the two relations, for a leg of 1.773 m and 1,230 kg')
fix(M,'mass_girth','followed a wrong girth',value=[1300,975,1625],how='formula of Campione and Evans 2012 for two-legged animals, girth 291 to 312 mm (see girth_femur_4734)')
fix(M,'arm_out','left and right were exchanged',value=[45,47],note='left, right (the paper: 47 right, 45 left). The animal is not full grown and its right shoulder was diseased. No turning about the long axis found; radius and ulna cannot roll: palms face each other at all times')
no(M,'arm_range_USNM4734','second-hand: Carpenter 2002 could not be opened; the rows were read in Liang et al. 2024')
fix(M,'track_vale_de_meios','wrong table given',where='Table 2, averages'); fix(M,'track_vale_de_meios_width','wrong table given',where='Table 2')
fix(M,'track_morrison','47 and 43 cm are the lengths of TWO tracks, not length and width of one',value=['30 to 45','two tracks, 47 and 43 long'],what='foot length of big theropod tracks of the Morrison Formation; of the two Howe Quarry tracks that "may represent Allosaurus"')
upd(M,'track_swiss_means','all means computed again: right; one row left out was not mentioned',note='the pace angle leaves out one trackway printed as 87.5 degrees (with it 161.5)')
W='volumes of the tables of this file, every place counted once, x densities 990 head, 930 neck, 740 chest and belly, 1,060 the rest'
fix(M,'mass_pack_body','older body of the pack; computed anew by the second reader',what='weight of the recommended body: both thighs whole; both shanks; both metatarsi; all toes; both arms; tail; hip part without thighs; chest and belly without thighs; neck; head; total',value=[157.8,55.0,15.0,8.2,11.4,356.4,144.9,352.4,85.4,42.4,1229],how=W,note='volume 1.32 m3. The first version counted the part of the thighs inside the trunk twice (1,280 to 1,320 kg)',where='recommendation.masses')
fix(M,'mass_pack_com','older body of the pack; computed anew by the second reader',value=[0.084,1.346],how=W,where='recommendation.masses',note='0.084 m from the sections, 0.089 m from the joint chain with the same weights. Inside the published values for this kind of animal (0.02 to 0.345), nearer their rear end because the tail is 29 % of the weight')
fix(M,'com_against_tail','computed anew with the final body',value=[0.084,0.127,0.172],what='centre of mass ahead of the hips: as recommended; tail 10 % lighter; tail 20 % lighter',how='centre of the tail 1.346 m behind the hips, 356 kg',note='10 kg less in the tail move the centre 12 mm forward')
upd(M,'leg_joint_distances','same numbers in the final joint table',where='recommendation.joints')
ok(M,'arithmetic repeated',*'track_length_4734 hip_height_over_foot reach_neck_only'.split())
fix(M,'head_heights','the tip of the snout stood 10 mm too low against the formula of the head frame',value=[2.16,1.99,2.11])
ok(M,'read again in model_measured.json and in the source of the model',*'model_leg model_spacing model_widths model_walk model_masses'.split())
ok(M,G,'pubic_boot_width'); ok(M,'Senter and Robins 2015 opened again','arm_pose_articulated')
# ---------------------------------------------------------------- outlines
OUT_FIX={(S,'ilium_left_below_CLQ_scaled_to_USNM4734'):'printed letter marks on its edge taken off (129 mm2)',(S,'rib_1_CLQ'):'printed letter marks at its upper end taken off',(S,'rib_9_CLQ'):'printed letter marks at both upper ends taken off',
 (U,'thumb_claw_bone'):'caption: RIGHT hand, not left',(U,'thumb_claw_with_horn'):'caption of the bone: RIGHT hand, not left',(U,'face_map_left_side'):'crest, mouth line, lips, eye, nostril and ear drawn anew from the head tables, with which they did not agree'}
OUT_NOTE='outline laid over its figure and looked at: it follows the drawn edge'

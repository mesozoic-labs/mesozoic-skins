C=[]
def c(topic,one,other,use,why): C.append(dict(topic=topic,one=one,other=other,use=use,why=why))
c('centre of mass ahead of the hips','0.184 m (0.02 to 0.345), Bates et al. 2009, MOR 693','0.283 to 0.310 m (0.25 to 0.45), Dempsey et al. 2025, SMA 0005; about 0.46 m from the drawings of Snively et al. 2019; 0.054 m from the body volumes of this pack','0.13 m for the walk; 0.054 m for balance as long as the body is that of skeleton.json. Better make the tail 10 % slimmer (0.137 m). Compute it again from the finished mesh','the difference is mostly the tail: 19 to 21 % of the weight in the published models, 29 % here')
c('weight of USNM 4734','1,036 kg (771 to 1,302) from the girth of the thigh bone','1,356 and 1,512 kg (Snively et al. 2019, two tables of one paper); 1,290 to 1,433 (Dempsey et al. 2025 x 1.118); 1,680 (Bates et al. 2009 x 1.118); 1,320 (volume in skeleton.json)','1,320 kg (1,000 to 1,700)','middle of all methods and the same number as in skeleton.json')
c('weights "each" in skeleton.json','recommendation.weight.parts_kg: thigh_each 114.5, shank_each 54.1, metatarsus_each 14.8, toes_each 11.0, upper_arm_each 7.4, forearm_each 4.2, hand_each 4.0 kg','parts_m3 of the same file x density: 57.3, 27.1, 7.4, 5.5, 3.7, 2.1, 2.0 kg','the second row for one side','the script multiplies the parts named "each" by two before it stores them; only so do they add up to 1,320 kg. The total and the centre of mass there are right')
c('Bates et al. 2009, place of the tail','printed: tail centre 0.193 m behind the origin','the printed centre of the whole body needs about 1.25 m behind it','1.25 m; do not use the printed value (nor 1.93)','a tail of 317 kg at 0.193 m would put the whole centre 0.22 m farther forward than the paper itself says')
c('weight of head and neck of MOR 693','head 68.3 kg, neck 114.5 kg (Bates et al. 2009)','head 27.7 kg (25 to 31), neck 42.7 kg (Snively et al. 2013); head 53.7 and neck 70.0 kg (Dempsey et al. 2025, SMA 0005)','head 42, neck 82 kg at the size of USNM 4734 (skeleton.json); the head sections of head.json give 47 kg','Snively et al. leave out most soft tissue and count large air spaces; Bates et al. drew a thick neck')
c('hip height from the footprint','4.9 x foot length = 2.06 m (rule used for big theropods in trackway papers)','1.70 m from the leg bones = 4.05 x foot length','1.70 m','speeds printed with the rule are too low for this animal: with 4.05 the same stride gives 1.25 x the speed')
c('width of the trackway','feet 5 to 10 % of hip height apart (Culpeper, small theropods); 0.16 m = 10 % in Switzerland (0.20 m in the six slowest)','0.27 m = 16 % in the slow walk VM3 of Vale de Meios (scaled to this foot); "the trackway is wide" for the 0.42 m prints of the Four Corners','0.16 m between the middle toes, up to 0.20 m equally good, 0.27 m at the edge','31 Swiss trackways against one; a narrow track is what sets a theropod apart from a mammal on two legs. Each 20 mm more in the width turn the shanks about 0.8 deg more upright')
c('pace angle of tyrannosaur trackway A','"nearing 180 deg" (text of McCrea et al. 2014)','117 deg (its Table 1)','180','steps of 174 and 173 cm that add up to a stride of 346 cm lie on a line')
c('share of the stride on the ground at this speed','0.79 from the formula for birds','0.69 from the formula for elephants; 0.66 measured in ostriches at a faster walk','0.70 (0.65 to 0.78)','this animal has the weight of a small elephant and the legs of a bird; with 0.70 the knee is still bent by 30 deg at landing')
c('stride at this speed','1.13 x hip height (birds)','1.35 x hip height (elephants)','1.19 (2.0 m)','trackways: 1.90 m with the same foot (Four Corners); 2.00 m from Vale de Meios VM3 (stride 4.76 x foot); 2.17 to 3.47 m if the Swiss ratios of 5.16 to 8.27 are used')
c('beat of the walk','1.5 s for a stride (chosen here)','2.2 s, if the natural beat of the tail of T. rex is scaled down','1.5 s; use 1.8 to 2.0 s (1.0 to 1.1 m/s) when the animal should look heavier and calmer','both lie inside the uncertainty; birds give 1.4 s, elephants 1.7 s at this speed')
c('largest gape of Tyrannosaurus in Lautenschlager 2015','70.5 deg (Results)','63.5 deg (Fig. 7, Discussion)','not needed here; the values for Allosaurus agree everywhere (79 and 92)','quoted only to show that the paper contradicts itself in one place')
c('species of the skull models','A. fragilis (Snively et al. 2013, Lautenschlager 2015, Bates et al. 2009)','MOR 693 is A. jimmadseni (Chure and Loewen 2020)','use the ranges for USNM 4734, but name the animal MOR 693','nearest relative; no such study exists for a true A. fragilis')
c('Snively et al. 2019, rows called A. fragilis','1,512 kg: USNM 4734 with UUVP 6000','1,683 kg: also called A. fragilis in Table 3','the first; the second must be MOR 693','Table 2 lists MOR 693 as A. jimmadseni, Table 3 has two rows of A. fragilis')
c('ostrich leg angles, Hutchinson et al. 2015 Fig. S5','curves','grey bar that marks stance','shape of the curves only','bar and curves do not fit together; not used for any number here')
c('arm: upper arm against the shoulder blade','97 deg in the drawn pose of skeleton.json (blade at 45 deg, upper arm 38 deg behind straight down)','81 deg at most (HS0387), 74 (USNM 4734 after Carpenter 2002), 54 (47 to 61) in articulated skeletons','75 deg: upper arm 60 deg behind straight down with the blade at 45; or keep the drawn arm and lay the blade at 23 to 29 deg','bare bones without cartilage may move a little farther than printed, but not 16 deg; articulated skeletons have the blade at 21 deg (15 to 27)')
c('tail swing in the walk','front of the tail bends toward the leg that is drawn back (running Coelophysis, computer model)','living crocodiles and lizards: the other way round (said in the same paper; no numbers there)','timing as in Coelophysis, size about half','the model walks on upright legs under a narrow body as Allosaurus did; lizards and crocodiles sprawl. No fossil evidence either way')
c('length of the tail','4.62 m (skeleton.json, sum of measured bones)','3.7 to 4.1 m (drawings and models of MOR 693, scaled); 3.88 m (main project)','4.62 m, as in skeleton.json','no complete tail is known; a shorter tail also moves the centre of mass forward')
c('gape for poses','55 deg (head.json: skin at the corner of the mouth)','65 deg or more would be possible for the muscles (79 to 92, Lautenschlager 2015)','55 deg','the skin of the cheek folds or tears first; no evidence for a larger display')
c('tooth row in the standing pose','0 deg (head.json)','2.5 deg snout-down (this file, skeleton.json)','2.5 deg','both read the same figure of Witmer and Ridgely 2009; the difference is invisible')
c('joint sides and signs','hip long-axis range of Coelophysis: 60 inward, 37 outward','the walk needs up to 22 outward, 3 inward','inside both','the study counts bones only; soft parts reduce both')
c('neck limits','poses used by the authors (turns up to 14.5 deg per joint up, 13 down)','authors: more was possible, sideways and with the head face-down','the used poses as limits','no other published numbers; ostrich joints reach 12 to 26 deg up')
NOT_FOUND=[
'Leg joint limits for Allosaurus itself: none published. Coelophysis (Bishop, Cuff and Hutchinson 2020) is the nearest',
'Tail joint limits for any large theropod: none published in numbers; Persons and Currie 2011 (on tail muscles of theropods and "Carnotaurus") could not be opened',
'Back joint limits, twist of the neck, wrist range of Allosaurus: none published; Liang et al. say the wrist cannot be judged',
'Upward limit of the skull on the neck: not measured by anybody; my number is chosen',
'Gatesy, Baker and Hutchinson 2009, Constraint-based exclusion of limb poses for reconstructing theropod dinosaur locomotion (J. Vertebrate Paleontology 29: 535-544): closed; only cited through the review of 2025',
'Hutchinson and Allen 2009, The theropod continuum of stance and gait evolution, 10.1007/s00114-008-0488-3: closed',
'Hutchinson 2004b (leg muscle demands of extinct runners, Allosaurus among them): closed',
'Bates, Manning, Margetts and Sellers 2010, Sensitivity analysis in evolutionary robotic simulations of bipedal dinosaur running (J. Vertebrate Paleontology 30: 458-466): closed. It should hold leg angles and ranges used for Allosaurus',
'Bates, Benson and Falkingham 2012, A computational analysis of locomotor anatomy and body mass evolution in Allosauroidea (Paleobiology 38: 486-507): abstract only',
'Rayfield et al. 2001, Cranial design and function in a large theropod dinosaur (Nature 409: 1033-1037, 10.1038/35059070): closed. I remember a claim of a skull far stronger than the bite and a hatchet-like strike; no number of it is used here',
'Rubenson et al. 2007 (10.1242/jeb.02792) and 2004 on walking and running ostriches: closed; ostrich numbers come from Zhang et al. 2017 and Hutchinson et al. 2015',
'Kambic, Roberts and Gatesy 2014 (10.1242/jeb.101428), long-axis rotation in guineafowl: closed; the 2017 paper was used',
'Manafzadeh et al. 2025 (10.1038/s41586-024-08251-w) on joint contact and the shape of joints: closed',
'Carpenter 2002, Forelimb biomechanics of nonavian theropod dinosaurs in predation: not opened; its values for USNM 4734 come from the table of Liang et al.',
'Senter and Robins 2005 (Acrocanthosaurus arm): only through Liang et al.; Senter and Robins 2015 (resting angles of arm joints) was read by the researcher of the skeleton part',
'Foster 2015, limping theropod trackway at Copper Ridge, Utah (Morrison Formation): no numbers found',
'Day et al. 2002 (trackways of running megalosaurs, Ardley): closed; only cited through Bishop et al. 2017',
'Supplement of Bishop et al. 2017 (step width data): figshare does not answer here',
'Trackway width of the 0.42 m prints of the Four Corners: not printed',
'A published standing or walking pose of USNM 4734 or MOR 693 as a table of angles: none',
'Sound, colour of the mouth, social behaviour in threat: no evidence',
]
FIG='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/figures/'
F=[dict(path=FIG+p,shows=s,use=u) for p,s,u in [
('leg_poses_daspletosaurus_bishop2018_part3_fig4.jpg','Leg poses of Daspletosaurus that were tested against the struts in its leg bones; the box in the middle is the solution','standing angles of the leg'),
('joint_ranges_hindlimb_coelophysis_bishop2020_fig3.png','How far hip, knee, ankle and toe base of Coelophysis move bone on bone','limits of the leg'),
('neck_four_poses_MOR693_snively2013_fig11.png','Neck of MOR 693 neutral, drawn back, raised, lowered (snout to the LEFT); red line and green rings are my reading of the joint centres','neck curves; compare outlines'),
('neck_sideways_MOR693_snively2013_fig11_inset.png','Head and neck from above, turned to both sides','sideways limit'),
('neck_strike_head_down_MOR693_snively2013_fig13.png','Start and end of a strike with the head driven face-down','feeding pose, limit of the skull downward'),
('head_posture_inner_ear_allosaurus_witmer_ridgely2009_fig11B.png','Skull turned so that the level canal of the inner ear is level','head angle'),
('jaw_gape_curves_MOR693_lautenschlager2015_fig7.jpg','Stretch of each jaw muscle against gape for three theropods','gape'),
('jaw_gape_open_skulls_lautenschlager2015_fig8.jpg','Skulls drawn at best and at largest gape','threat pose with open mouth'),
('arm_shoulder_elbow_ranges_HS0387_liang2024_fig2.png','Upper arm and forearm of HS0387 at both ends of their swing','arm limits'),
('hand_shut_and_open_HS0387_liang2024_fig3.png','Hand open and shut, seen from the palm','how the claws spread and meet'),
('finger_ranges_HS0387_liang2024_fig4.png','Every finger joint stretched and bent','finger limits'),
('tail_swing_curves_coelophysis_bishop2021_fig3C.png','Sideways bending of back and tail over a running stride','timing of the tail'),
('tail_swing_joint_ranges_coelophysis_bishop2021_fig4A.png','Size of the swings of neck, back, tail and pelvis','size of the tail swing (running)'),
('leg_joint_curves_ostrich_walk_run_hutchinson2015_figS5.png','Joint angles of an ostrich in walk and run','comparison only; its stance bar does not fit its curves'),
('resting_trace_SGDS18T1_milner2009_fig4.jpg','The resting trace seen from above with feet, seat, hands and tail','resting pose'),
('resting_pose_painting_milner2009_fig7.jpg','Artist\'s view of that animal at rest','resting pose; the feathers are the artist\'s idea'),
('own_walk_side_view_10_percent_steps.png','The recommended walk as sticks, front end to the right, ten moments of a stride; left leg red, right leg blue, ring = centre of mass','compare the finished loop with this'),
('own_walk_front_view_10_percent_steps.png','The same seen from the front: knees out, feet in','stance width, bow of the legs'),
('own_named_poses_stick_figures.png','The six named poses as sticks with centre of mass','layout of the poses'),
]]

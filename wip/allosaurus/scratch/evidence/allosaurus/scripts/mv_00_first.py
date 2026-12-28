import json,math
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/movement.json'
th,kn,an=25,48,38
sh=th-kn; mt=sh+an
d={"meta":{"part":"movement","state":"PRELIMINARY 28 Dec, first half hour: only recommendation.standing_pose is usable; everything else follows","angle_convention":"side view, degrees. thigh/shank/metatarsus are angles against the VERTICAL: plus = lower end ahead of upper end. knee/ankle are given as bend away from a straight leg (flexion) and as inside angle (180 minus bend)."},
"measurements":[],"outlines":{},"statements":[],"sources":[],"figures":[],"not_found":[],"conflicts":[],
"recommendation":{"standing_pose":{
 "leg":{"thigh_from_vertical_knee_forward":{"use":th,"range":[15,32],"status":"estimated"},
        "knee_bend":{"use":kn,"inside_angle":180-kn,"range":[35,58],"status":"estimated"},
        "shank_from_vertical":{"use":sh,"range":[-28,-18],"note":"ankle lies behind the knee"},
        "ankle_bend":{"use":an,"inside_angle":180-an,"range":[30,48],"status":"estimated"},
        "metatarsus_from_vertical":{"use":mt,"range":[10,22],"note":"toe bases lie ahead of the ankle"},
        "toes":"flat on the ground",
        "hip_abduction":{"use":-3,"range":[-6,3],"note":"minus = knee drawn toward the midline (Daspletosaurus solution pose -4)"},
        "thigh_long_axis_rotation_outward":{"use":8,"range":[5,15],"note":"Daspletosaurus solution pose 7.4"},
        "basis":"Bishop et al. 2018 part III fig. 4: Daspletosaurus solution pose hip 70 deg from the horizontal (= thigh 20 from vertical), knee 40, ankle 34, toe base 14. Bishop et al. 2018 (PLOS ONE) standing birds: 1 - hip height/leg length = 10^(-0.6306*log10(leg length in m) - 1.1332), which for a leg of 1.84 m gives hip height 0.95 x leg length (sum of the joint distances hip-knee, knee-ankle, ankle-toe base), a mean lean of 18 deg per segment before the height of the toe bases is taken off, about 26 with it. The pose here lies between the two."},
 "hip_height":"0.96 x (hip-knee + knee-ankle + ankle-toe base) including about 0.09 m for the toe bases above the ground; about 1.77 m for a femur of 850 mm; will be recomputed from the joint distances of skeleton.json",
 "pelvis_and_back":{"sacrum_slope":{"use":0,"range":[-5,10],"status":"chosen"},"back_rises_toward_shoulders":{"use":5,"range":[0,15],"status":"chosen"}},
 "tail":"base level with the hips, first third horizontal or 0 to 5 deg down, tip about hip height; range +-10 deg (chosen)",
 "neck":{"basis":"Snively et al. 2013 (MOR 693, A. jimmadseni) table 1 and figs 10 to 12, measured by the lead of this part; final numbers follow",
   "slope_above_horizontal_from_base_to_head":{"C10-C8":45,"C8-C6":38,"C6-C4":25,"C4-C2":8},"range_of_base_slope":[28,55],"status":"chosen inside the joint limits of Snively 2013"},
 "head":{"snout_down_from_horizontal_tooth_row":{"use":12,"range":[0,25],"status":"chosen"}},
 "centre_of_mass":"0.18 x (femur/ femur of MOR 693) m ahead of the hip joints (Bates et al. 2009: MOR 693 0.184 ahead, 0.141 below; range of their 13 models 0.02 to 0.345 ahead)"}}}
json.dump(d,open(P,'w'),indent=1); print('ok')

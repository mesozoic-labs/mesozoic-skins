import json
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/movement.json'
d=json.load(open(P))
d['meta']['state']='PRELIMINARY 01:12 UTC: recommendation.standing_pose is usable and corrected (head angle changed from 12 to 2.5 deg snout down after opening Witmer and Ridgely 2009 fig. 11B); everything else follows'
s=d['recommendation']['standing_pose']
s['neck']={"basis":"Snively et al. 2013 (MOR 693, A. jimmadseni): each vertebra matched between the published poses (fig. 10 up/down, fig. 12 retracted/protracted), measured by the movement researcher; standing pose chosen between their neutral, raised and retracted poses, inside every joint limit found",
 "slope_of_each_centrum_axis_above_horizontal_going_forward":{"C10":20,"C9":25,"C8":32,"C7":39,"C6":41,"C5":35,"C4":27,"C3":19,"C2":13},
 "published_neutral_for_comparison":{"C9":19.7,"C8":8.5,"C7":16.2,"C6":18.6,"C5":8.8,"C4":6.9,"C3":-1.9,"C2":0.0},
 "status":"chosen inside measured limits","defensible":"rear neck 20 to 50 deg, front neck 0 to 35 deg"}
s['head']={"gum_line_of_upper_jaw_snout_down_from_horizontal":{"alert":2.5,"relaxed_or_walking":8,"range":[0,20]},"status":"alert value measured by the movement researcher on Witmer and Ridgely 2009 fig. 11B (A. fragilis inner ear UMNH VP 18050 set level in the skull of MOR 693): the authors call the posture 'essentially horizontal'"}
s['note_on_femur']='individual.json now gives femur 770 mm (not 850) for USNM 4734: angles unchanged, hip height will be recomputed from skeleton.json (about 1.63 to 1.70 m)'
json.dump(d,open(P,'w'),indent=1); print('ok')

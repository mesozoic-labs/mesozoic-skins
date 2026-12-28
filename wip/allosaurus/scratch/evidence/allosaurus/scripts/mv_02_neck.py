import json
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/movement.json'
d=json.load(open(P))
B=['C9','C8','C7','C6','C5','C4','C3','C2','skull']
neutral=[19.7,8.5,16.2,18.6,8.8,6.9,-1.9,0.0]
R=[0,12,26.5,38.5,25.5,16,5.5,-5,-5]; U=[0,5,12.5,18,23.5,32,35.5,40.5,43.5]
T=[.6*r+.25*u for r,u in zip(R,U)]; T[8]=16.1    # skull: gum line from 18.6 down (neutral pose) to 2.5 down (alert, level inner ear)
sl=[round(a+b) for a,b in zip(neutral,T)]
jt=[round(T[i+1]-T[i],1) for i in range(8)]
s=d['recommendation']['standing_pose']
s['neck']={"basis":"Snively et al. 2013 (MOR 693, A. jimmadseni; each vertebra matched between the published poses by the movement researcher, noise 1.5 to 3 deg). Alert standing pose = neutral articulation + 0.6 x their retracted pose + 0.25 x their raised pose; every joint stays inside the turns the authors used.",
 "slope_of_the_line_between_the_two_joint_centres_of_each_vertebra_above_horizontal":dict(zip(B[:8],sl)),
 "same_in_the_published_neutral_pose":dict(zip(B[:8],neutral)),
 "turn_of_each_bone_against_the_neutral_articulation_front_end_up":{b:round(t,1) for b,t in zip(B,T)},
 "turn_per_joint_against_neutral_up_positive":dict(zip(['C9/C8','C8/C7','C7/C6','C6/C5','C5/C4','C4/C3','C3/C2','C2/skull'],jt)),
 "shape":"S-curve: steepest at C7 and C6 (middle of the neck), flat behind the head; C10 and the first back vertebrae rise about 15 to 20 deg",
 "frame":"the authors' frame, in which C9 rises 19.7 deg. If the front of the back in the model rises more or less than 20 deg at C9, add the difference to all.",
 "relaxed_or_walking":"half of these turns for C8 to C2; gum line 8 deg snout down","status":"chosen inside measured limits","defensible":"0 to 1 x the retracted pose, 0 to 0.6 x the raised pose"}
d['meta']['state']='PRELIMINARY 01:25 UTC: standing_pose usable; neck corrected once more (this version is measured from the published poses and is the one to use); everything else follows'
json.dump(d,open(P,'w'),indent=1); print(sl,jt)

import json,math
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/movement.json'
d=json.load(open(P)); s=d['recommendation']['standing_pose']; g=s['leg']
g['thigh_from_vertical_knee_forward']={"use":25,"range":[15,32],"status":"estimated"}
g['knee_bend']={"use":50,"inside_angle":130,"range":[35,58],"status":"estimated"}
g['shank_from_vertical']={"use":-25,"range":[-30,-18],"note":"ankle lies behind the knee"}
g['ankle_bend']={"use":38,"inside_angle":142,"range":[30,48],"status":"estimated"}
g['metatarsus_from_vertical']={"use":13,"range":[8,20],"note":"toe bases lie ahead of the ankle"}
r=math.pi/180; a,b,c,z=.675,.695,.325,.065
x=a*math.sin(25*r)-b*math.sin(25*r)+c*math.sin(13*r); h=z+a*math.cos(25*r)+b*math.cos(25*r)+c*math.cos(13*r)
g['check_with_interim_joint_distances']={"hip_knee_m":a,"knee_ankle_m":b,"ankle_toe_base_m":c,"toe_base_above_ground_m":z,"hip_height_m":round(h,3),"toe_base_ahead_of_hip_m":round(x,3),"degree_of_crouch":round(1-(h)/(a+b+c+z),3),"note":"interim distances are the finished T. rex's shares of bone length applied to femur 770, tibia 690, metatarsal III 327 mm; replace them by the joint distances of skeleton.json and KEEP THE ANGLES"}
s['hip_height']="follows from the angles and the joint distances of skeleton.json; with the interim distances about 1.62 m (range 1.58 to 1.68)"
s['balance']="centre of mass about 0.19 m ahead of the hips (chosen from Bates et al. 2009, 0.184 m in MOR 693), toe bases about 0.06 m ahead: the centre of mass lies about 0.12 to 0.13 m ahead of the toe bases, under the first toe bones"
d['meta']['state']='PRELIMINARY 01:29 UTC: standing_pose usable (leg and neck corrected, angles final unless noted); everything else follows'
json.dump(d,open(P,'w'),indent=1); print(g['check_with_interim_joint_distances'])

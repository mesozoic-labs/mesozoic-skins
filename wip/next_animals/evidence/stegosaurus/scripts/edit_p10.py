"""One-time edit of p10_recommendation.py for the final plate places, the finger height of the walk and small corrections (own code)."""
import re
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvj/p10_recommendation.py'; s=open(B).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
# rig block
a=s.index("    # ---------------------------------------------------------------- rig grouping"); b=s.index("    # ---------------------------------------------------------------- 3 plates")
s=s[:a]+'''    # ---------------------------------------------------------------- rig grouping
    G=json.load(open(W+'rig_table.json')); H_=G['test']
    R['joints_of_a_small_rig']=dict(idea='The spine joints of the bone researcher (skeleton.json, recommendation.spine_joints), used unchanged in the back and tail. In the neck one joint is added (C9/C10) and the two front ones move one vertebra back, so that each of the plates 6, 7, 8 and 9 has a bone of its own and no joint lies under the middle of a plate. Each rig joint takes the SUM of its real joints.',
      columns=['part','pivot = between these two vertebrae','pivot x (m)','pivot z (m)','real joints summed','how many','sideways each way (deg)','up (deg)','down (deg)','plates and spikes on the bone in front of the pivot (neck, back) or behind it (tail)','joint in skeleton.json'],rows=G['rows'],
      totals={k:dict(real_joints=v[0],sideways_each_way=v[1],up=v[2],down=v[3]) for k,v in G['totals'].items()},status='chosen',
      check='tested against the full chain of 71 real joints: at the full limits every plate from 4 to 19 and both spike pairs point in the same direction as in the full chain and stand within 19 mm of it (neck and back) or 12 mm (tail); in the strike pose within 22 mm and 2.3 deg; only the three small plates behind the head turn 6 to 18 deg too far',
      rest='hip block = D13, D14, the fused hips and Cd1, with plate 12; skull joint x 2.483 z 1.239; jaw joint x 2.489 z 1.140. The back may also stay one stiff piece: then plates 9 to 12 keep their places to each other',
      skin='plate 13 reaches from x -0.516 to -0.105 over three rig joints but turns only with Cd2 and Cd3: the skin behind its foot has to slide up to 3 cm sideways under it')
'''+s[b:]
# plates and motion
a=s.index("      what_the_plates_allow=["); b=s.index("      skin='beside a plate of 0.48 m base")
s=s[:a]+'''      set_the_bases='move the bases of plates 1 to 8 by 5 mm and of plates 13 to 19 by 10 mm farther from the midline than skeleton.json has them (y of the base middle then about 0.012 to 0.018 and 0.019 to 0.024 m). Then all limits below are free on both sides. Without the move the feet of 5-6 (neck to the right) and 13-14 (tail to the left) meet INSIDE the skin, where nobody sees it, but 17-18 come to 4 mm about 2 cm above the skin with the tail fully right',
      what_the_plates_allow=['neck sideways: after the move no pair touches below 8 deg per joint; limit 6','neck up: 7-9 touch at 3 deg per joint (C9/C10 to C13/D1), 6-8 at 4; limit 2 behind, 4 in front leaves 15 mm','back: free (first contact 7.5 deg sideways, 11 up)','tail sideways: after the move free up to 9.5 deg per joint; at the limits 23 mm (13-14, left) and 24 mm (17-18, right) remain','tail up: 13-15 touch at 5.5 deg per joint; limit 2','not together: neck fully up AND fully left (6-8, 4 mm), tail fully up AND fully left (13-14, 3 mm)','bending down never closes a gap'],
'''+s[b:]
rep("In a mirrored animal the strike pose and the 13-14 rule change sides too.","In a mirrored animal left and right change in this table too.")
# small corrections
rep("'bones of USNM 4929 etc. scaled; the hand of this individual was not found'","'carpus 0.040 + metacarpals 0.075 to 0.080 m + fingers and pad (see hand_height); the hand of this individual was not found, the mount has models'")
rep("'spikes sit here; sum of all joints 187.5, tip then at x -0.57, y 1.56 m; upper bound 3 / 5 / 6 / 4 = 219'","'spikes sit here; sum of all joints 187.5: the tip of the level tail then stands at x -0.67, y 1.58 m beside the hip; upper bound 3 / 5 / 6 / 4 = 219'")
rep("'the standing pose already bends them up 4 to 8 each; 2 more is what the museum mount shows farther forward'","'the standing pose already bends them up 4 to 8 each, and plates 7 and 9 touch at 3 more'")
rep("'2 down brings the tip to the ground (0.03 m), 2 up lifts it to 3.1 m; twist: \"minimal\", at most 0.3 per joint'","'2 down brings the tip to the ground (0.04 m), 2 up lifts it to 3.1 m; twist: \"minimal\", at most 0.3 per joint'")
# walk
rep("the shoulder is 0.78 m high","the shoulder is 0.79 m high"); rep("the shoulders ride 6 cm lower than in standing","the shoulders ride 5 cm lower than in standing")
rep("'shoulder':0.778,","'shoulder':0.793,"); rep("shoulders not higher than 0.755 m","shoulders not higher than 0.77 m")
rep("r('sole at landing','toes 6 up, flat after 10 % of the ground time','deg','3 to 10','chosen','elephants land nearly flat')","r('sole at landing','toes 6 up, flat after 10 % of the ground time','deg','3 to 10','chosen','elephants land nearly flat. The table keeps the toe joint at its standing height; so that the rear edge of the sole just touches at landing, lift the foot there by its length behind the toe joint x sin 6 deg = about 1.5 cm (hind) and 0.7 cm (fore), fading to 0 at 10 %')")
rep("r('hip joints above the ground',1.48","r('hip joints above the ground',1.48")
# poses
rep("'tail tip':[-1.31,1.66,2.20],'spike tips left front, right front, left rear, right rear':[[-1.13,1.41,2.23],[-1.69,1.50,2.47],[-1.10,1.51,2.28],[-1.47,1.70,2.42]],'beak':[2.35,0.83,1.08]","'tail tip':[-1.32,1.65,2.19],'spike tips left front, right front, left rear, right rear':[[-1.11,1.34,2.22],[-1.65,1.46,2.52],[-1.10,1.52,2.26],[-1.46,1.67,2.49]],'beak':[2.35,0.82,1.08]")
rep("full limit 187 deg brings the tip to x -0.56, y 1.56, z 1.91. Bend to the LEFT: there plates 13 and 14 stay 24 mm apart. As a movement: left limit to right limit in 1.0 s (0.6 to 1.5) = 11 m/s at the spike tips, back in 1 to 4 s","full limit 187 deg brings the tip to x -0.60, y 1.55, z 1.90. Left or right is free to choose: with the bases moved as in plates_and_motion 20 mm (13-14) remain to the left, 28 mm (17-18) to the right. As a movement: left limit to right limit in 1.0 s (0.6 to 1.5) = 11 m/s at the spike tips, back in 1 to 4 s")
rep("{'beak':[2.46,0,0.20],'eye height':0.42","{'beak':[2.47,0,0.20],'eye height':0.42"); rep("{'beak':[2.76,0,1.47],'eye height':1.46}","{'beak':[2.77,0,1.47],'eye height':1.46}")
rep("{'beak':[2.20,0.90,1.1],'eye':'0.72 m beside the midline'}","{'beak':[2.21,0.90,1.09],'eye':[2.21,0.71,1.21]}")
rep("'lowest point of the tail':0.68","'lowest point of the tail':0.67")
rep("combinations='tail fully right and fully up not together (plates 13 and 14); neck down 7 / 4","combinations='not together: tail fully up with fully left (plates 13-14), neck fully up with fully left (plates 6-8); neck down 7 / 4")
rep("'neck 1 / 2':{'pitch':[-6,21],'yaw':[-18,18]},'neck 3':{'pitch':[-12,12],'yaw':[-18,18]},'neck 4':{'pitch':[-16,16],'yaw':[-24,24]}","'neck and tail joints':'table joints_of_a_small_rig: there up = negative pitch in the neck and positive pitch in the tail'")
rep(",'tail joints':'table joints_of_a_small_rig'}","}")
rep("R['decide']=['plate places: recommended skeleton (as the mount) or the found places 0.3 to 0.45 m farther forward for plates 9 to 12 (see conflicts)'","R['decide']=['plate places: skeleton.json now follows the two finds; the museum mount has plates 8 to 12 0.3 to 0.45 m farther back. All plate and rig numbers here belong to the places in skeleton.json'")
rep("'horn thickness on the inner faces of plates 13 and 14: at most 3 mm if the tail is to go fully right and up at once'","'horn on the plate faces: with the bases moved, up to 10 mm on each side fits all single limits except neck up (7-9: 15 mm between the bones, 7 mm each)'")
open(B,'w').write(s)

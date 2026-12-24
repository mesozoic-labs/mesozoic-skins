import sys, json; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from db import *
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
d=load(); R=d['recommendation']
M(d,'eye_pupil_light','pupil area when fully closed, share of the open area: light from the front, light from above; brightness above which it closes no further: front, above',
  {'closed_share_front':0.103,'closed_share_above':0.181,'enough_light_front':17.6,'enough_light_above':26.4},'share of area; cd/m2','Octopus vulgaris (living)','soto2020','Results, pupil light reaction; Table 2','measured','printed in the paper',
  'by day the light at 30 to 40 m is far above this (about 11 000 lux coming down at 30 m of clear water, computed from the light values of this file; a pale object then has about 1000 cd/m2), so the pupil of a daytime picture is closed to its slit')
q=json.load(open(K+'work_surface/pupil.json'))['recommended']
d['outlines']['pupil_recommended_day']={'source':'hanke2019','figure':'Fig. 1A and 1B, traced; mixed to the closed area for light from above (18.1 %, soto2020)','scale':'mm, for a skin opening 10.5 mm wide','points':q,'status':'estimated','note':'x along the slit, y up, origin = middle of the pupil. Level in the world, not tilted with the body. Which end points to the arms is not known; the ends differ little.'}
e=R['eye']; v=dict(e)
new={}
for k,x in v.items():
    if k=='pupil_bright':
        new['pupil_recommended']={'value':{'width':7.2,'middle_height':1.2,'end_height':2.3},'range':[0.5,1.9],'basis':'estimated','confidence':'middle','source':'eye_pupil_light, eye_opening_A, eye_opening_B; outline pupil_recommended_day','note':'RECOMMENDED for a daytime picture: level bar with flared ends, 11.5 mm2 = 18 % of the fully open pupil (9 mm). range = height in the middle'}
        x=dict(x); x['note']='with a lamp shining straight at the eye (10 % of the open area): level slit with flared ends, upper edge bulging down; outline pupil_bright_vulgaris'
    if k=='pupil_middle_light':
        x=dict(x); x['note']='only at dusk or in a very dark scene (28 % of the open area); outline pupil_middle_vulgaris'
    if k=='pupil_dark':
        x=dict(x); x['note']='at night only (below about 1 cd/m2 it is already closing)'
    new[k]=x
R['eye']=new
R['looks']['C_soft']['note']='rejected: muscle is preserved in the fossils, and every jelly-bodied octopod family in the table of kear1995 is listed as "Oceanic", none as "Shelf"'
R['suckers']['count']['value']='about 118 per row, 236 per arm; about 220 of them 0.3 mm or wider'
R['caption']='Seen in the fossils: eight arms with two rows of round suckers without rings or fringe, eyes about 15 mm wide, a muscular body, an ink sac, fin cartilage at the shell remnants. Taken from living octopuses: skin, colour, web, funnel, pupil and the thickness of the fins.'
save(d); d=load(); print(len(d['measurements']),len(d['outlines']),list(d['recommendation']['eye']))

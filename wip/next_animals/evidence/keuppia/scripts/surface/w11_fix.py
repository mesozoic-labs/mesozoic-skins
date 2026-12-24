import sys, json; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from db import *
d=load(); R=d['recommendation']; K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
S_=R['suckers']
S_['rows']=dict(value='two rows; stalk middles 0.87 x D apart; each sucker leans outward by 12 deg, which moves its rim 0.135 x D outward: rims 1.14 x D apart, a slit of about 0.15 x D between the rows',range=[0.55,1.4],basis='estimated',confidence='middle',source='rows 2.45 mm apart at 48 mm and 1.45 mm at 95 mm on the holotype sketch (fossil_part), 1.57 to 2.07 mm (holo_rows_apart); lean of living suckers 25 to 40 deg (arm_sucker_seat)',note='12 deg keeps the rims as close together as the fossil draws them and still free of each other; let it grow to 25 to 40 deg where the arm is pressed flat or holds something. At the arm base the rims reach about 0.6 mm beyond the sides of the arm.')
for c in d['conflicts']:
    if c['topic'].startswith('closed eye fold'):
        c.update(topic='neck and collar',one='a neck and a free collar edge all round, as in squids and cuttlefishes',other='the fossils show head and mantle fused on the back (Treatise 73; Treatise 138, "dorsal mantle fused with head")',use='no neck and no collar on the back; the mantle is open only below and at the sides',why='seen on fossils of Palaeoctopus and Keuppia')
    if c['topic']=='colour organs in every relative':
        c.update(other='Meyer 1906 (second-hand, through the Nanaimoteuthis pack): the large pigment cells in the skin of the finned Opisthoteuthis cannot open and close',why='the exceptions are finned deep-sea octopods; Keuppia lived in light, near the surface')
save(d)

import json,numpy as np
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
S=json.load(open(B+'skeleton.json')); M={q['id']:q for q in S['measurements']}
print('plate | outline L x H | Table 4 length, height | greatest diameter of the outline')
for n in range(1,20):
    O=np.array(S['outlines']['plate_%02d_side'%n]['points'],float); L,H=np.ptp(O,0); D=max(np.hypot(*(O-p).T).max() for p in O[::3]); a=M.get('T4_plate_%d_length_front_to_back'%n); b=M.get('T4_plate_%d_height'%n)
    print('%2d | %4.0f x %4.0f | %s, %s | %.0f'%(n,L,H,a and a['value'],b and b['value'],D), '' if not a or not b else ' ratio L %.2f H %.2f'%(L/a['value'],H/b['value']))
for k in ('L1','R1','L2','R2'):
    O=np.array(S['outlines']['spike_%s_side'%k]['points'],float); D=max(np.hypot(*(O-p).T).max() for p in O[::3]); print(k,'outline length %.0f'%D,[ (i,M[i]['value']) for i in M if i.startswith('T5_spike') and ({'L1':'left_1','R1':'right_1','L2':'left_2','R2':'right_2'}[k] in i)])

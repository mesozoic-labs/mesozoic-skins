import json
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
S=json.load(open(E+'work_check/d25_s006.json')); d=json.load(open(E+'skeleton.json')); M={m['id']:m['value'] for m in d['measurements']}
def cel(n,r): c,st=S[n]; return float(c['%d,%d'%(r,st[0][1])])
ok=bad=0
def chk(i,v,tol=2e-3):
    global ok,bad
    a=M[i]; g=abs(a-v)<=tol*abs(v); ok+=g; bad+=not g
    if not g: print('DIFF',i,a,v)
for r,k in zip(range(2,9),'head neck trunk tail upper_arm forearm hand'.split()): chk('D25_length_'+k,cel('Segment lengths',r))
for r,k in zip((10,11,12),'thigh shank foot'.split()): chk('D25_length_'+k,cel('Segment lengths',r))
hv='head neck trunk tail upper_arm forearm hand thigh shank metatarsals toes'.split()
for r,k in enumerate(hv,2): chk('D25_hull_'+k,cel('Hull volumes & expansions iso',r))
for r,k in ((14,'neck_armour'),(15,'trunk_armour'),(16,'tail_armour')): chk('D25_hull_'+k,cel('Hull volumes & expansions iso',r))
for r,k in enumerate(hv):
    chk('D25_flesh_bird_iso_'+k,cel('Hull volumes & expansions iso',23+r)); chk('D25_flesh_reptile_iso_'+k,cel('Hull volumes & expansions iso',40+r))
    chk('D25_flesh_bird_allo_'+k,cel('Hull volumes & expansions allo',23+r)); chk('D25_flesh_reptile_allo_'+k,cel('Hull volumes & expansions allo',40+r))
print('ok',ok,'bad',bad, M['D25_centre_of_mass_forward'],M['D25_mass_preferred_iso'],M['D25_mass_preferred_allo'],M['D25_hip_to_shoulder_forward'],M['D25_hip_to_shoulder_down'])

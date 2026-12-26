# which vertebra carried the front spikes in poses.json? places of the front spike tips with Cd35 and with Cd39
import sys,io,contextlib; B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
src=open(B+'scripts/check/poses.py').read().split("res={}\nfor nm,kw in P.items():")[0]; g={}; sys.argv=['poses.py']; exec(src,g)
K=g['K']; pose=g['pose']; P=g['P']; ap=g['ap']; SP=K.R['spikes']
for nm in ('tail raised to strike, new','tail left, new limit','tail up','tail down','tail up + left (new limit)'):
    T=pose(**P[nm])
    print(nm); 
    for q in SP:
        print('   ',q['name'],'Cd35',ap(T,'CD35',q['tip_bone']),'Cd39',ap(T,'CD39',q['tip_bone']),'places()',g['places'](T)['spike '+q['name']])

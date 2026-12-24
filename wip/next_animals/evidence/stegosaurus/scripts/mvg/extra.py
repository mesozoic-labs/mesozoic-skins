import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import rec
from poses import *
from axial import tail,neck
import json
r=lambda v:[round(float(a),2) for a in v]
def nk(rear,front): return {**{k:rear for k in REAR},**{k:front for k in FRONT}}
for pitch,(a,b,sk) in((5,(7,3,0)),(5,(7,4,5)),(5,(8,3,0)),(7,(7,3,0)),(0,(7,4,25)),(3,(7,4,0)),(8,(6,3,0))):
    X,p=pose(nup=nk(-a,-b),skull_up=-sk,pitch=pitch); d=p['beak']-p['head']; print('pitch',pitch,'neck',a,b,'skull down',sk,'beak',r(p['beak']),'eye',r(p['eye']),'axis %.0f'%np.degrees(np.arctan2(-d[2],d[0])),'shoulder z %.2f'%p['shoulderL'][2])
for a,b,sk in((1,3,15),(2,4,15),(3,5,15)):
    X,p=pose(nup=nk(a,b),skull_up=sk); print('up',a,b,sk,'beak',r(p['beak']),'eye',r(p['eye']))
for nm,t in(('up limit',[(2,14,2.5),(15,19,1.),(20,46,2.5)]),('up 2.5 all',[(2,46,2.5)]),('down 2',[(2,46,-2)]),('down 3 from Cd2-20',[(2,20,-3)]),('down limit 3 to ground?',[(2,30,-2.2)])):
    o,sp=tail({int(k[2:]):v for k,v in tab(t).items()},{}); z=[o[i][2] for i in range(1,47)]; print(nm,'tip',r(o[46]),'lowest',round(min(z),2),'spikes',{k:r(v) for k,v in sp.items()})
# curves for the outlines (mm): neck side view, tail top view
def necks(rear,front,sk,pitch):
    n=neck({**{k:rear for k in REAR},**{k:front for k in FRONT}},{},sk); a=np.radians(pitch); f=lambda q:HP+Ry(a)@(np.array(q)-HP); return [[round(1000*float(f(c)[0])),round(1000*float(f(c)[2]))] for _,c in n['chain'][2:]]+[[round(1000*float(f(n[k])[0])),round(1000*float(f(n[k])[2]))] for k in('head_joint','beak')]
L=LEFT; out=dict(neck_stand=necks(0,0,0,0),neck_feeding=necks(-6,-3,15,3),neck_high=necks(1,3,10,0))
for nm,f in(('tail_strike',.7),('tail_limit',1.)):
    o,_=tail({int(k[2:]):v for k,v in tab([(2,14,1.5),(15,19,.7),(20,46,.7)]).items()} if nm=='tail_strike' else {},{int(k[2:]):f*v for k,v in L.items()}); out[nm+'_top']=[[round(1000*float(o[i][0])),round(1000*float(o[i][1]))] for i in range(1,47)]; out[nm+'_height']=[[i,round(1000*float(o[i][2]))] for i in range(1,47)]
o,_=tail({},{}); out['tail_stand_side']=[[round(1000*float(o[i][0])),round(1000*float(o[i][2]))] for i in range(1,47)]
nl=neck({},{**{k:6 for k in REAR},**{k:6 for k in FRONT}},0,15); out['neck_limit_left_top']=[[round(1000*float(c[0])),round(1000*float(c[1]))] for _,c in nl['chain'][2:]]+[[round(1000*float(nl[k][0])),round(1000*float(nl[k][1]))] for k in('head_joint','beak')]
json.dump(out,open(W+'curves.json','w')); print({k:(len(v),v[0],v[-1]) for k,v in out.items()})

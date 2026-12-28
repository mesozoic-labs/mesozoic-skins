"""Named poses and legs in the air, worked out again with the corrected weights (every place counted once, whole thighs move with the legs).
Uses the joint chain of the movement part (scripts/mv_pose3.py), writes only into work_check/."""
import sys,json
F='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
sys.path.insert(0,F+'scripts'); sys.dont_write_bytecode=True
import numpy as np
import mv_pose3 as P
P.M.update(head=42.4,neck=85.4,trunk=497.3,tail=356.4,arm=5.7,thigh=78.9,shank=27.5,meta=7.5,toes=4.1)
tot=P.M['head']+P.M['neck']+P.M['trunk']+P.M['tail']+2*sum(P.M[k] for k in('arm','thigh','shank','meta','toes')); print('sum',tot)
src=json.load(open(F+'work_move/poses3.json')); new={}
for n,r in src.items():
    q=dict(r['p']); q['trunk_x']=.570
    for k in('neck','tail_yaw','tail_slope'):
        if k in q: q[k]=np.array(q[k],float)
    o=P.body(q); T=[l['T'] for l in o['legs']]; new[n]=dict(cm=o['cm'].round(3).tolist(),ahead_of_toe_bases=[round(float(o['cm'][0]-t[0]),3) for t in T],aside_of_toe_bases=[round(float(o['cm'][1]-t[1]),3) for t in T])
    print('%-36s old %s new %s ahead of the toe bases %s'%(n,r['cm'],new[n]['cm'],new[n]['ahead_of_toe_bases']))
# legs in the air
L1,L2,L3=P.L1,P.L2,P.L3; M=P.M; rad=np.pi/180
def leg(th,kn,an):
    sh=th-kn; me=sh+an; K=L1*np.sin(th*rad); A=K+L2*np.sin(sh*rad); T=A+L3*np.sin(me*rad); z=-(L1*np.cos(th*rad)+L2*np.cos(sh*rad)+L3*np.cos(me*rad))
    return (M['thigh']*(.45*K-.03)+M['shank']*(K+.4*(A-K))+M['meta']*(A+T)/2+M['toes']*(T+.12))/tot,T,z
s0=leg(25,50.4,37.7); print('one leg',M['thigh']+M['shank']+M['meta']+M['toes'],'kg',round(100*(M['thigh']+M['shank']+M['meta']+M['toes'])/tot,1),'%')
for n,a in(('thigh 83 forward, knee 110, ankle 60',(83,110,60)),('thigh 83 forward, knee 20',(83,20,20)),('thigh 40 back, knee 40',(-40,40,40))):
    c,T,z=leg(*a); print(n,'centre of mass moves',round(c-s0[0],3),'toe base x',round(T,2),'z',round(1.703+z,2)); new['leg: '+n]=round(c-s0[0],3)
# tail to the side
n=np.arange(1,49); y=np.where(n<=15,5,3.5)
base=dict(hip=1.703,feet=[(.052,.19,0),(.052,-.19,0)],meta=[13,13],trunk_x=.570)
o=P.body(dict(base,tail_yaw=y/2.)); print('tail half of all limits sideways: cm',o['cm'].round(3),'tip',o['tail'][-1].round(2)); new['tail half sideways']=[o['cm'].round(3).tolist(),o['tail'][-1].round(2).tolist()]
json.dump(new,open(F+'work_check/poses_new_cm.json','w'),indent=1)

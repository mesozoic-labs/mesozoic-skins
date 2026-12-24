"""Adds to the stride table: sideways lean of the whole limb, bend of the toes, whole-body rows; writes work/gait_table.json (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import numpy as np, json
from gait import *
W='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work/'; g=json.load(open(W+'gait.json')); p=g['par']
t,F,cx,cy,X,Y=com_sway(p); sway=lambda a: float(np.interp(a%1,t,Y,period=1.))
out={}
for k,cols in(('LH',0),('LF',0)):
    rows=[]; hind=k[1]=='H'; D=p['Dh'] if hind else p['Df']; yj=p['hipy'] if hind else p['shy']; yp=p['hy'] if hind else p['fy']; offpitch=None
    for r in g['tab'][k]:
        q=r['share'] if r['share']<1 else 0.; tt=(q+p['phase'][k])%1; roll=body(tt,p,0)[2 if hind else 3]
        yjoint=yj*np.cos(np.radians(roll))+sway(tt); h=r['joint_height']-(p['ha'][1]+p['hr'] if hind else p['fa'][1]+p['fr'])
        lean=np.degrees(np.arctan2(yp-yjoint,h))                                       # + = foot farther out than the joint
        down=q<=D+1e-9; s=(q-D)/(1-D) if not down else 0
        toes=max(0.,r['sole']) if down else float(np.interp(s,[0,.25,.6,1.],[40 if not hind else 42,15,5,6]))
        rows.append([r['share'],r['time_from_left_hind_landing'],1 if down else 0,r['toe_joint_ahead'],round(float(r['lift']),3),round(r['joint_height'],3),r['upper'],r['lower'],r['inner'],r['end'],r['sole'],round(toes,0),round(float(lean),1)])
    out[k]=rows
    print(k); [print(x) for x in rows]
B=[]
for b in g['body']:
    a=b['t']; hl=limb(a,p,'LH')['jz']; hr=limb(a,p,'RH')['jz']; sl=limb(a,p,'LF')['jz']; sr=limb(a,p,'RF')['jz']
    B.append([a,b['hips'],b['shoulders'],round(float(hl),3),round(float(hr),3),round(float(sl),3),round(float(sr),3),b['roll_hips'],b['roll_shoulders'],b['yaw_hips'],round(b['pitch'],2),b['sway'],b['load']['LH'],b['load']['LF'],b['load']['RH'],b['load']['RF']])
[print(x) for x in B]
S,WB=p['S'],p['W']; ph=p['phase']
prints={k:[round(ph[k]*S+(p['ahead_h'] if k[1]=='H' else WB+p['ahead_f']),3),(1 if k[0]=='L' else -1)*(p['hy'] if k[1]=='H' else p['fy'])] for k in('LH','LF','RH','RF')}
print('prints (ground coordinates, hip at x = 0 at t = 0):',prints,'hand ahead of the foot print of the same side:',round((prints['LF'][0]-prints['LH'][0])-S,3),'pace angulation hind %.0f fore %.0f'%tuple(np.degrees(2*np.arctan2(S/2,2*y)) for y in(p['hy'],p['fy'])))
hs=np.mean([b[12]+b[14] for b in B]); print('mean hind share',hs)
json.dump(dict(par=p,rows=out,body=B,prints=prints,hind_share=round(float(hs),3)),open(W+'gait_table.json','w'))

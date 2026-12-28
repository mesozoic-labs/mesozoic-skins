"""Walk table: does this leg (0.670, 0.738, 0.365) with the angles of the table put the foot where the table says, is the foot fixed on the ground, are all angles inside the limits? json only."""
import json, math
import numpy as np
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
M=json.load(open(P+'movement.json'))['recommendation']; w=M['walk']['hind_leg']; c=w['columns']; A=np.array(w['rows'],float)
col=lambda s:[i for i,q in enumerate(c) if q.startswith(s)][0]
L=(0.670,0.738,0.365); rad=np.radians
out=[]
for r in A:
    yaw,roll,sway=r[col('pelvis yaw')],r[col('pelvis roll')],r[col('body sway')]
    hx=-0.12*math.sin(rad(yaw)); hy=0.12*math.cos(rad(yaw))+sway; hz=r[col('hip joint height')]
    ky,ay,ty=r[col('knee beside')],r[col('ankle beside')],r[col('toe base beside')]
    p=np.array([hx,hy,hz]); 
    for ang,l,y in ((r[col('thigh from')],L[0],ky),(r[col('shank from')],L[1],ay),(r[col('metatarsus from')],L[2],ty)):
        dy=y-p[1]; s=math.sqrt(max(l*l-dy*dy,0)); p=np.array([p[0]+s*math.sin(rad(ang)),y,p[2]-s*math.cos(rad(ang))])
    out.append((r[0],p[0],r[col('toe base ahead')],p[2],r[col('toe base height')]))
O=np.array(out); print('pct  x_calc x_table  z_calc z_table'); 
for o in O: print('%5.0f %7.3f %7.3f %7.3f %7.3f'%tuple(o))
print('largest difference x',np.abs(O[:,1]-O[:,2]).max(),'z',np.abs(O[:,3]-O[:,4]).max())
g=A[A[:,0]<=70]; print('foot path on the ground: slope m per stride',np.polyfit(g[:,0]/100,g[:,col('toe base ahead')],1)[0])
print('ranges: hip fwd',A[:,1].min(),A[:,1].max(),'knee',A[:,4].min(),A[:,4].max(),'ankle',A[:,5].min(),A[:,5].max(),'toe base',A[:,8].min(),A[:,8].max(),'out',A[:,2].min(),A[:,2].max(),'turn',A[:,3].min(),A[:,3].max())
print(json.dumps(M['limits_for_the_joints_of_skeleton_json'])[:5000])

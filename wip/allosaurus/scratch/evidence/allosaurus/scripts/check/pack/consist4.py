"""Head: do the tooth rows pass each other, do teeth stand in the jaws, volume of the head, fit of head and neck. json only."""
import json, math
import numpy as np
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
H=json.load(open(P+'head.json'))['recommendation']; S=json.load(open(P+'skeleton.json'))['recommendation']
T=H['teeth']
def pts(t,n=15):
    b=np.array([t['x'],t['y'],t['z_bone_edge']]); e=np.array(t['tip_xyz']); f=np.linspace(0,1,n)[:,None]
    c=b+f*(e-b); keepL=np.interp(f[:,0],[0,.25,.5,.75,.9,1],[1,.95,.88,.68,.4,.05]); keepW=np.interp(f[:,0],[0,.25,.5,.75,.9,1],[1,.95,.82,.6,.35,.05])
    return c,keepL*t['base_length']/2,keepW*t['base_width']/2
def rot(c,a):
    a=math.radians(a); x,z=c[:,0],c[:,2]; return np.c_[x*math.cos(a)+z*math.sin(a),c[:,1],-x*math.sin(a)+z*math.cos(a)]
for a in (0,2,4,6,8,10,15):
    worst=(9e9,None)
    for l in T['lower_left']:
        cl,ll,wl=pts(l); cl=rot(cl,a)
        for u in T['upper_left']:
            cu,lu,wu=pts(u)
            d=np.abs(cl[:,None]-cu[None]); 
            # scaled gap: outside of both ellipses if (dx/(sum lengths))^2+(dy/(sum widths))^2>1 for points at same height
            same=d[:,:,2]<3
            q=np.hypot(d[:,:,0]/(ll[:,None]+lu[None]),d[:,:,1]/(wl[:,None]+wu[None]))
            if same.any():
                m=np.where(same,q,9e9); k=m.min()
                if k<worst[0]: worst=(k,(l['id'],u['id']),float(np.where(same,d[:,:,1]-wl[:,None]-wu[None],9e9).min()))
    if worst[1] is None: print('open',a,'no teeth at the same height'); continue
    print('open',a,'closest pair',worst[1],'scaled distance (1 = touching)',round(worst[0],2),'smallest side gap mm',round(worst[2],1))
g=H['skin_grid']; x=np.array(g['x'],float); z=np.array(g['z'],float)
def area(row): 
    v=np.array([q if q is not None else 0 for q in row],float); return -2*np.trapezoid(v,z)
Au=np.array([area(r) for r in g['upper']]); Al=np.array([area(r) for r in g['lower']])
o=np.argsort(x); xs=x[o]; A=(Au+Al)[o]
print('area mm2 by x',{int(a):int(b) for a,b in zip(xs,A)})
V=np.trapezoid(A,xs)/1e6; m=xs>=0
xx=np.linspace(0,650,1000); AA=np.interp(xx,xs,A)
print('volume all litres',V,'in front of joint',np.trapezoid(AA,xx)/1e6,'centre x',np.trapezoid(AA*xx,xx)/np.trapezoid(AA,xx))
# centre height
zc=[]
for r1,r2 in zip(g['upper'],g['lower']):
    v=np.array([(a or 0)+(b or 0) for a,b in zip(r1,r2)]); zc.append(np.trapezoid(v*z,z)/np.trapezoid(v,z))
zc=np.array(zc)[o]; ZZ=np.interp(xx,xs,zc); print('centre z',np.trapezoid(AA*ZZ,xx)/np.trapezoid(AA,xx))
# head to world
def world(p,down=2.5):
    a=math.radians(down); j=np.array(H['neck_joint']['center_of_condyle_xyz'],float); q=(np.array(p,float)-j)/1000
    return np.array(S['head_placement']['joint_ball_here'])+np.array([q[0]*math.cos(a)+q[2]*math.sin(a),q[1],-q[0]*math.sin(a)+q[2]*math.cos(a)])
for n,p in (('jaw joint',[0,0,0]),('snout tip',[652,0,75]),('crest top',[200,97,341]),('rear end top',[-45,0,358]),('rear end bottom',[-45,0,-72]),('eye',[162,78,251]),('centre of head volume',[250,0,120])): print(n,np.round(world(p),3))

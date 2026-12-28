"""Pads of the LEFT foot set under the joints of this animal. Sizes from the type track of Megalosauripus transjuranicus x 1.18, places from the joint table."""
import json,sys,math
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'); sys.dont_write_bytecode=True
import numpy as np
from pk_body import R as B,U,tag
J=B['joints']['points']; O=U['outlines']['pads_left_foot_of_this_animal']; q=lambda n: np.array(J[n+'_L'])[:2]
T={'IV_1':('toe_IV_base',None),'II_1':('toe_II_joint_1',('toe_II_base','toe_II_claw_joint')),'II_2':('toe_II_claw_joint',('toe_II_joint_1','toe_II_claw_tip_bone')),'III_1':('toe_III_joint_1',('toe_III_base','toe_III_joint_2')),'III_2':('toe_III_joint_2',('toe_III_joint_1','toe_III_claw_joint')),'III_3':('toe_III_claw_joint',('toe_III_joint_2','toe_III_claw_tip_bone')),
   'IV_2':('toe_IV_joint_1',('toe_IV_base','toe_IV_joint_2')),'IV_3':('toe_IV_joint_2',('toe_IV_joint_1','toe_IV_joint_3')),'IV_4':('toe_IV_claw_joint',('toe_IV_joint_3','toe_IV_claw_tip_bone'))}
fwd={'II_2':14,'III_3':17,'III_2':-5,'IV_4':-14}           # mm along the toe, so that neighbours only touch
nb={'II_1':('II_1','II_2'),'II_2':('II_1','II_2'),'III_1':('III_1','III_2'),'III_2':('III_1','III_3'),'III_3':('III_2','III_3'),'IV_2':('IV_2','IV_4'),'IV_3':('IV_2','IV_4'),'IV_4':('IV_3','IV_4')}
table={'II_1':(65,50),'II_2':(95,55),'III_1':(80,60),'III_2':(60,70),'III_3':(85,65),'IV_1':(115,120),'IV_2':(35,55),'IV_3':(70,60),'IV_4':(55,50)}
P={p['id']:np.array(p['points'],float) for p in O['polygons']}
def area_c(p):
    x,y=p.T; x2,y2=np.roll(x,-1),np.roll(y,-1); a=x*y2-x2*y; A=a.sum()/2; return np.array([((x+x2)*a).sum(),((y+y2)*a).sum()])/(6*A)
C={k:area_c(p) for k,p in P.items()}
rows=[]; poly=[]
for k,(j,d) in T.items():
    if d is None: dirn=0.; turn=-8.; c=q(j)+np.array([-.014,-.006])
    else:
        v=q(d[1])-q(d[0]); dirn=math.degrees(math.atan2(v[1],v[0])); w=C[nb[k][1]]-C[nb[k][0]]; turn=dirn-math.degrees(math.atan2(w[1],w[0])); u=v/np.linalg.norm(v); c=q(j)+u*fwd.get(k,0)/1000
    a=math.radians(turn); M=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]); p=(P[k]-C[k])@M.T/1000+c
    t=math.radians(dirn); e=np.array([math.cos(t),math.sin(t)]); n=np.array([-e[1],e[0]]); L=np.ptp(p@e); Wd=np.ptp(p@n)
    rows.append([k,j,round(float(c[0]),3),round(float(c[1]),3),round(1000*L),round(1000*Wd),'%d x %d'%(round(table[k][0]*1.18),round(table[k][1]*1.18)),round(dirn)]); poly.append({'id':k,'points':[[round(1000*float(x),1),round(1000*float(y),1)] for x,y in p]})
al=np.concatenate([np.array(p['points']) for p in poly])/1000
sole={'rear_x':round(float(al[:,0].min()),3),'front_x':round(float(al[:,0].max()),3),'inner_y':round(float(al[:,1].min()),3),'outer_y':round(float(al[:,1].max()),3)}
sole['length']=round(sole['front_x']-sole['rear_x'],3); sole['width']=round(sole['outer_y']-sole['inner_y'],3)
OUT={'source':'Razzolini2017, SkeletonPart, own','figure':'figures/checked_animal_three_views.png','scale':'body frame of the pack x 1000: mm, x forward from the hip joints, y left','points':None,'polygons':poly,'status':'estimated','note':'pads of the type track x 1.18, each one set under its joint of this animal and turned to the direction of its toe. The rigid track (pads_left_foot_of_this_animal) reaches 40 to 50 mm farther forward with toe III; use THIS outline with the joint table. Right foot: mirror y'}
cl=[]
for t,b in (('I',62),('II',110),('III',107),('IV',82)):
    a=np.array(J['toe_%s_claw_joint_L'%t]); z=np.array(J['toe_%s_claw_tip_bone_L'%t]); v=z-a; h=a+v*1.15; h[2]=max(h[2],.001) if t!='I' else h[2]
    cl.append([t,b,round(b*1.15),round(b*1.09*1.22),[round(float(i),3) for i in h]])
F=tag({'pads':{'columns':['pad','under the joint','x m','y m','length mm','width mm','table of the paper x 1.18 mm','direction deg (+ outward)'],'rows':rows,'thickness_mm':'heel 45, others 28 to 38 under the bone','polygons':poly,'frame':'body frame x 1000'},'sole':dict(sole,unit='m',status='estimated',compare='type track x 1.18: 0.437 to 0.442 long, 0.295 to 0.316 wide; toe III of that track is longer against the others'),
 'claws_with_horn':{'columns':['toe','bone, joint to tip mm','with horn, joint to tip mm','with horn, along the outer curve mm','tip with horn [x, y, z] m'],'rows':cl,'status':'chosen','how':'horn 1.15 (1.1 to 1.3) from joint to tip, 1.22 along the curve; outer curve of the bone 1.09 x its straight length'},
 'touching':'pads and, lightly, the claw tips of toes II to IV touch the ground; the bases of toes II and III stay 10 to 25 mm above it; toe I hangs free','status':'estimated','source':'razzolini2017, gilmore1920, madsen1976'},'corrected','new table: the outline of the track alone did not lie under the joints (toe III 40 to 50 mm too far forward)')
if __name__=='__main__':
    for r in rows: print(r)
    print(sole); print(F['claws_with_horn']['rows'])
    D={r[0]:np.array(r[2:4]) for r in rows}
    from itertools import combinations
    def inside(pt,p):
        x,y=pt; c=False; n=len(p); j=n-1
        for i in range(n):
            if (p[i][1]>y)!=(p[j][1]>y) and x<(p[j][0]-p[i][0])*(y-p[i][1])/(p[j][1]-p[i][1])+p[i][0]: c=not c
            j=i
        return c
    PP={p['id']:p['points'] for p in poly}
    for a,b in combinations(PP,2):
        k=sum(inside(v,PP[b]) for v in PP[a])+sum(inside(v,PP[a]) for v in PP[b])
        if k: print('overlap',a,b,k)

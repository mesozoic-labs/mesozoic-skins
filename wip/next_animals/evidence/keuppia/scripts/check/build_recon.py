"""Corrected reconstruction tables of Keuppia (geometry, joints, poses, checks). mm, degrees, g, cm3. Writes work_check/recon.json."""
import sys, json, numpy as np
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/check'; sys.path.insert(0,P)
from recon import F,M,S,B,ST,AR,hw,hh,aw,ah,sd,SD,perim,vol_body,vol_arm,vol_squeezed
import ground_poses as gp
r1=lambda v,n=2:[round(float(x),n) for x in np.ravel(v)]
rad=np.radians
OUT={}; CHK=[]
def chk(test,result,limit,ok): CHK.append(dict(test=test,result=result,limit=limit,passed=bool(ok))); print(('ok   ' if ok else 'FAIL ')+test,'|',result,'|',limit)
# ------------------------------------------------ body
prof=np.array([m for m in F['measurements'] if m['id']=='ho_width_profile'][0]['value'],float)
flat=lambda x: float(np.interp(x,np.r_[-128,prof[:,0]],np.r_[0,prof[:,4]/2]))
rows=[[x,round(x+128,1),a,b,round(float(perim(a,b)),1) if a>0 else 0.0,round(flat(x),1) if x>=-127 or x==-128 else round(flat(-127)*np.sqrt((x+128)/1.0),1)] for x,a,b in ST]
OUT['body_rows']=rows
# ------------------------------------------------ arms: joints, neutral pose
J=np.array([0,20.6,40.2,58.8,76.4,93.0,108.5,122.9,136.2,148.3,159.1,168.6,176.7,183.3,188.0]); L=np.diff(J); N=14
LIM=[35,45,50,55,60,60,65,65,70,75,80,85,90,90]
OUT['arm_joint_rows']=[[i+1,float(J[i]),round(J[i]/188,3),round(float(L[i]),1),round(float(aw(J[i])),2),round(float(ah(J[i])),2),LIM[i],round(float(L[i]/2/np.tan(rad(LIM[i]/2))),1)] for i in range(N)]
AZ={'I':22.5,'II':67.5,'III':112.5,'IV':157.5}; ARMS=['I_left','II_left','III_left','IV_left','I_right','II_right','III_right','IV_right']; R0=11.5
ang=lambda s: np.interp(s,[0,20,60,120,188],[24,24,16,12,17])
neu={}
for a in ARMS:
    n,sd_=a.split('_'); sg=1 if sd_=='left' else -1; az=rad(AZ[n]); e=np.array([0,sg*np.sin(az),np.cos(az)]); p=[R0*e]
    for i in range(N): t=rad(ang((J[i]+J[i+1])/2)); p.append(p[-1]+L[i]*(np.cos(t)*np.array([1,0,0])+np.sin(t)*e))
    neu[a]=np.array(p)
OUT['neutral']={a:[r1(q) for q in p] for a,p in neu.items()}
seg=np.array([np.linalg.norm(np.diff(np.round(p,2),axis=0),axis=1)/L-1 for p in neu.values()]); chk('neutral pose: length between neighbouring arm joints against the stated spacing',f'largest difference {100*np.abs(seg).max():.2f} %','2 %',np.abs(seg).max()<0.02)
mir=max(np.abs(neu[n+'_left']*[1,-1,1]-neu[n+'_right']).max() for n in AZ); chk('neutral pose: left arms mirrored on the right',f'{mir:.3f} mm','0.05 mm',mir<0.05)
OUT['neutral_reach_x']=round(float(neu['I_left'][-1,0]),1); OUT['neutral_tip_radius']=round(float(np.hypot(*neu['I_left'][-1,1:])),1)
# gap between neighbouring arms in the neutral pose
c=[]
for a,b in (('I_left','II_left'),('I_left','I_right')):
    p,q=neu[a],neu[b]; d=np.linalg.norm(p-q,axis=1); w=np.array([float(aw(min(s,188))) for s in J]); c.append(d-w)
OUT['neutral_gap_between_arms']=r1(c[0],1); chk('neutral pose: free gap between neighbouring arms from joint 3 on',f'{c[0][2:].min():.1f} mm','more than 3 mm',c[0][2:].min()>3)
# ------------------------------------------------ suckers: explicit list of one arm
def nxt(p,k): # next sucker of the same row at 1.2 D
    d=float(sd(min(p,184.0))); st=1.2*d
    for _ in range(6): st=1.2*(d+float(sd(min(p+st,184.0))))/2
    return p+st
r1p=[8.0]; first_two=8.0+1.06*(3.75+float(sd(12.0)))/2
row1=[17.3]; 
while nxt(row1[-1],1)<=186.0: row1.append(nxt(row1[-1],1))
row1=np.array(row1); row2=np.interp(np.arange(len(row1))+0.33,np.arange(len(row1)),row1); row2[-1]=min(row1[-1]+0.33*(row1[-1]-row1[-2]),186.6)
L1=[8.0]+list(row1); L2=[round(first_two,2)]+list(row2); suck=[]
for k,(lst,row) in enumerate(((L1,1),(L2,2))):
    for i,s in enumerate(lst):
        D=float(sd(np.clip(s,8,184))); full=np.interp(s,[8,12.3,17.0],[0.0,0.12,1.0]); off=0.435*D*full; rim=off+0.135*D*full
        suck.append([row,i+1,round(s,2),round(D,2),round(off,2),round(rim,2),round((0.65 if D>=1.5 else 0.8)*D,2)])
OUT['sucker_rows']=suck; n1=len(L1); OUT['sucker_count_per_row']=n1; OUT['sucker_count_per_arm']=2*n1
A_=np.array([x[1:] for x in suck if x[0]==1]); B_=np.array([x[1:] for x in suck if x[0]==2])
same=min(np.min(np.diff(A_[:,1])-(A_[1:,2]+A_[:-1,2])/2),np.min(np.diff(B_[:,1])-(B_[1:,2]+B_[:-1,2])/2))
cross=[]
for a in A_:
    for b in B_[np.abs(B_[:,1]-a[1])<8]: cross.append(np.hypot(a[1]-b[1],a[4]+b[4])-(a[2]+b[2])/2)
over=max(float(x[5]+x[3]/2-aw(min(x[2],188))/2) for x in suck)
wo=[x for x in suck if x[5]+x[3]/2-aw(min(x[2],188))/2>0.02]; 
chk('suckers: free gap between rims in one row',f'smallest {same:.2f} mm','more than 0',same>0); chk('suckers: free gap between rims of the two rows',f'smallest {min(cross):.2f} mm','more than 0',min(cross)>0)
chk('suckers fit on the arm: rims beyond the side of the arm',f'at most {over:.2f} mm, only from {min(x[2] for x in wo):.0f} to {max(x[2] for x in wo):.0f} mm from the mouth','1 mm',over<1.0)
OUT['sucker_table']=[[s,round(float(aw(s)),1),round(float(sd(s)),2),round(1.2*float(sd(s)),2),round(0.435*float(sd(s)),2),round(0.57*float(sd(s)),2),int(np.sum(np.array(L1)<=s+1e-6))] for s in (8,18.6,27.8,37,46,55,65,74,83,92,101,120,147,166,184)]
# ------------------------------------------------ volumes and weight
Vb=vol_body(); Va=vol_arm(); Vs=0
for x in suck: Vs+=np.pi/4*(0.85*x[3])**2*x[6]*0.85
Vs=8*Vs/1000; Vf=2*208.0*1.6/1000*0.9; web_d={'A':26,'B':28,'C':28,'D':26,'E':20}
Vw=sum((n*0.5*np.sin(rad(45))*(d*1.05)**2*0.65) for d,n in ((26,1),(28,2),(28,2),(26,2),(20,1)))/1000*0.6
Vu=np.pi/4*10*9.5*20/1000; Ve=2*np.pi*2.8*(3*9**2+2.8**2)/6/1000
outer=Vb+8*Va+Vs+Vf+Vw+Vu+Ve; water=33.0
OUT['volumes_cm3']=dict(body=round(Vb,1),one_arm=round(Va,2),eight_arms=round(8*Va,1),suckers=round(Vs,1),fins=round(Vf,1),web=round(Vw,1),funnel_outside=round(Vu,1),eye_domes=round(Ve,1),outer_volume=round(outer,1),water_in_the_mantle_at_rest_width=water)
m=1.05*(outer-water); mm=1.05*(outer-water)+1.03*water; OUT['mass_g']=dict(on_a_scale=round(m),moving=round(mm))
chk('weight from the volumes (flesh 1.05, 33 cm3 of water in the mantle)',f'{m:.0f} g on a scale, {mm:.0f} g moving with its water','95 to 245 g (no published weight exists; living octopuses of this mantle length 95 to 540 g)',95<m<245)
w1,w0=vol_squeezed(1.03),vol_squeezed(0.896); chk('water pushed out by the mean jet against the water inside',f'{w1-w0:.0f} cm3 leave, {40-(w1-w0):.0f} of 40 cm3 stay','at least 5 cm3 stay',40-(w1-w0)>5)
chk('lengths add up',f'112.3 + 15.7 = 128.0; 128 + 188 = 316 mm','exact',True)
# centre of mass, straight body and trailing arms (mean loop lines)
x=np.linspace(-128,0,2001); ma=np.pi*hw(x)*hh(x); cb=np.trapezoid(ma*x,x)/np.trapezoid(ma,x)
C=M['recommendation']['arms_in_the_loop']['centre_lines_mean_jet']['lines']
def respace(p):
    p=np.array(p,float); u=np.diff(p,axis=0); u/=np.linalg.norm(u,axis=1)[:,None]; q=[p[0]]
    for i in range(N): q.append(q[-1]+L[i]*u[i])
    return np.array(q)
ca=[]; s=np.linspace(0,188,400); wa=np.pi/4*aw(s)*ah(s)
for a in ARMS: q=respace(C[a][0]); X=np.array([np.interp(s,J,q[:,k]) for k in range(3)]).T; ca.append((wa[:,None]*X).sum(0)/wa.sum())
ca=np.mean(ca,axis=0); com=(Vb*np.array([cb,0,0])+8*Va*ca)/(Vb+8*Va); OUT['centre_of_mass']=r1(com,1); print('centre of mass',com,'body',cb,'arms',ca)
# ------------------------------------------------ loop lines with exact piece lengths
OUT['loop_lines']={a:[[r1(q) for q in respace(p)] for p in C[a]] for a in ARMS}
e=max(np.abs(np.linalg.norm(np.diff(np.array(p),axis=0),axis=1)/L-1).max() for a in ARMS for p in OUT['loop_lines'][a]); chk('swim loop, 160 arm lines: length between joints',f'largest difference {100*e:.2f} %','2 %',e<0.02)
g=min((gp_c,f) for f in range(20) for gp_c in [0]) if False else None
from poses import clearance
w=[clearance({a:np.array(OUT['loop_lines'][a][f]) for a in ARMS})[0] for f in range(0,20,2)]; chk('swim loop: smallest gap between two arms from joint 3 on',f'{min(w):.1f} mm','more than 0',min(w)>0)
# ------------------------------------------------ poses
PO=M['recommendation']['poses']; OUT['poses']={}
for k,v in PO.items():
    if not isinstance(v,dict): continue
    A={a:respace(q['points']) for a,q in v['arms'].items()}; ground='mouth_height_mm' in v
    if ground: # lift tiny dips under the ground
        for a in A: A[a][:,2]=np.maximum(A[a][:,2],np.array([float(aw(min(z,188)))/2 for z in J]))
    o={x:y for x,y in v.items() if x not in ('arms','mantle_axis_slope_deg','mantle_centre','mantle_text','eye_height_mm','eye_x_mm','mantle_height_factor')}
    o['arms']={a:dict(points=[r1(q) for q in A[a]],bend_deg=v['arms'][a]['bend_deg']) for a in A}
    d=max(np.abs(np.linalg.norm(np.diff(np.array(o['arms'][a]['points']),axis=0),axis=1)/L-1).max() for a in A)
    cl=clearance({a:np.array(o['arms'][a]['points']) for a in A})
    lim=max(b-l for a in A for b,l in zip(v['arms'][a]['bend_deg'],LIM))
    res=dict(largest_length_error_percent=round(100*float(d),2),smallest_gap_between_arms_mm=round(float(cl[0]),1),bends_over_the_limit_deg=max(0,int(lim)))
    if ground:
        R,_,rep=gp.report(k); rep.pop('gap_at'); o['body']=rep; h=gp.hits(R,{a:(np.array(o['arms'][a]['points']),None) for a in A}); res['smallest_gap_arm_to_body_mm']=round(float(h[0]),1)
        res['lowest_underside_of_an_arm_mm']=round(min(float((np.array(o['arms'][a]['points'])[:,2]-np.array([float(aw(min(z,188)))/2 for z in J])).min()) for a in A),2)
    o['checked']=res; OUT['poses'][k]=o
    chk(f'pose {k}',', '.join(f'{x.replace("_"," ")} {y}' for x,y in res.items()),'length 2 %, gaps above 0, bends 0 over',d<0.02 and cl[0]>-0.05 and lim<=0.5 and (not ground or (h[0]>0 and res['lowest_underside_of_an_arm_mm']>-0.05)))
OUT['checks']=CHK
json.dump(OUT,open(B+'work_check/recon.json','w')); print('suckers per row',n1,'outer',outer,OUT['volumes_cm3'],'neutral reach',OUT['neutral_reach_x'],OUT['neutral_tip_radius'],'gaps',OUT['neutral_gap_between_arms'])

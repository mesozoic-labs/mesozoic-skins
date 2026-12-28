"""Second reader's test of evidence.json ALONE: nothing else is read. Own small geometry, no code of the scripts that built the file.
Usage: selfcheck.py [--write]   (--write stores the results in check_summary.self_check)"""
import json,math,re,os,sys
import numpy as np
F='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
E=json.load(open(F+'evidence.json')); R=E['recommendation']; res={}; bad=[]
def test(name,ok,detail):
    res[name]={'ok':bool(ok),'result':detail}
    if not ok: bad.append(name)
    print(('ok   ' if ok else 'FAIL ')+name+' | '+str(detail)[:230])
J={k:np.array(v,float) for k,v in R['joints']['points'].items()}; d=lambda a,b: float(np.linalg.norm(J[a]-J[b]))
tab=lambda t,c=None:[dict(zip(c or t['columns'],r)) for r in t['rows']]; LC=R['limb_slices']['columns']
# 1 ---------------- distances between joints
worst=0; n=0
for r in tab(R['segment_lengths_between_joints']):
    a,b=[s.strip() for s in r[list(r)[0]].split(' - ')] if ':' not in r[list(r)[0]] else (lambda t,rest:[t.replace(' ','_')+'_'+x.strip() for x in rest.split(' - ')])(*r[list(r)[0]].split(': '))
    v=d(a+'_L',b+'_L'); L=list(r.values())[1]; worst=max(worst,abs(v/L-1)); n+=1
test('distances between joints equal the table of lengths (2 %)',worst<.02,f'{n} distances, largest difference {100*worst:.2f} %')
M={m['id']:m for m in E['measurements']}
mir=max(abs(J[k]-J[k[:-1]+'R']*[1,-1,1]).max() for k in J if k.endswith('_L')); test('left and right are mirror images',mir<1e-6,f'{sum(k.endswith("_L") for k in J)} pairs, largest difference {mir:.4f} m')
# 2 ---------------- backbone
S=tab(R['spine_centres']); P=np.array([[s['x'],s['z']] for s in S]); st=np.hypot(*np.diff(P,axis=0).T); names=[s['vertebra'] for s in S]
js=np.array([s['joint_spacing_mm'] or 0 for s in S])/1000; grp={g:sum(j for a,j in zip(names,js) if re.fullmatch(g+r'\d+',a)) for g in('C','B','S','Ca')}; L=R['spine_centres']['lengths_m']
test('sums of the vertebrae equal the stated lengths',all(abs(a-b)<.004 for a,b in zip(grp.values(),L.values())),{k:round(float(v),3) for k,v in grp.items()})
test('centres of neighbouring vertebrae: no gap, no overlap',st.min()>.02 and st.max()<.16 and len(S)==76,f'{len(S)} vertebrae, steps {st.min()*1000:.0f} to {st.max()*1000:.0f} mm; polyline {st.sum():.3f} m')
snout=J['snout_tip_bone']; tail=J['tail_tip']; skull=d('skull_on_neck','snout_tip_bone'); total=skull+sum(L.values())
test('total length along the backbone',7.5<total<8.1,f'skull {skull:.3f} + backbone {sum(L.values()):.3f} = {total:.2f} m; straight line snout to tail tip {np.linalg.norm(snout-tail):.2f} m')
sp=np.array([[r['pivot'][0],r['pivot'][2]] for r in R['small_rig']['rows'][1:] if r['joint'][0] in 'CBS' and r['body'] not in('head','skull')]); dd=[np.min([np.linalg.norm(p-(P[i]+t*(P[i+1]-P[i]))) for i in range(75) for t in np.linspace(0,1,21)]) for p in sp]
test('turning places of the small rig lie on the backbone',max(dd)<.02,f'{len(sp)} places, farthest {1000*max(dd):.0f} mm')
# 3 ---------------- standing pose
def lean(a,b): v=J[b]-J[a]; return math.degrees(math.atan2(v[0],-v[2]))
def inner(a,b,c): u,v=J[a]-J[b],J[c]-J[b]; return math.degrees(math.acos(u@v/np.linalg.norm(u)/np.linalg.norm(v)))
th,sh,me=lean('hip_L','knee_L'),lean('knee_L','ankle_L'),lean('ankle_L','toe_III_base_L'); kn,an=th-sh,me-sh
pose={r['what']:r for r in R['standing_pose']['rows']}
test('standing leg from the joints',all(lo<=v<=hi for v,(lo,hi) in((th,(15,32)),(-sh,(18,30)),(me,(8,20)))),f'thigh {th:.1f} forward, shank {-sh:.1f} back, metatarsus {me:.1f} forward, knee {inner("hip_L","knee_L","ankle_L"):.1f}, ankle {inner("knee_L","ankle_L","toe_III_base_L"):.1f}, elbow {inner("shoulder_L","elbow_L","wrist_L"):.1f} deg')
lim=[]
for r in R['joint_limits']['rows']:
    a,b=r['limit']; s=r.get('standing'); w=r.get('used_in_the_walk')
    for nme,v in(('standing',s),('walk',w)):
        if v is None: continue
        for q in(v if isinstance(v,list) else [v]):
            if isinstance(q,(int,float)): lim.append((min(q-a,b-q),r['joint'],r['motion'],nme,q,[a,b]))
lim.sort(key=lambda x:x[0]); test('standing and walking angles inside the limits',lim[0][0]>=0,f'{len(lim)} angles; closest to a limit: {lim[0][1]} {lim[0][2]} {lim[0][4]} in {lim[0][5]}')
# 4 ---------------- ground and feet
B=tab(R['body_stations']); X=np.array([b['x'] for b in B]); o=np.argsort(X); X=X[o]; T={k:np.array([b[k] for b in B],float)[o] for k in('top','bottom','half_width','widest_at_z')}
low=min(v[2] for v in J.values()); tips={k:float(J[k][2]) for k in J if 'toe' in k and 'tip' in k and k.endswith('_L')}
test('nothing below the ground',low>=0 and T['bottom'].min()>.5,f'lowest joint or bone tip {1000*low:.0f} mm; belly not under {T["bottom"].min():.2f} m; tail tip {tail[2]:.2f} m up')
test('claw tips of the three walking toes reach the ground, the first toe hangs',all(v<=.012 for k,v in tips.items() if '_I_' not in k) and .04<=tips['toe_I_claw_tip_bone_L']<=.12,{k:round(1000*v) for k,v in tips.items()})
pads=R['feet_on_the_ground']['pads']; pt=np.concatenate([np.array(p['points'],float) for p in pads['polygons']])/1000; box=(pt[:,0].min(),pt[:,0].max(),pt[:,1].min(),pt[:,1].max()); so=R['feet_on_the_ground']['sole']
test('pads equal the sole',max(abs(a-b) for a,b in zip(box,(so['rear_x'],so['front_x'],so['inner_y'],so['outer_y'])))<.004,f'x {box[0]:.3f} to {box[1]:.3f}, y {box[2]:.3f} to {box[3]:.3f} m')
near=[]
for p in tab(pads):
    j=J[p['toe joint'] + '_L'] if 'toe joint' in p else None
    k=list(p.values()); q=J[k[1]+'_L'] if k[1]+'_L' in J else None
    if q is not None: near.append(math.hypot(k[2]-q[0],k[3]-q[1]))
test('each pad lies under its joint',len(near)>=8 and max(near)<.05,f'{len(near)} pads, middle at most {1000*max(near):.0f} mm from the joint')
# 5 ---------------- volumes, weight, centre of mass (own integration with cuts)
from math import gamma
sf=lambda n:4*gamma(1+1/n)**2/gamma(1+2/n); N=R['body_stations']['section_shape']['exponent']
xs=np.linspace(X[0],X[-1],6000); I=lambda k:np.interp(xs,X,T[k]); up,lo,w,c=I('top'),I('bottom'),I('half_width'),I('widest_at_z')
A=sf(N)*w*(up-lo)/2; mom=2*gamma(2/N)*gamma(1/N)/(N*N)/gamma(3/N+1)*2/N if False else None
# first moment of a half super-ellipse: numerically
g=np.linspace(0,1,4001); half=(1-g**N)**(1/N); k1=np.trapezoid(g*half,g)/np.trapezoid(half,g)
zc=c+k1*((up-c)**2-(c-lo)**2)/(up-lo); W={}; rho={r[0]:r[5] for r in R['masses']['rows']}
cuts=(('tail',-9,-.29,1060),('hip',-.29,.28,1060),('chest',.28,9,740))
parts=[]
def add(name,V,cen,den): parts.append((name,V,V*den,np.array(cen,float)))
for nme,a,b,den in cuts:
    m=(xs>=a)&(xs<b); V=np.trapezoid(A[m],xs[m]); add(nme,V,(np.trapezoid(A[m]*xs[m],xs[m])/V,0,np.trapezoid(A[m]*zc[m],xs[m])/V),den)
nk=tab(R['neck']); U=np.array([[q['top x'],q['top z']] for q in nk]); D=np.array([[q['bottom x'],q['bottom z']] for q in nk]); hw=np.array([q['half_width'] for q in nk])
u0,v0=U[-1],D[-1]; b0=max(B,key=lambda b:b['x'])      # wedge between the last slice of the neck and the first cut of the body
U=np.vstack([U,[b0['x'],b0['top']]]); D=np.vstack([D,[b0['x'],b0['bottom']]]); hw=np.append(hw,b0['half_width'])
V=0; mm=np.zeros(2)
for i in range(len(U)-1):
    quad=np.array([U[i],U[i+1],D[i+1],D[i]]); x,z=quad.T; ar=.5*abs(np.dot(x,np.roll(z,-1))-np.dot(z,np.roll(x,-1))); v=ar*sf(N)/2*(hw[i]+hw[i+1])/2; V+=v; mm+=v*quad.mean(0)
add('neck',V,(mm[0]/V,0,mm[1]/V),930)
G=R['head']['skin_grid']; gx=np.array(G['x'],float); gz=np.array(G['z'],float); z0=lambda rows:np.array([[q or 0 for q in r] for r in rows],float); HW=np.maximum(z0(G['upper']),z0(G['lower'])); oo=np.argsort(gx); oz=np.argsort(gz); gx,gz,HW=gx[oo],gz[oz],HW[oo][:,oz]
fx=np.linspace(0,gx[-1],700); HI=np.array([np.interp(fx,gx,HW[:,j]) for j in range(len(gz))]).T; ha=2*np.trapezoid(HI,gz,axis=1); hz=2*np.trapezoid(HI*gz,gz,axis=1); hv=np.trapezoid(ha,fx)
hc=(np.trapezoid(ha*fx,fx)/hv,0,np.trapezoid(hz,fx)/hv); q=R['head']['frame']['to_the_body']
def world(p):
    a=math.radians(2.5); x,y,z=(np.asarray(p,float)-[15,0,196])/1000; return np.array([2.245+x*math.cos(a)+z*math.sin(a),y,2.114-x*math.sin(a)+z*math.cos(a)])
add('head',hv/1e9,world(hc),990)
def limb(k,cut=False):
    Lb=R['limb_slices'][k]; r=tab(Lb,LC); a,b=np.array(Lb['from_joint']),np.array(Lb['to_joint']); H=np.linalg.norm(b-a); t=np.linspace(0,1,120); g=lambda q:np.interp(t,[s['at'] for s in r],[s[q] for s in r]); fd=np.array(Lb['front_direction'])
    f,re_,inn,ou=g('front'),g('rear'),g('inner'),g('outer'); n2=2.1; vol=0; mo=np.zeros(3); inside=0
    e=np.linspace(-1,1,61); e=(e[1:]+e[:-1])/2; E1,E2=np.meshgrid(e,e); ok=np.abs(E1)**n2+np.abs(E2)**n2<=1
    for i in range(len(t)):
        p=a+t[i]*(b-a); s1=np.where(E1>=0,f[i],re_[i])*E1; s2=np.where(E2>=0,ou[i],inn[i])*E2; da=np.where(E1>=0,f[i],re_[i])*np.where(E2>=0,ou[i],inn[i])*(e[1]-e[0])**2*ok
        Q=p+s1[...,None]*fd+s2[...,None]*np.array([0,1,0]); wt=da*(H/len(t))*(0.5 if i in(0,len(t)-1) else 1)*len(t)/(len(t)-1); 
        if cut:
            xx=Q[...,0]; tt,bb,ww,cc=(np.interp(xx,X,T[k2]) for k2 in('top','bottom','half_width','widest_at_z')); hh=np.where(Q[...,2]>=cc,tt-cc,cc-bb); wt=np.where((np.abs(Q[...,1])/ww)**N+(np.abs(Q[...,2]-cc)/hh)**N<=1,0,wt)
        vol+=wt.sum(); mo+=(wt[...,None]*Q).sum((0,1))
    return vol,mo/vol
for k in('thigh','shank','metatarsus','upper_arm','forearm'):
    v,cen=limb(k,k in('thigh','upper_arm')); add(k+'s',2*v,cen*[1,0,1],1060)
vm=R['volume_and_mass']['parts_m3']; add('toes',2*vm['toes'],J['toe_III_joint_1_L']*[1,0,1],1060); add('hands',2*vm['hand'],J['finger_II_base_L']*[1,0,1],1060)
MT=sum(p[2] for p in parts); CM=sum(p[2]*p[3] for p in parts)/MT; VT=sum(p[1] for p in parts); cm=R['masses']['centre_of_mass']['place_m']
test('weight from the cuts, added up a second way',abs(MT/R['masses']['total_kg']-1)<.03 and 1000<=MT<=1700,f'{MT:.0f} kg against {R["masses"]["total_kg"]}; volume {VT:.3f} m3; '+', '.join(f'{p[0]} {p[2]:.0f}' for p in parts))
test('sum of the table of weights',abs(sum(r[1] for r in R['masses']['rows'])-42.4*0-R['masses']['total_kg']-2*21.2*0)<60,f'rows {sum(r[1] for r in R["masses"]["rows"]):.0f} kg (thighs whole: 2 x their part inside the trunk is taken from the trunk rows)')
test('centre of mass, second way',abs(CM[0]-cm[0])<.02 and abs(CM[2]-cm[2])<.03,f'({CM[0]:.3f}, {CM[2]:.3f}) against ({cm[0]}, {cm[2]}) m')
test('centre of mass over the feet',box[0]<CM[0]<box[1] and 0<cm[0]-J['toe_III_base_L'][0]<.15,f'{1000*(cm[0]-J["toe_III_base_L"][0]):.0f} mm ahead of the bases of toe III; sole from {box[0]:.3f} to {box[1]:.3f} m')
# 6 ---------------- bones inside the flesh
def trunk(p): 
    t,b,w_,c_=(np.interp(p[0],X,T[k]) for k in('top','bottom','half_width','widest_at_z')); h=t-c_ if p[2]>=c_ else c_-b; return (abs(p[1])/w_)**N+(abs(p[2]-c_)/h)**N if X[0]<=p[0]<=X[-1] and w_>0 and h>0 else 9
def neckq(p):
    best=9
    for i in range(len(U)-1):
        for t in np.linspace(0,1,41):
            a,b=U[i]+t*(U[i+1]-U[i]),D[i]+t*(D[i+1]-D[i]); v=a-b; Lq=np.hypot(*v); off=abs(v[0]*(p[2]-b[1])-v[1]*(p[0]-b[0]))/Lq
            if off<.006:
                r=((p[0]-b[0])*v[0]+(p[2]-b[1])*v[1])/Lq/Lq; best=min(best,(abs(p[1])/(hw[i]+t*(hw[i+1]-hw[i])))**N+(abs(r-.44)/(.56 if r>.44 else .44))**N)
    return best
def seg(p,k):
    Lb=R['limb_slices'][k]; r=tab(Lb,LC); a,b=np.array(Lb['from_joint']),np.array(Lb['to_joint']); H=np.linalg.norm(b-a); ax=(b-a)/H; t=(p-a)@ax/H
    if not -.05<=t<=1.05: return 9
    g=lambda q:np.interp(t,[s['at'] for s in r],[s[q] for s in r]); v=p-(a+t*(b-a)); f=v@np.array(Lb['front_direction']); y=v[1]; return (abs(f)/g('front' if f>=0 else 'rear'))**2.1+(abs(y)/g('outer' if y>=0 else 'inner'))**2.1
def ball(p,j,a,b):      # bend of a limb: ball with the mean radius of the end slices of both segments
    r=[np.mean([tab(R['limb_slices'][k],LC)[i][q] for q in('front','rear','inner','outer')]) for k,i in((a,-1),(b,0))]; return (np.linalg.norm(p-J[j])/np.mean(r))**2
def cover(p): p=np.array(p,float); p[1]=abs(p[1]); return min([trunk(p),neckq(p)]+[seg(p,k) for k in('thigh','shank','metatarsus','upper_arm','forearm')]+[ball(p,'knee_L','thigh','shank'),ball(p,'ankle_L','shank','metatarsus'),ball(p,'elbow_L','upper_arm','forearm')])
out=[]; foot=0
for q_ in R['bony_points']['points']:
    v=cover(q_['position'])
    if v>1: out.append((q_['name'],q_['position'],round(v,2)))
test('bony points inside the flesh',not out,f'{len(R["bony_points"]["points"])} points, outside: {out[:6]}')
rb=[max(cover(p) for p in l) for l in R['ribs']['lines'].values()]; test('ribs inside the flesh',max(rb)<1,f'14 ribs, highest value {max(rb):.2f} (1 = skin)')
pl=R['placed_outlines_side']['outlines']; mx=[]
for k,v in pl.items():
    for x,z in v['points']:
        i=X[0]<=x<=X[-1]; tt,bb=(np.interp(x,X,T['top']),np.interp(x,X,T['bottom'])) if i else (9,-9); mx.append(max(z-tt,bb-z))
test('outlines of hip bones and shoulder blade inside the side view',max(mx)<0,f'{len(pl)} outlines, closest to the skin {-1000*max(mx):.0f} mm')
sp_=[q for q in R['standing_pose']['rows'] if q['what'].startswith('support')][0]['value']; so_=R['feet_on_the_ground']['sole']
test('sole of the standing pose equals the pads',f"x = {so_['rear_x']:.2f}" in sp_ and f"{so_['front_x']:.2f} m" in sp_,sp_)
import math as _m
l_=R['spine_centres']['rows'][-1]; e_=l_[1]-_m.cos(_m.radians(l_[3]))*l_[4]/2000; tt_=R['joints']['points']['tail_tip'][0]
test('tip of the tail lies 10 to 40 mm behind the last bone',0.010<=e_-tt_<=0.040 and l_[0]=='Ca48',f'last bone ends at {e_:.3f} m, tip {tt_:.3f} m')
# 7 ---------------- head
jj=world([0,0,0]); sn=world([652,0,100]); test('head frame lands on the neck, jaw joint and snout',np.linalg.norm(jj-J['jaw'])<.003 and np.linalg.norm(world([15,0,196])-J['skull_on_neck'])<.001 and np.linalg.norm(sn-snout)<.002,f'jaw joint {jj.round(3)}, snout {sn.round(3)} against {snout}')
sw=M['neck_c1'] if 'neck_c1' in M else None; n1=nk[0]; hx=0; ih=np.interp; topz=max(z for z,wv in zip(gz,HW[np.argmin(abs(gx-0))]) if wv>0); lowz=min(z for z,wv in zip(gz,HW[np.argmin(abs(gx-0))]) if wv>0)
ht,hb=world([0,0,topz]),world([0,0,lowz]); test('neck meets the back of the head',abs(ht[2]-n1['top z'])<.05 and abs(hb[2]-n1['bottom z'])<.05,f'head at the jaw joint {hb[2]:.3f} to {ht[2]:.3f} m, first neck slice {n1["bottom z"]} to {n1["top z"]} m; half width of the head there {HW[np.argmin(abs(gx))].max():.0f}, of the neck {1000*n1["half_width"]:.0f} mm')
tc=R['teeth']['columns']; up_=[dict(zip(tc,r)) for r in R['teeth']['upper_left']]; lo_=[dict(zip(tc,r)) for r in R['teeth']['lower_left']]
def cone(t,n=25):
    f=np.linspace(0,1,n); b=np.array([t['x'],t['y'],t['z_bone_edge']]); e=np.array(t['tip_xyz'],float); k=[0,.25,.5,.75,.9,1]; return b+f[:,None]*(e-b),np.interp(f,k,[1,.95,.88,.68,.4,.02])*t['base_length']/2,np.interp(f,k,[1,.95,.82,.6,.35,.02])*t['base_width']/2
close=(9e9,'')
for a in up_:
    ca,la,wa=cone(a)
    for b in lo_:
        cb,lb,wb=cone(b); dz=np.abs(ca[:,None,2]-cb[None,:,2])<2.5; r=np.hypot(ca[:,None,0]-cb[None,:,0],ca[:,None,1]-cb[None,:,1]); th_=np.arctan2(ca[:,None,1]-cb[None,:,1],ca[:,None,0]-cb[None,:,0])
        rad=lambda l,w_:l*w_/np.sqrt((w_*np.cos(th_))**2+(l*np.sin(th_))**2+1e-12); gap=np.where(dz,r-rad(la[:,None],wa[:,None])-rad(lb[None],wb[None]),9e9); m=gap.min()
        if m<close[0]: close=(float(m),a['id']+'/'+b['id'])
test('upper and lower teeth do not touch, mouth shut',close[0]>0,f'closest pair {close[1]}: {close[0]:.1f} mm')
spc=[(up_[i]['x']-up_[i+1]['x'])-(up_[i]['base_length']+up_[i+1]['base_length'])/2 for i in range(5,len(up_)-1)]; test('neighbours in a row do not overlap',min(spc)>-1.5,f'smallest gap between bases in the maxilla {min(spc):.1f} mm')
fm={p['id']:p for p in R['face_map_left_side']['polygons']}; allx=np.concatenate([np.array(p['points'],float) for p in fm.values()]); test('face map inside the head',allx[:,0].max()<660 and allx[:,0].min()>-140 and allx[:,1].max()<350 and allx[:,1].min()>-110,f'{len(fm)} shapes, x {allx[:,0].min():.0f} to {allx[:,0].max():.0f}, z {allx[:,1].min():.0f} to {allx[:,1].max():.0f} mm')
# 8 ---------------- walk
h=R['walk']['hind_leg']; wt=tab(h); L3=(d('hip_L','knee_L'),d('knee_L','ankle_L'),d('ankle_L','toe_III_base_L')); r_=math.radians; ex=[];ez=[];gr=[]
for s in wt:
    yw,sw_=s['pelvis yaw (+ front to the left)'],s['body sway (+ left) m']; p=np.array([-.12*math.sin(r_(yw)),.12*math.cos(r_(yw))+sw_,s['hip joint height m']])
    for ang,l,y in((s['thigh from vertical'],L3[0],s['knee beside the middle line m']),(s['shank from vertical'],L3[1],s['ankle beside the middle line m']),(s['metatarsus from vertical'],L3[2],s['toe base beside the middle line m'])):
        k=math.sqrt(max(l*l-(y-p[1])**2,0)); p=np.array([p[0]+k*math.sin(r_(ang)),y,p[2]-k*math.cos(r_(ang))])
    ex.append(p[0]-s['toe base ahead of the hips m']); ez.append(p[2]-s['toe base height m'])
    if s['percent of stride']<=65: gr.append((s['percent of stride']/100,s['toe base ahead of the hips m'],s['toe base beside the middle line m']))
test('leg angles of the walk put the foot where its path is',max(map(abs,ex))<.006 and max(map(abs,ez))<.006,f'{len(wt)} moments; largest difference {1000*max(map(abs,ex)):.1f} mm forward, {1000*max(map(abs,ez)):.1f} mm up')
ws={x['what']:x for x in R['walk']['summary']}; stride=[v['value'] for k,v in ws.items() if k.startswith('stride') and str(v.get('unit','')).startswith('m')][0]
def toe(s):      # joint in front of the claw of toe III, from the angles of the table: the point of the foot that stays on the ground longest
    b=np.array([s['toe base ahead of the hips m'],s['toe base height m']]); z=0
    for k,(u,v) in(('toe III part 1 tips down',('toe_III_base_L','toe_III_joint_1_L')),('toe III part 2 tips down',('toe_III_joint_1_L','toe_III_joint_2_L'))):
        w_=(J[v]-J[u])[[0,2]]; w_=np.array([math.hypot(J[v][0]-J[u][0],J[v][1]-J[u][1]),w_[1]]); a=r_(s[k]); b=b+[w_[0]*math.cos(a)+w_[1]*math.sin(a),-w_[0]*math.sin(a)+w_[1]*math.cos(a)]
    return b
g_=[(s['percent of stride']/100,*toe(s),s['toe base beside the middle line m']) for s in wt if s['percent of stride']<=65]; g_=np.array(g_); off=g_[:,1]+stride*g_[:,0]; off-=off.mean()
test('foot stands still on the ground in the walk',np.abs(off).max()<.030 and np.ptp(g_[:,3])<.004,f'front of toe III against a body that moves {stride} m per stride at even speed: {1000*off.min():.0f} to {1000*off.max():.0f} mm (the body itself runs 18 mm ahead and behind), sideways {1000*np.ptp(g_[:,3]):.0f} mm, height {1000*g_[:,2].min():.0f} to {1000*g_[:,2].max():.0f} mm')
sw_low=[s['lowest point of the foot m'] for s in wt if s['percent of stride']>70 and s['percent of stride']<100]; ga=[s['lowest point of the foot m'] for s in wt]; test('foot clears the ground in the swing',min(ga)>=-.002 and max(sw_low)>.03,f'lowest point {1000*min(ga):.0f} to {1000*max(ga):.0f} mm')
q100=R['walk']['hind_leg_every_percent']; qq=tab(q100); jump=max(abs(qq[i][c]-qq[i-1][c]) for i in range(len(qq)) for c in('knee','ankle','hip_flex')); test('walk of 100 moments closes and runs smoothly',jump<12,f'largest change from one percent to the next {jump:.1f} deg')
near_=min(abs(s['toe base beside the middle line m']) for s in wt); test('feet pass each other',near_>=.06,f'middle of toe III never nearer than {near_:.3f} m to the middle line')
# 9 ---------------- poses, training tables
pz=[]
for p in R['named_poses']['rows']:
    c_=p['places_m']['centre_of_mass']; f_=p['feet']; fx_=[v['base_of_toe_III_m'][0] for v in f_.values()]; pz.append((p['name'],c_[0]-min(fx_),c_[0]-max(fx_)))
test('centre of mass of each pose over the feet',all(a>-.11 and b<.35 for n_,a,b in pz if 'rest' not in n_),{n_:[round(a,3),round(b,3)] for n_,a,b in pz})
# rebuild the poses with the small rig from the tables: pelvis, back, neck joints and skull, legs
rg={r['body']:r for r in R['small_rig']['rows']}; chain_=['back_1','back_2','back_3','neck','neck_2','neck_3','neck_4','neck_5','head']; piv={k:np.array(rg[k]['pivot'],float) for k in chain_}; hip0=np.array([0,0,J['hip_L'][2]])
ry=lambda a:np.array([[math.cos(r_(a)),0,-math.sin(r_(a))],[0,1,0],[math.sin(r_(a)),0,math.cos(r_(a))]]); rz=lambda a:np.array([[math.cos(r_(a)),-math.sin(r_(a)),0],[math.sin(r_(a)),math.cos(r_(a)),0],[0,0,1]])
dif=[]; leg_=[]
for p in R['named_poses']['rows']:
    bd,jn=p['body'],p['joints']; up=float(bd['pelvis_front_up_deg']); yw=0.; at_=np.array([0,0,bd['hip_height_m']]); last=hip0; O_=rz(yw)@ry(up); tu=jn['turns_against_standing_up_plus']; tl=jn['turned_left_by_rig_joint']; tl=tl if isinstance(tl,dict) else {}
    for k in chain_:
        at_=at_+O_@(piv[k]-last); last=piv[k]
        if k.startswith('back'): up+=bd['back_front_end_up_deg']/3; yw+=bd['back_turned_left_deg']/3
        else: n_={'neck':'neck_1','head':'skull'}.get(k,k); up+=tu.get(n_,0) or 0; yw+=tl.get(n_,0) or 0
        O_=rz(yw)@ry(up)
    sn_=at_+O_@(snout-last); dif.append((round(float(np.linalg.norm(sn_-np.array(p['places_m']['snout_tip']))),3),p['name'],[round(float(v),2) for v in sn_]))
    for s_ in('left','right'):
        g_=jn[s_+'_leg']; b_=p['feet'][s_]['base_of_toe_III_m']; dy=(abs(b_[1])-.12); z_=bd['hip_height_m']-L3[0]*math.cos(r_(g_['thigh']))-L3[1]*math.cos(r_(g_['shank']))-L3[2]*math.cos(r_(g_['metatarsus'])); x_=L3[0]*math.sin(r_(g_['thigh']))+L3[1]*math.sin(r_(g_['shank']))+L3[2]*math.sin(r_(g_['metatarsus'])); leg_.append((abs(z_-.075),abs(x_-b_[0]),p['name'],s_))
test('poses can be rebuilt with the small rig: tip of the snout',max(dif)[0]<.09,f'largest difference {max(dif)[0]} m ({max(dif)[1]}: {max(dif)[2]}); others '+', '.join(str(q[0]) for q in dif))
st_=[q for q in leg_ if 'rest' not in q[2]]; test('legs of the poses reach their footprints',max(q[0] for q in st_)<.03 and max(q[1] for q in st_)<.03,f'height of the toe base within {1000*max(q[0] for q in st_):.0f} mm, forward place within {1000*max(q[1] for q in st_):.0f} mm in the five standing poses')
TM=R['training_model_tables']; tb=TM['bodies']; ms=TM['total']; test('training tables carry the same weight',abs(ms['mass']-R['masses']['total_kg'])<1.5,str(ms)[:150])
# 10 --------------- colours, skin, sources, figures, marks
col=R['colours_table']['table']; ok=all(all(0<=v<=1 for v in c_['srgb']) and all(abs(int(c_['hex'][1+2*i:3+2*i],16)/255-c_['srgb'][i])<.006 for i in range(3)) for c_ in col); test('colours: numbers 0 to 1, hex equals sRGB',ok,f'{len(col)} colours')
cn={c_['name'] for c_ in col}; miss=[(s['number'],w_) for s in R['skin_map'] for w_ in s.get('colour_srgb',{}) if w_ not in cn]; test('skin map: every colour name exists',not miss and len(R['skin_map'])==51,f'{len(R["skin_map"])} regions; missing {miss[:5]}')
fr=[s['number'] for s in R['skin_map'] if s.get('basement_typical_mm') and s.get('basement_range_mm') and not s['basement_range_mm'][0]<=s['basement_typical_mm']<=s['basement_range_mm'][1]]; test('skin map: typical size inside its range',not fr,f'outside: {fr}')
ids={s['id'] for s in E['sources']}; mis=[(m['id'],t) for m in E['measurements'] for t in re.split(r'[,+;]\s*|\s+\+\s+',str(m['source'])) if t.strip() and t.split()[0].strip('().:') not in ids]; test('every source key of the measurements is in the list of sources',not mis,f'{len(ids)} sources; unknown {mis[:6]}')
nof=[f['path'] for f in E['figures'] if not os.path.exists(f['path'])]; test('every figure file exists',not nof,f'{len(E["figures"])} figures; missing {[os.path.basename(x) for x in nof]}')
words={'confirmed','corrected','not checkable','rejected'}; un=[(k,m.get('id') or m.get('topic') or m.get('what')) for k in('measurements','statements','conflicts','rejected','sources','figures') for m in E[k] if m.get('check') not in words]+[('outlines',k) for k,v in E['outlines'].items() if v.get('check') not in words]; test('every entry carries the mark of the check',not un,f'{sum(len(E[k]) for k in("measurements","statements","conflicts","rejected","sources","figures","outlines"))} entries; without mark {un[:5]}')
lab=[m['id'] for m in E['measurements'] if str(m['status']).split()[0].strip(':;,') not in('measured','estimated','chosen')]; test('every number has one of the three labels',not lab,lab[:6])
def nolabel(o,path,L):
    if isinstance(o,dict):
        if ('value' in o or 'limit' in o or 'size' in o) and 'status' not in o: L.append(path)
        for k,v in o.items(): nolabel(v,path+'/'+k,L)
    elif isinstance(o,list):
        for i,v in enumerate(o): nolabel(v,path+f'/{i}',L)
    return L
nl=[p for p in nolabel(R,'',[]) if 'project_comparison' not in p]; print('blocks with a value but no label of their own:',nl[:12],len(nl))
print(len(res),'tests,',len(bad),'failed',bad)
if '--write' in sys.argv:
    E['check_summary']['self_check']={'what':'reads evidence.json alone and tests whether its tables fit each other','script':'scripts/check/pack/selfcheck.py','tests':len(res),'failed':len(bad),'results':res}
    s=json.dumps(E,ensure_ascii=False,indent=1); s=re.sub(r'\[\s+((?:-?[\d.e+-]+|null|"[^"\n]{0,60}")(?:,\s+(?:-?[\d.e+-]+|null|"[^"\n]{0,60}"))*)\s+\]',lambda m:'['+re.sub(r',\s+',', ',m.group(1))+']',s); assert json.loads(s)==E; open(F+'evidence.json','w').write(s+'\n')

"""Ready tables for the training model of the main project, computed from evidence.json ALONE. Model x = x of the pack - 0.62."""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack']
from geo import *
MX=-.62
def fit(t,w):
    """exponent n so that w = (1 - t^n)^(1/n), least squares"""
    N=np.linspace(1.0,6.0,501); e=[np.sum(((1-t**n)**(1/n)-w)**2) for n in N]; n=float(N[int(np.argmin(e))]); return n,(1-t**n)**(1/n)
def shape(q,u):
    """a section as two halves of superellipses that meet at the widest place: exponents below and above, greatest error in mm"""
    h=q['top']-q['bottom']; z=q['bottom']+UF*h; w=Animal.widths(u,q)/q['half_width']; zw=q['widest_at_z']; lo=z<=zw; tl=(zw-z[lo])/(zw-q['bottom']); tu=(z[~lo]-zw)/(q['top']-zw)
    a,fa=fit(tl,w[lo]); b,fb=fit(tu,w[~lo]); err=1000*q['half_width']*max(np.abs(fa-w[lo]).max(),np.abs(fb-w[~lo]).max()); A=2*q['half_width']*float(np.trapezoid(np.r_[fa,fb],z)); return round(a,2),round(b,2),round(float(err)),round(A,4)
def body(E):
    """x (model), half width, bottom, top, height of the widest place, exponent below, exponent above, area"""
    b=E['recommendation']['body_stations']; u=np.array(b['relative_heights'],float); out=[]
    for q in b['rows']: n1,n2,err,A=shape(q,u); out.append(dict(x=round(q['x']+MX,3),half_width=q['half_width'],bottom=q['bottom'],top=q['top'],widest_at_z=q['widest_at_z'],n_below=n1,n_above=n2,area_m2=q['area_m2'],error_mm=err,area_of_the_form=A,zone=q['zone']))
    return out
def cut(poly,x):
    """lowest and highest z of a closed polygon at x"""
    Z=[]
    for p,q in zip(poly,np.roll(poly,-1,0)):
        if (p[0]-x)*(q[0]-x)<=0 and p[0]!=q[0]: Z.append(p[1]+(x-p[0])*(q[1]-p[1])/(q[0]-p[0]))
    return (min(Z),max(Z)) if len(Z)>1 else None
def head(E):
    """upper part of the head and lower jaw as two tables, in the axes of the model; bone outlines of the scan plus skin"""
    R=E['recommendation']; O=E['outlines']; c,s=np.cos(rad(20)),np.sin(rad(20)); toW=lambda p: np.c_[2483+p[:,0]*c+p[:,1]*s,1239-p[:,0]*s+p[:,1]*c]/1000
    jaw=toW(np.array(O['SK_jaw_side_closed']['points'],float)); sk=toW(np.array(O['SK_skull_side']['points'],float)); jt=np.array(O['SK_jaw_top_closed']['points'],float); st=R['head']['stations']['rows']; H=[]; D=[]
    top=lambda x: float(np.interp(x,[q['x'] for q in st],[q['top'] for q in st])); hw=lambda x: float(np.interp(x,[q['x'] for q in st],[q['half_width'] for q in st])); bot=lambda x: float(np.interp(x,[q['x'] for q in st],[q['bottom'] for q in st]))
    for x in (2.47,2.50,2.53,2.56,2.60,2.64,2.68,2.72,2.75,2.78,2.80,2.812):
        a=cut(sk,x); b=(a[0]-.004) if a else None
        if b is None: b=(top(x)+bot(x))/2-.004
        H.append((round(x+MX,3),round(hw(x),3),round(max(b,bot(x)),3),round(top(x),3)))
    x0,x1=jaw[:,0].min(),jaw[:,0].max()
    for x in np.r_[x0+.002,2.49,2.52,2.56,2.60,2.64,2.68,2.72,2.75,2.775,x1-.002]:
        a=cut(jaw,x)
        if not a: continue
        zmid=(a[0]+a[1])/2; hx=(x-2.483)*1000*c-(zmid-1.239)*1000*s; y=cut(jt,np.clip(hx,jt[:,0].min()+1,jt[:,0].max()-1)); w=max(abs(y[0]),abs(y[1]))/1000 if y else .01
        D.append((round(float(x)+MX,3),round(float(w)+.004,3),round(float(a[0])-.006,3),round(float(a[1]),3)))
    return H,D
def limbs(E):
    """rings of the left limbs with the foot straight ahead: z, place on the joint line, offsets of the middle, half length, half width"""
    R=E['recommendation']; J={k:np.array(v) for k,v in R['joints'].items()}; L=R['limb_slices']; out={}
    for kind,rows,ch in(('hind',L['hind_left'],('hip_L','knee_L','ankle_L')),('fore',L['fore_left'],('shoulder_L','elbow_L','wrist_L'))):
        P=[J[c] for c in ch]; o=[]
        for q in sorted(rows,key=lambda q:-q['z']):
            z=q['z']; seg='upper' if z>P[1][2] else 'lower' if z>P[2][2] else 'foot'; a,b=(P[0],P[1]) if seg=='upper' else (P[1],P[2])
            if seg=='foot': t=1-z/P[2][2]; line=P[2]
            else: t=(a[2]-z)/(a[2]-b[2]); line=a+(b-a)*t
            xm,ym=(q['x_rear']+q['x_front'])/2,(q['y_inner']+q['y_outer'])/2; rx,ry=(q['x_front']-q['x_rear'])/2,(q['y_outer']-q['y_inner'])/2
            if kind=='fore' and z<.12: ry_,rx_=(.145,.0975) if z<=.06 else ((ry+.145)/2,(rx+.0975)/2); xm=1.19+.045 if z<=.06 else xm; ym=.27 if z<=.06 else ym; rx,ry=rx_,ry_
            o.append(dict(z=z,segment=seg,t=round(float(t),2),x_off_the_joint_line=round(float(xm-line[0]),3),y_off_the_joint_line=round(float(ym-line[1]),3),half_length=round(rx,3),half_width=round(ry,3)))
        out[kind]=o
    return out
def carried(A):
    """mass (2,000 kg/m3) and centre of the free part of every plate and spike with horn, with the x of the vertebra that carries it"""
    out=[]
    for n in A.plates:
        q=A.plate(n,True); O=q['O']; g=10.; G=np.stack(np.meshgrid(np.arange(O[:,0].min(),O[:,0].max(),g),np.arange(O[:,1].min(),O[:,1].max(),g)),-1).reshape(-1,2); G=G[points_in_poly(G,O)]; P=A.lay(q,G); k=A.sd(P)>0; v=2*q['th'](G[:,1])/1000*(g/1000)**2; out.append(('plate %d'%n,2000*float(v[k].sum()),(v[k][:,None]*P[k]).sum(0)/v[k].sum(),A.C[q['v']][0]))
    for nm,s_ in A.spikes.items():
        q=A.spike(nm); ra=np.mean(np.array(s_['width_side_to_side_mm'])/np.array(s_['width_front_to_back_mm']['mm'])); ax,r=A.spike_axis(q); w=np.pi*r*r*ra*np.gradient(q['y'])/1000; k=q['y']>q['skin']; out.append(('spike '+nm,2000*float(w[k].sum()),(w[k][:,None]*ax[k]).sum(0)/w[k].sum(),A.C[q['v']][0]))
    return out
CUTS=[('tail_4',-9,-2.279,1000,'tail'),('tail_3',-2.279,-1.849,1000,'tail'),('tail_2',-1.849,-1.139,1000,'tail'),('tail_1',-1.139,-.490,1000,'tail'),('torso',-.490,1.455,850,'trunk with hips and shoulders'),('neck',1.455,2.483,800,'neck'),('skull',2.483,9,1000,'head')]
OLDCUTS=[('tail',-9,-.575,1000),('torso',-.575,1.678,850),('neck and head',1.678,9,800)]
def masses(E,h=.01):
    """bodies of the training model when it is cut at the new joints: volumes of the pack times its densities, plates and spikes on the body that carries them.
    The limbs go up to their uppermost section inside the trunk (muscle that swings with the bone); that part is taken off the trunk."""
    A=Animal(E); X,Y,Z,b,limb,h=A.voxels(h); c=2*h**3; inner=limb['hind']|limb['fore']; pl=carried(A); rows=[]
    def cen(g): v=g.sum(); return float((X[:,None,None]*g).sum()/v),float((Z[None,None,:]*g).sum()/v)
    for n,lo,hi,d,pub in CUTS:
        k=((X>=lo)&(X<hi))[:,None,None]; g=b&k&~inner; v=float(c*g.sum()); x,z=cen(g); own=[q for q in pl if lo<=q[3]<hi]; mp=sum(q[1] for q in own); m=v*d; cx=(m*x+sum(q[1]*q[2][0] for q in own))/(m+mp); cz=(m*z+sum(q[1]*q[2][2] for q in own))/(m+mp); rows.append([n,v,d,m,mp,m+mp,cx,0.,cz,pub])
    J=E['recommendation']['joints']
    for kind,names,js in(('hind',('thigh','shank','foot'),('knee_L','ankle_L')),('fore',('upper arm','forearm','hand'),('elbow_L','wrist_L'))):
        z1,z2=J[js[0]][2],J[js[1]][2]
        for n,(lo,hi) in zip(names,((z1,9),(z2,z1),(0,z2))): k=((Z>=lo)&(Z<hi))[None,None,:]; g=limb[kind]&k; v=float(c/2*g.sum()); x,z=cen(g); y=float((Y[None,:,None]*g).sum()/g.sum()); out_=float(c/2*(g&~b).sum()); rows.append(['each '+n,v,1000,v*1000,0.,v*1000,x,y,z,'each '+n,out_])
    two=lambda r: 2 if r[0].startswith('each') else 1
    tot=sum(r[5]*two(r) for r in rows); f=1560/tot; P={q[0]:q[1] for q in E['recommendation']['masses']['rows']}; tp=E['recommendation']['masses']['total_kg']
    o=[dict(body=r[0],volume_m3=round(r[1],4),density=r[2],plates_and_spikes_kg=round(r[4],1),mass_kg=round(r[5],1),mass_at_1560_kg=round(r[5]*f,1),centre_model_x=round(r[6]+MX,3),centre_y=round(r[7],3),centre_z=round(r[8],3),published_at_1560_kg=round(P[r[9]]*1560/tp,1) if r[0]!='torso' and not r[0].startswith('tail') else None) for r in rows]
    cx=sum(r[5]*two(r)*r[6] for r in rows)/tot; cz=sum(r[5]*two(r)*r[8] for r in rows)/tot
    vis={r[0]:round(r[10]*1000*f,1) for r in rows if len(r)>10}; old={}
    for n,lo,hi,d in OLDCUTS:
        k=((X>=lo)&(X<hi))[:,None,None]; g=b&k; m=float(c*g.sum())*d
        if n=='neck and head': hd=(b&((X>=2.483)[:,None,None])); m=float(c*(g&~hd).sum())*800+float(c*hd.sum())*1000
        old[n]=round((m+sum(q[1] for q in pl if lo<=q[3]<hi))*f,1)
    return dict(rows=o,total_kg=round(tot,1),factor_to_1560=round(f,4),centre_ahead_of_the_hip_joints=round(cx,3),centre_below_the_hip_joints=round(J['hip_L'][2]-cz,3),limb_parts_outside_the_trunk_at_1560_kg=vis,with_the_joints_of_the_present_model_at_1560_kg=old)
PIV=dict(neck=(1.455,1.168,'C13/D1'),tail_1=(-.490,1.582,'Cd5/Cd6'),tail_2=(-1.139,1.615,'Cd14/Cd15'),tail_3=(-1.849,1.590,'Cd24/Cd25'),tail_4=(-2.279,1.572,'Cd32/Cd33'))
def block(E):
    R=E['recommendation']; J=R['joints']; A=Animal(E); H,D=head(E); col=['x','half_width','bottom','top']; f=lambda v:[round(float(a),3) for a in v]; b=body(E); zone=lambda q: 'NECK' if q['x']>.82 else 'TAIL' if q['x']<-1.05 else 'TRUNK'
    for k,v in PIV.items(): mid=min(A.joints(),key=lambda j:abs(j[2][0]-v[0])); assert abs(mid[2][0]-v[0])<.004 and abs(mid[2][2]-v[1])<.004,(k,v,mid)
    pl=[]
    for p in R['plates']['rows']:
        n=p['number']; x=A.C[p['vertebra']][0]; own=next(c[0] for c in CUTS if c[1]<=x<c[2]); pl.append(dict(number=n,body=own,side=p['side'],vertebra=p['vertebra'],base=f([p['base'][0]+MX,p['base'][1],p['base'][2]]),forward_unit=p['forward_unit'],up_unit=p['up_unit'],middle_at_the_skin=f([p['skin_middle'][0]+MX,p['skin_middle'][1],p['skin_middle'][2]]),width_mm=p['bone_length_mm'],height_mm=p['bone_height_mm'],depth_in_the_skin_mm=p['depth_in_the_skin_mm'],lean_outward_deg=p['lean_outward_deg'],thickness_mm_base_middle_top=p['bone_thickness_mm_base_middle_top'],height_with_horn_mm=p['living_height_above_base_mm'],outline=p['bone_outline']))
    sp=[dict(name=q['name'],body='tail_4',base=f([q['base'][0]+MX,q['base'][1],q['base'][2]]),tip_bone=f([q['tip_bone'][0]+MX,q['tip_bone'][1],q['tip_bone'][2]]),tip_with_horn=f([q['tip_with_horn'][0]+MX,q['tip_with_horn'][1],q['tip_with_horn'][2]]),bone_length_mm=q['bone_length_mm'],rise_deg=q['rise_deg'],outward_deg=q['outward_from_the_tail_deg']) for q in R['spikes']['rows']]
    g=lambda k: J[k+'_L']; m=masses(E); Lm=limbs(E); ring=lambda k:[[q['z'],q['segment'],q['t'],q['x_off_the_joint_line'],q['y_off_the_joint_line'],q['half_length'],q['half_width']] for q in Lm[k]]
    def flat(p,q,r,up,lo):
        """inside angle when the leg of the model is bent in its upright plane: true lengths, true x and z of the two ends"""
        d=np.hypot(p[0]-r[0],p[2]-r[2]); return round(float(np.degrees(np.arccos((up*up+lo*lo-d*d)/(2*up*lo)))),1)
    return dict(what='ready numbers for the training model, in its own axes (x = x of this file - 0.62; hip joints at x -0.62, floating root at height 1.20) and in the form of its source tables',
      body={'columns':col+['widest_at_z','exponent_below','exponent_above','area_m2','error_mm','table'],'rows':[[q['x'],q['half_width'],q['bottom'],q['top'],q['widest_at_z'],q['n_below'],q['n_above'],q['area_m2'],q['error_mm'],zone(q)] for q in b],'how':'the first four columns are the form of TRUNK, NECK and TAIL. The surface builder of the model makes ellipses about the middle height; that loses the roof of the back and the shelf of the hip blades. Better: two halves of superellipses that meet at widest_at_z, half width w(t) = half_width * (1 - t^n)^(1/n), t = distance from widest_at_z divided by the distance to bottom or top, n = exponent_below or exponent_above. error_mm = greatest difference of the half width from the true section; where it is above 30 mm (hips, shoulders) take half_widths of recommendation.body_stations'},
      skull={'columns':col,'rows':[f(q) for q in H],'how':'upper part of the head without lower jaw, skin of the pack, lower edge = upper jaw; exponent 3.2 fits the sections better than an ellipse'},dentary={'columns':col,'rows':[f(q) for q in D],'how':'lower jaw, mouth closed: outlines of the scan plus 4 mm at the sides and 6 mm below'},
      legs={'fore':{'joint':f([g('shoulder')[0]+MX,g('shoulder')[1],g('shoulder')[2]]),'lengths':[.355,.3845],'wrist_height':.175,'wrist_x_minus_shoulder_x':round(g('wrist')[0]-g('shoulder')[0],3),'elbow_inside_deg_in_the_flat_leg':flat(g('shoulder'),0,g('wrist'),.355,.3845)},'hind':{'joint':f([g('hip')[0]+MX,g('hip')[1],g('hip')[2]]),'lengths':[.767,.520],'ankle_height':.205,'ankle_x_minus_hip_x':round(g('ankle')[0]-g('hip')[0],3),'knee_inside_deg_in_the_flat_leg':flat(g('hip'),0,g('ankle'),.767,.520)},'note':'form of morphology() in limbs.py; the last length is new: at rest the foot does not stand straight below the joint. True angles in space: knee 164.8, elbow 135.1 degrees; the model bends its legs in one upright plane, which gives the angles above'},
      leg_rings={'columns':['z','segment','share of the segment','x off the joint line','y off the joint line','half length','half width'],'how':'left leg, foot straight ahead; middle of the ring = point of the line hip-knee-ankle (shoulder-elbow-wrist) at height z plus the two offsets; superellipse of exponent 2.4','hind':ring('hind'),'fore':ring('fore')},
      joints_of_neck_and_tail={k:dict(pivot=f([v[0]+MX,0,v[1]]),between=v[2]) for k,v in PIV.items()},tips={'tail tip':[-3.505,0,1.529],'beak tip with horn':[2.195,0,1.085]},plates=pl,spikes=sp,masses=m)
if __name__=='__main__':
    E=evidence(sys.argv[1] if len(sys.argv)>1 else B+'evidence.json'); T=block(E); json.dumps(T)
    for q in T['masses']['rows']: print(list(q.values()))
    print({k:v for k,v in T['masses'].items() if k!='rows'}); print(T['skull']['rows']); print(T['dentary']['rows']); print({k:(v if k=='note' else v) for k,v in T['legs'].items() if k!='note'}); print(T['joints_of_neck_and_tail'],T['tips']); print(T['plates'][12]); print([(q['number'],q['body']) for q in T['plates']]); print(T['spikes'][0])

# recommended standing reconstruction of USNM 4734 in metres: joints, stations, limb sections, volume. Imported by sk_parts/p60_recommend.py
import numpy as np, json
from math import sin,cos,radians as rad,hypot,pi,sqrt
EV='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
A=lambda *v:np.array(v,float)
# ---------- leg: joint distances (m) and angles against the vertical (movement.json, thigh forward +, shank back -, metatarsus forward +)
L=dict(hip_knee=.670,knee_ankle=.738,ankle_toe3=.365,toe_base_height=.075)
ANG=dict(thigh=25,shank=-25,metatarsus=13)
Y=dict(hip=.120,knee=.192,ankle=.190,foot=.190)
def down(l,dy): return sqrt(l*l-dy*dy)
hk,ka,at=down(L['hip_knee'],Y['knee']-Y['hip']),down(L['knee_ankle'],Y['knee']-Y['ankle']),down(L['ankle_toe3'],Y['ankle']-Y['foot'])
s_,c_=lambda a:sin(rad(a)),lambda a:cos(rad(a))
H=L['toe_base_height']+at*c_(ANG['metatarsus'])+ka*c_(ANG['shank'])+hk*c_(ANG['thigh'])
hip=A(0,Y['hip'],H); knee=hip+A(hk*s_(ANG['thigh']),Y['knee']-Y['hip'],-hk*c_(ANG['thigh'])); ankle=knee+A(ka*s_(ANG['shank']),Y['ankle']-Y['knee'],-ka*c_(ANG['shank'])); mtp3=ankle+A(at*s_(ANG['metatarsus']),Y['foot']-Y['ankle'],-at*c_(ANG['metatarsus']))
mt_axis=(ankle-mtp3)/np.linalg.norm(ankle-mtp3)   # from the toe base up to the ankle
mt_rear=A(-mt_axis[2],0,mt_axis[0]); mt_rear=mt_rear if mt_rear[0]<0 else -mt_rear
# toes: spacing between joint centres (m), height of the joint centres, direction in the ground plane (+ = outward)
TOE=dict(II=dict(base=mtp3+A(0,-.072,0)+mt_axis*.020,len=[.126,.078,.110],z=[.047,.038,.006],yaw=-15),
         III=dict(base=mtp3.copy(),len=[.118,.091,.065,.107],z=[.049,.041,.035,.006],yaw=0),
         IV=dict(base=mtp3+A(0,.070,0)+mt_axis*.025,len=[.082,.057,.043,.035,.082],z=[.056,.044,.038,.034,.006],yaw=21))
toes={}
for n,t in TOE.items():
    p=t['base'].copy(); P=[p.copy()]; yw=t['yaw']
    for i,(l,z) in enumerate(zip(t['len'],t['z'])):
        dz=z-p[2]; h=sqrt(max(l*l-dz*dz,1e-6)); k=yw+(3*i if n=='III' else 0); p=A(p[0]+h*c_(k),p[1]+h*s_(k),z); P.append(p.copy())
    toes[n]=P
b1=toes['II'][0]+mt_axis*.072+mt_rear*.025+A(0,-.040,0)
d1=A(-.45,-.38,-.81); d1/=np.linalg.norm(d1); e1=b1+d1*.068; d2=A(-.30,-.30,-.90); d2/=np.linalg.norm(d2); toes['I']=[b1,e1,e1+d2*.062]
# ---------- spine: joint spacing of each vertebra in mm, slope in degrees (front end up)
NECK=[('C9',115,20),('C8',107,17),('C7',107,35),('C6',103,46),('C5',101,30),('C4',94,24),('C3',97,10),('C2',79,7),('C1',33,2)]
BACK=[('B14',111,0),('B13',104,-1),('B12',98,-3),('B11',99,-5),('B10',90,-5),('B9',88,-5),('B8',86,-4),('B7',86,-4),('B6',79,-3),('B5',77,-2),('B4',79,0),('B3',80,4),('B2',83,9),('B1',95,15)]
SAC=[('S1',116),('S2',104),('S3',104),('S4',108),('S5',104)]
TAIL_L=[115,117,119,114,112,114,114]+[float(v) for v in np.linspace(112,100,13).round(0)]+[float(v) for v in np.linspace(99,91,10).round(0)]+[float(v) for v in np.linspace(90,83,10).round(0)]+[81,75,68.5,58,59.5,53,45,38]
TAIL_BONE=list(TAIL_L); TAIL_L=[a+3 for a in TAIL_L]
S1_AHEAD,LINE_UP=.246,.095
def tail_down(i): return 3 if i<=2 else 5 if i<=8 else 4 if i<=14 else 2.5 if i<=20 else 1 if i<=26 else -0.5 if i<=34 else -1.5
J={}; V=[]
p=A(S1_AHEAD,H+LINE_UP); J['B14|S1']=p.copy()
def go(name,l,sl,p):
    q=p+A(c_(sl),s_(sl))*l/1000; V.append((name,p.copy(),q.copy(),(p+q)/2,sl,l)); return q
for n,l,s in BACK:
    p=go(n,l,s,p); k=int(n[1:]); J['B%d|B%d'%(k-1,k) if k>1 else 'C9|B1']=p.copy()
for n,l,s in NECK:
    p=go(n,l,s,p); k=int(n[1:]); J['C%d|C%d'%(k-1,k) if k>1 else 'skull|C1']=p.copy()
q=A(S1_AHEAD,H+LINE_UP)
for n,l in SAC:
    r=q-A(l/1000,0); V.append((n,r.copy(),q.copy(),(r+q)/2,0,l)); q=r
J['S5|Ca1']=q.copy()
for i,l in enumerate(TAIL_L,1):
    sl=tail_down(i); r=q-A(c_(sl),s_(sl))*l/1000; V.append(('Ca%d'%i,r.copy(),q.copy(),(r+q)/2,sl,l)); q=r; J['Ca%d|Ca%d'%(i,i+1) if i<len(TAIL_L) else 'last tail bone, end']=q.copy()
CV={v[0]:v for v in V}; NT=len(TAIL_L); END=J['last tail bone, end']; TIP=A(END[0]-.025,END[1])
lengths=dict(neck=sum(a[1] for a in NECK)/1000,back=sum(a[1] for a in BACK)/1000,hip_block=sum(a[1] for a in SAC)/1000,tail=sum(TAIL_L)/1000)
# head: frame of head.json (mm, x forward along the upper tooth row, z up, 0 = jaw joint); joint ball at (15, 196), front of the snout at (652, 90), skull 677 mm long
GUM=2.5; HEAD_BALL=A(.015,.196); HEAD_SNOUT=A(.652,.090)
def head_to_body(x,z):
    d=A(x,z)-HEAD_BALL; return J['skull|C1']+A(d[0]*c_(GUM)+d[1]*s_(GUM),-d[0]*s_(GUM)+d[1]*c_(GUM))
SKULL=float(HEAD_SNOUT[0]-HEAD_BALL[0]); snout=head_to_body(*HEAD_SNOUT); jaw_joint=head_to_body(0,0)
# ---------- flesh of neck, trunk and tail
def interp(x,t): return float(np.interp(x,*zip(*sorted(t))))
NK=dict(up={1:.150,2:.165,3:.172,4:.176,5:.178,6:.176,7:.176,8:.177,9:.181},down={1:.262,2:.270,3:.270,4:.266,5:.262,6:.258,7:.258,8:.264,9:.288},half={1:.134,2:.136,3:.136,4:.138,5:.142,6:.149,7:.160,8:.172,9:.186})
BOT=[(1.497,-.242),(1.421,-.335),(1.346,-.396),(1.270,-.438),(1.195,-.470),(1.119,-.499),(1.037,-.528),(.949,-.556),(.859,-.580),(.763,-.600),(.659,-.620),(.547,-.648),(.438,-.708),(.335,-.706),(.231,-.688),(.12,-.664),(0,-.642),(-.10,-.625),(-.21,-.610),(-.30,-.594),(-.345,-.580),(-.40,-.546),(-.47,-.502),(-.55,-.458),(-.64,-.415),(-.74,-.374),(-.85,-.336),(-.95,-.308)]
HALF=[(1.497,.190),(1.421,.214),(1.346,.236),(1.270,.255),(1.195,.271),(1.119,.285),(1.037,.297),(.949,.306),(.859,.311),(.763,.312),(.659,.309),(.547,.299),(.438,.284),(.335,.272),(.231,.263),(.12,.257),(0,.250),(-.10,.238),(-.21,.220),(-.30,.204)]
SP=dict(B1=.141,B2=.150,B3=.170,B4=.176,B5=.182,B6=.196,B7=.216,B8=.230,B9=.238,B10=.259,B11=.271,B12=.270,B13=.268,B14=.280,S1=.262,S2=.273,S3=.273,S4=.264,S5=.253)
SKIN_TOP=dict(B1=.050,B2=.044,B3=.036,B4=.032,B5=.030,B6=.027,B7=.025,B8=.022,B9=.020,B10=.018,B11=.016,B12=.016,B13=.016,B14=.016,S1=.016,S2=.015,S3=.015,S4=.016,S5=.017)
TL_BONE_UP={1:.245,4:.230,7:.196,10:.181,13:.170,16:.138,19:.118,22:.094,25:.070,28:.066,31:.060,34:.054,37:.050,40:.043,43:.034,46:.027,48:.021}
TL_UP={k:v+(.017 if k<16 else .012 if k<25 else .009 if k<34 else .007 if k<43 else .005) for k,v in TL_BONE_UP.items()}
TL_DN={3:.405,4:.340,5:.312,7:.284,10:.254,13:.233,16:.213,19:.198,22:.171,25:.142,28:.124,31:.114,34:.100,37:.084,40:.063,43:.052,46:.042,48:.032}
TL_HW={1:.196,4:.174,7:.158,10:.145,13:.134,16:.124,19:.112,22:.092,25:.074,28:.062,31:.053,34:.046,37:.040,40:.034,43:.029,46:.023,48:.018}
def line_z(x):
    P=np.array([v[3] for v in V if v[0][0] in 'BS' or v[0][:2]=='Ca']+[J['C9|B1'],END,TIP]); o=np.argsort(P[:,0]); return float(np.interp(x,P[o,0],P[o,1]))
def tail_no(x): return float(np.interp(x,*zip(*sorted((CV['Ca%d'%i][3][0],i) for i in range(1,NT+1)))))
def top_trunk(x): return line_z(x)+float(np.interp(x,*zip(*sorted((CV[n][3][0],SP[n]+SKIN_TOP[n]) for n in SP))))
def station(x):
    zl=line_z(x)
    if x>=-.29: t=top_trunk(x); b=H+interp(x,BOT); w=interp(x,HALF); wz=b+.45*(t-b) if x>.15 else H-.05
    else:
        i=tail_no(x); t=zl+interp(i,list(TL_UP.items())); dn=lambda u:line_z(u)-interp(tail_no(u),list(TL_DN.items()))
        b=H+interp(x,BOT) if x>-.95 else float(np.interp(x,[-1.25,-.95],[dn(-1.25),H-.308])) if x>-1.25 else dn(x)
        w=interp(i,list(TL_HW.items())); wz=zl-.18*(zl-b)
        if x<END[0]: f=(x-TIP[0])/(END[0]-TIP[0]); t=zl+.022*f+.004; b=zl-.028*f-.004; w=.014*f+.004; wz=zl
    return dict(x=x,top=t,bottom=b,half_width=w,widest_at_z=wz,line_z=zl)
def neck_sections():
    out=[]
    for n,l,s in NECK[::-1]:
        k=int(n[1:]); c=CV[n][3]; a={1:4,2:8}.get(k,np.mean([CV['C%d'%j][4] for j in (max(k-1,1),k,min(k+1,9))])); nrm=A(-s_(a),c_(a)); u,d,h=[NK[q][k] for q in('up','down','half')]
        out.append(dict(at=n,centre=c,axis_slope=float(a),up=u,down=d,half_width=h,top=c+nrm*u,bottom=c-nrm*d))
    return out
# ---------- limbs: share of the way between the two joints -> front, rear, inner, outer distance from the line of the joints (m)
LIMB=dict(
 thigh={0:(.272,.292,.120,.200),.125:(.272,.296,.128,.204),.25:(.268,.292,.133,.203),.5:(.225,.255,.130,.184),.75:(.165,.200,.112,.148),1:(.135,.125,.102,.114)},
 shank={0:(.135,.125,.102,.114),.12:(.128,.172,.104,.116),.25:(.108,.208,.104,.116),.4:(.092,.195,.096,.108),.5:(.078,.162,.084,.095),.6:(.066,.124,.073,.082),.7:(.060,.092,.065,.073),.8:(.060,.080,.065,.072),.9:(.066,.082,.078,.084),1:(.076,.094,.098,.104)},
 metatarsus={0:(.076,.094,.098,.104),.25:(.064,.080,.082,.090),.5:(.056,.066,.074,.082),.75:(.054,.062,.090,.096),1:(.056,.068,.122,.120)},
 upper_arm={0:(.090,.088,.055,.070),.25:(.088,.084,.056,.066),.5:(.073,.070,.050,.056),.75:(.060,.062,.046,.051),1:(.060,.064,.050,.054)},
 forearm={0:(.060,.064,.050,.054),.25:(.062,.062,.047,.050),.5:(.056,.058,.042,.045),.75:(.050,.050,.039,.042),1:(.048,.048,.038,.040)})
# ---------- arm (chosen pose): shoulder, elbow, wrist, fingers; angles in the side view, 270 = straight down, 0 = forward
ARM=dict(upper=.272,fore=.248)
shoulder=A(1.310,.185,H-.280)
def arm(l,deg,dy): r=sqrt(l*l-dy*dy); return A(r*c_(deg),dy,r*s_(deg))
elbow=shoulder+arm(ARM['upper'],210,.070); wrist=elbow+arm(ARM['fore'],296,-.020)   # upper arm 75 degrees from the blade, elbow 94 degrees inside (movement.json)
hand_dir=281; hx=A(c_(hand_dir),0,s_(hand_dir)); hn=A(-s_(hand_dir),0,c_(hand_dir))  # along the hand; toward its front (finger I side, palm looks inward)
hy=A(0,-1,0)                                                                      # inward (palm side)
def finger(base,lens,front,curls):
    P=[base]; a=0; d0=hx*cos(rad(front))+hn*sin(rad(front))
    for l,c in zip(lens,curls):
        a+=c; d=d0*cos(rad(a))+hy*sin(rad(a)); P.append(P[-1]+d*l)
    return P
fingers=dict(I=finger(wrist+hx*.062+hn*.036,[.121,.128],24,[14,42]),II=finger(wrist+hx*.125+hn*.004,[.095,.088,.098],4,[12,16,40]),III=finger(wrist+hx*.110-hn*.026,[.046,.036,.045,.069],-8,[12,12,14,34]))
# ---------- girdles and bony points (x from the hip, y, z from the hip, before H is added)
PT=dict(
 ilium_front_hook_tip=(.298,.145,.100),ilium_front_upper_corner=(.262,.105,.255),ilium_highest=(.110,.045,.345),ilium_rear_upper=(-.374,.095,.246),ilium_rear_lower=(-.362,.135,.134),
 pubis_boot_front_tip=(.434,.090,-.666),pubis_boot_lowest=(.399,.085,-.683),pubis_boot_rear_tip=(.065,.030,-.593),ischium_lower_end=(-.358,.030,-.523),ischium_rear_corner=(-.437,.030,-.467),
 hip_socket_outer_lip=(0,.182,.055),femur_trochanter=(-.010,.262,.010))
BLADE_SLOPE=45
def placed():
    """outlines of USNM 4734's own bones set on the standing animal: name -> (points [x,z] in metres, how)"""
    W=EV+'work_skel/'; o={}
    p=np.array(json.load(open(W+'outlines_hand.json'))['ilium_left_USNM4734']['px'],float); o['ilium']=np.c_[(p[:,0]-597)*.675,(544-p[:,1])*.675]/1000+[0,H]
    f=json.load(open(W+'fig46.json'))
    for k in('pubis','ischium'): o[k]=np.array(f[k])/1000+[0,H]
    s=np.array(json.load(open(W+'scapula_USNM4734.json'))['points'])/1000; up=(s[0]+s[-7])/2; t=rad(180-BLADE_SLOPE)-np.arctan2(up[1],up[0]); q=lambda v:np.c_[v[:,0]*cos(t)-v[:,1]*sin(t),v[:,0]*sin(t)+v[:,1]*cos(t)]+[shoulder[0],shoulder[2]]
    o['shoulder_blade_and_coracoid']=q(s); o['_blade_turn_deg']=float(np.degrees(t)); o['_blade_marks']=q(np.array([up,up/2,s[43],s[52],(s[46]+s[47])/2]))   # upper end, half way, tip of the acromion, front of the coracoid, notch between them
    return o
def ribs():
    """rib n: tubercle at its vertebra, widest place and lower end; side view of MOR 693 (x 1.038), widths from the ribs"""
    low={1:(1.235,-.220),2:(1.155,-.300),3:(1.060,-.370),4:(.970,-.410),5:(.875,-.440),6:(.790,-.465),7:(.720,-.455),8:(.665,-.420),9:(.605,-.360),10:(.550,-.270),11:(.490,-.200),12:(.420,-.140),13:(.350,-.070),14:(.285,.075)}
    wide={1:.105,2:.145,3:.185,4:.215,5:.240,6:.256,7:.264,8:.268,9:.268,10:.264,11:.256,12:.240,13:.212,14:.165}
    ye={1:.080,2:.115,3:.150,4:.180,5:.205,6:.222,7:.230,8:.238,9:.246,10:.250,11:.246,12:.232,13:.206,14:.160}
    out={}
    for n in range(1,15):
        c=CV['B%d'%n][3]; up=.095 if n<3 else .118 if n<5 else .150; back=.030 if n<5 else .080; yt=.135 if n<5 else .115 if n<8 else .125
        T=A(c[0]-back,yt if n>2 else .115,c[1]+up); E_=A(low[n][0],ye[n],H+low[n][1]); w=max(wide[n],T[1]); P=[]
        for t in(0,.12,.25,.4,.55,.7,.85,1):
            # lateral bulge: rises to the widest at t=.55, then to the lower end
            y=T[1]+(w-T[1])*sin(pi/2*min(t/.55,1))**.8 if t<=.55 else w+(E_[1]-w)*((t-.55)/.45)**2
            x=T[0]+(E_[0]-T[0])*(t+.10*sin(pi*t)); z=T[2]+(E_[2]-T[2])*(t-.05*sin(pi*t)); P.append(A(x,y,z))
        out[n]=np.array(P)
    return out
def area(f,r,i,o): return pi/4*(f+r)*(i+o)
def limb_volume(sec,l,w=None):
    k=sorted(sec); a=np.array([area(*sec[q]) for q in k])*(1 if w is None else np.array(w)); return float(np.trapezoid(a,k)*l)
def volumes(sup=1.03):
    xs=np.linspace(TIP[0],1.497,1800); a=[]
    for x in xs: s=station(float(x)); a.append(pi/4*(s['top']-s['bottom'])*2*s['half_width']*sup)
    a=np.array(a); parts=dict(tail=xs<-.29,hip_part=(xs>=-.29)&(xs<.25),chest_and_belly=xs>=.25); v,cx={},{}
    for k,m in parts.items(): v[k]=float(np.trapezoid(a[m],xs[m])); cx[k]=float(np.trapezoid(a[m]*xs[m],xs[m])/v[k])
    v['neck']=float(sum(pi/4*(s['up']+s['down'])*2*s['half_width']*CV[s['at']][5]/1000 for s in neck_sections())); cx['neck']=1.87
    v['head']=.042; cx['head']=2.50   # own sum over the skull outlines of head.json with the jaw shut and 12 mm of skin, only the part ahead of the neck joint
    v['thigh_each']=limb_volume(LIMB['thigh'],L['hip_knee'],[.45,.5,.62,.88,1,1]); cx['thigh_each']=.11       # the part that lies inside the trunk stations is left out
    v['thigh_each_whole']=limb_volume(LIMB['thigh'],L['hip_knee']); v['shank_each']=limb_volume(LIMB['shank'],L['knee_ankle']); cx['shank_each']=.15
    v['metatarsus_each']=limb_volume(LIMB['metatarsus'],L['ankle_toe3']); cx['metatarsus_each']=.03; v['toes_each']=.0052; cx['toes_each']=.20
    v['upper_arm_each']=limb_volume(LIMB['upper_arm'],ARM['upper']); v['forearm_each']=limb_volume(LIMB['forearm'],ARM['fore']); v['hand_each']=.0019
    for k in('upper_arm_each','forearm_each','hand_each'): cx[k]=1.25
    return v,cx
DENS=dict(tail=1060,hip_part=1060,chest_and_belly=740,neck=930,head=990,thigh_each=1060,shank_each=1060,metatarsus_each=1060,toes_each=1060,upper_arm_each=1060,forearm_each=1060,hand_each=1060)
def weight():
    v,cx=volumes(); m={k:v[k]*DENS[k]*(2 if 'each' in k else 1) for k in DENS}; tot=sum(m.values()); vol=sum(v[k]*(2 if 'each' in k else 1) for k in DENS); return v,m,tot,vol,sum(m[k]*cx[k] for k in m)/tot
if __name__=='__main__':
    print('hip height',round(H,4)); print('hip',hip.round(3),'knee',knee.round(3),'ankle',ankle.round(3),'toe base',mtp3.round(3)); print(lengths,'sum',round(sum(lengths.values())+SKULL,3),'snout',snout.round(3),'tip',TIP.round(3),'horizontal',round(snout[0]-TIP[0],3))
    for k in ['C9|B1','C5|C6','C2|C3','skull|C1','B7|B8','S5|Ca1','Ca20|Ca21']: print(k,J[k].round(3))
    v,m,tot,vol,com=weight(); print({k:round(q,4) for k,q in v.items()}); print({k:round(q,1) for k,q in m.items()},'total',round(tot),'volume',round(vol,3),'com x',round(com,3))
    for n,t in toes.items(): print(n,[p.round(3).tolist() for p in t])
    print('shoulder',shoulder.round(3),'elbow',elbow.round(3),'wrist',wrist.round(3)); 
    for n,t in fingers.items(): print(n,[p.round(3).tolist() for p in t])
    R=ribs(); print({n:round(float(np.linalg.norm(np.diff(P,axis=0),axis=1).sum()),3) for n,P in R.items()})

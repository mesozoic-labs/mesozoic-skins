# plan pictures in the recommended pose of the bone researcher: colours, and the skin regions with their polygons
import json,sys,numpy as np
from scipy import ndimage as nd
from skimage import measure,draw
from PIL import Image,ImageDraw,ImageFont
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; sys.path.insert(0,D+'scripts/surf')
from colours import C
SK=json.load(open(D+'skeleton.json')); SU=json.load(open(D+'surface.json'))['outlines']; ST=np.array(json.load(open(D+'work_skel/body.json'))['stations'])
HN={k:v for k,v in json.load(open(D+'work_surface/plate_horn2.json')).items()}; SP=json.load(open(D+'work_surface/spike_horn.json'))
k=380.; x0,x1,z0,z1=-3.02,2.98,-.08,2.62; W=int((x1-x0)*k); H=int((z1-z0)*k)
X,Z=np.meshgrid(x0+(np.arange(W)+.5)/k,z1-(np.arange(H)+.5)/k); px=lambda P: np.c_[(P[:,0]-x0)*k,(z1-P[:,1])*k]
def poly(P):
    m=np.zeros((H,W),bool); q=px(np.asarray(P,float)); rr,cc=draw.polygon(q[:,1],q[:,0],(H,W)); m[rr,cc]=True; return m
xs=X[0]; zt=nd.gaussian_filter1d(np.interp(xs,ST[:,0],ST[:,1]),8); zb=nd.gaussian_filter1d(np.interp(xs,ST[:,0],ST[:,2]),8)
ok=(xs>-2.86)&(xs<2.42); body=(Z<zt)&(Z>zb)&ok; h=np.where(body,(Z-zb)/np.maximum(zt-zb,1e-3),0)
def limb(rows):   # rows: z, middle x, width front to back
    r=np.array(rows,float); o=np.argsort(r[:,0]); r=r[o]; z=np.linspace(r[0,0],r[-1,0],60); from scipy.interpolate import PchipInterpolator as P
    c,w=P(r[:,0],r[:,1])(z),P(r[:,0],r[:,2])(z); return np.vstack([np.c_[c+w/2,z],np.c_[c-w/2,z][::-1]])
hind=limb([(1.42,.02,.62),(1.25,.02,.60),(1.0,.045,.50),(.82,.055,.36),(.715,.055,.29),(.62,.035,.25),(.50,.015,.235),(.35,-.02,.185),(.22,-.045,.165)]); foot_h=np.array([(-.13,.23),(-.175,.12),(-.205,.05),(-.20,0),(.165,0),(.172,.03),(.15,.065),(.10,.10),(.055,.16),(.04,.23)])
fore=limb([(1.02,1.33,.36),(.90,1.33,.40),(.75,1.27,.36),(.62,1.185,.29),(.54,1.15,.245),(.42,1.165,.195),(.27,1.185,.145),(.175,1.193,.135)]); foot_f=np.array([(1.125,.19),(1.112,.08),(1.118,0),(1.292,0),(1.297,.04),(1.275,.10),(1.262,.19)])
L=dict(thigh=poly(hind)&(Z>.80),knee=poly(hind)&(Z<=.80)&(Z>.60),shin=poly(hind)&(Z<=.60)&(Z>.30),ankle=(poly(hind)&(Z<=.30))|(poly(foot_h)&(Z>.05)),sole_h=poly(foot_h)&(Z<=.05),
 uarm=poly(fore)&(Z>.63),elbow=poly(fore)&(Z<=.63)&(Z>.47),farm=poly(fore)&(Z<=.47)&(Z>.20),wrist=(poly(fore)&(Z<=.20))|(poly(foot_f)&(Z>.045)),sole_f=poly(foot_f)&(Z<=.045))
# head: outlines of the bone part (head axes) closed over with 6-12 mm of soft parts, horn beak and eye from my plan
R=np.radians(-20.); J0=np.array([2.483,1.239]); hw=lambda P:J0+np.c_[P[:,0]*np.cos(R)-P[:,1]*np.sin(R),P[:,0]*np.sin(R)+P[:,1]*np.cos(R)]/1000.
mine=lambda n: hw(np.c_[351+1.03*np.array(SU[n]['points'])[:,0],-32+1.03*np.array(SU[n]['points'])[:,1]])
hd=poly(hw(np.array(SK['outlines']['SK_head_side_closed']['points'],float))); hd=nd.binary_closing(np.pad(hd,30),iterations=14)[30:-30,30:-30]; hd=nd.binary_dilation(hd,iterations=3); hd=nd.gaussian_filter(hd.astype(float),2.5)>.5
bu,bl=poly(mine('plan_beak_upper_horn')),poly(mine('plan_beak_lower_horn')); eye=poly(mine('plan_eye_opening')); nos=poly(mine('plan_nostril_soft')); ear=poly(mine('plan_ear_patch')); ml=mine('plan_mouth_line'); hd=hd|bu|bl
neckjoin=poly(np.array([(2.36,1.324),(2.42,1.336),(2.47,1.318),(2.53,1.283),(2.54,1.12),(2.50,1.098),(2.42,1.092),(2.36,1.07)]))
Hx=((X-J0[0])*np.cos(R)+(Z-J0[1])*np.sin(R))*1000; Hz=(-(X-J0[0])*np.sin(R)+(Z-J0[1])*np.cos(R))*1000
# regions
LAB=np.zeros((H,W),np.uint8); N={}
def reg(i,name,m): LAB[m]=i; N[i]=name
b=body
reg(13,'back beside the plates',b&(h>.885)&(X>-.35)&(X<1.70)); reg(14,'upper flank',b&(h<=.885)&(h>.52)&(X>.42)&(X<=1.08)); reg(15,'lower flank',b&(h<=.52)&(h>.17)&(X>.30)&(X<=1.08)); reg(16,'belly',b&(h<=.17)&(X>-.10)&(X<=1.30))
reg(18,'hip and rump',b&(h<=.885)&(h>.40)&(X>-.35)&(X<=.42)); reg(19,'groin and web before the thigh',b&(h<=.52)&(h>.17)&(X>.18)&(X<=.42)); reg(11,'shoulder',b&(h<=.885)&(h>.36)&(X>1.08)&(X<=1.66)); reg(12,'chest and foot of the neck in front',b&(h<=.36)&(X>1.30)&(X<=1.66)); reg(17,'behind the arm and armpit',b&(h<=.36)&(h>.17)&(X>.98)&(X<=1.30))
reg(9,'side of the neck, scales over ossicles',(b|neckjoin)&~hd&(X>1.66)&((h<=.80)&(h>.20)|(~b&(Z<1.29)&(Z>1.13)))); reg(10,'top of the neck',(b&(h>.80)&(X>1.66))|(neckjoin&~hd&~b&(Z>=1.29))); reg(8,'under side of the neck',b&(h<=.20)&(X>1.62))
reg(28,'tail root, side',b&(h>.25)&((X<=-.35)&(X>-1.0)|(X<=-.15)&(X>-.36)&(h<=.40))); reg(29,'middle of the tail',b&(h>.25)&(X<=-1.0)&(X>-2.05)); reg(30,'end of the tail',b&(X<=-2.05)); reg(31,'under side of the tail and vent',b&(h<=.25)&(X<=-.10)&(X>-2.05))
for i,(nm,ky) in {20:('thigh','thigh'),21:('knee','knee'),22:('shin and calf','shin'),23:('ankle and top of the hind foot','ankle'),24:('upper arm','uarm'),25:('elbow','elbow'),26:('forearm','farm'),27:('wrist and back of the hand','wrist'),32:('sole and edge of the hind foot','sole_h'),33:('sole and edge of the fore foot','sole_f')}.items(): reg(i,nm,L[ky])
reg(1,'snout behind the beak',hd&(Hx>200)); reg(3,'cheek and side of the lower jaw',hd&(Hx<=205)&(Hz<-28)); reg(5,'top and rear of the head',hd&(Hx<=200)&(Hz>=-28)); reg(7,'throat, under the lower jaw',(hd&(Hz<-28-.12*(300-Hx)-28))|(neckjoin&~b&~hd&(Z<1.16)))
brow=np.zeros((H,W),bool)
for i in(1,2,3): brow|=poly(mine('plan_brow_scale_%d'%i))
reg(4,'brow',nd.binary_dilation(brow,iterations=2)&hd); reg(6,'eyelids',nd.binary_dilation(eye,iterations=5)&hd&~brow); LAB[bu|bl]=40; N[40]='beak'; LAB[eye]=41; N[41]='eye'
plates=[]
for q in SK['recommendation']['plates']:
    n=q['number']; P=np.array(HN[str(n)]['horn'],float); bz=np.array(q['base_middle_bone']); f,u=np.array(q['forward_unit']),np.array(q['up_unit']); Wd=bz+P[:,:1]/1000*f+P[:,1:]/1000*u; plates.append((n,q['side'],Wd[:,[0,2]],P,HN[str(n)],q))
spk=[]
for q,nm in zip(SK['recommendation']['spikes'],('L1','R1','L2','R2')):
    d=np.array(q['direction']); P=np.array(SP[nm]['horn'],float); e=np.array([d[2],-d[0]]); e/=np.hypot(*e); e=e*np.sign(e[0]); bz=np.array(q['base'])[[0,2]]; spk.append((nm,bz+P[:,1:]/1000*d[[0,2]]+P[:,:1]/1000*e*.8,P,SP[nm]))
# colours
rng=np.random.default_rng(4); ns=lambda s:(lambda a:a/a.std())(nd.gaussian_filter(rng.standard_normal((H,W)),s))
c=lambda n:np.array(C[n]); mix=lambda a,b,t:a+(b-a)*np.clip(t,0,1)[...,None]
im=np.ones((H,W,3))*np.array([.93,.93,.91])
im[Z<0]=[.62,.62,.52]
sad=ns(38)*.55+ns(16)*.45; hh=h+.035*ns(22)
B=np.zeros((H,W,3))+c('belly'); lev=[(0.,'belly'),(.14,'belly'),(.30,'flank_low'),(.50,'flank'),(.72,'back'),(.93,'back_strip'),(1.2,'back_strip')]
for (a,na),(bb,nb) in zip(lev[:-1],lev[1:]): m=(hh>=a)&(hh<bb); t=(hh-a)/(bb-a); t=t*t*(3-2*t); B[m]=mix(c(na),c(nb),t)[m]
B*= (1-.07*np.clip(sad-.4,0,1.2)-.0*sad)[...,None]; B*=(1+.03*ns(2.2))[...,None]
def far(P,col):
    m=poly(P); im[m]=np.array(col)*.62
for P in (hind+[.16,0],foot_h+[.16,0],fore+[-.12,0],foot_f+[-.12,0]): far(P,c('leg_lower'))
def paint_plate(n,side,Q,P,h_,q,near):
    m=poly(Q); 
    if not m.any(): return
    d=nd.distance_transform_edt(m)/k*1000; f,u=np.array(q['forward_unit'])[[0,2]],np.array(q['up_unit'])[[0,2]]; bz=np.array(q['base_middle_bone'])[[0,2]]; M=np.linalg.inv(np.c_[f,u]); uu=((X-bz[0])*M[1,0]+(Z-bz[1])*M[1,1])*1000; vv=((X-bz[0])*M[0,0]+(Z-bz[1])*M[0,1])*1000
    t=(uu-h_['skin'])/max(h_['free'],1); cc=c('plate_centre') if near else c('plate_centre_inner'); col=mix(c('plate_base'),cc,(t+.02)/.22); col=mix(col,c('plate_upper'),((t-.55)/.45))
    ang=np.arctan2(vv-np.array(h_['apex_bone'])[0]*.35,uu+.45*h_['free']); st=np.interp(ang,np.linspace(-1.6,1.6,260),nd.gaussian_filter1d(np.random.default_rng(n).standard_normal(260),1.3)); st=st/st[m].std(); col=mix(col,c('plate_streak'),np.clip(st-.55,0,1)*.65*np.clip((t+.1)/.3,0,1))
    m&=(t>-.01); eb=max(6.,min(24.,.05*h_['free']+4)); col=mix(col,c('plate_edge'),np.clip(1-d/eb,0,1)**.8*np.clip((t+.02)/.2,0,1)); col=mix(col,c('plate_rim'),(d<3)*.7*np.clip(t/.2,0,1)); im[m]=(col*(1 if near else .9))[m]
for p in plates:
    if p[1]=='left': paint_plate(*p,False)
for nm,Q,P,s in spk:
    if nm[0]=='L': m=poly(Q); im[m]=c('spike_middle')*.75
im[b]=B[b]; tl=b&(X<-1.9); im[tl]=mix(B,c('tail_end'),((-1.9-X)/.5)*np.clip((h-.15)/.4,0,1))[tl]; nk=(b|neckjoin)&(X>1.6)
im[(LAB==9)|(LAB==8)]=mix(B,mix(c('neck_ossicle'),c('throat'),(.45-h)/.5),(X-1.55)/.35)[(LAB==9)|(LAB==8)]; m=LAB==9; im[m]=mix(im,B,(h-.55)/.25)[m]; m=(neckjoin&~b); h2=np.clip((Z-1.10+.12*(X-2.42))/.225,0,1); im[m]=mix(mix(np.zeros((H,W,3))+c('throat'),c('neck_ossicle'),h2/.45),c('back_strip'),(h2-.55)/.30)[m]
for p in plates:
    if p[1]=='right': paint_plate(*p,True)
def leg(P,ft,ztop,cu):
    m=poly(P)|poly(ft); t=np.clip((Z-.25)/(ztop-.25),0,1); col=mix(c('foot_skin'),c('leg_lower'),(Z-.05)/.25); col=mix(col,cu,(Z-.3)/(ztop-.45)); a=np.clip((ztop-Z)/.38,0,1); a=a*a*(3-2*a); e=np.clip(nd.distance_transform_edt(m)/k/.07,0,1)*.75+.25; lo=np.clip((zb[None,:]+.10-Z)/.10,0,1); a=np.where(b&m,np.maximum(a*e,lo),1.)*m; a=nd.gaussian_filter(a.astype(float),1.); mud=np.clip((.16-Z+.03*ns(9))/.12,0,1)*.45; col=mix(col,c('mud_dry'),mud); col*=(1+.03*ns(2.2)-.05*np.clip(ns(12)-.6,0,1))[...,None]; im[m]=(im*(1-a[...,None])+col*a[...,None])[m]
leg(hind,foot_h,1.35,c('leg_upper')); leg(fore,foot_f,1.0,c('leg_upper'))
for a,bb in((.118,.172),(.075,.115)): m=poly(foot_h)&(X>a)&(X<bb)&(Z<.05); im[m]=mix(np.zeros((H,W,3))+c('hoof'),c('hoof_rim'),(.012-Z)/.012)[m]
m=poly(foot_f)&(X>1.262)&(Z<.042); im[m]=c('hoof')
m=hd; col=mix(c('head_mask'),c('cheek'),(20-Hz-.10*(300-Hx))/60.); col=mix(col,c('throat'),(-70-Hz-.12*(300-Hx)+30)/25.); im[m]=(col*(1+.03*ns(2.0))[...,None])[m]
im[LAB==4]=c('head_mask')*1.15; im[LAB==6]=c('head_mask')*.85; im[bu]=c('beak'); im[bl]=c('beak')*1.05; im[nos]=c('nostril'); im[ear]=c('nostril'); im[eye]=c('iris'); e0=mine('plan_eye_opening').mean(0); im[np.hypot(X-e0[0],Z-e0[1])<.0055]=c('pupil')
for nm,Q,P,s in spk:
    if nm[0]=='R':
        m=poly(Q); dd=np.array([q['direction'] for q,n_ in zip(SK['recommendation']['spikes'],('L1','R1','L2','R2')) if n_==nm][0])[[0,2]]; bz=np.array([q['base'] for q,n_ in zip(SK['recommendation']['spikes'],('L1','R1','L2','R2')) if n_==nm][0])[[0,2]]; t=((X-bz[0])*dd[0]+(Z-bz[1])*dd[1])/(dd@dd)*1000; t=(t-s['skin'])/s['free']; col=mix(c('spike_base'),c('spike_middle'),t/.3); col=mix(col,c('spike_tip'),(t-.70)/.25); m&=t>-.01; im[m]=col[m]
o=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(o); f=ImageFont.load_default(17); F=ImageFont.load_default(21)
d.line([tuple(v) for v in px(ml)],fill=(30,22,18),width=2); d.text((14,10),'Plan of the recommended colours (all chosen, no evidence for Stegosaurus). Pose and plates: skeleton.json. Right side of the animal; near row of plates = right row.',fill=(20,20,20),font=F); d.line([(40,H-14),(40+k,H-14)],fill='black',width=6); d.text((40+k+10,H-26),'1 m',fill='black',font=F)
o.save(D+'figures/plan_colours_side_NHMUK_R36730.png'); print(o.size)
# region picture and polygons
pal=np.random.default_rng(11).uniform(.45,.95,(64,3)); g=np.ones((H,W,3))*.97
for p in plates: g[poly(p[2])]=.86
for s in spk: g[poly(s[1])]=.80
g=np.where((LAB>0)[...,None],pal[LAB],g); o=Image.fromarray((g*255).astype(np.uint8)); d=ImageDraw.Draw(o); OUTP={}
for i in sorted(N):
    m=LAB==i; l,nn=nd.label(m); 
    if nn==0: print('empty',i,N[i]); continue
    big=l==(1+np.argmax(nd.sum(m,l,range(1,nn+1)))); cs=max(measure.find_contours(np.pad(big,1).astype(float),.5),key=len)-1; q=measure.approximate_polygon(cs,1.6); OUTP[i]=dict(name=N[i],points=[[round(float((x0+(b_+.5)/k)*1000)),round(float((z1-(a_+.5)/k)*1000))] for a_,b_ in q[:-1]],area_m2=float(m.sum()/k/k)); yy,xx=nd.center_of_mass(big); 
    if i<40: d.text((xx-8,yy-9),str(i),fill='black',font=F)
d.text((14,10),'Skin regions of the skin map (numbers as in recommendation.skin_map), right side, metres: x from the hip joint, z from the ground',fill=(20,20,20),font=F); 
for v in np.arange(-3,3,.5): a=(v-x0)*k; d.line([(a,H-34),(a,H-24)],fill='black'); d.text((a-12,H-22),'%.1f'%v,fill='black',font=f)
o.save(D+'figures/plan_skin_regions_NHMUK_R36730.png'); json.dump(OUTP,open(D+'work_surface/regions.json','w')); print({i:(v['name'],len(v['points']),round(v['area_m2'],3)) for i,v in OUTP.items()})

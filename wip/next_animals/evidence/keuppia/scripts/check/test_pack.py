"""Reads evidence.json ALONE and tests that the recommendation agrees with itself."""
import json, numpy as np
from scipy.interpolate import PchipInterpolator as PC
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; E=json.load(open(P+'evidence.json')); Q=E['recommendation']; out=[]
def t(name,val,ok,lim=''): out.append((name,val,lim,bool(ok))); print('PASS' if ok else 'FAIL',name,val,lim)
L=[r[3] for r in Q['joints']['arm']['rows'] if r[0]!='tip']; S=[r[1] for r in Q['joints']['arm']['rows']]
t('arm pieces add up to the arm',round(sum(L),2),abs(sum(L)-188)<0.1,'188 mm'); t('arm joint places against the piece lengths',round(max(abs(np.diff(S)[:len(L)]-np.array(L[:len(np.diff(S))]))),3),max(abs(np.diff(S)[:len(L)]-np.array(L[:len(np.diff(S))])))<0.06,'mm')
def seg(p): return np.linalg.norm(np.diff(np.array(p,float),axis=0),axis=1)
worst=lambda p:max(abs(seg(p)/np.array(L)-1))*100
N=Q['neutral_pose']['arms']; t('neutral pose: worst piece length error',round(max(worst(p) for p in N.values()),2),max(worst(p) for p in N.values())<2,'% (limit 2)')
mir=max(np.abs(np.array(N[a+'_left'])*[1,-1,1]-np.array(N[a+'_right'])).max() for a in ('I','II','III','IV')); t('neutral pose mirrored left/right',round(mir,3),mir<0.02,'mm')
al=Q['motion']['arms_in_the_loop']['centre_lines_mean_jet']['lines']; w=max(worst(p) for a in al.values() for p in a); t('swim loop: worst piece length error',round(w,2),w<2,'%')
lim=np.array([r[6] for r in Q['joints']['arm']['rows'] if r[0]!='tip'],float)
def bends(p):
    d=np.diff(np.array(p,float),axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; return np.degrees(np.arccos(np.clip((d[1:]*d[:-1]).sum(1),-1,1)))
for k,p in Q['poses'].items():
    if not isinstance(p,dict) or 'arms' not in p: continue
    w=max(worst(a['points']) for a in p['arms'].values()); b=max((bends(a['points'])-lim[1:]).max() for a in p['arms'].values()); t(f'pose {k}: piece length error % / largest bend minus its limit',(round(w,2),round(float(b),1)),w<2 and b<=0.5)
bj=Q['joints']['body']['rows']; x={r[0]:r[2] for r in bj}; ch=[('neck_rear','neck_mid'),('neck_mid','neck_front'),('neck_front','crown'),('root','mantle_1'),('mantle_1','mantle_2'),('mantle_2','mantle_3'),('mantle_3','mantle_end')]
LB={r[0]:r[5] for r in bj}; e=[(abs(x[b]-x[a]),LB[a] if a!='root' else 20) for a,b in ch]; t('body chain: distances equal the stated lengths',[p[0] for p in e],all(abs(a-b)<0.01 for a,b in e),'sum %g of 128'%sum(p[0] for p in e))
for k in ('rest_awake','crawl','rest_asleep'):
    b=np.array(Q['poses'][k]['body']['body_joint_places'],float); d=np.linalg.norm(np.diff(b[:,1:],axis=0),axis=1); d0=-np.diff(b[:,0]); t(f'pose {k}: body line keeps its lengths',round(max(abs(d/d0-1))*100,2),max(abs(d/d0-1))<0.02,'%')
B=np.array(Q['stations']['body']['rows'],float); xs=np.linspace(-128,0,4001); V=np.trapezoid(np.pi*PC(B[:,0],B[:,2])(xs)*PC(B[:,0],B[:,3])(xs),xs)/1000
A=np.array(Q['stations']['arm']['rows'],float); s=np.linspace(0,188,4001); aw,ah=PC(A[:,0],A[:,2])(s),PC(A[:,0],A[:,3])(s); Va=np.trapezoid(np.pi/4*aw*ah,s)/1000
v=Q['weight_and_water']['volumes_cm3']; tot=V+8*Va+sum(v[k] for k in v if k in('suckers','fins','web','funnel_outside','eye_domes'))
t('volume of the body from the stations',round(V,1),abs(V-141.8)<1,'cm3'); t('volume of one arm',round(Va,2),abs(Va-5.53)<0.05,'cm3')
m=(tot-33)*1.05; t('weight on a scale from the tables',round(m,1),95<=m<=245 and abs(m-170)<4,'g (range 95 to 245)'); m2=m+33*1.025; t('moving mass with 33 cm3 of water',round(m2,1),130<=m2<=290 and abs(m2-204)<4,'g')
p=np.array(Q['suckers']['positions']['rows'],float); awf=PC(A[:,0],A[:,2]); over=np.abs(p[:,5])+p[:,3]/2-awf(p[:,2])/2; t('suckers: rim beyond the side of the arm',round(over.max(),2),over.max()<0.7,'mm')
c=np.c_[p[:,2],p[:,5]]; D=np.linalg.norm(c[:,None]-c[None],axis=2)-(p[:,3][:,None]+p[:,3][None])/2; np.fill_diagonal(D,9); t('suckers: smallest gap between any two rims',round(D.min(),2),D.min()>0,'mm'); t('suckers per row',(int((p[:,0]==1).sum()),int((p[:,0]==2).sum())),(p[:,0]==1).sum()==98)
e=Q['joints']['others']['rows'][0]; hw=PC(B[:,0],B[:,2])(e[2]); hh=PC(B[:,0],B[:,3])(e[2]); a=np.linspace(0,2*np.pi,721); q=np.c_[e[3]+7.5*np.cos(a),e[4]+7.5*np.sin(a)]; o=np.hypot(q[:,0]/hw,q[:,1]/hh); outer=np.abs(q[:,0]).max(); t('eyeball: farthest out / width over the bulges',(round(outer,1),21.0),outer<=21,'mm'); inner=e[3]-7.5; t('eyeballs leave room between them',round(2*inner,1),inner>0,'mm')
a2=np.linspace(0,2*np.pi,3601); el=np.c_[hw*np.cos(a2),hh*np.sin(a2)]; q8=np.c_[e[3]+8*np.cos(a),e[4]+8*np.sin(a)]; ou=(q8[:,0]/hw)**2+(q8[:,1]/hh)**2>1; hi=max(np.hypot(*(el-k_).T).min() for k_ in q8[ou]); st=Q['head']['bulge']['value']['highest_over_the_local_skin']; t('eye dome over the local skin (stated)',(round(float(hi),1),st),abs(hi-st)<0.15,'mm')
sh=Q['shell_inside']['place_in_the_living_body']['rows']; on=[round(float(np.hypot(r[2]/PC(B[:,0],B[:,2])(r[1]),r[3]/PC(B[:,0],B[:,3])(r[1]))),3) for r in sh]; t('shell points lie on the back surface (1.0)',on,all(abs(v-1)<0.03 for v in on))
f=np.array(E['outlines']['recommended_fin_left_top_view']['points']); ar=0.5*abs(np.dot(f[:,0],np.roll(f[:,1],1))-np.dot(f[:,1],np.roll(f[:,0],1))); t('fin area from its outline',round(ar,0),abs(ar-208)<8,'mm2')
r=[r for r in Q['joints']['others']['rows'] if r[0]=='fin_root'][0]; k=np.hypot(r[3]/PC(B[:,0],B[:,2])(r[2]),r[4]/PC(B[:,0],B[:,3])(r[2])); t('fin root lies in the skin (0.8 to 1.0)',round(float(k),2),0.8<k<1.0)
j=np.array(Q['motion']['jet_cycle_table']['rows'],float); t('jet table: rows, first = last',(len(j),float(np.abs(j[0,1:]-j[-1,1:]).max())),np.abs(j[0,1:]-j[-1,1:]).max()<0.6)
sm=Q['surface_map']['rows']; cn={r[0] for r in Q['colours']['rows']}; t('surface map: every region has a colour that exists',len(sm),all(r[5] in cn or r[5] is None for r in sm))
bad=[(k,x_.get('id') or x_.get('topic')) for k in('measurements','statements','conflicts','sources','figures','specimens') for x_ in E[k] if x_.get('check') not in('confirmed','corrected','not checkable') ]+[k for k,x_ in E['outlines'].items() if 'check' not in x_]; t('every entry carries a check',len(bad),not bad)
sts={x_['status'] for x_ in E['measurements']}; t('status words',sorted(sts),sts<={'measured','estimated','chosen'})
no=[x_['id'] for x_ in E['measurements'] if not x_.get('check_note') or not x_.get('source')]; t('every measurement has note and source',len(no),not no)
print(sum(o[3] for o in out),'of',len(out),'passed')

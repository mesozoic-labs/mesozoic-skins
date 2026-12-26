"""Self-consistency check of the finished pack: everything comes from evidence.json ALONE; only the bones come from the scan.
selfcheck.py static      tables, sums, spacings, feet, left and right, labels, plates on the skin, places of the named poses
selfcheck.py bones       all bones inside the skin, bones left and right alike
selfcheck.py poses a b   gaps between plates and spikes in all limits and named poses (number a to b-1; a = 0 starts anew)
selfcheck.py report      the table of all results; exit code 1 if a test fails
The stand-in walk is selfwalk.py. Results are kept in work_check/part4/selfcheck.json"""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack']
from geo import *; import os, time, math
OUT=B+'work_check/part4/selfcheck.json'; FILE=B+'evidence.json'
def store(part,rows):
    o=json.load(open(OUT)) if os.path.exists(OUT) else {}; o[part]=rows; json.dump(o,open(OUT,'w'),indent=0)
    for q in rows: print('%-4s %-78s %s'%('ok' if q[1] else 'FAIL',q[0],q[2]))
class T(list):
    def __call__(s,name,ok,value=''): s.append([name,bool(ok),str(value)])
    def near(s,name,a,b,tol,unit='m'): s(name,abs(a-b)<=tol,'%.4g against %.4g %s, allowed %.3g'%(a,b,unit,tol))
def num(v): return [float(q) for q in re.findall(r'-?\d+\.?\d*',str(v))]
def static(E):
    t=T(); R=E['recommendation']; A=Animal(E); J={k:np.array(v,float) for k,v in R['joints'].items()}; S={q['what']:q for q in R['size']['rows']}; sz=lambda s: next(q for k,q in S.items() if k.startswith(s)); d=lambda a,b: float(np.linalg.norm(J[a]-J[b]))
    # 1 joint spacing against the measured lengths, within 2 per cent
    M={'hip_L-knee_L':.766,'knee_L-ankle_L':.520,'shoulder_L-elbow_L':.355,'elbow_L-wrist_L':.383}; ids={q['id']:q for q in E['measurements']}
    for k,v in M.items(): a,b=k.split('-'); t.near('joint spacing %s to %s within 2 per cent of the scan'%(a[:-2],b[:-2]),d(a,b),v,.02*v)
    names={'hip - knee':('hip_L','knee_L'),'knee - ankle':('knee_L','ankle_L'),'ankle - toe base III':('ankle_L','toe_base_III_L'),'shoulder - elbow':('shoulder_L','elbow_L'),'elbow - wrist':('elbow_L','wrist_L'),'wrist - finger base II':('wrist_L','finger_base_II_L'),'skull joint - beak tip, bone':('skull_on_neck','beak_tip_bone')}; seg={q[0]:q[1] for q in R['segment_lengths_between_joints']['rows']}
    for k,(a,b) in names.items(): t.near('table of lengths: '+k,d(a,b),seg[k],.001)
    C=A.C; o=A.order; path=lambda a,b: sum(float(np.linalg.norm(C[o[i+1]]-C[o[i]])) for i in range(o.index(a),o.index(b)))
    for k,a,b in(('C1 - C13, along the vertebra middles','C1','C13'),('C13 - D1','C13','D1'),('D1 - D14','D1','D14'),('D14 - S1','D14','S1'),('S1 - S4','S1','S4'),('S4 - Cd1','S4','Cd1'),('Cd1 - Cd46','Cd1','Cd46')): t.near('table of lengths: '+k,path(a,b),seg[k],.0015)
    t('number of vertebrae 13 + 14 + 4 + 46',len(o)==77 and [n for n in o if n[0]=='C' and n[1]!='d'][-1]=='C13' and o[-1]=='Cd46',len(o))
    # 2 lengths add up
    x0,x1=min(A.x),max(A.x); t.near('straight length = skin from tail tip to beak',x1-x0,sz('length from beak')['value'],.01); back=sum(v for k,v in seg.items() if not any(w in k for w in('hip','knee','ankle','shoulder','elbow','wrist'))); t.near('length along the backbone = sum of its parts',back,sz('length along')['value'],.01); t('backbone longer than the straight length',back>x1-x0,'%.3f > %.3f'%(back,x1-x0))
    for k,g in(('hip','knee'),('knee','ankle')): pass
    t.near('hip height = joint table',J['hip_L'][2],sz('height of the hip')['value'],.001); t.near('shoulder height = joint table',J['shoulder_L'][2],sz('height of the shoulder')['value'],.001); a,b=num(sz('hip joints to shoulder')['value']); t.near('hip to shoulder, forward',J['shoulder_L'][0]-J['hip_L'][0],a,.001); t.near('hip to shoulder, down',J['hip_L'][2]-J['shoulder_L'][2],b,.001)
    a,b=num(sz('distance between the hip')['value']); t.near('distance between the hip joints',2*J['hip_L'][1],a,.001); t.near('distance between the shoulder joints',2*J['shoulder_L'][1],b,.001)
    br=[q for q in R['body_stations']['rows']]; top=max(br,key=lambda q:q['top']); low=min((q for q in br if .3<q['x']<1.6),key=lambda q:q['bottom']); wid=max(br,key=lambda q:q['half_width'])
    t.near('highest place of the back = stations',top['top'],sz('highest place of the back')['value'],.002); t.near('lowest place of the belly = stations',low['bottom'],sz('lowest place')['value'],.002); t.near('greatest width = stations',2*wid['half_width'],sz('greatest width with')['value'],.002)
    p=A.plates[13]; a,b=num(sz('highest point of the animal')['value']); t.near('highest point, bone = plate 13',p['highest_point_bone'][2],a,.006); t.near('highest point, horn = plate 13',p['highest_point_with_horn'][2],b,.006); hi=max(q['highest_point_with_horn'][2] for q in A.plates.values()); t('no plate is higher than plate 13',hi==p['highest_point_with_horn'][2],hi)
    ang=lambda a,b,c: math.degrees(math.acos(float((J[a]-J[b])@(J[c]-J[b])/np.linalg.norm(J[a]-J[b])/np.linalg.norm(J[c]-J[b])))); t.near('knee, inside angle',ang('hip_L','knee_L','ankle_L'),165,1,'deg'); t.near('elbow, inside angle',ang('shoulder_L','elbow_L','wrist_L'),135,1,'deg')
    # 3 feet on the ground
    for k in('hind','fore'): z=A.limb[k]['z']; t('%s limb sections start on the ground'%k,z[0]==0 and all(np.diff(z)>0),z[0]); s=np.array(A.O['left_%s_sole'%k]['points'],float)/1000; bx=R['feet_on_the_ground'][k]['box_x_rear_x_front_y_inner_y_outer']; t.near('%s sole = its box'%k,float(np.abs(np.r_[s[:,0].min()-bx[0],s[:,0].max()-bx[1],s[:,1].min()-bx[2],s[:,1].max()-bx[3]]).max()),0,.002)
    for k in('hind','fore'):
        s=np.array(A.O['left_%s_sole'%k]['points'],float)/1000
        for h in R['feet_on_the_ground'][k]['hooves']: q=np.array(A.O['left_%s_hoof_%s'%(k,h)]['points'],float)/1000; t('%s hoof %s stands inside the sole or on its edge (3 mm)'%(k,h),(polydist(q,np.repeat(s[None],len(q),0)).max())<.003,'%.1f mm out'%(1000*polydist(q,np.repeat(s[None],len(q),0)).max()))
    s=np.array(A.O['left_hind_sole']['points'],float)/1000; f=np.array(A.O['left_fore_sole']['points'],float)/1000; mid=lambda s:(s.min(0)+s.max(0))/2; cx=(mid(f)-mid(s))[0]; c=R['masses']['centre_of_mass']['ahead_of_the_hip_joints_m']; sh=[1-(v-mid(s)[0])/cx for v in c]; t('share on the hind legs follows from the feet and the centre of mass',.61<=min(sh) and max(sh)<=.71,'%.2f to %.2f'%(min(sh),max(sh)))
    t('ankle and wrist stand over their feet',s[:,0].min()<J['ankle_L'][0]<s[:,0].max() and f[:,0].min()<J['wrist_L'][0]<f[:,0].max())
    # 4 left and right alike
    e=max(float(np.abs(J[k]-J[k[:-1]+'R']*[1,-1,1]).max()) for k in J if k.endswith('_L')); t('joints left and right alike',e<1e-6,'%.1g m'%e); sp=A.spikes; e=max(float(np.abs(np.array(sp['left '+k]['base'])-np.array(sp['right '+k]['base'])*[1,-1,1]).max()) for k in('front','rear')); t('spikes left and right alike',e<.002,'%.4f m'%e); t('plates alternate from side to side',all((A.plates[n]['side']=='right')==(n%2==1) and (A.plates[n]['base'][1]<0)==(n%2==1) for n in A.plates))
    # 5 volume and weight
    v=R['volume_and_mass']; w=v['weight_kg']; t('weight inside the published range',1560<=w<=2120,w); t('volume inside its range',v['range_m3'][0]<=v['volume_without_plates_and_spikes_m3']<=v['range_m3'][1],v['volume_without_plates_and_spikes_m3']); t('weight : volume between 850 and 1000 kg/m3',850<=w/v['volume_without_plates_and_spikes_m3']<=1000,'%.0f'%(w/v['volume_without_plates_and_spikes_m3'])); t.near('parts of the volume add up',sum(v['parts_m3'].values()),1.81,.01,'m3')
    m={q[0]:q[1] for q in R['masses']['rows']}; tot=sum(m[k] for k in m if not k.startswith(('each','plates')))+2*sum(m[k] for k in m if k.startswith('each')); t.near('masses of the parts add up',tot,R['masses']['total_kg'],.6,'kg'); t.near('total of the masses = weight',R['masses']['total_kg'],w,10,'kg'); q=R['training_model_tables']['masses']; f_=q.get('factor_to_1560'); s_=sum(r['mass_kg']*(2 if r['body'].startswith('each') else 1) for r in q['rows']); t.near('masses for the training model add up',s_,q['total_kg'],1.,'kg'); s_=sum(r['mass_at_1560_kg']*(2 if r['body'].startswith('each') else 1) for r in q['rows']); t.near('the same at 1,560 kg',s_,1560,1.,'kg')
    # 6 sections
    ok=all(q['top']>q['bottom'] and min(q['half_widths'])>=0 and len(q['half_widths'])==len(R['body_stations']['relative_heights']) and abs(max(q['half_widths'])-q['half_width'])<.004 for q in br); t('body stations: 39 rows, widths fit the relative heights and the greatest width',ok and len(br)==39 and all(np.diff([q['x'] for q in br])>0),len(br)); hs=R['head']['stations']['rows']; b0,h0=br[-1],hs[0]; t('head begins where the neck ends',abs(b0['x']-h0['x'])<.3,'%.2f, %.2f'%(b0['x'],h0['x'])); st=np.abs(np.diff([q['top'] for q in sorted(br+hs,key=lambda q:q['x'])])).max(); t('no jump of the upper line above 0.12 m between stations',st<.12,'%.3f'%st)
    # 7 plates on the skin
    bad=[]; bad2=[]; bad3=[]; al=[]
    for n,p in A.plates.items():
        q=A.plate(n,False); O=q['O']; P=A.lay(q,O); sd=A.body_sd(P); dep=p['depth_in_the_skin_mm']; g=np.arange(0,300,.5); mid=A.lay(q,np.c_[np.zeros(len(g)),g]); cr=g[np.argmax(A.body_sd(mid)>0)]; tl=g[np.argmax(mid[:,2]>np.array([A.section(x)[0] for x in mid[:,0]]))]
        if abs(tl-dep)>4 or abs(cr-p['depth_to_the_plain_section_mm'])>1 or not -1.5<=dep-cr<=20: bad.append((n,dep,tl,cr))
        low_=O[:,1]<.35*dep; share=(sd[low_]<0).mean() if low_.any() else 1; al.append(share); share<.60 and bad2.append((n,round(float(share),2)))
        k=O[:,1]>max(dep*2.2,.45*O[:,1].max()); (sd[k]<0).any() and bad3.append((n,int((sd[k]<0).sum())))
    t('19 plates, their depth to the line of the back (4 mm) and to the plain section (1 mm) = table',not bad and len(A.plates)==19,bad or ''); t('foot of every plate lies in the skin (60 per cent of its lowest edge or more; the rest is the horn flange)',not bad2,bad2 or 'least share %.2f'%min(al)); t('upper half of every plate stands free',not bad3,bad3 or '')
    for n in A.spikes: q=A.spike(n,True); ax,r=A.spike_axis(q); s1=A.body_sd(ax); i=np.argmax(s1>0); t('spike %s: base in the skin, rest free'%n,s1[0]<0 and (s1[i:]>0).all() and abs(q['y'][i]-A.spikes[n]['leaves_the_plain_section_mm'])<12 and q['y'][i]<A.spikes[n]['hidden_in_the_skin_mm'],'leaves the plain section after about %d mm, with the mound of skin after %.0f'%(A.spikes[n]['leaves_the_plain_section_mm'],A.spikes[n]['hidden_in_the_skin_mm']))
    t('spikes hang on the vertebrae below them',all(abs(A.C[q['vertebra']][0]-q['base'][0])<.03 for q in A.spikes.values()),[(n,round(A.C[q['vertebra']][0]-q['base'][0],3)) for n,q in A.spikes.items()]); w=max((abs(A.C[q['vertebra']][0]-A.lay(A.plate(n,False),[[0,0]])[0][0]),n) for n,q in A.plates.items()); t('every plate stands over its vertebra (0.12 m)',w[0]<.12,'plate %d %.3f m'%(w[1],w[0]))
    # 8 small rig
    G=R['small_rig']['rows']; bad=[]; L=R['joint_limits']['backbone_per_real_joint']; LL={k.split(',')[0]:v for k,v in L.items() if k!='columns'}
    for q in G:
        a,b=q['joint'].split('/'); e=float(np.linalg.norm((C[a]+C[b])/2-np.array(q['pivot'],float))); e>.002 and bad.append((q['body'],round(e,3)))
    t('25 pivots of the small rig lie between their two vertebrae (2 mm)',not bad and len(G)==25,bad or ''); tot={p:[sum(q[k] for q in G if q['part']==p) for k in('limit_sideways_deg','limit_up_deg','limit_down_deg')] for p in('neck','back','tail')}; full={p:[sum((r[1]-r[0]+1)*r[i] for r in LL[p]) for i in(2,3,4)] for p in LL}; t('limits of the small rig = sums of the real joints',all(abs(a-b)<.6 for p in tot for a,b in zip(tot[p],full[p])),'%s against %s'%(tot,full))
    V=R['starting_values']['limits']; bad=[q['body'] for q in G if V[q['body']]['pitch']!=[float(v) for v in q['kit_pitch']] or V[q['body']]['yaw']!=[float(v) for v in q['kit_yaw']]]; t('starting values = limits of the small rig',not bad,bad); ow=[ (n,p['rig_body']) for n,p in A.plates.items() if p['rig_body'] not in [q['body'] for q in G]+['trunk']]; t('every plate belongs to a body of the rig',not ow,ow)
    own={}; [own.setdefault(p['rig_body'],[]).append(n) for n,p in A.plates.items()]; txt={q['body']:sorted(int(v) for v in re.findall(r'\d+',q['carries'])) for q in G}; bad=[(b,own[b],txt.get(b)) for b in own if b!='trunk' and txt.get(b)!=sorted(own[b])]; t('plates carried by each body: rig table = plate table',not bad,bad)
    # 9 named poses
    ap=lambda T_,n,p: T_[n][0]@np.array(p,float)+T_[n][1]; worst=(0,''); lim=[]; nk={'neck':13,'tail':45}
    for q in R['named_poses']['rows']:
        a=pose_args(q); P=A.pose(**a); pl=q['places']; e=float(np.abs(ap(P,'skull',J['beak_tip_bone'])-pl['beak tip, bone']).max()); f_=float(np.abs(ap(P,'tail tip',(-2.885,0,1.527))-pl['tail tip']).max()); worst=max(worst,(e,q['key']+' beak'),(f_,q['key']+' tail'))
        for part in nk:
            for k in range(1,nk[part]+1):
                l,u=a[part](k); r=next(r for r in LL[part] if r[0]<=k<=r[1])
                if abs(l)>r[2]+1e-6 or u>r[3]+1e-6 or -u>r[4]+1e-6: lim.append((q['key'],part,k,l,u))
    t('places of beak and tail in the %d named poses follow from their angles (3 mm)'%len(R['named_poses']['rows']),worst[0]<.003,worst); t('named poses stay inside the limits of every real joint',not lim,lim[:4])
    for q in R['named_poses']['rows']:
        a=pose_args(q); s_=sum(abs(a['neck'](k)[0]) for k in range(1,14))/78+max(0,sum(a['neck'](k)[1] for k in range(1,14)))/28
        if s_>1.001: t('neck rule in '+q['key'],False,round(s_,2))
    t('neck rule (sideways / limit + up / limit at most 1) holds in all named poses',True)
    # 10 labels and shape of the file
    st_={'measured','estimated','chosen'}; ck={'confirmed','corrected','not checkable','rejected'}; n=[q['id'] for q in E['measurements'] if q['status'] not in st_ or q['check'] not in ck or not q.get('source')]; t('every measurement has a label, a source and the word of the checker',not n,n[:5]); t('names of the measurements are unique',len({q['id'] for q in E['measurements']})==len(E['measurements']),len(E['measurements'])); src={q['id'] for q in E['sources']} if 'id' in E['sources'][0] else {q['key'] for q in E['sources']}; use=set(); [use.update(re.findall(r'[A-Za-z][A-Za-z0-9_.-]+',q['source'])) for q in E['measurements']]; no=sorted(u for u in use if u not in src and u not in('movement.json',)); t('every source key of the measurements is in the list of sources',not no,no[:12])
    n=[k for k,q in E['outlines'].items() if q.get('check') not in ck]; t('every outline carries the word of the checker',not n,n[:5]); n=[k for k,q in R.items() if isinstance(q,dict) and 'check' not in q and k!='joints']; t('every block of the recommendation carries the word of the checker',not n,n)
    bad=[]
    def walk_(o,p):
        if isinstance(o,dict): [walk_(v,p+'/'+str(k)) for k,v in o.items()]
        elif isinstance(o,list): [walk_(v,p+'/%d'%i) for i,v in enumerate(o)]
        elif isinstance(o,float) and not math.isfinite(o): bad.append(p)
        elif o is None: none.append(p)
    none=[]; walk_(E,''); t('no number is infinite or missing (NaN)',not bad,bad[:5]); miss=[q['path'] for q in E['figures'] if not os.path.exists(q['path'])]; t('all %d listed figures exist'%len(E['figures']),not miss,miss[:6])
    store('static',t)
def bones(E):
    t=T(); A=Animal(E); import measure as Me; r=Me.cover(A); low=sorted(r.items(),key=lambda q:q[1]['nearest_to_the_skin_mm']); t('all %d bones lie inside the skin'%len(r),low[0][1]['nearest_to_the_skin_mm']>0,', '.join('%s %.1f mm'%(k,v['nearest_to_the_skin_mm']) for k,v in low[:6]))
    d=np.load(B+'standing_bones_checked.npz',allow_pickle=True); v,f,b=d['v'],d['f'],d['bone']; n=[str(q) for q in d['names']]; low_=[]; e=[]
    for k in('femur','shin','foot','humerus','forearm','hand','scapula'):
        P=[v[np.unique(f[b==n.index(k+'_'+s)])] for s in 'LR']; box=[np.r_[p.min(0),p.max(0)] for p in P]; m=np.r_[box[1][0],-box[1][4],box[1][2],box[1][3],-box[1][1],box[1][5]]; e.append((float(np.abs(box[0]-m).max()),k))
        if k in('foot','hand'): low_+=[(float(p[:,2].min()),k) for p in P]
    t('limb bones left and right alike (box, 3 mm)',max(e)[0]<.003,'%s %.4f m'%(max(e)[1],max(e)[0])); t('lowest bones of all four feet 5 to 30 mm above the ground',all(.004<=z<=.031 for z,_ in low_),', '.join('%s %.3f'%(k,z) for z,k in low_)); J={k:np.array(q,float) for k,q in A.R['joints'].items()}
    c=lambda k,s: v[np.unique(f[b==n.index(k+'_'+s)])]; p=c('femur','L'); t('hip joint lies in the head of the thigh bone',np.linalg.norm(p-J['hip_L'],axis=1).min()<.09,'nearest bone surface %.3f m'%np.linalg.norm(p-J['hip_L'],axis=1).min()); store('bones',t)
def poses(E,a,b):
    A=Animal(E); R=E['recommendation']; L=[]; N=lambda **k: limit_args(R,**k)
    for n,k in (('standing',{}),('neck left',dict(neck=(1,0))),('neck right',dict(neck=(-1,0))),('neck up',dict(neck=(0,1))),('neck down',dict(neck=(0,-1))),('neck half up, half left',dict(neck=(.5,.5))),('neck half up, half right',dict(neck=(-.5,.5))),('neck down and left',dict(neck=(1,-1))),('neck down and right',dict(neck=(-1,-1))),('neck and back left',dict(neck=(1,0),back=(1,0))),('neck and back right',dict(neck=(-1,0),back=(-1,0))),('neck and back up',dict(neck=(0,1),back=(0,1))),('neck and back down',dict(neck=(0,-1),back=(0,-1))),
                ('tail left',dict(tail=(1,0))),('tail right',dict(tail=(-1,0))),('tail up',dict(tail=(0,1))),('tail down',dict(tail=(0,-1))),('tail up and left',dict(tail=(1,1))),('tail up and right',dict(tail=(-1,1))),('tail down and left',dict(tail=(1,-1))),('tail down and right',dict(tail=(-1,-1)))): L.append((n,'full',N(**k))); L.append((n,'rig',{q:v for q,v in k.items()}))
    for q in R['named_poses']['rows']: L.append(('pose: '+q['key'],'full',pose_args(q)))
    done=json.load(open(OUT)).get('poses',[]) if a and os.path.exists(OUT) else []; Q={h:{n:A.plate(n,h) for n in A.plates} for h in(False,True)}; body={n:p['rig_body'] for n,p in A.plates.items()}; t0=time.time(); S={n:A.spike(n,True) for n in A.spikes}; sbody={n:q['rig_body'] for n,q in A.spikes.items()} if all('rig_body' in q for q in A.spikes.values()) else {n:'caudals_11' if 'front' in n else 'caudals_13' for n in A.spikes}
    for i,(n,kind,k) in enumerate(L[a:b],a):
        if time.time()-t0>44: print('stopped before number',i); break
        P=A.pose(**k) if kind=='full' else A.rig_pose(**k); key='v' if kind=='full' else 'body'; g=[]
        for h in Q:
            for m in Q[h]: Q[h][m]['body']=body[m]
            g.append(A.plate_gaps(P,h,key=key,Q=Q[h])[0])
        # spikes against the last plates and against each other: points on the axis with their radius
        sg=[]
        for s,q in S.items():
            ax,r=A.spike_axis(q,P[q['v'] if kind=='full' else sbody[s]]); 
            for m in(17,18,19):
                pl=Q[True][m]; Tm=P[pl['v'] if kind=='full' else body[m]]; Lc=((ax-Tm[1])@Tm[0]-pl['b'])*1000; x,y,z=Lc@pl['f'],Lc@pl['u'],Lc@pl['nr']; dd=polydist(np.c_[x,y],np.repeat(pl['O'][None],len(x),0)); zz=np.abs(z)-pl['th'](np.clip(y,0,None)); gap=np.where(dd<0,zz,np.hypot(dd,np.maximum(zz,0)))-r*1000; free=q['y']>q['skin']; sg.append((float(gap[free].min()),'%s spike and plate %d'%(s,m)))
        sg=min(sg); done.append(['%s%s'%(n,'' if kind=='full' else ', small rig'),g[0][0]>0 and g[1][0]>0 and sg[0]>0,'least gap: bone %.0f mm (plates %s), with horn %.0f mm (%s); spikes %.0f mm (%s)'%(g[0][0],g[0][1],g[1][0],g[1][1],sg[0],sg[1])]); print(i,done[-1],flush=True)
    o=json.load(open(OUT)) if os.path.exists(OUT) else {}; o['poses']=done; json.dump(o,open(OUT,'w'),indent=0); print('%d poses in all, done %d'%(len(L),len(done)))
def report():
    o=json.load(open(OUT)); bad=0
    for k,L in o.items():
        print('==',k,len(L),'tests,',sum(not q[1] for q in L),'fail')
        for q in L:
            if not q[1]: bad+=1; print('   FAIL',q[0],q[2])
    print('all tests pass' if not bad else '%d tests fail'%bad); return bad
if __name__=='__main__':
    c=sys.argv[1]
    if c=='report': sys.exit(1 if report() else 0)
    E=evidence(FILE)
    if c=='poses': poses(E,int(sys.argv[2]),int(sys.argv[3]))
    else: globals()[c](E)

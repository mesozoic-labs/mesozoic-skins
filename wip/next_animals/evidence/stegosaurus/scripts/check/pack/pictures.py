"""The pictures of the check, drawn from evidence.json alone over the bones of the scan. pictures.py <name> ..."""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack']
from draw import *
FIG=B+'figures/'; INK=(52,44,38); SOFT=(140,128,116); PAPER=(251,248,242)
def arrow(g,a,b,fill=INK,w=3,head=12):
    g.line([a,b],fill=fill,width=w); a,b=np.array(a,float),np.array(b,float); d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]])
    for p,s in((a,1),(b,-1)): g.polygon([tuple(p),tuple(p+s*d*head+n*head*.38),tuple(p+s*d*head-n*head*.38)],fill=fill)
def animal(A,step,h=.009,blend_=.014): P,f,n=soft_skin(A,h,blend_); return dict(skin=mesh_points(P,f,n,step),hooves=hooves(A,step),plates=plates(A,step),spikes=spikes(A,step))
def three_views(E):
    """for a layperson: side, front, above at one scale"""
    A=Animal(E); K=300; P=Picture(2560,1620,K,bg=PAPER); st=P.step(); an=animal(A,st); bones=Bones().points(st); at=dict(side=(975,985),front=(2170,985),top=(975,1375)); R=E['recommendation']
    P.rgb[985*P.ss:988*P.ss,60*P.ss:2500*P.ss]=(214,205,190)
    for v in('side','front','top'):
        P.layer(v,[(*bones,BONE)],at[v],step=st); P.layer(v,[(*an['skin'],SKIN),(*an['hooves'],HOOF),(*an['plates'],PLATE),(*an['spikes'],SPIKE)],at[v],alpha=.55,edge=INK,step=st,flat=.42)
    im=P.done(); g=ImageDraw.Draw(im); L=R['size']['rows']; pl={q['number']:q for q in R['plates']['rows']}; top=pl[13]['highest_point_with_horn']; x0,x1=-2.885,2.815
    text(g,(70,70),'Stegosaurus stenops',54,INK,'lm',True); text(g,(70,128),'The bones are scanned from one skeleton; a few are replicas. Skin, muscle, horn and the places of the plates are reconstructed.',30,(98,86,76),'lm')
    for v,t,x,y in(('side','From the side',70,212),('front','From the front',at['front'][0],212),('top','From above',70,1130)): text(g,(x,y),t,36,INK,'mm' if v=='front' else 'lm',True)
    a,b=at['side'][0]+x0*K,at['side'][0]+x1*K; y=1040; arrow(g,(a,y),(b,y)); t='%.1f metres long'%(x1-x0); w=g.textlength(t,font=font(34)); g.rectangle([(a+b)/2-w/2-16,y-24,(a+b)/2+w/2+16,y+24],fill=PAPER); text(g,((a+b)/2,y),t,34,INK,'mm')
    x=2425; y0=985; y1=985-top[2]*K; g.line([(at['front'][0]+top[1]*K+14,y1),(x+14,y1)],fill=SOFT,width=2); arrow(g,(x,y0-3),(x,y1)); t='%.1f m'%top[2]; w=g.textlength(t,font=font(34)); g.rectangle([x-w/2-6,(y0+y1)/2-26,x+w/2+6,(y0+y1)/2+26],fill=PAPER); text(g,(x,(y0+y1)/2),t,34,INK,'mm')
    hz=R['joints']['hip_L'][2]; x=at['side'][0]-.62*K; arrow(g,(x,y0-3),(x,y0-hz*K)); g.line([(x-10,y0-hz*K),(at['side'][0],y0-hz*K)],fill=INK,width=2); text(g,(x-16,y0-95),'hips %.1f m'%hz,34,INK,'rm')
    sx,sy=2020,1470; g.rectangle([sx,sy,sx+K,sy+14],fill=INK); text(g,(sx+K/2,sy+46),'1 metre',36,INK,'mm',True)
    text(g,(at['front'][0],1180),'about %.1f tonnes'%(R['volume_and_mass']['weight_kg']/1000),36,INK,'mm'); text(g,(at['front'][0],1230),'as heavy as a car',30,(98,86,76),'mm')
    im.save(FIG+'checked_animal_three_views.png'); return im
RED,BLUE,GREEN,VIOLET=(196,52,40),(28,92,170),(24,124,84),(124,60,150)
def poly(g,P,pts,at,fill,w=3,close=True,dash=None):
    q=[P.to(at,*p) for p in pts]; q=q+[q[0]] if close else q
    if dash:
        q=np.array(q); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n=int(s[-1]//dash)
        for i in range(0,n,2): a=np.linspace(i*dash,min((i+1)*dash,s[-1]),4); g.line([(np.interp(u,s,q[:,0]),np.interp(u,s,q[:,1])) for u in a],fill=fill,width=w)
    else: g.line(q,fill=fill,width=w,joint='curve')
def tag(g,xy,t,size,fill=INK,anchor='mm',bold=False,bg=PAPER,pad=4):
    b=g.textbbox(xy,t,font=font(size,bold),anchor=anchor); g.rectangle([b[0]-pad,b[1]-pad,b[2]+pad,b[3]+pad],fill=bg); text(g,xy,t,size,fill,anchor,bold)
def dot(g,xy,r,fill,ring=(255,255,255)): g.ellipse([xy[0]-r-2,xy[1]-r-2,xy[0]+r+2,xy[1]+r+2],fill=ring); g.ellipse([xy[0]-r,xy[1]-r,xy[0]+r,xy[1]+r],fill=fill)
def proj(v,p): return {'side':(p[0],p[2]),'top':(p[0],p[1]),'front':(p[1],p[2])}[v]
def grid(g,P,at,xs,zs,size=20,lab=True):
    for x in xs: a,b=P.to(at,x,zs[0]),P.to(at,x,zs[-1]); g.line([a,b],fill=(224,217,205),width=1); lab and text(g,(a[0],a[1]+18),'%g'%x,size,SOFT,'mm')
    for z in zs: a,b=P.to(at,xs[0],z),P.to(at,xs[-1],z); g.line([a,b],fill=(224,217,205),width=1); lab and text(g,(a[0]-10,a[1]),'%g'%z,size,SOFT,'rm')
def control_side(E):
    A=Animal(E); R=E['recommendation']; K=440; P=Picture(2800,1240,K,bg=PAPER); at=(1395,1150); st=.0025; im=Image.new('RGB',(P.W,P.H),PAPER); g=ImageDraw.Draw(im); grid(g,P,at,np.arange(-3,3.01,.5),np.arange(0,2.51,.5)); P.rgb=np.asarray(im.resize((P.W*P.ss,P.H*P.ss),Image.BILINEAR),np.float32).copy()
    an=(body(A,.0035),limbs(A,.0035)); P.layer('side',[(*q,(226,200,170)) for q in an],at,alpha=.55,step=.0035); P.layer('side',[(*Bones().points(st),(228,216,190))],at,step=st,edge=(120,104,86),jump=.05); P.layer('side',[(*plates(A,st),(214,160,96)),(*spikes(A,st),(150,120,96))],at,alpha=.42,step=st); im=P.done(); g=ImageDraw.Draw(im)
    rows=R['body_stations']['rows']; hd=R['head']['stations']['rows']; q=sorted([(r['x'],r['bottom'],r['top']) for r in rows+hd]); poly(g,P,[(a,c) for a,b,c in q]+[(a,b) for a,b,c in q[::-1]],at,RED,3)
    for a,b,c in q: g.line([P.to(at,a,b),P.to(at,a,c)],fill=(226,150,140),width=1); u=P.to(at,a,b); g.ellipse([u[0]-3,u[1]-3,u[0]+3,u[1]+3],fill=RED); u=P.to(at,a,c); g.ellipse([u[0]-3,u[1]-3,u[0]+3,u[1]+3],fill=RED)
    for k in('hind','fore'):
        z=np.linspace(0,A.limb[k]['z'][-1],80); L=A.limb_poly(k,z)[...,0]; poly(g,P,list(zip(L.max(1),z))+list(zip(L.min(1),z))[::-1],at,RED,2)
    for n in A.plates:
        for horn,c,d in((True,(176,112,30),None),(False,BLUE,9)):
            t=A.plate(n,horn); W=A.lay(t,t['O']); poly(g,P,W[:,[0,2]],at,c,3 if horn else 2,dash=d)
        c=A.plates[n]['highest_point_with_horn']; tag(g,P.to(at,c[0],c[2]+(.04 if n>6 else .032)),str(n),26 if n>6 else 20,(150,92,20),bold=True,pad=1)
    for nm in A.spikes:
        if 'right' in nm:
            for horn,c in((True,(176,112,30)),(False,BLUE)): t=A.spike(nm,horn); ax,r=A.spike_axis(t); nn=np.array([-t['d'][2],t['d'][0]]); nn/=np.linalg.norm(nn); poly(g,P,list(ax[:,[0,2]]+r[:,None]*nn)+list(ax[:,[0,2]]-r[:,None]*nn)[::-1],at,c,2)
    J=R['joints']; name=dict(hip_L='hip',knee_L='knee',ankle_L='ankle',shoulder_L='shoulder',elbow_L='elbow',wrist_L='wrist')
    for ch in(('hip_L','knee_L','ankle_L','toe_middle_L'),('shoulder_L','elbow_L','wrist_L')):
        pts=[proj('side',J[k]) for k in ch if k in J]; poly(g,P,pts,at,GREEN,4,close=False)
        for k in ch:
            if k in J and k in name: u=P.to(at,*proj('side',J[k])); dot(g,u,8,GREEN); tag(g,(u[0]+16,u[1]),'%s %.2f'%(name[k],J[k][2]),22,GREEN,'lm',True,pad=2)
    for q in R['small_rig']['rows']: u=P.to(at,q['pivot'][0],q['pivot'][2]); dot(g,u,6,VIOLET)
    e=R['face']['eye']['ball_centre_world']; u=P.to(at,e[0],e[2]); r=.025*K; g.ellipse([u[0]-r,u[1]-r,u[0]+r,u[1]+r],outline=INK,width=3); u=P.to(at,*proj('side',J['beak_tip_bone'])); dot(g,u,5,RED)
    tag(g,(40,46),'Side view from evidence.json alone, over the scanned bones',34,INK,'lm',True)
    for i,(c,t) in enumerate(((RED,'skin: stations and leg sections'),((176,112,30),'plates and spikes with horn'),(BLUE,'their bone'),(GREEN,'joints of the legs, height in metres'),(VIOLET,'joints of the small rig'))): y=92+i*34; g.rectangle([44,y-7,74,y+7],fill=c); text(g,(86,y),t,24,INK,'lm')
    text(g,(P.W-30,P.H-30),'grid 0.5 m, x from the hip joints',22,SOFT,'rm'); im.save(FIG+'chk_control_side.png')
def control_top(E):
    A=Animal(E); R=E['recommendation']; K=440; P=Picture(2800,960,K,bg=PAPER); at=(1395,500); st=.0025; im=Image.new('RGB',(P.W,P.H),PAPER); g=ImageDraw.Draw(im); grid(g,P,at,np.arange(-3,3.01,.5),np.arange(-.75,.76,.25)); P.rgb=np.asarray(im.resize((P.W*P.ss,P.H*P.ss),Image.BILINEAR),np.float32).copy()
    P.layer('top',[(*body(A,.0035),(226,200,170)),(*limbs(A,.0035),(226,200,170))],at,alpha=.55,step=.0035); P.layer('top',[(*Bones().points(st),(228,216,190))],at,step=st,edge=(120,104,86),jump=.05); P.layer('top',[(*plates(A,st),(214,160,96)),(*spikes(A,st),(150,120,96))],at,alpha=.6,step=st,edge=(150,92,20),jump=9); im=P.done(); g=ImageDraw.Draw(im)
    q=sorted([(r['x'],r['half_width']) for r in R['body_stations']['rows']+R['head']['stations']['rows']]); poly(g,P,[(a,w) for a,w in q]+[(a,-w) for a,w in q[::-1]],at,RED,3)
    for a,w in q: g.line([P.to(at,a,-w),P.to(at,a,w)],fill=(226,150,140),width=1)
    for k in('hind','fore'):
        for m in(1,-1): O=np.array(A.O['left_%s_sole'%k]['points'],float)/1000*(1,m); poly(g,P,O,at,GREEN,3)
        for sd,h,_ in hoof_list(A):
            if sd==k:
                for m in(1,-1): poly(g,P,np.array(A.O['left_%s_hoof_%s'%(k,h)]['points'],float)/1000*(1,m),at,INK,2)
    J=R['joints']
    for ch in(('hip','knee','ankle'),('shoulder','elbow','wrist')):
        for s_ in('L','R'):
            pts=[J.get(k+'_'+s_) or [J[k+'_L'][0],-J[k+'_L'][1],J[k+'_L'][2]] for k in ch]; poly(g,P,[(p[0],p[1]) for p in pts],at,GREEN,4,close=False); [dot(g,P.to(at,p[0],p[1]),6,GREEN) for p in pts]
    for q_ in R['small_rig']['rows']: dot(g,P.to(at,q_['pivot'][0],0),5,VIOLET)
    for n in A.plates: t=A.plate(n,True); c=A.lay(t,np.array([[t['O'][:,0].mean(),t['O'][:,1].max()]]))[0]; tag(g,P.to(at,c[0],c[1]+(.055 if c[1]>0 else -.055)),str(n),22,(150,92,20),bold=True,pad=1)
    text(g,(40,40),'Top view, left side of the animal up',34,INK,'lm',True)
    for i,(c,t) in enumerate(((RED,'greatest half width of each station'),((176,112,30),'plates and spikes with horn'),(GREEN,'joints of the legs, soles, hooves (black)'))): y=84+i*32; g.rectangle([44,y-7,74,y+7],fill=c); text(g,(86,y),t,24,INK,'lm')
    text(g,(P.W-30,P.H-24),'grid 0.5 x 0.25 m',22,SOFT,'rm'); im.save(FIG+'chk_control_top.png')
def control_front(E):
    A=Animal(E); R=E['recommendation']; K=640; P=Picture(2560,1740,K,bg=PAPER); st=.002; im=Image.new('RGB',(P.W,P.H),PAPER); g=ImageDraw.Draw(im); a1,a2=(660,1660),(1900,1660)
    for at in(a1,a2): grid(g,P,at,np.arange(-.75,.76,.25),np.arange(0,2.51,.25))
    P.rgb=np.asarray(im.resize((P.W*P.ss,P.H*P.ss),Image.BILINEAR),np.float32).copy(); bn=Bones(); front=lambda n: True; pl=plates(A,st); sp=spikes(A,st)
    P.layer('front',[(*body(A,.0025),(226,200,170)),(*limbs(A,.0025),(226,200,170))],a1,alpha=.5,step=.0025); P.layer('front',[(*bn.points(st),(228,216,190))],a1,step=st,edge=(120,104,86),jump=.05); P.layer('front',[(*pl,(214,160,96)),(*sp,(150,120,96))],a1,alpha=.5,step=st,edge=(150,92,20),jump=.03)
    keep=lambda n: n in('hip_block',) or n.startswith(('femur','shin','foot')); P.layer('front',[(*bn.points(st,keep),(228,216,190))],a2,step=st,edge=(120,104,86),jump=.05); im=P.done(); g=ImageDraw.Draw(im)
    def sec(x,c,at,w=3):
        t,b,W=A.section(x); z=b+UF*(t-b); poly(g,P,list(zip(W,z))+list(zip(-W[::-1],z[::-1])),at,c,w)
    for x,c in((1.25,BLUE),(.95,GREEN),(.5,RED)): sec(x,c,a1)
    for x,c in((-1.0,VIOLET),(-.32,BLUE),(.05,GREEN),(.5,RED)): sec(x,c,a2)
    J=R['joints']
    for at,chs in((a1,(('shoulder','elbow','wrist'),)),(a2,(('hip','knee','ankle'),))):
        for ch in chs:
            for m in(1,-1):
                pts=[(J[k+'_L'][1]*m,J[k+'_L'][2]) for k in ch]; poly(g,P,pts,at,INK,4,close=False); [dot(g,P.to(at,*p),8,INK) for p in pts]
    for at,k in((a1,'fore'),(a2,'hind')):
        z=np.linspace(0,A.limb[k]['z'][-1],70); L=A.limb_poly(k,z)[...,1]
        for m in(1,-1): poly(g,P,list(zip(m*L.max(1),z))+list(zip(m*L.min(1),z))[::-1],at,(150,120,100),2)
    tag(g,(40,46),'Front view (left side of the animal on the right)',34,INK,'lm',True,pad=12); tag(g,(1340,46),'Hips and hind legs from the front',34,INK,'lm',True,pad=12)
    for i,(c,t) in enumerate(((RED,'skin 0.50 m ahead of the hip joints'),(GREEN,'0.95 m ahead'),(BLUE,'1.25 m ahead, shoulders'))): y=92+i*34; g.rectangle([44,y-7,74,y+7],fill=c); text(g,(86,y),t,24,INK,'lm')
    for i,(c,t) in enumerate(((RED,'skin 0.50 m ahead of the hip joints: shelf'),(GREEN,'0.05 m ahead'),(BLUE,'0.32 m behind'),(VIOLET,'1.0 m behind, tail'))): y=92+i*34; g.rectangle([1344,y-7,1374,y+7],fill=c); text(g,(1386,y),t,24,INK,'lm')
    text(g,(P.W-30,P.H-30),'grid 0.25 m',22,SOFT,'rm'); im.save(FIG+'chk_control_front.png')
def moved(A,rest,T,part):
    """clouds of the resting animal (dict body, plates, spikes per number) carried into a pose; part: 'tail', 'neck' or None"""
    f=blend(A,T); P,N=rest['body']; k=np.ones(len(P),bool) if part is None else (P[:,0]<-.2 if part=='tail' else P[:,0]>1.5); out={'body':f(P[k],N[k])}
    for w in('plates','spikes'):
        L=[]
        for n,(p,m) in rest[w].items():
            q=(A.plates if w=='plates' else A.spikes)[n]; x=A.C[q['vertebra']][0]
            if part=='tail' and x>-.2 or part=='neck' and x<1.45: continue
            R_,t=T[q['vertebra']]; L.append((p@R_.T+t,m@R_.T))
        out[w]=(np.concatenate([a for a,_ in L]),np.concatenate([b for _,b in L])) if L else None
    return out
def rest_clouds(A,st):
    r={'body':body(A,st),'plates':{},'spikes':{}}; a,b=A.plates,A.spikes
    for n in a: A.plates={n:a[n]}; r['plates'][n]=plates(A,st)
    for n in b: A.spikes={n:b[n]}; r['spikes'][n]=spikes(A,st)
    A.plates,A.spikes=a,b; return r
def limits(E):
    """neck and tail at the limits, from evidence.json alone"""
    A=Animal(E); R=E['recommendation']; K=300; P=Picture(2140,2360,K,bg=PAPER); st=P.step(); at1,at2=(1040,1080),(1040,1800); H=limit_args; rest=rest_clouds(A,st); L=limbs(A,st)
    im=Image.new('RGB',(P.W,P.H),PAPER); g=ImageDraw.Draw(im); grid(g,P,at1,np.arange(-3,3.01,.5),np.arange(0,3.26,.5)); grid(g,P,at2,np.arange(-3,3.01,.5),np.arange(-1.5,1.51,.5)); P.rgb=np.asarray(im.resize((P.W*P.ss,P.H*P.ss),Image.BILINEAR),np.float32).copy()
    named={q['key']:q for q in R['named_poses']['rows']}; G,TB,TR=(214,204,190),(120,164,214),(222,140,110)
    def add(v,at,T,c,alpha,part=None):
        m=moved(A,rest,T,part); cl=[(*m['body'],c)]
        if m['plates'] is not None: cl.append((*m['plates'],tuple(int(q*.8) for q in c)))
        if m['spikes'] is not None: cl.append((*m['spikes'],tuple(int(q*.6) for q in c)))
        if part is None: cl.append((*L,c))
        P.layer(v,cl,at,alpha=alpha,edge=tuple(int(q*.45) for q in c))
    for a,p in((dict(tail=(0,1)),'tail'),(dict(tail=(0,-1)),'tail'),(dict(neck=(0,1),skull=(0,15)),'neck'),(dict(neck=(0,-1)),'neck')): add('side',at1,A.pose(**H(R,**a)),TB,.6,p)
    add('side',at1,A.pose(),G,.85)
    for a,p in((dict(tail=(1,0)),'tail'),(dict(tail=(-1,0)),'tail'),(dict(neck=(1,0),skull=(20,0)),'neck'),(dict(neck=(-1,0),skull=(-20,0)),'neck')): add('top',at2,A.pose(**H(R,**a)),TB,.6,p)
    q=pose_args(named['striking']); q['trunk']=0; add('top',at2,A.pose(**q),TR,.75,'tail'); add('top',at2,A.pose(),G,.85)
    im=P.done(); g=ImageDraw.Draw(im); t=R['small_rig']['totals']; text(g,(40,44),'Neck and tail at their limits, drawn from evidence.json alone',36,INK,'lm',True); st_=named['striking']['sums_deg']['tail to the left']
    for i,(c,q) in enumerate(((G,'standing'),(TB,'at the limits'),(TR,'tail raised to strike: %.0f of %.1f degrees'%(st_,t['tail']['sideways each way'])))): x=(44,250,500)[i]; g.rectangle([x,84,x+30,100],fill=c); text(g,(x+42,92),q,26,INK,'lm')
    tag(g,(44,150),'From the side',32,INK,'lm',True); tag(g,(44,1210),'From above',32,INK,'lm',True)
    for v,at,x,z,txt in(('side',at1,-1.35,3.0,'tail up %.0f degrees'%t['tail']['up']),('side',at1,-2.74,.12,'tail down %.0f'%t['tail']['down']),('side',at1,2.3,1.95,'neck up %.0f, head up 15'%t['neck']['up']),('side',at1,2.74,.42,'neck down %.0f'%t['neck']['down']),('top',at2,-2.45,1.62,'tail %.1f to each side'%t['tail']['sideways each way']),('top',at2,2.15,1.62,'neck %.0f and head 20 to each side'%t['neck']['sideways each way'])): tag(g,P.to(at,x,z),txt,26,INK,'mm')
    im.save(FIG+'chk_control_limits.png')
def model_cloud(st):
    """visible surfaces of the training model in the axes of this pack, points with normals"""
    import mujoco; from compare import MODEL
    m=mujoco.MjModel.from_xml_path(MODEL+'/model.xml'); d=mujoco.MjData(m); mujoco.mj_forward(m,d); T=[]
    for i in range(m.nskin): a,n=m.skin_vertadr[i],m.skin_vertnum[i]; f0,k=m.skin_faceadr[i],m.skin_facenum[i]; T.append(m.skin_vert[a:a+n][m.skin_face[f0:f0+k]])
    for i in range(m.ngeom):
        if m.geom_type[i]==mujoco.mjtGeom.mjGEOM_MESH: q=m.geom_dataid[i]; a,n=m.mesh_vertadr[q],m.mesh_vertnum[q]; f0,k=m.mesh_faceadr[q],m.mesh_facenum[q]; V=m.mesh_vert[a:a+n]@d.geom_xmat[i].reshape(3,3).T+d.geom_xpos[i]; T.append(V[m.mesh_face[f0:f0+k]])
    p,n=tri_points(np.concatenate(T).astype(float),st); return p+[.62,0,0],n
def feet(E):
    """soles and hooves of the left feet from evidence.json over the bones of the left foot and hand, seen from above"""
    A=Animal(E); R=E['recommendation']; F=R['feet_on_the_ground']; K=1900; P=Picture(2000,1060,K,bg=PAPER); st=P.step(); im=Image.new('RGB',(P.W,P.H),PAPER); g=ImageDraw.Draw(im); bn=Bones(); at={'hind':(560,1070),'fore':(-900,1070)}; gx={'hind':np.arange(-.20,.151,.05),'fore':np.arange(1.10,1.401,.05)}; gy=np.arange(.10,.451,.05)
    for k in at:
        for x in gx[k]: a,b=P.to(at[k],x,gy[0]),P.to(at[k],x,gy[-1]); g.line([a,b],fill=(224,217,205),width=1); text(g,(a[0],a[1]+20),'%.2f'%x,20,SOFT,'mm')
        for y in gy: a,b=P.to(at[k],gx[k][0],y),P.to(at[k],gx[k][-1],y); g.line([a,b],fill=(224,217,205),width=1); text(g,(a[0]-10,a[1]),'%.2f'%y,20,SOFT,'rm')
    P.rgb=np.asarray(im.resize((P.W*P.ss,P.H*P.ss),Image.BILINEAR),np.float32).copy()
    for k,n in(('hind','foot_L'),('fore','hand_L')): P.layer('top',[(*bn.points(st,lambda q:q==n),(228,216,190))],at[k],edge=(120,104,86),jump=.004)
    im=P.done(); g=ImageDraw.Draw(im)
    for k in at:
        poly(g,P,np.array(A.O['left_%s_sole'%k]['points'],float)/1000,at[k],GREEN,5)
        for sd,h,ht in hoof_list(A):
            if sd==k: O=np.array(A.O['left_%s_hoof_%s'%(k,h)]['points'],float)/1000; poly(g,P,O,at[k],INK,4); c=P.to(at[k],*O.mean(0)); tag(g,c,h,26,INK,'mm',True)
    text(g,(40,46),'Left feet from above, over the bones of the scan',34,INK,'lm',True); text(g,(40,92),'green: sole on the ground; black: hooves; front to the right, outer side up; metres',26,(98,86,76),'lm')
    for k,x,t in(('hind',180,'hind foot %d x %d mm, turned %d degrees outward'),('fore',1190,'fore foot %d x %d mm, turned %d degrees outward')): text(g,(x,150),t%(F[k]['length_mm'],F[k]['width_mm'],F[k].get('turned_outward_deg',20)),28,INK,'lm',True)
    im.save(FIG+'chk_feet_final.png')
def model_against(E):
    """training model of the main project over the recommended animal"""
    A=Animal(E); R=E['recommendation']; K=400; P=Picture(2660,1890,K,bg=PAPER); at1,at2=(1330,1290),(1330,1625); st=P.step(); im=Image.new('RGB',(P.W,P.H),PAPER); g=ImageDraw.Draw(im); grid(g,P,at1,np.arange(-3,3.01,.5),np.arange(0,2.76,.5)); grid(g,P,at2,np.arange(-3,3.01,.5),np.arange(-.5,.51,.5)); P.rgb=np.asarray(im.resize((P.W*P.ss,P.H*P.ss),Image.BILINEAR),np.float32).copy()
    M=model_cloud(st); an=[(*body(A,st),(150,186,222)),(*limbs(A,st),(150,186,222)),(*plates(A,st),(96,146,200)),(*spikes(A,st),(70,112,168))]
    for v,at in(('side',at1),('top',at2)): P.layer(v,an,at,alpha=.85,edge=(20,60,120),flat=.6); P.layer(v,[(*M,(240,150,70))],at,alpha=.42,edge=(200,70,10),flat=.7,jump=9,rim=2)
    im=P.done(); g=ImageDraw.Draw(im); tag(g,(40,46),'The training model against the evidence',36,INK,'lm',True,pad=10)
    for i,(c,t) in enumerate((((96,146,200),'recommended animal of this pack'),((236,140,70),'present training model, hip joints at the same place'))): x=(44,580)[i]; g.rectangle([x,86,x+30,106],fill=c); tag(g,(x+44,96),t,28,INK,'lm')
    im.save(FIG+'chk_model_against_evidence.png')
if __name__=='__main__':
    t=time.time(); E=evidence()
    for n in sys.argv[1:]: globals()[n](E); print(n,'%.1f s'%(time.time()-t))

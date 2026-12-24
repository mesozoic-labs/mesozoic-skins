# builds the corrected tables (work_check/fixed.json) and the corrected bones (standing_bones_checked.npz)
import sys,copy; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
from body import *
from scipy.ndimage import gaussian_filter1d
s,r,o=load(); r=copy.deepcopy(r); K=Skin(r,o,'outline')
z=np.load(B+'standing_bones_sophie.npz',allow_pickle=True); v=z['v'].astype(float).copy(); f=z['f']; b=z['bone']; names=[str(n) for n in z['names']]
ix=lambda n: np.unique(f[b==names.index(n)]); J={j['name']:np.array(j['position']) for j in r['joints']}; sh=J['shoulder joint'] if 'shoulder joint' in J else np.array([1.34,.28,.842])
log=[]
# 1 shoulder blades: turn the upper end inward about the shoulder joint (axis = along the body)
A=np.radians(8.0)
for n,sg in (('scapula_L',1),('scapula_R',-1)):
    i=ix(n); P=v[i]; y=P[:,1]*sg-sh[1]; zz=P[:,2]-sh[2]; v[i,1]=sg*(sh[1]+y*np.cos(A)-zz*np.sin(A)); v[i,2]=sh[2]+y*np.sin(A)+zz*np.cos(A)
S=v[ix('scapula_L')]; k=np.argmax(S[:,2]); log.append('blade upper end now %s'%S[k].round(3))
# 2 wider skin over the blades: new stations 1.02 and 1.18, changed 0.95..1.25
def newW(x):
    j=np.clip(np.searchsorted(K.x,x)-1,0,len(K.x)-2); t=(x-K.x[j])/(K.x[j+1]-K.x[j]); return K.W[j]*(1-t)+K.W[j+1]*t, K.top[j]*(1-t)+K.top[j+1]*t, K.bot[j]*(1-t)+K.bot[j+1]*t
xs=sorted(set([round(q,3) for q in K.x])|{1.02,1.18}); st=[]; Wn=[]
for x in xs:
    W,t,bo=newW(x); W=W.copy(); zz=bo+U*(t-bo)
    if .9<x<1.45:
        m=np.abs(S[:,0]-x)<.045; need=np.zeros_like(W)
        if m.any():
            for zc in np.arange(.9,1.62,.01):
                q=S[m&(np.abs(S[:,2]-zc)<.02)]
                if len(q): need=np.maximum(need,np.where(np.abs(zz-zc)<.012,q[:,1].max()+.018,0))
        # smooth envelope, not above the back line: the last 90 mm under the ridge keep a rounded shoulder
        need=np.where(need>0,need,0); e=np.maximum(W,need); g=gaussian_filter1d(e,4,mode='nearest'); g=np.maximum(g,need*(need>0)); g=gaussian_filter1d(g,1.5,mode='nearest'); W=np.where(U>.35,np.maximum(W,g),W); W[-1]=K.W[0][-1]*0
        cap=np.sqrt(np.clip((t-zz),0,None)/.10)*.36; W=np.where(t-zz<.09,np.minimum(W,np.maximum(cap,newW(x)[0])),W)
    if .30<x<.56: W=W+.007*np.exp(-((zz-1.53)/.05)**2)*np.where(W>.3,1,0)   # 7 mm more over the front corner of the hip blade
    if 1.2<x<1.65:   # breast: coracoids (lower front of the shoulder girdle) 15 mm under the skin
        m=(np.abs(S[:,0]-x)<.06)&(S[:,2]<1.0); need=np.zeros_like(W)
        for zc in np.arange(bo+.005,1.0,.01):
            q=S[m&(np.abs(S[:,2]-zc)<.02)]
            if len(q): need=np.maximum(need,np.where(np.abs(zz-zc)<.012,q[:,1].max()+.015,0))
        if need.max()>0:
            e=np.maximum(W,need); g=gaussian_filter1d(e,3,mode='nearest'); W=np.where(U<.45,np.maximum(W,np.maximum(g,need)),W); W[0]=0; W[1]=max(W[1],.6*W[4]); W[2]=max(W[2],.8*W[4])
    st.append((x,t,bo)); Wn.append(W)
Wn=np.array(Wn)
# 3 tail root and spikes: a little more flesh at the foot of the spikes (chosen)
stations=[]; outl={}
old={round(q['x'],2):q for q in r['body_stations']}
for (x,t,bo),W in zip(st,Wn):
    zz=bo+U*(t-bo); i=int(np.argmax(W)); area=2*np.trapezoid(W,zz); q=copy.deepcopy(old.get(round(x,2),min(r['body_stations'],key=lambda a:abs(a['x']-x))))
    ch=round(x,2) not in old or area-q['area_m2']>.0008 or .30<x<.56; hw=float(W.max())
    if ch: q.update(x=round(float(x),3),top=round(float(t),3),bottom=round(float(bo),3),half_width=round(hw,3),widest_at_z=round(float(zz[i]),3),area_m2=round(float(area),4),fill=round(float(area/(2*hw*(t-bo))),2),status='estimated',reason=('checker: 7 mm more cover over the front corner of the hip blade' if x<.6 else '')+('' if x<.6 else 'checker: widened over the shoulder girdle (blade above, coracoid at the breast), which stood outside the first skin; blade turned 8 degrees inward, 15 to 18 mm of skin and muscle over it'))
    if ch and q['with_legs']<q['half_width']: q['with_legs']=q['half_width']
    stations.append(q)
    if ch:
        yy=np.r_[W,-W[::-1]]*1000; zq=np.r_[zz,zz[::-1]]*1000; per=np.r_[0,np.cumsum(np.hypot(np.diff(yy),np.diff(zq)))]; g=np.linspace(0,per[-1],80); outl['section_skin_x%+.2f'%x]=np.c_[np.interp(g,per,yy),np.interp(g,per,zq)].round(1).tolist()
r['body_stations']=stations; log.append('changed or new sections: '+', '.join(outl))
o2=dict(o); 
for k,p in outl.items(): o2[k]=dict(source='checker',figure='computed',scale='metres of the pose',points=p,status='estimated',note='y (animal left positive) and height z in mm; checked section over the shoulder blades')
K2=Skin(r,o2,'outline')
# 4 ribs: bend the lower ends in until 20 mm (or 12 mm at the very edge) lie over them
for n in names:
    if not ((n.startswith('rib_D')) or n=='D6_and_rib_R'): continue
    i=ix(n); P=v[i].copy(); sg=np.sign(np.median(P[:,1])) if n.startswith('rib') else -1; 
    d,t,bb,w=K2.body_out(P); 
    if n=='D6_and_rib_R': m=P[:,1]<-.10
    else: m=np.ones(len(P),bool)
    # distance down the rib from its head
    z0=P[m][:,2].max(); s1=np.clip((z0-P[:,2]),0,None); L=s1[m].max(); worst=(d+.020)
    if worst[m].max()<=0: continue
    # bend: y inward by c*(s/L)^p, smallest c for each p, keep the smoothest that works
    best=None
    for p in (1.5,2,2.5,3):
        g=(s1/L)**p; lo=0
        for c in np.arange(0,.40,.004):
            Q=P.copy(); Q[m,1]-=sg*c*g[m]; dd=K2.body_out(Q)[0][m]; low=Q[m][:,2]
            if (dd+.018).max()<=0: best=(c,p); break
        if best: break
    if best is None: log.append('%s could not be bent in'%n); continue
    c,p=best; v[i[m],1]=P[m,1]-sg*c*(s1[m]/L)**p; log.append('%s lower end moved in by %.0f mm (power %.1f)'%(n,c*1000,p))
# 5 limb slices
H=r['limb_slices']['hind_left']; F=r['limb_slices']['fore_left']
def setv(L,zv,**kw):
    for q in L:
        if abs(q['z']-zv)<1e-6: q.update(kw)
setv(H,.66,y_inner=.137); setv(H,.60,y_inner=.146); setv(H,.53,y_inner=.182)
setv(H,.33,x_rear=-.118,y_outer=.402); setv(H,.27,x_rear=-.128,y_outer=.402); setv(H,.22,x_rear=-.133,y_outer=.402); setv(H,.17,x_rear=-.142,y_inner=.170,y_outer=.396); setv(H,.12,x_rear=-.160,x_front=.055,y_inner=.148,y_outer=.396)
setv(H,.07,x_rear=-.185,x_front=.105,y_inner=.105,y_outer=.402); setv(H,.03,x_rear=-.203,x_front=.128,y_inner=.095,y_outer=.405); setv(H,0,x_rear=-.205,x_front=.125,y_inner=.112,y_outer=.400)
setv(F,.90,x_front=1.518,y_outer=.432); setv(F,.84,x_front=1.495,y_outer=.440); setv(F,.77,x_front=1.480,y_outer=.459); setv(F,.72,x_front=1.476,y_outer=.467); setv(F,.66,x_front=1.462,y_outer=.460); setv(F,.60,x_front=1.366,y_outer=.427)
setv(F,.19,x_rear=1.102,y_inner=.178,y_outer=.390); setv(F,.15,x_rear=1.108,y_inner=.182,y_outer=.408); setv(F,.10,x_rear=1.112,x_front=1.302,y_inner=.170,y_outer=.432); setv(F,.05,x_rear=1.125,x_front=1.362,y_inner=.110,y_outer=.430); setv(F,0,x_rear=1.132,x_front=1.350,y_inner=.125,y_outer=.418)
# 6 head: boxier sections
for q in r['head_stations']: q['shape']='superellipse with exponent 3.2 (boxier than an ellipse), so that the brow and cheek corners of the skull are covered'; q['exponent']=3.2
# 7 plates: bases outward, plate 14 repaired
mv={**{n:.005 for n in (1,2,3,4,7,8)},5:.010,6:.010,**{n:.010 for n in range(13,20)}}
for p in r['plates']:
    n=p['number']; sg=1 if p['side']=='left' else -1; d=mv.get(n,0)*sg
    if n==14:
        fu,uu,bm=[np.array(p[k]) for k in('forward_unit','up_unit','base_middle_bone')]; p['base_front_bone']=(bm+.285*fu+.055*uu).round(3).tolist(); p['base_note']='the foot of this plate (shape of the type specimen) is slanted: its lowest edge runs from 233 to 6 mm behind the origin, its front corner lies 285 mm in front of the origin and 55 mm higher'
    for k in ('base_middle_bone','base_rear_bone','base_front_bone','skin_middle','skin_rear','skin_front','apex','highest_point'):
        if isinstance(p.get(k),list): p[k][1]=round(p[k][1]+d,3)
    p['moved_outward_mm']=round(mv.get(n,0)*1000)
# plate meshes moved with their bases
for n in names:
    if n.lower().startswith('plate_'):
        k=int(n.split('_')[1]); sg=1 if k%2==0 else -1; v[ix(n),1]+=sg*mv.get(k,0)
log.append('plate meshes moved outward with their bases')
json.dump(dict(rec=r,outlines=outl,log=log),open(B+'work_check/fixed.json','w'))
np.savez_compressed(B+'standing_bones_checked.npz',v=v.astype(np.float32),f=f,bone=b,names=np.array(names))
print('\n'.join(log))
for q in stations:
    if .9<q['x']<1.4: print(q['x'],q['top'],q['bottom'],q['half_width'],q['widest_at_z'],q['area_m2'],q['fill'])

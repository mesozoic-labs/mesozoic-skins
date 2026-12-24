import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()):
    from sk_common import *; from sk_plates_fig import seg; from sk_plate_fit_lib import *
from PIL import Image,ImageDraw
Z=np.load(OUT+'posed.npz'); PV,PF,Pr=Z['V'],Z['F'],Z['fr']; sp=json.load(open(OUT+'posed_spine.json')); vn=list(sp['centre']); vx=np.array([sp['centre'][n][0] for n in vn]); vz=np.array([sp['centre'][n][2] for n in vn])
o={}
for k,r in SP.items():
    P=PV[np.unique(PF[Pr==r])]; c=P.mean(0); w,e=np.linalg.eigh(np.cov((P-c).T)); a=e[:,2]; t=(P-c)@a
    # tip = thin end
    rad=lambda s:np.linalg.norm((P[s]-c)-np.outer(t[s],a),axis=1).mean() if s.any() else 0
    if rad(t>np.quantile(t,.85))>rad(t<np.quantile(t,.15)): a=-a; t=-t
    L=np.ptp(t); base=P[t<t.min()+.10*L].mean(0); tip=P[t>t.max()-.03*L].mean(0); d=(tip-base)/np.linalg.norm(tip-base)
    prof=[]
    for f in (.05,.15,.3,.5,.7,.9):
        s=np.abs(t-(t.min()+f*L))<.06*L; q=P[s]-c; q=q-np.outer(q@a,a); fw=np.array([1.,0,0]); fw-=a*(fw@a); fw/=np.linalg.norm(fw); sd=np.cross(a,fw); prof.append((round(1000*np.ptp(q@fw)),round(1000*np.ptp(q@sd))))
    i=np.argmin(np.abs(vx-base[0])); o[k]=dict(rank=int(r),base=base.round(4).tolist(),tip=tip.round(4).tolist(),length_scan=float(L*1000),dir=d.round(3).tolist(),profile_front_side=prof,over=vn[i],above_centre=float(base[2]-vz[i]))
    print(k,'base',base.round(3),'tip',tip.round(3),'len %.0f'%(L*1000),'dir',d.round(2),'rise %.0f back %.0f out %.0f deg'%(np.degrees(np.arcsin(d[2])),np.degrees(np.arctan2(-d[0],d[2])),np.degrees(np.arctan2(abs(d[1]),d[2]))),'over',vn[i],'thick (front-back, side) at 5 15 30 50 70 90%%: %s'%prof)
im,lab,comps=seg('g084.png'); print(comps)
json.dump(o,open(OUT+'spikes.json','w'))

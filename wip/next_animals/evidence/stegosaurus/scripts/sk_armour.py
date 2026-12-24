"""Every plate and spike in the pose: true outline (photograph, 5 cm bar), base, height, tilt, lean, thickness."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from sk_pose2 import *; from sk_plate_fit_lib import *; from sk_plates_fig import seg; import sk_common as SC
from skimage.measure import approximate_polygon
L0=SC.load(True); V0,F0,vr0,fr0=L0['V'],L0['F'],L0['vr'],L0['fr']; C0,cr0=L0['C'],L0['cr']
fit=json.load(open(OUT+'plate_fit.json')); Z=np.load(OUT+'posed.npz'); PV,PF,Pr=Z['V'],Z['F'],Z['fr']; sp=json.load(open(OUT+'posed_spine.json')); vn=list(sp['centre']); vx=np.array([sp['centre'][n][0] for n in vn])
VOL=[.000023,.000031,.000035,.000036,.000209,.000168,.000291,.000623,.001120,.001914,.001374,.001801,.003087,.002467,.001515,.001428,.000441,.000287,.000057]
def rigid(A,B):
    a,b=A.mean(0),B.mean(0); U,D,Vt=np.linalg.svd((A-a).T@(B-b)); R=Vt.T@np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))])@U.T; return R,a,b
cache={}; out={}
def pl(r):
    k=np.unique(PF[Pr==r]); return PV[k]
for n in range(1,20):
    r=PL[n]; A=V0[vr0==r]*10.; B=Vn[vr==r]/1000+GND/1000     # m
    R,a,b=rigid(A,B); err=np.abs((A-a)@R.T+b-B).max()
    if str(n) in fit:
        q=fit[str(n)]; 
        if q['fig'] not in cache: cache[q['fig']]=seg(q['fig'])
        im,lab,comps=cache[q['fig']]; c=contour(lab==q['comp']); uv=place(c,q)*10.; o,f,u,nn=plane(C0[cr0==r]); P3=o*10.+uv[:,:1]*f+uv[:,1:]*u; k=q['mm_per_unit5']/10000.
    else:
        o,f,u,nn=plane(C0[cr0==r]); q_=(C0[cr0==r]-o)*10.; m,mn,h=raster(np.stack([(V0[F0[fr0==r]]-o)@f,(V0[F0[fr0==r]]-o)@u],-1)*10000,.5); c=contour(m); uv=np.c_[c[:,0]/.5+mn[0],(h-1-c[:,1])/.5+mn[1]]/1000.; P3=o*10.+uv[:,:1]*f+uv[:,1:]*u; k=1.
    Q=(P3-a)@R.T+b; cen=Q.mean(0); w,e=np.linalg.eigh(np.cov((B-B.mean(0)).T)); nr=e[:,0]; nr=nr if nr[1]>0 else -nr
    up_=np.array([0,0,1.])-nr*nr[2]; up_/=np.linalg.norm(up_); fw=np.cross(nr,up_); fw=fw if fw[0]>0 else -fw
    x=(Q-cen)@fw*k; y=(Q-cen)@up_*k; H=np.ptp(y); y0=y.min(); low=y<y0+.10*H; bx0,bx1=x[low].min(),x[low].max(); 
    # greatest extents
    ang=np.radians(np.arange(0,180,1)); wd=[np.ptp(x*np.cos(t)+y*np.sin(t)) for t in ang]; area=.5*abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))
    base=cen+fw*(bx0+bx1)/2/k+up_*y0/k; tip=Q[np.argmax((Q-cen)@up_)]
    # thickness of the mesh across the plate: rays on a 10 mm grid
    T=B; 
    pt=C0[cr0==r]*10.; pt=(pt-a)@R.T+b; gx=((pt-cen)@fw*k-x.min())//.02; gy=((pt-cen)@up_*k-y0)//.02; gw=(pt-cen)@nr*k; key=(gx*1000+gy).astype(int); th={}
    for kk in np.unique(key):
        s=key==kk
        if s.sum()>=6: th[(kk//1000,kk%1000)]=np.ptp(gw[s])
    yy=np.array([kk[1]*.02+.01 for kk in th]); tt=np.array(list(th.values())); band=lambda lo,hi:np.median(tt[(yy>=lo*H)&(yy<=hi*H)]) if ((yy>=lo*H)&(yy<=hi*H)).any() else np.nan
    near=vn[np.argmin(np.abs(vx-base[0]))]; tilt=np.degrees(np.arctan2(up_[1],up_[2])); yaw=np.degrees(np.arctan2(fw[1],fw[0])); pitch=np.degrees(np.arcsin(fw[2]))
    out[n]=dict(rank=int(r),fit_err=float(err),height=float(H*1000),length=float(np.ptp(x)*1000),longest=float(max(wd)*1000),longest_dir=float(np.degrees(ang[int(np.argmax(wd))])),area_m2=float(area),mean_thick=float(VOL[n-1]/area*1000),base_centre=base.round(4).tolist(),base_x=[float(base[0]+(bx0-bx1)/2*fw[0]),float(base[0]+(bx1-bx0)/2*fw[0])],base_len=float((bx1-bx0)*1000),tip=tip.round(4).tolist(),tilt_left=float(tilt),yaw=float(yaw),above=near,th=[float(band(0,.12)*1000),float(band(.4,.6)*1000),float(band(.85,1)*1000)],outline=np.c_[x-(bx0+bx1)/2,y-y0].round(5).tolist(),side_mount='left' if base[1]>0 else 'right')
    d=out[n]; print('%2d r%3d base x %.3f..%.3f y %+.3f z %.3f over %-5s H %.0f L %.0f max %.0f@%.0f area %.3f mean t %.1f; mesh t %.0f/%.0f/%.0f tilt %+.0f yaw %+.0f tip %s'%(n,r,*d['base_x'],base[1],base[2],near,d['height'],d['length'],d['longest'],d['longest_dir'],area,d['mean_thick'],*d['th'],tilt,yaw,np.round(tip,2)))
json.dump(out,open(OUT+'armour.json','w'))

"""Thickness map of every plate from the scan mesh, in the frame of the photographs (base down, front to +x). z-buffer of the two faces on a 4 mm grid."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()):
    from sk_common import *; from sk_plates_fig import seg; from sk_plate_fit_lib import *
from scipy import ndimage as nd; from skimage.draw import polygon2mask; from PIL import Image,ImageDraw
L0=load(True); V0,F0,fr0=L0['V'],L0['F'],L0['fr']; C0,cr0=L0['C'],L0['cr']; fit=json.load(open(OUT+'plate_fit.json')); T=json.load(open(OUT+'plate_true.json')); AR=json.load(open(OUT+'armour.json'))
def widths8(P,f):
    y0,H=P[:,1].min(),np.ptp(P[:,1]); y=y0+f*H; q=np.r_[P,P[:1]]; xs=[a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a,b in zip(q[:-1],q[1:]) if (a[1]-y)*(b[1]-y)<0]; return min(xs),max(xs)
g=4.; cache={}; R={}; tiles=[]
for n in range(1,20):
    r=PL[n]; o,f,u,nn=plane(C0[cr0==r]); tri=V0[F0[fr0==r]]-o; U=np.stack([tri@f,tri@u],-1); w=tri@nn*10000.
    if str(n) in fit:
        q=fit[str(n)]
        if q['fig'] not in cache: cache[q['fig']]=seg(q['fig'])
        im,lab,comps=cache[q['fig']]; c=contour(lab==q['comp']); s=-1 if q['side']=='left' else 1; mm=T[str(n)]['mmpp']; q0=resample(c*np.array([q.get('mirror',1)*s,-1]),900).mean(0); a=np.radians(q['rot']); cs,sn=np.cos(a),np.sin(a); M=np.array([[cs,sn],[-sn,cs]])
        px=((U-np.array(q['shift']))/q['units_per_px'])@M.T+q0; px=px/np.array([q.get('mirror',1)*s,-1]); X=np.stack([px[...,0]*s*mm,-px[...,1]*mm],-1)
        P=resample(np.c_[c[:,0]*s*mm,-c[:,1]*mm],400); b=widths8(P,.08); off=np.array([(b[0]+b[1])/2,P[:,1].min()]); X=X-off; O=np.array(T[str(n)]['P']); w=w*(mm/ (q['units_per_px']*10000)) 
    else:
        O=np.array(AR[str(n)]['outline'])*1000; X=U*10000.; X=X-X.reshape(-1,2).min(0)+O.min(0)
    mn=O.min(0)-12; sh=tuple(np.ceil((np.ptp(O,axis=0)+24)/g).astype(int)); hi=np.full(sh,-1e9); lo=np.full(sh,1e9); G=(X-mn)/g
    for t,ww in zip(G,w):
        x0,y0=np.floor(t.min(0)).astype(int); x1,y1=np.ceil(t.max(0)).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,sh[0]-1),min(y1,sh[1]-1)
        if x1<x0 or y1<y0: continue
        d=(t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(t[1,1]-t[0,1])
        if abs(d)<1e-9: continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1),indexing='ij'); l1=((gx-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(gy-t[0,1]))/d; l2=((t[1,0]-t[0,0])*(gy-t[0,1])-(gx-t[0,0])*(t[1,1]-t[0,1]))/d; ok=(l1>=-1e-6)&(l2>=-1e-6)&(l1+l2<=1+1e-6)
        z=ww[0]+l1*(ww[1]-ww[0])+l2*(ww[2]-ww[0]); i,j=gx[ok],gy[ok]; np.maximum.at(hi,(i,j),z[ok]); np.minimum.at(lo,(i,j),z[ok])
    th=np.where(hi>-1e8,hi-lo,np.nan); th[th<=0.05]=np.nan; mask=polygon2mask(sh,(O-mn)/g); ed=nd.distance_transform_edt(mask)*g; yy=(np.arange(sh[1])*g+mn[1]); H=O[:,1].max(); Y=np.broadcast_to(yy,sh); ok=mask&np.isfinite(th)
    med=lambda s,p=50: float(np.percentile(th[s],p)) if s.sum()>3 else None
    prof={k:[med(ok&(np.abs(Y-k/100*H)<max(.05*H,5))),med(ok&(np.abs(Y-k/100*H)<max(.05*H,5)),90)] for k in(5,15,30,50,70,90)}
    edge={k:med(ok&(ed>k-4)&(ed<=k+4)&(Y>.25*H)) for k in(6,14,30,60,100,150)}
    mt=float(np.nanmean(th[ok])); ha=float(np.nanmean(((hi+lo)/2)[ok])); bend=((hi+lo)/2); 
    R[n]=dict(profile=prof,from_edge=edge,mean=mt,cover=float(ok.sum()/mask.sum()),volume_mm3=float(np.nansum(th[ok])*g*g))
    print('%2d mean %.1f (S1 volume / area %.1f) cover %.2f | height %%: '%(n,mt,AR[str(n)]['mean_thick'],R[n]['cover'])+' '.join('%d:%s/%s'%(k,*('%.0f'%v if v else '-' for v in q)) for k,q in prof.items())+' | from the edge mm: '+' '.join('%d:%s'%(k,'%.0f'%v if v else '-') for k,v in edge.items()))
    im8=np.clip(np.nan_to_num(th)/45*255,0,255).astype(np.uint8).T[::-1]; t=Image.fromarray(im8).convert('RGB'); d=ImageDraw.Draw(t); d.text((2,2),str(n),fill=(255,255,0)); tiles.append(t)
json.dump(R,open(OUT+'plate_thick.json','w'))
W=max(t.size[0] for t in tiles); Hh=max(t.size[1] for t in tiles); I=Image.new('RGB',(7*W,3*Hh),(60,0,0))
for i,t in enumerate(tiles): I.paste(t,((i%7)*W,(i//7)*Hh))
I.resize((I.size[0]*2,I.size[1]*2),Image.NEAREST).save(OUT+'plate_thick.png'); print(I.size)

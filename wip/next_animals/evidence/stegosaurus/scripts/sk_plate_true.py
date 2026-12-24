"""Plate outlines straight from the photographs of Figs 78 to 83, base down as printed, front given by the 'left lateral / right lateral' label. True size with bars = 5 cm."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from sk_common import *; from sk_plates_fig import seg; from sk_plate_fit_lib import *
import json; from PIL import Image,ImageDraw
fit=json.load(open(OUT+'plate_fit.json')); cache={}; R={}
def widths(P,f):
    y0,H=P[:,1].min(),np.ptp(P[:,1]); y=y0+f*H; q=np.r_[P,P[:1]]; xs=[]
    for a,b in zip(q[:-1],q[1:]):
        if (a[1]-y)*(b[1]-y)<0: xs.append(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]))
    return (min(xs),max(xs)) if xs else (np.nan,np.nan)
T4={1:(103,45),2:(None,48),3:(112,54),4:(126,57),5:(107,167),6:(127,181),7:(258,200),8:(352,280),9:(463,368),10:(490,465),11:(445,447),12:(535,460),13:(785,None),15:(536,440),16:(382,None),18:(175,193)}
for n in list(range(1,14))+list(range(15,20)):
    q=fit[str(n)]
    if q['fig'] not in cache: cache[q['fig']]=seg(q['fig'])
    im,lab,comps=cache[q['fig']]; c=contour(lab==q['comp']); mmpp=q['units_per_px']*q['mm_per_unit5']   # mm per px with a 5 cm bar
    x=c[:,0]*(-1 if q['side']=='left' else 1)*mmpp; y=-c[:,1]*mmpp; P=np.c_[x,y]; P=resample(P,400); b=widths(P,.08); P=P-[(b[0]+b[1])/2,P[:,1].min()]
    H=np.ptp(P[:,1]); L=np.ptp(P[:,0]); ap=P[P[:,1]>.97*H].mean(0); w=[np.round(np.array(widths(P,f)),0).astype(int).tolist() for f in(.05,.1,.2,.35,.5,.65,.8,.9)]
    cen=P.mean(0); R[n]=dict(P=P.round(1).tolist(),H=float(H),L=float(L),apex=ap.tolist(),widths=w,mirror=q['mirror'],rot=q['rot'],side=q['side'],fig=q['fig'],mmpp=float(mmpp))
    print('%2d %s %-5s H %.0f L %.0f table %s apex x %+.0f | (rear,front) at 5 10 20 35 50 65 80 90%%: %s | mount: mirror %+d turn %.0f'%(n,q['fig'],q['side'],H,L,T4.get(n),ap[0],' '.join('%d,%d'%tuple(v) for v in w),q['mirror'],q['rot']))
json.dump(R,open(OUT+'plate_true.json','w'))
# contact sheet
cols=6; res=.42; W=int(620*res); Hh=int(700*res); I=Image.new('RGB',(cols*W,3*Hh),'white'); d=ImageDraw.Draw(I)
for i,n in enumerate(R):
    ox=(i%cols)*W+W//2; oy=(i//cols+1)*Hh-22; sc=res*(3 if n<=4 else 1.6 if n in(5,6,19) else 1); P=np.array(R[n]['P']); pts=[(ox+a*sc,oy-b*sc) for a,b in P]; d.polygon(pts,fill=(190,205,215),outline=(20,40,80)); d.line([(ox-W*.45,oy),(ox+W*.45,oy)],fill=(200,0,0)); d.text((ox-W*.45,(i//cols)*Hh+4),'plate %d  %.0f x %.0f mm  x%.1f  front ->'%(n,R[n]['H'],R[n]['L'],sc/res),fill=(0,0,0))
I.save(OUT+'plates_true.png'); print(I.size)

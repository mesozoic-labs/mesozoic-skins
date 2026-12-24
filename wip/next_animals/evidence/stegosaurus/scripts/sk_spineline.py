"""Side-view line of the spine in the straightened skeleton (mm, raw frame of straight0): per piece the front and rear lower rims of the bodies and the top of the spine."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()):
    from sk_common import *; from sk_spine import SEQ
z=np.load(OUT+'straight0.npz'); V,F,vr,fr=z['V'],z['F'],z['vr'],z['fr']
H_={'CV3':46.5,'CV4':46,'CV5':47.5,'CV6':47,'CV7':46,'CV8':43.5,'CV9':50,'CV10':58,'CV11':68,'CV12':78,'CV13':81,'D1':85,'D2':83,'D3':87,'D4':85,'D5':84,'D6':76,'D7':90,'D8':88,'D9':90,'D10':96,'D11':98,'D12':102,'D13':90}
def samp(r,n=60000):
    T=V[F[fr==r]]; a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); g=np.random.default_rng(r); k=g.choice(len(T),n,p=a/a.sum()); u=g.random((n,2)); s=np.sqrt(u[:,:1]); return (1-s)*T[k,0]+s*(1-u[:,1:])*T[k,1]+s*u[:,1:]*T[k,2]
R=[]
for r,nm in [(40,['C1','C2','CV3'])]+SEQ:
    P=samp(r); B=P[np.abs(P[:,1]-(np.median(P[:,1]) if r!=0 else 0))<30]
    x0,x1=B[:,0].min(),B[:,0].max(); bins=np.arange(x0,x1+4,4.); lo=np.full(len(bins),np.nan); hi=lo.copy()
    ib=((B[:,0]-x0)/4).astype(int)
    for i in range(len(bins)):
        q=B[ib==i,2]
        if len(q)>3: lo[i]=q.min(); hi[i]=q.max()
    xc=bins+2
    # body: bins whose low edge lies within 45 mm of the hull line of the low edge
    zlow=np.nanmin(lo); top=np.nanmax(hi); xt=xc[np.nanargmax(hi)]
    R.append(dict(rank=r,names=nm,x_front=float(x1),x_back=float(x0),x=xc.tolist(),lo=np.where(np.isfinite(lo),lo,None).tolist(),hi=np.where(np.isfinite(hi),hi,None).tolist(),top=float(top),x_top=float(xt)))
json.dump(R,open(OUT+'spine_env.json','w'))
from PIL import Image,ImageDraw
res=0.45; bx=(-2750,2900,-450,1100); im=Image.new('RGB',(int((bx[1]-bx[0])*res),int((bx[3]-bx[2])*res)),'white'); d=ImageDraw.Draw(im)
f=lambda x,z:((x-bx[0])*res,(bx[3]-z)*res)
for x in range(-2700,2900,100): d.line([f(x,bx[2]),f(x,bx[3])],fill=(225,225,255) if x%500 else (120,120,220)); 
for zz in range(-400,1100,100): d.line([f(bx[0],zz),f(bx[1],zz)],fill=(225,225,255) if zz%500 else (120,120,220))
for i,q in enumerate(R):
    c=[(200,60,40),(40,120,60),(40,70,200)][i%3]
    for k in ('lo','hi'):
        p=[f(a,b) for a,b in zip(q['x'],q[k]) if b is not None]; d.line(p,fill=c,width=2)
    d.text(f(q['x_top'],q['top']+25),q['names'][0],fill=c)
im.save(OUT+'spine_env.png'); print(im.size)
for q in R:
    lo=np.array([np.nan if v is None else v for v in q['lo']]); x=np.array(q['x']); print('%-6s r%3d x %6.0f..%6.0f low: %s | top %.0f at %.0f'%(q['names'][0],q['rank'],q['x_back'],q['x_front'],' '.join('%.0f'%np.nanmin(lo[max(0,i-3):i+4]) if np.isfinite(lo[max(0,i-3):i+4]).any() else '-' for i in np.linspace(0,len(x)-1,7).astype(int)),q['top'],q['x_top']))

# living outline (horn) of every plate round the bone outline of the bone part (skeleton.json, outlines plate_NN_side, read only)
# plate axes as there: x forward along the plate, y up, mm, zero = middle of the base, lowest point; depth in the skin from its recommendation
import json, sys, os, numpy as np
from scipy import ndimage as nd
from skimage import measure, morphology, draw
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
SK=json.load(open(D+'skeleton.json')); A={}; IN={}
for kk,vv in SK['outlines'].items():
    if kk.startswith('plate_') and kk.endswith('_side'): A[str(int(kk[6:8]))]=vv['points']
for vv in SK['recommendation']['plates']: IN[vv['number']]=vv['in_the_skin_m']*1000.
def step(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def resample(P,ds):
    Q=np.vstack([P,P[:1]]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; n=max(24,int(round(s[-1]/ds))); t=np.arange(n)*s[-1]/n
    return np.c_[np.interp(t,s,Q[:,0]),np.interp(t,s,Q[:,1])]
def smooth(P,sig,ds): return nd.gaussian_filter1d(P,sig/ds,axis=0,mode='wrap')
def fill(P,k,o,sh):
    m=np.zeros(sh,bool); rr,cc=draw.polygon((P[:,1]-o[1])*k,(P[:,0]-o[0])*k,sh); m[rr,cc]=True; return m
def outline(m,k,o):
    c=max(measure.find_contours(nd.gaussian_filter(m.astype(float),1.0),.5),key=len); return np.c_[c[:,1]/k+o[0],c[:,0]/k+o[1]][:-1]
def close(m,r):
    r=int(round(r)); m=np.pad(m,r+2); d=nd.distance_transform_edt(~m)<=r; e=nd.distance_transform_edt(d)>r; return (e|m)[r+2:-r-2,r+2:-r-2]
def area(P): x,y=P.T; return abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))/2
out={}
W0=D+'work_surface/plate_horn2.json'
if os.path.exists(W0): out={int(k):{a:(np.array(b) if a in('bone','horn') else b) for a,b in v.items()} for k,v in json.load(open(W0)).items()}
for n in [int(x) for x in sys.argv[1:]]:
    B=np.array(A[str(n)],float); H=np.ptp(B[:,1]); L=np.ptp(B[:,0]); k=.7 if H>200 else 2.5
    pad=140 if H>200 else 50; o=(B[:,0].min()-pad,B[:,1].min()-pad); sh=(int((H+2*pad)*k)+1,int((L+2*pad)*k)+1)
    m=nd.binary_fill_holes(fill(B,k,o,sh)); fing=close(m,.022*H*k if H>200 else 3*k); full=close(m,(.45 if n in(7,8,10,12) else .12)*L*k)       # small gaps everywhere, larger dents only above the skin; wide closing where the paper calls the edge damaged or plaster (7, 8, 10, 12; 14 is a museum replacement)
    yy=(np.arange(sh[0])/k+o[1])[:,None]; skin=IN[n]
    mm=np.where(yy>skin,full,fing); C=resample(outline(nd.binary_fill_holes(mm),k,o),2.); C=smooth(C,.018*H+1.5,2.)
    # apex: highest point of the smoothed outline, a little weight on distance from the base
    a=C[np.argmax(C[:,1]+.10*np.hypot(*C.T))]; u=(a-np.array([0,.25*H])); u/=np.hypot(*u)
    et=float(np.clip(.085*H,8,55)); ee=float(np.clip(.030*H,4,15))            # tip and front/rear edge
    t=np.roll(C,-1,0)-np.roll(C,1,0); nn=np.c_[t[:,1],-t[:,0]]; nn/=np.hypot(*nn.T)[:,None]
    if np.sum((C-C.mean(0))*nn)<0: nn=-nn
    s=C@u; s0=np.quantile(s,.55); w=step((s-s0)/(s.max()-s0)); r=step((C[:,1]-skin*.8)/(max(.10*H,8)))   # nothing in the skin, full 10 % of the height above it
    N=C+nn*(ee*r+1.*(1-r))[:,None]+u*((et-ee)*w)[:,None]
    N=outline(nd.binary_fill_holes(fill(N,k,o,sh)|full&(yy>skin)|m),k,o); ds=2.; N=smooth(resample(N,ds),.012*H+1,ds)
    # keep the bone inside
    P=resample(N,max(4.,H/45.)); hb=B[:,1].max(); 
    mb=m&(yy>skin); mh=fill(N,k,o,sh)&(yy>skin); miss=(m&~fill(N,k,o,sh)&(yy>skin)).sum()/max(1,mb.sum())
    out[n]=dict(bone=(B[::3] if len(B)>900 else B),horn=P,skin=float(skin),apex_bone=a.round(1).tolist(),dir=np.degrees(np.arctan2(u[1],u[0])),tip=et,edge=ee,H=H,L=L,free=float(N[:,1].max()-skin),top=float(N[:,1].max()),len=float(np.ptp(N[N[:,1]>skin][:,0])),area_b=float(mb.sum()/k/k/1e6),area_h=float(mh.sum()/k/k/1e6),miss=float(miss))
    q=out[n]; print('%2d H %.0f L %.0f skin %.0f apex %s dir %.0f tip +%.0f edge +%.0f | horn top %.0f free %.0f len %.0f area bone %.4f horn %.4f (+%.0f %%) bone outside %.4f pts %d'%(n,H,L,skin,q['apex_bone'],q['dir'],et,ee,q['top'],q['free'],q['len'],q['area_b'],q['area_h'],100*(q['area_h']/q['area_b']-1),miss,len(P)))
json.dump({str(k):{a:(b.round(1).tolist() if isinstance(b,np.ndarray) else b) for a,b in v.items()} for k,v in out.items()},open(D+'work_surface/plate_horn2.json','w'))
# picture
from PIL import Image,ImageDraw,ImageFont
W,Hh=1900,1500; im=Image.new('RGB',(W,Hh),'white'); dr=ImageDraw.Draw(im); f=ImageFont.load_default(15)
x=30; yb=700; k=.62; row=0
for n in sorted(out):
    q=out[n]; wdt=np.ptp(q['horn'][:,0])*k
    if x+wdt>W-20: x=30; yb+=430 if row==0 else 330; row+=1
    ox=x-q['horn'][:,0].min()*k
    dr.polygon([(ox+a*k,yb-b*k) for a,b in q['horn']],fill=(228,205,160),outline=(120,80,20)); dr.polygon([(ox+a*k,yb-b*k) for a,b in q['bone']],fill=(150,165,180),outline=(40,60,90))
    dr.line([(x-6,yb-q['skin']*k),(x+wdt+6,yb-q['skin']*k)],fill=(200,30,30),width=2); dr.text((x,yb+8),'%d'%n,fill='black',font=f); x+=wdt+22
im.save(D+'work_surface/plate_horn2.png')

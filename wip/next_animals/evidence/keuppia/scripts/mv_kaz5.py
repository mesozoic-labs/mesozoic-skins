"""Clean, orient and measure the traced arm lines (projected view, 2.20 px/mm)."""
import json,numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import UnivariateSpline
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/kaz/'; S=2.20
F=dict(a='p4_24',b='p4_00',c='p4_06',d='p4_13',e='p4_19',f='p4_27',g='p4_03',h='p4_09',i='p4_16',j='p4_23')
raw=json.load(open(R+'raw.json')); B={}
for f,A in raw.items():
    ends=np.array([e for p in A.values() if len(p)>40 for e in (p[0],p[-1])]); best=None
    for e in ends:
        d=np.sort(np.array([min(np.hypot(*(np.array(p[0])-e)),np.hypot(*(np.array(p[-1])-e))) for p in A.values() if len(p)>40]))[:6].sum()
        if best is None or d<best[0]: best=(d,e)
    B[f]=best[1]
# the common start moves smoothly; where the automatic point sits on a late start the eye-read point is used
eye=dict(a=(619,344),d=(611,374),e=(610,383),f=(628,377),g=(633,377),h=(675.5,365),i=(722,355),j=(829,328))
for f in F: print(f,B[f].round(0),eye.get(f))
base={**{f:B[f] for f in F},**{k:np.array(v,float) for k,v in eye.items()}}
out={}
for f,A in raw.items():
    out[f]={}
    for k,p in A.items():
        p=np.array(p)
        if len(p)<100: print('skip',f,k,len(p)); continue
        if np.hypot(*(p[-1]-base[f]))<np.hypot(*(p[0]-base[f])): p=p[::-1]
        gap=np.hypot(*(p[0]-base[f])); q=np.vstack([base[f],p]) if gap>3 else p
        s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; u=np.linspace(0,s[-1],int(s[-1]/S/2)+1); sx=UnivariateSpline(s,q[:,0],s=len(s)*1.2,k=3); sy=UnivariateSpline(s,q[:,1],s=len(s)*1.2,k=3); r=np.c_[sx(u),sy(u)]
        L=np.hypot(*np.diff(r,axis=0).T).sum()/S; t=np.unwrap(np.arctan2(np.gradient(r[:,1]),np.gradient(r[:,0]))); ds=L/(len(r)-1); w=max(1,int(round(6/ds))); turn=np.degrees(t[2*w:]-t[:-2*w]); kmax=np.abs(turn).argmax(); n=len(r)
        third=[np.degrees(t[int(n*b)-1]-t[int(n*a)]) for a,b in ((0.1,0.4),(0.4,0.7),(0.7,1.0))]
        out[f][k]=dict(line=((r-base[f])/S*[1,-1]).round(1).tolist(),length_mm=round(float(L),1),gap_mm=round(float(gap/S),1),turn_by_third=[round(float(v)) for v in third],tightest_radius_mm=round(float(2*w*ds/np.radians(abs(turn[kmax]))),1),tightest_at=round(float((kmax+w)/n),2))
json.dump(dict(scale_px_per_mm=S,base={k:list(map(float,v)) for k,v in base.items()},arms=out),open(R+'arms.json','w'))
for f in 'defghij':
    print(f); 
    for k,v in out[f].items(): print('  arm',k,'L',v['length_mm'],'gap',v['gap_mm'],'turn 10-40,40-70,70-100 %:',v['turn_by_third'],'Rmin',v['tightest_radius_mm'],'at',v['tightest_at'])

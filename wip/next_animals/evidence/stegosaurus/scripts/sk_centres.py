"""Body centres of all vertebrae in the straightened scan (raw frame, mm): x, z of the centre, length along x, height; smooth centre line; joints between pieces."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import json,numpy as np; from scipy.interpolate import UnivariateSpline
OUT='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_skel/'
R=json.load(open(OUT+'spine_env.json'))
Hc={'CV3':46.5,'CV4':46,'CV5':47.5,'CV6':47,'CV7':46,'CV8':43.5,'CV9':50,'CV10':58,'CV11':68,'CV12':78,'CV13':81,'D1':85,'D2':83,'D3':87,'D4':85,'D5':84,'D6':76,'D7':90,'D8':88,'D9':90,'D10':96,'D11':98,'D12':102,'D13':90}
t=[71,74,73.5,72.5,71,68,64.5,63,62.5,56,52,49,49,47,41,42,32.5,30,28.5,24.5,20,20,18,18.5,16.5,15]   # CD21..CD46 mean of the two facets (CD38 and CD46 my interpolation)
for i in range(1,21): Hc['CD%d'%i]=96+(72-96)*(i-1)/19.
for i,v in enumerate(t): Hc['CD%d'%(21+i)]=v
n=2; names=[]; rows=[]
for q in R:
    x=np.array(q['x']); lo=np.array([np.nan if v is None else v for v in q['lo']]); k=q['names']
    if k==['HIP']: rows.append((q['rank'],['HIP'],q)); continue
    if k[0].startswith('CD') : k=['CD%d'%(n+i) for i in range(len(k))]; n+=len(k)
    rows.append((q['rank'],k,q))
C=[]    # name, rank, x, z, zlow
for r,k,q in rows:
    x=np.array(q['x']); lo=np.array([np.nan if v is None else v for v in q['lo']])
    if k==['HIP']:
        # sacrum: D14, S1..S4, CD1 : equal parts between the front and the rear end of the body row
        nm=['D14','S1','S2','S3','S4','CD1']; e=np.linspace(259,-196,7)
        for a,b,w in zip(e[:-1],e[1:],nm):
            s=(x<a)&(x>b); C.append([w,0,(a+b)/2,np.nanpercentile(lo[s],30)+46,a-b])
        continue
    m=len(k)
    if m==1:
        zl=np.nanpercentile(lo,12); s=lo<zl+28; xa,xb=x[s].min(),x[s].max(); 
        if xb-xa>105: c=(xa+xb)/2; xa,xb=c-48,c+48
        C.append([k[0],r,(xa+xb)/2,zl+Hc[k[0]]/2,xb-xa])
    else:
        # several bodies in one piece: x range of low points along a sloping line
        p=np.polyfit(x[np.isfinite(lo)],lo[np.isfinite(lo)],1); d=lo-np.polyval(p,x); s=d<np.nanpercentile(d,55); xa,xb=x[s].min(),x[s].max(); L=(xb-xa)/m
        for i,w in enumerate(k):
            c=xb-(i+.5)*L; g=np.abs(x-c)<L*.45; C.append([w,r,c,np.nanpercentile(lo[g],15)+Hc.get(w,45)/2,L])
C=sorted(C,key=lambda c:-c[2]); X=np.array([c[2] for c in C]); Z=np.array([c[3] for c in C]); 
sp=UnivariateSpline(X[::-1],Z[::-1],s=len(X)*30,k=3); sl=np.degrees(np.arctan(sp.derivative()(X)))
if __name__=='__main__':
    for c,zz,a in zip(C,sp(X),sl): print('%-5s r%3d x %6.0f z %6.0f fit %6.0f slope(forward up +) %5.1f len %.0f'%(c[0],c[1],c[2],c[3],zz,a,c[4]))
    d=np.hypot(np.diff(X),np.diff(sp(X))); f=lambda a,b:d[[c[0] for c in C].index(a):[c[0] for c in C].index(b)].sum()
    N=[c[0] for c in C]; print(N[:4]); print('neck C1..CV13 %.0f  back D1..D13 %.0f  D13..CD1 %.0f  CD1..CD46 %.0f'%(f(N[0],'CV13'),f('D1','D13'),f('D13','CD1'),f('CD1','CD46')))
json.dump(dict(C=[[c[0],int(c[1]),float(c[2]),float(z),float(c[4])] for c,z in zip(C,sp(X))]),open(OUT+'centres.json','w'))

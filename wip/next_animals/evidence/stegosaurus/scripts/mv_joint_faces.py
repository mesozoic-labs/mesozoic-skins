"""Joint centres = middle between the rear face of one vertebral body and the front face of the next, in raw 3D of the scan (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np, json; from mv_unroll import *
z=np.load(M.OUT+'column_curve2.npz'); s,p=z['s'],z['p']; t,u,l=frame(s,p)
seq=[(40,['Atlas','Axis','C3']),(92,['C4']),(85,['C5']),(83,['C6']),(35,['C7','C8']),(82,['C9']),(68,['C10']),(67,['C11']),(57,['C12']),(44,['C13']),(47,['D1']),(31,['D2']),(36,['D3']),(29,['D4']),(32,['D5']),(15,['D6']),(24,['D7']),(3,['D8','D9','D10']),(22,['D11']),(26,['D12']),(30,['D13']),
(8,['Cd2','Cd3','Cd4']),(41,['Cd5']),(45,['Cd6']),(52,['Cd7']),(17,['Cd8','Cd9']),(53,['Cd10']),(70,['Cd11']),(33,['Cd12','Cd13']),(84,['Cd14']),(87,['Cd15']),(95,['Cd16']),(96,['Cd17']),(94,['Cd18']),(54,['Cd19','Cd20']),(25,['Cd21','Cd22','Cd23']),(106,['Cd24']),(105,['Cd25']),(74,['Cd26','Cd27']),(111,['Cd28']),(120,['Cd29']),(125,['Cd30']),(128,['Cd31']),(139,['Cd32']),(144,['Cd33']),(148,['Cd34']),(170,['Cd35']),(129,['Cd36','Cd37']),(146,['Cd38']),(203,['Cd39']),(206,['Cd40']),(215,['Cd41']),(204,['Cd42','Cd43']),(216,['Cd44']),(223,['Cd45']),(225,['Cd46'])]
F={}
res=[]
for r,names in seq:
    q=A[R==r]; S,W,V=project(q,s,p,t,u,l)
    ms=np.median(S); hz=np.interp(ms,[0.3,1.0,1.5,2.5,3.5,4.3,5.0,5.4,5.7],[0.02,0.02,0.03,0.04,0.035,0.03,0.025,0.02,0.02]); wz=np.interp(ms,[0.3,1.2,2.5,4.0,5.0,5.7],[0.03,0.05,0.05,0.045,0.035,0.02])
    b=(V<hz)&(V>-0.065)&(np.abs(W)<wz); sb=S[b]; lo,hi=np.percentile(sb,0.3),np.percentile(sb,99.7); n=len(names); cuts=[lo]
    if n>1:
        # density of points at the lower side: gaps between bodies
        h,e=np.histogram(sb,bins=np.arange(lo,hi+0.002,0.002)); c=(e[1:]+e[:-1])/2; hs=np.convolve(h,np.ones(3)/3,'same')
        # bottom profile: joints are where the lower edge is lowest (flared rims)
        for k in range(1,n):
            g=lo+(hi-lo)*k/n; zf=(c>g-0.018)&(c<g+0.018); cuts.append(c[zf][np.argmin(hs[zf])])
    cuts.append(hi)
    for k,nm in enumerate(names):
        a,bb=cuts[k],cuts[k+1]
        def face(x,sgn):
            f=b&(np.abs(S-(x+sgn*0.006))<0.006); qq=np.stack([S[f],W[f],V[f]],1)
            lo_,hi_=np.percentile(qq,3,axis=0),np.percentile(qq,97,axis=0); mid=(lo_+hi_)/2
            # back to 3D
            sp=x; P0=np.array([np.interp(sp,s,p[:,i]) for i in range(3)]); kk=np.clip(np.searchsorted(s,sp),0,len(s)-1)
            return P0+l[kk]*mid[1]+u[kk]*mid[2],hi_[1]-lo_[1],hi_[2]-lo_[2]
        f0,w0,h0=face(a,1); f1,w1,h1=face(bb,-1)
        res.append(dict(name=nm,rank=r,s0=a,s1=bb,front=f0.tolist(),rear=f1.tolist(),length=float(np.linalg.norm(f1-f0)),w=(float(w0),float(w1)),h=(float(h0),float(h1))))
json.dump(res,open(M.OUT+'vertebrae.json','w'),indent=0)
tab=dict(Atlas=25,Axis=68,C3=66,C4=71,C5=77,C6=80,C7=80,C8=76,C9=86,C10=84,C11=72,C12=100,C13=93,D1=68,D2=80,D3=90,D4=90,D5=87,D6=93,D7=93,D8=92,D9=87,D10=81,D11=80,D12=82,D13=68,Cd21=67,Cd22=59,Cd23=58,Cd24=62,Cd25=61,Cd26=59,Cd27=61,Cd28=55,Cd29=58,Cd30=55,Cd31=54,Cd32=53,Cd33=51,Cd34=46,Cd35=49,Cd36=42,Cd37=39,Cd39=33,Cd40=31,Cd41=29,Cd42=26,Cd43=25,Cd44=25,Cd45=22)
for i,a in enumerate(res):
    g=''; 
    if i+1<len(res): 
        b=res[i+1]; gap=np.linalg.norm(np.array(b['front'])-np.array(a['rear'])); g='gap %.0f'%(1000*gap)
    print(f"{a['name']:6s} s {a['s0']:.3f}-{a['s1']:.3f} body {1000*a['length']:.0f} mm (table {tab.get(a['name'],'-')}) {g}  front {np.round(a['front'],3)}")

"""Find the front and rear end of every vertebral body along the straightened column (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np, json
OUT='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work/'
u=np.load(OUT+'unrolled.npz'); S,W,V,R=u['S'],u['W'],u['V'],u['R']
seq=[(40,['Atlas','Axis','CV3']),(92,['CV4']),(85,['CV5']),(83,['CV6']),(35,['CV7','CV8']),(82,['CV9']),(68,['CV10']),(67,['CV11']),(57,['CV12']),(44,['CV13']),(47,['D1']),(31,['D2']),(36,['D3']),(29,['D4']),(32,['D5']),(15,['D6']),(24,['D7']),(3,['D8','D9','D10']),(22,['D11']),(26,['D12']),(30,['D13']),
(8,['CD2','CD3','CD4']),(41,['CD5']),(45,['CD6']),(52,['CD7']),(17,['CD8','CD9']),(53,['CD10']),(70,['CD11']),(33,['CD12','CD13']),(84,['CD14']),(87,['CD15']),(95,['CD16']),(96,['CD17']),(94,['CD18']),(54,['CD19','CD20']),(25,['CD21','CD22','CD23']),(106,['CD24']),(105,['CD25']),(74,['CD26','CD27','CD28']),(111,['CD29']),(120,['CD30']),(125,['CD31']),(128,['CD32']),(139,['CD33']),(144,['CD34']),(148,['CD35']),(170,['CD36']),(129,['CD37','CD38']),(146,['x146']),(203,['x203']),(206,['x206']),(215,['x215']),(204,['x204']),(216,['x216']),(223,['x223']),(225,['x225'])]
out=[]
for r,names in seq:
    m=(R==r); s=S[m]; v=V[m]; w=W[m]
    top={}; hz=np.interp(np.median(s),[0.3,1.0,1.6,3.5,4.3,5.0,5.4,5.7],[0.012,0.012,0.02,0.03,0.03,0.025,0.02,0.02])
    b=(v<hz)&(np.abs(w)<0.05)
    sb=s[b]; lo,hi=np.percentile(sb,0.5),np.percentile(sb,99.5); n=len(names)
    cuts=[lo]
    if n>1:
        h,e=np.histogram(sb,bins=np.arange(lo,hi+0.002,0.002)); c=(e[1:]+e[:-1])/2; hs=np.convolve(h,np.ones(3)/3,'same')
        for k in range(1,n):
            g=lo+(hi-lo)*k/n; z=(c>g-0.022)&(c<g+0.022); cuts.append(c[z][np.argmin(hs[z])])
    cuts.append(hi)
    for k,nm in enumerate(names):
        a,bb=cuts[k],cuts[k+1]; mm=(s>=a)&(s<=bb)
        out.append(dict(name=nm,rank=r,s0=float(a),s1=float(bb),v_top=float(np.percentile(v[(s>=a-0.02)&(s<=bb+0.08)],99.7)) ))
for o in out: print(f"{o['name']:6s} rank {o['rank']:3d} s {o['s0']:.3f}-{o['s1']:.3f} length {1000*(o['s1']-o['s0']):.0f} mm")
json.dump(out,open(OUT+'vertebrae_s.json','w'),indent=0)

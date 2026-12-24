"""Where every plate of the scan's mount stands along the column: base, width, lean, overlap (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np, json; from mv_unroll import *
z=np.load(M.OUT+'column_curve2.npz'); s,p=z['s'],z['p']; t,u,l=frame(s,p)
v=json.load(open(M.OUT+'vertebrae.json')); names=[a['name'] for a in v]; mid=np.array([(a['s0']+a['s1'])/2 for a in v])
def vert(x):
    k=np.interp(x,mid,np.arange(len(mid))); i=int(round(k)); return names[i],k
rows=[]
for n,r in PL.items():
    q=A[R==r]; S,W,V=project(q,s,p,t,u,l)
    # plate plane
    o=q.mean(0); w_,e=np.linalg.eigh(np.cov((q-o).T)); nn=e[:,0]; 
    k=np.clip(np.searchsorted(s,np.median(S)),0,len(s)-1); T,U_,L=t[k],u[k],l[k]
    if nn@L<0: nn=-nn
    lean=np.degrees(np.arctan2(-(nn@U_),nn@L))   # + : top leans to the animal's left
    yaw=np.degrees(np.arctan2(nn@T,nn@L))        # + : front edge toward left?  (normal tipped backward)
    h=V.max()-V.min(); lowq=V<V.min()+0.15*h
    b0,b1=np.percentile(S[lowq],[2,98]); wb=np.median(W[lowq]); topq=V>V.max()-0.15*h
    m=abs(V-(V.min()+0.4*h))<0.05*h
    rows.append(dict(plate=n,rank=r,s_min=float(S.min()),s_max=float(S.max()),s_base=(float(b0),float(b1)),v_base=float(V.min()),v_top=float(V.max()),w_base=float(wb),w_top=float(np.median(W[topq])),lean=float(lean),yaw=float(yaw),vert_base=(vert(b0)[0],vert((b0+b1)/2)[0],vert(b1)[0]),k_mid=float(vert((b0+b1)/2)[1]),vert_span=(vert(S.min())[0],vert(S.max())[0])))
    a=rows[-1]
    print(f"plate {n:2d} s {a['s_min']:.3f}-{a['s_max']:.3f} (span {a['vert_span'][0]}-{a['vert_span'][1]}) base {b0:.3f}-{b1:.3f} over {a['vert_base']}  base height {a['v_base']:.3f} top {a['v_top']:.3f}  side offset base {1000*wb:+.0f} mm top {1000*a['w_top']:+.0f} mm lean {lean:+.0f} yaw {yaw:+.0f}")
for a,b in zip(rows[:-1],rows[1:]): print(f"plates {a['plate']}-{b['plate']}: overlap along the column {1000*(a['s_max']-b['s_min']):+.0f} mm; vertebrae between base middles {b['k_mid']-a['k_mid']:.1f}")
json.dump(rows,open(M.OUT+'plates_mount.json','w'),indent=0)

"""Measure single vertebral bodies in the scan: body axis from the two end faces, length, face width/height, spine height."""
import numpy as np,sys
from scipy.spatial import ConvexHull
W=sys.argv[1]
c=np.load(W+'/cloud_raw.npy').astype(np.float64); l=np.load(W+'/cloud_lab.npy'); rows=np.load(W+'/comp_rows.npy')
r2l=rows[:,1].astype(int)
P=lambda r:c[l==r2l[r]]
single={'CV4':92,'CV5':85,'CV6':83,'CV9':82,'CV10':68,'CV11':67,'CV12':57,'CV13':44,'D1':47,'D2':31,'D3':36,'D4':29,'D5':32,'D7':24,'D11':22,'D12':26,'D13':30}
order=['CV4','CV5','CV6','CV9','CV10','CV11','CV12','CV13','D1','D2','D3','D4','D5','D7','D11','D12','D13']
tab={'CV4':(71,41,46,41,46,None),'CV5':(77,49,43,55,52,None),'CV6':(80,None,None,None,None,None),'CV9':(86,None,None,None,None,None),'CV10':(84,None,None,None,None,None),'CV11':(72,None,None,None,None,None),
'CV12':(100,65,85,99,72,103),'CV13':(93,91,79,87,84,128),'D1':(68,83,89,77,82,163),'D2':(80,104,79,99,88,162),'D3':(90,92,86,95,88,181),'D4':(90,84,87,91,83,189),'D5':(87,87,85,80,84,196),'D7':(93,89,86,88,95,207),'D11':(80,83,98,85,99,189),'D12':(82,84,101,81,104,175),'D13':(68,69,88,78,91,159)}
from scipy.optimize import minimize
out=[]
for n in order:
    p=P(single[n]); 
    # local frame guess: lateral axis = direction of mirror symmetry ~ horizontal normal to tangent; tangent from neighbours' centroids
    i=order.index(n); a=P(single[order[max(0,i-1)]]).mean(0); b=P(single[order[min(len(order)-1,i+1)]]).mean(0)
    t=(a-b)/np.linalg.norm(a-b)            # points forward (toward the head)
    up0=np.array([0,0,1.]); lat=np.cross(up0,t); lat/=np.linalg.norm(lat); up=np.cross(t,lat)
    q=p-p.mean(0)
    # refine rotation: choose t (pitch) that makes the ventral part shortest; search pitch and yaw
    def frame(pi,ya):
        cp,sp=np.cos(pi),np.sin(pi); cy,sy=np.cos(ya),np.sin(ya)
        t1=t*cp+up*sp; u1=-t*sp+up*cp; t2=t1*cy+lat*sy; l2=-t1*sy+lat*cy
        return t2,l2,u1
    zz=q@up; base=q[zz<np.percentile(zz,30)]      # lower part = body
    def length(x):
        t2,l2,u1=frame(*x); s=base@t2; return np.percentile(s,99.5)-np.percentile(s,0.5)
    best=min(((length((pi,ya)),pi,ya) for pi in np.radians(np.arange(-45,46,3)) for ya in np.radians(np.arange(-15,16,3))))
    t2,l2,u1=frame(best[1],best[2])
    s=q@t2; h=q@u1; w=q@l2
    out.append((n,best[0],np.degrees(best[1]),np.degrees(best[2]),np.ptp(h),np.ptp(w)))
    T=tab[n]
    print(f"{n:5s} body length {best[0]:.5f} -> {T[0]/best[0]:.0f} mm/unit   whole height {np.ptp(h):.5f} (table arch+body {'' if T[5] is None else T[5]+T[4]} -> {'' if T[5] is None else round((T[5]+T[4])/np.ptp(h))}) width {np.ptp(w):.5f} pitch {np.degrees(best[1]):.0f} yaw {np.degrees(best[2]):.0f}")

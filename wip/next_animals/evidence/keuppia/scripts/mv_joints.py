"""Joint table of one arm: 188 mm from the mouth to the tip, thickness from the fossil team's living-arm table (work_fossils/geo.json, arm_width), joints that get shorter toward the tip."""
import json,numpy as np
g=json.load(open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_fossils/geo.json'))['G']; aw=np.array(g['arm_width']); L=188.0
def table(n,p,limits):
    # joint length proportional to (share of the arm left)^p + const, summed to L
    i=np.arange(n); w=(1-(i+0.5)/n)**p+0.18; l=w/w.sum()*L; s=np.r_[0,np.cumsum(l)][:-1]; t=np.interp(s,aw[:,1],aw[:,2]); out=[]
    for k in range(n):
        th=np.radians(limits[k]); r=l[k]/(2*np.tan(th/2)); full=2*np.degrees(np.arctan(l[k]/(2*1.0*t[k])))
        out.append([k+1,round(float(s[k]),1),round(float(s[k]/L),3),round(float(l[k]),1),round(float(t[k]),1),limits[k],round(float(r),1),round(float(r/t[k]),2),round(float(full))])
    return out
lim14=[35,45,50,55,60,60,65,65,70,75,80,85,90,90]
T=table(14,0.75,lim14); print('joint, at mm, share, spacing mm, thickness mm, limit deg, centre-line radius if several neighbours bend to the limit mm, radius/thickness, limit for radius=1 thickness')
for r in T: print(r)
print('sum of limits',sum(lim14),'turns',sum(lim14)/360)
lim10=[40,50,60,65,70,75,80,90,90,90]
T10=table(10,0.75,lim10)
for r in T10: print(r)
json.dump(dict(j14=T,j10=T10),open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/joints.json','w'))

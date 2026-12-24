"""Suckers drawn on the holotype: are the two columns paired or alternating, distance between columns, pitch against arm width. Input: the fossil colleague's arm_table.json (their digitising)."""
import json, numpy as np
d=json.load(open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_fossils/holo/arm_table.json'))
out={}
for n in ['IV_left','III_left','III_right']:
    L=np.array(d['suckers'][n+'_L']['xy']); R=np.array(d['suckers'][n+'_R']['xy']); aL=np.array(d['suckers'][n+'_L']['from_mouth']); aR=np.array(d['suckers'][n+'_R']['from_mouth'])
    P=np.vstack([L,R]); c=P.mean(0); u=np.linalg.svd(P-c)[2][0]
    sL=(L-c)@u; sR=(R-c)@u; iL=np.argsort(sL); iR=np.argsort(sR); sL=sL[iL]; sR=sR[iR]; v=np.array([-u[1],u[0]]); 
    ph=[]
    for s in sL:
        k=np.searchsorted(sR,s)
        if 0<k<len(sR): ph.append((s-sR[k-1])/(sR[k]-sR[k-1]))
    ph=np.array(ph); near=np.minimum(ph,1-ph)
    gap=abs(((L-c)@v).mean()-((R-c)@v).mean())
    pit=np.median(np.r_[np.diff(sL),np.diff(sR)])
    W=np.array(d[n]['width']); S=np.array(d[n]['stations']); q=np.concatenate([aL,aR]); wm=np.interp(np.median(q),S,W)
    out[n]=dict(phase_from_pair=[round(float(near.mean()),2),round(float(near.min()),2),round(float(near.max()),2)],columns_apart=round(float(gap),2),pitch=round(float(pit),2),arm_width=round(float(wm),1),n=[len(L),len(R)],from_mouth=[float(q.min()),float(q.max())],arm=d[n]['mouth_to_tip'])
    print(n,out[n])
json.dump(out,open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/holo_phase.json','w'))

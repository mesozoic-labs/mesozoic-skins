"""Table: plate -> carrying vertebra, on the posed skeleton, for the museum arrangement and for the arrangement of the two finds in place (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from mv_contact_b import *
import json
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_skel/'
sp=json.load(open(B+'posed_spine.json')); C=sp['centre']; Tp=sp['top']; ARM=json.load(open(B+'armour.json'))
key=lambda v:{'Atlas':'C1','Axis':'C2'}.get(v, v.replace('Cd','CD') if v.startswith('Cd') else ('CV'+v[1:] if v[0]=='C' else v))
cs=np.array([cen[i] for i in range(len(VN))]); X=np.array([C[key(v)][0] for v in VN]); Zc=np.array([C[key(v)][2] for v in VN]); Zt=np.array([Tp[key(v)][2] if key(v) in Tp else np.nan for v in VN])
T=pose(np.zeros(len(JS)),'side'); out=[]
for n in range(1,20):
    X0=PLt[n][1]; row={'plate':n}
    for nm,s0 in(('mount',PLt[n][0]),('in_place',inplace[n])):
        i=int(seat(s0)); lo=np.percentile(X0[:,0],2)+s0; hi=np.percentile(X0[:,0],98)+s0; low=X0[:,2]<X0[:,2].min()+.15*np.ptp(X0[:,2]); b0,b1=np.percentile(X0[low,0],[2,98])
        row[nm]=dict(vertebra=VN[i],s=round(float(s0),3),x=round(float(np.interp(s0,cs,X)),3),z_centre=round(float(np.interp(s0,cs,Zc)),3),z_spine_tip=round(float(np.interp(s0,cs,Zt)),3),front=round(float(lo),3),rear=round(float(hi),3),base_len=round(float(b1-b0),3))
    row['x_in_bone_researchers_pose']=ARM[str(n)]['base_centre'][0]; out.append(row)
    print(n,row['mount'],row['in_place'],row['x_in_bone_researchers_pose'])
json.dump(out,open(M.OUT+'plate_table.json','w'),indent=0)

"""Vertical profile of the backbone in the museum mount, sideways bends taken out (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np, json; from mv_contact import J,VN,JS,M
z=np.load(M.OUT+'column_curve2.npz'); s,p=z['s'],z['p']
P=np.array([[np.interp(a,s,p[:,i]) for i in range(3)] for a in JS])
# horizontal path length from the hip: x_h = 0 at the point of the column straight above the hips
fine=np.linspace(s[0],s[-1],4000); Q=np.array([[np.interp(a,s,p[:,i]) for i in range(3)] for a in fine]); hs=np.r_[0,np.cumsum(np.hypot(np.diff(Q[:,0]),np.diff(Q[:,1])))]
L=json.load(open(M.OUT+'limb_fit.json')); hip=(np.array(L['hip R']['centre'])+np.array(L['hip L']['centre']))/2
k=np.argmin(np.hypot(Q[:,0]-hip[0],Q[:,1]-hip[1])); x0=hs[k]; print('hip mid',hip.round(3),'column above hips at s=%.3f, z %.3f'%(fine[k],Q[k,2]))
H=x0-np.interp(JS,fine,hs); Z=P[:,2]; sl=[]
for i,n in enumerate(VN):
    j=min(i+1,len(JS)-1); i0=i if j>i else i-1; a=np.degrees(np.arctan2(Z[i0]-Z[j],H[i0]-H[j])); sl.append(a)
    print(f'{n:6s} s {JS[i]:.3f}  x {H[i]:+.3f}  z {Z[i]:.3f}  slope of this vertebra (front end up +) {a:+.1f}'+(f'  bend at its front joint (rear part up +) {sl[-2]-sl[-1]:+.1f}' if i else ''))
json.dump(dict(names=VN,s=JS.tolist(),x=H.tolist(),z=Z.tolist(),slope=sl),open(M.OUT+'side_profile.json','w'))
A,R=M.A,M.R
for r,n in((11,'skull'),(28,'mandible')): q=A[R==r]; print(n,'x',q[:,0].min().round(3),q[:,0].max().round(3),'y',q[:,1].min().round(3),q[:,1].max().round(3),'z',q[:,2].min().round(3),q[:,2].max().round(3))

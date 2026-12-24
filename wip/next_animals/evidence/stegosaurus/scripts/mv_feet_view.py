"""Close views of hands and feet of the mount (own code). grid 0.05 m"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from mv_limb_joints_lib import *
rng=np.random.default_rng(1)
def view(center,size,az,title,res=700):
    c=np.array(list(center)+[0.]); a=np.radians(az); u=np.array([np.cos(a),np.sin(a),0]); n=np.array([-np.sin(a),np.cos(a),0]); P=A-c; m=(np.abs(P@u)<size[0])&(np.abs(P@n)<size[2])&(A[:,2]<size[1]); Q=np.stack([(A[m]-c)@u,A[m][:,2]],1); depth=(A[m]-c)@n; rk=R[m]
    W,H=int(2*size[0]*res),int((size[1]+.03)*res); I=np.full((H,W,3),255,np.uint8); o=np.argsort(-depth); x=((Q[:,0]+size[0])*res).astype(int)[o]; y=((size[1]-Q[:,1])*res).astype(int)[o]; ok=(x>=0)&(x<W)&(y>=0)&(y<H)
    pal=np.array([[(37*k)%180+30,(91*k)%180+30,(151*k)%180+30] for k in range(400)],np.uint8); I[y[ok],x[ok]]=pal[rk[o][ok]%400]; I=Image.fromarray(I); d=ImageDraw.Draw(I)
    for g in np.arange(-size[0],size[0]+.001,.05): X=(g+size[0])*res; d.line([X,0,X,H],fill=(225,225,225) if round(g*100)%10 else (180,200,255))
    for g in np.arange(0,size[1],.05): Y=(size[1]-g)*res; d.line([0,Y,W,Y],fill=(225,225,225) if round(g*100)%10 else (180,200,255)); d.text((1,Y-13),f'{g:.2f}',fill=(0,0,0),font=F)
    d.text((40,2),title,fill=(200,0,0),font=F); return I
# where are the lowest parts?
low=A[:,2]<0.07; print("low parts:")
from scipy.cluster.hierarchy import fcluster,linkage
q=A[low]; k=rng.choice(len(q),min(4000,len(q)),replace=False); q=q[k]; cl=fcluster(linkage(q[:,:2],'single'),.12,'distance')
for c in np.unique(cl): print(c,(cl==c).sum(),q[cl==c].min(0).round(3),q[cl==c].mean(0).round(3),np.ptp(q[cl==c],axis=0).round(3))
P=[view((1.45,.53),(.30,.45,.25),0,'left hand from the right side? x to the right'),view((1.45,.53),(.25,.45,.30),90,'left hand along x'),view((.93,-.5),(.30,.55,.25),0,'right hand, x right'),view((.93,-.5),(.25,.55,.30),90,'right hand along x'),
   view((-.12,.73),(.35,.45,.2),0,'left foot, x right'),view((-.12,.73),(.25,.45,.35),90,'left foot along x'),view((.17,-.2),(.35,.45,.2),0,'right foot, x right'),view((.17,-.2),(.25,.45,.35),90,'right foot along x')]
sheet(P,M.OUT+'feet_view.png',4)

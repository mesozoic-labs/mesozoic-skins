# the table model seen by the camera fitted to the photograph of DINO 2560 (Fig. 11E), next to the photograph
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from head_camwidth import *
from head_render import scene
b=fit(LM,1200); q=b.x; rv,c=look(q[1]*10,q[0]*10,1200,(400,q[5]*100,q[4]*100),q[2]*10); v=np.r_[q[3],rv,c/1000]
k=.809; T=scene(0); L=np.array([.35,.5,.85]); L/=np.linalg.norm(L); cc=v[4:7]*1000; items=[]
for Q,col in T:
    X=Q/k; n=np.cross(X[2]-X[0],X[3]-X[1]); nn=np.linalg.norm(n)
    if nn<1e-6 or X[:,0].mean()<-20: continue
    n/=nn; f=X.mean(0)-cc; d=np.linalg.norm(f); f/=d; n=-n if n@f>0 else n; sh=.3+.45*max(0,n@L)+.35*max(0,-n@f)
    items.append((d,[tuple(map(float,a)) for a in cam(v,X)],tuple(int(min(255,t*sh*1.15)) for t in col)))
items.sort(key=lambda t:-t[0])
im=Image.open(B+'work_head/cl11E_grid.png'); W,H=523,1150; ph=Image.open(B+'work_head/cl11.png').convert('RGB'); kk=ph.width/900; ph=ph.crop((int(470*kk),int(470*kk),int(750*kk),int(1085*kk))).resize((W,H))
m=Image.new('RGB',(W,H),'white'); D=ImageDraw.Draw(m)
for _,p,cl in items: D.polygon(p,fill=cl)
o=Image.blend(ph,m,.45); D=ImageDraw.Draw(o)
S_=Image.new('RGB',(3*W,H),'white'); S_.paste(ph,(0,0)); S_.paste(m,(W,0)); S_.paste(o,(2*W,0)); S_=S_.resize((int(3*W*.8),int(H*.8))); S_.save(B+'work_head/view_front_photo.png'); print(S_.size)

"""sheets of single bones in their own long-axis frame with mm grids. usage: rank,rank,... out"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from sk_render import *
S=load(False); V,F,fr,vr=S['V'],S['F'],S['fr'],S['vr']
def frame(r,hint=None):
    P=V[np.isin(vr,r)]; o=P.mean(0); w,e=np.linalg.eigh(np.cov((P-o).T)); a=e[:,2]
    if a[2]<0: a=-a                      # long axis up
    return o,a
def sheet(rs,out,res=3000,azs=(0,90,180,270),step=0.005,extra_dirs=True):
    rs=list(rs); o,a=frame(rs); f=np.isin(fr,rs); P=V-o
    # reference azimuth 0: viewer in front of the animal looking backward (picture right = animal's left)
    fw=np.array([1.,0,0]); fw=fw-a*(fw@a); fw/=np.linalg.norm(fw)
    ims=[]
    for az in azs:
        t=np.radians(az); d=fw*np.cos(t)+np.cross(a,fw)*np.sin(t)   # direction from the bone to the viewer
        right=np.cross(a,d)
        im,info=render(P,F[f],right,a,res); I=grid(im,info,step,1e4); ims.append(I)
    if extra_dirs:
        for s in (1,-1):
            d=a*s; up=fw; right=np.cross(up,d); im,info=render(P,F[f],right,up,res); ims.append(grid(im,info,step,1e4))
    W=sum(i.size[0] for i in ims); H=max(i.size[1] for i in ims); sh=Image.new('RGB',(W,H),'white'); x=0
    for i in ims: sh.paste(i,(x,0)); x+=i.size[0]
    sh.save(out); print(out,sh.size,'axis',a,'origin',o)
if __name__=='__main__':
    for arg in sys.argv[1:]:
        rs,out,res=arg.split(':'); sheet([int(x) for x in rs.split(',')],OUT+out,res=float(res))

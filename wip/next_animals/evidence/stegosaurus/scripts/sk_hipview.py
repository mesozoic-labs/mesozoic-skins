import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from sk_render import *; import json
z=np.load(OUT+'straight0.npz'); V,F,vr,fr=z['V'],z['F'],z['vr'],z['fr']; J=json.load(open(OUT+'mount_joints.json'))
col={0:(214,150,140),37:(150,200,150),34:(150,200,150),51:(150,170,220),55:(150,170,220),5:(230,220,170),27:(230,220,170)}
def pic(rs,right,up,res,box,name,marks=()):
    m=np.isin(fr,rs); c=np.array([col.get(int(r),(200,200,200)) for r in fr[m]]); im,inf=render(V,F[m],right,up,res,box=box,colors=c); I=grid(im,inf,100,1,fs=12); d=ImageDraw.Draw(I)
    for k in marks:
        p=np.array(J[k]); x=(p@np.array(right)-box[0])*res; y=(box[3]-p@np.array(up))*res; d.ellipse([x-45*res,y-45*res,x+45*res,y+45*res],outline=(255,0,0),width=2)
    I.save(OUT+name); print(name,I.size)
pic([0,37,34,51,55],(0,1,0),(1,0,0),0.9,(-700,700,-450,650),'hip_below.png',('hip_R','hip_L'))   # seen from below? right x up = (0,1,0)x(1,0,0) = (0,0,-1): viewer below
pic([0,37,51],(1,0,0),(0,0,1),0.9,(-450,650,-350,550),'hip_right.png',('hip_R',))
pic([0,37,34,51,55],(0,1,0),(0,0,1),0.9,(-700,700,-350,550),'hip_front.png',('hip_R','hip_L'))
pic([0],(1,0,0),(0,1,0),0.9,(-450,650,-700,700),'hip_top.png',('hip_R','hip_L'))

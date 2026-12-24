"""Backbone line and limb joints of the mounted skeleton drawn on the scan, right side and top (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np, json
from PIL import Image, ImageDraw
import mv_render as M
z=np.load(M.OUT+'column_curve2.npz'); s,p=z['s'],z['p']; L=json.load(open(M.OUT+'limb_fit.json'))
print({k:list(v) if isinstance(v,dict) else v for k,v in list(L.items())[:3]})
F='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/figures/'
def go(u,v,d,box,res,out,pick):
    M.view(u,v,d,box,res,'tmp_ov.png'); I=Image.open(M.OUT+'tmp_ov.png').convert('RGB'); dr=ImageDraw.Draw(I)
    q=lambda P:((P@u-box[0])*res,(box[3]-P@v)*res)
    pts=[q(a) for a in p if s[0]<=a[0]*0+0 or True]; dr.line(pts,fill=(220,0,0),width=3)
    for i in range(0,len(p),max(1,len(p)//40)): x,y=q(p[i]); dr.ellipse([x-3,y-3,x+3,y+3],outline=(220,0,0))
    for k,c in pick.items():
        x,y=q(np.array(c)); dr.ellipse([x-7,y-7,x+7,y+7],outline=(0,70,230),width=3); dr.text((x+9,y-6),k,fill=(0,70,230))
    I.save(F+out); print(out,I.size)
pick={'hip R':(-.159,.045,1.475),'knee R':(.198,-.138,.786),'ankle R':(.100,-.203,.232),'shoulder R':(1.013,-.227,.756),'elbow R':(.802,-.273,.479),'hip L':(-.087,.536,1.468),'knee L':(.024,.733,.731),'ankle L':(-.178,.729,.230),'shoulder L':(1.170,.442,.758),'elbow L':(1.231,.598,.437)}
X,Y,Z=np.eye(3)
go(X,Z,-Y,(-2.4,2.4,-.05,2.95),330,'overlay_backbone_and_joints_mount_right_NHMUK_R36730.png',pick)
go(X,Y,Z,(-2.4,2.4,-1.6,1.4),330,'overlay_backbone_and_joints_mount_top_NHMUK_R36730.png',pick)

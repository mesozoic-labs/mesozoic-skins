import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from sk_render import *
z=np.load(OUT+'straight0.npz'); V,F,vr,fr=z['V'],z['F'],z['vr'],z['fr']
f=np.isin(fr,(11,28)); c=np.where(fr[f][:,None]==11,np.array([[225,205,170]]),np.array([[170,195,225]]))
print('faces',f.sum(), 'skull',(fr==11).sum(),'jaw',(fr==28).sum())
def pic(right,up,box,rs=(11,28),res=2.2):
    k=np.isin(fr,rs); cc=np.where(fr[k][:,None]==11,np.array([[225,205,170]]),np.array([[170,195,225]])); im,inf=render(V,F[k],right,up,res,box=box,colors=cc); return grid(im,inf,50,1,fs=11)
a=pic((1,0,0),(0,0,1),(2370,2790,-880,-580)); b=pic((1,0,0),(0,1,0),(2370,2790,-120,120),(11,)); c=pic((1,0,0),(0,-1,0),(2370,2790,-120,120),(28,)); d=pic((0,1,0),(0,0,1),(-130,130,-880,-580)); e=pic((0,-1,0),(0,0,1),(-130,130,-880,-580))
W=a.size[0]+d.size[0]+6; H=a.size[1]+b.size[1]+c.size[1]+12; I=Image.new('RGB',(W,H),'white'); I.paste(a,(0,0)); I.paste(b,(0,a.size[1]+6)); I.paste(c,(0,a.size[1]+b.size[1]+12)); I.paste(d,(a.size[0]+6,0)); I.paste(e,(a.size[0]+6,d.size[1]+6)); I.save(OUT+'skull_scan.png'); print(I.size)

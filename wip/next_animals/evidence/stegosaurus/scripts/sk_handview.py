import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from sk_render import *
z=np.load(OUT+'straight0.npz'); V,F,vr,fr=z['V'],z['F'],z['vr'],z['fr']
LH=[91,99,100,102,108,109,110,114,115,122,124,162,186]; RH=[161,163,165,166,168,172,174,178,188,207,213,222,224]; RF=[101,113,131,150,164,202,218,221]; LF=[118,137,143,173,192,196,200,208,209]
rng=np.random.default_rng(5); cols=rng.integers(90,240,(300,3))
def tile(rs,extra,right,up,res=1.6,size=(330,330)):
    P=V[np.isin(vr,rs)]; c=P.mean(0); u,v=c@np.array(right),c@np.array(up); w,h=size[0]/res/2,size[1]/res/2
    f=np.isin(fr,rs+extra); im,inf=render(V,F[f],right,up,res,box=(u-w,u+w,v-h+25,v+h+25),colors=cols[fr[f]]); g=grid(im,inf,50,1,fs=10); return g
rows=[]
for nm,rs,ex in (('LH',LH,[66,80]),('RH',RH,[43,59]),('LF',LF,[20]),('RF',RF,[6])):
    P=V[np.isin(vr,rs)]; print(nm,'z %.0f..%.0f x %.0f..%.0f y %.0f..%.0f'%(P[:,2].min(),P[:,2].max(),P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max()))
    rows.append([tile(rs,ex,(1,0,0),(0,0,1)),tile(rs,ex,(0,-1,0) ,(0,0,1)),tile(rs,[],(0,-1,0),(1,0,0))])
W=sum(t.size[0]+6 for t in rows[0]); H=sum(r[0].size[1]+6 for r in rows); I=Image.new('RGB',(W,H),'white'); y=0
for r in rows:
    x=0
    for t in r: I.paste(t,(x,y)); x+=t.size[0]+6
    y+=r[0].size[1]+6
I.save(OUT+'hands_feet.png'); print(I.size)

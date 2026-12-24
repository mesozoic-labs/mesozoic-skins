import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
from balance import *
b=dict(P,S=1.20,T=2.0,Dh=.73,Df=.70,hip=1.432,sh=.785,ahead_h=.44,ahead_f=.39,bobh=.024,bobs=.020,roll=2.2)
for S_,T,Dh,Df,ah,af,hip,sh in((1.20,2.0,.75,.72,.44,.39,1.425,.775),(1.15,2.1,.76,.73,.42,.38,1.43,.785),(1.15,2.1,.75,.73,.43,.385,1.432,.785),(1.15,2.1,.75,.72,.43,.385,1.435,.79),(1.10,2.1,.76,.75,.41,.38,1.435,.785)):
    p=dict(b,S=S_,T=T,Dh=Dh,Df=Df,ahead_h=ah,ahead_f=af,hip=hip,sh=sh); c=check(p,200); r=run(p)
    print(S_,T,Dh,Df,'v %.2f'%(S_/T),{k:[round(float(x),1) for x in v] for k,v in c.items()},'outside',r['com_outside'],r['com_worst'],'sway',r['sway'],'share',r['hind_share'],'cop',r['cop_margin'],'print dist',round(.23*S_+p['W']+af-ah-S_,3))

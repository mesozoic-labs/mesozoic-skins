# roof edges (crest, nasal ridges) and midline of DINO 2560 through the fitted camera
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from head_camwidth import *
LM2=[((62,0,376),None,(210,35)),((803,0,112),None,(372,1140)),((232,-1,398),'crest',(68,252)),((232,1,398),'crest',(380,205)),((112,-1,318),'po',(47,165)),((112,1,318),'po',(399,163)),((560,0,345),None,(322,745)),((330,0,362),None,(250,400))]
Lr=[(68,255),(80,285),(95,310),(105,340),(115,365),(120,395),(130,420),(150,440),(165,480),(185,520),(198,560),(207,610),(218,640),(230,690),(250,725),(258,760),(268,795),(282,830),(300,880)]
Rr=[(380,215),(372,250),(362,275),(355,300),(347,325),(343,350),(340,375),(342,400),(346,425),(348,450),(352,475),(353,520),(350,560),(350,600),(355,650),(358,700),(365,740),(375,780),(380,815),(386,850),(395,890)]
Md=[(225,245),(240,330),(250,400),(262,475),(280,550),(300,620),(310,690),(325,760),(335,830),(345,880)]
def z_roof(x): return float(np.interp(x,[210,230,254,270,300,330,360,390,420,450,480,510,540,570,600,630,660,690,720,750],[380,398,411,407,393,379,374,368,368,365,360,357,355,349,337,325,312,300,285,268]))
res=[]
for L in (LM,LM2):
  for dist in (1000,1200,1500):
    b=fit(L,dist); q=b.x; rv,c=look(q[1]*10,q[0]*10,dist,(400,q[5]*100,q[4]*100),q[2]*10); v=np.r_[q[3],rv,c/1000]
    A=np.array([back(v,p,z_roof) for p in Lr]); e=np.array([back(v,p,z_roof) for p in Rr]); mdl=np.array([back(v,p,lambda x:z_roof(x)-8) for p in Md])
    W=np.array([back(v,p,z_wide) for p in R]); X=np.array([back(v,p,z_wide) for p in Lft]); s=lambda M:M[np.argsort(M[:,0])]; A,e,mdl,W,X=map(s,(A,e,mdl,W,X))
    print('dist',dist,'cost %.0f'%b.cost,'crest %.0f po %.0f'%(q[6]*100,q[7]*100)); 
    for x in (235,260,290,320,350,380,420,460,500,540,580,620,660,700):
        l,r=np.interp(x,A[:,0],A[:,1]),np.interp(x,e[:,0],e[:,1]); print('%d:%.0f(%.0f/%.0f)'%(x,(r-l)/2,r-np.interp(x,mdl[:,0],mdl[:,1]),np.interp(x,mdl[:,0],mdl[:,1])-l),end=' ')
    print('\n   cheeks:',' '.join('%d:%.0f'%(x,(np.interp(x,X[:,0],X[:,1])-np.interp(x,W[:,0],W[:,1]))/2) for x in (780,740,700,660,600,540,480,420,360,330,300,260,220,180,140,100)))

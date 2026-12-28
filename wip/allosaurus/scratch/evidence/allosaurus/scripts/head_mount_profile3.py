import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from head_mount_profile2 import *
K=lambda v:(lambda x:v)
for n,p,y in (('maxilla rising process, end',(665,677),62),('same, lower edge',(660,690),62),('nasal lower edge above it',(655,632),55),('naris rear upper corner L',(398.9,730),40),('antorbital front L',(542,792),60),('maxillary opening front low',(466,848),68),('maxillary opening top',(455,803),62),('maxillary opening rear low',(505,873),68)):
    print(n,'y',y,on(cL,p,K(y),1,400))
for n,p,y in (('naris rear upper corner R',(985,615),40),('naris rear R (inner bend)',(1006,668),42),('antorbital front R',(902.7,665),60)):
    print(n,'y',y,on(cR,p,K(y),-1,500))
# naris: outline of the near opening in the right photo (z2 crop: origin 960,560 zoom 3.6)
nar=[(110,185),(230,185),(330,225),(440,262),(560,300),(640,350),(690,420),(700,500),(665,570)]
print('naris upper rim R (y 25)',[on(cR,(960+a/3.6,560+b/3.6),K(25),-1,550) for a,b in nar])
low=[(158,385),(240,420),(330,480),(420,500),(540,500),(610,560),(660,600)]
print('naris lower rim R (y 48)',[on(cR,(960+a/3.6,560+b/3.6),K(48),-1,550) for a,b in low])
narL=[(1005,140),(900,125),(830,175),(690,240),(540,285),(530,225),(470,320),(360,430),(290,490),(285,540),(290,575)]
print('naris upper/front rim L (y 25)',[on(cL,(40+a/2.8,680+b/2.8),K(25),1,550) for a,b in narL])
lowL=[(925,385),(840,440),(690,500),(560,520),(500,560),(400,620),(300,650),(200,690)]
print('naris lower rim L (y 48)',[on(cL,(40+a/2.8,680+b/2.8),K(48),1,550) for a,b in lowL])

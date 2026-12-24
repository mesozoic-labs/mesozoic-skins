import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import label_view as L, numpy as np
W=sys.argv[1]
Y,Z,X=L.Y,L.Z,L.X
neck=[11,28,40,92,85,83,35,82,68,67,57,44,47,31,36,29,32,24,15,3,22,26,30,0]
s=np.isin(L.R,neck)
L.view(Y,Z,X,(-.235,-.09,-.095,.012),12000,W+'/sp_neck.png',s)
L.view(Y,Z,X,(-.125,.01,-.05,.05),12500,W+'/sp_back.png',s)
tail=[0,8,41,45,52,17,53,70,33,84,87,95,96,94,54,106,105,74,111,120,125,128,139,144,148,170,129,146,203,206,204,215,216,223,225]
s=np.isin(L.R,tail)
L.view(Y,Z,X,(.0,.14,-.005,.075),12000,W+'/sp_tail1.png',s)
L.view(Y,Z,X,(.12,.22,.045,.13),12000,W+'/sp_tail2.png',s)

import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from mv_neckreg import *
jobs=[('C6','12.1',f12,(1230,200,1360,330),1.0),('C2','12.1',f12,(850,110,950,210),1.0),
('C3','10.1',f10,(800,320,890,430),.84),('C2','10.1',f10,(740,310,830,410),.84),
('C2','10.2',f10,(660,1010,750,1110),.84),('C6','10.2',f10,(980,870,1070,970),.84),('C7','10.2',f10,(1090,870,1180,970),.84),('C4','10.2',f10,(770,930,850,1010),.84)]
dark=np.where(f10>95,95,f10)
jobs+=[('C3','neutral',dark,(760,470,810,520),.84),('C4','neutral',dark,(830,480,880,540),.84),('C5','neutral',dark,(900,490,980,560),.84),('C6','neutral',dark,(1000,500,1070,580),.84),('C2','neutral',dark,(680,490,740,560),.84),
('C3','neutral_b',dark,(740,830,800,890),.84),('C4','neutral_b',dark,(810,830,880,890),.84),('C5','neutral_b',dark,(890,840,970,920),.84),('C2','neutral_b',dark,(670,840,740,910),.84)]
want=sys.argv[1:]
o={}
for n,lab,I,box,sc in jobs:
    if want and lab not in want: continue
    T,M,_=patch(f12,poly[n])
    h=max(T.shape)*sc*1.25
    bx=list(box)
    b=search(T,M,I,range(-45,75,3),sc,bx); b=search(T,M,I,np.arange(b[1]-3,b[1]+3.1,0.5),sc,bx)
    print(n,lab,round(float(b[0]),2),float(b[1]),round(float(b[2])),round(float(b[3])),flush=True); o[n+'|'+lab]=[float(x) for x in b[:4]]
json.dump(o,open(D+'reg2_%s.json'%('_'.join(want) or 'all'),'w'))

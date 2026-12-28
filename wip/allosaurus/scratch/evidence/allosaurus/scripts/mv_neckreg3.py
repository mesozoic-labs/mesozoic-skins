import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from mv_neckreg import *
from scipy.ndimage import zoom as z
s=0.4
A=z(f12,s,order=1); B=z(f10,s,order=1)
# skull in panel 12.2: whole head left of the neck
P=[(40,820),(60,760),(120,720),(230,690),(330,620),(430,555),(520,520),(640,530),(730,560),(745,640),(745,730),(800,790),(900,850),(870,900),(760,960),(560,1070),(380,1085),(200,1060),(90,990),(45,900)]
T,M,(x0,y0)=patch(A,[(x*s,y*s) for x,y in P],2)
print('template centre',(x0+T.shape[1]/2)/s,(y0+T.shape[0]/2)/s)
def run(lab,I,box,sc):
    bx=[int(v*s) for v in box]
    b=search(T,M,I,range(-70,75,5),sc,bx); b=search(T,M,I,np.arange(b[1]-5,b[1]+5.1,0.5),sc,bx)
    print('skull',lab,round(float(b[0]),2),float(b[1]),round(float(b[2]/s)),round(float(b[3]/s)),flush=True)
run('12.1',A,(350,150,750,420),1.0)
run('10.1',B,(250,200,560,460),.84)
run('10.2',B,(480,1100,800,1500),.84)
dark=np.where(B>95,95,B)
run('neutral_a',dark,(300,500,500,800),.84)
run('neutral_b',dark,(300,850,500,1150),.84)

import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import numpy as np, gait
from gait import *
def show(P,step=.05):
    for k in('LH','LF'):
        print(k,' t   q  down   x     lift  pitch | upper lower  inner  meta | jx jz')
        for i in range(int(round(1/step))):
            q=i*step; t=(q+P['phase'][k])%1; a=limb(t,P,k)
            print('  %.2f %.2f %d %6.3f %5.3f %6.1f | %6.1f %6.1f %6.1f %6.1f | %6.3f %.3f'%(t,q,a['down'],a['x'],a['z'],a['pitch'],a['up'],a['low'],a['inn'],a['meta'],a['jx'],a['jz']))
if __name__=='__main__':
    p=dict(P)
    for a in sys.argv[1:]:
        k,v=a.split('='); p[k]=float(v)
    print({k:tuple(round(float(x),1) for x in v) for k,v in check(p).items()}); show(p)

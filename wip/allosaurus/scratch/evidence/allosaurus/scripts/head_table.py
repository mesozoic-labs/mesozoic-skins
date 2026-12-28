import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from head_model import *
for x in XS: print(x,'UPPER',flesh(x),'\n     JAW',jaw(x) if x>-46 else '')
for t in UT+LT: print(t['id'],'x %.0f y %.0f z %.0f yaw %.0f out %.0f base %.1fx%.1f tip %s lean %.0f'%(t['x'],t['y'],t['z'],t['yaw'],t['out'],t['b'],t['w'],tuple(round(v) for v in t['tip']),t['lean']))

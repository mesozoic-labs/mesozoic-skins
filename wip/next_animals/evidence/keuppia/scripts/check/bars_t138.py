"""Measure the printed scale bars and the shell pair on Treatise Online 138, fig. 31 (page 45 of the pdf at 600 dpi)."""
import numpy as np
from PIL import Image
im=np.asarray(Image.open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_check/t138_p-45.png').convert('RGB')).astype(int)
def bar(box,vert=True,thr=70):
    x0,y0,x1,y1=box
    a=im[y0:y1,x0:x1].max(axis=2)
    dark=a<thr
    prof=dark.sum(axis=1 if vert else 0)
    return prof
# 2a bar about x 590-612, y 4560-4650 on the 600 dpi page (3x of the small picture 197-204, 1521-1549)
prof=bar((585,4520,620,4700)); rows=np.where(prof>=10)[0]; print('2a bar rows',rows.min()+4520,rows.max()+4520,'len',rows.max()-rows.min()+1)
prof=bar((1900,3240,2500,3300),vert=False); cols=np.where(prof>=6)[0]; print('2b bar cols',cols.min()+1900,cols.max()+1900,'len',cols.max()-cols.min()+1)
prof=bar((590,2080,620,2260)); rows=np.where(prof>=10)[0]; print('1a bar',rows.min()+2080,rows.max()+2080,'len',rows.max()-rows.min()+1)
prof=bar((1840,940,1875,1420)); rows=np.where(prof>=8)[0]; print('1b bar',rows.min()+940,rows.max()+940,'len',rows.max()-rows.min()+1)
Image.fromarray(im[4500:4760,540:760].astype('uint8')).resize((880,1040),0).save('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_check/bar2a.png')
Image.fromarray(im[3200:3340,1780:2520].astype('uint8')).resize((1480,280),0).save('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_check/bar2b.png')

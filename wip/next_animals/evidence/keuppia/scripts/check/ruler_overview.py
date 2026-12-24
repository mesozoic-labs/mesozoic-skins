"""Tick spacing of the ruler that lies beside the holotype in the uncropped photograph embedded in Treatise Online 138, fig. 31,2a."""
import numpy as np
from PIL import Image
o=np.asarray(Image.open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_check/t138img/i-005.png').convert('L')).astype(float)
H,W=o.shape; print(W,H)
# strips along the ruler: find the period for windows of 128 rows, for each column 855..885
def period(y0,y1,x0,x1):
    s=o[y0:y1,x0:x1]; s=s-np.array([np.convolve(np.pad(c,6,'edge'),np.ones(13)/13,'valid') for c in s.T]).T
    n=8192; F=np.abs(np.fft.rfft(s*np.hanning(y1-y0)[:,None],n,axis=0)).sum(1); f=np.fft.rfftfreq(n)
    m=(f>1/8)&(f<1/1.9*0.99); k=np.argmax(F*m); return 1/f[k],F[k]/np.median(F[m])
for y0 in range(180,1040,60):
    best=max(((period(y0,y0+110,x,x+6)+(x,)) for x in range(840,905,2)),key=lambda t:t[1])
    print(y0,y0+110,'x',best[2],'period px %.3f'%best[0],'peak/median %.1f'%best[1])

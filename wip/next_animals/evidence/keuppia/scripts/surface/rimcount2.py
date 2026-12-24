import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import find_peaks
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
im=np.asarray(Image.open(b+'papers/tramacere2014_hairy/img/h-000.png').convert('RGB')).astype(float)[0:262,0:463]
g=im.mean(-1)
def ell(cx,cy,ax,ay,f,nt=2880):
    t=np.linspace(0,2*np.pi,nt,endpoint=False)
    return ndi.map_coordinates(g,[cy+f*ay*np.sin(t),cx+f*ax*np.cos(t)],order=1)
def spec(sig,lo,hi):
    s=sig-ndi.gaussian_filter1d(sig,60,mode='wrap'); s=s/(ndi.uniform_filter1d(np.abs(s),200,mode='wrap')+1e-6)
    F=np.abs(np.fft.rfft(s)); k=np.arange(len(F)); 
    return s,F
# big sucker ellipse in original px: centre (142.5,153.9), semi axes 89.5, 96.9 ; orientation ignored
for nm,cx,cy,ax,ay in [('big',142.5,153.9,89.5,96.9),('mid',333.6,220,82.6,84)]:
    for f in (0.93,0.96,0.985,0.99):
        s,F=spec(ell(cx,cy,ax,ay,f),0,0)
        band=F[40:160]; top=np.argsort(band)[::-1][:6]+40
        pk,_=find_peaks(ndi.gaussian_filter1d(s,3,mode='wrap'),prominence=0.5); print(nm,'rim f',f,'spectral peaks',sorted(top.tolist()),'peaks counted',len(pk))
    for f in (0.55,0.65,0.72,0.78):
        s,F=spec(ell(cx,cy,ax,ay,f),0,0)
        band=F[15:120]; top=np.argsort(band)[::-1][:6]+15
        pk,_=find_peaks(-ndi.gaussian_filter1d(s,5,mode='wrap'),prominence=0.6); print(nm,'dish f',f,'spectral peaks',sorted(top.tolist()),'grooves counted',len(pk))
u=Image.open(b+'work_surface/sucker/unwrap_big.png').crop((900,0,1440,110)).resize((540*3,330),Image.LANCZOS); u.save(b+'work_surface/sucker/u_zoom.png')

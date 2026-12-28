# Magnification of panels F and G against E, D against C, B against A (Hendrickx et al. 2022 Fig. 9), full picture 1894 px wide.
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.feature import match_template
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
im=Image.open(B+'papers/hendrickx2022/figs/p17-000.png').convert('L'); y0=int(im.height*0.33)
def hp(a,s=14): return a-ndi.gaussian_filter(a,s)
def best(bb,sb,scales,name,hps=14):
    b=hp(np.asarray(im.crop(bb),float),hps); r=[]; sm=im.crop(sb)
    for s in scales:
        t=sm.resize((int(sm.width/s),int(sm.height/s)),Image.LANCZOS); t=hp(np.asarray(t,float),hps)
        if t.shape[0]>=b.shape[0] or t.shape[1]>=b.shape[1]: continue
        m=match_template(b,t); i=np.unravel_index(m.argmax(),m.shape); r.append((round(float(m.max()),3),round(float(s),2),int(i[1]+bb[0]),int(i[0]+bb[1])))
    r.sort(reverse=True); print(name,r[:5])
E=(14,y0+52,970,y0+618)
best(E,(14,y0+640,860,y0+950),np.arange(3.2,4.4,0.02),'F in E')
best(E,(1000,y0+500,1870,y0+950),np.arange(5.6,7.8,0.03),'G in E')
k=1894/1700
best((int(960*k),int(130*k),int(1180*k),int(360*k)),(int(1420*k),int(95*k),int(1688*k),int(380*k)),np.arange(2.6,3.4,0.01),'D in C')
best((int(12*k),int(16*k),int(796*k),int(203*k)),(int(14*k),int(260*k),int(660*k),int(450*k)),np.arange(2.3,2.7,0.01),'B in A')

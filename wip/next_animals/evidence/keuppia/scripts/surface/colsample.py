import numpy as np
from PIL import Image
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/'
a=np.asarray(Image.open(b+'allen/c11A.png').convert('RGB')).astype(float)
def s(n,x0,y0,x1,y1,A=a):
    p=A[y0:y1,x0:x1].reshape(-1,3); L=p.mean(1); hi=p[L>=np.percentile(L,85)]; lo=p[L<=np.percentile(L,15)]
    print('%-34s mid %s  pale15%% %s  dark15%% %s'%(n,np.median(p,0).astype(int),np.median(hi,0).astype(int),np.median(lo,0).astype(int)))
print('Octopus bimaculoides, living, daylight strobe (Allen 2014 Fig. 9A)')
s('mantle side, patches+grooves',200,430,480,700); s('mantle top',330,195,480,260); s('mantle underside edge',250,770,380,798); s('orange patch 1',190,370,225,420); s('orange patch 2',300,520,330,560)
s('head/eye skin',560,170,600,260); s('funnel',560,400,620,470); s('funnel tip',580,515,625,560); s('arm base patches',700,760,900,850); s('web between arms (dark)',800,200,1000,280)
s('eye white',640,250,672,272); s('pupil',625,232,655,246)
c=np.asarray(Image.open(b+'allen/c4.png').convert('RGB')).astype(float)
print('Octopus vulgaris, living (Allen 2014 Fig. 2A-C)')
s('A skin above eye',250,90,420,150,c); s('A skin below eye',200,300,360,380,c); s('A iris upper',250,185,330,210,c); s('A iris lower',250,240,320,265,c); s('B papillae pale',560,130,700,200,c); s('C papilla tips',1150,290,1190,340,c)

"""Colours of a living smooth-skinned octopus (Callistoctopus xiaohongxu, Zheng et al. 2022 Fig. 5) and how see-through its web is."""
import numpy as np
from PIL import Image
im=Image.open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/zheng5.png').convert('RGB'); a=np.asarray(im).astype(float)
def s(n,x0,y0,x1,y1):
    p=a[y0:y1,x0:x1].reshape(-1,3); L=p.mean(1); m=np.median(p,0)
    print('%-46s mid %s  pale10%% %s  dark10%% %s'%(n,m.astype(int),np.median(p[L>=np.percentile(L,90)],0).astype(int),np.median(p[L<=np.percentile(L,10)],0).astype(int))); return m
print('A living, on a white tray, daylight-blue light')
tray=s('tray, bare',560,60,690,130); s('tray lower right',600,400,700,490)
s('mantle back, middle',310,110,400,190); s('mantle side',268,110,300,170); s('mantle pale part near head',330,180,400,230); s('head between the eyes',320,240,370,280)
s('arm back, near base (left)',120,230,200,262); s('arm back lower',300,400,340,450); s('arm back right',510,200,560,235); s('arm back tip half',600,85,660,105)
w1=s('web over the tray (left)',165,290,230,320); w2=s('web over the tray (lower left)',215,405,275,445); s('web near the arm bases',250,320,300,345); s('sucker side of coiled arm',400,360,415,440); s('eye',283,238,300,258)
print('   web / tray per channel',np.round(w1/tray,2),np.round(w2/tray,2))
print('B living, against a dark tank wall')
bg=s('dark background beside the web',770,300,830,350); s('dark background right',1180,60,1240,120)
w=[s('web field 1 (top left)',945,120,1000,160),s('web field 2 (top right)',1085,110,1130,150),s('web field 3 (left)',925,215,960,245),s('web field 4 (right)',1120,240,1170,280)]
su=s('suckers, lit',1030,100,1060,180); s('arm back pale at the tip',938,440,960,460); s('strand in web',1100,60,1112,90)
for v in w: print('   opacity against suckers = (web-bg)/(sucker-bg)',np.round((v-bg)/(su-bg),2))

"""Colour of the clear skin between the dots so that skin + dots average to the recommended colour (linear light). Dots: disc, 55 % opaque."""
import sys, json, numpy as np; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from db import *
lin=lambda c: np.where(np.array(c)/255<=.04045,np.array(c)/255/12.92,((np.array(c)/255+.055)/1.055)**2.4)
srgb=lambda l: np.where(l<=.0031308,12.92*l,1.055*np.clip(l,0,None)**(1/2.4)-.055)*255
d=load(); R=d['recommendation']; C=R['colors']; rng=np.random.default_rng(5)
kinds=[('yellow',.35,(.06,.12)),('orange',.30,(.06,.12)),('red_brown',.22,(.10,.20)),('dark_brown',.13,(.15,.30))]
def cover(n,openshare,tip=False,mm=6,px=40):
    H=mm*px; T=np.ones((H,H)); A=np.zeros((H,H,3)); yy,xx=np.mgrid[0:H,0:H]; N=int(n*mm*mm)
    for name,share,(lo,hi) in kinds:
        m=int(N*share); op=rng.uniform(0,1,m)<openshare; r=np.where(op,rng.uniform(lo,hi,m),rng.uniform(.02,.04,m))/2*px
        if tip: r=np.where(op,rng.uniform(.03,.05,m),rng.uniform(.012,.020,m))/2*px
        for x,y,q in zip(rng.uniform(0,H,m),rng.uniform(0,H,m),r):
            x0,x1,y0,y1=int(max(0,x-q-1)),int(min(H,x+q+2)),int(max(0,y-q-1)),int(min(H,y+q+2)); s=(xx[y0:y1,x0:x1]-x)**2+(yy[y0:y1,x0:x1]-y)**2<q*q
            A[y0:y1,x0:x1][s]=A[y0:y1,x0:x1][s]*.45+.55*lin(C['dots'][name]); T[y0:y1,x0:x1][s]*=.45
    return T.mean(),A.reshape(-1,3).mean(0)
out={}
for key,n,o,tip in [('back',230,.6,False),('mantle_end',230,.7,False),('side',200,.4,False),('belly',80,.1,False),('head_top',230,.65,False),('arm_back',230,.6,False),('arm_far_half',500,.35,False),('arm_tip',1400,.3,True),('web_outside',120,.4,False),('fin_upper',120,.4,False)]:
    t,a=cover(n,o,tip); b=srgb((lin(C[key]['value'])-a)/t); out[key]=[int(np.clip(round(float(x)),0,255)) for x in b]; print(key,'light let through',round(float(t),2),'needed base',np.round(b).astype(int),'target',C[key]['value'])
json.dump(out,open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/base.json','w'))

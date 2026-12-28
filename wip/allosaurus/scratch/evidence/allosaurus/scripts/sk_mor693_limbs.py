# thickness of the flesh of the legs and arm of MOR 693 in the side view of Chure and Loewen 2020 Fig. 3E: sections square to the line between two joints
import numpy as np
EV='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
m=np.load(EV+'work_skel/cl2020/mor693_mask.npz')['m']; PX=480.5
def sec(A,B,fr,lim=200):
    A,B=np.array(A,float),np.array(B,float); u=(B-A)/np.hypot(*(B-A)); n=np.array([-u[1],u[0]])
    out=[]
    for f in fr:
        p=A+f*(B-A); r=[]
        for s in(1,-1):
            d=0
            while d<lim:
                q=p+s*n*d; x,y=int(round(q[0])),int(round(q[1]))
                if not(0<=y<m.shape[0] and 0<=x<m.shape[1]) or not m[y,x]: break
                d+=0.5
            r.append(d)
        out.append((f,round(r[0]/PX*1000),round(r[1]/PX*1000)))
    return out
for n,A,B in [('left shank',(1812,610),(1520,765)),('left metatarsus',(1520,765),(1474,942)),('right shank',(2085,505),(2085,850)),('right metatarsus',(2085,850),(2207,940)),('forearm',(2372,510),(2412,605)),('left thigh',(1857,288),(1812,610)),('right thigh',(1980,330),(2085,505))]:
    L=np.hypot(B[0]-A[0],B[1]-A[1])/PX*1000
    print(n,'length',round(L),'mm (share of the length, one side mm, other side mm):',sec(A,B,[0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1]))

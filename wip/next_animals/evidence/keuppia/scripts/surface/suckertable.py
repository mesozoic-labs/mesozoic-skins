"""Sucker table for a 190 mm arm of Keuppia: rim diameter against distance from the mouth, count that follows from it."""
import numpy as np, json
A=np.array([10,20,30,40,50,60,70,80,90,100,110,120,130,140,150,160,170,180,185,188,190.])
D=np.array([1.6,2.4,3.0,3.3,3.4,3.4,3.3,3.1,2.7,2.3,2.0,1.75,1.55,1.35,1.2,1.0,.8,.5,.3,.15,.05])
W=np.interp(A,[0,20,40,60,80,100,120,140,160,175,185,190],[9.2,9.0,8.7,8.4,7.3,5.4,4.5,3.8,3.0,2.0,1.2,.1])
f=lambda k: np.interp(k,A,D)
def count(q1,q2,end=190.):
    a=A[0]; n=[a]
    while a<end-.05:
        a+= (q1 if a<80 else q2)*max(f(a),.05); n.append(a)
    return np.array(n)
for q in [(1.0,1.0),(1.2,1.1),(1.5,1.2),(1.8,1.3)]:
    n=count(*q); k=f(n); print(q,'per row all',len(n),' >=0.3 mm:',int((k>=.3).sum()),' >=0.8 mm:',int((k>=.8).sum()),' both rows >=0.3:',2*int((k>=.3).sum()))
print('d/w',np.round(D/W,2))
json.dump(dict(A=A.tolist(),D=D.tolist(),W=np.round(W,1).tolist()),open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_surface/suckertable.json','w'))

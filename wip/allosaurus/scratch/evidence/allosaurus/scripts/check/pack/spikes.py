import json,numpy as np
F='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
S=json.load(open(F+'skeleton.json'))['outlines']; H=json.load(open(F+'head.json'))['outlines']
def excursions(P,gap=5.0,minlen=6.0,maxlen=70.0):
    """pieces of a closed line that go out and come back within gap mm: (start, end, how far they reach)"""
    n=len(P); Q=np.r_[P,P]; seg=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; out=[]
    for i in range(n):
        for j in range(i+2,min(i+16,i+n-2)):
            d=np.hypot(*(Q[j]-Q[i])); L=seg[j]-seg[i]
            if d<gap and L>2.2*minlen and L<maxlen*2 and L>3.2*d:
                m=Q[i:j+1]; reach=np.hypot(*(m-(Q[i]+Q[j])/2).T).max(); out.append((i,j,round(float(reach),1),round(float(d),1)))
    # keep the longest of nested ones
    out.sort(key=lambda t:-t[2]); keep=[]
    for a in out:
        if not any(a[0]<=b[1] and a[1]>=b[0] for b in keep): keep.append(a)
    return keep
if __name__=='__main__':
    for nm,O in (('skel',S),('head',H)):
        for k,o in O.items():
            P=o.get('points')
            if not P or len(P)<25 or not isinstance(P[0],list): continue
            if any(q[0] is None or q[1] is None for q in P): continue
            P=np.array(P,float); e=excursions(P)
            if e: print(nm,k,len(P),[(a,b,r,d,P[(a+b)//2%len(P)].round(0).tolist()) for a,b,r,d in e][:10])

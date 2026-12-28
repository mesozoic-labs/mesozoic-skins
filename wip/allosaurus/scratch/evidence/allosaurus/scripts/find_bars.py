# find scale bars (long thin horizontal lines with ticks) on the Madsen 1976 plates
import sys,numpy as np
from PIL import Image
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f).convert('L')).astype(int); m=a<150; out=[]
    for y in range(a.shape[0]):
        r=np.concatenate([[0],m[y].astype(int),[0]]); d=np.diff(r); s=np.where(d==1)[0]; e=np.where(d==-1)[0]
        for p,q in zip(s,e):
            if 90<q-p<460: out.append((y,p,q-1,q-p))
    # merge rows
    g=[]
    for o in out:
        if g and abs(g[-1][-1][0]-o[0])<=2 and abs(g[-1][-1][1]-o[1])<12: g[-1].append(o)
        else: g.append([o])
    print(f,[(k[0][0],min(i[1] for i in k),max(i[2] for i in k),max(i[2] for i in k)-min(i[1] for i in k)) for k in g][:6])

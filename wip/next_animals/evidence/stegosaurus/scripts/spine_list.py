import numpy as np,sys
W=sys.argv[1]
rows=np.load(W+'/comp_rows.npy')
# candidates: compact pieces (3rd extent / 1st extent large) near the axial line
sel=[]
for r in rows:
    k=int(r[0]); a,b,c=r[4:7]; 
    if k in(0,11,28): continue
    if a<0.006: continue
    if c/a<0.30: continue
    x,y,z=r[7:10]
    sel.append((y,k,int(r[2]),a,b,c,x,z))
sel.sort()
for s in sel: print('y %.4f rank %3d n%5d ext %.4f %.4f %.4f  x %.4f z %.4f'%(s[0],s[1],s[2],s[3],s[4],s[5],s[6],s[7]))

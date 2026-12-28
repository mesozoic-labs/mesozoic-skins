# Load the ASCII PLY scan of the Allosaurus skin cast (UMNH VP C481, M3#902) and store it as npz.
import sys, numpy as np
src, dst = sys.argv[1], sys.argv[2]
with open(src) as f:
    nv = nf = 0
    while True:
        l = f.readline().strip()
        if l.startswith('element vertex'): nv = int(l.split()[-1])
        if l.startswith('element face'): nf = int(l.split()[-1])
        if l == 'end_header': break
    V = np.loadtxt(f, dtype=np.float32, max_rows=nv, usecols=(0,1,2))
    F = np.loadtxt(f, dtype=np.int32, max_rows=nf, usecols=(1,2,3))
print(V.shape, F.shape, V.min(0), V.max(0))
np.savez_compressed(dst, v=V, f=F)

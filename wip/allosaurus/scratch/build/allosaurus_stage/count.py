import sys, numpy as np, bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import stage
rng=np.random.default_rng(5)
ends={}
for l,s in stage.TREES.items():
    w,e=stage.tree(rng,s); ends[l]=len(e); print(l,len(e),"wood faces",len(w[1]))
for n,m in (("cords",stage.cords),("fans",stage.fans)): print(n,[len(m(rng)[1]) for _ in range(3)])
got=[]
class Stop(Exception): pass
import collections
def put(*a): pass

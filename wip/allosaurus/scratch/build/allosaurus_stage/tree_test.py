import sys,time,bpy,numpy as np
from sculptkit import studio
import stage
bpy.ops.wm.read_factory_settings(use_empty=True)
s=studio.cycles((1500,700),16); s.cycles.use_adaptive_sampling,s.cycles.adaptive_threshold=True,0.03
rng=np.random.default_rng(5); t=time.time()
keep=stage._standing
stage._standing=lambda r:[(l,x,0,1.0) for l,x in zip("ABCTHYGFD",np.cumsum([0,12,12,10,9,8,8,9,8]))]
stage.land=lambda x,y:0*x
stage._grow(rng,1.0); print("grown",round(time.time()-t,1))
g=studio.plain_material("g",(0.4,0.33,0.22),0.9); q=200*np.array([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)]); studio.put(studio.shape("g",q,[(0,1,2,3)],g),(0,0,0))
for c in bpy.data.collections:
    if c.name.startswith("tree"): print(c.name,[ (o.name,len(o.data.vertices)) for o in c.objects])
stage.light()
studio.camera("c",(38,0,8),60,65,1,42); studio.shoot("pics/trees.png"); print(round(time.time()-t,1))

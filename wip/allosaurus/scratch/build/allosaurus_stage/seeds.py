import bpy, time, sys, resource
import stage
for seed, full in ((1, 0.05), (2, 0.0), (7, 2.0)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t=time.time(); g=stage.ground(seed, full); stage.light(); print(seed, full, "built",round(time.time()-t,1),len(bpy.data.objects),"objects",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6, flush=True)

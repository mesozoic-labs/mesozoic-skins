import bpy, time, sys, resource, os
bpy.ops.wm.read_factory_settings(use_empty=True)
import stage
t=time.time(); g=stage.ground(); stage.light(); print("built",round(time.time()-t,1),g.name,[m.name for m in g.modifiers],len(bpy.data.objects),"objects",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
p="/tmp/claude-0/s/175075497205/scratchpad/build/allosaurus_stage/pics/size.blend"; bpy.ops.wm.save_as_mainfile(filepath=p,compress=True); print(os.path.getsize(p)/1e6,"MB")

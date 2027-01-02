import bpy,sys,time,os,resource
import stage
t=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); stage.ground(); stage.light(); print("built in",round(time.time()-t,1),"s, peak",round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2),"GB")
f="pics/size.blend"; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f),compress=True); print("whole",os.path.getsize(f)/1e6)
n={}
for m in bpy.data.meshes: n[m.name.split(".")[0]]=n.get(m.name.split(".")[0],0)+len(m.vertices)
print(sorted(n.items(),key=lambda k:-k[1])[:16]); print(len(bpy.data.objects),"objects",len(bpy.data.images),"images")
for what in ("water","plain","land","ground"):
    me=bpy.data.objects[what].data; bpy.data.objects.remove(bpy.data.objects[what]); bpy.data.meshes.remove(me); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f),compress=True); print("without",what,os.path.getsize(f)/1e6)
for i in list(bpy.data.images): bpy.data.images.remove(i)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f),compress=True); print("without images",os.path.getsize(f)/1e6)

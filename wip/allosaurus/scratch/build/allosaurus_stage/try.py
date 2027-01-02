"""try.py OUT.png [VIEW ...] [--size 640x360] [--samples 16] [--bare] [--full 1.0]: the stage with the clay animal.

VIEW is a name of stage.CAMERAS or 'x,y,z:distance,azimuth,elevation,lens[,fstop]'. Several views make a sheet."""
import argparse, sys, time, resource
from pathlib import Path
import bpy
from PIL import Image
from sculptkit import studio
import animal_in

p = argparse.ArgumentParser()
p.add_argument("out"); p.add_argument("views", nargs="*"); p.add_argument("--size", default="640x360"); p.add_argument("--samples", type=int, default=16)
p.add_argument("--bare", action="store_true"); p.add_argument("--full", type=float, default=1.0); p.add_argument("--save"); p.add_argument("--columns", type=int, default=2)
p.add_argument("--shift", type=float, default=0.0); p.add_argument("--set", nargs="*", default=[]); p.add_argument("--keep", action="store_true"); p.add_argument("--px", type=float); p.add_argument("--bed", action="store_true"); p.add_argument("--noise", type=float, default=0.03)
o = p.parse_args()
t0 = time.time()
def cpu(): u = resource.getrusage(resource.RUSAGE_SELF); return u.ru_utime + u.ru_stime
def say(x): print(f"{time.time() - t0:5.0f} s  {cpu():5.0f} s of a core  {x}", flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
import stage
for s in o.set:  # NAME=VALUE for trials
    k, v = s.split("=", 1); setattr(stage, k, eval(v))
if o.bed: stage._grow = stage._strewn = lambda *a: None
if not o.bare: animal_in.clay()
say("animal")
scene = studio.cycles(tuple(int(k) for k in o.size.split("x")), o.samples)
scene.cycles.use_adaptive_sampling, scene.cycles.adaptive_threshold = True, o.noise
stage.ground(full=o.full) if "full" in stage.ground.__code__.co_varnames else stage.ground()
say("ground")
stage.light()
if o.px: bpy.data.objects["ground"].modifiers["relief"].adaptive_pixel_size = o.px
made = []
for name in o.views or list(stage.CAMERAS):
    if name in stage.CAMERAS: view = stage.CAMERAS[name]
    else:
        at, rest = name.split(":"); rest = [float(k) for k in rest.split(",")]
        view = (tuple(float(k) for k in at.split(",")), *rest)
    at = (view[0][0] + o.shift, *view[0][1:])
    studio.camera("c_" + name.replace(",", "_")[:20], at, *view[1:])
    one = f"{o.out}.{len(made)}.png"; studio.shoot(one); made.append(one); say(name)
ims = [Image.open(k).convert("RGB") for k in made]
c = min(o.columns, len(ims)); rows = [ims[i:i + c] for i in range(0, len(ims), c)]
studio.page(rows).save(o.out)
if not o.keep:
    for k in made: Path(k).unlink()
if o.save:
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(o.save).resolve()), compress=True); say(f"{Path(o.save).stat().st_size / 1e6:.1f} MB")
say(f"peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.2f} GB")

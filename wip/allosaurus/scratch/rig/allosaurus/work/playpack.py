"""playpack.py : build/final once more with places in a picture for every point, which the playground's tool wants even for parts of one plain color: build/play_pack/. The places themselves do not count, the tool lays such parts out as seen from the side."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from final import *
import shutil
from skins import write_skn
b = bones(); made, w = skins(b); to = R / "build/play_pack"; shutil.rmtree(to, ignore_errors=True); shutil.copytree(R / "build/final", to, ignore=shutil.ignore_patterns("check")); order = list(b)
at, turned = np.array([b[n].at for n in order], float), np.tile([1.0, 0, 0, 0], (len(order), 1))
for n, (v, f) in made.items():
    far = np.ptp(made["hide"][0][:, 0]); uv = np.column_stack([(v[:, 0] - made["hide"][0][:, 0].min()) / far, v[:, 2] / far]); write_skn(to / "demo_skin" / f"{n}.skn", v, f, np.asarray(w[n], np.float32), order, at, turned, uv.astype(np.float32))
model = rig.load(to / "adult.xml"); print("packed", model.nskin, "skins with", model.nskintexvert, "places for", model.nskinvert, "points")

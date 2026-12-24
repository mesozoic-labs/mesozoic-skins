"""The Keuppia rows of examples.shared.swim_sensitivity (the module itself runs both swimmers). usage: sens.py REPO"""
import sys, os, time
repo = sys.argv[1]; sys.path.insert(0, repo); os.chdir(repo)
from examples.shared.swim_sensitivity import cases, trials
t0 = time.time()
for group, factor in cases("keuppia_levante"):
    for r in trials("keuppia_levante", group, factor):
        print(f"{group:6s} x{factor:<4} {r['policy']:8s} dt {r['timestep_s']:.3f} drift {1000*r['drift_m']:7.1f} mm vertical {1000*r['vertical_m']:7.1f} mm tilt {r['tilt_deg']:5.1f} first {r['first_failure']} {r['first_failure_s']} fault {r['physics_failure']}", flush=True)
print("wall", round(time.time() - t0), "s")

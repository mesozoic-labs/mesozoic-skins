"""Rehearsal only: audit the scripted walk with other constants, e.g. walk_scaled.py PERIOD=0.92 STRIDE=0.295"""
import sys, json, io, contextlib
from environments.allosaurus_fragilis.scripts import reference_walk as W, audit_motion as A
pairs = [a.split("=") for a in sys.argv[1:]]
for k, v in pairs:
    assert hasattr(W, k), k
    setattr(W, k, float(v))
    if hasattr(A, k): setattr(A, k, float(v))
sys.argv = ["audit_motion.py", "--mode", "walk"]
out = io.StringIO()
with contextlib.redirect_stdout(out): A.main()
d = json.loads(out.getvalue())
keys = ["mean_forward_speed_mps","lateral_drift_m","pelvis_height_m","alternating_transitions","total_touchdown_transitions","no_foot_support_fraction","opposite_step_length_m_median","track_width_m_median","loaded_patch_slip_speed_mps_mean","loaded_patch_slip_speed_mps_p95","peak_floor_load_bodyweights","hallux_site_height_m"]
print(dict(pairs), {k: (round(d[k],4) if isinstance(d[k],float) else d[k]) for k in keys})
print({s: {k: d["feet"][s][k] for k in d["feet"][s] if "clear" in k or "duty" in k} for s in "lr"})

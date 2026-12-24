"""The dry trial for several variants of the body. usage: try_dry.py"""
import importlib.util, pathlib, re, sys, types, itertools
import numpy as np, mujoco
ROOT = pathlib.Path(__file__).parent / "tree"; sys.path.insert(0, str(ROOT))
SRC = (ROOT / "examples/keuppia_levante/build.py").read_text()
from examples.keuppia_levante import validate
import examples.keuppia_levante.surface as surface

def build(length=0.202, pairs=False, stiff=False, straight=True, mirror=True, sign=1):
    s = SRC.replace("ARM_LENGTH = 0.202", f"ARM_LENGTH = {length}")
    if pairs:
        s = s.replace("ARM_ANGLES = (0, 58, 86, 116, 150, -105, -65, -31)", "ARM_ANGLES = (22.5, 67.5, 112.5, 157.5, -157.5, -112.5, -67.5, -22.5)")
        if straight: s = s.replace("        euler=numbers(0, 0, theta),\n    )\n    # Each path", "        euler=numbers(0, 0, 0 if arm == 0 else theta),\n    )\n    # Each path")
        s = s.replace("        rest_yaw = 0 if arm == 0 or i == 0 else 0.065 * sin(i * 0.7 + arm) + (-1) ** arm * 0.125 * max(0, i - 4)\n",
            "        side, pair = (1, arm) if arm < 4 else (-1, 7 - arm)\n"
            f"        rest_yaw = 0 if arm == 0 or i == 0 else {sign} * side * (0.065 * sin(i * 0.7 + pair) + (-1) ** pair * 0.125 * max(0, i - 4))\n")
    if stiff:
        s = s.replace("stiffness = 0.010 * (radius / ROOT_RADIUS) ** 3 + 0.00045", "stiffness = (0.010 * (radius / ROOT_RADIUS) ** 3 + 0.00045) * 0.0202 / LENGTH")
        s = s.replace("damping=numbers(0.0004 * radius / ROOT_RADIUS + 0.00002)", "damping=numbers((0.0004 * radius / ROOT_RADIUS + 0.00002) * 0.0202 / LENGTH)")
    s = s.replace("    add_integument(", "    if False: add_integument(")
    m = types.ModuleType("examples.keuppia_levante._try"); m.__package__ = "examples.keuppia_levante"; m.__file__ = str(ROOT / "examples/keuppia_levante/build.py")
    exec(compile(s, "try", "exec"), m.__dict__)
    from xml.etree import ElementTree as ET
    return mujoco.MjModel.from_xml_string(ET.tostring(m.build_model().getroot(), encoding="unicode"))

def report(label, model):
    touched = set()
    def frame(m, d):
        for c in d.contact[:d.ncon]:
            a, b = sorted((m.geom(int(c.geom1)).name, m.geom(int(c.geom2)).name))
            if "arm0" in a + b and "arm" in a and "arm" in b and a.split("_")[0] != b.split("_")[0]: touched.add((a.split("_")[0], b.split("_")[0]))
    r = validate.run_trial(model, on_frame=frame)
    n, e = np.array(r["settled_tip_m"]) * 1000, np.array(r["released_tip_m"]) * 1000
    print(f"{label:44s} tip {1000*r['tip_displacement_m']:6.1f}  short {1000*r['line_A_shortening_m']:5.2f}  return {1000*r['tip_return_error_m']:6.2f} (y {e[1]-n[1]:+6.2f})  {'pass' if r['passed'] else 'FAIL'}  arm0 touches {sorted(touched)}")

for label, kw in [
    ("present", {}), ("shorter", dict(length=.172)), ("shorter, stiffness 1/L", dict(length=.172, stiff=True)),
    ("pairs", dict(pairs=True)), ("pairs, shorter", dict(pairs=True, length=.172)), ("pairs, shorter, stiffness 1/L", dict(pairs=True, length=.172, stiff=True)),
    ("pairs, shorter, stiffness, curls other way", dict(pairs=True, length=.172, stiff=True, sign=-1)),
    ("pairs, shorter, arm0 at 22.5 deg, stiffness", dict(pairs=True, length=.172, stiff=True, straight=False)),
    ("pairs, 0.174, stiffness", dict(pairs=True, length=.174, stiff=True)), ("pairs, 0.170, stiffness", dict(pairs=True, length=.170, stiff=True)),
]: report(label, build(**kw))

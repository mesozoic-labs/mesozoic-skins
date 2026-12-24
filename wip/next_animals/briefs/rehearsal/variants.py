"""Build and validate changed copies of the Stegosaurus without touching any tree.

python variants.py OUT.jsonl WALK_SECONDS '{"name": {"hind": {"a": 0.8246}, "walk": {"STRIDE": 0.4}}}' ...
Run it from the root of the scratch copy (copy/base), so that `examples` comes from there.
Keys: fore/hind: x y z a b h (metres). mass: factors {"trunk", "tail", "neck" (neck and skull), "legs", "all"}. comx: metres to move the pelvis/ribs/chest proxies.
walk: module constants of walk.py. gains: kp, kd factors. torque: factor on both motor limits.
settle, advance, sway, lift: the constants written inside WalkController._trajectory.
friction: sliding friction of every surface. roll: starting roll, degrees.
flexlimit: {"fore": [lo, hi], "hind": [lo, hi]} in rad, like limbs.py line 314.
"""
import inspect, json, math, sys, tempfile, textwrap, time
from pathlib import Path

import mujoco
import numpy as np

import examples.stegosaurus_stenops.axial as axial
import examples.stegosaurus_stenops.build as build
import examples.stegosaurus_stenops.limbs as limbs
import examples.stegosaurus_stenops.validate as validate
import examples.stegosaurus_stenops.walk as walk

BASE = {
    "fore": dict(x=0.80, y=0.255, z=0.95, a=0.450, b=0.312, h=0.216),
    "hind": dict(x=-0.62, y=0.30, z=1.49, a=0.868, b=0.498, h=0.228),
}
WALK = {k: getattr(walk, k) for k in ("PERIOD", "STRIDE", "DUTY", "START")}
TRAJECTORY = textwrap.dedent(inspect.getsource(walk.WalkController._trajectory))
excess = {}
original_sample = validate.FloorProbe.sample


def sample(self, data):
    q = data.qpos[self.model.jnt_qposadr[self.hinges]]
    low, high = self.model.jnt_range[self.hinges].T
    for joint, value in zip(self.hinges, np.maximum(low - q, q - high)):
        name = self.model.joint(int(joint)).name
        if value > excess.get(name, (-9, 0))[0]:
            excess[name] = (float(value), round(data.time, 2))
    return original_sample(self, data)


validate.FloorProbe.sample = sample
original_proxy, original_init, original_traj = axial._proxy, walk.WalkController.__init__, walk.WalkController._trajectory


def run(name, change, seconds):
    parts = {girdle: {**BASE[girdle], **change.get(girdle, {})} for girdle in BASE}
    for p in parts.values():
        if "bend" in p:  # inner angle of the knee or elbow in degrees decides the hip or shoulder height
            angle = math.radians(p.pop("bend"))
            p["z"] = p["h"] + math.sqrt(p["a"] ** 2 + p["b"] ** 2 - 2 * p["a"] * p["b"] * math.cos(angle))

    def morphology(leg):
        fore = leg.endswith("f")
        p = parts["fore" if fore else "hind"]
        sign = 1 if leg.startswith("l") else -1
        return (p["x"], sign * p["y"], p["z"]), (p["a"], p["b"]), p["h"], -1 if fore else 1

    limbs.morphology = walk.morphology = morphology
    for girdle in parts:
        limbs.OFFSET[girdle[0]] = parts[girdle].get("off", 0.0)
    for key, value in WALK.items():
        setattr(walk, key, change.get("walk", {}).get(key, value))
    dx = change.get("comx", 0.0)
    factor = change.get("mass", {})

    def proxy(body, pname, centre, radii, mass):
        trunk = pname in ("pelvis", "ribs", "chest")
        centre = (centre[0] + (dx if trunk else 0.0), centre[1], centre[2] + (change.get("comz", 0.0) if trunk else 0.0))
        return original_proxy(body, pname, centre, radii, mass * factor.get("trunk" if trunk else "tail" if pname.startswith("tail") else "neck", 1) * factor.get("all", 1))

    axial._proxy = proxy
    text = TRAJECTORY
    for key, old in (("settle", "settle = 0.015"), ("sway", "sway = 0.10"), ("lift", "+= 0.073 *")):
        assert text.count(old) == 1
        if key in change:
            text = text.replace(old, old.replace(old.split()[1 if key == "lift" else 2], str(change[key])))
    if "advance" in change:
        assert text.count("0.06 * ") == 2
        text = text.replace("0.06 * ", f"{change['advance']} * ")
    scope = {}
    exec(compile(text, "trajectory", "exec"), walk.__dict__, scope)
    walk.WalkController._trajectory = scope["_trajectory"]
    excess.clear()
    gains = change.get("gains", {})

    def init(self, model):
        original_init(self, model)
        self.kp = self.kp * gains.get("kp", 1)
        self.kd = self.kd * gains.get("kd", 1)

    walk.WalkController.__init__ = init
    tree = build.build_model()
    root = tree.getroot()
    if (f := change.get("torque")):
        for motor in root.iter("motor"):
            low, high = map(float, motor.get("ctrlrange").split())
            motor.set("ctrlrange", f"{low * f} {high * f}")
    limits_of = dict(change.get("flexlimit", {}))
    for girdle, stop in change.get("stops", {}).items():  # degrees from straight: least, most
        p = parts[girdle]
        prox, dist = limbs.link_angles(p.get("off", 0.0), p["z"] - p["h"], (p["a"], p["b"]), -1 if girdle == "fore" else 1)
        rest = abs(prox - dist)
        less, more = rest - math.radians(stop[0]), math.radians(stop[1]) - rest
        limits_of[girdle] = (-more, less) if girdle == "fore" else (-less, more)
    for girdle, limits in limits_of.items():
        for joint in root.iter("joint"):
            if joint.get("name") in [side + girdle[0] + "_flex" for side in "lr"]:
                joint.set("range", f"{limits[0]} {limits[1]}")
    for f, legs in ((factor.get("fore", 1), ("lf_", "rf_")), (factor.get("hind", 1), ("lh_", "rh_"))):
        for body in root.iter("body"):
            if f != 1 and body.get("name")[:3] in legs:
                inertial = body.find("inertial")
                inertial.set("mass", str(float(inertial.get("mass")) * f))
                inertial.set("diaginertia", " ".join(str(float(v) * f) for v in inertial.get("diaginertia").split()))
    if (f := change.get("friction")):  # sliding friction of every surface; the other two coefficients stay
        for geom in root.iter("geom"):
            if geom.get("friction"):
                geom.set("friction", " ".join([str(f), *geom.get("friction").split()[1:]]))
    row = {"name": name, "change": change}
    for girdle, p in parts.items():
        reach = p["z"] - p["h"]
        bend = -1 if girdle == "fore" else 1
        prox, dist = limbs.link_angles(p.get("off", 0.0), reach, (p["a"], p["b"]), bend)
        row[girdle] = {
            **p,
            "reach_over_length": math.hypot(reach, p.get("off", 0.0)) / (p["a"] + p["b"]),
            "inner_angle_deg": 180 - math.degrees(abs(prox - dist)),
            "upper_deg": math.degrees(prox),
            "lower_deg": math.degrees(dist),
        }
    with tempfile.TemporaryDirectory(dir=Path(sys.argv[1]).parent) as tmp:
        path = Path(tmp) / "model.xml"
        tree.write(path)
        mm = mujoco.MjModel.from_xml_path(str(path)); dd = mujoco.MjData(mm); mujoco.mj_forward(mm, dd); c = dd.subtree_com[1]
        row['com'] = [round(float(c[0] - parts['hind']['x']), 3), round(float(c[2] - parts['hind']['z']), 3)]
        start = time.time()
        try:
            result = validate.run_validation(path, walk_seconds=seconds, roll_deg=change.get("roll", 0.0))
        except Exception as error:  # divergence and simulation warnings end here
            row["error"] = f"{type(error).__name__}: {error}"
            return row
        row["seconds"] = round(time.time() - start, 1)
    stand, w = result["standing"], result["walk"]
    row["failed"] = [k for k, ok in result["checks"].items() if not ok]
    row["mass_kg"] = result["mass_kg"]
    row["excess_deg"] = {k: (round(math.degrees(v), 2), t) for k, (v, t) in excess.items() if v > 0}
    feet = w["feet"]
    row["stats"] = dict(
        speed=w["forward_speed_mps"],
        stride=[feet[f]["median_stride_length_m"] for f in feet],
        touchdowns=[feet[f]["touchdowns"] for f in feet],
        peak_motor=w["peak_motor_limit_fraction"],
        peak_motor_whole=w["whole_trial_peak_motor_limit_fraction"],
        saturated=w["motor_saturated_sample_fraction"],
        swing=[feet[f]["min_peak_swing_clearance_m"] for f in feet],
        slip=[feet[f]["loaded_slip_p95_mps"] for f in feet],
        duty=[feet[f]["duty_factor_range"] for f in feet],
        flexion=[feet[f]["flexion_range_deg"] for f in feet],
        yaw=w["max_abs_yaw_deg"],
        lateral=w["lateral_range_m"],
        bob=w["root_bob_m"],
        pitch_roll=w["whole_trial_max_abs_pitch_roll_deg"],
        stand_pitch_roll=stand["whole_trial_max_abs_pitch_roll_deg"],
        com_margin_walk=w["com_support_margin_min_m"],
        com_inside=w["com_inside_loaded_hull_fraction"],
        com_margin_stand=stand["com_support_margin_min_m"],
        hind_load=stand["hind_load_fraction"],
        hind_load_walk=w["hind_load_fraction"],
        drift=stand["max_foot_drift_m"],
        stand_motor=stand["whole_trial_peak_motor_limit_fraction"],
        track=w["min_track_width_fore_hind_m"],
        joint_excess=max(stand["whole_trial_max_joint_limit_excess_deg"], w["whole_trial_max_joint_limit_excess_deg"]),
        sole=min(*stand["steady_min_visible_sole_height_m"].values(), *w["steady_min_visible_sole_height_m"].values()),
        clearance=min(stand["whole_trial_nonfoot_clearance_m"], w["whole_trial_nonfoot_clearance_m"]),
        interval=w["touchdown_interval_range_s"],
        lateral_sequence=w["lateral_sequence"],
        min_feet=w["min_loaded_feet"],
        support=w["support_count_fraction"],
    )
    return row


def line(row):
    if "error" in row:
        return f"{row['name']:34s} ERROR {row['error'][:110]}"
    s = row["stats"]
    num = lambda v, f=".3f": "-" if v is None else format(v, f)
    low = lambda values: min((v for v in values if v is not None), default=None)
    high = lambda values: max((v for v in values if v is not None), default=None)
    return (
        f"{row['name']:34s} hip {row['hind']['z']:.3f} sh {row['fore']['z']:.3f} knee {row['hind']['inner_angle_deg']:5.1f} elbow {row['fore']['inner_angle_deg']:5.1f} "
        f"reach {row['hind']['reach_over_length']:.3f}/{row['fore']['reach_over_length']:.3f} | speed {num(s['speed'])} "
        f"motor {num(s['peak_motor'],'.2f')}/{num(s['peak_motor_whole'],'.2f')} sat {num(s['saturated'],'.4f')} "
        f"swing {num(low(s['swing']))} slip {num(high(s['slip']),'.4f')} yaw {num(s['yaw'],'.2f')} lat {num(s['lateral'])} "
        f"COM {row['com']} com {num(s['com_margin_walk'])} hind {num(s['hind_load'],'.3f')} drift {num(s['drift'],'.4f')} td {s['touchdowns']} "
        f"tilt {max(*s['pitch_roll'], *s['stand_pitch_roll']):.2f} | {'PASS' if not row['failed'] else 'FAIL ' + ', '.join(row['failed'])}"
        + (f" | joint excess deg {row['excess_deg']}" if row["excess_deg"] else "")
    )


if __name__ == "__main__":
    out, seconds = Path(sys.argv[1]), float(sys.argv[2])
    with out.open("a") as stream:
        for text in sys.argv[3:]:
            for name, change in json.loads(text).items():
                row = run(name, change, seconds)
                stream.write(json.dumps(row) + "\n")
                stream.flush()
                print(line(row), flush=True)

"""How much of each leg's length the reference walk uses, before any simulation (a tenth of a second per set).

python reach.py '{"name": {"hind": {...}, "fore": {...}, "walk": {"STRIDE": .4}, "settle": .015, "advance": .06, "sway": .1}}'
Legs as in limbs.morphology: x y z (joint), a b (joint spacing), h (ankle or wrist height); "bend": inner angle of
the knee or elbow in degrees instead of z. The foot path and the ideal root path are those of walk.py lines 41-79,
from the first instant to the fifth stride. Printed: hip-to-ankle distance over thigh+shin (1 = straight leg; more =
the foot is out of reach and link_angles clips silently), and the extension past the resting bend against the joint
limits of limbs.py line 314 (0.50 rad for both girdles).
"""
import json, math, sys
import numpy as np

BASE = {
    "fore": dict(x=0.80, y=0.255, z=0.95, a=0.450, b=0.312, h=0.216),
    "hind": dict(x=-0.62, y=0.30, z=1.49, a=0.868, b=0.498, h=0.228),
}
TOUCHDOWN = dict(lf=0.75, rf=0.25, lh=0.50, rh=0.0)


def bend(r, a, b):
    """Angle away from a straight leg."""
    return math.pi - math.acos(np.clip((a * a + b * b - r * r) / (2 * a * b), -1, 1))


def check(name, change):
    w = {"PERIOD": 1.85, "STRIDE": 0.46, "DUTY": 0.76, "START": 1.0, **change.get("walk", {})}
    settle, advance, sway = change.get("settle", 0.015), change.get("advance", 0.06), change.get("sway", 0.10)
    text = f"{name}\n"
    for girdle in ("fore", "hind"):
        p = {**BASE[girdle], **change.get(girdle, {})}
        if "bend" in p:
            c = math.cos(math.radians(p["bend"]))
            p["z"] = p["h"] + math.sqrt(p["a"] ** 2 + p["b"] ** 2 - 2 * p["a"] * p["b"] * c)
        total, rest = p["a"] + p["b"], bend(p["z"] - p["h"], p["a"], p["b"])
        found = []
        for leg in ("l", "r"):
            first = TOUCHDOWN[leg + girdle[0]]
            for time in np.arange(0, w["START"] + 5 * w["PERIOD"], 0.004):
                cycles = max(0.0, (time - w["START"]) / w["PERIOD"])
                lap, phase = divmod(cycles - first, 1.0)
                s = min(max((phase - w["DUTY"]) / (1 - w["DUTY"]), 0), 1)
                touchdown = lap + first
                landing = w["STRIDE"] * (touchdown + w["DUTY"] / 2)
                before = landing if touchdown > 0 else 0
                after = landing + w["STRIDE"] if touchdown + 1 > 0 else 0
                foot = before + (after - before) * s**3 * (10 - 15 * s + 6 * s * s)
                lift = 0.073 * (4 * s * (1 - s)) ** 2
                ramp = min(max(time / w["START"], 0), 1)
                t = min(max((cycles - 1 / 3) / 0.75, 0), 1)
                root_x = w["STRIDE"] * cycles + advance * t * t * (3 - 2 * t)
                root_y = sway * math.cos(2 * math.pi * (cycles - 0.85)) * ramp
                r = math.hypot(foot - root_x, math.hypot(root_y, p["z"] - settle * ramp - lift) - p["h"])
                found.append((r / total, time, leg, rest - bend(r, p["a"], p["b"])))
        for label, rows in (("first steps", [f for f in found if f[1] < 5]), ("steady", [f for f in found if f[1] >= 5])):
            top = max(rows)
            text += (
                f"   {girdle} {label:11s} z {p['z']:.4f}, resting reach {(p['z'] - p['h']) / total:.3f}, most {top[0]:.4f}"
                f" ({top[2]}{girdle[0]}, t {top[1]:.2f} s; spare {1000 * total * (1 - top[0]):+6.1f} mm),"
                f" extension {max(f[3] for f in rows):.3f} rad of .50 (straight at {rest:.3f})\n"
            )
    print(text, end="")


if __name__ == "__main__":
    for text in sys.argv[1:]:
        for name, change in json.loads(text).items():
            check(name, change)

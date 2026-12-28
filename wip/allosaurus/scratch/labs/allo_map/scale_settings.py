"""Every setting of the Allosaurus that follows its size: file, line, value now, rule, value for a new hip height.

    python scale_settings.py NEW_HIP_HEIGHT [--walk SPEED PERIOD]

r = new hip height / 1.8990 m (both settled). Lengths x r, speeds and course and terrain extents x sqrt(r), density of
stones and dents / r^2, as in the corrections of 23 December 2026. The tracking window comes from the new scripted
walk: PERIOD x (lowest commanded speed / SPEED)^-0.4, rounded to 10 ms. Reads the repository, changes nothing, and
fails when a setting no longer holds the value that this list expects.
"""
import re, sys
from pathlib import Path

R = Path("/home/user/mesozoic-labs/proportions")
hip = float(sys.argv[1])
r = hip / 1.8990
walk = [float(a) for a in sys.argv[sys.argv.index("--walk") + 1:][:2]] if "--walk" in sys.argv else None
C = "configs/allosaurus_fragilis/anatomical/"
A = "environments/allosaurus_fragilis/"
B = sorted(p.name for p in (R / C / "behaviors").glob("*.toml"))
num = r"-?\d+(?:\.\d+)?"
L, V, D, K = "x r", "x sqrt(r)", "/ r^2", "keep"
power = {L: r, V: r**0.5, D: r**-2, K: 1.0}
RULES = [  # file, name of the setting, value now, rule
    (C + "hold.toml", "max_window_displacement_m", [0.10], L),
    (C + "hold.toml", "max_settle_stance_width_change_m", [0.050], L),
    (C + "locomote.toml", "max_stand_displacement_m", [0.08], L),
    *[(C + f, "cruise_speed", [0.35], V) for f in ["locomote.toml"]],
    *[(C + f, k, [0.5], V) for f in ["locomote.toml"] for k in ("speed_scale", "lateral_speed_scale")],
    (C + "locomote.toml", "speed_range", [0.175, 0.35], V),
    (A + "base_env.py", "healthy_z_range", [1.25, 2.35], L),
]
for f in B:
    text = (R / C / "behaviors" / f).read_text()
    for key, now, rule in (("cruise_speed", [0.35], V), ("speed_scale", [0.5], V), ("lateral_speed_scale", [0.5], V),
                           ("speed_range", [0.175, 0.35], V), ("extent", [35.0], V), ("apron_radius", [5.5], K),
                           ("roughness_amplitude", [0.015], L), ("wavelength_min", [1.5], L), ("wavelength_max", [4.0], L),
                           ("feature_height", [0.035], L), ("feature_radius_min", [0.7], L), ("feature_radius_max", [1.2], L),
                           ("feature_density", [0.25], D), ("course_distance", [8.0], K)):
        if re.search(rf"^\s*{key}\s*=", text, re.M):
            RULES.append((C + "behaviors/" + f, key, now, rule))
print(f"hip height {hip} m: r = {r:.3f}, sqrt(r) = {r**.5:.3f}, 1/r^2 = {r**-2:.3f}\n")
seen = {}
for f, key, now, rule in RULES:
    lines = (R / f).read_text().split("\n")
    hits = [(i + 1, l) for i, l in enumerate(lines) if re.match(rf"\s*{key}\b[^=]*=", l)]
    good = [(i, l) for i, l in hits if [float(x) for x in re.findall(num, l.split("=", 1)[1].split("#")[0])] == now]
    if not good:
        sys.exit(f"{f}: {key} = {now} not found; the lines are {hits}")
    seen.setdefault((key, tuple(now), rule), []).append(f"{f.split('/')[-1]}:{good[0][0]}")
for (key, now, rule), places in seen.items():
    new = [n * power[rule] for n in now]
    print(f"{key:34s} {', '.join(f'{n:g}' for n in now):12s} {rule:10s} -> {', '.join(f'{n:.3g}' for n in new):14s} {len(places):2d} x  {' '.join(places)}")
if walk:
    speed, period = walk
    low = round(0.175 * r**0.5, 3)
    print(f"\ntracking_window_s: {period} s x ({low}/{speed})^-0.4 = {period * (low / speed) ** -0.4:.3f} s (now 1.31, locomote.toml:66)")
print(f"\nFroude number for the text at locomote.toml:126-131: {(0.35 * r**.5) ** 2 / (9.81 * hip):.4f} (same as today by construction)")

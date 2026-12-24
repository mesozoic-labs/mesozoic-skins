"""Apply one named experiment to the scratch clone. usage: apply.py CLONE VARIANT"""
import sys, subprocess, pathlib
clone = pathlib.Path(sys.argv[1]); variant = sys.argv[2]
assert "scratchpad/maps/keuppia" in str(clone.resolve())
subprocess.run(["git", "-C", str(clone), "checkout", "--quiet", "--", "."], check=True)
subprocess.run(["git", "-C", str(clone), "clean", "-fdq"], check=True)
B, SU, SW = (clone / "examples/keuppia_levante" / n for n in ("build.py", "surface.py", "swim.py"))
def sub(path, old, new, count=1):
    s = path.read_text(); assert s.count(old) == count, (path.name, old, s.count(old)); path.write_text(s.replace(old, new))
FINS_SKIN = '''
def fins(builder):
    """EXPERIMENT: a pair of small paddles near the mantle tip, drawn only."""
    for side, name in ((-1, "right"), (1, "left")):
        # tube() measures the 4th value along z and the 5th along x when the path runs sideways: thin, then wide.
        stations = [(-92, side * 18, 17, 2.6, 9), (-93, side * 25, 17, 2.2, 11.5), (-95, side * 33, 17, 1.6, 12), (-97, side * 40, 17, 1.0, 8), (-98.5, side * 44, 17, 0.2, 0.5)]
        builder.tube(f"{name}_fin", "mantle", stations, "arm_crown", spokes=28, subdivisions=6)


def add_integument('''
if variant == "base":
    pass
elif variant == "fins_skin":            # (a) drawn only
    sub(SU, "\ndef add_integument(", FINS_SKIN)
    sub(SU, "    funnel(builder)\n", "    funnel(builder)\n    fins(builder)\n")
elif variant == "fins_visual_geom":     # a geom of the class "visual", mass 0
    sub(B, '    ET.SubElement(crown, "site", name="mantle_rear", pos="-.114 0 .019")\n',
        '    ET.SubElement(crown, "site", name="mantle_rear", pos="-.114 0 .019")\n'
        '    for side, name in ((1, "left"), (-1, "right")):\n'
        '        ET.SubElement(crown, "geom", {"class": "visual"}, name=f"{name}_fin", type="ellipsoid", pos=numbers(-.097, side * .034, .018), size=".012 .013 .0018", group="3")\n')
elif variant == "fins_mass_rigid":      # fins as geoms with mass and fluid force on the mantle body
    sub(B, '    ET.SubElement(crown, "site", name="mantle_rear", pos="-.114 0 .019")\n',
        '    ET.SubElement(crown, "site", name="mantle_rear", pos="-.114 0 .019")\n'
        '    for side, name in ((1, "left"), (-1, "right")):\n'
        '        ET.SubElement(crown, "geom", {"class": "visual"}, name=f"{name}_fin", type="ellipsoid", pos=numbers(-.097, side * .034, .018), size=".012 .013 .0018", group="3")\n')
    sub(SW, '    for link in world.iter("body"):\n',
        '    for name in ("left_fin", "right_fin"):\n        fin = body.find(f"geom[@name=\'{name}\']")\n        assert fin is not None\n        del fin.attrib["class"]\n        fin.set("density", "1025")\n    for link in world.iter("body"):\n')
elif variant in ("fins_hinged", "fins_motor"):   # fins on bodies of their own with one passive flap hinge (and a motor)
    sub(B, '    ET.SubElement(crown, "site", name="mantle_rear", pos="-.114 0 .019")\n',
        '    ET.SubElement(crown, "site", name="mantle_rear", pos="-.114 0 .019")\n'
        '    for side, name in ((1, "left"), (-1, "right")):\n'
        '        fin = ET.SubElement(crown, "body", name=f"{name}_fin", pos=numbers(-.097, side * .021, .018))\n'
        '        ET.SubElement(fin, "joint", name=f"{name}_flap", axis="1 0 0", range="-1 1", stiffness="1e-4", damping="1e-6")\n'
        '        ET.SubElement(fin, "geom", name=f"{name}_fin", type="ellipsoid", pos=numbers(0, side * .013, 0), size=".012 .013 .0018", density="1025", contype="0", conaffinity="0", group="3")\n')
    if variant == "fins_motor":
        sub(SW, '    return mujoco.MjModel.from_xml_string(\n',
            '    for name in ("left_flap", "right_flap"):\n        ET.SubElement(motors, "position", name=f"{name}_target", joint=name, kp="1e-3", ctrlrange="-1 1")\n    return mujoco.MjModel.from_xml_string(\n')
elif variant == "mantle_long":          # mantle 112 -> 123.2 mm, nothing else follows
    sub(B, 'pos="-.058 0 .019",\n        size=".056 .0315 .025"', 'pos="-.0636 0 .019",\n        size=".0616 .0315 .025"')
    sub(B, 'pos="-.114 0 .019"', 'pos="-.1252 0 .019"')
elif variant == "mantle_back":          # a 15 mm head between the mantle and the arm bases
    sub(B, 'pos="-.058 0 .019",', 'pos="-.073 0 .019",'); sub(B, 'pos="-.114 0 .019"', 'pos="-.129 0 .019"')
elif variant == "mantle_deep":          # depth 50 -> 55 mm
    sub(B, 'size=".056 .0315 .025"', 'size=".056 .0315 .0275"')
elif variant == "arms_long":
    sub(B, "ARM_LENGTH = 0.202", "ARM_LENGTH = 0.222")
elif variant == "arms_thick":
    sub(B, "ROOT_RADIUS = 0.005", "ROOT_RADIUS = 0.0055")
elif variant == "suckers":              # smaller, closer suckers, drawn only
    sub(SU, "cup_radius = 0.50 * r", "cup_radius = 0.42 * r"); sub(SU, "distance += 1.50 * r + 0.60", "distance += 1.20 * r + 0.50")
elif variant == "pose":                 # the resting curl of the passive arms
    sub(B, "0.065 * sin(i * 0.7 + arm)", "0.050 * sin(i * 0.7 + arm)")
elif variant == "pairs":                # four mirrored pairs of arms, none on the midline (the precedent's layout)
    sub(B, "ARM_ANGLES = (0, 58, 86, 116, 150, -105, -65, -31)", "ARM_ANGLES = (22, 67, 112, 157, -157, -112, -67, -22)")
    sub(B, "        rest_yaw = 0 if arm == 0 or i == 0 else 0.065 * sin(i * 0.7 + arm) + (-1) ** arm * 0.125 * max(0, i - 4)\n",
        "        side, pair = (1, arm) if arm < 4 else (-1, 7 - arm)\n"
        "        rest_yaw = 0 if pair == 0 or i == 0 else side * (0.065 * sin(i * 0.7 + pair) + (-1) ** pair * 0.125 * max(0, i - 4))\n")
elif variant == "mantle_slim":          # a crushed 63 mm outline rounded again: 45 mm wide and deep, physics only
    sub(B, 'size=".056 .0315 .025"', 'size=".056 .0225 .0225"')
else:
    sys.exit("unknown variant")
print("applied", variant)

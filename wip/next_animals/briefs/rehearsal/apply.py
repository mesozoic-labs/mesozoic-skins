"""Try the decisions of S/labs/keuppia.md on a scratch copy. usage: apply.py TREE ARM_LENGTH"""
import pathlib, sys
tree, length = pathlib.Path(sys.argv[1]), float(sys.argv[2])
B, SU = (tree / "examples/keuppia_levante" / n for n in ("build.py", "surface.py"))
def sub(path, old, new, count=1):
    s = path.read_text(); assert s.count(old) == count, (path.name, old, s.count(old)); path.write_text(s.replace(old, new))
sub(B, "ARM_LENGTH = 0.202", f"ARM_LENGTH = {length}")
sub(B, "ARM_ANGLES = (0, 58, 86, 116, 150, -105, -65, -31)", "ARM_ANGLES = (22.5, 67.5, 112.5, 157.5, -157.5, -112.5, -67.5, -22.5)")
sub(B, "def add_arm(crown: ET.Element, arm: int, angle: int)", "def add_arm(crown: ET.Element, arm: int, angle: float)")
# arm0 stays straight ahead along +x
sub(B, "        euler=numbers(0, 0, theta),\n    )\n    # Each path", "        euler=numbers(0, 0, 0 if arm == 0 else theta),\n    )\n    # Each path")
sub(B, "        rest_yaw = 0 if arm == 0 or i == 0 else 0.065 * sin(i * 0.7 + arm) + (-1) ** arm * 0.125 * max(0, i - 4)\n",
    "        side, pair = (1, arm) if arm < 4 else (-1, 7 - arm)\n"
    "        rest_yaw = 0 if arm == 0 or i == 0 else side * (0.065 * sin(i * 0.7 + pair) + (-1) ** pair * 0.125 * max(0, i - 4))\n")
sub(B, 'pos="-.058 0 .019",\n        size=".056 .0315 .025"', 'pos="-.064 0 .015",\n        size=".064 .025 .021"')
sub(B, 'pos="-.114 0 .019"', 'pos="-.128 0 .015"')
print("applied", length)

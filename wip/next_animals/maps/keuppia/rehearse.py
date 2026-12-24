"""Rehearsal with the researchers' PRELIMINARY numbers (work files of 20:59-21:08), only in a scratch clone.
usage: rehearse.py CLONE a|b      a: the first hinge of arm 0 is the mouth; b: the middle of the crown ring is the mouth"""
import pathlib, subprocess, sys
clone, how = pathlib.Path(sys.argv[1]), sys.argv[2]
assert "scratchpad/maps/keuppia" in str(clone.resolve()) and how in "ab"
for args in (["checkout", "--quiet", "--", "."], ["clean", "-fdq"]): subprocess.run(["git", "-C", str(clone), *args], check=True)
B, SU = (clone / "examples/keuppia_levante" / n for n in ("build.py", "surface.py"))
def sub(path, old, new, count=1):
    s = path.read_text(); assert s.count(old) == count, (path.name, old, s.count(old)); path.write_text(s.replace(old, new))
mouth = 0.0 if how == "a" else 14.0          # mm from the mouth to the first hinge of arm 0
length = 188.0 - mouth; rear = -(128.0 - (0 if how == "a" else -14.0)); centre = rear + 64.0
share = [0, .05, .1, .15, .25, .35, .45, .55, .65, .75, .85, .95, 1]; width = [9.4, 9.3, 9.2, 9.0, 8.5, 7.3, 6.0, 4.9, 4.2, 3.6, 2.8, 1.6, .5]
sub(B, "ARM_LENGTH = 0.202\nROOT_RADIUS = 0.005", f"ARM_LENGTH = {length / 1000}\nROOT_RADIUS = 0.0047\nMOUTH = {mouth / 1000}")
sub(B, "from math import cos, pi, radians, sin\n", "from math import cos, pi, radians, sin\n"); sub(B, "from .surface import add_integument\n", "import numpy as np\n\nfrom .surface import add_integument\n")
sub(B, "    return ROOT_RADIUS * (1.0 - 0.90 * distance / ARM_LENGTH)\n", f"    return float(np.interp((distance + MOUTH) / 0.188, {share}, {width})) / 2000\n")
sub(B, 'pos="-.058 0 .019",\n        size=".056 .0315 .025"', f'pos="{centre / 1000} 0 .019",\n        size=".064 .02475 .021"')
sub(B, 'pos="-.114 0 .019"', f'pos="{rear / 1000} 0 .019"')
sub(SU, "r = radius * (1 - 0.90 * fraction)", f"r = float(np.interp((max(x, 0) + {mouth}) / 188, {share}, {width})) / 2")
sub(SU, "r = radius * (1 - 0.90 * f)", f"r = float(np.interp((distance + {mouth}) / 188, {share}, {width})) / 2")
# drawn body: the present outline, stretched to the new rear and narrowed to 49.5 x 42 (eyes and funnel are NOT moved)
s = SU.read_text(); a = s.index("BODY_SECTIONS = ("); b = s.index(")\n\n", a)
rows = eval(s[a + len("BODY_SECTIONS = "): b + 1]); new = []
for x, w, lo, hi in rows: new.append((round(11 + (x - 11) * (11 - rear) / 125, 2), round(w * 49.5 / 63, 3), round(19 + (lo - 19) * 42 / 48.05, 3), round(19 + (hi - 19) * 42 / 48.05, 3)))
SU.write_text(s[:a] + "BODY_SECTIONS = (\n" + "".join(f"    {row},\n" for row in new) + s[b:])
print("rehearsal", how, "links", length, "rear", rear, "centre", centre)

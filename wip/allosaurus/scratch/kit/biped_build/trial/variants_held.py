"""Variants of _held(): sed-like changes in copies of the kit."""
import shutil, sys
from pathlib import Path
S = Path("/tmp/claude-0/s/175075497205/scratchpad")
A = "    goal = path - back * ((last - 0.05 * (1 - np.exp(-last / 0.05))) * reach / far)[:, None]\n"
L = "    least *= surface.ease(np.arange(len(least)) / half)\n"
def ramp(rows): return A.replace("(last - 0.05 * (1 - np.exp(-last / 0.05)))", f"(last - 0.05 * (1 - np.exp(-last / 0.05))) * surface.ease(np.arange(len(path)) / ({rows}))")
WAYS = {
    "both_half": {A: ramp("half")},                                  # the same ramp over a sixth of the rows for both
    "both_2half": {A: ramp("2 * half"), L: L.replace("/ half", "/ (2 * half)")},
    "both_3half": {A: ramp("3 * half"), L: L.replace("/ half", "/ (3 * half)")},
    "reach_3half": {A: ramp("3 * half")},                              # as before for the reach, a short one for the pitch
    "reach_3half_only": {A: ramp("3 * half"), L: ""},
}
for name, changes in WAYS.items():
    folder = Path("smooth_test") / name
    shutil.rmtree(folder, ignore_errors=True); folder.mkdir(parents=True)
    shutil.copytree(S / "kit/biped/tools/sculptkit", folder / "sculptkit")
    p = folder / "sculptkit/biped.py"; s = p.read_text()
    for a, b in changes.items():
        assert a in s, a
        s = s.replace(a, b)
    p.write_text(s)

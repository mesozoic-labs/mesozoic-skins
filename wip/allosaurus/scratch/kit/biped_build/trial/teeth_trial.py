"""teeth_trial.py OUT.png: all teeth of the left side from the table of the evidence, each a Claw with a size of its own.
The upper picture has them, the lower one the same teeth with the taper of a claw."""
import os, sys
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
S = Path("/tmp/claude-0/s/175075497205/scratchpad")
sys.path[:0] = [os.environ.get("KIT", str(S / "kit/biped/tools"))]
from sculptkit import studio
from sculptkit.claws import Claw
import pack

T = pack.TEETH
SHAPE = {k: PchipInterpolator([float(x) for x in T["shape"][k]], [*T["shape"][k].values()]) for k in ("length_kept_at_height", "width_kept_at_height")}


class Tooth(Claw):
    """A blade that stays long almost to its tip, where a claw grows thinner all the way."""

    def size(self, t):
        long, wide = (np.maximum(SHAPE[k](np.clip(t, 0, 1)), self.blunt) for k in SHAPE)
        return self.height * long, self.width * wide


def tooth(kind, middle, tip, ahead, out, long, wide, blunt):
    """middle is that of its base and tip its end, ahead the way along the row, out the way out of the bone."""
    front = tip - (middle + long / 2 * ahead)  # Its front edge, from the bone to the tip.
    half = np.arctan2(-front @ ahead, front @ out)  # So far that edge leads back. At the bone it stands upright.
    base = middle + 0.08 * long * ahead  # The front edge of a Claw begins 0.42 of its height above its base.
    return kind(base, base + front, ahead, np.linalg.norm(front) * half / np.sin(half), 2 * np.degrees(half), long, wide, blunt, keel=0.3, groove=0.0)


if __name__ == "__main__":
    show, count, off = {}, 0, []
    for k, kind in enumerate((Tooth, Claw)):
        for row, up in ((T["upper"], -1.0), (T["lower"], 1.0)):
            for r in row:
                middle, tip = np.array((r["x"], r["y"], r["z_bone_edge"])), np.array(r["tip_xyz"], float)
                a = np.deg2rad(r.get("outer_face_turned_forward_degrees", 0))
                ahead = np.array((np.cos(a), -np.sin(a), 0))  # The front teeth stand across the snout.
                full = r["length_out_of_bone_full_grown"] / r["length_out_of_bone_now"]
                claw = tooth(kind, middle, middle + full * (tip - middle), ahead, np.array((0, 0, up)), r["base_length"], r["base_width"], 0.10)
                v, f, _ = claw.mesh(10, 12)
                v = v - (1 - 1 / full) * (middle + full * (tip - middle) - middle)  # One that still grows is deeper in the bone.
                e = np.linalg.norm(v[-2] - tip); off.append(e if k == 0 else 0); count += len(f) if k == 0 else 0
                show[f"{k}_{r['id']}"] = (v + (0, 0, -150 * k), f, (0.78, 0.72, 0.58))
    print(f"{count} triangles on one side, tips within {max(off):.1f} mm of the table")
    studio.clay(sys.argv[1], show, [((470, 60, -40), 1150, 90, 0, 60)], size=(1700, 1300), samples=24, columns=1)

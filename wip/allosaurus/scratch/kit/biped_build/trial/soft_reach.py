"""A side toe that holds its print until it is almost straight and then leaves it softly."""
import sys
import allo
if "stick" not in sys.argv: sys.modules["stick"] = allo
import stick
import numpy as np
from sculptkit import biped, surface, walk
from allo_walk import STEEP
from variants import changed
np.set_printoptions(linewidth=250, suppress=True)
c = changed(hind__lean=STEEP, hind__roots=[0.52, 1.10, 56])["hind"] if "stick" not in sys.argv else changed()["hind"]
at = {n: np.array(b.at) for n, b in stick.bones().items()}; skin = stick.skin()
foot = biped.Foot(stick.LEG, at, skin, c)
s0 = at["left_toe_3"]
curls = np.deg2rad(np.arange(0, 90, 0.05))
def course(toe, share, near):
    start, middle = at[f"left_toe_{toe}"], at[f"left_tip_{toe}"]
    v = skin[f"tip_{toe}"]; sole = walk.Sole(v, middle); way = (middle - start)[[0, 2]]
    long, own = np.hypot(*way), np.arctan2(-way[1], way[0])
    ahead, high, _, _ = foot(share); lean = foot.lean(share)
    x, z = biped._turned((start - s0)[[0, 2]], lean); root = np.stack([ahead + x, high + z], -1)
    # Where the claw stands when the toe rises over it.
    turned = biped._turned((v - middle)[:, [0, 2]].T, np.deg2rad(45))
    tip = v[turned[1].argmin()]
    print_ = np.array((tip[0] - s0[0], 0.0))
    reach = long + np.linalg.norm((tip - middle)[[0, 2]])
    d = print_ - root; far = np.linalg.norm(d, axis=1); d /= far[:, None]
    begins = near * reach
    held = np.where(far < begins, far, begins + (reach - begins) * (1 - np.exp(-(far - begins) / (reach - begins))))
    goal = print_ - d * held[:, None]                                # The root that the toe can hold its print from.
    rolled, up = sole(curls)
    m = np.stack([(middle - s0)[0] + rolled, up], -1)
    gap = np.linalg.norm(m[None] - goal[:, None], axis=2) - long
    k = np.array([np.flatnonzero(g <= 0)[0] if (g <= 0).any() else g.argmin() for g in gap])
    dm = m[k] - goal
    by_height = np.arcsin(np.clip((goal[:, 1] - up[0]) / long, -1, 1))
    slope = np.where(k == 0, by_height, np.arctan2(-dm[:, 1], dm[:, 0]))
    return slope - own, curls[k], root, (middle, sole, way, print_, reach, far)
if __name__ == "__main__":
    share = np.arange(0.5, 1, 1 / 31.2)
    lean = foot.lean(share)
    _, _, r3, j3 = foot(share)
    print("share    ", share.round(2)); print("toe 3    ", np.degrees(r3).round(0)); print("         ", np.degrees(r3 + j3["tip_3_bend"]).round(0))
    for toe in "24":
        for near in (0.995, 0.985, 0.975, 0.96):
            bend, curl, root, (middle, sole, way, p, reach, far) = course(toe, share, near)
            dx, dz = biped._turned(way, bend); rolled, up = sole(curl)
            slip = 1000 * (root[:, 0] + dx - (middle - s0)[0] - rolled); over = 1000 * (root[:, 1] + dz - up)
            rel = np.degrees(np.stack([bend - lean, curl - bend]))
            print(f"toe {toe}, soft from {near}: far {(far / reach).round(3)}")
            print("  bend   ", np.degrees(bend).round(0)); print("  tip    ", np.degrees(curl).round(0)); print("  slip   ", slip.round(0)); print("  lifts  ", over.round(0))
            print("  largest step of its joints", np.abs(np.diff(rel, axis=1)).max(1).round(1), "change", np.abs(np.diff(rel, 2, axis=1)).max(1).round(1))

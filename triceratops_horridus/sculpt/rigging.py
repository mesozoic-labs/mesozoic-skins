"""How the skin goes with the bones, how heavy the bones are, and which joints move together.

All weights follow from places on the body, never from the numbers of vertices, so they also fit another mesh of the
same animal. Places are in meters, and both sides count as the left one.

Where two parts of the body meet, a wide field of skin gives way, over about a third of the flank. How wide it is, is
chosen. joints.py of the kit divides the skin among the parts and their bones.
"""

import numpy as np

import bones as scans
import check
import head
from mouth import mouth
from sculptkit import joints, masses, rig
from sculptkit.joints import FORE, FRONT, HIND, TAIL, TRUNK, oval
from sculptkit.parts import joined, rigid_weights
from sculptkit.surface import step
from spec import SPEC, head_frame, joint

#: The bones of a leg from the top down.
HIND_LEG = ("hind_upper", "hind_lower", "pes", "toes")
FORE_LEG = ("fore_upper", "fore_lower", "manus", "fingers")
#: Skin closer than this to the bone of the skull, in mm, is the skin of the face and the frill. It moves as one piece.
ON_SKULL = 42.0


def _from_skull(v):
    """Distance in mm to the bone of the skull, and a large number for everything behind the neck."""
    out, near = np.full(len(v), 1e3), v[:, 0] > 2.1
    out[near] = scans.at(head.skull(), head_frame().back(1000 * v[near]))
    return out


def _parts(v, f, at, stiff):
    """How much each place belongs to TRUNK, FRONT, TAIL, the hind leg and the foreleg on the left, and those on the
    right, a column each. stiff marks the skin of the head."""
    p = joints.left(v)
    x, y, z = p.T
    behind = (p - at["caudals_1"]) @ joints.unit(at["caudals_2"] - at["caudals_1"])
    # Here the skin gives way: in wide ovals over hip and shoulder, on the neck, and round the root of the tail. The
    # ovals have no lower end: 9 m is far below the ground.
    free = np.maximum.reduce(
        [
            1 - step(oval(p, (0.10, 1.30), 1.00, 0.88, 1.05, 9.0), 0.85, 1),
            1 - step(oval(p, (1.52, 1.10), 0.75, 0.68, 0.85, 9.0), 0.85, 1),
            step(x, 1.70, 1.85) * (1 - step(x, 2.38, 2.50)),
            (1 - step(np.abs(behind), 0.22, 0.30)) * (x < -0.3),
        ]
    )
    owner = np.where(stiff | (x > 2.1), FRONT, np.where((behind > 0) & (x < -0.5), TAIL, TRUNK))
    # The legs begin below the belly. Knee and elbow lie higher, under the skin of the flank, and hold it from inside.
    legs = (
        ((x < 0.75) & (x > -0.6) & (z < 0.80), np.hypot((x - 0.10) / 0.17, (z - 1.00) / 0.27), y > 0.50),
        ((x > 0.75) & (x < 2.3) & (z < 0.72), np.hypot((x - 1.40) / 0.20, (z - 0.90) / 0.20), y > 0.58),
    )
    for part, (below, off, outside) in zip((HIND, FORE), legs):
        inside = (1 - step(off, 0.75, 1)) * outside
        owner[below | (inside > 0)] = part
        free = np.where(below, 0, np.minimum(free, 1 - inside))
    breast = (y < 0.10) & (z < 1.05) & (x > 0.95) & (x < 1.92)
    owner[breast] = TRUNK
    free[breast | stiff] = 0
    soft = np.where(stiff, 0.3, np.interp(z, (0.7, 1.0), (1.5, 5)))
    table = joints.divided(f, owner, free, v[:, 1] < 0, soft)
    table[stiff] = np.eye(7)[FRONT]
    return table


def _head(v, f, stiff):
    """How much the skin of the front goes with the head. The rest goes with the neck.

    The skin gives way from the shoulders to the head. Under the frill it therefore sinks away before the bone when the
    head goes up, and folds nowhere.
    """
    free = np.where(stiff, 0, step(v[:, 0], 1.70, 1.82))
    table = rig.weigh(f, stiff.astype(int), free, 2, soft=0.3)
    return np.where(stiff, 1, rig.blur(f, table, np.where(stiff, 0.3, 12))[:, 1])


def _from_blade(p):
    """How far each place lies from the shoulder blade, seen from the side."""
    low, high = (joint(name)[[0, 2]] / 1000 for name in ("shoulder", "scapula_top"))
    side = p[:, [0, 2]] - high
    along = np.clip(side @ (low - high) / ((low - high) @ (low - high)), 0, 1)
    return np.linalg.norm(side - along[:, None] * (low - high), axis=1)


def _blade(p):
    """How much each place of the trunk goes with the shoulder blade. It glides under the skin and takes it along by a
    little more than half its way."""
    return 0.6 * (1 - step(_from_blade(p), 0.10, 0.50)) * step(p[:, 1], 0.12, 0.38) * step(p[:, 2], 1.0, 1.3)


def hide(v, f, jaw, bones):
    """One row for each vertex of the hide and one column for each bone. jaw tells how much each vertex goes with the
    jaw."""
    at = {name: np.asarray(bone.at, float) for name, bone in bones.items()}
    column = {name: i for i, name in enumerate(bones)}
    p, right = joints.left(v), v[:, 1] < 0
    stiff = (_from_skull(v) < ON_SKULL) | (v[:, 0] > 3.05) | ((jaw > 0.02) & (v[:, 0] > 2.75))
    part, on_head, blade = _parts(v, f, at, stiff), _head(v, f, stiff), _blade(p)
    out = np.zeros((len(v), len(bones)))
    out[:, column["trunk"]] = part[:, TRUNK] * (1 - blade)
    out[:, column["cervicals"]] = part[:, FRONT] * (1 - on_head)
    out[:, column["skull"]] = part[:, FRONT] * on_head * (1 - jaw)
    out[:, column["dentary"]] = part[:, FRONT] * on_head * jaw
    tail = ("caudals_1", "caudals_2", "caudals_3")
    share = joints.chain(p, [at[name] for name in tail[1:]], [(-0.8, 0, -0.6)] * 2, (0.2, 0.2))
    out[:, [column[name] for name in tail]] = part[:, TAIL, None] * share

    def leg(names, *spans):
        return joints.leg(p, [at[f"left_{name}"] for name in names], spans)

    legs = (
        (HIND, HIND_LEG, leg(HIND_LEG, (0.24, 0.24), (0.15, 0.13))),
        (FORE, FORE_LEG, leg(FORE_LEG, (0.17, 0.17), (0.12, 0.12))),
    )
    for side, own, more in (("left", ~right, 0), ("right", right, 2)):
        out[:, column[f"{side}_scapula"]] = part[:, TRUNK] * blade * own
        for leg, names, share in legs:
            out[:, [column[f"{side}_{name}"] for name in names]] = part[:, leg + more, None] * share
    out[out < 2e-3] = 0
    return out / out.sum(1, keepdims=True)


def weights(made, shares, bones):
    """{mesh: one row per vertex, one column per bone}. made holds the meshes in meters, shares how much of them goes
    with the jaw, as animal.py saves both."""
    column = {name: i for i, name in enumerate(bones)}
    v, f = made["hide"]
    out = {"hide": hide(v, f, np.asarray(shares["hide"], float), bones)}
    out["claws"] = rigid_weights(*made["claws"], v, out["hide"])
    for name in ("mouth", "horn", "eyes"):
        jaw = np.asarray(shares.get(name, np.zeros(len(made[name][0]))), float)
        out[name] = np.zeros((len(jaw), len(bones)))
        out[name][:, column["skull"]], out[name][:, column["dentary"]] = 1 - jaw, jaw
    return out


def loaded(made, bones):
    """The same bones with the weight of the flesh round them, measured in the finished skin. made is in meters.

    The skin is filled with small cells. Each goes to the nearest bone of its part of the body and weighs as much as in
    check.py, which adds them up for the whole animal: the trunk holds lungs and guts, the horns are bone, and the frill
    is thin bone between skin and flesh.
    """
    c, names = SPEC["movement"]["masses"], list(bones)
    whole = joined(made["hide"], made["mouth"])  # They enclose the body together.
    meshes = [(1000 * v, f) for v, f in (whole, made["horn"], made["claws"])]
    near = {
        "trunk": ["trunk", *(name for name in bones if name.endswith("_upper"))],
        "limbs": [f"{side}_{name}" for side in ("left", "right") for name in (*HIND_LEG, *FORE_LEG)],
        "tail": [name for name in bones if name.startswith("caudals")],
    }
    cells = []
    for part, p in check.parts(masses.fill(meshes, check.CELL)).items():
        density, local, p = check.density(part, p), head_frame().back(p), p / 1000
        if part in near:
            owner = rig.owners(p, {name: bones[name] for name in near[part]})
            owner = np.array([names.index(name) for name in near[part]])[owner]
        elif part == "neck":
            owner = np.full(len(p), names.index("cervicals"))
        else:
            owner = np.where(mouth().share(local) > 0.5, names.index("dentary"), names.index("skull"))
        if part in ("neck", "trunk"):
            # The muscles on the outside of a shoulder blade go with it.
            on = (_from_blade(p) < c["on_blade"]) & (np.abs(p[:, 1]) > bones["left_fore_upper"].at[1])
            sides = [names.index(f"{side}_scapula") for side in ("left", "right")]
            owner = np.where(on, np.where(p[:, 1] > 0, *sides), owner)
        cells.append((owner, p, density * (check.CELL / 1000) ** 3))
    return masses.loaded(bones, *(np.concatenate(rows) for rows in zip(*cells)))

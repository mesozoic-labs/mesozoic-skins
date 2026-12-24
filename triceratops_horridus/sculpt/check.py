"""Measure the finished mesh and print it beside the evidence in adult.json.

python check.py MESH.npz               sizes, outline, volume, mass, torn places, hooves, beak and the bones under the skin
python check.py MESH.npz --stations    every station of the outline as well
python check.py MESH.npz --bones FILE  the bones of the evidence in full detail too, which are too large for the repository
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import animal
import clay
import face
import head
import mesh
import skeleton
from sculptkit import surface
from sculptkit.parts import joined
from spec import SPEC, foot_frame, head_frame, joint, turned_jaw

#: Density in kg/m3 of each part, as Dempsey et al. 2025 assume them, to allow for lungs and airways.
DENSITY = {"head": 1000, "neck": 800, "trunk": 850, "tail": 1000, "limbs": 1000, "frill and horns": 2000}


def cut(v, f, axis, at):
    """The points where the edges of a mesh cross a plane."""
    edges = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    a, b = v[edges[:, 0]], v[edges[:, 1]]
    crosses = (a[:, axis] > at) != (b[:, axis] > at)
    a, b = a[crosses], b[crosses]
    return a + ((at - a[:, axis]) / (b[:, axis] - a[:, axis]))[:, None] * (b - a)


def _left_of(a, b, p):
    return (b[:, 0] - a[:, 0]) * (p[:, 1] - a[:, 1]) > (b[:, 1] - a[:, 1]) * (p[:, 0] - a[:, 0])


def fill(meshes, cell=20.0):
    """Cells of cell mm inside any of the closed meshes: (centers in mm, inside or not) as grids."""
    low = np.min([v.min(0) for v, _ in meshes], 0) - cell
    count = np.ceil((np.max([v.max(0) for v, _ in meshes], 0) + cell - low) / cell).astype(int)
    axes = [low[i] + cell * (np.arange(count[i]) + 0.5) for i in range(3)]
    inside = np.zeros(count, bool)
    for v, f in meshes:
        turns = np.zeros(count + (0, 1, 0), np.int16)
        a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
        normal = np.cross(b - a, c - a)
        ok = np.abs(normal[:, 1]) > 1e-9
        a, b, c, normal = a[ok], b[ok], c[ok], normal[ok]
        first = np.ceil((np.min([a, b, c], 0) - low) / cell - 0.5).astype(int)
        last = np.floor((np.max([a, b, c], 0) - low) / cell - 0.5).astype(int)
        for i in range(int((last - first)[:, 0].max()) + 1):
            for k in range(int((last - first)[:, 2].max()) + 1):
                n = np.flatnonzero((first[:, 0] + i <= last[:, 0]) & (first[:, 2] + k <= last[:, 2]))
                ix, iz = first[n, 0] + i, first[n, 2] + k
                p = np.stack([axes[0][ix], axes[2][iz]], 1) + (1e-4, 2e-4)  # Not on an edge.
                q = [t[n][:, [0, 2]] for t in (a, b, c)]
                side = [_left_of(q[m], q[(m + 1) % 3], p) for m in range(3)]
                hit = (side[0] == side[1]) & (side[1] == side[2])
                n, ix, iz, p = n[hit], ix[hit], iz[hit], p[hit]
                y = a[n, 1] - ((p[:, 0] - a[n, 0]) * normal[n, 0] + (p[:, 1] - a[n, 2]) * normal[n, 2]) / normal[n, 1]
                iy = np.clip(np.ceil((y - low[1]) / cell - 0.5).astype(int), 0, count[1])
                np.add.at(turns, (ix, iy, iz), -np.sign(normal[n, 1]).astype(np.int16))
        inside |= np.cumsum(turns, axis=1)[:, :-1] > 0
    return np.meshgrid(*axes, indexing="ij", sparse=True), inside


def parts(grid, inside):
    """Which part of the body each filled cell belongs to: {name: cells as (x, y, z) in mm}."""
    index = np.nonzero(inside)
    p = np.stack([grid[i].ravel()[index[i]] for i in range(3)], 1)
    local = head_frame().back(p)
    ornament = (local[:, 0] < -1130) | ((local[:, 2] > 575) & (local[:, 0] > -850)) | (np.abs(local[:, 1]) > 430)
    head = (local[:, 0] > -1040) & (p[:, 0] > 2650) | (p[:, 0] > 2950)
    frill = (p[:, 0] > 2300) & ornament & (np.abs(p[:, 1]) + 0.75 * (p[:, 2] - 1500) > 330) & (local[:, 0] > -1850)
    x, y, z = p[:, 0], np.abs(p[:, 1]), p[:, 2]
    limb = (
        ((x > -650) & (x < 560) & (y > 230) & (z < 1150))
        | ((x > 1050) & (x < 2050) & (y > 330) & (z < 1050))
        | (z < 760)
    )
    label = np.select([frill, head, limb & (x < 2100), x > 1990, x > -800], [0, 1, 2, 3, 4], 5)
    names = ("frill and horns", "head", "limbs", "neck", "trunk", "tail")
    return {name: p[label == i] for i, name in enumerate(names)}


def density(name, p):
    """How much a cubic meter weighs in each cell of a part, in kg. The frill, a thin plate of bone between skin and
    flesh, weighs less than the solid bone of the horns."""
    out, local = np.full(len(p), float(DENSITY[name])), head_frame().back(p)
    if name == "frill and horns":
        out[(local[:, 0] < -1130) | (np.abs(local[:, 1]) > 430)] = SPEC["movement"]["masses"]["frill"]
    return out


def ground(v, part):
    """Length along the body and width across it, in mm, of what a left foot or hand sets on the ground."""
    low, high = {"hind_foot": (-700, 900), "hand": (1100, 2300)}[part]
    p = v[(v[:, 2] < 10) & (v[:, 1] > 0) & (v[:, 0] > low) & (v[:, 0] < high)]
    return np.ptp(p[:, 0]), np.ptp(p[:, 1])


def _evidence_head(points):
    """Places of the mesh in the head frame of the evidence, in meters: X forward along the upper teeth, Z up."""
    frame = SPEC["head_evidence"]["frame"]
    p = head_frame().back(points) - frame["origin"]
    a = np.deg2rad(frame["turn"])
    return (
        np.column_stack([np.cos(a) * p[:, 0] + np.sin(a) * p[:, 2], p[:, 1], np.cos(a) * p[:, 2] - np.sin(a) * p[:, 0]])
        / 1000
    )


def head_width(made):
    """Half width of the head at the places of the evidence. Rows of (X, Z, evidence, mesh) in meters."""
    v, f = _evidence_head(made["hide"][0]), made["hide"][1]
    beak, g = _evidence_head(made["horn"][0]), made["horn"][1]
    rows = []
    for x in sorted({row[0] for row in SPEC["head_evidence"]["half_width"]}):
        p = cut(v, f, 0, x)
        if x > 0.75:
            p = np.vstack([p, cut(beak, g, 0, x)])
        p = p[(p[:, 1] > 0) & (p[:, 1] < 0.5)]
        for _, z, want in (row for row in SPEC["head_evidence"]["half_width"] if row[0] == x):
            near = p[np.abs(p[:, 2] - z) < 0.012]
            if len(near):
                rows.append((x, z, want, near[:, 1].max()))
    return np.array(rows)


def places(made):
    """Where the features of the head ended up. Rows of (name, evidence, mesh) in meters."""
    known = SPEC["head_evidence"]["landmarks"]
    horn = made["horn"][0][made["horn"][0][:, 1] >= -1] / 1000
    local = _evidence_head(1000 * horn)
    brow, nose = local[:, 2] > 0.5, (local[:, 2] > 0.24) & (local[:, 1] < 0.09) & (local[:, 0] > 0.6)
    cheek = (local[:, 0] < 0.4) & (local[:, 2] < 0)
    hide = made["hide"][0] / 1000
    frill = hide[(np.abs(hide[:, 1]) < 0.06) & (hide[:, 0] > 2.3)]
    ear = head_frame()(SPEC["ear"]["place"]) / 1000
    ear = hide[np.hypot(*(hide - ear)[:, [0, 2]].T) + 9 * (hide[:, 1] < 0) < 0.006]
    found = {
        "brow horn, tip of the sheath": horn[brow][horn[brow][:, 0].argmax()],
        "nose horn, tip of the sheath": horn[nose][local[nose][:, 2].argmax()],
        "cheek horn, tip with horn cap": horn[cheek][local[cheek][:, 1].argmax()],
        "frill, top at the middle": frill[frill[:, 2].argmax()],
        "eyeball, center": head_frame()(face.EYE) / 1000,
        "ear opening": ear.mean(0),
        "corner of the mouth (skin)": head_frame()(face.LIP[-1]) / 1000,
    }
    return [(name, np.array(known[name]), place) for name, place in found.items()]


def _along(points, base, tip, count=14):
    """Length of a horn along its curve, through the middles of slices between its base and its tip."""
    way = (points - base) @ (tip - base) / np.sum((tip - base) ** 2)
    middles = [points[np.abs(way - s) < 0.03] for s in np.linspace(0.08, 0.94, count)]
    line = np.vstack([base, [(m.min(0) + m.max(0)) / 2 for m in middles], tip])
    return np.linalg.norm(np.diff(line, axis=0), axis=1).sum()


def measure(made):
    """{name: value in meters, cubic meters or tonnes} for everything in SPEC["evidence"]."""
    hide, skin = made["hide"]
    local, horn = head_frame().back(hide), head_frame().back(made["horn"][0])
    snout = horn[(np.abs(horn[:, 1]) < 60) & (horn[:, 0] > -300)]
    beak = snout[snout[:, 0].argmax()]
    edge = head.rim(head.skull())
    edge = np.vstack([edge, edge * (1, -1, 1)])
    frill = local[local[:, 0] < -1100]
    frill = frill[cKDTree(edge).query(frill, distance_upper_bound=80)[0] < 80]
    cuts = [cut(hide, skin, 0, x) for x in np.arange(300, 1050, 50)]
    socket = np.array(SPEC["brow_horn"]["base"], float)
    brow = horn[(horn[:, 1] > 60) & (horn[:, 2] > 560)]
    tip = brow[np.linalg.norm(brow - socket, axis=1).argmax()]
    centra = np.array(
        [place for name, place in SPEC["skeleton"]["centra"].items() if name.startswith("Ca")] + [SPEC["tail_tip"]]
    )
    centra = centra[np.argsort(centra[:, 0])]
    whole = joined(made["hide"], made["mouth"]) if "mouth" in made else made["hide"]  # They enclose the body together.
    grid, inside = fill([whole, made["horn"], made["claws"]])
    cells = parts(grid, inside)
    share = 20.0**3 / 1e9
    each = {name: share * density(name, p) for name, p in cells.items()}
    weight = {name: w.sum() for name, w in each.items()}
    middle = sum(w @ cells[name] for name, w in each.items()) / sum(weight.values())
    foot, hand = (ground(np.vstack([hide, made["claws"][0]]), part) for part in ("hind_foot", "hand"))
    thigh = np.vstack([cut(hide, skin, 0, x) for x in np.arange(-300, 350, 50)])
    span = {
        "thigh": ("hip", "knee"), "shank": ("knee", "ankle"), "upper_arm": ("shoulder", "elbow"), "forearm": ("elbow", "wrist"),
    }  # fmt: skip
    found = {
        "length": (head_frame()(snout)[:, 0].max() - hide[:, 0].min()) / 1000,
        "horn_length": (made["horn"][0][:, 0].max() - hide[:, 0].min()) / 1000,
        "tail": np.linalg.norm(np.diff(centra, axis=0), axis=1).sum(),
        "hip": joint("hip")[2] / 1000,
        "shoulder": joint("shoulder")[2] / 1000,
        "back": max(p[np.abs(p[:, 1]) < 60][:, 2].max() for p in cuts) / 1000,
        "belly": min(p[np.abs(p[:, 1]) < 60][:, 2].min() for p in cuts + [cut(hide, skin, 0, 1150)]) / 1000,
        "barrel": max(np.ptp(p[:, 1]) for p in cuts[4:]) / 1000,
        "hips": np.ptp(thigh[:, 1]) / 1000,
        "skull": np.linalg.norm(frill - beak, axis=1).max() / 1000,
        "condyle": np.linalg.norm(beak - SPEC["skull"]["condyle"]) / 1000,
        "frill": np.ptp(frill[:, 1]) / 1000,
        "frill_top": head_frame()(frill)[:, 2].max() / 1000,
        "cheeks": np.ptp(horn[(horn[:, 0] < -800) & (horn[:, 2] < 200)][:, 1]) / 1000,
        "brow_horn": _along(brow, socket, tip) / 1000,
        "horn_tips": 2 * tip[1] / 1000,
        "nose_horn": (snout[:, 2].max() - SPEC["nose_horn"]["snout_line"]) / 1000,
        "foot_length": foot[0] / 1000, "foot_width": foot[1] / 1000, "hand_length": hand[0] / 1000, "hand_width": hand[1] / 1000,
        "volume": sum(len(p) for p in cells.values()) * share,
        "mass": sum(weight.values()) / 1000,
        "com_x": middle[0] / 1000,
        "com_z": (joint("hip")[2] - middle[2]) / 1000,
    }  # fmt: skip
    found |= {name: np.linalg.norm(joint(a) - joint(b)) / 1000 for name, (a, b) in span.items()}
    return found, {name: (len(p) * share, weight[name] / 1000) for name, p in cells.items()}


def outline(made):
    """The skin at the stations of the evidence. Rows of (name, evidence, mesh) in meters."""
    hide, skin = made["hide"]
    v = np.vstack([hide, made["claws"][0]])
    f = np.vstack([skin, made["claws"][1] + len(hide)])
    rows, known = [], SPEC["outline_evidence"]
    for x, back, belly, half, wide in known["body"]:
        p = cut(v, f, 0, 1000 * x)
        if not len(p):
            continue
        middle = p[np.abs(p[:, 1]) < 45]
        if x > 2.3:  # The frill stands over the neck there and is far wider.
            p = p[p[:, 2] < 1550]
        rows.append(
            (f"x {x:5.2f}", (back, belly, wide or half), (middle[:, 2].max(), middle[:, 2].min(), np.ptp(p[:, 1]) / 2))
        )
    for leg, near in (("hind", (-800, 700)), ("fore", (1000, 2150))):
        for z, *edges in known[leg]:
            p = cut(v, f, 2, max(1000 * z, 12))
            p = p[(p[:, 1] > 60) & (p[:, 0] > near[0]) & (p[:, 0] < near[1])]
            rows.append((f"{leg} {z:4.2f}", edges, (p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max())))
    return [(name, np.array(want), np.array(have) / 1000) for name, want, have in rows]


def _standing(file):
    """The standing bones of the evidence in mm, in full detail, with the thumb turned as in the sculpt.

    Its lower jaw is left out: there it is held a little open and farther forward. So are the sheaths of its horns, which
    are not bones.
    """
    with np.load(file, allow_pickle=False) as stored:
        v, bone, names = 1000.0 * stored["v"], stored["bone"], json.loads(str(stored["names"]))
    out = {name: v[bone == i] for i, name in enumerate(names) if name != "mandible" and "sheath" not in name}
    for name, step in SPEC["hand"]["thumb"].items():
        out[name] = skeleton.turned(out[name], **step)
    return out


def under_skin(file=None):
    """For every bone of the left side: how deep in mm its shallowest place lies in skin, horn or hoof, and where that is.

    Every point of the bones counts.
    """
    bones = _standing(file) if file else {name: v for name, (v, _) in skeleton.standing().items()}
    out = {}
    for name, v in bones.items():
        v = v[v[:, 1] > -1]
        if name.endswith("_R") or not len(v):
            continue
        depth = np.full(len(v), -np.inf)
        for field, low, high in animal.solid():
            near = np.flatnonzero(((v > low) & (v < high)).all(1))
            if len(near):
                depth[near] = np.maximum(depth[near], -field(v[near]))
        out[name] = depth.min(), v[depth.argmin()]
    return out


def bent(made, limits=(45, 60, 90)):
    """How many edges of the hide are bent by more than so many degrees where they can be seen. Such places look torn.

    What lies between the closed lips, in horn, in a hoof or in an eyeball cannot be seen.
    """
    v, f = made["hide"]
    normal = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-9)[:, None]
    rows, _ = mesh.edges(f, len(v))
    bend = np.rad2deg(np.arccos(np.clip((normal[rows[:, 4]] * normal[rows[:, 5]]).sum(1), -1, 1)))
    sharp = np.flatnonzero(bend > limits[0])
    middle = v[rows[sharp, :2]].mean(1)
    left = middle * np.where(middle[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
    seen = np.linalg.norm(left - head_frame()(face.EYE), axis=1) > face.EYE_RADIUS - 0.5
    for i, (field, low, high) in enumerate(animal.solid()):
        places, least = (middle, -1.5) if i == 0 else (left, -0.3)
        near = np.flatnonzero(((places > low) & (places < high)).all(1))
        seen[near] &= field(places[near]) > least
    return [int((bend[sharp][seen] > limit).sum()) for limit in limits], middle[seen]


def hooves(made):
    """For every hoof the share of its surface that lies outside the skin: {name: share}.

    Only what is higher than 20 mm counts, and only the length of the hoof before the edge of the skin, not its root.
    """
    (v, f), skin = made["claws"], animal.solid()[0][0]
    _, piece = surface.pieces(f, len(v))
    middle = v[f].mean(1)
    area = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1)
    free, out = area * (skin(middle) > 0), {}
    left = middle * np.where(middle[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
    for part in ("hind_foot", "hand"):
        local, digits = foot_frame(part).back(left), SPEC[part]["digits"]
        for name, digit in digits.items():
            a = np.deg2rad(digit["turn"])
            away = np.array(digit["tip"], float) - local[:, :2]
            back, aside = away @ (np.cos(a), np.sin(a)), np.abs(away @ (-np.sin(a), np.cos(a)))
            front = (np.abs(back - 20) < 20) & (aside < 0.4 * digit["width"]) & (np.abs(local[:, 2]) < digit["height"])
            for side, sign in (("left", 1), ("right", -1)):
                here = piece[f[front & (sign * middle[:, 1] > 0), 0]]
                own = (piece[f[:, 0]] == np.bincount(here).argmax()) & (middle[:, 2] > 20) & (back < digit["length"])
                out[f"{part} {name} {side}".replace("_", " ")] = free[own].sum() / area[own].sum()
    return out


def beak(made, angles=(0, 5, 10, 15, 20)):
    """How near in mm the lower beak comes to the upper one while the mouth opens. Rows of (degrees, distance)."""
    v, f = made["horn"]
    local, (_, piece) = head_frame().back(v), surface.pieces(f, len(v))
    middle = np.array([local[piece == i].mean(0) for i in range(piece.max() + 1)])
    upper, lower = (np.linalg.norm(middle - place, axis=1).argmin() for place in ((-130, 0, 60), (-240, 0, -60)))
    away = mesh.Solid(local, f[piece[f[:, 0]] == upper], 1.0)
    return [(angle, away(turned_jaw(local[piece == lower], angle)).min()) for angle in angles]


def _shallowest(depth, whose):
    depth = sorted(depth.items(), key=lambda row: row[1][0])
    out = sum(low < 0 for _, (low, _) in depth)
    print(f"\n{len(depth) - out} of {len(depth)} {whose} lie wholly under skin, horn or hoof. The shallowest, in mm:")
    print(", ".join(f"{name} {low:.1f} at ({x:.0f}, {y:.0f}, {z:.0f})" for name, (low, (x, y, z)) in depth[:16]))


def report(made, stations=False, bones=None):
    found, cells = measure(made)
    print(f"{'':52s}{'mesh':>8s}{'evidence':>10s}{'off by':>8s}   range")
    for name, known in SPEC["evidence"].items():
        have, want, (low, high) = found[name], known["value"], known["range"]
        mark = "" if low - 0.005 <= have <= high + 0.005 else "  OUTSIDE"
        what = f"{known['what']} ({known['unit']})"
        print(f"{what:52s}{have:8.2f}{want:10.2f}{100 * (have / want - 1):+7.0f}%   {low:g} to {high:g}{mark}")
    print("\n" + ", ".join(f"{name} {volume:.2f} m3 / {mass:.2f} t" for name, (volume, mass) in cells.items()))
    rows = outline(made)
    for title, part, names in (
        ("body", "x", ("back", "belly", "half width")),
        ("hind leg", "hind", ("rear", "front", "inner", "outer")),
        ("foreleg", "fore", ("rear", "front", "inner", "outer")),
    ):
        off = np.array([have - want for name, want, have in rows if name.startswith(part)]) * 100
        text = ", ".join(
            f"{name} {a:+.0f} cm (widest {b:+.0f})" for name, a, b in zip(names, off.mean(0), _widest(off))
        )
        print(f"{title} against the outline of the evidence, on average: {text}")
    width = head_width(made)
    off = 100 * (width[:, 3] - width[:, 2])
    worst = ", ".join(
        f"{a:+.0f} at X {x:g}, Z {z:g}" for a, (x, z, _, _) in sorted(zip(off, width), key=lambda r: -abs(r[0]))[:4]
    )
    print(
        f"half width of the head at {len(off)} places: {off.mean():+.1f} cm on average, {np.abs(off).mean():.1f} without sign; {worst}"
    )
    for name, want, have in places(made):
        print(f"{name}: {100 * np.linalg.norm(have - want):.0f} cm from its place")
    if stations:
        for x in np.unique(width[:, 0]):
            print(f"head X {x:4.2f}", "  ".join(f"Z{z:+.2f} {b:.2f}/{a:.2f}" for _, z, a, b in width[width[:, 0] == x]))
        for name, want, have in rows:
            print(f"{name:10s}", " ".join(f"{h:6.2f}/{w:5.2f}" for h, w in zip(have, want)))
    print(", ".join(f"{len(f):,} triangles of {name}" for name, (_, f) in made.items()), end="")
    print(f": {sum(len(f) for _, f in made.values()):,} in all")
    (some, more, most), _ = bent(made)
    print(f"edges of the hide in sight that are bent by more than 45 degrees: {some}, 60: {more}, 90: {most}")
    free = sorted(hooves(made).items(), key=lambda row: row[1])
    low = "" if free[0][1] > 1 / 3 else "  TOO LITTLE"
    print(f"share of the hooves in sight, higher than 20 mm: {', '.join(f'{n} {100 * s:.0f}%' for n, s in free)}{low}")
    gaps = ", ".join(f"{gap:.1f} mm apart at {angle}" for angle, gap in beak(made))
    print(f"beak while the mouth opens: {gaps} degrees")
    _shallowest(under_skin(), "bones")
    if bones:
        _shallowest(under_skin(bones), "bones of the evidence in full detail")


def _widest(off):
    return off[np.abs(off).argmax(0), np.arange(off.shape[1])]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mesh")
    parser.add_argument("--stations", action="store_true")
    parser.add_argument("--bones", metavar="FILE")
    args = parser.parse_args()
    report(clay.load(args.mesh), args.stations, args.bones)

"""Measure the finished mesh and print it beside the evidence.

python check.py OUT/form.npz               sizes, outline, plates, feet, weight, what can be seen, bones under the skin
python check.py OUT/form.npz --stations    every station of the outline as well

The numbers of the evidence stand in the section "evidence" of adult.json. Nothing else reads that section, so a fault of
the sculpt cannot hide in it.
"""

import argparse
import sys
from functools import cache
from pathlib import Path

import numpy as np
from scipy.ndimage import binary_dilation
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import animal
import clay
import face
import feet
import plates
import skeleton
from adult import SPEC, head_frame, hinge, joint
from sculptkit import crossing, horns, jaws, masses, measure, mesh, surface
from sculptkit.mesh import section

EVIDENCE = SPEC["evidence"]
#: Density in kg/m3 of each part, as Dempsey et al. 2025 assume them, to allow for lungs and airways.
DENSITY = {"head": 1000, "neck": 800, "trunk": 850, "tail": 1000, "limbs": 1000, "plates and spikes": 2000}
#: The width in mm of the cells that are weighed. Plates are thinner than that and need finer ones.
CELL, FINE = 15.0, 6.0


@cache
def flesh():
    """The skin with its collars and folds, as a field."""
    return animal.hide()


def _parts(p):
    """Which part of the body each cell with its middle at p belongs to: {name: cells as (x, y, z) in mm}."""
    x, y, z = p[:, 0], np.abs(p[:, 1]), p[:, 2]
    belly = np.interp(x, *np.array(EVIDENCE["stations"]["rows"])[:, [0, 1]].T)
    limb = (np.abs(x - 40) < 330) & (z < 1150) & (y > 120) | (np.abs(x - 1230) < 330) & (z < 800) & (y > 150)
    head = head_frame().back(p)[:, 0] > -351
    label = np.select([limb | (z < belly - 40), head & (x > 2380), x > 1600, x > -300], [0, 1, 2, 3], 4)
    return {name: p[label == i] for i, name in enumerate(("limbs", "head", "neck", "trunk", "tail"))}


def weighed(made):
    """{part: (cubic meters, kilograms)} and the center of mass in mm. Of plates and spikes the free part counts."""
    cells = _parts(masses.fill([made["hide"]], CELL))
    share = CELL**3 / 1e9
    out = {name: (len(p) * share, len(p) * share * DENSITY[name]) for name, p in cells.items()}
    middle = sum(p.sum(0) * share * DENSITY[name] for name, p in cells.items())
    horn = np.vstack([masses.fill([made[name]], FINE) for name in ("plates", "horn")])
    horn = horn[flesh()(horn) > 0]
    fine = FINE**3 / 1e9
    out["plates and spikes"] = len(horn) * fine, len(horn) * fine * DENSITY["plates and spikes"]
    middle = middle + horn.sum(0) * fine * DENSITY["plates and spikes"]
    return out, middle / sum(weight for _, weight in out.values())


def _sole(made, part):
    """Length and width in mm of what the left foot sets on the ground, along the foot and across it."""
    p = np.vstack([made["hide"][0], made["hooves"][0]])
    p = feet.frame(part).back(p[p[:, 1] > 0])
    p = p[(np.abs(p[:, 2]) < 9) & (np.hypot(p[:, 0], p[:, 1]) < 400)]
    return np.ptp(p[:, 0]), np.ptp(p[:, 1])


def sizes(made, numbers):
    """{name: value} for everything in the sizes of the evidence, in meters, cubic meters and kilograms."""
    v, f = made["hide"]
    probe, horn = measure.Probe(v, f), made["horn"][0]
    beak, own = horn[numbers["horn"] == 0], np.array(EVIDENCE["stations"]["rows"], float)

    def middle(x, way):  # Where the skin is on the midline above and below a place in the middle of the body.
        z = np.interp(x, own[:, 0], own[:, 1:3].mean(1))
        return z + way * probe.reach((x + 0.3, 0.3, z), (0, 0, way))

    def width(x, above):
        p = section(v, f, 0, x)
        return np.ptp(p[p[:, 2] > above][:, 1])

    head = head_frame().back(v)
    head = head[(head[:, 0] > -345) & (v[:, 0] > 2380)]
    weight, center = weighed(made)
    volume = sum(cubic for name, (cubic, _) in weight.items() if name != "plates and spikes")
    out = {
        "length": beak[:, 0].max() - v[:, 0].min(),
        "back": max(middle(x, 1) for x in range(-400, 1, 40)),
        "belly": min(middle(x, -1) for x in range(900, 1360, 30)),
        "hips": width(500, 1100),
        "ribs": width(950, 900),
        "waist": width(200, 1100),
        "beak": beak[beak[:, 0].argmax(), 2],
        "head": np.ptp(head[:, 1]),
        "plate_13": made["plates"][0][numbers["plates"] == 13][:, 2].max(),
        "ahead": center[0],
        "under": joint("hip")[2] - center[2],
    }
    for part in feet.PARTS:
        out[f"{part}_length"], out[f"{part}_width"] = _sole(made, part)
    out = {name: value / 1000 for name, value in out.items()}
    return out | {"volume": volume, "mass": sum(kg for _, kg in weight.values())}, weight


def _area(p):
    """The area in square meters inside a level or upright cut of the body, from the places where it meets the edges of
    the mesh: both coordinates in mm. The cut has one outline that runs round its middle."""
    middle = (p.min(0) + p.max(0)) / 2
    turn = np.arctan2(*(p - middle)[:, ::-1].T)
    q = p[turn.argsort()]
    return 0.5e-6 * abs(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)))


def outline(made):
    """The body at the stations of the evidence. Rows of (x, wanted, got): bottom, top and half width in mm, and area.

    The width is taken at the height of the widest place. What the evidence leaves out is not measured: the area where a
    limb joins, and the top, the width and the area where the collar of a plate or spike rises from it.
    """
    v, f = made["hide"]
    feet_of_horn, rows = cKDTree(plates.edges()), []
    for x, bottom, top, half, widest, area in EVIDENCE["stations"]["rows"]:
        p = section(v, f, 0, x + 0.01)[:, 1:]
        if not len(p):  # The tail ends before this place.
            continue
        away = np.abs(p[:, 0])
        middle = p[away < max(0.06 * half, np.sort(away)[min(9, len(p) - 1)] + 0.1)]
        away = np.abs(p[:, 1] - widest)
        near = p[away < max(0.03 * (top - bottom), np.sort(away)[min(5, len(p) - 1)] + 0.1)]
        got = np.array((middle[:, 1].min(), middle[:, 1].max(), np.abs(near[:, 0]).max(), _area(p)))
        reach = 110 if -2750 < x < -2300 else 60  # The feet of the spikes spread further over the thin tail.
        if feet_of_horn.query((x, 0, top))[0] < reach:
            got[1] = np.nan
        if feet_of_horn.query((x, half, widest))[0] < reach:
            got[2:] = np.nan
        if -330 < x < 420 or 900 < x < 1560:
            got[3] = np.nan
        rows.append((x, np.array((bottom, top, half, area)), got))
    return rows


def limb_cuts(made):
    """The left limbs at the level cuts of the evidence. Rows of (limb, z, wanted, got): rear, front, inner, outer."""
    v = np.vstack([made["hide"][0], made["hooves"][0]])
    f = np.vstack([made["hide"][1], made["hooves"][1] + len(made["hide"][0])])
    rows = []
    for limb, high, near in (("hind", 800, (-600, 500)), ("fore", 700, (850, 1600))):
        for z, *want, turned in EVIDENCE["limb_cuts"][limb]:
            if 20 < z < high:
                p = section(v, f, 2, z)
                p = p[(p[:, 1] > 60) & (p[:, 0] > near[0]) & (p[:, 0] < near[1])]
                middle, a = np.array((*EVIDENCE["limb_cuts"]["turned_about"][:2],)), np.deg2rad(turned)
                q = p[:, :2]
                if turned:  # The evidence gives the box round the cut before the foot is turned outward.
                    q = middle + (q - middle) @ np.array(((np.cos(a), -np.sin(a)), (np.sin(a), np.cos(a))))
                rows.append(
                    (limb, z, np.array(want), np.array((q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max())))
                )
    return rows


def blades(made, numbers):
    """Each plate as far as it can be seen: {number: (free height, free length, lean in degrees, highest place)}."""
    out, own = {}, numbers["plates"]
    v, f = made["plates"]
    free = flesh()(v) > 0
    for number, plate in plates.plates().items():
        p = v[(own == number) & free]
        q = plate.place.back(p)
        rim = v[f[(own[f[:, 0]] == number) & (free[f].any(1) & ~free[f].all(1))]].reshape(-1, 3)
        away = np.linalg.svd(p - p.mean(0), full_matrices=False)[2][2]
        lean = np.rad2deg(np.arcsin(abs(away[2]) / np.linalg.norm(away)))
        height = q[:, 2].max() - np.median(plate.place.back(rim)[:, 2])
        out[number] = height, np.ptp(q[:, 0]), lean, p[p[:, 2].argmax()]
    return out


def seen(made, numbers):
    """The share of the surface of each piece of horn that lies outside the skin: {name: share}.

    Of a hoof only what is higher than 12 mm counts.
    """
    out, skin = {}, flesh()
    names = {"plates": lambda i: f"plate {i}", "horn": lambda i: HORNS[i]}
    for kind, name in names.items():
        v, f = made[kind]
        free, area, own = _free(v, f, skin)
        for i in np.unique(numbers[kind]):
            here = numbers[kind][f[:, 0]] == i
            out[name(i)] = area[here & free].sum() / area[here].sum()
    v, f = made["hooves"]
    free, area, own = _free(v, f, skin)
    high = v[f][:, :, 2].mean(1) > 12
    for i in range(own.max() + 1):
        here = (own == i) & high
        x, y = v[f[own == i]].mean((0, 1))[:2]
        out[f"hoof at {x:.0f}, {y:.0f}"] = area[here & free].sum() / area[here].sum()
    return out


HORNS = ("upper beak", "lower beak", "left front spike", "right front spike", "left rear spike", "right rear spike")


def _free(v, f, skin):
    area = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1)
    return skin(v[f].mean(1)) > 0, area, surface.pieces(f, len(v))[1][f[:, 0]]


def under_skin():
    """For every bone of the scan: how deep in mm its shallowest place lies in skin or horn, and where that is.

    Every point of the bones counts. The right limbs are mirror images of the left ones and are left out. Skull and
    lower jaw are taken as they were set straight.
    """
    out, skull = {}, head_frame()
    for name, (v, _) in skeleton.standing().items():
        if not (name.endswith("_R") and name[:-2] in skeleton.bones.LIMBS):
            v = skull(skeleton.bones.straight(name, skull)[0]) if name in ("skull", "jaw") else v
            depth = np.maximum(-flesh()(v), horns.depth(v, animal.covers()))
            out[name] = depth.min(), v[depth.argmin()]
    return out


def _whole_skin(made):
    """The hide and the lining of the mouth in one piece: they share the places where they meet."""
    (v, f), (w, g) = made["hide"], made["mouth"]
    away, same = cKDTree(v).query(w, distance_upper_bound=1e-3)
    new = ~np.isfinite(away)
    goes = np.where(new, len(v) + np.cumsum(new) - 1, same)
    return np.vstack([v, w[new]]), np.vstack([f, goes[g]])


def crossed(made):
    """How many edges of each plate, spike, beak, hoof and tooth run through another place of the same piece."""
    count = 0
    for name in ("plates", "horn", "hooves", "teeth"):
        v, f = made[name]
        own = surface.pieces(f, len(v))[1][f[:, 0]]
        for i in range(own.max() + 1):
            used, new = np.unique(f[own == i], return_inverse=True)
            count += len(crossing.itself(v[used], new.reshape(-1, 3)))
    return count


def bent(made, limits=(45, 60, 90)):
    """How many edges of the hide are bent by more than so many degrees where they can be seen. Such places look torn.

    What lies in horn, between the closed lips or in an eyeball cannot be seen.
    """
    v, f = made["hide"]
    normal = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-9)[:, None]
    rows, _ = mesh.edges(f, len(v))
    bend = np.rad2deg(np.arccos(np.clip((normal[rows[:, 4]] * normal[rows[:, 5]]).sum(1), -1, 1)))
    sharp = np.flatnonzero(bend > limits[0])
    middle = v[rows[sharp, :2]].mean(1)
    left = middle * np.where(middle[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
    skull = head_frame()
    visible = (
        np.linalg.norm(left - skull(np.array(SPEC["eye"]["center"], float)), axis=1) > SPEC["eye"]["diameter"] / 2 - 0.5
    )
    visible &= (flesh()(middle) > -1.2) & (horns.depth(middle, animal.covers()) < 0.3)
    return [int((bend[sharp][visible] > limit).sum()) for limit in limits], middle[visible]


def beak(made, numbers, angles=(0, 3, 6, 9, 12, 16, 20)):
    """How near in mm the lower beak comes to the upper one while the mouth opens. Rows of (degrees, distance)."""
    v, f = made["horn"]
    own, local = numbers["horn"], head_frame().back(v)
    away = mesh.Solid(local, f[own[f[:, 0]] == 0], 1.0)
    return [(angle, away(jaws.turned(local[own == 1], hinge(), angle)).min()) for angle in angles]


def eye():
    """The left eye: length and height of the opening between the lids, and how high they stand over the ball, in mm."""
    c, (place, *_) = SPEC["eye"], face.dome()
    at = np.arange(-30, 30.1, 0.5)
    a, b = np.meshgrid(at, at, indexing="ij")
    skin, h = flesh(), head_frame()
    free = skin(h(place(a, b, 0.3)).reshape(-1, 3)).reshape(a.shape) > 0
    free &= np.hypot(a, b) < 0.4 * c["diameter"] + 6
    edge = binary_dilation(free, iterations=4) & ~binary_dilation(free, iterations=2)
    high = np.arange(0.3, 9, 0.25)
    inside = np.stack([skin(h(place(a[edge], b[edge], up))) < 0 for up in high], 1)
    return np.ptp(a[free]), np.ptp(b[free]), np.quantile(np.where(inside, high, 0).max(1), (0.1, 0.5, 0.9))


def _widest(off):
    return off[np.abs(off).argmax(0), np.arange(off.shape[1])]


def report(made, numbers, stations=False):
    table = measure.Table(whole=("", "mm", "deg", "kg", "%"))
    found, weight = sizes(made, numbers)
    for name, known in EVIDENCE["sizes"].items():
        table.row(known["what"], found[name], known["value"], known["unit"], *known["range"])
    table.show()
    print(", ".join(f"{name} {cubic:.3f} m3 / {kg:.0f} kg" for name, (cubic, kg) in weight.items()))

    rows, cuts = outline(made), limb_cuts(made)
    off = np.array([got - want for _, want, got in rows])
    text = ", ".join(
        f"{name} {np.nanmean(a):+.0f} (worst {a[np.nanargmax(np.abs(a))]:+.0f} at x {rows[np.nanargmax(np.abs(a))][0]})"
        for name, a in zip(("bottom", "top", "half width"), off.T)
    )
    print(f"\nbody against its {len(rows)} stations in the evidence, in mm on average: {text}")
    share = np.array([got[3] / want[3] - 1 for _, want, got in rows if want[3] > 0.002])
    print(
        f"area of the stations without limbs: {100 * np.nanmean(share):+.1f}% on average, {100 * np.nanmin(share):+.0f} to {100 * np.nanmax(share):+.0f}%"
    )
    for limb in ("hind", "fore"):
        off = np.array([got - want for name, _, want, got in cuts if name == limb])
        text = ", ".join(
            f"{name} {a:+.0f} ({b:+.0f})"
            for name, a, b in zip(("rear", "front", "inner", "outer"), off.mean(0), _widest(off))
        )
        print(f"{limb} limb against its level cuts, in mm on average (worst): {text}")
    if stations:
        for x, want, got in rows:
            print(f"x {x:6d}  " + "  ".join(f"{g:7.4g} / {w:<7.4g}" for g, w in zip(got, want)))
        for limb, z, want, got in cuts:
            print(f"{limb} z {z:5d}  " + "  ".join(f"{g:6.0f} / {w:<6.0f}" for g, w in zip(got, want)))

    have = blades(made, numbers)
    print(
        "\nplates, measured / evidence: free height, free length in mm, degrees outward, distance of the top from its place"
    )
    apart = []
    for number, height, long, lean, *top in EVIDENCE["plates"]["rows"]:
        free, wide, leans, top_at = have[number]
        apart.append((free - height, wide - long, leans - lean, np.linalg.norm(top_at - top)))
        print(
            f"  {number:2d}  {free:4.0f} / {height:<4d} {wide:4.0f} / {long:<4d} {leans:3.0f} / {lean:<3d} {apart[-1][3]:4.0f}"
        )
    print(
        "  worst: height {:+.0f}, length {:+.0f} mm, lean {:+.0f} degrees, top {:.0f} mm".format(
            *_widest(np.array(apart))
        )
    )
    tips = [made["horn"][0][numbers["horn"] == i] for i in range(2, 6)]
    for name, _, *tip in EVIDENCE["spikes"]["rows"]:
        print(
            f"tip of the {name} spike: {min(np.linalg.norm(p - tip, axis=1).min() for p in tips):.0f} mm from its place"
        )

    print()
    print(", ".join(f"{len(f):,} triangles of {name}" for name, (_, f) in made.items()), end="")
    print(f": {sum(len(f) for _, f in made.values()):,} in all")
    measure.closed(*_whole_skin(made), table.row)
    table.row("places where a plate, spike, beak, hoof or tooth passes through itself", crossed(made), 0, "", 0, 0)
    table.show()
    (some, more, most), places = bent(made)
    print(f"edges of the hide in sight that are bent by more than 45 degrees: {some}, 60: {more}, 90: {most}")
    if len(places):
        _, which = np.unique(np.round(places / 120), axis=0, return_inverse=True)
        spots = sorted(
            ((which == i).sum(), places[which == i].mean(0).round().astype(int).tolist())
            for i in range(which.max() + 1)
        )
        print("  most of them near " + ", ".join(f"{at} ({n})" for n, at in spots[::-1][:6]))

    free = sorted(seen(made, numbers).items(), key=lambda row: row[1])
    low = "" if free[0][1] > 1 / 3 else "  TOO LITTLE"
    print(f"share of the horn in sight, the least first: {', '.join(f'{n} {100 * s:.0f}%' for n, s in free[:14])}{low}")
    gaps = ", ".join(f"{gap:.1f} mm at {angle}" for angle, gap in beak(made, numbers))
    print(f"the two halves of the beak lie apart while the mouth opens: {gaps} degrees")
    long, high, lids = eye()
    print(
        f"eye: opening {long:.0f} x {high:.0f} mm; the lids stand {lids[0]:.1f} to {lids[2]:.1f} mm above the ball, {lids[1]:.1f} in the middle"
    )

    depth = sorted(under_skin().items(), key=lambda row: row[1][0])
    out = sum(low < 0 for _, (low, _) in depth)
    print(f"\n{len(depth) - out} of {len(depth)} bones lie wholly under skin or horn. The shallowest, in mm:")
    print(", ".join(f"{name} {low:.1f} at ({x:.0f}, {y:.0f}, {z:.0f})" for name, (low, (x, y, z)) in depth[:24]))


def load(path):
    """The meshes of form.npz and what belongs to which plate or horn."""
    with np.load(path) as data:
        return clay.load(path), {name[:-7]: data[name] for name in data.files if name.endswith("_number")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mesh")
    parser.add_argument("--stations", action="store_true")
    args = parser.parse_args()
    report(*load(args.mesh), args.stations)

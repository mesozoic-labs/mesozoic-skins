"""Assemble the parts and mesh them.

form() is the living body under its feathers. build() makes everything that the finished animal shows: the bare skin of
the face, the hands and the feet on a plain body that the coat hides, the coat, the flight feathers, the claws and the eyes.
"""

import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import arms  # noqa: E402
import body  # noqa: E402
import claws  # noqa: E402
import coat  # noqa: E402
import head  # noqa: E402
import legs  # noqa: E402
import plumage  # noqa: E402
import wings  # noqa: E402
from adult import HAND, HEAD, TOES, number  # noqa: E402
from sculptkit import feathers, parts, surface  # noqa: E402
from sculptkit.field import Field  # noqa: E402

LOW, HIGH = (-852, -130, -2), (720, 130, 780)
#: Boxes around the skin that shows: corners, voxel size, and the edge length asked for. The left limbs are mirrored.
SKIN = {
    "head": ((496, -62, 592), (694, 62, 740), 2.0, 2.05),
    "foot": ((-32, 0, -2), (176, 116, 172), 2.3, 2.55),
    "hand": ((66, 40, 168), (292, 132, 336), 2.0, 2.3),
}


def trunk(spacing=3.0):
    """Trunk, neck, tail and thighs as one grid of distances, with its corner and spacing.

    Fat and skin even out the places where these parts grow out of each other, so the grid is blurred there. Blurring
    twice and taking the second loss back keeps the girth: only narrow ridges and steps go away.
    """
    whole = Field(grain=1.6)
    for part in (body.trunk, body.neck, body.tail, legs.thigh):
        part(whole)
    low, high = np.array([-840.0, 0.0, 236.0]), np.array([560.0, 114.0, 752.0])
    axes = [np.arange(a, b + spacing, spacing) for a, b in zip(low, high)]
    q = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
    half = whole(q.reshape(-1, 3)).reshape(q.shape[:3])
    grid = np.concatenate([half[:, :0:-1], half], 1)
    x, z = axes[0][:, None, None], axes[2]
    most = surface.step(x, -330, -240) * surface.step(z, 285, 335) * (1 - surface.step(z, 540, 600))
    once = gaussian_filter(grid, 11 / spacing)
    soft = 2 * once - gaussian_filter(once, 11 / spacing)
    return most * soft + (1 - most) * grid, np.array([low[0], -axes[1][-1], low[2]]), spacing


def form():
    """The skin as one field: the body under the feathers, the face, the arms and the feet."""
    f = Field(grain=1.0)
    f.volume(*trunk(), blend=20)
    body.tail(f, behind=-400, blend=1)  # The grid is too coarse for the thin end of the tail.
    legs.add(f)
    arms.add(f)
    head.add(f)
    f.floor(0.6, blend=5)
    return f


def _only(v, f, keep):
    """The triangles whose corners are all kept, without the vertices that nothing uses any more."""
    f = f[keep[f].all(1)]
    used = np.unique(f)
    index = np.full(len(v), -1)
    index[used] = np.arange(len(used))
    return v[used], index[f]


def _fine(name, points, size):
    """Edge lengths for skin(): finer around the eyes, the nostrils and the mouth, and in the folds between fingers and toes."""
    if name != "head":
        near = np.linalg.norm(points - (FOLD if name == "foot" else WEB), axis=1)
        return np.interp(near, [14, 22] if name == "foot" else [7, 13], [0.6 * size, size])
    p = HEAD.local(np.column_stack([points[:, 0], np.abs(points[:, 1]), points[:, 2]]))
    eye = np.linalg.norm(p - head.EYE - 15 * head.LOOK, axis=1)
    nose = np.linalg.norm(p - (188, 11, 25), axis=1)
    lips = (p[:, 0] > 46) & (np.abs(p[:, 2] - head.side(np.clip(p[:, 0], 60, 206), 7)) < 3.4)
    tip = (p[:, 0] > 198) & (p[:, 2] < 8)
    return np.select([eye < 17, lips | tip, (eye < 22) | (nose < 12)], [0.45 * size, 0.55 * size, 0.7 * size], size)


#: Where the raised second toe folds back against the foot, where the skin between the second and third finger ends, and
#: around which places the grids of skin() are finer.
FOLD = 0.5 * (TOES[2][0] + TOES[2][2]) + (-3.0, 0.0, -1.0)
WEB = HAND([104.0, -5.0, 6.0])
_eye = HEAD(head.EYE) + 15 * (head.LOOK @ HEAD.axes)
CLOSE = {
    "head": (15.0, (_eye[0],), (_eye[1], -_eye[1]), (_eye[2],)),
    "foot": (8.0, (FOLD[0],), (FOLD[1],), (FOLD[2] - 8, FOLD[2] + 7)),
    "hand": (6.0, (WEB[0],), (WEB[1],), (WEB[2],)),
}


def _drawn(low, high, places, reach, finer):
    """The lines of a grid along one axis, drawn together around places: a map from even steps, and how many millimetres it takes."""
    s = np.arange(low, high + 0.2, 0.2)
    near = np.max([1 - surface.step(np.abs(s - p), reach, reach + 8) for p in places], axis=0)
    even = np.concatenate([[0], np.cumsum(0.2 / (1 - (1 - finer) * near[:-1]))])
    return (lambda u: np.interp(u, even, s)), even[-1]


def _closely(field, low, high, voxel, target, reach, *places):
    """A piece of skin from a grid that is twice as fine around some places, such as lids that are thinner than its usual cells."""
    maps = [_drawn(a, b, p, reach, 0.5) for a, b, p in zip(low, high, places)]

    def place(q):
        return np.column_stack([m(q[:, i]) for i, (m, _) in enumerate(maps)])

    v, f = surface.largest(*surface.extract(lambda q: field(place(q)), (0, 0, 0), [end for _, end in maps], voxel))
    return surface.refine(field, surface.relax(field, place(v), f), f, target)


def skin(field, hull, sleeve):
    """The skin that shows: pieces that end under the coat. Returns vertices, triangles and the piece of each vertex.

    hull and sleeve are the surfaces that the feathers of the body and of the arm grow from. What lies deeper in them than
    their plain closed bodies can never be seen and is left out.
    """
    out = []
    for name, (low, high, voxel, size) in SKIN.items():
        target = lambda p, name=name, size=size: _fine(name, p, size)  # noqa: E731
        v, f = _closely(field, low, high, voxel, target, *CLOSE[name])
        coat_, sink = (sleeve, SINK["sleeve"]) if name == "hand" else (hull, SINK["hull"])
        keep = coat_(v) > -sink - 0.5
        if name == "hand":
            along = (v - HAND.origin) @ HAND.along
            keep = (along > 6) & (keep | (along > 90))
        v, f = surface.largest(*_only(v, f, keep))
        sides = (1,) if name == "head" else (1, -1)
        for side in sides:
            out.append(
                (
                    v * (1, side, 1),
                    f if side == 1 else f[:, ::-1],
                    name if name == "head" else f"{'l' if side == 1 else 'r'}_{name}",
                )
            )
    return out


#: How far below the surfaces that the feathers grow from their plain closed bodies lie.
SINK = {"hull": 3.6, "sleeve": 1.8}


def under(field, sink, low, high, voxel):
    """A plain closed body that lies a little below the surface the feathers grow from."""
    v, f = surface.largest(*surface.extract(lambda p: field(p) + sink, low, high, voxel))
    return v, f


def eyes(rings=24, around=48):
    look = head.lids()[0]
    out = []
    for side in (1, -1):
        turn = np.array([1, side, 1])
        out.append(parts.eyeball(HEAD(head.EYE) * turn, head.EYE_RADIUS, look * turn, rings=rings, around=around))
    return out


def stacked(pieces):
    """Meshes with UVs, joined."""
    v, f, uv, start = [], [], [], 0
    for pv, pf, puv in pieces:
        v.append(pv), f.append(pf + start), uv.append(puv)
        start += len(pv)
    return np.vstack(v), np.vstack(f), np.vstack(uv)


def build(seed=7, say=print):
    """Every mesh of the resting animal, in millimetres, as one flat dictionary of arrays."""
    rng = np.random.default_rng(seed)
    flesh = form()
    out = {}
    v, f = surface.largest(*surface.extract(flesh, LOW, HIGH, 4.0))
    out |= {
        "flesh_v": v,
        "flesh_f": f,
        "flesh_liters": np.einsum("ij,ij->", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])) / 6e6,
    }
    hull, sleeve = plumage.body(), plumage.arm()
    hv, hf = surface.largest(*surface.extract(hull, LOW, HIGH, 4.0))
    out |= {"hull_v": hv, "hull_f": hf}
    say(f"flesh {len(f):,} triangles, plumage surface {len(hf):,}")

    fan = wings.Fan(hull, sleeve)
    quills, coverts, cover = wings.wing(fan, rng)
    rectrices, tail_coverts = wings.tail(hull, rng)
    kinds = coat.body_coat(hull, hv, hf, lambda k: wings.pressed(k, fan, quills), cover, rng)
    tract = [("body", k) for k in kinds]
    left = coat.arm_coat(sleeve, cover, rng)
    tract += [("arm", k) for k in left + [coat.flipped(k) for k in left]]
    tract += [("covert", k) for k in wings.sheets(coverts)] + [("tail", k) for k in wings.sheets(tail_coverts)]
    kinds = [k for _, k in tract]
    pv, pf, owner = feathers.merged([(k.points, k.faces) for k in kinds])
    out["feather_tract"] = np.concatenate([np.full(len(k.root), name) for name, k in tract])
    out["feather_loose"] = np.concatenate(
        [
            plumage.growth(k.root)[0][:, 4] if name == "body" else np.full(len(k.root), number("barbs", "wing"))
            for name, k in tract
        ]
    )
    single = coat.fringes(kinds, out["feather_loose"], rng)
    values = {name: np.concatenate([getattr(k, name).ravel() for k in kinds]) for name in ("across", "along")}
    out |= {
        "plumage_v": np.vstack([pv, single.v]),
        "plumage_f": np.vstack([pf, single.f + len(pv)]),
        "plumage_owner": np.concatenate([owner, single.owner]),
        "plumage_across": np.concatenate([values["across"], single.across]),
        "plumage_along": np.concatenate([values["along"], single.along]),
    }
    for name in ("length", "width", "root"):
        out[f"feather_{name}"] = np.concatenate([getattr(k, name) for k in kinds])
    qv, qf, quv, owner = wings.both(quills + rectrices)
    out |= {"quills_v": qv, "quills_f": qf, "quills_uv": quv, "quills_owner": owner}
    say(
        f"{len(out['feather_length']):,} feathers, {len(pf):,} triangles, and {len(single.f):,} single barbs; "
        f"{len(quills + rectrices) * 2} flight feathers, {len(qf):,} triangles"
    )

    pieces = skin(flesh, hull, sleeve)
    bare = [("under", *under(hull, SINK["hull"], LOW, HIGH, 14.0))]
    a = under(sleeve, SINK["sleeve"], (90, 20, 150), (320, 130, 440), 9.0)
    bare += [("under", *a), ("under", a[0] * (1, -1, 1), a[1][:, ::-1])]
    pieces = [(v, f, name) for name, v, f in bare] + pieces
    for name in claws.NAMES:
        v, f = claws.cuticle(name)
        pieces += [(v, f, "l_cuticle"), (v * (1, -1, 1), f[:, ::-1], "r_cuticle")]
    v, f = claws.ring(*head.lid(), flat=1.0)
    pieces += [(v, f, "l_lid"), (v * (1, -1, 1), f[:, ::-1], "r_lid")]
    start, vs, fs, names = 0, [], [], []
    for v, f, name in pieces:
        vs.append(v), fs.append(f + start), names.append(np.full(len(v), name))
        start += len(v)
    out |= {"hide_v": np.vstack(vs), "hide_f": np.vstack(fs), "hide_part": np.concatenate(names).astype("U9")}
    out["claws_v"], out["claws_f"], out["claws_uv"] = stacked([c[1:] for c in claws.extras()])
    out["eyes_v"], out["eyes_f"], out["eyes_uv"] = stacked(eyes())
    say(f"hide {len(out['hide_f']):,}, claws {len(out['claws_f']):,}, eyes {len(out['eyes_f']):,}")
    total = sum(len(out[f"{k}_f"]) for k in ("hide", "plumage", "quills", "claws", "eyes"))
    say(f"{total:,} triangles in all")
    return out

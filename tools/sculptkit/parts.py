"""Parts that are modeled apart from the skin: eyes, claws, horns, and anything turned on a lathe."""

import numpy as np
from scipy.spatial import cKDTree

from . import atlas
from .pattern import noise
from .surface import normals, pieces, step


def mirrored(v, f, *more):
    """A left part and its mirror image on the right, as one mesh. Values that belong to vertices are doubled too."""
    return np.vstack([v, v * (1, -1, 1)]), np.vstack([f, f[:, ::-1] + len(v)]), *(np.concatenate([m, m]) for m in more)


def joined(*meshes):
    """Several (vertices, triangles) as one mesh."""
    start = np.cumsum([0] + [len(m[0]) for m in meshes])
    return np.vstack([m[0] for m in meshes]), np.vstack([m[1] + s for m, s in zip(meshes, start)])


def lathe(profile, center=(0, 0, 0), axis=(0, 0, 1), around=32, close=(True, True)):
    """Turn a profile, rows of (distance from the axis, height along it), into a solid.

    The profile runs from one end to the other with the outside on its right, for example from the top of a cup's wall down
    its outer side. Returns vertices, triangles and, for each vertex, its row in the profile and its angle.
    """
    profile, axis = np.asarray(profile, float), np.asarray(axis, float) / np.linalg.norm(axis)
    side = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
    side /= np.linalg.norm(side)
    up = np.cross(axis, side)
    turn = np.linspace(0, 2 * np.pi, around, endpoint=False)
    out = np.cos(turn)[:, None] * side + np.sin(turn)[:, None] * up
    v = np.asarray(center, float) + profile[:, None, :1] * out + profile[:, None, 1:] * axis
    n = len(profile)
    i, j = (g.ravel() for g in np.meshgrid(np.arange(n - 1), np.arange(around), indexing="ij"))
    a, b, c, d = (
        i * around + j,
        i * around + (j + 1) % around,
        (i + 1) * around + (j + 1) % around,
        (i + 1) * around + j,
    )
    f = [np.column_stack([a, d, c]), np.column_stack([a, c, b])]
    v, row, angle = v.reshape(-1, 3), np.repeat(np.arange(n), around), np.tile(turn, n)
    for end, wanted in zip((0, n - 1), close):
        if wanted and profile[end, 0] > 1e-9:
            j, tip = np.arange(around), len(v)
            v = np.vstack([v, np.asarray(center, float) + profile[end, 1] * axis])
            row, angle = np.append(row, end), np.append(angle, 0.0)
            ring = end * around + j, end * around + (j + 1) % around
            f.append(
                np.column_stack([ring[0], ring[1], np.full(around, tip)])
                if end == 0
                else np.column_stack([ring[1], ring[0], np.full(around, tip)])
            )
    return v, np.vstack(f), row, angle


def eyeball(center, radius, axis, cornea=52, bulge=0.055, rings=48, around=96):
    """One eye that looks along axis, bulging at the cornea, and UVs with the image spread around the line of sight.

    In the image the distance from the middle is the angle from the line of sight, 180 degrees at its edge, and up is up.
    The one point at the very back cannot lie all round that edge, so the last triangles behind the eye show a wrong color.
    """
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    side = np.cross([0, 0, 1], axis)
    side /= np.linalg.norm(side)
    up = np.cross(axis, side)
    away = np.pi * np.linspace(0, 1, rings + 1)[1:-1] ** 1.35
    turn = np.linspace(0, 2 * np.pi, around, endpoint=False)
    a, t = (g.ravel() for g in np.meshgrid(away, turn, indexing="ij"))
    a, t = np.concatenate([[0], a, [np.pi]]), np.concatenate([[0], t, [0]])
    direction = np.cos(a)[:, None] * axis + np.sin(a)[:, None] * (np.cos(t)[:, None] * side + np.sin(t)[:, None] * up)
    swell = 1 + bulge * (1 - step(np.rad2deg(a), 0.35 * cornea, 1.25 * cornea))
    v = np.asarray(center, float) + radius * swell[:, None] * direction
    uv = 0.5 + 0.5 * (a / np.pi)[:, None] * np.column_stack([np.cos(t), np.sin(t)])
    i, j = (g.ravel() for g in np.meshgrid(np.arange(rings - 2), np.arange(around), indexing="ij"))

    def ring(i, j):
        return 1 + i * around + j % around

    first = np.arange(around)
    f = np.vstack(
        [
            np.column_stack([np.zeros(around, int), ring(0, first), ring(0, first + 1)]),
            np.column_stack([ring(i, j), ring(i + 1, j), ring(i + 1, j + 1)]),
            np.column_stack([ring(i, j), ring(i + 1, j + 1), ring(i, j + 1)]),
            np.column_stack([ring(rings - 2, first), np.full(around, len(v) - 1), ring(rings - 2, first + 1)]),
        ]
    )
    return v, f, uv


def eye_image(
    inner,
    outer,
    white=(0.085, 0.06, 0.045),
    pupil=17.0,
    iris=46.0,
    slit=1.0,
    size=1024,
    seed=5,
    fibers=0.65,
    shadow=0.35,
):
    """An iris with radial fibers, from the color inner at the pupil to outer at its dark rim, inside the color white.

    pupil and iris are angles from the line of sight in degrees. slit is the pupil's height as a share of its width: 1 is
    round, 0.3 a level bar. shadow is how much the brow darkens the top of the iris.
    """
    y, x = np.mgrid[0:size, 0:size]
    x, y = (x + 0.5) / size * 2 - 1, 1 - (y + 0.5) / size * 2
    away, turn = np.rad2deg(np.pi * np.hypot(x, y)), np.arctan2(y, x)
    p = np.column_stack([np.cos(turn).ravel(), np.sin(turn).ravel(), np.zeros(size * size)])

    def n(scale, depth, s):
        return noise(p * scale + np.array([0, 0, 1]) * (away.ravel() / depth)[:, None], 1, 3, s).reshape(size, size)

    streaks, patches = n(26, 14, seed) + 0.5 * n(60, 9, seed + 1), n(3, 14, seed + 2)
    # The pupil's edge in each direction, for a bar with rounded ends.
    edge = (
        pupil * (np.abs(np.cos(turn)) ** 3 + np.abs(np.sin(turn) / slit) ** 3) ** (-1 / 3)
        if slit < 1
        else np.full_like(away, pupil)
    )
    t = np.clip((away - edge) / (iris - edge), 0, 1)
    color = (
        np.asarray(inner, float)
        + (np.asarray(outer, float) - np.asarray(inner, float)) * step(t, 0.15, 0.95)[..., None]
    )
    color = color * (1 + fibers * streaks + 0.35 * patches)[..., None]
    color = color * (1 - 0.80 * step(t, 0.72, 1.0))[..., None]
    color = color * (0.45 + 0.55 * step(t, 0.0, 0.14))[..., None]
    color = color * (1 - shadow * step(y * 180 / iris, 0.2, 1.1))[..., None]
    dark = 1 - step(away + 0.6 * streaks, edge - 1, edge + 1)
    color = color * (1 - dark)[..., None] + 0.012 * dark[..., None]
    beyond = step(away, iris - 2, iris + 3)[..., None]
    return atlas.as_bytes(color * (1 - beyond) + np.asarray(white, float) * beyond)


def rooted(v, f, bases):
    """How far along its length each vertex of a claw, horn or tooth lies, from 0 at its base to 1 at its tip.

    bases holds one point per part, at the middle of its root. Also returns two charts per part that open flat.
    """
    total, which = pieces(f, len(v))
    bases, normal = np.asarray(bases, float), normals(v, f)
    along, label = np.zeros(len(v)), np.zeros(len(f), int)
    for piece in range(total):
        own = which == piece
        p = v[own]
        root = bases[np.linalg.norm(bases - p.mean(0), axis=1).argmin()]
        tip = p[np.linalg.norm(p - root, axis=1).argmax()]
        axis = (tip - root) / np.linalg.norm(tip - root)
        along[own] = np.clip((p - root) @ axis / ((tip - root) @ axis), -0.3, 1)
        flat = np.linalg.svd(p - p.mean(0), full_matrices=False)[2][2]
        faces = own[f[:, 0]]
        label[faces] = 2 * piece + (normal[f[faces]].mean(1) @ flat > 0)
    return along, atlas.straighten(f, label, len(v))


def rigid_weights(v, f, hide, hide_weights):
    """Each separate piece moves with the one bone that moves the skin it grows from."""
    total, which = pieces(f, len(v))
    distance, near = cKDTree(hide).query(v)
    out = np.zeros((len(v), hide_weights.shape[1]))
    for piece in range(total):
        own = np.flatnonzero(which == piece)
        root = near[own[np.argsort(distance[own])[: max(len(own) // 5, 1)]]]
        out[own, hide_weights[root].sum(0).argmax()] = 1
    return out

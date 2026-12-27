"""Weigh a finished animal: fill its closed meshes with cells, and give each bone the mass of the flesh round it."""

from dataclasses import replace

import numpy as np


def _left_of(a, b, p):
    return (b[:, 0] - a[:, 0]) * (p[:, 1] - a[:, 1]) > (b[:, 1] - a[:, 1]) * (p[:, 0] - a[:, 0])


def fill(meshes, cell):
    """The middles in mm of all cells, cell mm wide, that lie inside any of these closed meshes with vertices in mm.

    A mesh may cross itself: what any part of it encloses is inside. If it does not and only the volume is wanted,
    measure.volume() is quicker.
    """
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
    return np.stack([axis[index] for axis, index in zip(axes, np.nonzero(inside))], 1)


def loaded(bones, owner, places, mass):
    """The same bones with the mass of the flesh round them, its middle and how widely it is spread.

    The flesh is given in cells: owner is the number of the bone in bones that each goes with, places are their middles
    in meters and mass is in kg. Every bone needs a few of them, also the thin end of a tail. If one has none, take
    smaller cells.
    """
    out, x = {}, np.ascontiguousarray(places.T)
    for i, (name, bone) in enumerate(bones.items()):
        own = owner == i
        if not own.any():
            raise ValueError(f"No flesh for {name}. Take smaller cells")
        middle = np.average(x[:, own], axis=1, weights=mass[own])
        # A box in which the mass is spread as widely as here.
        size = np.sqrt(12 * np.average((x[:, own] - middle[:, None]) ** 2, axis=1, weights=mass[own]))
        out[name] = replace(bone, mass=mass[own].sum(), middle=tuple(middle - bone.at), size=tuple(size))
    return out

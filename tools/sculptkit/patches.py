"""Which kind of skin covers each place of an animal: soft patches laid over each other, and numbers mixed from them.

The animal says where each region of its skin lies: a number from 0 to 1 for every point. It draws them from the lines
of its body and never from the mesh, so they move along when the form changes. A table holds the numbers of each region,
for example how large its scales are. Where two regions meet, both the patches and the numbers run into each other.
"""

from types import SimpleNamespace

import numpy as np

from .surface import step


def window(x, low, rise, fall, high):
    """0 outside low and high, 1 between rise and fall."""
    return step(x, low, rise) * (1 - step(x, fall, high))


def near(points, place, inside, outside):
    """1 closer than inside to a place, 0 farther away than outside."""
    return 1 - step(np.linalg.norm(points - np.asarray(place, float), axis=1), inside, outside)


def shares(made, names):
    """How much of each region every point has: one column for each of the names, each row adding up to 1.

    made holds the patch of each region, {name: numbers from 0 to 1}, in the order in which they are laid over each
    other. The first has to cover everything.
    """
    if set(made) != set(names):
        raise ValueError(f"Regions without a patch or without numbers: {set(made) ^ set(names)}")
    first = next(iter(made))
    if not np.min(made[first]) >= 1:
        raise ValueError(f"The first region has to cover everything, but {first} does not")
    out = np.zeros((len(next(iter(made.values()))), len(names)), np.float32)
    for name, patch in made.items():
        out *= (1 - patch)[:, None]
        out[:, names.index(name)] += patch
    return out


def mixed(share, table, lengths, others):
    """The numbers of the table at every point, as a namespace with one array for each name.

    share comes from shares() and may have been smoothed since. table has one row of numbers for each of its columns, in
    the same order. lengths names those in mm, which mix by their ratio: half way between 5 and 20 lies 10. A row
    without one of them takes its size. others holds the rest and what counts where a row has none: {name: number}.
    """
    out = SimpleNamespace()
    for name in lengths:
        rows = [max(row.get(name, row["size"]), 0.05) for row in table]
        setattr(out, name, np.exp(share @ np.log(rows)))
    for name, usual in others.items():
        setattr(out, name, share @ np.array([row.get(name, usual) for row in table]))
    return out

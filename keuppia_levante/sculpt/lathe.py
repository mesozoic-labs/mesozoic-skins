"""Small round bodies with rows of different fineness. The lip of a sucker is seen, the pit in it and the stalk below it
hardly are, so they do not need as many corners."""

from functools import cache

import numpy as np


@cache
def turns(count, shift=0.0):
    """The directions of the corners of a row, in radians. shift moves them by a share of the way to the next one."""
    return 2 * np.pi * (np.arange(count) + shift) / count


@cache
def _strip(one, two):
    """The triangles between a row and the next one farther out, each given as its number of corners and its shift.
    Corners of the first row come first, then those of the second. Seen from above they run against the clock."""
    (n, first), (m, second) = one, two
    if n == 1:
        return np.array([(0, 1 + j, 1 + (j + 1) % m) for j in range(m)])
    a, b = (np.arange(n + 1) + first) / n, (np.arange(-1, m + 2) + second) / m
    start = int(np.abs(b - a[0]).argmin()) - 1
    i, j, out = 0, start, []
    while i < n or j < start + m:
        ahead, beside = (first + i + 1) / n - (second + j) / m, (second + j + 1) / m - (first + i) / n
        if j == start + m or (i < n and ahead < beside - 1e-9):
            out.append((i % n, n + j % m, (i + 1) % n))
            i += 1
        else:
            out.append((i % n, n + j % m, n + (j + 1) % m))
            j += 1
    return np.array(out)


def triangles(rows):
    """The triangles of a body from its rows, listed from the middle of its top outward and down. rows holds the number
    of corners and the shift of each. A first row of one corner is a tip."""
    starts = np.cumsum([0, *(count for count, _ in rows)])
    out = []
    for i, (one, two) in enumerate(zip(rows[:-1], rows[1:])):
        f = _strip(one, two)
        out.append(np.where(f < one[0], f + starts[i], f - one[0] + starts[i + 1]))
    return np.vstack(out)

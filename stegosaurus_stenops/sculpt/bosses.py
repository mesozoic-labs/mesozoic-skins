"""The larger scales of the hide: single domes strewn over back, hips and shoulders, and the flat scales over the bony
grains of throat and neck, which have a module of their own. How all scales are laid is in layout.py of the kit.
"""

import numpy as np
from scipy.spatial import cKDTree
from scipy.special import ndtri

import ossicles
import regions
from adult import SPEC
from sculptkit import layout
from sculptkit.layout import Placed
from sculptkit.surface import step

#: The kind of the domes. Ordinary scales and those over grains are the other two.
DOME = 2
#: The middle of a dome keeps so many of its widths away from a fold.
CLEAR = 0.55


def _domes(ground, skin, share):
    """Single domed scales, at random but apart from each other. There are none between the grains."""
    c = SPEC["skin"]["domes"]
    grains = regions.of(share, *(name for name, row in SPEC["skin"]["grains"].items() if isinstance(row, dict)))
    place, _, near, chance = ground.sow(np.where(grains < 0.05, skin.dense, 0) * 1e-6, c["seed"])
    width = skin.large[near] * np.clip(1 + c["varies"] * ndtri(np.clip(chance[:, 1], 0.03, 0.97)), 0.68, 1.35)
    kept, place, normal, near = ossicles.apart(ground, place, width, skin.apart[near])
    chance = chance[kept]
    longer = np.interp(chance[:, 2], (0, 1), c["longer"])
    return Placed(place, normal, near, width[kept], np.full(len(place), DOME), chance, longer)


def lay(ground, skin, share, lines, say=print):
    """The layout of all scales: an ossicles.Layout, or the kit's Mosaic if there are no grains. Those beside a dome grow
    a little toward it."""
    folds = [line for line in lines if len(line)]
    valley = cKDTree(np.vstack(folds)) if folds else None
    domes, grains = _domes(ground, skin, share), ossicles.laid(ground, share, valley)
    free = np.ones(len(domes.place), bool)
    if grains:
        free &= grains(domes.place, domes.normal)[1] < -0.8 * domes.width
    if folds:
        free &= valley.query(domes.place, workers=2)[0] > CLEAR * domes.width
    domes = Placed(*(rows[free] for rows in domes))
    say(f"{len(domes.place)} domes, {len(grains.place) if grains else 0} flat scales over bony grains")
    if len(domes.place):  # Those next to a dome are about a third as wide as it.
        layout.graded(ground, skin, domes.place, domes.width, 0.36)
    if grains:  # Each sits in a ring of small scales.
        away, which = grains.tree.query(ground.v, workers=2)
        ring = 1 - step(away / grains.width[which], 0.9, 1.6)
        skin.size = skin.size * (1 - (1 - SPEC["skin"]["grains"]["ring"]) * ring)
    skin.dense = 0 * skin.dense  # All larger scales are laid already, so it does not matter how broad they usually are.
    mosaic = layout.lay(ground, skin, lines, domes, broad=15.0, rng=np.random.default_rng(5), seed=11, say=say)
    return ossicles.between(ground, skin, mosaic, grains, valley, seed=17, say=say) if grains else mosaic


def turned(mosaic, seed=9):
    """Let the long axis of each larger scale lie anyhow in the skin. Those of the ordinary ones keep their way."""
    big = np.flatnonzero(mosaic.kind != layout.ORDINARY)
    way = np.random.default_rng(seed).normal(size=(len(big), 3))
    way -= (way * mosaic.normal[big]).sum(1, keepdims=True) * mosaic.normal[big]
    mosaic.way[big] = way / np.linalg.norm(way, axis=1, keepdims=True)
    return mosaic

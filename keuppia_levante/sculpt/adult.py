"""The adult's numbers, read from adult.json. Lengths are millimeters there and here, or meters where a note says so."""

import json
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

from sculptkit.surface import step

SPEC = json.loads((Path(__file__).resolve().parent / "adult.json").read_text(encoding="utf-8"))


def value(section, name=None):
    """A number or table as it stands in the file."""
    entry = SPEC[section] if name is None else SPEC[section][name]
    entry = entry["value"] if isinstance(entry, dict) and "value" in entry else entry
    return np.array(entry, float) if isinstance(entry, list) else entry


def wider(x):
    """How many times wider and higher than in its table the mantle is made at x, so that size.mantle_width alone sets
    its living width. Head, opening and funnel stay as they are."""
    most = value("size", "mantle_width") / (2 * value("body", "stations")[:, 1].max())
    return 1 + (most - 1) * (1 - step(x, -60, -37))


def stations():
    """The sections of the body as they are made: x, half width, half height."""
    x, wide, tall = value("body", "stations").T
    return np.column_stack([x, wide * wider(x), tall * wider(x)])


def curve(table):
    """A smooth function through rows of (where, value, value ...), flat beyond both ends and never overshooting."""
    table = np.asarray(table, float)
    through = PchipInterpolator(table[:, 0], table[:, 1:])

    def at(x):
        out = through(np.clip(x, table[0, 0], table[-1, 0]))
        return out[..., 0] if table.shape[1] == 2 else out

    return at

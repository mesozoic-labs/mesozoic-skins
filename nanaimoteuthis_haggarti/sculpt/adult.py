"""The adult's numbers, read from adult.json. Lengths there are metres, here they come back as millimetres."""

import json
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

SPEC = json.loads((Path(__file__).resolve().parent / "adult.json").read_text(encoding="utf-8"))


def value(section, name=None):
    """A number or table as it stands in the file, for shares, counts and degrees."""
    entry = SPEC[section] if name is None else SPEC[section][name]
    entry = entry["value"] if isinstance(entry, dict) and "value" in entry else entry
    return np.array(entry, float) if isinstance(entry, list) else entry


def mm(section, name=None):
    """A length, or a table of lengths, in millimetres."""
    return value(section, name) * 1000.0


def curve(table):
    """A smooth function through rows of (where, value, value ...), flat beyond both ends and never overshooting."""
    table = np.asarray(table, float)
    through = PchipInterpolator(table[:, 0], table[:, 1:])

    def at(x):
        out = through(np.clip(x, table[0, 0], table[-1, 0]))
        return out[..., 0] if table.shape[1] == 2 else out

    return at

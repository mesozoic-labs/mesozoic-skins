"""Colors as people see them: L*a*b*, where equal steps look equally large. L* runs from 0, black, to 100, white, a*
from green to red and b* from blue to yellow. sRGB is the usual red, green and blue of images, here from 0 to 1.
"""

import numpy as np

_TO_XYZ = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]], np.float32)
_WHITE = np.array([0.9505, 1.0, 1.089], np.float32)
_FROM_XYZ = np.linalg.inv(_TO_XYZ).astype(np.float32)


def linear(color):
    """How much red, green and blue light sRGB colors from 0 to 1 stand for."""
    c = np.asarray(color)
    return np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)


def encoded(light):
    """The way back: sRGB colors for so much red, green and blue light."""
    return np.where(light <= 0.0031308, 12.92 * light, 1.055 * np.maximum(light, 1e-6) ** (1 / 2.4) - 0.055)


def lab(color):
    """L*a*b* of sRGB colors from 0 to 1."""
    t = linear(np.asarray(color, np.float32)) @ _TO_XYZ.T / _WHITE
    g = np.where(t > 0.008856, np.cbrt(t), 7.787 * t + 16 / 116)
    return np.stack([116 * g[..., 1] - 16, 500 * (g[..., 0] - g[..., 1]), 200 * (g[..., 1] - g[..., 2])], -1)


def srgb(color):
    """The way back."""
    c = np.asarray(color, np.float32)
    y = (c[..., 0] + 16) / 116
    g = np.stack([y + c[..., 1] / 500, y, y - c[..., 2] / 200], -1)
    t = np.where(g > 6 / 29, g**3, 3 * (6 / 29) ** 2 * (g - 4 / 29))
    light = np.maximum(t * _WHITE @ _FROM_XYZ.T, 0)
    return np.clip(encoded(light), 0, 1)


def ramp(at, stops):
    """Colors at places of any shape between stops, rows of (place, color). `pattern.shade` does this for a row of
    places and also takes colors such as "#7a5c3e"."""
    place = np.array([s[0] for s in stops], float)
    return np.stack([np.interp(at, place, [s[1][i] for s in stops]) for i in range(3)], -1)

"""The colors of the animal: the table of adult.json, laid over the hide scale by scale, and the two eyes.

Dark above and pale below, broken dark bars on neck and trunk, a ringed tail, dark legs and a dark band through the eye.
Every scale has one color. So the edges of bars and bands run along scales and look torn, as on living lizards.
"""

import numpy as np
from PIL import Image
from scipy.special import ndtri

import regions
from adult import SPEC, joint
from rows import BAND, BROW
from sculptkit import atlas, parts, surface
from sculptkit.layout import LARGE
from sculptkit.pattern import color, mix, noise, shade
from sculptkit.surface import step

C = SPEC["colors"]
TONE = {name: color(text) for name, text in C["tones"].items()}


def torn(inside, points, chance, wide, seed):
    """How dark each scale is, from 0 to 1. inside is how many mm each lies inside the border, less than 0 outside of it.
    Over about wide mm dark and light scales lie mixed there, many of them half dark, and the border itself wanders."""
    stray = 0.55 * noise(points, 24, 2, seed) + 0.3 * noise(points, 8, 2, seed + 400) + 0.8 * (chance - 0.5)
    return step(inside + wide * stray, -0.42 * wide, 0.42 * wide).astype(np.float32)


def worn(points, seed):
    """How much of its color a bar has kept at each place. None is equally dark from end to end."""
    return np.clip(0.80 + 1.0 * noise(points, 140, 2, seed) + 0.35 * noise(points, 45, 2, seed + 400), 0.42, 1.0)


def held(color, most):
    """Keep colors from getting too bright. Cut off one by one, red would stop first and leave them green."""
    return np.maximum(color * np.minimum(1, most / np.maximum(color.max(1, keepdims=True), 1e-3)), 0.01)


def _ground(q, points):
    """Back, flanks and belly."""
    c = C["heights"]
    neck = step(q.neck, -0.02, 0.1) * (1 - step(q.neck, 0.9, 1.15))
    wander = c["wander"] * (1.3 * noise(points, 150, 2, 51) + 0.7 * noise(points, 55, 2, 52))
    at = q.height - c["neck"] * neck + wander
    color = shade(at, [(height, TONE[name]) for height, name in c["rows"]])
    side = neck * step(at, 0.38, 0.52) * (1 - step(at, 0.72, 0.84))
    return mix(mix(color, TONE["neck_side"], side), TONE["throat"], neck * (1 - step(at, 0.14, 0.3)))


def _bars(q, color, points, chance):
    """The broken bars of neck and trunk. They follow the ribs: their lower ends lie farther back."""
    x, low, high = regions.stations()
    skull, shoulder = joint("skull")[0], joint("shoulder")[0]
    bend = 15 * noise(points, 170, 2, 53) + 7 * noise(points, 60, 2, 54)
    for side, name in ((1, "left"), (-1, "right")):
        for k, (part, at, lean, ends, top, middle, end, fork, *gap) in enumerate(C["bars"][name]):
            start = skull - at * (skull - regions.FIRST_BACK) if part == "n" else (1 - at) * shoulder
            tall = np.interp(start, x, high) - np.interp(start, x, low)
            lean, h = np.deg2rad(lean), q.height
            off = q.x - start + np.tan(lean) * (np.interp(start, x, high) - q.z)
            use = np.flatnonzero((q.side == side) & (np.abs(off) < 260) & (h > ends - 0.1))
            off, h = (off[use] + bend[use]) * np.cos(lean), h[use]
            half = np.interp(h, (ends, max(0.6, ends + 0.05), 0.9), (end, middle, top)) / 2
            apart = 0.55 * np.clip(fork - h, 0, 0.2) * tall
            half = half * (1 + 0.5 * noise(points[use], 110, 2, 155 + k))
            inside = np.where(apart > 0, half * (1 - 1.1 * np.clip(fork - h, 0, 0.3)), half) - np.abs(
                np.abs(off) - apart
            )
            inside = np.minimum(inside, (h - ends) * tall + 8)
            if gap[1] > 0:
                inside = np.minimum(inside, np.abs(h - sum(gap) / 2) * tall - (gap[1] - gap[0]) * tall / 2)
            dark = torn(inside, points[use], chance[use, 3], 28, 55 + k) * worn(points[use], 255 + k)
            dark *= 0.55 + 0.45 * step(h - ends, 0.02, 0.30)
            tone = mix(np.tile(TONE["bar"], (len(use), 1)), TONE["bar_middle"], step(inside, 9, 30))
            tone = mix(tone, TONE["bar_low"], 0.8 * (1 - step(h - ends, 0.02, 0.16)))
            color[use] = mix(color[use], tone, C["bars"]["strength"] * dark)
    # Here and there a spot as long as a hand lies between two bars.
    a = np.deg2rad(14)
    frame = np.array([[np.cos(a), 0, -np.sin(a)], [0, 1, 0], [np.sin(a), 0, np.cos(a)]])
    spots = noise(points @ frame.T, 30, 2, 91, (1, 1, 2.6))
    free = step(q.height, 0.36, 0.46) * (1 - step(q.height, 0.80, 0.88)) * (q.head[:, 0] < -90) * (q.tail < 0.05)
    return mix(color, TONE["bar_low"], 0.7 * free * torn(46 * (spots - 0.47), points, chance[:, 3], 5, 92))


def _tail(q, color, points, chance):
    """Dark rings on a pale tail. Those in front are open below."""
    c, a, h = C["tail_rings"], q.tail, q.height
    # The dark strip of the back runs on over the first half of the tail and gets narrower there.
    strip = step(h + 0.05 * noise(points, 120, 2, 69), 0.62 + 0.2 * step(a, 0.1, 0.5), 0.97) * (1 - step(a, 0.45, 0.75))
    pale = mix(np.tile(TONE["tail_pale"], (len(a), 1)), TONE["back"], 0.85 * strip)
    pale = mix(pale, TONE["belly"], 0.6 * (1 - step(h, 0.1, 0.3)) * (1 - step(a, 0.3, 0.6)))
    pale = pale * (1 - 0.22 * step(a, c["darker_from"], c["dark_from"]))[:, None]
    color = mix(color, pale, step(a, 0.02, 0.30))
    long = -regions.stations()[0][0]
    bend = 14 * noise(points, 130, 2, 57) * (1 - 0.7 * step(a, 0.4, 0.8)) + 5 * noise(points, 40, 2, 58)
    for k, (at, wide) in enumerate(c["rows"]):
        # They are broadest on top, and no two are equally wide or equally dark. Open ones run out below.
        lasts = step(h - c["ends_h"], 0, 0.35) if at < c["open_to"] else np.ones(len(h))
        broad = (0.72 + 0.36 * step(h, 0.25, 0.9)) * (1 + 0.55 * noise(points, 100, 2, 355 + k)) * (0.3 + 0.7 * lasts)
        inside = wide / 2 * broad - np.abs(q.x + at * long + bend) - 40 * (lasts <= 0)
        dark = torn(inside, points, chance[:, 3], min(26, 0.4 * wide), 59) * worn(points, 455 + k) * (a > 0.02)
        dark *= 0.5 + 0.5 * lasts
        tone = mix(np.tile(TONE["tail_ring"], (len(a), 1)), TONE["bar_middle"], step(inside, 12, 42))
        color = mix(color, tone, C["bars"]["strength"] * dark)
    # Toward the tip it gets dark by degrees.
    color = mix(color, TONE["tail_tip"], 0.45 * step(a, 0.84, c["dark_from"]))
    return mix(color, TONE["tail_tip"], 0.95 * torn((a - c["dark_from"]) * long, points, chance[:, 3], 40, 60))


def _limbs(q, color, share, points, chance):
    """Legs and arms: pale inside, dark toward feet and hands."""
    c, (leg, arm) = C["limbs"], regions.limbs(q)
    inside = step(-q.n[:, 1], 0.1, 0.6)
    thigh, shank, upper, fore = (
        regions.along(q, *pair)
        for pair in (("hip", "knee"), ("knee", "ankle"), ("shoulder", "elbow"), ("elbow", "wrist"))
    )
    blotch = 0.10 * noise(points, 70, 2, 61) + 0.05 * noise(points, 25, 2, 62)
    down = np.where(shank > 0, 1 + shank, np.minimum(thigh, 1)) + blotch
    tone = shade(
        down, [(0.55, TONE["leg_upper"]), (1.25, TONE["leg_lower"]), (1.8, TONE["leg_lower"]), (2.05, TONE["foot"])]
    )
    # Short bars on the rear of the thigh, which get narrower and paler toward the front.
    behind = (q.p - joint("hip")) @ (-0.9, 0, 0.3) + 40
    for k, (at, long, wide) in enumerate(c["thigh_bars"]):
        reach = np.clip(0.5 + behind / long, 0, 1)
        half = wide / 2 * (0.3 + 0.9 * reach) * (1 + 0.6 * noise(points, 70, 2, 655 + k))
        bar = half - np.abs((thigh - at) * 727 + 16 * noise(points, 90, 2, 63))
        bar = np.minimum(bar, long / 2 - np.abs(behind) + 14)
        dark = torn(bar, points, chance[:, 3], 20, 64) * worn(points, 755 + k) * step(reach, 0.05, 0.7)
        tone = mix(tone, TONE["bar_middle"], 0.8 * dark * step(q.n[:, 1], -0.1, 0.4))
    tone = mix(tone, TONE["leg_inner"], inside * (1 - step(down, 0.9, 1.4)))
    color = mix(color, tone, leg)
    tone = shade(upper + blotch, [(0.7, TONE["arm_upper"]), (1.1, TONE["arm_lower"])])
    tone = mix(tone, TONE["hand"], step(fore + blotch, 0.9, 1.1))
    # The forearm is bent back under the upper arm, so what belongs to which is told by which bone is nearer.
    bones = np.array([[joint(name) for name in pair] for pair in (("shoulder", "elbow"), ("elbow", "wrist"))])
    away = surface.from_segments(q.p, *bones.swapaxes(0, 1))[0]
    over = step(away[:, 1] - away[:, 0], -10, 25)
    bar = c["arm_bar"][1] / 2 * (0.45 + 0.75 * arm * over) * (1 + 0.5 * noise(points, 60, 2, 855))
    bar = bar - np.abs((upper - c["arm_bar"][0]) * 273 + 9 * noise(points, 70, 2, 65))
    dark = torn(bar, points, chance[:, 3], 16, 66) * worn(points, 856)
    tone = mix(tone, TONE["bar_middle"], 0.75 * dark * over)
    ring = c["pale_ring"][1] / 2 - np.abs(fore - c["pale_ring"][0]) * 248 + 4 * noise(points, 30, 2, 67)
    tone = mix(tone, TONE["flank_low"], 0.5 * torn(ring, points, chance[:, 3], 14, 68) * worn(points, 69))
    tone = mix(tone, TONE["leg_inner"], 0.8 * inside * (1 - step(upper, 0.6, 1.0)) * over)
    tone = mix(tone, TONE["palm"], regions.of(share, "palm and under side of the fingers"))
    color = mix(color, tone, arm)
    return mix(color, TONE["sole"], 0.8 * regions.of(share, "soles"))


def _head(q, color, share, points, chance, kind):
    """The head: a dark roof, a dark band through the eye, and below it pale cheeks."""
    c, part = C["head"], lambda *names: regions.of(share, *names)
    near = np.flatnonzero(q.head[:, 0] > regions.HEAD_FROM)
    hx, hy, hz = q.head[near].T
    p, one, down = points[near], chance[near], step(-q.facing[near, 2], 0.2, 0.75)
    blotch = 0.6 * noise(p, 42, 3, 71) + 0.5 * noise(p, 15, 2, 72)
    front = step(hx + 30 * blotch, 190, 300)
    tone = mix(np.tile(TONE["cheek"], (len(near), 1)), TONE["snout_side"], front)
    jaw = (1 - step(q.lip[near], -8, 4)) * step(hx, 200, 262) + (1 - step(hx, 200, 262)) * (
        1 - step(hz - np.interp(hx, *np.array(SPEC["skin"]["face"]["jaw"], float)[::-1].T), -10, 10)
    )
    tone = mix(tone, TONE["snout_side"], 0.55 * jaw)
    under = jaw * step(-q.lip[near], 14, 60) * step(hx, 215, 320)
    tone = mix(tone, TONE["throat"], np.clip(down + 0.35 * under, 0, 1))
    tone = mix(tone, TONE["throat"], 0.8 * step(hx, 560, 610) * jaw * step(-q.lip[near], 10, 26))
    # The thin skin before the eye is the one clearer color of the face. It fades out all round, and under the crest.
    patch = 1 - step(
        regions.into(q.head[near][:, [0, 2]], SPEC["skin"]["face"]["before_the_eye"]) + 16 * blotch, -38, 10
    )
    tone = mix(tone, TONE["patch_before_eye"], patch * (0.84 - 0.34 * step(hz, 215, 262)))
    # Dark flecks, a few scales wide, on snout and cheeks.
    flecks = torn(13 * (noise(p, 12, 2, 73) - 0.44), p, one[:, 3], 3, 74) * (1 - down) * (1 - patch)
    tone = mix(tone, TONE["bar_low"], 0.36 * flecks)
    roof = np.array(c["mask"], float)[::-1]
    above = hz - np.interp(hx, *roof.T) + 16 * blotch
    top = torn(above, p, one[:, 3], 22, 75)
    tone = mix(tone, TONE["head_top"], np.maximum(0.9 * top, 0.35 * step(above, -34, 4)))
    flat = q.head[near][:, [0, 2]]
    line = np.array(c["band_goes_on"], float)
    away, at = regions.from_line(flat, line[:, :2]), np.interp(-hx, -line[:, 0], line[:, 2])
    band = np.maximum(-regions.into(flat, c["band"]), np.where(hx < line[0, 0] + 4, at - away, -99))
    band = band + 6 * blotch - 10 * step(-hx, 60, 130) * (0.5 + blotch)
    dark = torn(band, p, one[:, 3], 13, 76) * (hy > 15)
    tone = mix(tone, TONE["eye_stripe"], 0.93 * dark)
    tone = mix(tone, TONE["nasal_rim"], 0.9 * part("nasal rim")[near])
    tone = mix(tone, TONE["brow"], 0.9 * np.maximum(part("brow")[near], 0.6 * (kind[near] == BROW)))
    tone = mix(tone, TONE["crest_horn"] * 1.25, part("crest in front of the eye")[near])
    tone = mix(tone, TONE["eyelid"], 0.9 * part("eyelids")[near])
    tone = mix(tone, TONE["ear"] * 0.9, 0.5 * part("ear patch")[near])
    lips = part("upper lip", "lower lip")[near]
    tone = mix(tone, TONE["lip"], 0.85 * lips)
    wide = np.array(c["lip_bars"]["width"], float)
    for sign, side in ((1, "left"), (-1, "right")):
        for up, places in ((1, "upper"), (-1, "lower")):
            for k, place in enumerate(c["lip_bars"][side][places]):
                half = (wide[0] + np.ptp(wide) * (0.5 + 0.5 * np.sin(7.3 * k + up + sign))) / 2
                reach = 19 + 7 * np.sin(4.1 * k + sign)  # Some bars run on over the small scales beside the lip.
                own = np.flatnonzero((q.side[near] == sign) & (np.abs(hx - place) < 40) & (up * q.lip[near] > 0))
                high = up * q.lip[near[own]]
                # A bar is broad on the lip and runs out above it to a worn tip.
                wider = half * (1 - 0.55 * step(high, 8, reach + 6))
                inside = np.minimum(wider - np.abs(hx[own] - place + 4 * blotch[own]), reach - high)
                bar = torn(inside, p[own], one[own, 3], 5.0, 95)
                tone[own] = mix(tone[own], TONE["lip_bar"], 0.85 * bar * (1 - 0.5 * step(high, 8, 24)))
    fade = step(hx + 24 * blotch, -95, -25)
    color[near] = mix(color[near], tone, fade)
    # The band runs on over the first part of the neck.
    color[near] = mix(color[near], TONE["eye_stripe"], 0.85 * dark * (1 - fade) * (hx < 0))
    return color


def pattern(q, share, chance, kind):
    """The color of each scale, from where its middle lies and from its own random numbers."""
    points = q.there
    color = _ground(q, points)
    color = _bars(q, color, points, chance)
    color = _tail(q, color, points, chance)
    color = _limbs(q, color, share, points, chance)
    color = _head(q, color, share, points, chance, kind)
    # No two scales are alike, and larger parts of the skin are a little warmer, paler or darker than others.
    broad, small = noise(points, 260, 3, 81), noise(points, 38, 3, 82)
    single = C["uneven"] * ndtri(np.clip(chance[:, 4], 0.03, 0.97)) * np.where(kind == BAND, 0.5, 1) + 0.03 * (
        kind == LARGE
    )
    color = color * (1 + single + 0.09 * broad + 0.10 * small)[:, None]
    color = color * (1 + (0.05 * (chance[:, 5:6] - 0.5) + 0.05 * noise(points, 90, 2, 83)[:, None]) * (1.0, 0.1, -1.1))
    return held(color, 0.88).astype(np.float32)


def eye_image(size=1024, look="color"):
    """Both eyes: a pale gold iris with fine dark spokes, dark at its rim, and a round pupil.

    The image counts angles from the line of sight. To the left in it is the front of the head, on both sides. One small
    bright spot of mirrored sky is painted in the image for MuJoCo, whose renderer has no reflections. Blender adds its
    own.
    """
    c = SPEC["eye"]
    pupil, iris = (np.rad2deg(np.arcsin(wide / c["diameter"])) for wide in (c["pupil"], c["iris"]))
    image = parts.eye_image(
        TONE["iris"], TONE["iris_rim"], white=0.75 * TONE["eyelid"], pupil=pupil, iris=iris, size=size, seed=9,
        fibers=0.34, shadow=0.5,
    ).astype(np.float32) / 255  # fmt: skip
    y, x = np.mgrid[0:size, 0:size]
    x, y = (x + 0.5) / size * 2 - 1, 1 - (y + 0.5) / size * 2
    away = 180 * np.hypot(x, y).ravel()
    flat = image.reshape(-1, 3)
    # A darker, warmer ring round the pupil.
    ring = step(away, pupil - 0.5, pupil + 1) * (1 - step(away, pupil + 2, pupil + 8))
    flat = mix(flat, flat * TONE["iris_inner"] / TONE["iris"], 0.85 * ring)
    if look != "color":
        far = np.hypot((180 * -x - 6) / 1.2, 180 * y - 9).ravel()
        flat = mix(flat, np.array((0.93, 0.94, 0.93)), 0.9 * (1 - step(far, 1.6, 5.5)))
    return Image.fromarray(atlas.as_bytes(flat.reshape(size, size, 3)))

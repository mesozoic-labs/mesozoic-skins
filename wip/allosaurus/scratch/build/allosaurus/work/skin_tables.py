"""The sections skin and colors of adult.json, out of the tables of evidence.json (R) and my own choices."""
import tables as T

R = T.R
#: Wrinkles of each region by number: the word for their direction, mm apart, mm deep. The word stands for what the
#: evidence says in a sentence; the numbers are the middles of its ranges. Deep folds are in the form already.
WAYS = {
    1: ("upright", 14, 0.25), 4: ("across", 19, 0.3), 8: ("from the eye", 7, 0.45), 9: ("round the eye", 4, 0.6),
    10: ("down and back", 12, 0.42), 11: ("along", 11, 0.22), 12: ("across", 16, 0.3), 13: ("along", 16, 0.9),
    14: ("across", 17, 0.6), 15: ("round the ear", 5, 0.45), 16: ("across", 20, 0.9), 17: ("down and back", 12, 0.5),
    19: ("across", 23, 0.75), 20: ("steep", 13, 0.65), 21: ("across", 14, 0.75), 22: ("down and back", 7, 0.4),
    23: ("down and back", 6, 0.4), 24: ("down and back", 7.5, 0.75), 25: ("across", 18, 0.85), 26: ("steep", 7, 1.15),
    27: ("down and back", 8, 1.2), 28: ("steep", 13, 0.6), 29: ("across", 11, 0.65), 30: ("across", 11, 1.15),
    31: ("across", 11, 0.6), 32: ("across", 8, 0.9), 33: ("across", 10, 1.2), 34: ("down and back", 13, 0.5),
    35: ("along", 11, 0.6), 36: ("across", 16, 1.5), 37: ("along", 19, 0.45), 38: ("across", 14, 0.6),
    39: ("across", 20, 1.5), 42: ("across", 15, 0.75), 43: ("across", 8, 0.9), 44: ("across", 11, 0.75),
    46: ("across", 15, 0.75), 47: ("across", 12.5, 0.6), 48: ("across", 9.5, 0.45), 49: ("across", 14, 0.6),
    51: ("across", 8, 1.2),
}
#: Regions whose plates are laid one by one. Their own numbers count for the scales between the plates.
BETWEEN = {2: 2.6, 3: 2.4, 5: 3.0, 7: 2.6, 18: 3.0, 32: 4.0, 40: 4.0, 41: 3.0, 43: 4.0, 50: 4.0}


def regions():
    out = {}
    for r in R["skin_map"]:
        c, k = r["for_adult_json"], r["number"]
        if c.get("horn"):  # The crest itself is a mesh of its own. This is the smooth strip before the eye.
            one = {"size": 4.0, "range": [3, 6], "plate": 0.1, "dome": 0.12, "domes": 0.0, "groove": 0.3}
        else:
            one = {n: c[n] for n in ("size", "range", "plate", "dome", "domes", "groove", "long") if n in c}
            one |= {n: c[n] for n in ("large", "dense", "apart") if n in c}
        if k in BETWEEN:
            share = BETWEEN[k] / one["size"]
            one |= {"size": BETWEEN[k], "range": [round(0.7 * BETWEEN[k], 1), round(1.5 * BETWEEN[k], 1)], "domes": 0.5, "long": 1.2,
                    "groove": round(0.2 * BETWEEN[k], 2), "plate": round(0.055 * BETWEEN[k], 2), "dome": round(0.09 * BETWEEN[k], 2)}
        if k in WAYS:
            one["wrinkles"] = dict(zip(("way", "apart", "deep"), WAYS[k]))
        out[r["region"]] = one | {"basis": c["basis"]}
    return out




def _polygon(name):
    return [[round(a, 1), round(b, 1)] for a, b in next(p for p in R["face_map_left_side"]["polygons"] if p["id"] == name)["points"]]


#: The border between the horn of the crest and the strip of smooth skin before the eye: below this height no horn lies.
def face():
    strip = [p for p in _polygon("crest_horn") if p[1] < 293 and p[0] < 210]
    return {"before_the_eye": _polygon("patch_before_eye"), "brow": _polygon("brow"), "strip": strip,
            "jaw": [[262, 62], [240, 52], [205, 30], [160, 12], [110, 2], [70, 0], [0, -6], [-60, -24]]}


ROWS = {
    "above_the_lips": {"size": 5.4, "from": 11, "to": 21},
    "upper_lip": {"long": [[0, 11], [0.7, 11], [1, 6.5]], "wide": [[0, 8], [0.7, 8], [1, 5]], "gap": 1.0, "off": 5.0, "high": 0.5, "groove": 1.0, "uneven": 0.13},
    "lower_lip": {"long": [[0, 10], [0.7, 10], [1, 6]], "wide": [[0, 7.5], [0.7, 7.5], [1, 4.5]], "gap": 1.0, "off": 4.8, "high": 0.5, "groove": 1.0, "uneven": 0.13},
    "nasal_rim": {"long": [[0, 7], [0.12, 12], [0.78, 12], [1, 6]], "wide": [[0, 5], [0.12, 8], [0.78, 8], [1, 4]], "gap": 1.2, "off": [-3, 5.5], "high": 0.9, "groove": 1.2, "uneven": 0.34},
    "brow": {"covers": 0.45, "high": 0.6, "groove": 1.2},
    "neck": {"long": 4.5, "wide": [[0, 9], [0.1, 60], [0.22, 112], [0.8, 112], [0.92, 60], [1, 9]], "gap": 0.6, "where": [0.2, 0.9], "high": 0.5, "groove": 0.6, "uneven": 0.3},
    "tail": {"long": [[0, 13], [0.3, 17], [0.6, 17], [1, 7]], "wide": [[0, 62], [0.3, 92], [0.6, 74], [1, 14]], "gap": 1.2, "where": [0.12, 0.97], "high": 0.8, "groove": 1.2, "uneven": 0.16,
             "beside": {"long": [[0, 8], [0.3, 11], [0.6, 10], [1, 4.5]], "wide": [[0, 7], [0.3, 9], [0.6, 8.5], [1, 4]], "gap": 0.8, "uneven": 0.45}},
    "toes": {"long": 12, "wide": {"II": [[0, 34], [1, 25]], "III": [[0, 45], [1, 31]], "IV": [[0, 34], [1, 24]], "I": 18}, "gap": 1.3, "high": 1.1, "groove": 1.3, "uneven": 0.18},
    "fingers": {"long": 6, "wide": [[0, 22], [1, 14]], "gap": 1.0, "high": 0.5, "groove": 1.0, "uneven": 0.2},
    "foot_front": {"rows": [[-29, 7, 8], [-17, 12, 15], [0, 13, 17], [16.5, 12, 14], [27.5, 7, 7]], "gap": 1.2, "faces": [0.9, 0.1, 0.3], "over": 60, "where": [0.14, 0.93], "high": 1.0, "groove": 1.2, "uneven": 0.34},
    "foot_rear": {"rows": [[-15, 7, 7], [-5, 13, 12], [7, 11, 10]], "gap": 1.2, "faces": [-0.6, 0.8, 0], "over": 60, "where": [0.16, 0.9], "high": 1.0, "groove": 1.2, "uneven": 0.3},
}


def section():
    return {"regions": regions(), "face": face(), "rows": ROWS}

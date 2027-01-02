"""The section colors of adult.json, out of the table and the pattern of evidence.json (R)."""
import tables as T

R = T.R
P = R["colour_pattern"]


def section():
    tones = {r["name"]: r["hex"] for r in R["colours_table"]["table"]}
    # A little warmer than in the evidence, within its range: under a blue sky both looked green in the shade.
    tones |= {"throat": "#dabf97", "belly": "#d8c09d"}
    tones["tooth_stain"] = "#%02x%02x%02x" % tuple(round(255 * c) for c in (0.62, 0.49, 0.32))
    bars = {}
    for side in ("left", "right"):
        rows = []
        for b in P["bars"][side]:
            part, at = b["place"].split()
            ends = b["ends_h"] if isinstance(b["ends_h"], (int, float)) else 0.12  # Two run on down the thigh.
            rows.append([part, float(at), b["lean"], ends, *b["width"], b["fork"], *(b["gap"] or [0, 0])])
        bars[side] = rows
    band = next(p for p in R["face_map_left_side"]["polygons"] if p["id"] == "dark_band")["points"]
    half = len(band) // 2
    return {
        "tones": tones,
        "heights": {"rows": P["heights"], "neck": -0.05, "wander": 0.04},
        "bars": bars | {"strength": 0.92},
        "tail_rings": {"rows": [list(r) for r in zip(P["tail_rings"]["places_a"], P["tail_rings"]["width_mm"])], "open_to": 0.30, "ends_h": 0.25,
                       "darker_from": 0.65, "dark_from": 0.94},
        "head": {"band": [[round(a), round(b)] for a, b in band], "band_goes_on": [[0, 164, 20], [-30, 140, 20], [-45, 121, 21], [-85, 92, 18], [-130, 54, 9]], "mask": [[640, 196], [540, 232], [430, 268], [340, 284], [250, 292], [170, 296], [100, 284], [20, 246], [-40, 222]],
                 "lip_bars": {"left": {"upper": [596, 541, 488, 432, 381, 327, 286], "lower": [615, 566, 510, 461, 402, 352, 300]},
                              "right": {"upper": [606, 548, 499, 440, 396, 342, 292], "lower": [590, 535, 484, 424, 374, 318, 279]}, "width": [10, 14]}},
        "limbs": {"thigh_bars": [[0.12, 130, 32], [0.26, 150, 34], [0.40, 110, 28]], "arm_bar": [0.45, 30], "pale_ring": [0.86, 22]},
        "uneven": 0.06, "groove": 0.72, "dust_cover": 0.25, "mud_reaches": [120, 450],
    }


if __name__ == "__main__":
    import json
    print(json.dumps(section())[:6000])

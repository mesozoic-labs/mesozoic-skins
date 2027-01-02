"""The section "evidence" of adult.json: tables copied by machine out of evidence.json, in mm. check.py holds the finished mesh
against them, and no part of the form reads them."""
import numpy as np
import tables as T

R, H, mm = T.R, T.H, T.mm


def section_area(top, bottom, half, wide, ridge):
    """Area in square meters of a cut with the exponent 2.25 and, where it has one, the blunt ridge of the back."""
    z = np.linspace(bottom, top, 801)
    u = np.where(z > wide, (z - wide) / (top - wide), (wide - z) / (wide - bottom))
    y = half * np.clip(1 - np.abs(u) ** 2.25, 0, None) ** (1 / 2.25)
    if ridge:
        y = y * np.where((z > wide) & (u > 0.55), 1 - 0.28 * (np.clip(u - 0.55, 0, None) / 0.45) ** 1.5, 1)
    return 2 * np.trapezoid(y, z)


def stations():
    out = []
    for x, top, bottom, half, wide, _ in R["body_stations"]["rows"]:
        out.append([*mm([x, bottom, top, half, wide]), round(float(section_area(top, bottom, half, wide, -2.4 < x < 1.5)), 4)])
    for x, top, bottom, half, wide in R["neck"]["same_neck_cut_upright"]["rows"]:
        out.append([*mm([x, bottom, top, half, wide]), round(float(section_area(top, bottom, half, wide, False)), 4)])
    return sorted(out)


def limbs():
    out, pairs = {}, {"thigh": ("hip", "knee"), "shank": ("knee", "ankle"), "metatarsus": ("ankle", "toe_III_base"),
                      "upper_arm": ("shoulder", "elbow"), "forearm": ("elbow", "wrist")}
    for name, (a, b) in pairs.items():
        c = R["limb_slices"][name]
        out[name] = {"from": mm(c["from_joint"]), "to": mm(c["to_joint"]), "front": c["front_direction"],
                     "rows": [[r[0], *mm(r[4:8])] for r in c["rows"]]}
    return out


def head():
    """Half widths at equal heights, the line of the roof and that of the throat, in the frame of the head."""
    g, s = H["skin_grid"], H["section_summary"]
    col = s["columns"]
    return {"x": g["x"], "z": g["z"], "upper": g["upper"], "lower": g["lower"],
            "profile": [[r[0], r[col.index("top_midline_skin")], r[col.index("jaw_skin_lower_edge_z")]] for r in s["rows"]]}


def head_bones():
    """Places on the bones of the head and the thickness of the skin that the evidence lays over them."""
    out = []
    for x, c in H["sections_bone"].items():
        if "yz" in c:
            out += [[float(x), *map(float, p), t] for p, t in zip(c["yz"], c["skin_over_it"])]
    return out


def bones():
    """Outlines of hip, shoulder blade and coracoid. How far beside the midline each of their places lies is drawn between
    the places of the same bone in bony_points and in the reasons of the evidence."""
    known = {
        "ilium": [(298, 145, 1803), (262, 105, 1958), (110, 45, 2048), (-374, 95, 1949), (-362, 135, 1837), (0, 182, 1758), (74, 182, 1706), (-113, 182, 1736)],
        "pubis": [(245, 100, 1696), (76, 100, 1666), (100, 100, 1594), (176, 50, 1487), (212, 35, 1343), (256, 30, 1212), (434, 90, 1037), (399, 85, 1020), (65, 30, 1110)],
        "ischium": [(-57, 100, 1653), (-132, 100, 1702), (51, 100, 1599), (-151, 50, 1513), (-274, 30, 1353), (-358, 30, 1180), (-437, 30, 1236)],
        "shoulder_blade_and_coracoid": [(759, 250, 1741), (1034, 228, 1582), (1330, 130, 1610), (1404, 85, 1594), (1361, 120, 1380), (1310, 160, 1423)],
    }
    out = {}
    for name, c in R["placed_outlines_side"]["outlines"].items():
        rows, places = [], np.array(known[name], float)
        for x, z in c["points"]:
            away = np.hypot(places[:, 0] - 1000 * x, places[:, 2] - 1000 * z)
            share = 1 / np.maximum(away, 1) ** 2
            rows.append([round(1000 * x), round(float((share * places[:, 1]).sum() / share.sum())), round(1000 * z)])
        out[name] = rows
    return out


def section():
    J, W = R["joints"]["points"], R["masses"]
    shape = R["feet_on_the_ground"]
    claws = {f"finger {k}": mm(v["tip_with_horn_xyz_m"]) for k, v in R["hands"]["claws"].items() if k in ("I", "II", "III")}
    claws |= {f"toe {r[0]}": mm(r[4]) for r in shape["claws_with_horn"]["rows"]}
    kinds = {"upper": R["teeth"]["upper_left"], "lower": R["teeth"]["lower_left"]}
    return {
        "sizes": {
            "columns": ["wanted", "from", "to"],
            "length": [7806, 7730, 7880], "back_over_the_hips": [2093, 2080, 2106], "trunk_height": [1086, 1046, 1126],
            "chest_width": [624, 600, 660], "thighs_width": [682, 650, 715], "tail_tip_height": [1673, 1663, 1683],
            "snout": [657, 640, 675], "crest_top": [341, 336, 346], "crest_beside_the_midline": [100, 96, 104],
            "volume": [1.316, 1.25, 1.45], "weight": [1230, 1000, 1700], "center_ahead": [84, 20, 200],
            "center_beside": [0, -6, 6], "center_height": [1564, 1530, 1600],
        },
        "stations": {"columns": ["x", "bottom", "top", "half_width", "widest_at_z", "area_m2"], "rows": stations()},
        "neck": {"columns": ["x", "z", "slope_deg", "above", "below", "half_width"], "rows": [[*mm(r[1:3]), r[3], *mm(r[4:7])] for r in R["neck"]["rows"]]},
        "limbs": limbs(),
        "digits": {"toes": T.toes(), "fingers": T.fingers()},
        "head": head(),
        "head_bones": {"columns": ["x", "y", "z", "skin"], "rows": head_bones()},
        "eye": {"center": H["eye"]["eyeball_center_xyz"], "diameter": H["eye"]["eyeball_diameter"]["value"],
                "from_straight_ahead": H["eye"]["gaze"]["from_straight_ahead_degrees"], "upward": H["eye"]["gaze"]["upward_degrees"],
                "opening": [H["eye"]["lids"]["length"], H["eye"]["lids"]["height"]]},
        "nostril": H["nostril"]["center_xyz"], "ear": H["ear"]["center_xyz"],
        "lump_on_the_left_shin": {"at": 0.80, "long": R["scars"]["list"][0]["length_mm"], "high": R["scars"]["list"][0]["height_mm"][0]},
        "teeth": {"columns": ["x", "y", "z_bone_edge", "tip_x", "tip_y", "tip_z", "visible"], **{k: [[*r[1:4], *r[10], r[13]] for r in rows] for k, rows in kinds.items()}},
        "claw_tips": claws,
        "claws_halfway": {f"finger {k}": [R["hands"]["claws"][k][n] for n in ("depth_middle_with_horn", "width_middle")] for k in ("I", "II", "III")},
        "pads": {p["id"]: [[round(a), round(b)] for a, b in p["points"]] for p in shape["pads"]["polygons"]},
        "bony_points": {"rows": [[p["name"], *mm(p["position"])] for p in R["bony_points"]["points"]]},
        "ribs": {k: [mm(p) for p in line] for k, line in R["ribs"]["lines"].items()},
        "bones": bones(),
    }


if __name__ == "__main__":
    import json
    s = section()
    for k, v in s.items():
        print(k, len(json.dumps(v)), json.dumps(v)[:300])

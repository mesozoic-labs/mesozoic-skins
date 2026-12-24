import json, os, sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/mv")
import common as c
import d0_video, d1_jet, d1b_abs, d2_fins, d3_arms, d4_rest, d5_mass, outlines, sources, figs, d6_reco
OUT = "/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/movement.json"
ids = {s["id"] for s in c.SOURCES}; free = {"this file", "geometry", "fossils.json (companion part)"}; bad = []
import re
for m in c.MEASUREMENTS:
    if m["source"] in free: continue
    for part in re.split(r",| and |;", m["source"]):
        if part.strip().split(" ")[0] not in ids: bad.append((m["id"], part))
for s in c.STATEMENTS:
    hits = [i for i in ids if i in s["source"]]
    if not hits: bad.append(("statement", s["statement"][:60], s["source"]))
for f in c.FIGURES:
    if not os.path.exists(f["path"]): bad.append(("figure", f["path"]))
for n, o in c.OUTLINES.items():
    if o["source"] not in ids: bad.append(("outline", n, o["source"]))
print("problems:", bad)
about = {"animal": "Keuppia levante (Late Cretaceous, Cenomanian, Lebanon), adult of the size of the holotype: mantle 112 mm, arms 188 mm, 316 mm in all",
         "part": "movement: swimming, fins, arms, resting and crawling poses, masses",
         "axes": "x from the mantle toward the arms, y to the animal's left, z up (toward the back); origin at the mouth. Backward swimming, mantle first, goes toward -x",
         "vocabulary": "measured = given by an opened paper or data file, or measured by me on a scale-barred figure or a film; estimated = scaled, read off a plot, or computed from measured numbers; chosen = no evidence settles it",
         "date": "2026-12-24", "companions": ["fossils.json (shape, sizes, fins, web)", "surface.json (skin, colour, suckers, eye)"],
         "how_to_use": "a sculptor needs only 'recommendation'; the lists above it hold the evidence. Films are of living octopuses and squids: no fossil shows a movement"}
out = dict(about=about, measurements=c.MEASUREMENTS, outlines=c.OUTLINES, statements=c.STATEMENTS, sources=c.SOURCES, figures=c.FIGURES, not_found=c.NOT_FOUND, conflicts=c.CONFLICTS, recommendation=d6_reco.R)
def flat(o): return all(isinstance(x, (int, float, bool, str)) or x is None for x in o) and sum(len(str(x)) for x in o) < 400
def dump(o, d=0):
    """readable JSON: rows of numbers stay on one line"""
    p = " " * d
    if isinstance(o, dict): return "{}" if not o else "{\n" + ",\n".join(p + " " + json.dumps(str(k), ensure_ascii=False) + ": " + dump(v, d + 1) for k, v in o.items()) + "\n" + p + "}"
    if isinstance(o, (list, tuple)):
        if not o or flat(o): return json.dumps(list(o), ensure_ascii=False, allow_nan=False)
        if all(isinstance(x, (list, tuple)) and flat(x) and all(isinstance(y, (int, float)) for y in x) and len(x) <= 3 for x in o): return json.dumps([list(x) for x in o], allow_nan=False)
        return "[\n" + ",\n".join(p + " " + dump(x, d + 1) for x in o) + "\n" + p + "]"
    return json.dumps(o, ensure_ascii=False, allow_nan=False)
open(OUT, "w").write(dump(out) + "\n")
t = open(OUT).read(); b = json.loads(t); print({k: len(v) for k, v in b.items()}, round(len(t) / 1024), "KB"); print({s: sum(m["status"] == s for m in b["measurements"]) for s in c.STATUS})

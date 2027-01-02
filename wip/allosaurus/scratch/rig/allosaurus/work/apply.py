"""apply.py KIND FILE.json : puts tuned numbers of ROOTS into rigging.py, rounded."""
import json, re, sys
p = "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/dev/allosaurus_fragilis/sculpt/rigging.py"; s = open(p).read(); kind, new = sys.argv[1], json.load(open(sys.argv[2]))
a = s.index(f'    "{kind}": {{\n'); b = s.index("\n    },\n", a); rows = []
for k, x in new.items():
    n = 0 if k in ("ahead", "behind", "along") else 2
    f = lambda y: f"{y:.{n}f}" if n else f"{round(y)}"
    if k == "middle": x = "(" + ", ".join("(" + ", ".join(f"{y:.2f}" for y in r) + ")" for r in x) + ")"
    elif isinstance(x, list): x = "(" + ", ".join(f(y) for y in x) + ")"
    else: x = f(x)
    rows.append(f'        "{k}": {x},')
s = s[:a] + f'    "{kind}": {{\n' + "\n".join(rows) + s[b:]; open(p, "w").write(s); print(s[a:a + 900])

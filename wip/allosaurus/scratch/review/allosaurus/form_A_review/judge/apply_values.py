"""python apply_values.py values.json OLD_ADULT.json NEW_ADULT.json [finding ...]
Sets the entries of values.json in a copy of adult.json, all of them or those of the findings named. It names the entries whose present value is neither the old
nor the new one: those have been changed since the frozen form and have to be looked at by hand. "new": null takes an entry out."""
import json, sys
V, A, only = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), set(sys.argv[4:])
count, other = 0, []
for group in V["groups"]:
    if only and group["finding"] not in only: continue
    for path, c in group["entries"].items():
        *way, last = path.split("."); at = A
        for k in way: at = at.setdefault(k, {})
        now = at.get(last); count += 1
        if now != c["old"] and now != c["new"]: other.append(path)
        if c["new"] is None: at.pop(last, None)
        else: at[last] = c["new"]
json.dump(A, open(sys.argv[3], "w"), indent=1)
print(count, "entries set.", len(other), "had been changed since the frozen form:", *other, sep="\n  ")

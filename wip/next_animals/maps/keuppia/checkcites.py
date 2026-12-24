"""Every path:line of MAP.md must exist; print the cited lines for reading. usage: checkcites.py"""
import os, re, pathlib
S, R, W = (pathlib.Path(os.environ[k]) for k in "SRW")
text = (S / "MAP.md").read_text(); alias = {"K/": R / "examples/keuppia_levante", "T/": R / "environments/shared/tests", "$W/": W, "$R/": R}
names = {}
for root in (R / "examples/keuppia_levante", R / "examples/shared", R / "environments/shared/tests", R / "environments/shared", R / "docs"):
    for p in root.iterdir():
        if p.is_file(): names.setdefault(p.name, p)
seen = set(); bad = []
for m in re.finditer(r"`([^`\s]+?\.(?:py|md|xml|tsx|ts|mjs|json|toml|yml)):([0-9][0-9, \-]*)`", text):
    path, lines = m.group(1), m.group(2)
    p = next((alias[a] / path[len(a):] for a in alias if path.startswith(a)), None)
    if p is None:
        p = R / path if (R / path).is_file() else names.get(path) or names.get("test_" + path) or (W / path if (W / path).is_file() else None)
    if p is None or not p.is_file(): bad.append((path, "no such file")); continue
    content = p.read_text().splitlines()
    for part in lines.split(","):
        a, *b = [int(x) for x in part.strip().split("-") if x]; b = b[0] if b else a
        if b > len(content) or b < a: bad.append((path, part, len(content)))
        key = (str(p), a, b)
        if key not in seen:
            seen.add(key); print(f"{p.name}:{a}{'-' + str(b) if b != a else ''} | {content[a-1].strip()[:110]}" + (f"  ...  {content[b-1].strip()[:60]}" if b != a else ""))
print("BAD", bad)

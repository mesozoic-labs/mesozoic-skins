"""Print the first line that every file:line reference of MAP.md points to."""
import re
from pathlib import Path
R, W = Path("/home/user/mesozoic-labs/proportions"), Path("/home/user/website")
E = R / "examples/stegosaurus_stenops"
text = Path("/tmp/claude-0/s/175075497205/scratchpad/maps/stegosaurus/MAP.md").read_text()
places = [E, R / "environments/shared/tests", R, R / "docs", W, R / "tools"]
seen = {}
for name, first, last in re.findall(r"([\w./-]+\.(?:py|md|xml|json|mjs|tsx|ts|js|toml|yml)):(\d+)(?:-(\d+))?", text):
    name = name.replace("W/", "").replace("R/", "").replace("E/", "")
    seen.setdefault((name, int(first), int(last or first)), 0)
for name, first, last in sorted(seen):
    hit = next((b / name for b in places if (b / name).is_file()), None)
    if name == "README.md": hit = R / "README.md" if first > 100 else E / "README.md"
    if hit is None:
        print("NOT FOUND", name, first); continue
    lines = hit.read_text().splitlines()
    print(f"{name}:{first}-{last}" + ("  BEYOND END" if last > len(lines) else ""), "|", lines[first - 1].strip()[:95], "|", lines[last - 1].strip()[:60] if last != first else "")

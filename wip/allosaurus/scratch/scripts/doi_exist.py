"""Which DOIs in these files or git trees do not exist?   python -I doi_exist.py PATH..."""
import json, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

places = {}
for root in sys.argv[1:]:
    root = Path(root)
    files = [root] if root.is_file() else [root / f for f in subprocess.run(["git", "-C", str(root), "ls-files"], capture_output=True, text=True).stdout.split("\n") if f]
    for f in files:
        if f.suffix not in {".md", ".mdx", ".json", ".py", ".ts", ".tsx", ".csv", ".txt", ".yaml", ".yml", ".toml", ".html", ".xml"} or not f.is_file() or f.stat().st_size > 9e6:
            continue
        for n, line in enumerate(f.read_text(errors="ignore").split("\n"), 1):
            for m in re.finditer(r"10\.\d{4,9}/[^\s\"'|;,<>`\]\\]+", line):
                d = m.group(0).rstrip(".:*_")
                while d.endswith(")") and d.count("(") < d.count(")"):
                    d = d[:-1].rstrip(".")
                places.setdefault(d, []).append(f"{f}:{n}")


def exists(d):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request("https://doi.org/api/handles/" + urllib.parse.quote(d, safe="/()"), headers={"User-Agent": "reference-check/1.0"}), timeout=30) as r:
                return d, json.load(r).get("responseCode") == 1
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return d, False
        except Exception:
            pass
        time.sleep(2 + 3 * attempt)
    return d, None


with ThreadPoolExecutor(8) as pool:
    rows = list(pool.map(exists, places))
print(len(rows), "different DOIs,", sum(r[1] is True for r in rows), "exist")
for d, ok in rows:
    if not ok:
        print("MISSING" if ok is False else "no answer", d, "|", " ; ".join(places[d][:6]), f"(+{len(places[d]) - 6})" if len(places[d]) > 6 else "")

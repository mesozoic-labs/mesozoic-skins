"""Look every DOI of an evidence file up in the public register and print where author, year or title do not fit.

python -I check_doi.py evidence.json"""
import json, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

data = json.load(open(sys.argv[1]))
found = {}


def walk(d, key=None):
    if isinstance(d, dict):
        if isinstance(d.get("doi"), str):
            found[d.get("id") or key or d["doi"]] = d
        for k, v in d.items():
            walk(v, k)
    elif isinstance(d, list):
        for v in d:
            walk(v, key)


walk(data)


def look(item):
    key, d = item
    raw = d["doi"]
    m = re.search(r"10\.\d{4,9}/[^\s\"|;,]+", raw)
    text = " ".join(str(d.get(k, "")) for k in ("citation", "title", "authors", "year", "reference", "what"))
    if not m:
        return key, "no doi", raw[:70], text[:90]
    doi = m.group(0).rstrip(".)")
    request = urllib.request.Request("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe=""), headers={"User-Agent": "reference-check/1.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=30) as r:
                w = json.load(r)["message"]
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return key, "NOT IN CROSSREF", doi, text[:120]
            error = e
        except Exception as e:
            error = e
    else:
        return key, "failed", doi, str(error)[:60]
    title = (w.get("title") or [""])[0]
    names = [a.get("family", "") for a in w.get("author", [])]
    years = {str((w.get(k) or {}).get("date-parts", [[None]])[0][0]) for k in ("issued", "published-print", "published-online", "published")}
    low = text.lower()
    words = [x for x in re.findall(r"[a-z]{5,}", title.lower())]
    share = sum(x in low for x in words) / max(1, len(words))
    author = any(n and n.lower() in low for n in names[:3])
    year = any(y in text for y in years if y != "None")
    ok = author and year and (share > 0.5 or not d.get("citation"))
    return key, "ok" if ok else "LOOK", doi, f"{names[:3]} {sorted(years)} {title[:90]} || {text[:130]} || title {share:.2f}"


with ThreadPoolExecutor(8) as pool:
    rows = list(pool.map(look, found.items()))
print(len(rows), "entries,", sum(r[1] == "ok" for r in rows), "fit")
for r in rows:
    if r[1] != "ok":
        print("-", *r, sep=" | ")

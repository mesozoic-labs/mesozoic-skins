"""Print rows for a guide's list of references from the publishers' records: python3 row.py DOI [DOI ...]

Check what it prints: titles come as the publisher typed them (capitals, italics), and the year is that of the printed issue.
"""
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent / 'records'
STORE = json.loads((HERE / 'dois.json').read_text())
EXTRA = HERE / 'single'
EXTRA.mkdir(exist_ok=True)


def get(d):
    """The record from the local store, or else from the publisher, one file per record so that several can ask at once."""
    d = urllib.parse.unquote(d).strip().lower()
    if d in STORE and STORE[d].get('title'):
        return STORE[d]
    kept = EXTRA / (re.sub(r'[^a-z0-9.]+', '_', d) + '.json')
    if kept.exists():
        return json.loads(kept.read_text())
    r = ask(d)
    kept.write_text(json.dumps(r, ensure_ascii=False))
    return r


def ask(d):
    said = ''
    for base, accept in (('https://api.crossref.org/works/', 'application/json'), ('https://doi.org/', 'application/vnd.citationstyles.csl+json')):
        for wait in (0, 2, 5):
            time.sleep(wait)
            try:
                req = urllib.request.Request(base + urllib.parse.quote(d, safe='/()'), headers={'User-Agent': 'reference-check/1.0', 'Accept': accept})
                r = json.loads(urllib.request.urlopen(req, timeout=40).read().decode())
                return r.get('message', r)
            except Exception as e:
                said = str(e)
                if '429' not in said:
                    break
    raise SystemExit(f'{d}: {said}')


def text(v):
    v = ' '.join(v) if isinstance(v, list) else (v or '')
    v = re.sub(r'\s*<i>\s*(.*?)\s*</i>\s*', r' *\1* ', html.unescape(v))
    v = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', v)).strip()
    return re.sub(r'\s+([,.;:)])', r'\1', re.sub(r'\(\s+', '(', v))


def initials(given):
    return ''.join(w[0] for w in re.split(r'[\s.-]+', given or '') if w)


for d in sys.argv[1:]:
    r = get(d)
    people = [a for a in r.get('author', []) if a.get('family') or a.get('name')]
    fam = [a.get('family') or a.get('name') for a in people]
    year = ((r.get('published-print') or r.get('issued') or {}).get('date-parts') or [['?']])[0][0]
    cited = fam[0] if len(fam) == 1 else f'{fam[0]} and {fam[1]}' if len(fam) == 2 else f'{fam[0]} et al.' if fam else '?'
    who = ', '.join(f"{a.get('family') or a.get('name')} {initials(a.get('given'))}".strip() for a in people)
    vol, page = r.get('volume') or '', r.get('page') or r.get('article-number') or ''
    where = f"{text(r.get('container-title'))} {vol}{':' + page if page else ''}".strip()
    doi = r.get('DOI', d)
    link = urllib.parse.quote(doi, safe='/().:-_')
    print(f"| {cited} {year} | {who}. {year}. {text(r.get('title')).rstrip('.')}. {where}. [{doi}](https://doi.org/{link}) |")

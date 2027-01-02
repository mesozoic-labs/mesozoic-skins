"""Check every DOI in the guides, measurements and scripts against the publisher's own record."""
import concurrent.futures as cf
import html
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path('/home/user/mesozoic-skins')
STORE = Path(sys.path[0]) / 'records/dois.json'
DOI = re.compile(r'10\.\d{4,9}/[^\s"|\])<>]+(?:\([^\s)]*\)[^\s"|\])<>]*)?')


def clean(d):
    return urllib.parse.unquote(d).rstrip('.,;:').lower()


def plain(s):
    s = html.unescape(re.sub(r'<[^>]+>', '', s or '')).replace('*', '')
    s = unicodedata.normalize('NFKD', s)
    return re.sub(r'[^a-z0-9]+', ' ', ''.join(c for c in s if not unicodedata.combining(c)).lower()).strip()


found = {}
for path in sorted(ROOT.glob('*/sculpt/*')) + sorted(ROOT.glob('*/*.py')) + [ROOT / 'README.md', ROOT / 'tools/sculptkit/README.md']:
    if 'wip' in path.parts or path.suffix not in ('.md', '.py', '.json'):
        continue
    for n, line in enumerate(path.read_text().splitlines(), 1):
        for m in DOI.finditer(line):
            found.setdefault(clean(m.group(0)), []).append((str(path.relative_to(ROOT)), n, line.strip()))

store = json.loads(STORE.read_text()) if STORE.exists() else {}


def fetch(d):
    said = ''
    for base, accept in (('https://api.crossref.org/works/', 'application/json'), ('https://doi.org/', 'application/vnd.citationstyles.csl+json')):
        for wait in (0, 2, 5):
            time.sleep(wait)
            req = urllib.request.Request(base + urllib.parse.quote(d, safe='/()'),
                                         headers={'User-Agent': 'reference-check/1.0', 'Accept': accept})
            try:
                r = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
                r = r.get('message', r)
                if isinstance(r.get('title'), list):
                    r['title'] = ' '.join(r['title'])
                return d, r
            except Exception as e:
                said = str(e)
                if '429' not in said:
                    break
    return d, {'error': said}


todo = [d for d in found if d not in store or 'error' in store[d] or 'title' not in store[d]]
with cf.ThreadPoolExecutor(2) as ex:
    for d, r in ex.map(fetch, todo):
        store[d] = {k: r.get(k) for k in ('error', 'title', 'author', 'container-title', 'issued', 'volume', 'issue', 'page', 'type', 'article-number', 'published-print', 'published-online')}
        store[d] = {k: v for k, v in store[d].items() if v}
STORE.write_text(json.dumps(store, ensure_ascii=False, indent=1))

print(len(found), 'different DOIs')
for d, places in sorted(found.items()):
    r = store[d]
    if 'error' in r:
        print('NO RECORD', d, r['error'], places[0][:2])
        continue
    title = r.get('title') or ''
    title = title if isinstance(title, str) else ' '.join(title)
    years = {str(p[0][0]) for p in (r.get(k, {}).get('date-parts') for k in ('issued', 'published-print', 'published-online')) if p and p[0] and p[0][0]}
    for where, n, line in places:
        if not where.endswith('README.md'):
            continue
        text = plain(line)
        words = plain(title).split()
        share = sum(w in text.split() for w in words) / max(1, len(words))
        problems = []
        if share < 0.9:
            problems.append(f'title {share:.2f}: {title}')
        if years and not any(y in line for y in years):
            problems.append(f'year {years}')
        fam = [plain(a.get('family') or a.get('literal') or a.get('name') or '') for a in r.get('author', [])]
        lost = [f for f in fam if f and f not in text]
        if lost and 'et al.' not in line.split(d)[0][-900:]:
            problems.append(f'authors not found: {lost}')
        for key in ('volume', 'page'):
            v = r.get(key)
            if v and plain(str(v)) not in text and plain(str(v)).split()[0] not in text.split():
                problems.append(f'{key} {v}')
        if problems:
            print(f'{where}:{n} {d}\n      ' + '\n      '.join(problems))

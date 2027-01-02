"""Ask the publishers' register for the record behind a DOI or a title."""
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request


def get(url):
    for wait in (0, 2, 5):
        time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'reference-check/1.0', 'Accept': 'application/json'})
            return json.loads(urllib.request.urlopen(req, timeout=40).read().decode())['message']
        except Exception as e:
            said = e
    return {'error': str(said)}


def show(r):
    if 'error' in r:
        return 'ERROR ' + r['error']
    who = ', '.join(f"{a.get('family', a.get('name', ''))} {''.join(p[0] for p in re.split(r'[ .-]+', a.get('given', '')) if p)}" for a in r.get('author', []))
    title = re.sub(r'\s+', ' ', html.unescape(' '.join(r.get('title') or [])))
    year = (r.get('published-print') or r.get('issued') or {}).get('date-parts', [['?']])[0][0]
    online = (r.get('issued') or {}).get('date-parts', [['?']])[0][0]
    return f"{who}. {year} ({online}). {title}. {' '.join(r.get('container-title') or [])} {r.get('volume', '')}({r.get('issue', '')}):{r.get('page', r.get('article-number', ''))}. {r.get('DOI')}"


for q in sys.argv[1:]:
    if q.startswith('10.'):
        print('*', show(get('https://api.crossref.org/works/' + urllib.parse.quote(q, safe='/()'))))
    else:
        print('?', q)
        r = get('https://api.crossref.org/works?rows=3&query.bibliographic=' + urllib.parse.quote(q))
        for i in r.get('items', []):
            print('   ', show(i))

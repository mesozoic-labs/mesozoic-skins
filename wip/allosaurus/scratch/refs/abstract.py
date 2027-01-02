"""Print the abstract behind a DOI."""
import html
import json
import re
import sys
import urllib.parse
import urllib.request

for d in sys.argv[1:]:
    url = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=core&query=' + urllib.parse.quote(f'DOI:"{d}"')
    r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'reference-check/1.0'}), timeout=40))['resultList']['result']
    if not r:
        print('* none for', d)
        continue
    r = r[0]
    print('*', r.get('authorString', '')[:60], r.get('title'), '| open access:', r.get('isOpenAccess'), r.get('pmcid'))
    print('  ', re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', r.get('abstractText') or 'NO ABSTRACT'))))

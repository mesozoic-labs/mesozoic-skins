"""fulltext.py DOI OUT: open-access full text from Europe PMC as plain words."""
import json, re, sys, urllib.parse, urllib.request
doi, out = sys.argv[1:3]
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'reference-check/1.0'}), timeout=60).read().decode()
r = json.loads(get('https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&query=' + urllib.parse.quote(f'DOI:"{doi}"')))
for h in r['resultList']['result']:
    print(h.get('title'), h.get('pmcid'), h.get('isOpenAccess'))
    if h.get('pmcid'):
        x = get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{h['pmcid']}/fullTextXML")
        t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', re.sub(r'</(p|title|sec|td|tr)>', '\n', x)).replace('\n', ' @@ ')).replace('@@', '\n')
        open(out, 'w').write(t); print(len(t), 'characters')
        break

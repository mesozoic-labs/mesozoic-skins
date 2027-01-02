"""Look up the papers behind archive numbers."""
import json
import sys
import time
import urllib.parse
import urllib.request

ids = sys.argv[1:]
out = {}
for i in ids:
    url = ('https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=core&query='
           + urllib.parse.quote(f'PMCID:{i}'))
    req = urllib.request.Request(url, headers={'User-Agent': 'reference-check/1.0'})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=40))['resultList']['result'][0]
        j = r.get('journalInfo', {})
        out[i] = dict(authors=r.get('authorString'), title=r.get('title'), journal=j.get('journal', {}).get('title'),
                      year=j.get('yearOfPublication'), volume=j.get('volume'), issue=j.get('issue'), pages=r.get('pageInfo'),
                      doi=r.get('doi'), licence=r.get('license'))
    except Exception as e:
        out[i] = dict(error=str(e))
    print(i, json.dumps(out[i], ensure_ascii=False))
    time.sleep(0.2)
json.dump(out, open(sys.path[0] + '/records/pmc.json', 'w'), ensure_ascii=False, indent=1)

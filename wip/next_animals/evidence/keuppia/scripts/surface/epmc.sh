#!/bin/bash
# epmc.sh "<query>" [n] : search Europe PMC, print PMCID, year, title, journal, licence state
q=$(python3 -I -c "import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))" "$1")
curl -sS --max-time 40 "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=$q&format=json&pageSize=${2:-10}&resultType=lite" | python3 -I -c "
import json,sys
d=json.load(sys.stdin)
print('hits',d.get('hitCount'))
for r in d.get('resultList',{}).get('result',[]):
    print(r.get('pmcid','-'),r.get('pubYear'),'OA' if r.get('isOpenAccess')=='Y' else '  ',(r.get('title') or '')[:130],'|',(r.get('journalTitle') or '')[:40],'|',(r.get('authorString') or '')[:50],'|',r.get('doi'))"

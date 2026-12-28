import sys, json, urllib.parse, subprocess
q=sys.argv[1]; n=sys.argv[2] if len(sys.argv)>2 else '15'
u='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode({'query':q,'format':'json','pageSize':n,'resultType':'lite'})
r=subprocess.run(['curl','-sS','-m','40','-A','Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36',u],capture_output=True,text=True)
try: d=json.loads(r.stdout)
except Exception as e: print('ERR',r.stdout[:300],r.stderr[:300]); sys.exit()
print('hits',d.get('hitCount'))
for x in d['resultList']['result']:
    print(x.get('pubYear'),'|',x.get('authorString','')[:40],'|',x.get('title','')[:140],'|',x.get('journalTitle','')[:30],'|',x.get('doi'),'|',x.get('pmcid'),'| OA',x.get('isOpenAccess'))

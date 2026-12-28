# usage: mv_epmc.py "query" [n]
import sys,json,subprocess,urllib.parse,time
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
n=6
for q in sys.argv[1:]:
    if q.isdigit(): n=int(q); continue
    u="https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&pageSize=%d&query=%s"%(n,urllib.parse.quote(q))
    r=subprocess.run(["curl","-sS","-m","30","-A",UA,u],capture_output=True,text=True).stdout
    print("##",q)
    try:
        for d in json.loads(r)['resultList']['result']:
            print("  ",d.get('pmcid','-'),d.get('pubYear'),d.get('isOpenAccess'),d.get('authorString','')[:45],'|',d.get('title','')[:130],'|',d.get('journalTitle',''),'|',d.get('doi'))
    except Exception as e: print("  err",r[:200])
    time.sleep(0.6)

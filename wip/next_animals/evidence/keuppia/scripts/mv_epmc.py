import sys,json,subprocess,urllib.parse,time
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
def get(u):
    r=subprocess.run(["curl","-sS","-L","--max-time","50","-A",UA,u],capture_output=True); return r.stdout
def search(q,n=25,core=False):
    u="https://www.ebi.ac.uk/europepmc/webservices/rest/search?query="+urllib.parse.quote(q)+f"&format=json&pageSize={n}"+("&resultType=core" if core else "")
    d=json.loads(get(u)); print("==",q,"| hits",d.get("hitCount"))
    for r in d["resultList"]["result"]:
        print("-",r.get("pmcid"),r.get("isOpenAccess"),r.get("pubYear"),"|",r.get("authorString","")[:60],"|",r.get("title"),"|",r.get("doi"))
        if core: print("     ",(r.get("abstractText") or "")[:1500])
if __name__=="__main__":
    for q in sys.argv[2:]:
        search(q,int(sys.argv[1])); time.sleep(0.5)

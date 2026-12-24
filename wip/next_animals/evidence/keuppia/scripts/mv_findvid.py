import subprocess,json,re,sys,time,urllib.parse
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
def get(u): return subprocess.run(["curl","-sS","-L","--max-time","40","-A",UA,u],capture_output=True,text=True).stdout
qs=sys.argv[2:]; N=int(sys.argv[1]); seen={}
for q in qs:
    d=get("https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&pageSize=%d&query=%s"%(N,urllib.parse.quote(q)))
    try: r=json.loads(d)['resultList']['result']
    except Exception as e: print('bad',q,e); continue
    for x in r:
        if x.get('pmcid') and x['pmcid'] not in seen: seen[x['pmcid']]=(x.get('pubYear'),x.get('title','')[:120],x.get('doi'))
    time.sleep(1)
print(len(seen),'papers')
for p,(y,t,doi) in seen.items():
    s=get(f"https://pmc-oa-opendata.s3.amazonaws.com/?list-type=2&prefix={p}.")
    v=[(k.split('/')[-1],int(z)//1000) for k,z in re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>',s) if re.search(r'\.(mp4|mov|avi|mpe?g|wmv|m4v|webm|flv)$',k,re.I)]
    if v: print(p,y,doi,'|',t,'|',v[:12])
    time.sleep(0.15)

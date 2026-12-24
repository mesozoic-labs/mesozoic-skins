import sys,json,subprocess,urllib.parse,os,time
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
def get(u):
    r=subprocess.run(["curl","-sS","-L","--max-time","40","-A",UA,u],capture_output=True)
    return r.stdout
def show(w,abst=True):
    print("##",w.get("title"),"|",w.get("publication_year"),"|",w.get("doi"),"| cited",w.get("cited_by_count"),"|",w.get("id"))
    oa=w.get("open_access",{})
    print("   oa:",oa.get("oa_status"),oa.get("oa_url"))
    for l in w.get("locations",[]) or []:
        s=(l.get("source") or {}).get("display_name")
        print("   loc:",s,"|",l.get("landing_page_url"),"|",l.get("pdf_url"),"|",l.get("license"),"| oa",l.get("is_oa"))
    if abst and w.get("abstract_inverted_index"):
        inv=w["abstract_inverted_index"]; pos=[]
        for k,v in inv.items():
            for p in v: pos.append((p,k))
        print("   ABS:"," ".join(k for p,k in sorted(pos)))
if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="doi":
        for d in sys.argv[2:]:
            try:
                w=json.loads(get("https://api.openalex.org/works/doi:"+d)); show(w)
            except Exception as e: print(d,"ERR",e)
            time.sleep(0.6)
    elif mode=="s":
        q=urllib.parse.quote(sys.argv[2]); n=sys.argv[3] if len(sys.argv)>3 else "10"
        d=json.loads(get(f"https://api.openalex.org/works?search={q}&per_page={n}"))
        for w in d.get("results",[]): show(w,abst=(len(sys.argv)>4))

"""Keep the checker's verdicts: python ver.py file:id verdict "note" [json-of-changes]"""
import json,sys,os
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_check/verdicts.json'
def load(): return json.load(open(P)) if os.path.exists(P) else {}
def put(k,v,n,ch=None):
    d=load(); d[k]=dict(check=v,check_note=n); 
    if ch: d[k]['change']=ch
    json.dump(d,open(P,'w'),ensure_ascii=False,indent=1)

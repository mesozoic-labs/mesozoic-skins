import json,sys
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
pat=sys.argv[1].lower(); parts=sys.argv[2].split(',') if len(sys.argv)>2 else ['skeleton','head','movement','surface']
lab=sys.argv[3] if len(sys.argv)>3 else ''
for f in parts:
    d=json.load(open(B+f+'.json'))
    for m in d['measurements']:
        s=(str(m.get('source'))).lower()
        if pat in s and (not lab or m.get('status')==lab):
            print(f'[{f}] {m["id"]} | {m.get("what")} | {json.dumps(m.get("value"))[:700]} {m.get("unit")} | {m.get("specimen")} | {m.get("where")} | {m.get("status")} | {str(m.get("how"))[:200]} | {str(m.get("note",""))[:260]}')
            print()

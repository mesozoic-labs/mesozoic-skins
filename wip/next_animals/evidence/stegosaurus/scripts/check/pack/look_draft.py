"""print the compact form of the draft pack, for reading"""
import json,sys
E=json.load(open('/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_check/part4/draft.json')); R=E['recommendation']
for k in sys.argv[1:]:
    v=R.get(k,E.get(k)); print('=====',k); print(json.dumps(v,ensure_ascii=False)[:9000])

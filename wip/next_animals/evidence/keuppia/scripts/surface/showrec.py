import json,sys
R=json.load(open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/surface.json'))
for k in sys.argv[1:]:
    x=R['recommendation'][k] if k in R['recommendation'] else R[k]
    print('#####',k)
    if isinstance(x,dict):
        for a,b in x.items():
            if isinstance(b,dict) and 'regions' not in a and a!='regions': print('  *',a,json.dumps(b,ensure_ascii=False))
            elif a=='regions':
                for r,q in b.items(): print('    -',r,json.dumps(q,ensure_ascii=False))
            else: print('  *',a,':',json.dumps(b,ensure_ascii=False))
    elif isinstance(x,list):
        for b in x: print('  -',json.dumps(b,ensure_ascii=False))
    else: print(x)

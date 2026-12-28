import json,sys
R=json.load(open('/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/evidence.json'))['recommendation']
SKIP={"sections_skin_upper","sections_skin_lower_jaw","skin_grid","section_summary","frame","labels","sizes","hind_leg_every_percent","rows_every_percent","skin_map","points","check_note"}
def show(o,d,k):
    if k in SKIP: return
    p=' '*d; s=json.dumps(o,ensure_ascii=False)
    if len(s)<int(sys.argv[2]) or not isinstance(o,(dict,list)): print(p+k+': '+s[:int(sys.argv[3])]); return
    print(p+k)
    for a,b in (o.items() if isinstance(o,dict) else enumerate(o)): show(b,d+1,str(a))
for k in sys.argv[1].split(','): show(R[k],0,k)

import json,sys
d=json.load(open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/surface.json'))
what,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
if what=='m':
    for m in d['measurements'][a:b]: print('*',m['id'],'|',m['what'],'|',json.dumps(m['value']),m['unit'],'|',m['specimen'],'|',m['source'],'|',m['where'],'|',m['status'],'| HOW',m['how'],'| NOTE',m.get('note',''))
if what=='s':
    for m in d['statements'][a:b]: print('*',m['id'],'|',m['topic'],'|',m['statement'],'|',m['evidence'],'|',m['source'],'|',m['status'])
if what=='src':
    for m in d['sources'][a:b]: print('*',m['id'],'|',m['citation'],'|',m['doi'],'|',m['url_opened'],'|',m['opened'],'|',m['local_path'],'|',m['license'])
if what=='o':
    for n in list(d['outlines'])[a:b]:
        o=d['outlines'][n]; print('*',n,'|',o['source'],'|',o['figure'],'|',o['scale'],'| n',len(o['points']),'|',o['status'],'|',o['note'])

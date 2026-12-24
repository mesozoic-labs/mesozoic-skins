import fitz,collections,json
d=fitz.open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/papers/kazakidi2015/paper.pdf')
print(len(d))
for n in range(len(d)):
    p=d[n]; g=p.get_drawings(); c=collections.Counter((tuple(round(v,2) for v in (x.get('color') or ())),x['type'],round(x.get('width') or 0,2)) for x in g)
    print(n+1,p.rect,len(g),len(p.get_images())); 
    for k,v in c.most_common(25): print('   ',k,v)

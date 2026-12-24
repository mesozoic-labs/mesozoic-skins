"""Parts of skeleton.json: every script saves one part; sk_build.py merges them."""
import json,os
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; PARTS=E+'work_skel/parts/'
class Part:
    def __init__(s,name): s.name=name; s.d=dict(measurements=[],outlines={},statements=[],sources=[],figures=[],not_found=[],conflicts=[],recommendation={},comparison=[])
    def m(s,id,what,value,unit,specimen,source,where,status,how='',note=''): 
        assert status in('measured','estimated','chosen'),status
        s.d['measurements'].append(dict(id=id,what=what,value=value,unit=unit,specimen=specimen,source=source,where=where,status=status,how=how,note=note))
    def st(s,topic,statement,evidence,source,status): 
        assert status in('measured','estimated','chosen'),status
        s.d['statements'].append(dict(topic=topic,statement=statement,evidence=evidence,source=source,status=status))
    def src(s,id,citation,doi,url,opened,path,lic): s.d['sources'].append(dict(id=id,citation=citation,doi=doi,url_opened=url,opened=opened,local_path=path,license=lic))
    def fig(s,path,shows,use): s.d['figures'].append(dict(path=path,shows=shows,use=use))
    def nf(s,t): s.d['not_found'].append(t)
    def cf(s,what,a,b,use,why): s.d['conflicts'].append(dict(what=what,a=a,b=b,use=use,why=why))
    def ol(s,name,source,figure,scale,points,status,note='',axes='x forward, y up; mm'): s.d['outlines'][name]=dict(source=source,figure=figure,scale=scale,points=[[round(float(a),1),round(float(b),1)] for a,b in points],status=status,note=note,axes=axes)
    def save(s): json.dump(s.d,open(PARTS+s.name+'.json','w'),indent=1); print('part',s.name,{k:len(v) for k,v in s.d.items() if v})

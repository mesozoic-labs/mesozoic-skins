"""db.py : small store behind surface.json. Records are keyed by id so that a rerun replaces them."""
import json, os
OUT = '/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/surface.json'
KEYS = {'measurements': list, 'outlines': dict, 'statements': list, 'sources': list, 'figures': list,
        'not_found': list, 'conflicts': list, 'recommendation': dict}
def load():
    if os.path.exists(OUT):
        d = json.load(open(OUT))
    else:
        d = {}
    for k, t in KEYS.items():
        d.setdefault(k, t())
    return d
def save(d):
    tmp = OUT + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
    json.load(open(tmp))
    os.replace(tmp, OUT)
def put(d, key, rec, by='id'):
    lst = d[key]
    for i, r in enumerate(lst):
        if isinstance(r, dict) and r.get(by) == rec.get(by):
            lst[i] = rec
            return
    lst.append(rec)
def M(d, id, what, value, unit, specimen, source, where, status, how, note=''):
    assert status in ('measured', 'estimated', 'chosen'), status
    put(d, 'measurements', dict(id=id, what=what, value=value, unit=unit, specimen=specimen, source=source,
                                where=where, status=status, how=how, note=note))
def S(d, id, topic, statement, evidence, source, status):
    assert status in ('measured', 'estimated', 'chosen'), status
    put(d, 'statements', dict(id=id, topic=topic, statement=statement, evidence=evidence, source=source, status=status))
def SRC(d, id, citation, doi, url_opened, opened, local_path, license):
    assert opened in ('full text', 'figures only', 'abstract only', 'not opened'), opened
    put(d, 'sources', dict(id=id, citation=citation, doi=doi, url_opened=url_opened, opened=opened,
                           local_path=local_path, license=license))
def FIG(d, path, shows, use):
    put(d, 'figures', dict(path=path, shows=shows, use=use), by='path')

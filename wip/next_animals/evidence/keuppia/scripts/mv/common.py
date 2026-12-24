"""Small helpers for the movement evidence of Keuppia levante. Everything lands in lists that build.py writes out."""

MEASUREMENTS, STATEMENTS, SOURCES, FIGURES, NOT_FOUND, CONFLICTS, OUTLINES = [], [], [], [], [], [], {}
STATUS = {"measured", "estimated", "chosen"}


def M(id, what, value, unit, specimen, source, where, status, how="", note=""):
    assert status in STATUS, (id, status)
    assert id not in {m["id"] for m in MEASUREMENTS}, id
    MEASUREMENTS.append(dict(id=id, what=what, value=value, unit=unit, specimen=specimen, source=source, where=where,
                             status=status, how=how, note=note))


def S(topic, statement, evidence, source, status):
    assert status in STATUS, (topic, status)
    STATEMENTS.append(dict(topic=topic, statement=statement, evidence=evidence, source=source, status=status))


def SRC(id, citation, doi, url_opened, opened, local_path, license):
    assert opened in {"full text", "figures only", "abstract only", "not opened"}, (id, opened)
    assert id not in {s["id"] for s in SOURCES}, id
    SOURCES.append(dict(id=id, citation=citation, doi=doi, url_opened=url_opened, opened=opened, local_path=local_path,
                        license=license))


def FIG(path, shows, use):
    FIGURES.append(dict(path=path, shows=shows, use=use))


def NF(what, citation="", tried="", note=""):
    NOT_FOUND.append(dict(what=what, citation=citation, tried=tried, note=note))


def C(topic, a, b, use, why):
    CONFLICTS.append(dict(topic=topic, one=a, other=b, use=use, why=why))


def O(name, source, figure, scale, points, status, note, **more):
    assert status in STATUS
    OUTLINES[name] = dict(source=source, figure=figure, scale=scale, points=points, status=status, note=note, **more)

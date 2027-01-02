"""Check the shape of a guide: sections, line lengths, table columns, sorted and complete references, anchors, leftover words."""
import re
import sys
from pathlib import Path

NAME = r"(?:(?:[Dd]e|[Vv]an|[Vv]on) )?[A-ZÀ-Þ][\w'’-]+(?: [A-ZÀ-Þ][\w'’-]+(?= et al))?"
CITE = re.compile(rf"(?<![\w-]){NAME}(?: and {NAME}| et al\.)? (?:18|19|20)\d\d[a-z]?(?![\w.-]*\d|\w)")
ok = True


def say(*a):
    global ok
    ok = False
    print('  -', *a)


def anchor(h):
    h = re.sub(r'[*`]', '', h.strip()).lower()
    return re.sub(r'[^\w\- ]', '', h).replace(' ', '-')


for p in map(Path, sys.argv[1:]):
    ok = True
    t = p.read_text()
    print(p)
    heads = re.findall(r'^#{1,4} (.+)$', re.sub(r'```.*?```', '', t, flags=re.S), flags=re.M)
    for want in ('Evidence', 'Assumptions, and why', 'References'):
        if want not in heads:
            say('no section', want)
    for h in ('Sources',):
        if h in heads:
            say('old section', h)
    fence = False
    for n, line in enumerate(t.splitlines(), 1):
        if line.startswith('```'):
            fence = not fence
        if not fence and not line.startswith('|') and len(line) > 120:
            say(f'line {n} has {len(line)} characters')
        if line.startswith('|'):
            cells = re.sub(r'\\\|', '', re.sub(r'`[^`]*`', '', line)).count('|') - 1
            if prev is None:
                prev = cells
            elif cells != prev:
                say(f'line {n} has {cells} columns, not {prev}')
        else:
            prev = None
    for link in re.findall(r'\]\(#([^)]+)\)', t):
        if link not in {anchor(h) for h in heads}:
            say('link to a missing heading:', link)
    for link in re.findall(r'\]\((?!https?:|#)([^)#]+)(?:#([^)]*))?\)', t):
        root = Path('/home/user/mesozoic-skins') / p.parent.relative_to(p.parents[2]) if 'mesozoic-skins' not in str(p) else p.parent
        q = (root / link[0]).resolve()
        if not q.exists():
            say('link to a missing file:', link[0])
    body, _, works = t.partition('\n## References\n')
    listed = [r.split('|')[1].strip() for r in works.splitlines() if r.startswith('| ') and not r.startswith('| ---') and not r.startswith('| Cited as')]
    key = lambda s: re.sub(r'[^a-z0-9 ]', '', s.lower().replace('é', 'e').replace('á', 'a').replace('ó', 'o').replace('ñ', 'n'))
    if listed != sorted(listed, key=key):
        say('not in order:', [(a, b) for a, b in zip(listed, sorted(listed, key=key)) if a != b][:3])
    for twice in {x for x in listed if listed.count(x) > 1}:
        say('listed twice:', twice)
    flat = re.sub(r'\s+', ' ', body)
    for c in sorted(set(CITE.findall(flat))):
        low = [l.lower() for l in listed]
        if c.split()[0].isupper() and ' et al' not in c and ' and ' not in c and len(c.split()[0]) < 6:
            continue  # the number of a fossil
        if not any(l.startswith(c.lower()) or c.lower().endswith(l) for l in low):
            say('named but not listed:', c)
    print('  fine' if ok else '', f'({len(listed)} works, {len(t.split())} words)')

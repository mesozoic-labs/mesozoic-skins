"""Check a guide: placeholders, line lengths, links to files and headings, sources named and listed.

python3 check_guide.py REPO ANIMAL [GUIDE.md]
"""
import re
import sys
from pathlib import Path

repo, animal = Path(sys.argv[1]), sys.argv[2]
guide = Path(sys.argv[3]) if len(sys.argv) > 3 else repo / animal / 'sculpt' / 'README.md'
home = repo / animal / 'sculpt'
text = guide.read_text(encoding='utf-8')
bad = 0


def anchors(path):
    out, seen = set(), {}
    code = False
    for line in path.read_text(encoding='utf-8').split('\n'):
        if line.startswith('```'):
            code = not code
        if code or not re.match(r'#{1,6} ', line):
            continue
        a = re.sub(r'[*`]', '', line.lstrip('#').strip()).lower()
        a = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', a)
        a = re.sub(r'[^\w\- ]', '', a).replace(' ', '-')
        n = seen.get(a, 0)
        seen[a] = n + 1
        out.add(a if not n else f'{a}-{n}')
    return out


def complain(*what):
    global bad
    bad += 1
    print('BAD ', *what)


for p in re.findall(r'\{\{[^}]*\}\}', text):
    complain('placeholder', p)
code = False
for n, line in enumerate(text.split('\n'), 1):
    if line.startswith('```'):
        code = not code
    if len(line) > 120 and not line.startswith('|') and not code:
        complain('line', n, 'has', len(line))
links = re.findall(r'\]\(([^)\s]+)\)', text)
for link in links:
    if link.startswith('http'):
        continue
    path, _, mark = link.partition('#')
    target = guide if not path else (home / path).resolve()
    if target.is_dir():
        target = target / 'README.md'
    if not target.exists():
        complain('no such file', link)
    elif mark and mark not in anchors(target):
        complain('no such heading', link)
print(len(links), 'links,', len(text.split('\n')), 'lines')
# Files named in the table of files
named = set(re.findall(r'`([\w/]+\.(?:py|json))`', text))
there = {p.name for p in home.iterdir() if p.suffix in ('.py', '.json')}
print('files not named:', sorted(there - {Path(n).name for n in named}))
print('named but not there:', sorted(n for n in named if Path(n).name not in there and not (repo / n).exists() and not (repo / animal / n).exists()))
# Works
part = text.split('## Sources')[1]
works = [m.strip() for m in re.findall(r'^\| ([^|]+?) \| ', part, re.M) if m.strip() not in ('Named above as', '---')]
body = text.split('## Sources')[0]
print('listed but not named above:', [w for w in works if w.lower() not in body.lower()])
cited = set(re.findall(r'([A-Z][\w\-]+(?: et al\.| and [A-Z][\w\-]+)? (?:18|19|20)\d\d)', body))
print('named above but not listed:', sorted(c for c in cited if c not in works))
print(bad, 'complaints')

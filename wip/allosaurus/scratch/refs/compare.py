"""Compare two versions of a guide: which numbers, works, links and code words of the old one does the new one lack, and which are new?

python3 compare.py OLD.md NEW.md
"""
import re
import sys
from collections import Counter

NAME = r"(?:(?:[Dd]e|[Vv]an|[Vv]on) )?[A-ZÀ-Þ][\w'’-]+(?: [A-ZÀ-Þ][\w'’-]+(?= et al))?"
CITE = re.compile(rf"{NAME}(?: and {NAME}| et al\.)? (?:18|19|20)\d\d[a-z]?")


def parts(path):
    t = re.sub(r'^```.*?^```', ' ', open(path).read(), flags=re.S | re.M)
    body = re.split(r'^## (?:Sources|References)\s*$', t, flags=re.M)
    flat = re.sub(r'\s+', ' ', re.sub(r'\n(?=\|)', ' ', body[0]))
    return flat, body[1] if len(body) > 1 else ''


def numbers(t):
    t = re.sub(r'\]\([^)]*\)', ']', t)
    return Counter(n.rstrip(',') for n in re.findall(r'(?<![\w.])\d[\d,]*(?:\.\d+)?', t))


old, old_works = parts(sys.argv[1])
new, new_works = parts(sys.argv[2])
for what, f in (('numbers', numbers), ('works', lambda t: Counter(CITE.findall(t))), ('code', lambda t: Counter(re.findall(r'`[^`]+`', t))),
                ('links', lambda t: Counter(re.findall(r'\]\(([^)]*(?:\([^)]*\))?[^)]*)\)', t)))):
    a, b = f(old), f(new)
    gone = {k: f'{a[k]}->{b[k]}' for k in a if b[k] < a[k]}
    more = {k: f'{a[k]}->{b[k]}' for k in b if b[k] > a[k]}
    print(f'{what}: fewer {gone}\n   more {more}')
dois = lambda t: {d.lower().rstrip('.,;') for d in re.findall(r'https?://[^\s)|]+', t)}
print('reference links gone:', sorted(dois(old_works) - dois(new_works)))
print('reference links new:', sorted(dois(new_works) - dois(old_works)))
words = lambda p: len(open(p).read().split())
print(f'words: {words(sys.argv[1])} -> {words(sys.argv[2])}')

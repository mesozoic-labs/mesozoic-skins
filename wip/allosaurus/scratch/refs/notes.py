"""Print every recorded choice of an animal: notes in adult.json and comments in its scripts that speak of choosing, guessing or judging.

python3 notes.py ANIMAL
"""
import ast
import json
import re
import sys
import tokenize
from pathlib import Path

folder = Path('/home/user/mesozoic-skins') / sys.argv[1]
WORDS = re.compile(r"chos[e|i]|choice|judg|guess|assum|by eye|invent|made up|not known|unknown|no fossil|nobody|no evidence|low\b|disput|uncertain|"
                   r"defend|possible|after (the )?(living|modern)|follows? |as in |like (those|that|the) |not published|worked out|for the look|looks? (right|good|better)|picture", re.I)


def walk(o, p=''):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, f'{p}.{k}' if p else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f'{p}[{i}]')
    elif isinstance(o, str):
        yield p, o


print('== adult.json')
for p, t in walk(json.loads((folder / 'sculpt/adult.json').read_text())):
    if '.sources.' in p or not WORDS.search(t):
        continue
    print(f'{p}: {t}')
print('== scripts')
for path in sorted(folder.rglob('*.py')):
    lines, last = [], None
    with open(path, 'rb') as f:
        for tok in tokenize.tokenize(f.readline):
            if tok.type == tokenize.COMMENT:
                if last is not None and tok.start[0] == last + 1:
                    lines[-1][1] += ' ' + tok.string.lstrip('#: ')
                else:
                    lines.append([tok.start[0], tok.string.lstrip('#: ')])
                last = tok.start[0]
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(node):
            lines.append([getattr(node, 'lineno', 1), re.sub(r'\s+', ' ', ast.get_docstring(node))])
    for n, t in sorted(lines):
        if WORDS.search(t):
            print(f'{path.relative_to(folder)}:{n}: {t[:600]}')

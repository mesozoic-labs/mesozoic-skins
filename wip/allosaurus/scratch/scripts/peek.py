"""Print the last steps of a running agent from its transcript: peek.py FILE [N]"""
import json, sys
path, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 12
steps = []
for line in open(path, encoding='utf8'):
    try: d = json.loads(line)
    except ValueError: continue
    m = d.get('message') or {}
    c = m.get('content')
    if m.get('role') != 'assistant' or not isinstance(c, list): continue
    for b in c:
        if b.get('type') == 'text' and b['text'].strip(): steps.append((d.get('timestamp', '')[11:19], 'TEXT', b['text'].strip()[:600]))
        if b.get('type') == 'tool_use':
            i = b['input']; steps.append((d.get('timestamp', '')[11:19], b['name'], str(i.get('description') or i.get('file_path') or i.get('command') or i)[:200]))
for s in steps[-n:]: print(*s, sep=' | ')
print(len(steps), 'steps')

"""How far was each source opened? python3 opened.py EVIDENCE_KEY [WORD ...] prints the list of the evidence folder."""
import json
import sys

e = json.load(open(f'/tmp/claude-0/s/175075497205/scratchpad/evidence/{sys.argv[1]}/evidence.json'))
words = [w.lower() for w in sys.argv[2:]]
for s in sorted(e['sources'], key=lambda s: s.get('citation', '')):
    line = f"{s.get('id')} | {s.get('opened')} | {s.get('citation')} | doi {s.get('doi') or '-'}"
    if not words or any(w in line.lower() for w in words):
        print(line)

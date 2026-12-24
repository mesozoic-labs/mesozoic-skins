"""python show.py FILE.jsonl: the table of variants.py runs, one line each."""
import json, sys
sys.argv, args = [sys.argv[0], "/dev/null", "0"], sys.argv[1:]
import variants
for name in args:
    for text in open(name):
        print(variants.line(json.loads(text)))

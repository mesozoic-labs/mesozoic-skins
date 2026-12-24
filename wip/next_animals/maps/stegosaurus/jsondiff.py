import json, sys, math
a, b = (json.load(open(p)) for p in sys.argv[1:3])
worst = []
def walk(x, y, path):
    if type(x) != type(y) and not (isinstance(x,(int,float)) and isinstance(y,(int,float))):
        worst.append((math.inf, path, x, y)); return
    if isinstance(x, dict):
        for k in x.keys() | y.keys():
            if k not in x or k not in y: worst.append((math.inf, path + '/' + k, x.get(k), y.get(k)))
            else: walk(x[k], y[k], path + '/' + k)
    elif isinstance(x, list):
        if len(x) != len(y): worst.append((math.inf, path, len(x), len(y)))
        for i, (p, q) in enumerate(zip(x, y)): walk(p, q, f"{path}[{i}]")
    elif isinstance(x, bool) or isinstance(x, str) or x is None:
        if x != y: worst.append((math.inf, path, x, y))
    elif x != y:
        worst.append((abs(x - y), path, x, y))
walk(a, b, '')
worst.sort(key=lambda t: -t[0])
print(len(worst), 'differences; largest absolute:')
for w in worst[:int(sys.argv[3]) if len(sys.argv) > 3 else 10]: print(w)

"""Writes nested numbers compactly, as in the adult.json of the finished animals: lines up to 120, short rows in one line."""
import json
import re


def _plain(x):
    return json.dumps(x, ensure_ascii=False)


def _flat(x):
    """Whether x holds only numbers, words and short rows."""
    return not isinstance(x, dict) and (not isinstance(x, list) or all(not isinstance(y, (dict, list)) for y in x))


def write(x, indent=0, room=120):
    pad = "  " * indent
    one = _plain(x)
    if len(one) + 2 * indent <= room - 24 and not (isinstance(x, dict) and indent == 0):
        if not isinstance(x, dict) or all(_flat(v) or len(_plain(v)) < 60 for v in x.values()):
            return one
    if isinstance(x, dict):
        rows = [f"{pad}  {_plain(k)}: {write(v, indent + 1, room)}" for k, v in x.items()]
        return "{\n" + ",\n".join(rows) + f"\n{pad}}}"
    if isinstance(x, list):
        if x and all(isinstance(y, str) for y in x):
            return "[\n" + ",\n".join(f"{pad}  {_plain(y)}" for y in x) + f"\n{pad}]"
        pieces = [_plain(y) for y in x]
        if all(len(p) + 2 * indent + 3 <= room for p in pieces) and not any(isinstance(y, dict) for y in x):
            lines, line = [], ""
            for i, p in enumerate(pieces):
                p += "," if i < len(pieces) - 1 else ""
                if line and len(pad) + 2 + len(line) + 1 + len(p) > room:
                    lines.append(line)
                    line = p
                else:
                    line = f"{line} {p}" if line else p
            lines.append(line)
            return "[\n" + "\n".join(f"{pad}  {x}" for x in lines) + f"\n{pad}]"
        return "[\n" + ",\n".join(f"{pad}  {write(y, indent + 1, room)}" for y in x) + f"\n{pad}]"
    return one


def blocks(text):
    """The sections of adult.json by name, each as the text that stands there, without the comma after it."""
    at = [(m.group(1), m.start()) for m in re.finditer(r'^  "([^"]+)": ', text, re.M)]
    ends = [start for _, start in at[1:]] + [text.rindex("}")]
    return {name: text[start:end].rstrip().rstrip(",") for (name, start), end in zip(at, ends)}


def save(path, spec, others=()):
    """Write my own sections anew. Those of others, and all that I do not know, stay letter by letter as they are in the
    file at this moment."""
    old, new = blocks(path.read_text(encoding="utf-8")), blocks(write(spec) + "\n")
    out = dict(old)
    for name, text in new.items():
        if name not in others or name not in old:
            out[name] = text
    # A new section of mine follows the one that stands before it in my own order.
    order, mine = [*old], [*new]
    for i, name in enumerate(mine):
        if name not in order:
            order.insert(order.index(mine[i - 1]) + 1, name)
    text = "{\n" + ",\n".join(out[name] for name in order) + "\n}\n"
    made, before = json.loads(text), json.loads(path.read_text(encoding="utf-8"))
    for name in order:
        assert made[name] == (before[name] if name in old and (name in others or name not in spec) else json.loads(json.dumps(spec[name]))), name
    path.write_text(text, encoding="utf-8")
    print("kept as they were:", [name for name in order if name in old and (name in others or name not in spec)],
          "| changed:", [name for name in order if made[name] != before.get(name)])

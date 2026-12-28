"""Writes nested numbers compactly, as in the adult.json of the finished animals: lines up to 120, short rows in one line."""
import json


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


def save(path, spec):
    text = write(spec) + "\n"
    assert json.loads(text) == json.loads(json.dumps(spec))
    path.write_text(text, encoding="utf-8")

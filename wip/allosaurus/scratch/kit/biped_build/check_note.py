"""check_note.py: every file, function and block that the note names exists, and its table of the walk is that of the trial."""
import importlib, json, re, sys
from pathlib import Path
S = Path("/tmp/claude-0/s/175075497205/scratchpad")
C, T = S / "kit/biped", S / "kit/biped_build/trial"
sys.path[:0] = [str(C / "tools"), str(T)]
text = (S / "next/allosaurus_kit.md").read_text()
R = json.loads((S / "evidence/allosaurus/evidence.json").read_text())["recommendation"]
bad = []
for block, more in re.findall(r'R\["(\w+)"\](?:\["(\w+)"\])?', text):
    if block not in R or more and more not in R[block]: bad.append(f"R[{block}][{more}]")
for name in set(re.findall(r"`?T/([\w/]+\.\w+)", text)) | set(re.findall(r"\b(\w+_\w+\.py|form\.py|walks\.py|passing\.py|table\.py|pack\.py)\b", text)):
    places = [T / name, *C.glob(f"*/sculpt/{name}"), C / "tools" / name]
    if not any(p.exists() for p in places): bad.append(name)
import sculptkit
names = set(re.findall(r"\b(field|limbs|claws|horns|jaws|mesh|surface|patches|scales|layout|folding|eyes|parts|atlas|fibers|joints|masses|rig|biped|walk|tracks|mud|plants|pattern|frames)\.([A-Za-z_]+)", text))
for module, name in sorted(names):
    if name in ("py", "npz", "blend"): continue
    own = importlib.import_module(f"sculptkit.{module}")
    if not hasattr(own, name) and not (module == "field" and hasattr(own.Field, name)): bad.append(f"{module}.{name}")
for method in set(re.findall(r"\bf\.(\w+)\(", text)):
    from sculptkit.field import Field
    if not hasattr(Field, method): bad.append(f"f.{method}")
print("names of the kit checked:", len(names), "; missing:", bad)
# Files and functions of the animals in the last section.
last = text[text.index("WHAT STAYED"):]
for part in last.split("\n- ")[1:]:
    animal = part.split("/")[0]
    files = re.findall(r"(\w+\.py)", part)
    sources = {f: (C / animal / "sculpt" / f) for f in files}
    lost = [f for f, p in sources.items() if not p.exists()]
    whole = "\n".join(p.read_text() for p in sources.values() if p.exists()) if not animal.startswith("tyr") else "\n".join(p.read_text() for p in (C / animal / "sculpt").glob("*.py"))
    wanted = [n for n in re.findall(r"`(\w+)`", part) if not re.search(rf"\b{n}\b", whole)]
    print(animal, "files", files, "| missing files", lost, "| names not found", wanted)
table = text[text.index('   {"stride": 2.0'):text.index('   R["starting_values"] holds')]
table = table.replace("{each toe_N_bend: 50, each tip_N_bend: 5, ", "{**{f'toe_{n}_bend': 50 for n in (3, 2, 4)}, **{f'tip_{n}_bend': 5 for n in (3, 2, 4)}, ")
table = re.sub(r'"swing": 4 times (\[.*?\]), 3 times (\[.*?\]), 4 times (\[.*?\])', r'"swing": [*[\1] * 4, *[\2] * 3, *[\3] * 4]', table)
import evidence_walk
print("the table is that of evidence_walk.py:", eval(" ".join(table.split())) == evidence_walk.WALK)

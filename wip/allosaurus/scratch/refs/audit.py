"""List the sources that a guide, its measurements or its scripts name but its list of works lacks, and the other way round."""
import re
import sys
from pathlib import Path

ROOT = Path('/home/user/mesozoic-skins')
# python3 audit.py [ANIMAL ...] or, for a draft that lies elsewhere: python3 audit.py ANIMAL=DRAFT.md ...
DRAFTS = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
ANIMALS = [a.split('=')[0] for a in sys.argv[1:]] or ['stegosaurus_stenops', 'triceratops_horridus', 'velociraptor_mongoliensis',
                           'nanaimoteuthis_haggarti', 'keuppia_levante', 'tyrannosaurus_rex']
NAME = r"(?:(?:de|van|von|Van|De) )?[A-ZÀ-Þ][\w'’-]+(?: (?:de|van|von) [A-ZÀ-Þ][\w'’-]+)?"
CITE = re.compile(rf"({NAME}(?: (?:and|&) {NAME}| et al\.?)?)(?:,|)? \(?((?:18|19|20)\d\d[a-z]?)\)?")
SKIP = {'In', 'Since', 'Until', 'By', 'From', 'Opinion', 'January', 'February', 'March', 'April', 'May', 'June', 'July',
        'August', 'September', 'October', 'November', 'December', 'FMNH', 'Python', 'The', 'Of', 'For', 'After', 'In'}


def split(text):
    found = re.split(r'^## (?:Sources|References)\s*$', text, flags=re.M)
    return found[0], found[1] if len(found) > 1 else ''


for animal in ANIMALS:
    folder = ROOT / animal
    body, works = split(Path(DRAFTS.get(animal, folder / 'sculpt/README.md')).read_text())
    listed = {}
    for line in works.splitlines():
        if line.startswith('|') and not line.startswith('| ---'):
            cells = [c.strip() for c in line.strip('|').split('|')]
            if len(cells) >= 2 and cells[0] not in ('Named above as', 'Cited as'):
                listed[cells[0]] = cells[1]
    named = {}
    for path in [None, *sorted(folder.rglob('*.py')), *sorted(folder.glob('sculpt/*.json')), *sorted(folder.glob('*.xml'))]:
        text = body if path is None else path.read_text()
        text = re.sub(r'\s*\n\s*#?\s*', ' ', text)
        for m in CITE.finditer(text):
            if re.fullmatch(r'[A-Z]{1,5}(?: et al\.?)?|[A-Z]{1,5} and [A-Z]{1,5}', m.group(1)):
                continue  # initials in a full citation, or the number of a fossil
            who = re.sub(r'\bet al\b\.?', 'et al.', m.group(1)).replace('&', 'and')
            if who.split()[0] in SKIP:
                continue
            key = f'{who} {m.group(2)}'
            named.setdefault(key, set()).add('README' if path is None else path.name)
    flat = ' ; '.join(listed)
    missing = {k: v for k, v in named.items() if k not in listed and not any(k in name or name in k for name in listed)}
    unused = [k for k in listed if not any(k in n or n in k for n in named) and re.sub(r', .*', '', k) not in re.sub(r'\s*\n\s*', ' ', body)]
    print(f'== {animal}: {len(listed)} works listed, {len(named)} names found')
    for k, v in sorted(missing.items()):
        print('   NOT LISTED:', k, '<-', ', '.join(sorted(v)))
    for k in unused:
        print('   NOT NAMED ANYWHERE:', k)

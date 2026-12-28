"""Write numbers.md: every number of the texts of part M, where it stands, and the run or the record that gives it.
Fails when a number is missing in a text or in its proof. usage: list_numbers.py"""
import json, re, sys
from pathlib import Path
L = Path('/tmp/claude-0/s/175075497205/scratchpad/labs/keuppia'); T = Path('/home/user/mesozoic-labs/keuppia'); E = Path('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia')
REV, READ, OPEN, SWIM, KNOWN, PLAN, LOG, DEC, HW, PILOT, PHYS, SCREEN, IDX = (
    'docs/reviews/KEUPPIA_PROPORTIONS_2026_12.md', 'examples/keuppia_levante/README.md', 'examples/keuppia_levante/OPEN_WATER.md', 'examples/shared/SWIMMING.md',
    'docs/KNOWN_ISSUES.md', 'docs/MARINE_TRAINING_PLAN_2026_12.md', 'CHANGELOG.md', 'docs/BEHAVIOR_RECIPES_PLAN.md', 'docs/hardware/README.md',
    'docs/investigations/swimmer_hydrodynamics_2026_12/HOLD_PILOTS.md', 'docs/reviews/CEPHALOPOD_PHYSICS_REVIEW_2026_12.md', 'examples/shared/swim_screen.py', 'docs/README.md')
S = 'source $L/env.sh; cd $T; '
CMD = {
    'validate': ('python -m examples.keuppia_levante.validate --json FILE', 'examples/keuppia_levante/validation.json'),
    'validate_old': ('the same in $L/old', 'logs/base_validation.json'),
    'jet': ('python -m examples.keuppia_levante.validate_jet', 'logs/m1_validate_jet.log'),
    'jet_old': ('the same in $L/old', 'logs/base_validate_jet.log'),
    'sweep': ('python -m examples.shared.swim_sensitivity', 'partm/logs/sensitivity.csv'),
    'sweep_old': ('the same in $L/old', 'logs/base_sens.log'),
    'facts': ('$P $L/partm/facts.py $L/old/examples/keuppia_levante/model.xml examples/keuppia_levante/model.xml', 'partm/logs/facts.txt'),
    'drawn': ('$P $L/partm/drawn.py (both models)', 'partm/logs/drawn.txt'),
    'eyes': ('$P $L/partm/eyes.py (both models)', 'partm/logs/eyes.txt'),
    'sink': ('$P $L/partm/sink.py $L/old $T', 'partm/logs/sink.txt'),
    'more': ('$P $L/partm/more.py (both models)', 'partm/logs/more.txt'),
    'compare': ('$P $L/scripts2/compare.py old=… new=…', 'partm/logs/compare.txt'),
    'forward': ('$P $L/partm/forward.py 0.061', 'partm/logs/forward_new.txt'),
    'forward_old': ('PYTHONPATH=$L/old $P $L/partm/forward.py 0.078', 'partm/logs/forward_old.txt'),
    'dry': ('$P $L/partm/dry.py $T', 'partm/logs/dry_new.log'),
    'dry_old': ('$P $L/partm/dry.py $L/old', 'partm/logs/dry_old.log'),
    'dry2': ('$P $L/partm/dry2.py $T', 'partm/logs/dry2_new.log'),
    'dry2_old': ('$P $L/partm/dry2.py $L/old', 'partm/logs/dry2_old.log'),
    'gaps': ('$P $L/partm/gaps.py', 'partm/logs/gaps_new.txt'),
    'gaps_old': ('PYTHONPATH=$L/old $P $L/partm/gaps.py', 'partm/logs/gaps_old.txt'),
    'guides': ('$P $L/partm/guides.py $T', 'partm/logs/guides_new.log'),
    'guides_old': ('$P $L/partm/guides.py $L/old', 'partm/logs/guides_old.log'),
    'friction': ('$P $L/scripts3/friction3.py (new body)', 'partm/logs/friction_new.log'),
    'friction_old': ('$P $L/scripts3/friction3.py (old body)', 'partm/logs/friction_old.log'),
    'pull': ('the same with a curl pull of 0.282 N', 'logs/r1_pull_alternative.log'),
    'overlap': ('$P $L/scripts3/overlap.py $L/old $T', 'partm/logs/overlap.log'),
    'drag': ('$P $L/partm/obs_drag.py $T', 'partm/logs/obs_drag_new.log'),
    'drag_old': ('$P $L/partm/obs_drag.py $L/old', 'partm/logs/obs_drag_old.log'),
    'angles': ('$P $L/scripts/same_angles.py $T 1.174', 'partm/logs/angles_new.log'),
    'angles_old': ('$P $L/scripts/same_angles.py $L/old 1', 'partm/logs/angles_old.log'),
    'map': ('bash $L/scripts/collect.sh (doc_numbers.py)', 'logs/m1_doc_numbers.log'),
    'map_old': ('the same on the old body', 'logs/base_doc_numbers.log'),
    'trim': ('bash $L/scripts/collect.sh (trim.py)', 'logs/m1_trim.log'),
    'trim_old': ('the same on the old body', 'logs/base_trim.log'),
    'top': ('bash $L/scripts/collect.sh (topspeed.py)', 'logs/m1_topspeed.log'),
    'top_old': ('the same on the old body', 'logs/base_topspeed.log'),
    'plant': ('bash $L/scripts/collect.sh (plant.py)', 'logs/m1_plant.json'),
    'plant_old': ('the same on the old body', 'logs/base_plant.json'),
    'jets': ('bash $L/scripts/collect.sh (jets.py)', 'logs/m1_jets.log'),
    'evidence': ('evidence.json', 'EVIDENCE'),
    'depth': ('$P $L/partm/depth.py (both models)', 'partm/logs/depth.txt'),
    'smoke': ('bash $L/partm/smoke.sh', 'partm/smoke/new.log'),
    'export': ('bash $L/partm/pack_keep.sh', 'partm/logs/export70.log'),
    'physics': ('read', 'docs/reviews/CEPHALOPOD_PHYSICS_REVIEW_2026_12.md'),
    'r1_body': ('$P $L/p2r1/scripts/body.py earlier=$L/old/examples/keuppia_levante/model.xml present=examples/keuppia_levante/model.xml', 'p2r1/logs/body.txt'),
    'r1_funnel': ('$P $L/p2r1/scripts/funnel.py $L/old/examples/keuppia_levante/model.xml 24; $P $L/p2r1/scripts/funnel_new.py', 'p2r1/logs/funnel.txt'),
    'r1_funnel_arms': ('$P $L/p2r1/scripts/funnel_arms.py earlier=$L/old present=$T; $P $L/p2r1/scripts/funnel_line.py $L/old', 'p2r1/logs/funnel_arms.txt'),
    'r1_share': ('$P $L/p2r1/scripts/share.py earlier=… present=…', 'p2r1/logs/share.txt'),
    'r1_tow': ('$P $L/p2r1/scripts/tow.py $T; the same with $L/old', 'p2r1/logs/tow.txt'),
    'r1_hold': ('$P $L/p2r1/scripts/hold.py $T 0.061 0.0609 0.06088; the same with $L/old 0.078', 'p2r1/logs/hold.txt'),
    'r1_pull22': ('$P $L/p2r1/scripts/pull22b.py $T; the same with $L/old', 'p2r1/logs/pull22.txt'),
    'r1_sweep': ('$P $L/p2r1/scripts/sweep.py $T 0 1', 'p2r1/logs/sweep_new.txt'),
    'r1_sweep_old': ('$P $L/p2r1/scripts/sweep.py $L/old 0 1', 'p2r1/logs/sweep_old.txt'),
    'r1_sweep_282': ('$P $L/p2r1/scripts/sweep.py $T 0.26 1 0.282', 'p2r1/logs/sweep_new_282.txt'),
    'r1_table': ('$P $L/p2r1/scripts/table.py 0.06088', 'p2r1/logs/table.txt'),
    'r1_lift': ('see $L/p2r1/logs/lift.txt', 'p2r1/logs/lift.txt'),
}
rows, bad = [], []
def add(what, places, key, proof, note=''):
    cmd, log = CMD[key]
    path = {'EVIDENCE': E / 'evidence.json'}.get(log) or (T / log if log.startswith(('examples', 'docs')) else L / log)
    text = path.read_text(encoding='utf-8', errors='replace')
    for p in ([proof] if isinstance(proof, str) else proof):
        if not re.search(p, text): bad.append(f'{what}: proof {p!r} not in {path}')
    where = []
    for file, pattern in places:
        lines = (T / file).read_text(encoding='utf-8').split('\n'); hits = [i for i, l in enumerate(lines, 1) if re.search(pattern, l)]
        if not hits: bad.append(f'{what}: {pattern!r} not in {file}')
        where.append(f"{file}:{','.join(map(str, hits[:6]))}")
    rows.append((what, '; '.join(where), cmd, str(path).replace(str(L), '$L').replace(str(T), '$T').replace(str(E), '$S/evidence/keuppia'), note))
exec((L / 'partm' / 'list_numbers_rows.py').read_text(encoding='utf-8'))
out = ['# Numbers in the texts of part M', '', 'Every number that stands in a text of the main repository, the file and line, and the run or record that gives it. All runs were made on the committed body (`667309eb`) and, for the earlier body, on `e9f6c797` (`$L/old`). `source $L/env.sh` first. Written by `$L/partm/list_numbers.py`, which fails if a number is missing in the text or in its log.', '', '| Number | File and line | Command | Log or record | Note |', '| --- | --- | --- | --- | --- |']
out += ['| ' + ' | '.join(c.replace('|', '\\|') for c in r) + ' |' for r in rows]
(L / 'numbers.md').write_text('\n'.join(out) + '\n', encoding='utf-8')
print(len(rows), 'rows'); print('\n'.join(bad) or 'all found'); sys.exit(bool(bad))

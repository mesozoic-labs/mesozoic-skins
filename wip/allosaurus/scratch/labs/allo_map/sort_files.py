"""Sort the 166 tracked files that mention the animal into classes; print the appendix of the map (Markdown).
Fails when a file is missing, unknown or sorted twice. Reads the list from the repository itself."""
import fnmatch, subprocess
R = "/home/user/mesozoic-labs/proportions"
run = lambda *a: subprocess.run(["git", "-C", R, *a], capture_output=True, text=True, check=True).stdout.split("\n")
files = sorted({f for f in run("grep", "-l", "-i", "allosaur") if f} | {f for f in run("ls-files") if "allosaur" in f.lower()})
SHORT = [("environments/shared/tests/", "T/"), ("environments/allosaurus_fragilis/", "A/"),
         ("configs/allosaurus_fragilis/anatomical/", "C/"), ("environments/shared/", "E/"), ("docs/", "D/")]


def short(f):
    for a, b in SHORT:
        if f.startswith(a):
            return b + f[len(a):]
    return f


CLASSES = [
    ("Change by hand in any case", """C/hold.toml C/locomote.toml C/recover.toml C/behaviors/*.toml A/README.md A/base_env.py
        A/scripts/build_anatomy.py A/scripts/surface.py A/scripts/reference_walk.py A/scripts/walk_stop_walk.py A/scripts/review_walk.py
        A/tests/test_anatomy.py A/tests/test_command_incentives.py A/tests/test_hold_audit.py A/tests/test_hold_review.py
        A/tests/test_locomotion_walk.py A/tests/test_reference_walk.py A/tests/test_walk_review.py A/tests/test_reward_accounting.py
        configs/plant_versions.toml CHANGELOG.md D/BEHAVIOR_RECIPES_PLAN.md D/KNOWN_ISSUES.md D/NEXT_STEPS.md D/README.md
        T/none_stage_rollout_golden.py T/test_none_stage_rollout_golden.py T/pilot_rollout_golden.py T/test_phase_d_command_plumbing.py
        T/test_plant_saturation_pins.py T/test_species_catalog.py T/test_tracking_window.py T/test_behavior_env.py
        E/curriculum/command_tracking_gate.py"""),
    ("Change with the mass", "T/test_mjcf_assets.py T/test_gait_morphology.py"),
    ("Change only if the course changes", """configs/species_manifest.toml A/tests/test_environment.py T/test_heading_free_observation.py
        T/test_walk_command_mechanism.py T/test_walk_stand_block.py T/test_kinematic_measurements.py"""),
    ("Measure again; change if a number or its comment no longer holds", """A/scripts/audit_hold.py A/scripts/review_stand.py
        A/tests/test_stand_review.py A/tests/test_policy_probes.py T/test_zero_action_baseline.py T/test_eval_diagnostics.py T/test_base_env.py
        T/test_plant_contract_digest_snapshot.py T/test_curriculum_early_stopping.py T/stance_v1_helpers.py T/test_command_tracking_gait.py
        T/test_biped_hold_gates.py E/gait/locomotion_metrics.py D/ROADMAP.md"""),
    ("Needs an entry if `render_review.py` holds the string `\"walk\"`", "T/test_stage_manifest.py"),
    ("Regenerate, never edit", """A/anatomical/assets/allosaurus_fragilis_anatomical.xml A/anatomical/assets/textures/hide.png
        A/data/anatomical_review.jpg A/data/footfalls.png A/data/reference_validation.json C/mirror_map.json
        configs/plant_manifest.generated.json E/data/plant_manifest.generated.json configs/digest_snapshot.generated.txt
        D/SPECIES_CATALOG.md README.md media/species.generated.json"""),
    ("Records: a dated note at most", """D/reviews/*.md D/investigations/* D/CONSOLIDATION_PLAN_2026_09.md D/GAIT_QUALITY_PLAN_2026_09.md
        D/TRICERATOPS_ROBOT_PORT_2026_11.md T/fixtures/*"""),
]
left = {short(f): f for f in files}
total = 0
out = []


def compact(names):
    """environments/x/a.py, environments/x/b.py -> x/{a, b}.py"""
    groups = {}
    for n in names:
        d, _, base = n.rpartition("/")
        stem, dot, ext = base.partition(".") if "." in base else (base, "", "")
        groups.setdefault((d, dot + ext), []).append(stem)
    text = []
    for (d, ext), stems in groups.items():
        d = d + "/" if d else ""
        text.append(f"`{d}{stems[0]}{ext}`" if len(stems) == 1 else f"`{d}{{{', '.join(stems)}}}{ext}`")
    return "; ".join(text)


for title, patterns in CLASSES:
    hit = []
    for pat in patterns.split():
        found = [n for n in left if fnmatch.fnmatchcase(n, pat)]
        assert found, f"nothing matches {pat}"
        hit += found
    assert len(hit) == len(set(hit)), title
    for n in hit:
        del left[n]
    total += len(hit)
    out.append(f"* **{title}** ({len(hit)}): {compact(sorted(hit))}.")
out.append(f"* **Names only, nothing to do** ({len(left)}): {compact(sorted(left))}.")
total += len(left)
assert total == len(files) == 166, (total, len(files))
print(f"{total} files.\n")
print("\n".join(out))

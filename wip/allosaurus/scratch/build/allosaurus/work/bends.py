"""bends.py FORM.npz RIG.npz OUT_PREFIX jaw|neck|tail|arm|leg ...: pictures of the bends."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from posed import *
import clay
from PIL import Image, ImageDraw
from sculptkit import studio
form, trial, out, what = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
animal = Animal(form, trial)
NECK = [f"neck_{i}" for i in range(1, 6)]; TAIL = [f"tail_{i}" for i in range(1, 12)]


def share(names, kind, k, which):
    """k times the limit of every joint: which 1 = the upper one, 0 = the lower one."""
    made = {}
    for n in names:
        low, high = np.degrees(animal.model.joint(f"{n}_{kind}").range)
        made[f"{n}_{kind}"] = k * (high if which else low)
    return made


def sheet(path, shots, size, columns, samples=6):
    """shots: (label, turns, view)."""
    pics = []
    for label, turns, view in shots:
        meshes = animal(turns)
        studio.clay_page(f"{out}_one.png", meshes, [(size, [clay.VIEWS[view] if isinstance(view, str) else view])], samples)
        im = Image.open(f"{out}_one.png").convert("RGB"); ImageDraw.Draw(im).text((8, 6), label, fill=(255, 255, 255)); pics.append(im)
    rows = -(-len(pics) // columns); page = Image.new("RGB", (columns * size[0], rows * size[1]))
    for i, im in enumerate(pics): page.paste(im, ((i % columns) * size[0], (i // columns) * size[1]))
    page.save(path); print("saved", path, flush=True)


SHEETS = {
    "jaw": lambda: ([(f"jaw {a}", {"jaw_open": a}, v) for a in (0, 8, 28, 55) for v in (((2450, 0, 1800), 3000, 90, 1, 78), ((2470, 0, 1800), 3000, 40, 4, 78))], (560, 470), 4),
    "neck": lambda: ([
        ("feeding: down", share([*NECK, "skull"], "pitch", 0.8, 1), ((1700, 0, 1500), 7000, 90, 2, 92)),
        ("up", share([*NECK, "skull"], "pitch", 1.0, 0), ((1750, 0, 2000), 7000, 90, 2, 80)),
        ("left", share([*NECK, "skull"], "yaw", 0.9, 1), ((1600, 200, 1800), 7000, 90, 70, 92)),
        ("right", share([*NECK, "skull"], "yaw", 0.9, 0), ((1600, -200, 1800), 7000, -90, 70, 92)),
        ("down, front", share([*NECK, "skull"], "pitch", 0.8, 1), ((1700, 0, 1500), 7000, 35, 8, 92)),
        ("up, front", share([*NECK, "skull"], "pitch", 1.0, 0), ((1750, 0, 2000), 7000, 35, 0, 80))], (620, 520), 3),
    "tail": lambda: ([
        ("half left", share(TAIL, "yaw", 0.5, 0), ((-1600, 900, 1600), 14000, 90, 70, 60)), ("half right", share(TAIL, "yaw", 0.5, 1), ((-1500, 0, 1600), 14000, 130, 25, 74)),
        ("up", share(TAIL, "pitch", 0.4, 1), ((-1500, 0, 2050), 14000, 90, 3, 60)), ("down", share(TAIL, "pitch", 0.35, 0), ((-1500, 0, 1300), 14000, 90, 3, 74))], (760, 430), 2),
    "arm": lambda: ([
        ("folded, hand closed", {"forearm_elbow": -20, "upper_arm_swing": 10, "finger_1_curl": 12, "claw_1_curl": 36, "finger_2_curl": 17, "middle_2_curl": 20, "claw_2_curl": 45, "finger_3_curl": 12, "middle_3_curl": 32, "claw_3_curl": 55}, v) for v in ("arm", "arm_front")] + [
        ("stretched, hand open", {"forearm_elbow": 45, "upper_arm_swing": -20, "upper_arm_spread": 15, "finger_1_curl": -45, "claw_1_curl": -20, "finger_2_curl": -40, "middle_2_curl": -30, "claw_2_curl": -20, "finger_3_curl": -40, "middle_3_curl": -50, "claw_3_curl": -20}, ((1240, 250, 1150), 2700, a, e, 92)) for a, e in ((90, 2), (25, 4))] + [
        ("back and out", {"upper_arm_swing": 50, "upper_arm_spread": 40, "forearm_elbow": 10}, ((1150, 250, 1200), 2900, a, e, 92)) for a, e in ((90, 2), (35, 4))], (560, 520), 3),
    "leg": lambda: ([
        ("forward, knee bent", {"left_thigh_swing": -55, "left_shin_knee": 60, "left_foot_ankle": -20}, ((250, 150, 1150), 6500, a, 2, 92)) for a in (90, 25)] + [
        ("back", {"left_thigh_swing": 50, "left_shin_knee": -10, "left_foot_ankle": 10}, ((0, 150, 1050), 6500, a, 2, 92)) for a in (90, 150)] + [
        ("knee folded", {"left_thigh_swing": 5, "left_shin_knee": 80, "left_foot_ankle": -70, "left_toe_3_bend": 60, "left_toe_2_bend": 60, "left_toe_4_bend": 60}, ((150, 150, 1000), 6000, a, 2, 92)) for a in (90, 30)], (560, 560), 3),
}
for name in what:
    shots, size, columns = SHEETS[name]()
    sheet(f"{out}_{name}.png", shots, size, columns)

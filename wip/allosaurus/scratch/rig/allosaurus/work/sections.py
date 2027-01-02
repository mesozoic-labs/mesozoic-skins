import sys, numpy as np
from PIL import Image, ImageDraw
d = np.load(sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/s/175075497205/scratchpad/review/allosaurus/form_A/build/form.npz")
v, f = d["hide_v"]/1000, d["hide_f"]
def cut(axis, at):
    s = v[:, axis] - at; t = s[f]
    k = (t.min(1) < 0) & (t.max(1) >= 0); tri, q = f[k], t[k]; out = np.full((len(tri), 2, 3), np.nan); n = np.zeros(len(tri), int)
    for i, j in ((0,1),(1,2),(2,0)):
        hit = np.flatnonzero((q[:, i] < 0) != (q[:, j] < 0)); u = q[hit, i]/(q[hit, i]-q[hit, j])
        out[hit, n[hit]] = v[tri[hit, i]] + u[:, None]*(v[tri[hit, j]]-v[tri[hit, i]]); n[hit] += 1
    return out
def page(path, axis, values, a, b, box, columns, px):
    w, h = int((box[1]-box[0])*px), int((box[3]-box[2])*px)
    rows = -(-len(values)//columns); im = Image.new("RGB", (columns*(w+8), rows*(h+8)), "white"); dr = ImageDraw.Draw(im)
    for n, at in enumerate(values):
        ox, oy = n%columns*(w+8), n//columns*(h+8)
        for g in np.arange(np.ceil(box[0]*10)/10, box[1], .1): dr.line([ox+(g-box[0])*px, oy, ox+(g-box[0])*px, oy+h], fill=(200,200,235) if abs(g) > 1e-6 else (120,120,220))
        for g in np.arange(np.ceil(box[2]*10)/10, box[3], .1):
            dr.line([ox, oy+h-(g-box[2])*px, ox+w, oy+h-(g-box[2])*px], fill=(200,200,235)); dr.text((ox+2, oy+h-(g-box[2])*px-10), f"{g:.1f}", fill=(90,90,160))
        s = cut(axis, at)[:, :, [a, b]]
        for p in s:
            q = [(ox+(x-box[0])*px, oy+h-(y-box[2])*px) for x, y in p]
            if all(ox <= x <= ox+w and oy <= y <= oy+h for x, y in q): dr.line([*q[0], *q[1]], fill="black", width=2)
        dr.text((ox+30, oy+4), f"{'xyz'[axis]} = {at:g}", fill="red")
    im.save(path)
if __name__ == "__main__":
    page("pics/sections_x.png", 0, (-0.45,-0.35,-0.25,-0.15,-0.05,0.05,0.15,0.25,0.35,0.45,0.55,0.65), 1, 2, (-.4,.4,.65,2.1), 6, 330)
    page("pics/sections_z.png", 2, (0.85,0.95,1.02,1.08,1.14,1.2,1.25,1.3,1.4,1.5), 0, 1, (-.8,.9,-.4,.4), 2, 560)

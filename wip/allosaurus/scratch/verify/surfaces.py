"""surfaces.py NEW OLD: how far apart two builds of one animal are as surfaces, and how much their colors differ there. Both are
folders with demo_skin/. This also works when a rebuild splits a few triangles in another way."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).parent))
from skins import read_skn

Image.MAX_IMAGE_PIXELS = None


def shares(p, a, b, c):
    """The shares of the three corners in the point of each triangle that lies nearest to p, and its distance."""
    ab, ac, ap = b - a, c - a, p - a
    dot = lambda x, y: np.einsum("ij,ij->i", x, y)  # noqa: E731
    d00, d01, d11, d20, d21 = dot(ab, ab), dot(ab, ac), dot(ac, ac), dot(ap, ab), dot(ap, ac)
    den = np.maximum(d00 * d11 - d01 * d01, 1e-30)
    y, z = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
    out = np.column_stack([1 - y - z, y, z])
    far = np.where((out >= 0).all(1), np.linalg.norm(out[:, :1] * a + out[:, 1:2] * b + out[:, 2:] * c - p, axis=1), np.inf)
    for i, j, s, e in ((0, 1, a, b), (1, 2, b, c), (2, 0, c, a)):
        t = np.clip(dot(p - s, e - s) / np.maximum(dot(e - s, e - s), 1e-30), 0, 1)
        d = np.linalg.norm(s + t[:, None] * (e - s) - p, axis=1)
        new = np.zeros_like(out)
        new[:, i], new[:, j] = 1 - t, t
        out[d < far], far = new[d < far], np.minimum(d, far)
    return out, far


def onto(p, v, f, n=None, normals=None):
    """For each point the nearest triangle of a surface that faces the same way, the shares of its corners and the distance."""
    corners = v[f]
    near = cKDTree(corners.mean(1)).query(p, k=16)[1]
    best, tri, share = np.full(len(p), np.inf), np.zeros(len(p), int), np.zeros((len(p), 3))
    for k in range(16):
        t = near[:, k]
        s, d = shares(p, *corners[t].transpose(1, 0, 2))
        if n is not None:
            d = np.where(np.einsum("ij,ij->i", n, normals[t]) > 0, d, np.inf)
        hit = d < best
        best[hit], tri[hit], share[hit] = d[hit], t[hit], s[hit]
    return tri, share, best


def normal(v, f):
    a, b, c = v[f].transpose(1, 0, 2)
    n = np.cross(b - a, c - a)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-30)


def look(image, uv):
    h, w = image.shape[:2]
    return image[np.clip((uv[:, 1] * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * w).astype(int), 0, w - 1)].astype(float)


if __name__ == "__main__":
    new, old = Path(sys.argv[1]) / "demo_skin", Path(sys.argv[2]) / "demo_skin"
    same, rng = True, np.random.default_rng(1)
    for path in sorted(old.glob("*.skn")):
        a, b = read_skn(new / path.name), read_skn(path)
        fa, fb = np.asarray(a.f), np.asarray(b.f)
        na, nb = normal(a.v, fa), normal(b.v, fb)
        real = np.flatnonzero(np.abs(na).max(1) > 0.1)  # A triangle without area has no side that could match.
        pick = rng.choice(real, min(len(real), 60000), replace=False)
        tri, share, far = onto(a.v[fa[pick]].mean(1), b.v, fb, na[pick], nb)
        ok = np.isfinite(far)
        text = f"{path.name}: surfaces {1000 * far[ok].max():.2f} mm apart at most, {1000 * np.percentile(far[ok], 99.9):.3f} at 99.9 %, {1000 * far[ok].mean():.4f} on average"
        images = [d / f"{path.stem}.png" for d in (new, old)]
        if all(i.exists() for i in images):
            x, y = (np.asarray(Image.open(i).convert("RGB")) for i in images)
            ca, cb = look(x, a.uv[fa[pick]].mean(1))[ok], look(y, np.einsum("ij,ijk->ik", share, b.uv[fb[tri]]))[ok]
            d = np.abs(ca - cb).max(1)
            text += f"; colors differ by {d.mean():.2f} of 255 on average, {np.percentile(d, 99.9):.0f} at 99.9 %, mean color {ca.mean(0).round(1)} / {cb.mean(0).round(1)}"
            same &= d.mean() < 4 and np.abs(ca.mean(0) - cb.mean(0)).max() < 1
        size = np.ptp(b.v, axis=0).max()
        same &= ok.mean() > 0.999 and np.percentile(far[ok], 99.9) < size / 5000
        print(text, f"; {np.count_nonzero(~ok)} without a partner" if not ok.all() else "", flush=True)
    print("THE SAME ANIMAL" if same else "NOT THE SAME")
    sys.exit(not same)

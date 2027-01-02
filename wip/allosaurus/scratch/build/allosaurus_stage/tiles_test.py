import time, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

def rough(rng, count, width, size):
    """Smooth random values around 0 over a square whose edges fit together, with features of the given size."""
    values = gaussian_filter(rng.normal(size=(count, count)), 0.35 * size / width * count, mode="wrap")
    return values / values.std()

def ripples(rng, count, width, apart, turn):
    f = np.fft.fftfreq(count, width / count) * apart
    a = np.deg2rad(turn)
    along, across = np.cos(a) * f[:, None] + np.sin(a) * f, np.cos(a) * f - np.sin(a) * f[:, None]
    band = np.exp(-(((along - 1) / 0.17) ** 2) - (across / 0.30) ** 2)
    waves = np.fft.ifft2(band * np.exp(2j * np.pi * rng.random((count, count))))
    phase, strong, crest = np.angle(waves) / (2 * np.pi) % 1, np.abs(waves), 0.74
    profile = np.minimum(phase / crest, (1 - phase) / (1 - crest)) ** 1.3
    return profile * np.minimum(1.6 * strong / np.median(strong), 1)

def plates(rng, count, width, size):
    def spots(apart):
        n = round(width / apart)
        return ((np.stack(np.meshgrid(*2 * [np.arange(n)], indexing="ij"), -1) + 0.5 + rng.uniform(-0.45, 0.45, (n, n, 2))) * width / n).reshape(-1, 2) % width
    def bent(where, size, reach):
        return where + reach * np.stack([rough(rng, count, width, size) for _ in "xy"], -1).reshape(-1, 2)
    where = (np.stack(np.meshgrid(*2 * [np.arange(count)], indexing="ij"), -1).reshape(-1, 2) + 0.5) * width / count
    where = bent(bent(where, 1.5 * size, 0.10 * size), 0.25 * size, 0.011 * size) % width
    own, large = spots(size), spots(3.4 * size)
    piece = cKDTree(large, boxsize=width).query(own)[1]
    away, near = cKDTree(own, boxsize=width).query(where, k=5)
    apart = (own[near[:, 1:]] - own[near[:, :1]] + width / 2) % width - width / 2
    inside = (away[:, 1:] ** 2 - away[:, :1] ** 2) / 2 / np.linalg.norm(apart, axis=2)
    chance, first = rng.random(len(own)), piece[near[:, 1:]] != piece[near[:, :1]]
    half = (0.022 + 0.041 * first) * (0.55 + 0.9 * ((chance[near[:, 1:]] + chance[near[:, :1]]) % 1)) * size
    inside = (inside - half).min(1)
    off = (where - own[near[:, 0]] + width / 2) % width - width / 2
    lean, curl = rng.normal(0, 0.022, (len(own), 2)), rng.uniform(0.02, 0.09, len(own)) * size
    top = (off * lean[near[:, 0]]).sum(1) + curl[near[:, 0]] * np.exp(-inside.clip(0) / (0.13 * size))
    return [a.reshape(count, count) for a in (top, inside, rng.random(len(own))[near[:, 0]])]

def pebbles(rng, count, width, many):
    high, tone, rank = np.zeros((3, count, count))
    half = 0.5 * (0.009 + 0.036 * rng.random(many) ** 3.2)
    long, flat_, turn, mid = half * rng.uniform(1, 1.55, many), rng.uniform(0.5, 0.95, many), rng.uniform(0, 6.3, many), rng.uniform(0, width, (many, 2))
    step = width / count
    for k in range(many):
        r = int(long[k] / step) + 2
        i = np.arange(-r, r + 1)
        u, v = ((i + 0.5) * step)[:, None], ((i + 0.5) * step)[None]
        c, s = np.cos(turn[k]), np.sin(turn[k])
        q = ((c * u + s * v) / long[k]) ** 2 + ((c * v - s * u) / half[k]) ** 2
        h = half[k] * flat_[k] * np.sqrt((1 - q).clip(0)) 
        at = np.ix_((i + int(mid[k, 0] / step)) % count, (i + int(mid[k, 1] / step)) % count)
        over = h > high[at]
        high[at] = np.where(over, h, high[at]); tone[at] = np.where(over, rng.random(), tone[at]); rank[at] = np.where(over, k / many, rank[at])
    return high, tone, rank
rng = np.random.default_rng(3)
t=time.time(); r=ripples(rng,1024,5.12,1/14,206); print("ripples",time.time()-t)
t=time.time(); p=plates(rng,1024,5.12,0.135); print("plates",time.time()-t, [ (a.min(),a.max()) for a in p])
t=time.time(); q=pebbles(rng,1024,2.3,9000); print("pebbles",time.time()-t, [(a.min(),a.max()) for a in q])
def save(name,*c):
    im=Image.fromarray((np.dstack([a.T[::-1] for a in c]).clip(0,1)*255).astype(np.uint8).squeeze()); im.save(f"pics/{name}.png",optimize=True)
    import os; print(name, os.path.getsize(f"pics/{name}.png")/1e6)
save("t_ripples",r); save("t_plates",p[0]/0.03+0.4,p[1]/0.064+0.25,p[2]); save("t_pebbles",q[0]/0.024,q[1],q[2])
sol=np.clip((p[1]+0.003)/0.0046,0,1); save("t_plates_view",(0.3+p[0]/0.03*0.6+0.2*p[2])*sol)

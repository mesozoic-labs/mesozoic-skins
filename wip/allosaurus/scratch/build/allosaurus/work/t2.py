"""The mouth alone: heights as pictures and sections."""
import sys
from quick import *
import mouth, teeth
from PIL import Image
x, y, roof, floor = mouth.heights(); say(f"{roof.shape}")
def shade(z):
    gx, gy = np.gradient(z, x[1]-x[0], y[1]-y[0])
    n = np.stack([-gx, -gy, np.ones_like(z)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    l = np.array([0.45, -0.4, 0.8]); l /= np.linalg.norm(l)
    return np.clip(n @ l, 0, 1)
a = np.concatenate([shade(-roof)[::-1, ::-1], shade(-roof)[::-1]], 1)
b = np.concatenate([shade(floor)[::-1, ::-1], shade(floor)[::-1]], 1)
img = (255*np.concatenate([a, b], 1)).astype(np.uint8)
Image.fromarray(img).resize((img.shape[1]*3, int(img.shape[0]*4.5))).save(sys.argv[1])
m = mouth.mouth(); say("maps")
for at in (640, 626, 600, 555, 519, 460, 400, 340, 300, 270, 240, 200, 140, 80):
    i = np.abs(x - at).argmin(); j = np.arange(0, len(y), 8)
    print(at, 'roof', np.round(roof[i, j]).astype(int).tolist()); print('    floor', np.round(floor[i, j]).astype(int).tolist())

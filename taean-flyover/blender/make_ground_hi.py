"""Seamless high-res ground for the island: raw z18 mosaic region upscaled 4x and the AI
super-resolved island crop pasted in with a feathered mask, all graded identically."""
import sys, os, numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import prep
im, _ = prep.mosaic(18, 4)
RX, RY, RS = 650, 760, 1000                       # region in z18 mosaic px
base = im.crop((RX, RY, RX + RS, RY + RS)).resize((RS * 4, RS * 4), Image.LANCZOS)
base = np.asarray(base).astype(np.float32)
sr = Image.open(sys.argv[1] if len(sys.argv) > 1 else "build/sat_island_sr_raw.png").convert("RGB")
SX, SY, SS = 790, 880, 640
m = 24 * 4                                        # drop SR tile-edge margin
sr = np.asarray(sr).astype(np.float32)[m:-m, m:-m]
ox, oy = (SX - RX) * 4 + m, (SY - RY) * 4 + m
h, w = sr.shape[:2]
f = np.ones((h, w), np.float32); ramp = 160
for ax in (0, 1):
    i = np.arange(f.shape[ax]); e = np.clip(np.minimum(i, i[::-1]) / ramp, 0, 1)
    f *= (e[:, None] if ax == 0 else e[None, :])
f = f[..., None]
base[oy:oy + h, ox:ox + w] = base[oy:oy + h, ox:ox + w] * (1 - f) + sr * f
out = prep.grade(Image.fromarray(base.clip(0, 255).astype(np.uint8)))
out.save("build/ground_hi.jpg", quality=92)
print("region", RX, RY, RS, out.size)

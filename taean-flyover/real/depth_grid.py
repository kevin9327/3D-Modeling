"""Depth map -> float32 grid for the parallax mesh (one vertex per source pixel).
Foreground is dilated a little so depth edges stretch the background, not the subject."""
import numpy as np, cv2, sys
from PIL import Image
d = np.asarray(Image.open("build/real_depth.png")).astype(np.float32) / 65535
gw, gh = 866, 504
d = cv2.resize(d, (gw, gh), interpolation=cv2.INTER_AREA)
d = cv2.dilate(d, np.ones((3, 3), np.uint8))
d = cv2.GaussianBlur(d, (0, 0), 0.8)
d.astype("<f4").tofile("build/real_depth_grid.bin")
print(gw, gh, d.min(), d.max())

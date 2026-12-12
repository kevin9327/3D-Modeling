"""AI 4x super-resolution of the raw z18 satellite mosaic around the island."""
import numpy as np, torch, os
from PIL import Image
from transformers import AutoImageProcessor, Swin2SRForImageSuperResolution
torch.set_num_threads(os.cpu_count())
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import prep
im, o18 = prep.mosaic(18, 4)
X0, Y0, S = 790, 880, 640                    # island region in mosaic px
src = im.crop((X0, Y0, X0 + S, Y0 + S))
name = "caidas/swin2SR-realworld-sr-x4-64-bsrgan-psnr"
proc = AutoImageProcessor.from_pretrained(name); model = Swin2SRForImageSuperResolution.from_pretrained(name).eval()
T, O = 160, 16
out = np.zeros((S * 4, S * 4, 3), np.float32); ws = np.zeros((S * 4, S * 4, 1), np.float32)
pos = sorted(set(list(range(0, S - T + 1, T - O)) + [S - T]))
wy = np.minimum(np.arange(T * 4) + 1, np.arange(T * 4)[::-1] + 1).astype(np.float32)
w = np.minimum(np.minimum(wy[:, None], wy[None, :]), O * 4)[..., None]
for y in pos:
    for x in pos:
        with torch.no_grad():
            r = model(**proc(src.crop((x, y, x + T, y + T)), return_tensors="pt")).reconstruction[0]
        r = r.clamp(0, 1).permute(1, 2, 0).numpy()[:T * 4, :T * 4]
        out[y*4:(y+T)*4, x*4:(x+T)*4] += r * w; ws[y*4:(y+T)*4, x*4:(x+T)*4] += w
sr = Image.fromarray((out / ws * 255).clip(0, 255).astype(np.uint8))
sr.save("build/sat_island_sr_raw.png")
prep.grade(sr).save("build/sat_island_sr.jpg", quality=93)
print("region", X0, Y0, S, sr.size)

"""AI prep for the photoreal shot: 4x super-resolution (Swin2SR, real-world model) and
monocular depth (Depth Anything V2) of the real drone photo.

Usage: python3 real/ai_prep.py build/real_src.png
Outputs: build/real_sr.png, build/real_depth.png (16-bit, near = bright)
"""
import sys, os
import numpy as np, torch
from PIL import Image
from transformers import AutoImageProcessor, Swin2SRForImageSuperResolution, AutoModelForDepthEstimation

torch.set_num_threads(os.cpu_count())
src = Image.open(sys.argv[1]).convert("RGB")
out_dir = os.path.dirname(sys.argv[1])

# ---- super-resolution, tiled -------------------------------------------------
sr_name = "caidas/swin2SR-realworld-sr-x4-64-bsrgan-psnr"
proc = AutoImageProcessor.from_pretrained(sr_name)
model = Swin2SRForImageSuperResolution.from_pretrained(sr_name).eval()
T, O = 160, 16                                  # tile and overlap (input px)
W, H = src.size
out = np.zeros((H * 4, W * 4, 3), np.float32)
wsum = np.zeros((H * 4, W * 4, 1), np.float32)
ys = list(range(0, max(H - T, 0) + 1, T - O)) + ([H - T] if (H - T) % (T - O) else [])
xs = list(range(0, max(W - T, 0) + 1, T - O)) + ([W - T] if (W - T) % (T - O) else [])
for y in sorted(set(ys)):
    for x in sorted(set(xs)):
        tile = src.crop((x, y, x + T, y + T))
        with torch.no_grad():
            r = model(**proc(tile, return_tensors="pt")).reconstruction[0]
        r = r.clamp(0, 1).permute(1, 2, 0).numpy()[: T * 4, : T * 4]
        # feathered blend weights
        wy = np.minimum(np.arange(T * 4) + 1, np.arange(T * 4)[::-1] + 1).astype(np.float32)
        w = np.minimum(np.minimum(wy[:, None], wy[None, :]), O * 4)[..., None]
        out[y * 4:(y + T) * 4, x * 4:(x + T) * 4] += r * w
        wsum[y * 4:(y + T) * 4, x * 4:(x + T) * 4] += w
        print("sr tile", x, y, flush=True)
sr = Image.fromarray((out / wsum * 255).clip(0, 255).astype(np.uint8))
sr.save(os.path.join(out_dir, "real_sr.png"))

# ---- depth ---------------------------------------------------------------------
dname = "depth-anything/Depth-Anything-V2-Large-hf"
dproc = AutoImageProcessor.from_pretrained(dname)
dmodel = AutoModelForDepthEstimation.from_pretrained(dname).eval()
inp = src.resize((W * 2, H * 2), Image.BICUBIC)
with torch.no_grad():
    pred = dmodel(**dproc(inp, return_tensors="pt")).predicted_depth
d = torch.nn.functional.interpolate(pred[None], size=(H * 4, W * 4), mode="bicubic", align_corners=False)[0, 0].numpy()
d = (d - d.min()) / (d.max() - d.min())
Image.fromarray((d * 65535).astype(np.uint16)).save(os.path.join(out_dir, "real_depth.png"))
print("done", sr.size)

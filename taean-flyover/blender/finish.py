"""Blender frames -> final social video: upscale, camera-like grade, pension pins and titles.

python3 blender/finish.py <frames_dir> <pins.json> <out.mp4> <W> <H>
"""
import json, os, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

frames_dir, pins_path, out, W, H = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "node_modules/pretendard/dist/public/static/Pretendard-{}.otf")
pins = json.load(open(pins_path))
FPS = pins["fps"]
N = len([f for f in os.listdir(frames_dir) if f.endswith(".png")])
u = W / 1080 if H > W else H / 1080          # UI scale
f = lambda w, s: ImageFont.truetype(FONT.format(w), int(s * u))

def smooth(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def text_shadowed(layer, xy, text, font, fill=(255, 255, 255), anchor="mm", alpha=1.0, spacing=0):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text(xy, text, font=font, fill=(0, 0, 0, int(150 * alpha)), anchor=anchor)
    sh = sh.filter(ImageFilter.GaussianBlur(10 * u))
    layer.alpha_composite(sh)
    ImageDraw.Draw(layer).text(xy, text, font=font, fill=(*fill, int(255 * alpha)), anchor=anchor)

def pin(layer, x, y, name, hero, k):
    if k <= 0: return
    d = ImageDraw.Draw(layer)
    lift = 120 * u
    fnt = f("Bold" if hero else "SemiBold", 34 if hero else 30)
    tw = d.textlength(name, font=fnt)
    ph = 64 * u if hero else 58 * u
    pw = tw + 74 * u
    cy = y - lift * k
    x0, y0 = x - pw / 2, cy - ph
    a = int(255 * k)
    # stem + ground dot
    d.line([(x, cy), (x, y)], fill=(255, 255, 255, int(220 * k)), width=max(2, int(3 * u)))
    r = 7 * u
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a))
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 6 * u, x0 + pw, y0 + ph + 6 * u], radius=ph / 2, fill=(0, 0, 0, int(90 * k)))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12 * u)))
    bg = (236, 92, 66, int(240 * k)) if hero else (255, 255, 255, int(235 * k))
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=ph / 2, fill=bg)
    dc = (255, 255, 255, a) if hero else (236, 92, 66, a)
    rr = 9 * u
    d.ellipse([x0 + 26 * u - rr, y0 + ph / 2 - rr, x0 + 26 * u + rr, y0 + ph / 2 + rr], fill=dc)
    d.text((x0 + 46 * u, y0 + ph / 2), name, font=fnt, fill=(255, 255, 255, a) if hero else (30, 30, 30, a), anchor="lm")

ov_dir = os.path.join(os.path.dirname(out) or ".", "_overlay_" + os.path.basename(out))
os.makedirs(ov_dir, exist_ok=True)
names = [("하늬바람펜션", True, 0.0), ("바다향기펜션", False, 0.35), ("노을빛진산펜션", False, 0.7)]
for i in range(1, N + 1):
    t = (i - 1) / FPS
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # opening title
    ki = smooth(0.3, 1.2, t) * (1 - smooth(3.0, 3.8, t))
    if ki > 0:
        ty = H * (0.17 if H > W else 0.2)
        text_shadowed(layer, (W / 2, ty - 70 * u), "T A E A N   ·   W E S T   S E A", f("SemiBold", 24), alpha=ki)
        text_shadowed(layer, (W / 2, ty + 10 * u), "태안 진산", f("ExtraBold", 110), alpha=ki)
        text_shadowed(layer, (W / 2, ty + 95 * u), "서해 갯벌 앞 바닷가 펜션마을", f("Regular", 32), alpha=ki)
    # pins
    fr = pins["frames"].get(str(i)) or pins["frames"].get(i)
    for name, hero, delay in names:
        x, y, z = fr[name]
        if z <= 0 or not (0.06 < x < 0.94) or not (0.12 < y < 0.95): continue
        edge = min(1, (min(x, 1 - x) - 0.06) / 0.06)
        k = smooth(4.2 + delay, 5.0 + delay, t) * edge
        pin(layer, x * W, y * H, name, hero, k)
    # closing lower-third
    ko = smooth(7.2, 8.2, t)
    if ko > 0:
        by = H * (0.83 if H > W else 0.8)
        text_shadowed(layer, (W / 2, by - 60 * u), "J I N S A N   S E A S I D E", f("SemiBold", 22), alpha=ko)
        text_shadowed(layer, (W / 2, by), "하늬바람 · 바다향기 · 노을빛진산", f("Bold", 46), alpha=ko)
        text_shadowed(layer, (W / 2, by + 58 * u), "충남 태안군 남면 몽산리 469-17 (진산2길 195)", f("Regular", 28), alpha=ko)
    layer.save(os.path.join(ov_dir, f"o{i:04d}.png"))

grade = ("scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6,"
         "eq=contrast=1.05:saturation=1.08:gamma=0.98,"
         "rgbashift=rh=-1:bh=1,vignette=PI/6,noise=alls=4:allf=t").format(W=W, H=H)
cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(frames_dir, "f%04d.png"),
       "-framerate", str(FPS), "-i", os.path.join(ov_dir, "o%04d.png"),
       "-filter_complex", f"[0:v]{grade}[bg];[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]",
       "-map", "[v]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "14M", "-bufsize", "28M",
       "-movflags", "+faststart", out]
subprocess.run(cmd, check=True)
print("done", out)

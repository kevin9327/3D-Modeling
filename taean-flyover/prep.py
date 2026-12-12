"""Download satellite tiles around 하늬바람펜션 (충남 태안군 남면 몽산리 469-17) and
prepare ground textures + scene metadata for the Three.js flyover.

Usage: python3 prep.py
Outputs into build/: ground_z18.jpg, ground_z17.jpg, scene_data.json
"""
import json, math, os, urllib.request, concurrent.futures as cf
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
CENTER = (36.7016, 126.2706)          # lat, lon of the island
TILE_URL = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"


def tile_xy(lat, lon, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def mosaic(z, r):
    cx, cy = (int(v) for v in tile_xy(*CENTER, z))
    d = os.path.join(BUILD, "tiles", str(z))
    os.makedirs(d, exist_ok=True)

    def get(xy):
        x, y = xy
        p = os.path.join(d, f"{x}_{y}.jpg")
        if not os.path.exists(p):
            urllib.request.urlretrieve(TILE_URL.format(z=z, x=x, y=y), p)
        return p

    xs, ys = range(cx - r, cx + r + 1), range(cy - r, cy + r + 1)
    with cf.ThreadPoolExecutor(8) as ex:
        list(ex.map(get, [(x, y) for y in ys for x in xs]))
    size = len(xs) * 256
    im = Image.new("RGB", (size, size))
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            im.paste(Image.open(os.path.join(d, f"{x}_{y}.jpg")).convert("RGB"), (i * 256, j * 256))
    # global pixel origin of this mosaic at zoom z
    return im, ((cx - r) * 256, (cy - r) * 256)


def grade(im, up=1):
    """Brighten / warm the rather dark, green-cast imagery a bit."""
    if up != 1:
        im = im.resize((im.width * up, im.height * up), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    a = np.asarray(im).astype(np.float32) / 255
    a = np.clip(a * np.array([1.10, 1.02, 1.00]), 0, 1)       # reduce green cast
    a = a ** 0.85                                               # lift shadows
    im = Image.fromarray((a * 255).astype(np.uint8))
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.18)
    return im


def context_buildings(im18, island_box):
    """Find strongly coloured (blue / red / orange) roofs outside the island so the
    surrounding farm buildings also get a little 3D volume."""
    import cv2
    a = np.asarray(im18).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    blue = (b > r + 45) & (b > g + 10) & (b > 110)
    red = (r > g + 55) & (r > b + 45) & (r > 120)
    white = (r > 200) & (g > 200) & (b > 200)
    out = []
    for mask, kind in ((blue, "blue"), (red, "red"), (white, "white")):
        m = mask.astype(np.uint8) * 255
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        n, lab, stats, cent = cv2.connectedComponentsWithStats(m)
        for i in range(1, n):
            area = stats[i, cv2.CC_STAT_AREA]
            if not (25 <= area <= 3000):
                continue
            ys, xs = np.nonzero(lab == i)
            cx, cy = cent[i]
            x0, y0, x1, y1 = island_box
            if x0 <= cx <= x1 and y0 <= cy <= y1:
                continue
            pts = np.stack([xs, ys], 1).astype(np.float32)
            (rx, ry), (w, h), ang = cv2.minAreaRect(pts)
            if min(w, h) < 4 or max(w, h) / max(min(w, h), 1) > 8:
                continue
            col = a[ys, xs].mean(0).astype(int).tolist()
            out.append(dict(px=float(rx), py=float(ry), w=float(w), h=float(h), ang=float(ang),
                            kind=kind, color=col))
    return out


def water_mask(im, blur, min_area, x_limit):
    """Rough sea / pond mask from colour. Components must be big and lie west of
    x_limit (fraction of width) - the dark rice paddies to the east are excluded."""
    import cv2
    a = cv2.GaussianBlur(np.asarray(im).astype(np.float32), (0, 0), blur)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = (r + g + b) / 3
    h = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2HSV)[..., 0].astype(np.float32) * 2
    m = ((lum < 125) & (b > r + 5) & (h > 125) & (h < 200)).astype(np.uint8) * 255
    k = max(3, int(blur * 3))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    n, lab, st, cent = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > min_area and cent[i][0] < x_limit * m.shape[1]:
            keep[lab == i] = 255
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((k * 2, k * 2), np.uint8))
    return cv2.GaussianBlur(keep, (0, 0), blur)


def main():
    os.makedirs(BUILD, exist_ok=True)
    im18, o18 = mosaic(18, 4)
    im17, o17 = mosaic(17, 5)
    grade(im18, up=2).save(os.path.join(BUILD, "ground_z18.jpg"), quality=93)
    grade(im17).save(os.path.join(BUILD, "ground_z17.jpg"), quality=90)

    # combined water mask over the z17 extent (z18 detail pasted in the middle)
    m17 = water_mask(im17, 2, 20000, 0.62)
    m18 = water_mask(im18, 2, 6000, 0.76)
    big = Image.fromarray(m17).resize((im17.width * 2, im17.height * 2), Image.BILINEAR)
    off = (o18[0] - o17[0] * 2, o18[1] - o17[1] * 2)
    # feather the pasted z18 mask into the z17 one
    f = np.ones(m18.shape, np.float32)
    ramp = 120
    for ax in (0, 1):
        idx = np.arange(m18.shape[ax])
        e = np.minimum(idx, idx[::-1]) / ramp
        e = np.clip(e, 0, 1)
        f *= e[:, None] if ax == 0 else e[None, :]
    region = np.asarray(big.crop((off[0], off[1], off[0] + m18.shape[1], off[1] + m18.shape[0]))).astype(np.float32)
    mixed = region * (1 - f) + m18.astype(np.float32) * f
    big.paste(Image.fromarray(mixed.astype(np.uint8)), off)
    big.resize((4096, 4096), Image.BILINEAR).save(os.path.join(BUILD, "water_mask.png"))

    lat = CENTER[0]
    m_per_px18 = 156543.03392 * math.cos(math.radians(lat)) / 2 ** 18
    island_box = (960, 1060, 1210, 1380)
    data = dict(
        m_per_px18=m_per_px18,
        origin18=o18,                      # global z18 px of the z18 mosaic top-left
        size18=im18.width,
        origin17_in18=[o17[0] * 2, o17[1] * 2],
        size17_in18=im17.width * 2,
        context=context_buildings(im18, island_box),
    )

    def ll_to_px(la, lo):
        x, y = tile_xy(la, lo, 18)
        return [x * 256 - o18[0], y * 256 - o18[1]]

    data["poi"] = {
        "하늬바람펜션": ll_to_px(36.7018169, 126.2705562),
        "노을빛진산펜션": ll_to_px(36.7011580, 126.2705000),
    }
    with open(os.path.join(BUILD, "scene_data.json"), "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("context buildings:", len(data["context"]), "poi:", data["poi"])


if __name__ == "__main__":
    main()

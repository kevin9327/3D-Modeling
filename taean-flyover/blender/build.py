"""Photoreal Blender (Cycles) scene of the Jinsan pension island, Taean.

python3 blender/build.py --w 1080 --h 1920 --out build/bl_9x16 [--samples 24] [--frames 1-240|f1,f2] [--save scene.blend]

Ground  : Esri satellite imagery (AI-upscaled island crop) with wet/reflective sea + tidal flat
Build.  : white-walled, brown-shingle pension buildings traced from satellite + the real aerial photo
Light   : physical sky (multiple scattering) with a late-afternoon sun over the West Sea
Camera  : 10 s drone move from the east, ending near the viewpoint of the real drone photo
"""
import argparse, json, math, os, random, sys
import bpy, bmesh
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
B = lambda *p: os.path.join(ROOT, "build", *p)

ap = argparse.ArgumentParser()
ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920)
ap.add_argument("--out", default=B("bl")); ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--frames", default="1-240"); ap.add_argument("--save", default="")
ap.add_argument("--fps", type=int, default=24); ap.add_argument("--sky", type=float, default=0.07); ap.add_argument("--pins", default="")
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

data = json.load(open(B("scene_data.json")))
M = data["m_per_px18"]
ORIGIN = (1110, 1215)
def P(px, py):          # mosaic px -> Blender (x east, y north)
    return ((px - ORIGIN[0]) * M, -(py - ORIGIN[1]) * M)

random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# --------------------------------------------------------------------------- materials
def node_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return m, nt, out

def principled(name, color, rough=0.6, metal=0.0, coat=0.0, bump=0.0, noise_scale=8.0, color_var=0.0):
    m, nt, out = node_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Coat Weight"].default_value = coat
    if bump or color_var:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = noise_scale; nz.inputs["Detail"].default_value = 6
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        if bump:
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
            nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        if color_var:
            mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = color_var
            mix.inputs["A"].default_value = (*color, 1)
            nt.links.new(nz.outputs["Color"], mix.inputs["B"]); nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m

def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)

def shingle_mat(name, base):
    m, nt, out = node_mat(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = 0.62
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 3.2; br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Color1"].default_value = (*base, 1)
    br.inputs["Color2"].default_value = (*[c * 0.78 for c in base], 1)
    br.inputs["Mortar"].default_value = (*[c * 0.45 for c in base], 1)
    br.offset = 0.5; br.squash = 1.0
    nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(br.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m

MAT = {
    "wall": principled("wall", srgb("#e8e5dd"), 0.85, bump=0.05, noise_scale=30, color_var=0.06),
    "wall_cream": principled("wall_cream", srgb("#e3dccd"), 0.85, bump=0.05, noise_scale=30, color_var=0.06),
    "trim": principled("trim", srgb("#f4f2ee"), 0.5),
    "glass": principled("glass", srgb("#18222a"), 0.04, coat=0.6),
    "frame": principled("frame", srgb("#3a3532"), 0.5),
    "deck": principled("deck", srgb("#7a5a40"), 0.8, bump=0.1, noise_scale=60),
    "slab": principled("slab", srgb("#a9a499"), 0.95, bump=0.1, noise_scale=20),
    "bark": principled("bark", srgb("#4a3a2c"), 0.9, bump=0.3, noise_scale=40),
    "metal_blue": principled("metal_blue", srgb("#3b6fb8"), 0.35, metal=0.6, bump=0.05, noise_scale=4),
    "rail": principled("rail", srgb("#f1f1ee"), 0.4),
}
ROOFS = {k: shingle_mat("roof_" + k, srgb(v)) for k, v in
         {"brown": "#5b3f31", "darkbrown": "#4a3429", "gray": "#5d6166", "charcoal": "#3f4348", "red": "#8e3d2c"}.items()}

def leaf_mat():
    m, nt, out = node_mat("leaves")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.inputs["Roughness"].default_value = 0.75
    bs.inputs["Subsurface Weight"].default_value = 0.15
    info = nt.nodes.new("ShaderNodeObjectInfo")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp; cr.elements[0].color = (*srgb("#1f3318"), 1); cr.elements[1].color = (*srgb("#58703a"), 1)
    e = cr.elements.new(0.5); e.color = (*srgb("#34502a"), 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.5; nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"
    nt.links.new(nz.outputs["Fac"], add.inputs[0]); add.inputs[1].default_value = 0.7
    nt.links.new(info.outputs["Random"], add.inputs[2])
    sc = nt.nodes.new("ShaderNodeMath"); sc.operation = "MULTIPLY"; sc.inputs[1].default_value = 0.62
    nt.links.new(add.outputs[0], sc.inputs[0]); nt.links.new(sc.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(ramp.outputs["Color"], bs.inputs["Subsurface Radius"]) if False else None
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 40
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8
    nt.links.new(vor.outputs["Distance"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m
MAT["leaves"] = leaf_mat()

def car_mats():
    out = []
    for h in ["#f2f2f0", "#f5f5f3", "#d9dadc", "#2a2c2f", "#121314", "#8b8f94", "#5d6168", "#1f2a3d", "#7a1f22"]:
        out.append(principled("paint" + h, srgb(h), 0.25, metal=0.4, coat=1.0))
    return out
CAR_PAINTS = car_mats()

# --------------------------------------------------------------------------- ground
def img(path, srgb_space=True):
    im = bpy.data.images.load(path)
    if not srgb_space: im.colorspace_settings.name = "Non-Color"
    return im

mask_img = img(B("water_mask.png"), False)
SKY_NODES = []
o17 = (data["origin17_in18"][0] - data["origin18"][0], data["origin17_in18"][1] - data["origin18"][1])
EXT = data["size17_in18"] * M
EX0, EY_TOP = P(o17[0], o17[1])          # NW corner of the z17 extent

def ground_mat(name, image_path, fade=False):
    m, nt, out = node_mat(name)
    L = nt.links
    if image_path:
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img(image_path); tex.interpolation = "Cubic"
        tex.extension = "EXTEND"
    else:   # plain colour (open sea beyond the imagery)
        tex = nt.nodes.new("ShaderNodeRGB"); tex.outputs[0].default_value = (*srgb("#3e5a5c"), 1)
    # world-space mask lookup
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY_ADD"
    L.new(sep.outputs["X"], mu.inputs[0]); mu.inputs[1].default_value = 1 / EXT; mu.inputs[2].default_value = -EX0 / EXT
    mv = nt.nodes.new("ShaderNodeMath"); mv.operation = "MULTIPLY_ADD"
    L.new(sep.outputs["Y"], mv.inputs[0]); mv.inputs[1].default_value = 1 / EXT; mv.inputs[2].default_value = 1 - EY_TOP / EXT
    cmb = nt.nodes.new("ShaderNodeCombineXYZ"); L.new(mu.outputs[0], cmb.inputs["X"]); L.new(mv.outputs[0], cmb.inputs["Y"])
    mt = nt.nodes.new("ShaderNodeTexImage"); mt.image = mask_img; mt.extension = "EXTEND"
    L.new(cmb.outputs[0], mt.inputs["Vector"])
    # wet surface: low roughness + fine ripple bump where the mask says water / tidal flat
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    land = nt.nodes.new("ShaderNodeMath"); land.operation = "SUBTRACT"; land.inputs[0].default_value = 1
    L.new(mt.outputs["Color"], land.inputs[1])
    dn = nt.nodes.new("ShaderNodeTexNoise"); dn.inputs["Scale"].default_value = 2.2; dn.inputs["Detail"].default_value = 12
    dn.inputs["Roughness"].default_value = 0.7
    L.new(geo.outputs["Position"], dn.inputs["Vector"])
    dr = nt.nodes.new("ShaderNodeMapRange"); dr.inputs["To Min"].default_value = 0.72; dr.inputs["To Max"].default_value = 1.28
    L.new(dn.outputs["Fac"], dr.inputs["Value"])
    dmix = nt.nodes.new("ShaderNodeMix"); dmix.data_type = "RGBA"; dmix.blend_type = "MULTIPLY"
    df = nt.nodes.new("ShaderNodeMath"); df.operation = "MULTIPLY"; df.inputs[1].default_value = 0.85
    L.new(land.outputs[0], df.inputs[0]); L.new(df.outputs[0], dmix.inputs["Factor"])
    L.new(tex.outputs["Color"], dmix.inputs["A"]); L.new(dr.outputs["Result"], dmix.inputs["B"])
    L.new(dmix.outputs["Result"], bs.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.92; rr.inputs["To Max"].default_value = 0.07
    L.new(mt.outputs["Color"], rr.inputs["Value"]); L.new(rr.outputs["Result"], bs.inputs["Roughness"])
    sp = nt.nodes.new("ShaderNodeMapRange"); sp.inputs["To Min"].default_value = 0.2; sp.inputs["To Max"].default_value = 0.65
    L.new(mt.outputs["Color"], sp.inputs["Value"]); L.new(sp.outputs["Result"], bs.inputs["Specular IOR Level"])
    cw = nt.nodes.new("ShaderNodeMath"); cw.operation = "MULTIPLY"; cw.inputs[1].default_value = 0.9
    L.new(mt.outputs["Color"], cw.inputs[0]); L.new(cw.outputs[0], bs.inputs["Coat Weight"])
    bs.inputs["Coat Roughness"].default_value = 0.035
    wn = nt.nodes.new("ShaderNodeTexWave"); wn.wave_type = "BANDS"; wn.inputs["Scale"].default_value = 0.35
    wn.inputs["Distortion"].default_value = 9; wn.inputs["Detail"].default_value = 6
    L.new(geo.outputs["Position"], wn.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.2; nz.inputs["Detail"].default_value = 10
    L.new(geo.outputs["Position"], nz.inputs["Vector"])
    hm = nt.nodes.new("ShaderNodeMath"); hm.operation = "ADD"; L.new(wn.outputs["Fac"], hm.inputs[0]); L.new(nz.outputs["Fac"], hm.inputs[1])
    hm2 = nt.nodes.new("ShaderNodeMath"); hm2.operation = "MULTIPLY_ADD"; L.new(dn.outputs["Fac"], hm2.inputs[0]); L.new(land.outputs[0], hm2.inputs[1]); L.new(hm.outputs[0], hm2.inputs[2])
    hm = hm2
    bstr = nt.nodes.new("ShaderNodeMath"); bstr.operation = "MULTIPLY_ADD"; bstr.inputs[1].default_value = -0.04; bstr.inputs[2].default_value = 0.1
    L.new(mt.outputs["Color"], bstr.inputs[0])
    bp = nt.nodes.new("ShaderNodeBump"); L.new(bstr.outputs[0], bp.inputs["Strength"]); L.new(hm.outputs[0], bp.inputs["Height"])
    L.new(bp.outputs["Normal"], bs.inputs["Normal"])
    # aerial perspective: blend to haze with view distance
    cam = nt.nodes.new("ShaderNodeCameraData")
    fog = nt.nodes.new("ShaderNodeMath"); fog.operation = "MULTIPLY"; fog.inputs[1].default_value = -1 / 2600
    L.new(cam.outputs["View Distance"], fog.inputs[0])
    ex = nt.nodes.new("ShaderNodeMath"); ex.operation = "EXPONENT"; L.new(fog.outputs[0], ex.inputs[0])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; L.new(ex.outputs[0], inv.inputs[1])
    haze = nt.nodes.new("ShaderNodeEmission"); haze.inputs["Strength"].default_value = args.sky
    lp = nt.nodes.new("ShaderNodeNewGeometry")
    sv = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(lp.outputs["Incoming"], sv.inputs[0])
    nx = nt.nodes.new("ShaderNodeMath"); nx.operation = "MULTIPLY"; nx.inputs[1].default_value = -1; L.new(sv.outputs["X"], nx.inputs[0])
    ny = nt.nodes.new("ShaderNodeMath"); ny.operation = "MULTIPLY"; ny.inputs[1].default_value = -1; L.new(sv.outputs["Y"], ny.inputs[0])
    hv = nt.nodes.new("ShaderNodeCombineXYZ"); L.new(nx.outputs[0], hv.inputs["X"]); L.new(ny.outputs[0], hv.inputs["Y"]); hv.inputs["Z"].default_value = 0.0
    hs = nt.nodes.new("ShaderNodeTexSky"); SKY_NODES.append(hs); hs.sky_type = "MULTIPLE_SCATTERING"; L.new(hv.outputs[0], hs.inputs[0])
    L.new(hs.outputs["Color"], haze.inputs["Color"])
    mix = nt.nodes.new("ShaderNodeMixShader"); L.new(inv.outputs[0], mix.inputs["Fac"])
    L.new(bs.outputs["BSDF"], mix.inputs[1]); L.new(haze.outputs["Emission"], mix.inputs[2])
    shader = mix
    if fade:   # soft square edge so the detailed crop blends into the coarser layer
        tcd = nt.nodes.new("ShaderNodeTexCoord")
        gs = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(tcd.outputs["UV"], gs.inputs[0])
        def edge(sock):
            a = nt.nodes.new("ShaderNodeMath"); a.operation = "PINGPONG"; a.inputs[1].default_value = 0.5
            L.new(sock, a.inputs[0])
            b = nt.nodes.new("ShaderNodeMapRange"); b.inputs["From Min"].default_value = 0.0; b.inputs["From Max"].default_value = 0.08
            L.new(a.outputs[0], b.inputs["Value"]); return b
        ex_, ey_ = edge(gs.outputs["X"]), edge(gs.outputs["Y"])
        mn = nt.nodes.new("ShaderNodeMath"); mn.operation = "MINIMUM"; L.new(ex_.outputs[0], mn.inputs[0]); L.new(ey_.outputs[0], mn.inputs[1])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader"); L.new(mn.outputs[0], mx.inputs["Fac"])
        L.new(tr.outputs["BSDF"], mx.inputs[1]); L.new(mix.outputs["Shader"], mx.inputs[2]); shader = mx
    L.new(shader.outputs[0], out.inputs["Surface"])
    return m

def ground_plane(name, mat, x0, y0, size_px, z):
    s = size_px * M
    cx, cy = P(x0 + size_px / 2, y0 + size_px / 2)
    bpy.ops.mesh.primitive_plane_add(size=s, location=(cx, cy, z))
    o = bpy.context.object; o.name = name; o.data.materials.append(mat)
    return o

ground_plane("G17", ground_mat("g17", B("ground_z17.jpg")), o17[0], o17[1], data["size17_in18"], -0.3)
ground_plane("G18", ground_mat("g18", B("ground_z18.jpg"), fade=True), 0, 0, data["size18"], -0.15)
ground_plane("GHI", ground_mat("ghi", B("ground_hi.jpg"), fade=True), 650, 760, 1000, 0.0)
# open sea beyond the imagery
bpy.ops.mesh.primitive_plane_add(size=60000, location=(0, 0, -0.6))
sea = bpy.context.object; sea.name = "SeaFar"
seam = ground_mat("sea_far", None); sea.data.materials.append(seam)

# --------------------------------------------------------------------------- buildings
def add_box(bm, c, s, mat_i, rot=0.0):
    r = bmesh.ops.create_cube(bm, size=1.0)
    vs = r["verts"]
    bmesh.ops.scale(bm, vec=Vector(s), verts=vs)
    if rot: bmesh.ops.rotate(bm, cent=Vector((0, 0, 0)), matrix=Euler((rot, 0, 0)).to_matrix(), verts=vs)
    bmesh.ops.translate(bm, vec=Vector(c), verts=vs)
    for f in {f for v in vs for f in v.link_faces}: f.material_index = mat_i

def make_building(name, b):
    """Two-storey pension block: walls with windows/doors, balcony deck, gable roof with overhang."""
    w, d, fl = b["w"], b["d"], b["fl"]
    fh = 3.0; h = fl * fh + 0.3
    mats = [MAT[b.get("wallmat", "wall")], MAT["glass"], MAT["frame"], MAT["trim"], MAT["deck"], MAT["rail"], MAT["slab"]]
    bm = bmesh.new()
    add_box(bm, (0, 0, h / 2), (w, d, h), 0)
    add_box(bm, (0, 0, 0.12), (w + 1.4, d + 1.4, 0.24), 6)
    nwin = max(2, int(w / 3.2))
    for f in range(fl):
        z = f * fh + 1.55
        for side in (-1, 1):
            for i in range(nwin):
                x = -w / 2 + (i + 0.5) * w / nwin
                ww = 1.5 if (i + f) % 3 else 2.2
                add_box(bm, (x, side * (d / 2 + 0.02), z), (ww + 0.16, 0.06, 1.46), 2)
                add_box(bm, (x, side * (d / 2 + 0.05), z), (ww, 0.04, 1.3), 1)
        for side in (-1, 1):
            add_box(bm, (side * (w / 2 + 0.02), 0, z), (0.06, 1.3, 1.36), 2)
            add_box(bm, (side * (w / 2 + 0.05), 0, z), (0.04, 1.14, 1.2), 1)
        add_box(bm, (0, 0, f * fh + 0.02), (w + 0.04, d + 0.04, 0.12), 3)
    if fl >= 2 and not b.get("noDeck"):
        add_box(bm, (0, -(d / 2 + 0.8), fh + 0.05), (w * 0.82, 1.6, 0.18), 4)
        add_box(bm, (0, -(d / 2 + 1.58), fh + 0.6), (w * 0.82, 0.05, 0.95), 5)
        for k in range(int(w * 0.82 / 1.6) + 1):
            add_box(bm, (-w * 0.41 + k * 1.6, -(d / 2 + 1.58), fh / 2), (0.14, 0.14, fh), 5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m_ in mats: me.materials.append(m_)
    body = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(body)

    # roof: two shingled slabs + gable walls
    pitch = math.atan(b.get("pitch", 0.62)) ; over = 0.55; th = 0.2
    run = d / 2 + over; slope_len = run / math.cos(pitch); rise = (d / 2) * math.tan(pitch)
    bm = bmesh.new()
    for side in (-1, 1):
        r = bmesh.ops.create_cube(bm, size=1.0); vs = r["verts"]
        bmesh.ops.scale(bm, vec=Vector((w + 2 * over, slope_len, th)), verts=vs)
        bmesh.ops.rotate(bm, cent=Vector((0, 0, 0)), matrix=Euler((-side * pitch, 0, 0)).to_matrix(), verts=vs)
        mid = run / 2
        bmesh.ops.translate(bm, vec=Vector((0, side * mid, h + rise - mid * math.tan(pitch) + th / 2)), verts=vs)
    me = bpy.data.meshes.new(name + "_roof"); bm.to_mesh(me); bm.free()
    # UVs in metres along the slope for the shingle pattern
    me.uv_layers.new(name="UV")
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            me.uv_layers[0].data[li].uv = (v.x / 1.0, (abs(v.y) / math.cos(pitch) + v.z * 0.0) / 1.0)
    me.materials.append(ROOFS[b.get("roof", "brown")])
    roof = bpy.data.objects.new(name + "_roof", me); bpy.context.collection.objects.link(roof)
    # gable triangles
    bm = bmesh.new()
    for sx in (-1, 1):
        x = sx * w / 2
        vs = [bm.verts.new((x, -d / 2, h)), bm.verts.new((x, d / 2, h)), bm.verts.new((x, 0, h + rise))]
        bm.faces.new(vs if sx > 0 else vs[::-1])
    me = bpy.data.meshes.new(name + "_gable"); bm.to_mesh(me); bm.free(); me.materials.append(mats[0])
    gab = bpy.data.objects.new(name + "_gable", me); bpy.context.collection.objects.link(gab)

    x, y = b["xy"] if "xy" in b else P(b["px"], b["py"])
    for o in (body, roof, gab):
        o.location = (x, y, 0); o.rotation_euler = (0, 0, math.radians(b["ang"]))
    return h + rise

NE, NW = 44, -46
BUILDINGS = [
    dict(px=1076, py=1100, w=6.5, d=4.5, ang=NW, fl=1, roof="red"),
    dict(px=1085, py=1109, w=6.5, d=4.5, ang=NW, fl=1, roof="red"),
    dict(px=1112, py=1117, w=13, d=9, ang=NW, fl=2, roof="darkbrown", gables=2),
    dict(px=1131, py=1141, w=11, d=8, ang=NW, fl=2, roof="gray"),
    dict(px=1168, py=1166, w=9, d=6, ang=NW, fl=1, roof="gray", noDeck=True),
    dict(px=1183, py=1178, w=9, d=6, ang=NW, fl=1, roof="charcoal", noDeck=True),
    dict(px=1133, py=1192, w=18, d=9, ang=NE, fl=2, roof="brown", gables=4),  # 하늬바람펜션
    dict(px=1153, py=1204, w=8, d=7.5, ang=NE, fl=2, roof="brown"),
    dict(px=1111, py=1223, w=11, d=8, ang=NE, fl=2, roof="brown", gables=2),
    dict(px=1096, py=1237, w=11, d=8, ang=NE, fl=2, roof="darkbrown", gables=2),
    dict(px=997, py=1283, w=22, d=11, ang=-15, fl=2, roof="gray", wallmat="wall_cream"),   # 바다향기펜션
    dict(px=1022, py=1274, w=7, d=6, ang=-15, fl=1, roof="charcoal", noDeck=True),
    dict(px=1100, py=1300, w=12, d=9, ang=NE, fl=2, roof="brown"),
    dict(px=1135, py=1313, w=10, d=8, ang=NE, fl=2, roof="charcoal"),
    dict(px=1146, py=1338, w=13, d=9, ang=NE, fl=3, roof="brown"),            # 노을빛진산펜션
]
for i, b in enumerate(BUILDINGS):
    if b.get("gables"):
        b["noDeck"] = True
    make_building(f"bld{i:02d}", b)
    # cross gables: small perpendicular gabled bays on the front facade
    n = b.get("gables", 0)
    if n:
        cx, cy = P(b["px"], b["py"]); a = math.radians(b["ang"])
        ext = 1.3; cw = b["d"] / 2 + ext; cd = min(3.6, b["w"] / n * 0.62)
        for k in range(n):
            u = -b["w"] / 2 + (k + 0.5) * b["w"] / n
            lx, ly = u, -(b["d"] / 2 + ext) / 2 - 0.2
            gx = cx + lx * math.cos(a) - ly * math.sin(a); gy = cy + lx * math.sin(a) + ly * math.cos(a)
            make_building(f"bld{i:02d}_g{k}", dict(xy=(gx, gy), w=cw, d=cd, ang=b["ang"] + 90, fl=b["fl"],
                          roof=b.get("roof", "brown"), wallmat=b.get("wallmat", "wall"), noDeck=True, pitch=0.85))
# blue metal shed
x, y = P(1081, 1344)
bpy.ops.mesh.primitive_cube_add(location=(x, y, 2.2), rotation=(0, 0, math.radians(-20)))
shed = bpy.context.object; shed.scale = (7.5, 4.5, 2.2); shed.data.materials.append(MAT["metal_blue"])

# coloured farm roofs around (auto-detected): simple boxes
for i, c in enumerate(data["context"]):
    w, d = c["w"] * M, c["h"] * M
    if c["kind"] == "white" and w * d < 30: continue
    x, y = P(c["px"], c["py"]); hgt = 3.2 if c["kind"] == "white" else 4.5
    bpy.ops.mesh.primitive_cube_add(location=(x, y, hgt / 2), rotation=(0, 0, math.radians(c["ang"])))
    o = bpy.context.object; o.scale = (w / 2, d / 2, hgt / 2)
    col = tuple(((v / 255 + 0.055) / 1.055) ** 2.4 for v in c["color"])
    o.data.materials.append(principled(f"farm{i}", col, 0.5, metal=0.3))

# --------------------------------------------------------------------------- trees
def make_tree_proto(name, kind, seed):
    rnd = random.Random(seed)
    col = bpy.data.collections.new(name)
    bpy.ops.mesh.primitive_cylinder_add(vertices=7, radius=0.22, depth=1, location=(0, 0, 0.5))
    tr = bpy.context.object; tr.name = name + "_trunk"; tr.data.materials.append(MAT["bark"])
    lumps = []
    n = 24 if kind == "broad" else 8
    for i in range(n):
        if kind == "broad":
            a_ = rnd.uniform(0, 6.283); rr_ = math.sqrt(rnd.random()) * 1.9
            r = rnd.uniform(0.65, 1.15); p = (math.cos(a_) * rr_, math.sin(a_) * rr_, rnd.uniform(1.9, 3.9) - rr_ * 0.35)
        else:
            t = i / (n - 1); r = (1 - t) * 1.6 + 0.5; p = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 1.3 + t * 3.8)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=p)
        o = bpy.context.object
        o.scale = (1, 1, 0.8 if kind == "broad" else 0.55)
        lumps.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in lumps: o.select_set(True)
    bpy.context.view_layer.objects.active = lumps[0]
    bpy.ops.object.join()
    crown = bpy.context.object; crown.name = name + "_crown"
    tex = bpy.data.textures.new(name + "_disp", "VORONOI"); tex.noise_scale = 0.32
    dm = crown.modifiers.new("disp", "DISPLACE"); dm.texture = tex; dm.strength = 0.42; dm.mid_level = 0.5
    tex2 = bpy.data.textures.new(name + "_disp2", "CLOUDS"); tex2.noise_scale = 0.25
    dm2 = crown.modifiers.new("disp2", "DISPLACE"); dm2.texture = tex2; dm2.strength = 0.25
    bpy.ops.object.modifier_apply(modifier="disp"); bpy.ops.object.modifier_apply(modifier="disp2")
    crown.data.materials.append(MAT["leaves"])
    bpy.ops.object.shade_smooth()
    tr.scale = (1, 1, 2.2 if kind == "broad" else 1.6)
    for o in (tr, crown):
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o)
    return col

protos = [make_tree_proto(f"tree{i}", "broad", i) for i in range(4)] + [make_tree_proto(f"pine{i}", "pine", 50 + i) for i in range(2)]
inst_col = bpy.data.collections.new("TreeInstances"); scene.collection.children.link(inst_col)
def place_tree(x, y, kind="broad", s=None):
    pr = protos[random.randrange(0, 4)] if kind == "broad" else protos[4 + random.randrange(0, 2)]
    e = bpy.data.objects.new("t", None); e.instance_type = "COLLECTION"; e.instance_collection = pr
    s = s or random.uniform(0.85, 1.35)
    e.location = (x, y, 0); e.rotation_euler = (0, 0, random.uniform(0, 6.28)); e.scale = (s, s, s * random.uniform(0.9, 1.15))
    inst_col.objects.link(e)

TREE_CLUSTERS = [
    [1060, 1125, 5], [1050, 1110, 3], [1036, 1162, 4], [1032, 1185, 3], [1055, 1198, 4],
    [1158, 1176, 3], [1172, 1212, 5], [1186, 1224, 4], [1192, 1204, 3], [1160, 1144, 3],
    [1112, 1262, 4], [1126, 1272, 5], [1137, 1260, 3], [1118, 1283, 3], [1015, 1305, 4],
    [1031, 1312, 4], [1058, 1312, 6], [1072, 1322, 5], [930, 1318, 4], [1095, 1160, 2],
    [1255, 1120, 6], [1272, 1108, 6], [1287, 1098, 5], [1266, 1136, 5], [1292, 1124, 5],
    [1065, 1238, 3], [1150, 1290, 3],
]
for px, py, n in TREE_CLUSTERS:
    for i in range(n * 2):
        a = random.uniform(0, 6.28); r = math.sqrt(random.random()) * (4 + n * 1.5)
        place_tree(*P(px + math.cos(a) * r, py + math.sin(a) * r), "broad")
for i in range(30):   # roadside trees along the coastal road
    t = i / 29 + random.uniform(-0.01, 0.01)
    if random.random() < 0.25: continue
    place_tree(*P(1010 + (300 - 1010) * t + random.uniform(-2, 2), 1335 + (1755 - 1335) * t + random.uniform(-2, 2)), "broad", random.uniform(0.55, 0.8))
for i in range(220):  # pine wood north-east
    py = 20 + random.random() * 560
    place_tree(*P(1555 + random.random() * 200 * (0.4 + 0.6 * py / 580), py), "pine", random.uniform(1.0, 1.5))

from PIL import Image as _PI
_sat = _PI.open(B("tiles", "..", "ground_z18.jpg")).convert("RGB")    # 2x upscaled z18 mosaic
_msk = _PI.open(B("water_mask.png")).convert("L")
def _is_green(px, py):
    r_, g_, b_ = _sat.getpixel((int(px * 2), int(py * 2)))
    return g_ > r_ + 4 and g_ > b_ + 6 and (r_ + g_ + b_) < 420
nshrub = 0
for _ in range(4000):     # shrub clumps (not isolated dots) on green land
    px = random.uniform(960, 1300); py = random.uniform(1060, 1400)
    mx = (px - o17[0]) / data["size17_in18"] * 4096; my = (py - o17[1]) / data["size17_in18"] * 4096
    if _msk.getpixel((int(mx), int(my))) > 60 or not _is_green(px, py): continue
    for k_ in range(random.randint(3, 8)):
        a_ = random.uniform(0, 6.28); r_ = random.uniform(0, 6)
        place_tree(*P(px + math.cos(a_) * r_, py + math.sin(a_) * r_), "broad", random.uniform(0.22, 0.48)); nshrub += 1
    if nshrub >= 1400: break
print("shrubs", nshrub)

# --------------------------------------------------------------------------- cars
def make_car_proto(i):
    col = bpy.data.collections.new(f"car{i}")
    mat = CAR_PAINTS[i]
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0.62)); bd = bpy.context.object; bd.scale = (2.25, 0.92, 0.42)
    bv = bd.modifiers.new("b", "BEVEL"); bv.width = 0.18; bv.segments = 3
    bd.data.materials.append(mat)
    bpy.ops.mesh.primitive_cube_add(location=(-0.25, 0, 1.25)); cb = bpy.context.object; cb.scale = (1.25, 0.82, 0.3)
    bv = cb.modifiers.new("b", "BEVEL"); bv.width = 0.15; bv.segments = 3
    cb.data.materials.append(MAT["glass"])
    for o in (bd, cb):
        bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth()
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o)
    return col
car_protos = [make_car_proto(i) for i in range(len(CAR_PAINTS))]
WEIGHTS = [5, 4, 3, 3, 3, 2, 2, 1, 1]
def place_car(x, y, ang):
    e = bpy.data.objects.new("car", None); e.instance_type = "COLLECTION"
    e.instance_collection = random.choices(car_protos, WEIGHTS)[0]
    e.location = (x, y, 0); e.rotation_euler = (0, 0, math.radians(ang)); inst_col.objects.link(e)

def car_row(p0, p1, n, ang):
    for i in range(n):
        if random.random() < 0.15: continue
        t = i / max(1, n - 1)
        place_car(*P(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t), ang + random.uniform(-4, 4))
car_row((962, 1346), (1030, 1346), 14, 90)                 # roadside parking south of 바다향기
car_row((1112, 1250), (1160, 1212), 10, NE + 90)           # lot in front of the 하늬바람 row
car_row((1120, 1340), (1150, 1318), 6, NE + 90)            # 노을빛진산
car_row((1060, 1130), (1072, 1118), 3, NE + 90)

# --------------------------------------------------------------------------- world / sun
world = bpy.data.worlds.new("sky"); scene.world = world; world.use_nodes = True
wn = world.node_tree; wn.nodes.clear()
sky = wn.nodes.new("ShaderNodeTexSky"); sky.sky_type = "MULTIPLE_SCATTERING"
SUN_EL, SUN_AZ = 21.0, 250.0                 # late afternoon, sun over the sea (WSW)
sky.sun_elevation = math.radians(SUN_EL)
sky.sun_rotation = math.radians(90 - SUN_AZ)  # Blender: rotation measured from +X toward +Y
sky.altitude = 50; sky.air_density = 1.0; sky.aerosol_density = 1.1; sky.sun_intensity = 1.15
bg = wn.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = args.sky
for hs in SKY_NODES:      # haze sky nodes share the world sky settings
    for k_ in ("sky_type", "sun_elevation", "sun_rotation", "altitude", "air_density", "aerosol_density", "sun_intensity"):
        setattr(hs, k_, getattr(sky, k_))
    hs.sun_disc = False
wo = wn.nodes.new("ShaderNodeOutputWorld")
wn.links.new(sky.outputs["Color"], bg.inputs["Color"]); wn.links.new(bg.outputs["Background"], wo.inputs["Surface"])

# --------------------------------------------------------------------------- camera
cam_data = bpy.data.cameras.new("cam"); cam_data.lens = 27 if args.h > args.w else 24
cam_data.sensor_width = 36; cam_data.clip_start = 1; cam_data.clip_end = 20000
cam_data.sensor_fit = "HORIZONTAL" if args.w >= args.h else "VERTICAL"
cam = bpy.data.objects.new("cam", cam_data); scene.collection.objects.link(cam); scene.camera = cam
tgt = bpy.data.objects.new("target", None); scene.collection.objects.link(tgt)
tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"

FPS = args.fps; N = 10 * FPS
scene.render.fps = FPS; scene.frame_start = 1; scene.frame_end = N
portrait = args.h > args.w
k = 1.18 if portrait else 1.0
# (frame fraction, camera az deg from east CCW, radius m, height m, target xyz)
KEYS = [
    (0.00, 28, 300, 165, (-25, 10, 0)),
    (0.35, 2, 225, 110, (-20, 8, 0)),
    (0.70, -28, 180, 82, (-10, 14, 2)),
    (1.00, -46, 150, 70, (-10, 22, 4)),
]
for f, az, r, hgt, t in KEYS:
    fr = 1 + round(f * (N - 1))
    a = math.radians(az)
    cam.location = (math.cos(a) * r * k, math.sin(a) * r * k, hgt * k)
    cam.keyframe_insert("location", frame=fr)
    tgt.location = t; tgt.keyframe_insert("location", frame=fr)
for ob in (cam, tgt):
    ad = ob.animation_data
    if ad and ad.action:
        try:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        except AttributeError:
            pass   # layered actions: default bezier interpolation is fine

# --------------------------------------------------------------------------- render settings
r = scene.render
r.engine = "CYCLES"; scene.cycles.device = "CPU"
scene.cycles.samples = args.samples; scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.cycles.use_adaptive_sampling = True; scene.cycles.adaptive_threshold = 0.03
scene.cycles.max_bounces = 4; scene.cycles.diffuse_bounces = 2; scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 2; scene.cycles.transparent_max_bounces = 6
scene.cycles.caustics_reflective = False; scene.cycles.caustics_refractive = False
scene.cycles.blur_glossy = 1.0
r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage = args.w, args.h, 100
r.use_motion_blur = True; r.motion_blur_shutter = 0.35
scene.view_settings.view_transform = "AgX"
try: scene.view_settings.look = "AgX - Medium High Contrast"
except TypeError: pass
scene.view_settings.exposure = 0.15
r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"

if args.save:
    bpy.ops.wm.save_as_mainfile(filepath=args.save)

if args.pins:   # export per-frame screen positions of the pension labels, no rendering
    from bpy_extras.object_utils import world_to_camera_view
    PINS = {"하늬바람펜션": (1133, 1192, 10.5), "바다향기펜션": (997, 1283, 10.0), "노을빛진산펜션": (1146, 1338, 13.0)}
    res = {"w": args.w, "h": args.h, "fps": FPS, "frames": {}}
    for fr in range(1, N + 1):
        scene.frame_set(fr)
        res["frames"][fr] = {}
        for name, (px, py, z) in PINS.items():
            v = world_to_camera_view(scene, cam, Vector((*P(px, py), z)))
            res["frames"][fr][name] = [v.x, 1 - v.y, v.z]
    json.dump(res, open(args.pins, "w"), ensure_ascii=False)
    print("pins written", args.pins); sys.exit(0)

os.makedirs(args.out, exist_ok=True)
if "," in args.frames or "-" not in args.frames:
    frames = [int(float(x) * FPS) if "." in x else int(x) for x in args.frames.split(",")]
else:
    a, b_ = args.frames.split("-"); frames = range(int(a), int(b_) + 1)
import time
for fr in frames:
    out = os.path.join(args.out, f"f{fr:04d}.png")
    if os.path.exists(out): continue
    t0 = time.time()
    scene.frame_set(fr); r.filepath = out
    bpy.ops.render.render(write_still=True)
    print(f"frame {fr} {time.time() - t0:.1f}s", flush=True)

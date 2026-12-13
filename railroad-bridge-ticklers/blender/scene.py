"""Bridge Ticklers - the whole short as ONE Blender scene. Static flat character cards, a moving camera, real 3D sets.
Run (headless):  blender -b -noaudio --factory-startup -P blender/scene.py -- --frames 1-90 --out frames --pct 100 --samples 16
Every shard of the 14-way GitHub Actions render builds the same scene and renders only its own frame range, so any frame is
identical no matter which shard renders it (fixed seed, no animated seed, everything is a pure function of the frame number).
Rules kept from the kit: cards are exactly parallel to the camera, one key light (sun/moon) per stage, Cycles seed 0,
no motion-blur boil, no crossfades (cuts only between stages), camera path from plan/shots.py (C1 splines, move-land-hold).
"""
import bpy, bmesh, sys, os, math, random, traceback
from mathutils import Vector, noise as mnoise

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "plan"))
import camlib, shots, world  # noqa: E402

# ------------------------------------------------------------------ args
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default):
    return argv[argv.index(name) + 1] if name in argv else default
FR = arg("--frames", "1-%d" % shots.N_FRAMES)
F0, F1 = [int(v) for v in FR.split("-")]
OUT = os.path.abspath(arg("--out", os.path.join(ROOT, "frames")))
PCT = int(arg("--pct", "100"))
SAMPLES = int(arg("--samples", "16"))
TEXDIR = os.path.abspath(arg("--tex", os.path.join(ROOT, "assets", "tex")))
CARDDIR = os.path.join(ROOT, "cards", "png")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
random.seed(7)

# ------------------------------------------------------------------ materials
def _set(node, name, value):
    try:
        node.inputs[name].default_value = value
    except KeyError:
        pass

def mat(name, dark, light, rough=0.85, tex=None, scale=2.0, metal=0.0, emit=None, bump=0.15):
    """Texture gives luminance, we pick the colour (kit rule). Poly Haven image if downloaded, else procedural noise."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0 / scale,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    path = os.path.join(TEXDIR, tex + ".jpg") if tex else None
    if path and os.path.exists(path):
        it = nt.nodes.new("ShaderNodeTexImage"); it.image = bpy.data.images.load(path)
        it.projection = "BOX"; it.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], it.inputs["Vector"])
        bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(it.outputs["Color"], bw.inputs["Color"]); lum = bw.outputs["Val"]
    else:
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 8.0
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"]); lum = nz.outputs["Fac"]
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*dark, 1); ramp.color_ramp.elements[1].color = (*light, 1)
    ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[1].position = 0.75
    nt.links.new(lum, ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bn = nt.nodes.new("ShaderNodeBump"); bn.inputs["Strength"].default_value = bump
    nt.links.new(lum, bn.inputs["Height"]); nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    _set(b, "Roughness", rough); _set(b, "Metallic", metal); _set(b, "Specular IOR Level", 0.1)
    if emit:
        _set(b, "Emission Color", (*emit[0], 1)); _set(b, "Emission Strength", emit[1])
    return m

def flat(name, color, rough=0.8, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    _set(b, "Base Color", (*color, 1)); _set(b, "Roughness", rough); _set(b, "Specular IOR Level", 0.1)
    if emit:
        _set(b, "Emission Color", (*emit[0], 1)); _set(b, "Emission Strength", emit[1])
    return m

M = {}
def materials():
    M["grass"] = mat("grass", (0.10, 0.17, 0.07), (0.30, 0.34, 0.14), 0.95, "ground", 3.0, bump=0.3)
    M["snow"] = mat("snow", (0.72, 0.78, 0.9), (0.97, 0.98, 1.0), 0.9, "snow", 3.0, bump=0.1)
    M["night_ground"] = mat("night_ground", (0.07, 0.10, 0.07), (0.2, 0.22, 0.14), 0.95, "ground", 3.0, bump=0.3)
    M["ballast"] = mat("ballast", (0.12, 0.11, 0.11), (0.34, 0.32, 0.3), 0.95, "ground", 0.6, bump=0.5)
    M["wood_dark"] = mat("wood_dark", (0.12, 0.07, 0.04), (0.30, 0.18, 0.1), 0.85, "wood", 1.2)
    M["wood_red"] = mat("wood_red", (0.34, 0.1, 0.07), (0.6, 0.2, 0.12), 0.85, "wood", 1.4)
    M["wood_pale"] = mat("wood_pale", (0.45, 0.34, 0.2), (0.75, 0.62, 0.42), 0.85, "wood", 1.0)
    M["iron"] = mat("iron", (0.05, 0.05, 0.06), (0.20, 0.19, 0.2), 0.55, "metal", 1.2, metal=0.5)
    M["rail"] = mat("rail", (0.15, 0.1, 0.07), (0.45, 0.3, 0.2), 0.5, "metal", 1.0, metal=0.6)
    M["stone"] = mat("stone", (0.28, 0.27, 0.26), (0.6, 0.58, 0.54), 0.9, "stone", 1.6, bump=0.5)
    M["black"] = flat("black", (0.01, 0.01, 0.012), 0.9)
    M["cord"] = mat("cord", (0.35, 0.27, 0.15), (0.75, 0.62, 0.4), 0.9, None, 0.15, bump=0.8)
    M["lead"] = mat("lead", (0.1, 0.1, 0.12), (0.3, 0.3, 0.34), 0.5, None, 0.2, metal=0.7)
    M["board"] = mat("board", (0.55, 0.45, 0.3), (0.85, 0.75, 0.55), 0.85, "wood", 0.8)
    M["chalk"] = flat("chalk", (0.92, 0.9, 0.82), 0.9)
    M["ink"] = flat("ink", (0.02, 0.02, 0.03), 0.9)
    M["white"] = flat("white", (0.93, 0.93, 0.95), 0.95)
    M["coal"] = flat("coal", (0.045, 0.045, 0.05), 1.0)
    M["steam"] = flat("steam", (0.85, 0.87, 0.9), 1.0)
    M["loco"] = flat("loco", (0.03, 0.05, 0.04), 0.5)
    M["red"] = flat("red", (0.5, 0.06, 0.04), 0.6)
    M["brass"] = flat("brass", (0.65, 0.45, 0.12), 0.45)
    M["lantern"] = flat("lantern", (1.0, 0.7, 0.3), 0.5, emit=((1.0, 0.65, 0.25), 25.0))
    M["glass"] = flat("glass", (0.05, 0.07, 0.09), 0.2)
materials()

# ------------------------------------------------------------------ geometry helpers
STAGE = {}   # stage -> dict(coll, root, anim lists)

def new_obj(name, me, st, mat_=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, smooth=False):
    ob = bpy.data.objects.new(name, me)
    ob.location = loc; ob.rotation_euler = rot
    if mat_:
        me.materials.append(mat_)
    if smooth and hasattr(me, "polygons"):
        for p in me.polygons:
            p.use_smooth = True
    st["coll"].objects.link(ob)
    ob.parent = parent or st["root"]
    return ob

def bm_box(bm, c, s):
    r = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=s, verts=r["verts"]); bmesh.ops.translate(bm, vec=c, verts=r["verts"])

def mesh_from(bm, name):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return me

def box(st, name, c, s, m, rot=(0, 0, 0), parent=None):
    bm = bmesh.new(); bm_box(bm, (0, 0, 0), s)
    return new_obj(name, mesh_from(bm, name), st, m, c, rot, parent)

def cyl(st, name, c, r, h, m, rot=(0, 0, 0), seg=14, top_origin=False, parent=None, r2=None):
    bm = bmesh.new()
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if top_origin:
        bmesh.ops.translate(bm, vec=(0, 0, -h / 2), verts=res["verts"])
    return new_obj(name, mesh_from(bm, name), st, m, c, rot, parent, smooth=True)

def ico(bm, r, sub=2):
    try:
        return bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    except TypeError:
        return bmesh.ops.create_icosphere(bm, subdivisions=sub, diameter=r * 2)

def sphere_mesh(name, r, lumpy=0.0, seed=0):
    bm = bmesh.new()
    res = ico(bm, r)
    rnd = random.Random(seed)
    if lumpy:
        for v in res["verts"]:
            v.co *= 1.0 + rnd.uniform(-lumpy, lumpy)
    me = mesh_from(bm, name)
    for p in me.polygons:
        p.use_smooth = True
    return me

def torus(st, name, c, major, minor, m, rot=(0, 0, 0), parent=None, seg=28, tseg=8):
    bm = bmesh.new(); rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; ring = []
        for j in range(tseg):
            b = 2 * math.pi * j / tseg
            rr = major + minor * math.cos(b)
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), minor * math.sin(b))))
        rings.append(ring)
    for i in range(seg):
        for j in range(tseg):
            bm.faces.new((rings[i][j], rings[(i + 1) % seg][j], rings[(i + 1) % seg][(j + 1) % tseg], rings[i][(j + 1) % tseg]))
    return new_obj(name, mesh_from(bm, name), st, m, c, rot, parent, smooth=True)

def text(st, name, s, c, size, m, rot=(math.pi / 2, 0, 0), parent=None, extrude=0.012):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.extrude = extrude
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.materials.append(m)
    ob = bpy.data.objects.new(name, cu); ob.location = c; ob.rotation_euler = rot
    st["coll"].objects.link(ob); ob.parent = parent or st["root"]
    return ob

def sun(st, direction, energy, color, angle=0.044, name="key"):
    L = bpy.data.lights.new(name, "SUN"); L.energy = energy; L.color = color; L.angle = angle
    ob = bpy.data.objects.new(name, L)
    ob.rotation_euler = Vector([-c for c in direction]).to_track_quat("-Z", "Y").to_euler()
    st["coll"].objects.link(ob); ob.parent = st["root"]
    return ob

def point(st, name, c, watts, color=(1.0, 0.75, 0.4), radius=0.08, parent=None):
    L = bpy.data.lights.new(name, "POINT"); L.energy = watts; L.color = color; L.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, L); ob.location = c
    st["coll"].objects.link(ob); ob.parent = parent or st["root"]
    return ob

def new_stage(k):
    coll = bpy.data.collections.new("stage_%d_%s" % (k, world.STAGES[k])); scene.collection.children.link(coll)
    root = bpy.data.objects.new("root_%d" % k, None); root.location = world.origin(k); coll.objects.link(root)
    st = dict(coll=coll, root=root, cords=[], puffs=[], movers=[], riders=None, k=k)
    STAGE[k] = st
    return st

# ------------------------------------------------------------------ terrain + track
def ground(st, palette, hills=22.0, size=320.0, n=130):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=n, y_segments=n, size=size / 2)
    ext = max(abs(v.co.x) for v in bm.verts) or 1.0
    for v in bm.verts:
        v.co.x *= (size / 2) / ext; v.co.y *= (size / 2) / ext
    for v in bm.verts:
        x, y = v.co.x, v.co.y; r = math.hypot(x, y)
        away = min(1.0, max(0.0, (abs(y) - 3.2) / 5.0))                      # flat trackbed, rough beyond
        bump = mnoise.noise(Vector((x * 0.07, y * 0.07, st["k"]))) * 0.7 + mnoise.noise(Vector((x * 0.4, y * 0.4, 3.0))) * 0.12
        ring = max(0.0, min(1.0, (r - 70.0) / 70.0)); ring = ring * ring * (3 - 2 * ring)
        hill = (0.5 + 0.5 * mnoise.noise(Vector((x * 0.02, y * 0.02, 11.0 + st["k"])))) * hills * ring
        v.co.z = -0.12 + away * bump + hill
    me = mesh_from(bm, "ground")
    for p in me.polygons:
        p.use_smooth = True
    return new_obj("ground", me, st, M[palette])

def track(st, x0=-70.0, x1=110.0, ties=True):
    bm = bmesh.new()
    x = x0
    while x < x1 and ties:
        bm_box(bm, (x, 0, 0.1), (0.32, 2.6, 0.16)); x += 0.62
    new_obj("ties", mesh_from(bm, "ties"), st, M["wood_dark"])
    bm = bmesh.new()
    for y in (-0.72, 0.72):
        bm_box(bm, ((x0 + x1) / 2, y, 0.2), (x1 - x0, 0.08, 0.14))
    new_obj("rails", mesh_from(bm, "rails"), st, M["rail"])
    box(st, "ballast", ((x0 + x1) / 2, 0, 0.0), (x1 - x0, 3.6, 0.22), M["ballast"])

# ------------------------------------------------------------------ props
def gantry(st, x, beam_z, cord_len, amp, period, phase, flick=None, extra_ys=(), posts_y=3.8, rows=1, row_dx=0.0):
    """Warning-bar gantry: two posts, a beam across the track, rows of knotted ropes hanging from it. Pivots are at the beam so
    every cord swings about its top. amp = swing (rad), flick = (t_hit, amp, near_y) extra whip for the ropes near y=0."""
    for sy in (-1, 1):
        box(st, "post", (x, sy * posts_y, beam_z / 2), (0.4, 0.4, beam_z), M["wood_dark"])
        box(st, "brace", (x, sy * (posts_y - 0.5), beam_z - 0.9), (0.18, 0.18, 1.5), M["wood_dark"], rot=(sy * 0.7, 0, 0))
    box(st, "beam", (x, 0, beam_z + 0.15), (0.5, 2 * posts_y + 0.8, 0.4), M["wood_dark"])
    ys = [round(-3.0 + 0.5 * i, 2) for i in range(13)] + list(extra_ys)
    for r_ in range(rows):
        for y in ys:
            bm = bmesh.new()
            res = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.02, radius2=0.02, depth=cord_len)
            bmesh.ops.translate(bm, vec=(0, 0, -cord_len / 2), verts=res["verts"])
            q = 0.5
            while q < cord_len - 0.1:                      # knots every ~0.45 m
                sp = ico(bm, 0.055, 1)
                bmesh.ops.translate(bm, vec=(0, 0, -q), verts=sp["verts"]); q += 0.45
            sp = ico(bm, 0.09, 1)
            bmesh.ops.translate(bm, vec=(0, 0, -cord_len), verts=sp["verts"])
            ob = new_obj("cord", mesh_from(bm, "cord"), st, M["cord"], (x + r_ * row_dx, y, beam_z - 0.02), smooth=True)
            st["cords"].append(dict(ob=ob, y=y, amp=amp, period=period, phase=phase + 0.37 * y + 0.9 * r_, flick=flick))

def boxcar(st, x0, length=12.0, snow=False, rider=None):
    p = rider
    wood = M["wood_red"]
    box(st, "carbody", (x0 + length / 2, 0, 2.05), (length, 2.7, 2.3), wood, parent=p)
    box(st, "roof", (x0 + length / 2, 0, 3.24), (length + 0.5, 2.95, 0.14), M["wood_dark"], parent=p)
    box(st, "frame", (x0 + length / 2, 0, 0.8), (length, 2.4, 0.3), M["iron"], parent=p)
    for dx in (3.0, 9.0):
        box(st, "door", (x0 + dx, -1.37, 1.95), (2.4, 0.06, 2.0), M["wood_dark"], parent=p)
        box(st, "doorbar", (x0 + dx, -1.41, 1.95), (2.6, 0.04, 0.1), M["iron"], parent=p)
    for dx in (1.6, 2.8, 9.2, 10.4):
        for sy in (-0.72, 0.72):
            cyl(st, "wheel", (x0 + dx, sy, 0.65), 0.45, 0.1, M["iron"], rot=(math.pi / 2, 0, 0), parent=p)
    if snow:
        box(st, "snowroof", (x0 + length / 2, 0, 3.33), (length + 0.4, 2.9, 0.1), M["snow"], parent=p)

def smoke(st, n, region, drift, size, m, life=6.0, seed=1, rise=1.0, follow=None):
    rnd = random.Random(seed)
    for i in range(n):
        me = sphere_mesh("puff", 1.0, 0.25, seed + i)
        ob = new_obj("puff", me, st, m)
        base = (rnd.uniform(region[0][0], region[1][0]), rnd.uniform(region[0][1], region[1][1]), rnd.uniform(region[0][2], region[1][2]))
        st["puffs"].append(dict(ob=ob, base=base, drift=drift, size=size * rnd.uniform(0.6, 1.4), life=life, phase=rnd.random() * life, rise=rise, follow=follow))

def bridge(st, x, under=6.4, sign=None, y_pier=4.6):
    for sy in (-1, 1):
        box(st, "pier", (x, sy * y_pier, under / 2), (2.4, 1.2, under), M["stone"])
        box(st, "cap", (x, sy * y_pier, under + 0.15), (2.7, 1.5, 0.3), M["stone"])
    box(st, "deck", (x, 0, under + 0.7), (2.0, 11.4, 1.0), M["iron"])
    box(st, "railing", (x, 0, under + 1.4), (2.0, 11.4, 0.12), M["iron"])
    if sign:
        box(st, "signboard", (x, -y_pier - 0.62, 5.0), (2.1, 0.05, 1.2), M["chalk"])
        text(st, "sign", sign, (x, -y_pier - 0.67, 5.0), 0.62, M["ink"])

def lamp_post(st, x, y, h=3.4, watts=0):
    box(st, "lamppost", (x, y, h / 2), (0.14, 0.14, h), M["iron"])
    cyl(st, "lamp", (x, y, h + 0.15), 0.18, 0.34, M["lantern"])
    if watts:
        point(st, "lamplight", (x, y - 0.3, h + 0.1), watts)

def loco(st, x, y=0.0):
    """locomotive built as children of one empty so the whole engine can roll toward the camera"""
    g = bpy.data.objects.new("loco_group", None); st["coll"].objects.link(g); g.parent = st["root"]
    cyl(st, "boiler", (x, y, 2.1), 1.1, 6.0, M["loco"], rot=(0, math.pi / 2, 0), seg=18, parent=g)
    box(st, "cab", (x + 3.4, y, 2.6), (2.4, 2.5, 3.0), M["loco"], parent=g)
    box(st, "cabroof", (x + 3.4, y, 4.2), (2.8, 2.9, 0.15), M["red"], parent=g)
    cyl(st, "stack", (x - 2.3, y, 3.9), 0.35, 1.7, M["loco"], seg=12, r2=0.55, parent=g)
    box(st, "pilot", (x - 3.4, y, 0.7), (0.9, 2.2, 0.8), M["red"], parent=g)
    for dx in (-1.8, -0.2, 1.4, 3.0):
        for sy in (-0.95, 0.95):
            cyl(st, "drv", (x + dx, sy, 0.8), 0.8, 0.12, M["red"], rot=(math.pi / 2, 0, 0), parent=g)
    return g

def sign_board(st, s, c, w, h, size, post=True):
    box(st, "board", (c[0], c[1], c[2]), (w, 0.08, h), M["board"])
    text(st, "boardtext", s, (c[0], c[1] - 0.06, c[2]), size, M["ink"])
    if post:
        for dx in (-w / 2 + 0.2, w / 2 - 0.2):
            box(st, "bpost", (c[0] + dx, c[1] + 0.02, (c[2] - h / 2) / 2), (0.14, 0.14, c[2] - h / 2), M["wood_dark"])

# ------------------------------------------------------------------ cards (flat, always parallel to the camera)
CARDS = []
def load_card(st, name, x, y, z, parent=None):
    path = os.path.join(CARDDIR, name + ".png")
    img = bpy.data.images.load(path); img.alpha_mode = "STRAIGHT"
    w, h = img.size; sx, sy = w * world.CARD_M_PER_PX, h * world.CARD_M_PER_PX
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((-sx / 2, 0, 0), (sx / 2, 0, 0), (sx / 2, sy, 0), (-sx / 2, sy, 0))]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.new("uv")
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = c
    me = mesh_from(bm, name)
    m = bpy.data.materials.new("card_" + name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    it = nt.nodes.new("ShaderNodeTexImage"); it.image = img; it.interpolation = "Linear"; it.extension = "CLIP"
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); _set(bs, "Roughness", 0.8); _set(bs, "Specular IOR Level", 0.05)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(it.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(it.outputs["Alpha"], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(bs.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
    ob = new_obj("card_" + name, me, st, m, (x, y, z), parent=parent)
    CARDS.append((ob, st["k"]))
    return ob, (sx, sy)

# ------------------------------------------------------------------ stages
DAY = dict(dir=(-0.5, -0.6, 0.62), energy=4.2, color=(1.0, 0.96, 0.88), sky=1.0, night=0.0, exp=0.0, angle=0.044)
COLD = dict(dir=(-0.5, -0.6, 0.55), energy=2.4, color=(0.86, 0.92, 1.0), sky=1.1, night=0.0, exp=0.25, angle=0.05)
NIGHT = dict(dir=(-0.3, -0.7, 0.65), energy=0.9, color=(0.62, 0.72, 1.0), sky=0.3, night=1.0, exp=1.0, angle=0.01)
LIGHT = {1: DAY, 2: DAY, 3: COLD, 4: NIGHT, 5: NIGHT, 6: DAY, 7: DAY, 8: DAY, 9: DAY, 10: DAY}

def build_stage(k):
    st = new_stage(k); L = LIGHT[k]
    sun(st, L["dir"], L["energy"], L["color"], L["angle"])
    night = L["night"] > 0
    ground(st, "snow" if k == 3 else ("night_ground" if night else "grass"))
    track(st)
    rider = None
    if k in world.RIDERS:
        rider = bpy.data.objects.new("rider", None); st["coll"].objects.link(rider); rider.parent = st["root"]; st["riders"] = rider
    cards = world.CARDS[k]

    if k == 1:
        for gx, ph in ((0.0, 0.0), (-7.0, 1.3), (7.0, 2.1)):
            gantry(st, gx, 7.4, 3.0, 0.07, 2.6, ph)
        box(st, "scaffold", (0.0, -4.85, 5.5), (2.6, 2.0, 0.12), M["wood_pale"])
        for dx in (-1.2, 1.2):
            box(st, "scafpost", (dx, -5.7, 2.75), (0.15, 0.15, 5.5), M["wood_dark"])
        box(st, "ladder", (1.4, -3.9, 2.7), (0.1, 0.4, 5.6), M["wood_pale"], rot=(0, 0, 0))
        g = loco(st, 64.0)
        st["movers"].append((g, -2.8))
        smoke(st, 9, ((60.5, -0.5, 4.4), (62.5, 0.5, 5.0)), (1.6, 0.0, 1.6), 1.1, M["coal"], 5.0, 3, follow=g)
        lamp_post(st, -3.5, -8.5)
    elif k == 2:
        box(st, "platform", (0, -3.0, 0.45), (20.0, 3.9, 0.9), M["wood_pale"])
        box(st, "edge", (0, -1.0, 0.92), (20.0, 0.3, 0.1), M["chalk"])
        box(st, "coach", (0, 1.6, 1.9), (14.0, 2.5, 2.9), M["wood_red"])
        box(st, "coachroof", (0, 1.6, 3.4), (14.4, 2.9, 0.16), M["iron"])
        for i in range(8):
            box(st, "window", (-6.0 + i * 1.7, 0.33, 2.3), (1.0, 0.05, 1.0), M["glass"])
        for sx in (-8.0, 8.0):
            lamp_post(st, sx, -4.6, 3.6)
        box(st, "bench", (-5.6, -4.3, 1.4), (2.4, 0.5, 0.12), M["wood_dark"]); box(st, "trunk", (4.6, -4.1, 1.35), (1.0, 0.6, 0.9), M["wood_dark"])
        gantry(st, 26.0, 7.4, 3.0, 0.06, 2.6, 0.5)
    elif k == 3:
        for i in range(3):
            boxcar(st, i * 13.5, snow=True)
        for bx in (10.4, 30.0):
            box(st, "bstaff", (bx, 0.2, 3.9), (0.1, 0.1, 1.2), M["iron"])
            torus(st, "brakewheel", (bx, 0.18, 4.5), 0.48, 0.045, M["iron"], rot=(math.pi / 2, 0, 0))
            box(st, "spoke", (bx, 0.18, 4.5), (0.9, 0.05, 0.05), M["iron"]); box(st, "spoke2", (bx, 0.18, 4.5), (0.05, 0.05, 0.9), M["iron"])
        for tx in range(-8, 50, 7):
            cyl(st, "pine", (tx + 3, 7.0 + (tx % 5), 2.5), 0.22, 5.0, M["wood_dark"])
            cyl(st, "pinetop", (tx + 3, 7.0 + (tx % 5), 6.0), 1.6, 5.0, M["snow"], r2=0.05, seg=10)
    elif k == 4:
        bridge(st, -9.0, 6.4, "21 FT")
        px = 22.0
        box(st, "portal_l", (px, -6.0, 6.0), (4.0, 7.6, 12.0), M["stone"]); box(st, "portal_r", (px, 6.0, 6.0), (4.0, 7.6, 12.0), M["stone"])
        box(st, "portal_top", (px, 0, 8.3), (4.0, 4.6, 7.4), M["stone"]); box(st, "tunnel_dark", (px + 12.0, 0, 2.3), (24.0, 4.4, 4.6), M["black"])
        box(st, "hillside", (px + 14.0, 0, 6.0), (24.0, 40.0, 12.0), M["night_ground"])
        smoke(st, 26, ((8.0, -4.0, 0.6), (26.0, 4.0, 7.0)), (-1.2, 0.5, 0.9), 2.4, M["coal"], 7.0, 11)
        lamp_post(st, -12.5, -8.0, 3.2, 260); point(st, "bridgeglow", (-9.0, -9.0, 4.6), 380, (1.0, 0.8, 0.5), 0.2)
        lamp_post(st, 12.0, -6.0, 3.2, 180)
    elif k == 5:
        boxcar(st, -6.0)
        box(st, "girder", (-0.9, 0.7, 6.1), (4.2, 7.8, 1.1), M["iron"])
        box(st, "girder_rivets", (-0.9, -3.22, 6.1), (4.2, 0.05, 0.12), M["brass"])
        for sx in (-1, 1):
            box(st, "gpier", (-0.9 + sx * 1.2, 4.6, 3.0), (1.0, 1.2, 6.0), M["stone"])
        smoke(st, 30, ((-6.0, -4.0, 3.3), (5.0, 1.5, 6.5)), (0.8, 0.0, 0.5), 2.3, M["steam"], 6.0, 21, 1.2)
        lamp = point(st, "lantern_light", (0.25, -0.15, 4.4), 220, (1.0, 0.7, 0.35), 0.08)
        st["lantern_light"] = lamp
    elif k == 6:
        gantry(st, 0.0, 7.6, 3.0, 0.07, 2.6, 0.0)
        bridge(st, 34.0, 6.4)
        box(st, "signboard1870", (0, -4.03, 5.0), (2.0, 0.05, 0.9), M["chalk"]); text(st, "t1870", "1870s", (0, -4.08, 5.18), 0.46, M["ink"]); text(st, "tlaw", "LAW", (0, -4.08, 4.78), 0.3, M["ink"])
        sign_board(st, "100 FT+", (17.0, -5.0, 2.0), 3.0, 0.9, 0.5)
        for mx in range(5, 34, 7):
            box(st, "marker", (mx, -3.4, 0.5), (0.12, 0.12, 1.0), M["chalk"])
    elif k == 7:
        box(st, "backwall", (0, 0.5, 1.2), (3.0, 0.1, 2.6), M["wood_dark"])
        box(st, "beam7", (0, 0.0, 2.1), (1.4, 0.12, 0.08), M["iron"])
        box(st, "ruler", (0, 0.4, 0.66), (1.2, 0.02, 0.28), M["chalk"])
        for i in range(9):
            cx = (i - 4) * 0.0762
            bm = bmesh.new()
            res = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.006, radius2=0.006, depth=1.2)
            bmesh.ops.translate(bm, vec=(0, 0, -0.6), verts=res["verts"])
            wres = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.016, radius2=0.016, depth=0.07)
            bmesh.ops.translate(bm, vec=(0, 0, -1.17), verts=wres["verts"])
            ob = new_obj("wcord", mesh_from(bm, "wcord"), st, M["cord"], (cx, 0, 2.06), smooth=True)
            st["cords"].append(dict(ob=ob, y=0, amp=0.012, period=3.1, phase=0.4 * i, flick=None))
            box(st, "tick", (cx, 0.385, 0.62), (0.006, 0.01, 0.17), M["ink"])
        text(st, "t3in", "3 IN", (0, 0.385, 0.74), 0.06, M["ink"], extrude=0.004)
        box(st, "bracket", (0, 0.385, 0.69), (0.0762, 0.006, 0.006), M["ink"])
    elif k == 8:
        for gx, ph, a in ((2.0, 0.0, 0.38), (-5.5, 1.1, 0.34), (9.5, 2.0, 0.36)):
            gantry(st, gx, 4.9, 2.7, a, 2.2, ph)
        sign_board(st, "BRIDGE TICKLERS", (4.0, -5.3, 1.7), 3.4, 1.1, 0.34)
        box(st, "plaque", (4.0, -5.34, 0.75), (1.0, 0.05, 0.4), M["chalk"]); text(st, "t1966", "1966", (4.0, -5.4, 0.75), 0.28, M["ink"])
    elif k == 9:
        gx = world.RIDERS[9][0] + world.RIDERS[9][1] * 1.3
        gantry(st, gx, 6.9, 2.7, 0.03, 2.6, 0.0, flick=(1.3, 0.95, 1.1), extra_ys=(-0.25,))
        gantry(st, gx + 9.0, 6.9, 2.7, 0.04, 2.4, 1.0)
        boxcar(st, -12.0, 12.0 + 12.0, rider=rider)
    elif k == 10:
        for i in range(-2, 12):
            box(st, "crossbeam", (i * 2.4, 0, 4.9), (0.7, 6.0, 1.1), M["iron"])
            box(st, "rivetline", (i * 2.4, -3.05, 4.9), (0.7, 0.04, 0.1), M["brass"])
        box(st, "toplink", (12.0, 0, 5.6), (60.0, 1.0, 0.25), M["iron"])
        boxcar(st, -10.0, 24.0, rider=rider)

    for (name, x, y, z) in cards:
        parent = rider if k in world.RIDERS else None
        ob, size = load_card(st, name, x, y, z, parent)
        if name == "crewman_a":
            st["lantern_anchor"] = ob
    if k == 5:
        st["lantern_light"].parent = st["lantern_anchor"]
        st["lantern_light"].location = (0.4, 0.0, 1.1)
    return st

for k in sorted(world.STAGES):
    build_stage(k)

# ------------------------------------------------------------------ world (sky) + camera + render settings
w = bpy.data.worlds.new("W"); w.use_nodes = True; scene.world = w
nt = w.node_tree; nt.nodes.clear()
sky = nt.nodes.new("ShaderNodeTexSky")
for _t in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA", "HOSEK_WILKIE"):
    try:
        sky.sky_type = _t; break
    except TypeError:
        continue
try:
    sky.sun_elevation = math.radians(32)
except Exception:
    pass
try:
    sky.sun_disc = False
except Exception:
    pass
bg_day = nt.nodes.new("ShaderNodeBackground"); bg_night = nt.nodes.new("ShaderNodeBackground")
mix = nt.nodes.new("ShaderNodeMixShader"); wo = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(sky.outputs["Color"], bg_day.inputs["Color"])
bg_night.inputs["Color"].default_value = (0.012, 0.02, 0.05, 1)
nt.links.new(bg_day.outputs[0], mix.inputs[1]); nt.links.new(bg_night.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], wo.inputs["Surface"])

cam_d = bpy.data.cameras.new("cam"); cam_d.sensor_fit = "HORIZONTAL"; cam_d.sensor_width = 36.0; cam_d.clip_start = 0.05; cam_d.clip_end = 2000.0
cam = bpy.data.objects.new("cam", cam_d); scene.collection.objects.link(cam); scene.camera = cam

r = scene.render
r.engine = "CYCLES"; r.resolution_x = int(1080 * PCT / 100); r.resolution_y = int(1920 * PCT / 100); r.resolution_percentage = 100
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "8"
r.use_motion_blur = False; r.fps = 24
cy = scene.cycles
cy.device = "CPU"; cy.samples = SAMPLES; cy.use_adaptive_sampling = False; cy.seed = 0; cy.use_animated_seed = False
cy.use_denoising = True
try:
    cy.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass
cy.max_bounces = 5; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 1; cy.transparent_max_bounces = 8
cy.caustics_reflective = False; cy.caustics_refractive = False; cy.sample_clamp_indirect = 8.0
vs = scene.view_settings
for vt in ("AgX", "Filmic", "Standard"):
    try:
        vs.view_transform = vt; break
    except TypeError:
        continue
for lk in ("Medium High Contrast", "AgX - Medium High Contrast"):
    try:
        vs.look = lk; break
    except TypeError:
        continue

# ------------------------------------------------------------------ per-frame state (pure function of the frame number)
def shot_for(frame):
    t = (frame - 1) / 24.0
    for sh in shots.SHOTS:
        if sh["t0"] - 1e-6 <= t < sh["t1"] - 1e-6:
            return sh, t - sh["t0"], t
    sh = shots.SHOTS[-1]
    return sh, sh["keys"][-1][0], t

def apply_frame(frame):
    sh, tl, tg = shot_for(frame)
    k = sh["stage"]; st = STAGE[k]; L = LIGHT[k]
    for kk, s2 in STAGE.items():
        hide = kk != k
        s2["coll"].hide_render = hide; s2["coll"].hide_viewport = hide
    mix.inputs[0].default_value = L["night"]; bg_day.inputs["Strength"].default_value = L["sky"]; bg_night.inputs["Strength"].default_value = L["sky"] * 1.0
    scene.view_settings.exposure = L["exp"]
    # camera (stage-local -> world)
    ox, oy, oz = world.origin(k)
    pos, look, lens = camlib.sample(sh["keys"], tl)
    P = Vector((pos[0] + ox, pos[1] + oy, pos[2] + oz)); T = Vector((look[0] + ox, look[1] + oy, look[2] + oz))
    cam.location = P
    cam.rotation_euler = (T - P).to_track_quat("-Z", "Y").to_euler()
    cam_d.lens = lens
    # riders (train + cards carried together)
    if st["riders"] is not None:
        v = world.RIDERS[k][1]; st["riders"].location = (v * tl, 0, 0)
    # cards: exactly parallel to the camera (kit rule 9)
    for (c, ck) in CARDS:
        if ck == k:
            c.rotation_euler = cam.rotation_euler.copy()
    # swinging cords
    for c in st["cords"]:
        a = c["amp"] * math.sin(2 * math.pi * tg / c["period"] + c["phase"])
        if c["flick"] and abs(c["y"]) <= c["flick"][2] and tl > c["flick"][0]:
            td = tl - c["flick"][0]
            a += c["flick"][1] * math.exp(-3.4 * td) * math.sin(8.5 * td + 0.2)
        c["ob"].rotation_euler = (0, a, 0)
    # smoke puffs: rise, drift, swell and fade in/out by scale (never pop)
    for p in st["puffs"]:
        u = ((tg + p["phase"]) % p["life"]) / p["life"]
        env = math.sin(math.pi * u) ** 0.8
        fx = p["follow"].location.x if p["follow"] is not None else 0.0
        p["ob"].location = (fx + p["base"][0] + p["drift"][0] * u * p["life"], p["base"][1] + p["drift"][1] * u * p["life"], p["base"][2] + p["drift"][2] * u * p["life"] * p["rise"])
        s = p["size"] * (0.35 + 0.9 * u) * env + 0.001
        p["ob"].scale = (s, s, s)
    # approaching locomotive (stage 1): whole engine rolls toward the lens
    for (g, speed) in st["movers"]:
        g.location.x = speed * tg
    return sh

def main():
    done = 0
    for f in range(F0, F1 + 1):
        path = os.path.join(OUT, "f%04d.png" % f)
        if os.path.exists(path):
            continue
        scene.frame_set(f)
        sh = apply_frame(f)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        done += 1
        print("RENDERED frame %d shot %s stage %d -> %s" % (f, sh["id"], sh["stage"], path), flush=True)
    print("SHARD_DONE %d-%d rendered=%d" % (F0, F1, done), flush=True)

try:
    main()
except Exception:
    traceback.print_exc()
    sys.exit(2)

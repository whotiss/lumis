"""Builds the 3D phone and the Lumis star for the website, and exports them to site/assets/phone.glb.

Run inside Blender 4.2 or later (Scripting tab, or blender --python). It works in its own scene, "Lumis phone",
and leaves any other scene alone. Units: 1 = 1 cm. The phone stands on Z, its screen faces -Y (which is +Z in glTF).

The parts are separate objects, because the website takes the phone apart:
Screen, FrontGlass, Frame, Board, Battery, Chip, CameraModule, BackGlass, BackStar, HeroStar.
"""
import math
import os
import random

import bpy

ROOT = globals().get("ROOT_PATH") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = globals().get("OUT_PATH") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "phone.glb")

W, H, D, R = 7.20, 15.14, 0.80, 1.18   # body width, height, depth, corner radius
BEZEL = 0.17                           # body edge to screen edge
SW, SH = W - 2 * BEZEL, H - 2 * BEZEL  # screen, 6.86 x 14.80: the same shape as the 1186 x 2559 canvas

SCENE = "Lumis phone"
old = bpy.data.scenes.get(SCENE)
if old:
    for o in list(old.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = old
else:
    scene = bpy.data.scenes.new(SCENE)
bpy.context.window.scene = scene


def mat(name, color, metallic=0.0, rough=0.5, emit=None, strength=1.0, alpha=1.0):
    m = bpy.data.materials.get("LP " + name) or bpy.data.materials.new("LP " + name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def srgb(hx):
    c = [int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# The website swaps these for physical materials by name (js/phone3d.js, FINISH); the colors here are for Blender's view.
TITAN = mat("Titanium", srgb("#8d89c9"), 1.0, 0.30)
BACK = mat("Back glass", srgb("#2c2a63"), 0.25, 0.34)
BUMP = mat("Camera glass", srgb("#2c2a63"), 0.25, 0.10)
BLACK = mat("Black glass", srgb("#05060d"), 0.1, 0.08)
SCREEN = mat("Screen", srgb("#0f1022"), 0.0, 0.25, srgb("#0f1022"))
LENS = mat("Lens", srgb("#0a0d24"), 0.6, 0.05, alpha=0.3)
LENSCORE = mat("Lens core", srgb("#3a37a8"), 0.7, 0.12)
RING = mat("Lens ring", srgb("#b9b5e8"), 1.0, 0.22)
FLASH = mat("Flash", srgb("#fff4d6"), 0.0, 0.4, srgb("#fff0c8"), 0.6)
STAR = mat("Star", srgb("#dedbff"), 0.35, 0.22, srgb("#b9b5ff"), 0.55)
MARK = mat("Mark", srgb("#c9c6ff"), 1.0, 0.18)
PCB = mat("Board", srgb("#1b1d4a"), 0.2, 0.55)
GOLD = mat("Contacts", srgb("#c9c6ff"), 1.0, 0.3)
SHIELD = mat("Shield", srgb("#9a98c4"), 1.0, 0.38)
CELL = mat("Battery", srgb("#23254a"), 0.35, 0.5)
CHIP = mat("Chip", srgb("#4c46d1"), 0.55, 0.28)
RUBBER = mat("Dark parts", srgb("#0b0c18"), 0.0, 0.6)


def outline(w, h, r, seg=26, n=2.28):
    """Rounded rectangle, counter-clockwise in (x, z). n above 2 eases the corners in, as on a real phone."""
    r = max(min(r, w / 2 - 1e-4, h / 2 - 1e-4), 1e-3)
    if r < 0.4:
        seg, n = 10, 2
    e = 2 / n

    def bow(v):
        return math.copysign(abs(v) ** e, v) if abs(v) > 1e-9 else 0.0
    pts = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180),
                       (w / 2 - r, -h / 2 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * bow(math.cos(a)), cz + r * bow(math.sin(a))))
    return pts


def add(name, verts, faces, material, at=(0, 0, 0), angle=35, uv=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(material)
    if uv:
        layer = me.uv_layers.new(name="UVMap")
        for loop in me.loops:
            layer.data[loop.index].uv = uv(me.vertices[loop.vertex_index].co)
    me.validate()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(angle))
    ob = bpy.data.objects.new(name, me)
    ob.location = at
    scene.collection.objects.link(ob)
    return ob


def loft(name, rings, material, caps=(True, True), **kw):
    """Joins rings of equal length. Each ring is a list of (x, y, z); the first ring is the front (-Y)."""
    n = len(rings[0])
    verts = [p for ring in rings for p in ring]
    faces = []
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    if caps[0]:
        faces.append(tuple(range(n - 1, -1, -1))[::-1])
    if caps[1]:
        faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n))[::-1])
    return add(name, verts, faces, material, **kw)


def slab(name, w, h, r, y0, y1, bevel, material, steps=5, **kw):
    """Rounded slab from y0 (front) to y1 (back) with softly rounded edges."""
    rings = []
    for i in range(steps + 1):
        a = math.pi / 2 * i / steps
        ins, y = bevel * (1 - math.sin(a)), y0 + bevel * (1 - math.cos(a))
        rings.append([(x, y, z) for x, z in outline(w - 2 * ins, h - 2 * ins, r - ins)])
    for i in range(steps + 1):
        a = math.pi / 2 * i / steps
        ins, y = bevel * (1 - math.cos(a)), y1 - bevel * (1 - math.sin(a))
        rings.append([(x, y, z) for x, z in outline(w - 2 * ins, h - 2 * ins, r - ins)])
    return loft(name, rings, material, **kw)


def lathe(name, profile, material, at=(0, 0, 0), seg=72, caps=(True, True), angle=30):
    """Turned shape around Y from (radius, y) pairs, front to back or back to front."""
    rings = [[(rad * math.cos(2 * math.pi * i / seg), y, rad * math.sin(2 * math.pi * i / seg)) for i in range(seg)] for rad, y in profile]
    return loft(name, rings, material, caps=caps, at=at, angle=angle)


def disc(name, r, y0, y1, material, bevel=0.02, seg=56, at=(0, 0, 0)):
    def c(rad, y):
        return [(rad * math.cos(2 * math.pi * i / seg), y, rad * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    return loft(name, [c(r - bevel, y0), c(r, y0 + bevel), c(r, y1 - bevel), c(r - bevel, y1)], material, at=at)


def join(name, obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = ob.data.name = name
    return ob


# ---- Frame: a hollow metal band with a rounded outer edge -----------------------------------------------------------
def band_ring(ins, y):
    return [(x, y, z) for x, z in outline(W - 2 * ins, H - 2 * ins, R - ins)]


prof, B = [], 0.15                                            # flat sides, edges rounded with radius B
for i in range(9):
    a = math.pi / 2 * i / 8
    prof.append((B * (1 - math.sin(a)), -D / 2 + B * (1 - math.cos(a))))
for i in range(9):
    a = math.pi / 2 * i / 8
    prof.append((B * (1 - math.cos(a)), D / 2 - B * (1 - math.sin(a))))
prof += [(0.17, D / 2), (0.17, -D / 2)]                       # inner wall, back to front
rings = [band_ring(ins, y) for ins, y in prof]
frame = loft("Frame", rings + [rings[0]], TITAN, caps=(False, False), angle=40)
mid = slab("mid", W - 0.3, H - 0.3, R - 0.15, -0.02, 0.02, 0.005, RUBBER, steps=1)
parts = [frame, mid]
for z, length in ((2.7, 1.25), (1.1, 0.95), (3.95, 0.45)):    # right: power; left: volume and mute
    side = 1 if z == 2.7 else -1
    b = slab("btn", 0.15, length, 0.07, -0.105, 0.105, 0.045, TITAN, steps=6)
    b.rotation_euler = (0, 0, 0)
    b.location = (side * (W / 2 - 0.03), 0, z)
    parts.append(b)
b = slab("btn", 0.15, 0.95, 0.07, -0.105, 0.105, 0.045, TITAN, steps=6)
b.location = (-(W / 2 - 0.03), 0, 2.35)
parts[3].location.z = 1.1
parts.append(b)


def bottom_hole(x, w, h):
    o = slab("hole", w, h, min(w, h) / 2 - 0.001, 0, 0.03, 0.004, RUBBER, steps=1)
    o.rotation_euler = (math.radians(90), 0, 0)
    o.location = (x, 0, -H / 2 + 0.012)
    return o


parts.append(bottom_hole(0, 0.90, 0.30))
tongue = slab("tongue", 0.62, 0.09, 0.03, 0.02, 0.05, 0.005, TITAN, steps=2)
tongue.rotation_euler, tongue.location = (math.radians(90), 0, 0), (0, 0, -H / 2 + 0.012)
parts.append(tongue)
for s in (-1, 1):                                             # screws beside the port
    sc = disc("screw", 0.055, 0, 0.02, SHIELD, 0.01, 24, at=(s * 0.72, 0, -H / 2 + 0.004))
    sc.rotation_euler = (math.radians(90), 0, 0)
    parts.append(sc)
parts += [bottom_hole(s * (1.15 + 0.27 * i), 0.15, 0.15) for s in (-1, 1) for i in range(5)]
for z in (H / 2 - 1.9, -H / 2 + 1.9):                         # antenna lines
    for s in (-1, 1):
        a = slab("ant", 0.012, 0.07, 0.004, -D / 2 + 0.11, D / 2 - 0.11, 0.002, RUBBER, steps=1)
        a.location = (s * (W / 2 - 0.004), 0, z)
        parts.append(a)
for o in parts:
    o.select_set(False)
bpy.context.view_layer.update()
join("Frame", parts)

# ---- Front ----------------------------------------------------------------------------------------------------------
glass = slab("FrontGlass", W - 0.16, H - 0.16, R - 0.08, -D / 2 - 0.035, -D / 2 + 0.05, 0.045, BLACK, steps=8)
pts = outline(SW, SH, R - BEZEL, 30)
yS = -D / 2 - 0.037
screen = add("Screen", [(x, yS, z) for x, z in pts], [tuple(range(len(pts)))], SCREEN,
             uv=lambda c: (c.x / SW + 0.5, c.z / SH + 0.5))

# ---- Inside ---------------------------------------------------------------------------------------------------------
board = [slab("Board", 6.3, 5.2, 0.55, 0.05, 0.12, 0.01, PCB, steps=1, at=(0, 0, 4.2))]
for x, z, w, h in ((2.3, 5.9, 1.0, 0.6), (2.4, 4.9, 0.8, 0.9), (0.9, 6.1, 0.9, 0.5), (-2.4, 2.4, 0.9, 0.6),
                   (2.35, 2.5, 1.0, 0.7), (-1.1, 2.3, 0.6, 0.4), (1.1, 2.3, 0.7, 0.4)):
    board.append(slab("c", w, h, 0.05, 0.10, 0.20, 0.01, RUBBER, steps=1, at=(x, 0, z)))
for x, z, w, h in ((1.95, 3.55, 1.5, 1.0), (-1.9, 5.9, 1.5, 0.9), (-2.2, 4.2, 1.2, 1.5)):   # metal shields
    board.append(slab("shield", w, h, 0.08, 0.10, 0.24, 0.03, SHIELD, steps=3, at=(x, 0, z)))
rnd = random.Random(7)
taken = [(0.35, 4.25, 1.2, 1.2), (1.95, 3.55, 0.85, 0.6), (-1.9, 5.9, 0.85, 0.55), (-2.2, 4.2, 0.7, 0.85), (2.3, 5.9, .6, .4),
         (2.4, 4.9, .5, .55), (0.9, 6.1, .55, .35), (-2.4, 2.4, .55, .4), (2.35, 2.5, .6, .45), (-1.1, 2.3, .4, .3), (1.1, 2.3, .45, .3)]
small = 0
while small < 70:                                             # small parts between them, always in the same places
    x, z = rnd.uniform(-2.95, 2.95), rnd.uniform(1.95, 6.6)
    if any(abs(x - a) < c and abs(z - b) < d for a, b, c, d in taken):
        continue
    w, h = rnd.choice(((0.07, 0.13), (0.13, 0.07), (0.10, 0.18), (0.16, 0.16)))
    board.append(slab("p", w, h, 0.012, 0.10, 0.10 + rnd.uniform(0.04, 0.09), 0.008, rnd.choice((GOLD, RUBBER, SHIELD, CELL)), steps=1, at=(x, 0, z)))
    taken.append((x, z, w / 2 + 0.09, h / 2 + 0.09))
    small += 1
for x, z in ((-2.95, 6.55), (2.95, 6.55), (-2.95, 1.85), (2.95, 1.85)):
    board.append(disc("screw", 0.12, 0.08, 0.17, SHIELD, 0.02, 28, at=(x, 0, z)))
for i in range(12):
    board.append(slab("g", 0.10, 0.26, 0.02, 0.10, 0.135, 0.004, GOLD, steps=1, at=(-1.4 + i * 0.255, 0, 1.78)))
join("Board", board)
batt = [slab("Battery", 5.9, 7.4, 0.35, 0.05, 0.30, 0.05, CELL, steps=3, at=(0, 0, -2.9)),
        slab("tab", 0.9, 0.35, 0.06, 0.12, 0.18, 0.01, GOLD, steps=1, at=(0, 0, 0.95)),
        slab("label", 4.6, 2.3, 0.18, 0.28, 0.306, 0.004, PCB, steps=1, at=(0, 0, -3.6)),
        slab("rule", 4.0, 0.03, 0.01, 0.30, 0.31, 0.001, GOLD, steps=1, at=(0, 0, -3.1)),
        slab("rule", 3.2, 0.03, 0.01, 0.30, 0.31, 0.001, GOLD, steps=1, at=(-0.4, 0, -3.4)),
        slab("rule", 3.6, 0.03, 0.01, 0.30, 0.31, 0.001, GOLD, steps=1, at=(-0.2, 0, -3.7))]
join("Battery", batt)


def star_points(scale, seg=14):
    """The Lumis four-point star, from docs/design/icon/icon_full.svg, centered, radius 1 before scaling."""
    segs = [((50, 4), (52, 40), (60, 48), (96, 50)), ((96, 50), (60, 52), (52, 60), (50, 96)),
            ((50, 96), (48, 60), (40, 52), (4, 50)), ((4, 50), (40, 48), (48, 40), (50, 4))]
    out = []
    for p0, p1, p2, p3 in segs:
        for i in range(seg):
            t = i / seg
            q = [(1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d
                 for a, b, c, d in zip(p0, p1, p2, p3)]
            out.append(((q[0] - 50) / 46 * scale, (50 - q[1]) / 46 * scale))
    return out[::-1]                                          # counter-clockwise, like outline()


def flat_star(name, scale, y0, y1, material, at):
    p = star_points(scale)
    return loft(name, [[(x, y0, z) for x, z in p], [(x, y1, z) for x, z in p]], material, at=at, angle=30)


chip = [slab("Chip", 1.75, 1.75, 0.12, 0.10, 0.30, 0.03, CHIP, steps=2, at=(0.35, 0, 4.25)),
        flat_star("s", 0.62, 0.29, 0.32, STAR, (0.35, 0, 4.25))]
join("Chip", chip)

# ---- Back -----------------------------------------------------------------------------------------------------------
slab("BackGlass", W - 0.16, H - 0.16, R - 0.08, D / 2 - 0.05, D / 2 + 0.035, 0.045, BACK, steps=8)


def word(text, size, y, z):
    """The name on the back, in the app's heading font."""
    cu = bpy.data.curves.new("word", "FONT")
    cu.body, cu.size, cu.align_x, cu.extrude, cu.space_character = text, size, "CENTER", 0.006, 1.55
    cu.font = bpy.data.fonts.load(os.path.join(ROOT, "app", "assets", "fonts", "Jost-400.ttf"), check_existing=True)
    ob = bpy.data.objects.new("word", cu)
    scene.collection.objects.link(ob)
    ob.rotation_euler, ob.location = (math.radians(90), 0, math.radians(180)), (0, y, z)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.materials.clear()
    me.materials.append(MARK)
    out = bpy.data.objects.new("word", me)
    out.matrix_world = ob.matrix_world.copy()
    scene.collection.objects.link(out)
    bpy.data.objects.remove(ob, do_unlink=True)
    return out


mark = [flat_star("BackStar", 1.25, D / 2 + 0.03, D / 2 + 0.048, MARK, (0, 0, 0.3)), word("LUMIS", 0.46, D / 2 + 0.038, -5.9)]
join("BackStar", mark)
yb = D / 2 + 0.03
cx, cz = 1.72, H / 2 - 2.02                                   # seen from behind, the camera is top left
cam = [slab("CameraModule", 3.05, 3.15, 0.85, yb, yb + 0.17, 0.10, BUMP, steps=8, at=(cx, 0, cz))]
for dx, dz, r in ((0.68, 0.70, 0.62), (0.68, -0.70, 0.62), (-0.68, 0.0, 0.62)):
    p = (cx + dx, 0, cz + dz)
    t = yb + 0.38                                             # top of the ring
    edge = [(r - 0.035 * (1 - math.cos(a)), t - 0.035 * (1 - math.sin(a))) for a in [math.pi / 2 * i / 6 for i in range(7)]]
    cam += [lathe("ring", [(r + 0.03, yb + 0.14), (r, yb + 0.19)] + edge + [(r - 0.085, t), (r - 0.105, t - 0.02), (r - 0.105, t - 0.10)], RING, p, caps=(False, False)),
            lathe("barrel", [(r - 0.10, t - 0.05), (r - 0.10, t - 0.09), (r - 0.17, t - 0.09), (r - 0.18, t - 0.12), (r - 0.24, t - 0.12),
                             (r - 0.25, t - 0.15), (r - 0.31, t - 0.15), (0.24, t - 0.19), (0.0005, t - 0.19)], RUBBER, p, caps=(False, False)),
            lathe("trim", [(r - 0.175, t - 0.086), (r - 0.185, t - 0.083), (r - 0.195, t - 0.086)], RING, p, caps=(False, False)),
            lathe("core", [(0.27 * math.cos(a), t - 0.19 + 0.11 * math.sin(a)) for a in [math.pi / 2 * i / 12 * 0.999 for i in range(13)]], LENSCORE, p, caps=(False, False), angle=80),
            lathe("glass", [((r - 0.10) * math.cos(a), t - 0.045 + 0.03 * math.sin(a)) for a in [math.pi / 2 * i / 10 * 0.999 for i in range(11)]], LENS, p, caps=(False, False), angle=80)]
cam += [disc("flashring", 0.23, yb + 0.12, yb + 0.185, RING, 0.015, at=(cx - 0.68, 0, cz + 1.02)),
        disc("flash", 0.19, yb + 0.12, yb + 0.20, FLASH, 0.03, at=(cx - 0.68, 0, cz + 1.02)),
        disc("mic", 0.05, yb + 0.12, yb + 0.176, RUBBER, 0.006, 32, at=(cx - 0.68, 0, cz - 1.02))]
join("CameraModule", cam)

# ---- The solid star in the hero -------------------------------------------------------------------------------------
levels = 28
rings = []
for i in range(1, levels):
    s = math.sin(math.pi / 2 * i / levels) ** 0.85
    y = 0.30 * (1 - s) ** 0.72
    rings.append([(x * s, -y, z * s) for x, z in star_points(1.0, 36)])
rim = [(x, 0, z) for x, z in star_points(1.0, 36)]
back = [[(x, -y, z) for x, y, z in r] for r in rings[::-1]]
loft("HeroStar", rings + [rim] + back, STAR, at=(0, 0, 12), angle=70)

# ---- Clean normals, then export -------------------------------------------------------------------------------------
import bmesh  # noqa: E402

for o in scene.objects:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if o.name == "Screen" and bm.faces[:][0].normal.y > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    if o.name not in ("Screen", "HeroStar"):                  # keeps the flat faces flat next to rounded edges
        wn = o.modifiers.new("Weighted", "WEIGHTED_NORMAL")
        wn.keep_sharp, wn.weight = True, 60

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_active_scene=True, export_apply=True,
                          export_yup=True, export_animations=False, export_cameras=False, export_lights=False)
result = {"objects": [o.name for o in scene.objects], "faces": sum(len(o.data.polygons) for o in scene.objects),
          "kb": os.path.getsize(OUT) // 1024}

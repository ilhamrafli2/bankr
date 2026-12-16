"""
Morning Market — Cozy Southeast Asian Street Market Pack
Procedural low-poly asset builder for Blender 5.2 (headless).

Run:
  blender -b --python source/build_pack.py

Everything is generated from primitives with flat solid-color materials.
No external textures, no paid services. AI-assisted procedural authoring:
the geometry is authored in code (this script) and is fully reproducible.
Each prop is a single joined mesh, origin at its base center (z = 0),
real-world meter scale.
"""
import bpy
import math
import os
import json
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLB_DIR = os.path.join(ROOT, "exports", "glb")
OBJ_DIR = os.path.join(ROOT, "exports", "obj")
BLEND_DIR = os.path.join(ROOT, "exports", "blend")
PREVIEW_DIR = os.path.join(ROOT, "preview")
THUMB_DIR = os.path.join(PREVIEW_DIR, "thumbs")
for d in (GLB_DIR, OBJ_DIR, BLEND_DIR, PREVIEW_DIR, THUMB_DIR):
    os.makedirs(d, exist_ok=True)

# ---------------------------------------------------------------- scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
catalog = bpy.context.scene
catalog.name = "Catalog"
catalog.unit_settings.system = 'METRIC'
catalog.unit_settings.scale_length = 1.0

# ---------------------------------------------------------------- materials
_MATS = {}

def _srgb(hexstr):
    h = hexstr.lstrip('#')
    vals = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
                 for v in vals)

def mat(name, hexcolor, rough=0.85, alpha=1.0, emissive=None):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    rgb = _srgb(hexcolor)
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Alpha"].default_value = alpha
    if emissive:
        ergb = _srgb(emissive)
        bsdf.inputs["Emission Color"].default_value = (*ergb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 1.6
    m.diffuse_color = (*rgb, alpha)
    if alpha < 1.0:
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
    _MATS[name] = m
    return m

# palette (warm, cozy)
WOOD      = mat("Wood",        "#9A6B43")
WOOD_D    = mat("WoodDark",    "#6E4A2F")
WOOD_L    = mat("WoodLight",   "#C49A68")
BAMBOO    = mat("Bamboo",      "#D9B878")
CREAM     = mat("Cream",       "#F3E5C8")
WHITE     = mat("White",       "#FAF6EC")
RED       = mat("Red",         "#D64541")
RED_D     = mat("RedDark",     "#A93226")
GREEN     = mat("Green",       "#3E9B4F")
GREEN_D   = mat("GreenDark",   "#256B3A")
GREEN_L   = mat("GreenLight",  "#8FD07A")
TEAL      = mat("Teal",        "#2E8C8C")
BLUE      = mat("Blue",        "#3E7CB1")
YELLOW    = mat("Yellow",      "#F2C14E")
ORANGE    = mat("Orange",      "#EE8A2E")
PINK      = mat("Pink",        "#F2A7B8")
BROWN     = mat("Brown",       "#7A5230")
BLACK     = mat("Charcoal",    "#33302E")
GRAY      = mat("Gray",        "#9B958C")
GRAY_L    = mat("GrayLight",   "#CFC8BC")
METAL     = mat("Metal",       "#B9C0C4", rough=0.45)
METAL_D   = mat("MetalDark",   "#5B6165", rough=0.5)
TERRA     = mat("Terracotta",  "#C96F4A")
GLASS     = mat("Glass",       "#BFE3E8", rough=0.15, alpha=0.32)
TEA       = mat("Tea",         "#B5722A", rough=0.3, alpha=0.85)
BULB      = mat("BulbWarm",    "#FFE3A3", emissive="#FFC96B")
LEAF      = mat("Leaf",        "#4FA653")
LEAF_D    = mat("LeafDark",    "#35703F")
SAND      = mat("SandGround",  "#E8D3AC")
ASPHALT   = mat("Asphalt",     "#6B6660")
RUST      = mat("RustRoof",    "#B0623F")
RUST_TEAL = mat("RoofTeal",    "#5E8F8A")

# ---------------------------------------------------------------- primitives
PARTS = []

def _finish(obj, material, rot=(0, 0, 0), scale=(1, 1, 1)):
    obj.rotation_euler = rot
    obj.scale = scale
    if material:
        obj.data.materials.append(material)
    PARTS.append(obj)
    return obj

def box(loc, dims, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.active_object
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _finish(o, material, rot)

def cyl(loc, radius, depth, material, rot=(0, 0, 0), verts=14, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius,
                                        depth=depth, location=loc)
    return _finish(bpy.context.active_object, material, rot, scale)

def cone(loc, r1, r2, depth, material, rot=(0, 0, 0), verts=14, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2,
                                    depth=depth, location=loc)
    return _finish(bpy.context.active_object, material, rot, scale)

def sphere(loc, radius, material, scale=(1, 1, 1), rot=(0, 0, 0), seg=14):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(6, seg // 2),
                                         radius=radius, location=loc)
    o = bpy.context.active_object
    for p in o.data.polygons:
        p.use_smooth = True
    return _finish(o, material, rot, scale)

def torus(loc, major, minor, material, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                     major_segments=20, minor_segments=8,
                                     location=loc)
    o = bpy.context.active_object
    for p in o.data.polygons:
        p.use_smooth = True
    return _finish(o, material, rot, scale)

def tube(p1, p2, radius, material, verts=10):
    a, b = Vector(p1), Vector(p2)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius,
                                        depth=d.length, location=(a + b) / 2)
    o = bpy.context.active_object
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    if material:
        o.data.materials.append(material)
    PARTS.append(o)
    return o

D = math.radians
PROPS = {}

def finish_prop(name):
    """Join current PARTS into one mesh, origin at base center (0,0,0)."""
    global PARTS
    bpy.ops.object.select_all(action='DESELECT')
    for o in PARTS:
        o.select_set(True)
    bpy.context.view_layer.objects.active = PARTS[0]
    # bake part rotation/scale into meshes so the joined prop keeps the
    # authored orientation regardless of which part is active
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if len(PARTS) > 1:
        bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    obj.data.name = name + "_Mesh"
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR', center='MEDIAN')
    obj.location = (0, 0, 0)
    obj.rotation_euler = (0, 0, 0)
    PROPS[name] = obj
    PARTS = []
    return obj

# ---------------------------------------------------------------- prop builders
def crate_shell(w=0.55, d=0.4, h=0.3, material=WOOD_L, z0=0.0, cx=0.0, cy=0.0):
    t = 0.035
    box((cx, cy, z0 + t / 2), (w, d, t), material)
    for sx in (-1, 1):
        for i in range(3):
            z = z0 + 0.06 + i * (h - 0.1) / 2
            box((cx + sx * (w / 2 - t / 2), cy, z), (t, d, 0.055), material)
            box((cx, cy + sx * (d / 2 - t / 2), z), (w, t, 0.055), material)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((cx + sx * (w / 2 - t / 2), cy + sy * (d / 2 - t / 2), z0 + h / 2),
                (t * 1.4, t * 1.4, h), WOOD_D)

def pile(items, cx=0, cy=0, z0=0.0, r=0.16):
    """items: list of (radius, material, scale) spheres mounded in a pyramid."""
    n = len(items)
    ring = max(1, int(math.ceil(math.sqrt(n))))
    idx = 0
    layer = 0
    while idx < n:
        count = ring * ring if layer == 0 else max(1, (ring - layer) ** 2)
        span = r * 2 * (ring - layer) * 0.82
        placed = 0
        for i in range(ring - layer):
            for j in range(ring - layer):
                if idx >= n or placed >= count:
                    break
                rad, material, sc = items[idx]
                x = cx + (i / max(1, ring - layer - 1) - 0.5) * span if ring - layer > 1 else cx
                y = cy + (j / max(1, ring - layer - 1) - 0.5) * span if ring - layer > 1 else cy
                z = z0 + rad * sc[2] + layer * r * 1.15
                sphere((x, y, z), rad, material, scale=sc)
                idx += 1
                placed += 1
        layer += 1
        if layer > 4:
            break

def stall(name, awn_a, awn_b, goods):
    W, Dp, H = 2.3, 1.5, 2.35
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((sx * (W / 2 - 0.07), sy * (Dp / 2 - 0.07), H / 2),
                (0.09, 0.09, H), WOOD_D)
    # counter + front panel + side skirts
    box((0, -Dp / 2 + 0.42, 0.92), (W, 0.85, 0.07), WOOD_L)
    box((0, -Dp / 2 + 0.05, 0.45), (W, 0.06, 0.9), WOOD)
    for i in range(5):
        box((-W / 2 + 0.28 + i * 0.44, -Dp / 2 + 0.015, 0.45),
            (0.05, 0.03, 0.84), WOOD_D)
    box((0, Dp / 2 - 0.25, 1.25), (W - 0.2, 0.4, 0.06), WOOD_L)   # back shelf
    box((0, Dp / 2 - 0.06, 0.55), (W, 0.05, 1.1), WOOD)           # back panel
    # striped slanted awning
    n = 9
    for i in range(n):
        x = -W / 2 - 0.12 + (i + 0.5) * (W + 0.24) / n
        box((x, -0.08, H + 0.14), ((W + 0.24) / n - 0.012, Dp + 0.55, 0.045),
            awn_a if i % 2 == 0 else awn_b, rot=(D(-13), 0, 0))
    box((0, -Dp / 2 - 0.28, H - 0.12), (W + 0.24, 0.04, 0.22), awn_a)  # valance
    # hanging sign
    box((0, -Dp / 2 - 0.3, H - 0.42), (1.1, 0.04, 0.3), CREAM)
    box((0, -Dp / 2 - 0.325, H - 0.42), (0.92, 0.01, 0.1), awn_a)
    # goods on counter
    if goods == 'veg':
        for cx, items in ((-0.72, [(0.085, GREEN_L, (1, 1, 0.85))] * 9),
                          (0.0, [(0.075, RED, (1, 1, 0.9))] * 9),
                          (0.72, [(0.08, ORANGE, (1, 1, 1))] * 9)):
            crate_shell(0.6, 0.45, 0.2, WOOD_L, z0=0.955, cx=cx, cy=-0.33)
            pile(items, cx=cx, cy=-0.33, z0=1.12, r=0.085)
    elif goods == 'fruit':
        pile([(0.09, ORANGE, (1, 1, 1))] * 10, cx=-0.72, cy=-0.33, z0=0.96, r=0.09)
        pile([(0.095, RED, (1, 1, 0.92))] * 10, cx=0.0, cy=-0.33, z0=0.96, r=0.095)
        pile([(0.085, YELLOW, (1, 1, 1))] * 10, cx=0.72, cy=-0.33, z0=0.96, r=0.085)
        for cx in (-0.72, 0.0, 0.72):
            cyl((cx, -0.33, 0.985), 0.34, 0.05, BAMBOO, verts=18)
    else:  # warung food: pots, plates, bottles on counter
        cyl((-0.75, -0.35, 1.12), 0.2, 0.32, METAL, verts=16)
        cyl((-0.75, -0.35, 1.3), 0.21, 0.04, METAL_D, verts=16)
        sphere((-0.75, -0.35, 1.36), 0.05, BLACK)
        cyl((-0.25, -0.35, 1.06), 0.16, 0.2, TERRA, verts=16)
        for i in range(4):
            cyl((0.35, -0.4, 0.985 + i * 0.035), 0.15, 0.025, WHITE, verts=16)
        for i, m in enumerate((RED, BROWN, GREEN)):
            cyl((0.75 + i * 0.16, -0.35, 1.06), 0.045, 0.2, m, verts=10)
            cyl((0.75 + i * 0.16, -0.35, 1.19), 0.025, 0.06, BLACK, verts=8)
    finish_prop(name)

stall("Stall_Vegetable", GREEN, WHITE, 'veg')
stall("Stall_Fruit", RED, CREAM, 'fruit')
stall("Stall_WarungFood", TEAL, CREAM, 'food')

def wheel(cx, cy, cz, r, tire=BLACK, hub=METAL_D):
    torus((cx, cy, cz), r, r * 0.09, tire, rot=(0, D(90), 0))
    cyl((cx, cy, cz), r * 0.16, 0.07, hub, rot=(0, D(90), 0), verts=10)
    for a in range(0, 360, 45):
        tube((cx, cy, cz),
             (cx, cy + r * 0.92 * math.cos(D(a)), cz + r * 0.92 * math.sin(D(a))),
             0.012, METAL)

# gerobak bakso (meatball soup cart)
box((0, 0, 0.95), (1.7, 0.75, 0.85), TEAL)
box((0, -0.39, 0.95), (1.5, 0.03, 0.6), CREAM)
box((0, -0.405, 1.08), (1.2, 0.01, 0.16), RED)
box((0, 0, 1.42), (1.78, 0.83, 0.07), WOOD_L)
# glass case with meatballs
for sx in (-1, 1):
    for sy in (-1, 1):
        box((-0.45 + sx * 0.34, sy * 0.28, 1.78), (0.04, 0.04, 0.66), WOOD_D)
box((-0.45, 0, 2.13), (0.76, 0.64, 0.05), WOOD_D)
box((-0.45, -0.29, 1.78), (0.68, 0.015, 0.6), GLASS)
box((-0.45, 0.29, 1.78), (0.68, 0.015, 0.6), GLASS)
box((-0.8, 0, 1.78), (0.015, 0.56, 0.6), GLASS)
box((-0.45, 0, 1.72), (0.66, 0.54, 0.03), WOOD_L)
pile([(0.055, BROWN, (1, 1, 1))] * 12, cx=-0.45, cy=0, z0=1.74, r=0.055)
# big soup pot + stove chimney
cyl((0.48, 0, 1.68), 0.27, 0.45, METAL, verts=18)
cyl((0.48, 0, 1.93), 0.28, 0.05, METAL_D, verts=18)
sphere((0.48, 0, 1.99), 0.05, BLACK)
cyl((0.82, 0.25, 1.85), 0.05, 0.8, METAL_D, verts=10)
cone((0.82, 0.25, 2.3), 0.09, 0.04, 0.12, METAL_D, verts=10)
wheel(-0.55, -0.42, 0.42, 0.42)
wheel(-0.55, 0.42, 0.42, 0.42)
for sy in (-1, 1):
    tube((0.75, sy * 0.3, 0.75), (0.85, sy * 0.3, 0.02), 0.03, WOOD_D)
    tube((0.8, sy * 0.32, 1.25), (1.35, sy * 0.32, 1.05), 0.028, WOOD_D)
tube((1.35, -0.32, 1.05), (1.35, 0.32, 1.05), 0.028, WOOD_D)
# small canopy
for sx in (-1, 1):
    tube((sx * 0.8, 0.32, 1.45), (sx * 0.8, 0.32, 2.55), 0.025, BAMBOO)
box((0, 0, 2.58), (2.0, 1.15, 0.04), RED, rot=(D(-6), 0, 0))
box((0, -0.55, 2.44), (2.0, 0.03, 0.16), CREAM)
finish_prop("Cart_GerobakBakso")

# gerobak sayur (vegetable push cart)
box((0, 0, 0.82), (1.9, 0.95, 0.08), WOOD, rot=(D(-7), 0, 0))
for sx in (-1, 1):
    box((sx * 0.93, 0, 0.95), (0.05, 0.95, 0.3), WOOD_D)
box((0, -0.47, 0.9), (1.9, 0.05, 0.28), WOOD_D)
box((0, 0.47, 1.02), (1.9, 0.05, 0.28), WOOD_D)
box((0, 0, 0.45), (1.6, 0.7, 0.5), WOOD)
pile([(0.08, GREEN_L, (1, 1, 0.85))] * 9, cx=-0.6, cy=0, z0=0.92, r=0.08)
pile([(0.07, RED, (1, 1, 0.9))] * 9, cx=0.05, cy=-0.05, z0=0.92, r=0.07)
pile([(0.075, ORANGE, (1, 1, 1))] * 9, cx=0.65, cy=0.02, z0=0.92, r=0.075)
wheel(-0.5, -0.52, 0.45, 0.45)
wheel(-0.5, 0.52, 0.45, 0.45)
for sy in (-1, 1):
    tube((0.8, sy * 0.35, 0.6), (0.9, sy * 0.35, 0.02), 0.03, WOOD_D)
    tube((0.9, sy * 0.4, 1.0), (1.45, sy * 0.4, 0.95), 0.028, BAMBOO)
finish_prop("Cart_GerobakSayur")

# table / bench / plastic chair
for sx in (-1, 1):
    for sy in (-1, 1):
        box((sx * 0.55, sy * 0.32, 0.36), (0.07, 0.07, 0.72), WOOD_D)
box((0, 0, 0.75), (1.3, 0.8, 0.06), WOOD_L)
for i in range(4):
    box((-0.48 + i * 0.32, 0, 0.785), (0.02, 0.76, 0.012), WOOD)
box((0, -0.32, 0.62), (1.1, 0.04, 0.1), WOOD)
box((0, 0.32, 0.62), (1.1, 0.04, 0.1), WOOD)
finish_prop("Table_Wood")

box((0, 0, 0.46), (1.5, 0.38, 0.06), WOOD_L)
box((0, 0.2, 0.78), (1.5, 0.05, 0.14), WOOD)
box((0, 0.2, 0.62), (1.5, 0.04, 0.1), WOOD)
for sx in (-1, 1):
    box((sx * 0.65, 0, 0.22), (0.08, 0.34, 0.44), WOOD_D)
    box((sx * 0.65, 0.19, 0.62), (0.07, 0.06, 0.72), WOOD_D)
finish_prop("Bench_Wood")

box((0, 0, 0.45), (0.46, 0.44, 0.05), RED)
for sx in (-1, 1):
    for sy in (-1, 1):
        box((sx * 0.19, sy * 0.18, 0.22), (0.055, 0.055, 0.45), RED_D,
            rot=(D(sy * 5), D(-sx * 5), 0))
for i in range(4):
    box((-0.165 + i * 0.11, 0.24, 0.68), (0.06, 0.04, 0.42), RED, rot=(D(-9), 0, 0))
box((0, 0.275, 0.9), (0.46, 0.045, 0.1), RED, rot=(D(-9), 0, 0))
finish_prop("Chair_Plastic")

crate_shell(0.6, 0.45, 0.34, WOOD_L)
finish_prop("Crate_Wood")

# bamboo basket
cone((0, 0, 0.19), 0.24, 0.32, 0.38, BAMBOO, verts=16)
torus((0, 0, 0.39), 0.315, 0.025, WOOD)
torus((0, 0, 0.2), 0.285, 0.018, WOOD)
torus((0, 0, 0.42), 0.3, 0.022, WOOD_D, rot=(0, D(90), 0), scale=(1, 1, 1))
cyl((0, 0, 0.36), 0.29, 0.03, GREEN_L, verts=16)
pile([(0.07, GREEN, (1, 1, 0.8))] * 6, z0=0.37, r=0.07)
finish_prop("Basket_Bamboo")

# rice sack
sphere((0, 0, 0.34), 0.34, CREAM, scale=(1, 0.82, 1.05))
torus((0, 0, 0.62), 0.13, 0.035, mat("SackStripe", "#7FB069"))
cone((0, 0, 0.74), 0.13, 0.05, 0.2, CREAM, verts=12)
box((0, -0.27, 0.36), (0.34, 0.02, 0.22), GREEN)
box((0, -0.285, 0.36), (0.24, 0.01, 0.07), WHITE)
finish_prop("Sack_Rice")

# analog market scale
box((0, 0, 0.07), (0.42, 0.34, 0.14), TEAL)
cyl((0, 0.05, 0.38), 0.035, 0.5, METAL_D, verts=10)
cyl((0, -0.06, 0.52), 0.16, 0.07, METAL, rot=(D(90), 0, 0), verts=20)
cyl((0, -0.1, 0.52), 0.135, 0.02, WHITE, rot=(D(90), 0, 0), verts=20)
box((0.03, -0.115, 0.56), (0.015, 0.01, 0.11), RED, rot=(0, 0, D(-35)))
sphere((0, -0.115, 0.52), 0.02, BLACK)
cyl((0, 0.05, 0.68), 0.2, 0.035, METAL, verts=18)
pile([(0.06, RED, (1, 1, 0.9))] * 5, cy=0.05, z0=0.7, r=0.06)
finish_prop("Scale_Analog")

# market umbrella
cyl((0, 0, 1.15), 0.035, 2.3, WOOD_D, verts=10)
cone((0, 0, 0.12), 0.3, 0.36, 0.24, GRAY, verts=14)
cone((0, 0, 2.42), 1.25, 0.06, 0.52, RED, verts=8)
cone((0, 0, 2.56), 0.82, 0.05, 0.4, CREAM, verts=8, rot=(0, 0, D(22.5)))
for i in range(8):
    a = D(i * 45 + 22.5)
    sphere((math.cos(a) * 1.22, math.sin(a) * 1.22, 2.18), 0.09,
           CREAM if i % 2 else RED, scale=(1, 1, 0.55))
sphere((0, 0, 2.74), 0.06, YELLOW)
finish_prop("Umbrella_Market")

# paper lantern (tassel tip at z=0)
sphere((0, 0, 0.47), 0.24, RED, scale=(1, 1, 0.88), seg=16)
for i, z in enumerate((0.31, 0.47, 0.63)):
    torus((0, 0, z), 0.225 - abs(i - 1) * 0.045, 0.012, RED_D)
cyl((0, 0, 0.7), 0.09, 0.05, YELLOW, verts=12)
cyl((0, 0, 0.24), 0.09, 0.05, YELLOW, verts=12)
tube((0, 0, 0.72), (0, 0, 0.95), 0.012, BLACK)
for i in range(5):
    tube(((i - 2) * 0.02, 0, 0.22), ((i - 2) * 0.035, 0, 0.01), 0.008, YELLOW)
finish_prop("Lantern_Paper")

# hanging bulb lamp
tube((0, 0, 0.62), (0, 0, 1.0), 0.012, BLACK)
cone((0, 0, 0.52), 0.24, 0.07, 0.2, TEAL, verts=16)
sphere((0, 0, 0.38), 0.085, BULB)
cyl((0, 0, 0.48), 0.035, 0.07, METAL_D, verts=10)
finish_prop("Lamp_HangingBulb")

# A-frame menu board
for s in (-1, 1):
    box((0, s * 0.17, 0.48), (0.72, 0.045, 0.95), mat("Chalkboard", "#2F4F45"),
        rot=(D(s * 14), 0, 0))
    box((0, s * 0.205, 0.82), (0.78, 0.03, 0.09), WOOD, rot=(D(s * 14), 0, 0))
    box((0, s * 0.115, 0.14), (0.78, 0.03, 0.09), WOOD, rot=(D(s * 14), 0, 0))
for i, w in enumerate((0.44, 0.52, 0.36, 0.48)):
    box((-0.04, -0.225 + i * 0.004, 0.68 - i * 0.15), (w, 0.012, 0.035), WHITE,
        rot=(D(-14), 0, 0))
box((0, -0.215, 0.86), (0.4, 0.012, 0.07), YELLOW, rot=(D(-14), 0, 0))
finish_prop("Sign_MenuBoard")

# glass display case (etalase)
box((0, 0, 0.32), (1.25, 0.55, 0.64), TEAL)
box((0, -0.285, 0.32), (1.05, 0.02, 0.44), CREAM)
box((0, 0, 0.67), (1.3, 0.6, 0.05), WOOD_L)
for sx in (-1, 1):
    for sy in (-1, 1):
        box((sx * 0.6, sy * 0.26, 1.02), (0.045, 0.045, 0.66), METAL_D)
box((0, 0, 1.38), (1.3, 0.6, 0.06), RED)
box((0, -0.27, 1.02), (1.16, 0.015, 0.62), GLASS)
box((0, 0.27, 1.02), (1.16, 0.015, 0.62), GLASS)
box((-0.61, 0, 1.02), (0.015, 0.5, 0.62), GLASS)
box((0.61, 0, 1.02), (0.015, 0.5, 0.62), GLASS)
box((0, 0, 1.03), (1.16, 0.5, 0.025), WHITE)
food_cols = [ORANGE, GREEN_L, RED, YELLOW, BROWN, PINK]
for i, m in enumerate(food_cols):
    x = -0.45 + (i % 3) * 0.45
    z = 0.72 if i < 3 else 1.07
    cyl((x, 0, z + 0.015), 0.17, 0.03, METAL, verts=14)
    pile([(0.055, m, (1, 1, 0.75))] * 5, cx=x, z0=z + 0.03, r=0.055)
finish_prop("DisplayCase_Glass")

# portable stove + pot + wok + kettle
box((0, 0, 0.16), (0.52, 0.42, 0.32), METAL_D)
box((0, -0.22, 0.14), (0.4, 0.02, 0.18), BLACK)
cyl((-0.12, -0.24, 0.14), 0.045, 0.05, RED, rot=(D(90), 0, 0), verts=12)
cyl((0.12, -0.24, 0.14), 0.045, 0.05, BLACK, rot=(D(90), 0, 0), verts=12)
torus((0, 0, 0.35), 0.16, 0.025, BLACK)
for a in range(0, 360, 90):
    box((math.cos(D(a)) * 0.15, math.sin(D(a)) * 0.15, 0.38),
        (0.05, 0.05, 0.05), BLACK)
finish_prop("Stove_Portable")

cyl((0, 0, 0.2), 0.26, 0.4, METAL, verts=18)
torus((0, 0, 0.41), 0.26, 0.02, METAL_D)
sphere((0, 0, 0.44), 0.25, METAL, scale=(1, 1, 0.32), seg=18)
sphere((0, 0, 0.54), 0.045, BLACK)
for sx in (-1, 1):
    torus((sx * 0.28, 0, 0.3), 0.07, 0.018, METAL_D, rot=(0, D(90), 0))
finish_prop("Pot_Large")

sphere((0, 0, 0.16), 0.3, BLACK, scale=(1, 1, 0.42), seg=18)
torus((0, 0, 0.27), 0.29, 0.018, METAL_D)
cyl((0, 0, 0.24), 0.24, 0.03, mat("FriedRice", "#E8B04B"), verts=16)
pile([(0.035, GREEN_L, (1, 1, 0.7))] * 6, z0=0.26, r=0.035)
tube((0.28, 0, 0.26), (0.62, 0, 0.36), 0.025, WOOD_D)
finish_prop("Wok_Frying")

sphere((0, 0, 0.17), 0.2, METAL, scale=(1, 1, 0.92), seg=16)
cyl((0, 0, 0.36), 0.09, 0.05, METAL_D, verts=12)
sphere((0, 0, 0.41), 0.04, BLACK)
cone((0.24, 0, 0.24), 0.055, 0.025, 0.24, METAL, rot=(0, D(-55), 0), verts=10)
torus((-0.05, 0, 0.42), 0.15, 0.02, BLACK, rot=(0, 0, 0), scale=(1, 0.25, 1))
finish_prop("Kettle_Teko")

# tea glass, plate, bottles
cone((0, 0, 0.09), 0.045, 0.06, 0.18, GLASS, verts=14)
cone((0, 0, 0.085), 0.04, 0.054, 0.15, TEA, verts=14)
cyl((0, 0, 0.165), 0.055, 0.012, mat("TeaTop", "#D99A4E"), verts=14)
finish_prop("Glass_Tea")

cyl((0, 0, 0.025), 0.17, 0.035, WHITE, verts=18)
torus((0, 0, 0.045), 0.155, 0.018, mat("PlateRim", "#7FB3C8"))
cone((0.02, 0.02, 0.11), 0.1, 0.015, 0.13, WHITE, verts=14)
sphere((-0.09, -0.06, 0.07), 0.055, BROWN, scale=(1, 1, 0.75))
sphere((0.09, -0.08, 0.065), 0.05, RED, scale=(1, 1, 0.7))
sphere((-0.02, 0.11, 0.06), 0.045, GREEN_L, scale=(1, 1, 0.65))
finish_prop("Plate_RiceMeal")

def bottle(name, body_mat, cap_mat, label_mat, h=0.3):
    cyl((0, 0, h * 0.36), 0.055, h * 0.72, body_mat, verts=14)
    cone((0, 0, h * 0.8), 0.055, 0.022, h * 0.16, body_mat, verts=14)
    cyl((0, 0, h * 0.93), 0.024, h * 0.14, cap_mat, verts=10)
    cyl((0, 0, h * 0.38), 0.057, h * 0.34, label_mat, verts=14)
    finish_prop(name)

bottle("Bottle_SoySauce", mat("SoyDark", "#3B2416"), RED, YELLOW, 0.32)
bottle("Bottle_ChiliSauce", RED, WHITE, CREAM, 0.28)

# produce piles
crate_shell(0.6, 0.45, 0.24, BAMBOO)
for i in range(26):
    a = (i * 137.5) % 360
    rr = 0.05 + (i % 5) * 0.045
    x, y = math.cos(D(a)) * rr * 1.15, math.sin(D(a)) * rr * 0.8
    z = 0.26 + (i % 3) * 0.035
    cone((x, y, z), 0.02, 0.004, 0.13, RED, verts=8,
         rot=(D(75), 0, D(a)))
    sphere((x, y, z + 0.02), 0.016, GREEN_D)
finish_prop("Veg_ChiliPile")

cyl((0, 0, 0.035), 0.36, 0.07, BAMBOO, verts=18)
torus((0, 0, 0.075), 0.35, 0.02, WOOD)
pile([(0.075, RED, (1, 1, 0.88))] * 12, z0=0.07, r=0.075)
for i in range(7):
    a = D(i * 51)
    cone((math.cos(a) * 0.13, math.sin(a) * 0.13, 0.3), 0.03, 0.005, 0.04,
         GREEN_D, verts=6)
finish_prop("Veg_TomatoPile")

cyl((0, 0, 0.035), 0.38, 0.07, BAMBOO, verts=18)
pile([(0.11, GREEN_L, (1, 1, 0.82))] * 7, z0=0.07, r=0.11)
finish_prop("Veg_CabbagePile")

crate_shell(0.55, 0.4, 0.26, WOOD_L)
for i in range(9):
    x = -0.18 + (i % 3) * 0.18
    y = -0.1 + (i // 3) * 0.1
    cone((x, y, 0.36), 0.035, 0.006, 0.3, ORANGE, verts=10,
         rot=(D(18), D(-12), 0))
    for k in range(3):
        cone((x + 0.05, y - 0.03, 0.55), 0.02, 0.003, 0.14, GREEN, verts=6,
             rot=(D(-25 + k * 22), D(15), 0))
finish_prop("Veg_CarrotBunch")

# fruit
cyl((0, 0, 0.03), 0.3, 0.06, BAMBOO, verts=16)
for i in range(7):
    a = D(i * 51 + 10)
    for s in range(4):
        t = s / 3
        rr = 0.05 + t * 0.17
        sphere((math.cos(a) * rr, math.sin(a) * rr, 0.09 + math.sin(t * 2.4) * 0.16),
               0.052 - t * 0.016, YELLOW, scale=(2.3, 0.72, 0.72),
               rot=(0, D(-25 + t * 40), a))
cyl((0, 0, 0.16), 0.035, 0.12, BROWN, verts=8)
finish_prop("Fruit_BananaBunch")

cyl((0, 0, 0.035), 0.36, 0.07, BAMBOO, verts=18)
torus((0, 0, 0.075), 0.35, 0.02, WOOD)
pile([(0.078, ORANGE, (1, 1, 0.95))] * 12, z0=0.07, r=0.078)
finish_prop("Fruit_OrangePile")

sphere((-0.12, 0, 0.27), 0.28, GREEN_D, scale=(1.15, 0.95, 0.95), seg=18)
for i in range(5):
    torus((-0.12, 0, 0.27), 0.272, 0.014, GREEN_L,
          rot=(0, D(90), D(i * 36)), scale=(1, 1, 1))
sphere((0.38, 0.05, 0.13), 0.24, GREEN_D, scale=(1, 1, 0.55), seg=18)
cyl((0.38, 0.05, 0.245), 0.2, 0.03, mat("MelonRed", "#E84A5F"), verts=18)
torus((0.38, 0.05, 0.25), 0.205, 0.018, CREAM)
for i in range(8):
    a = D(i * 47)
    sphere((0.38 + math.cos(a) * 0.11, 0.05 + math.sin(a) * 0.11, 0.265),
           0.012, BLACK, scale=(1, 1, 0.5))
tube((-0.12, 0, 0.53), (-0.08, 0, 0.62), 0.018, BROWN)
finish_prop("Fruit_Watermelon")

sphere((0, 0, 0.24), 0.19, mat("PineappleSkin", "#D9A441"),
       scale=(0.92, 0.92, 1.25), seg=14)
for i, z in enumerate((0.12, 0.24, 0.36)):
    torus((0, 0, z), 0.165 - abs(i - 1) * 0.02, 0.012, BROWN)
for i in range(7):
    a = D(i * 51)
    cone((math.cos(a) * 0.07, math.sin(a) * 0.07, 0.58), 0.045, 0.004, 0.34,
         GREEN, verts=6, rot=(D(28) * math.sin(a), D(-28) * math.cos(a), 0),
         scale=(1, 0.35, 1))
cone((0, 0, 0.62), 0.04, 0.004, 0.36, GREEN_D, verts=6, scale=(1, 0.35, 1))
finish_prop("Fruit_Pineapple")

# fish tray
box((0, 0, 0.05), (0.85, 0.5, 0.07), METAL)
box((0, 0, 0.1), (0.78, 0.43, 0.03), mat("Ice", "#DFF2F5"))
for i, (fx, fy, rz) in enumerate(((-0.05, -0.13, 4), (0.02, 0.02, -3), (-0.03, 0.16, 6))):
    sphere((fx, fy, 0.16), 0.3, mat("FishSilver", "#A8C3CC"),
           scale=(1, 0.22, 0.3), rot=(0, 0, D(rz)), seg=14)
    cone((fx - 0.36, fy, 0.16), 0.09, 0.01, 0.16, TEAL, verts=4,
         rot=(0, D(90), D(rz)), scale=(1, 0.25, 1))
    sphere((fx + 0.22, fy - 0.055, 0.2), 0.018, BLACK)
    torus((fx + 0.1, fy, 0.16), 0.085, 0.01, TEAL, rot=(0, D(90), 0),
          scale=(1, 1, 0.75))
finish_prop("Fish_Tray")

# egg tray
box((0, 0, 0.04), (0.52, 0.38, 0.07), mat("EggTray", "#C9A87C"))
for i in range(4):
    for j in range(3):
        x, y = -0.18 + i * 0.12, -0.12 + j * 0.12
        cone((x, y, 0.09), 0.045, 0.02, 0.05, mat("EggTrayDark", "#B08D5F"), verts=8)
        sphere((x, y, 0.14), 0.042, mat("EggShell", "#E8C39A") if (i + j) % 3 else WHITE,
               scale=(0.88, 0.88, 1.12))
finish_prop("Egg_Tray")

# bread crate
crate_shell(0.62, 0.45, 0.26, WOOD_L)
for i, (x, y, rz) in enumerate(((-0.15, -0.1, 8), (0.16, -0.09, -6),
                                 (-0.14, 0.11, -4), (0.15, 0.11, 10))):
    sphere((x, y, 0.33), 0.16, mat("BreadCrust", "#D99A55"),
           scale=(1, 0.62, 0.55), rot=(0, 0, D(rz)), seg=14)
    for k in range(3):
        box((x - 0.07 + k * 0.07, y, 0.415), (0.018, 0.09, 0.012), CREAM,
            rot=(0, 0, D(rz + 25)))
finish_prop("Bread_Loaves")

# traditional cakes tray
cyl((0, 0, 0.03), 0.42, 0.05, BAMBOO, verts=20)
torus((0, 0, 0.06), 0.41, 0.018, WOOD)
# lapis legit layered slices
for i in range(3):
    for layer in range(5):
        box((-0.22 + i * 0.13, -0.16, 0.09 + layer * 0.028), (0.11, 0.16, 0.026),
            mat("LapisLight", "#E8B96A") if layer % 2 == 0 else BROWN)
# klepon (green balls with coconut)
pile([(0.045, GREEN, (1, 1, 0.9))] * 8, cx=0.2, cy=-0.15, z0=0.055, r=0.045)
# onde-onde (sesame balls)
pile([(0.05, mat("Onde", "#C98A4B"), (1, 1, 0.95))] * 7, cx=-0.18, cy=0.18, z0=0.055, r=0.05)
# pink/white steamed cakes
for i, m in enumerate((PINK, WHITE, PINK, WHITE)):
    cone((0.08 + i * 0.11, 0.2, 0.1), 0.05, 0.035, 0.09, m, verts=12)
finish_prop("Cake_KueTray")

# bicycle
def bike_wheel(cx):
    torus((cx, 0, 0.36), 0.34, 0.028, BLACK, rot=(D(90), 0, 0))
    cyl((cx, 0, 0.36), 0.035, 0.06, METAL_D, rot=(D(90), 0, 0), verts=10)
    for a in range(0, 360, 30):
        tube((cx, 0, 0.36),
             (cx + 0.32 * math.cos(D(a)), 0, 0.36 + 0.32 * math.sin(D(a))),
             0.006, METAL)
bike_wheel(-0.58)
bike_wheel(0.58)
FRAME = mat("BikeFrame", "#C0392B")
tube((-0.58, 0, 0.36), (-0.12, 0, 0.38), 0.024, FRAME)   # chain stay
tube((-0.12, 0, 0.38), (-0.22, 0, 0.88), 0.024, FRAME)   # seat tube
tube((-0.58, 0, 0.36), (-0.22, 0, 0.88), 0.02, FRAME)    # seat stay
tube((-0.22, 0, 0.88), (0.42, 0, 0.92), 0.024, FRAME)    # top tube
tube((-0.12, 0, 0.38), (0.46, 0, 0.84), 0.026, FRAME)    # down tube
tube((0.46, 0, 0.84), (0.58, 0, 0.36), 0.02, METAL_D)    # fork
tube((0.42, 0, 0.92), (0.46, 0, 0.84), 0.028, FRAME)     # head tube
tube((0.42, 0, 0.92), (0.4, 0, 1.04), 0.02, METAL_D)     # stem
tube((0.4, -0.24, 1.05), (0.4, 0.24, 1.05), 0.018, METAL_D)
for sy in (-1, 1):
    cyl((0.4, sy * 0.26, 1.05), 0.025, 0.09, BROWN, rot=(D(90), 0, 0), verts=8)
box((-0.24, 0, 0.94), (0.26, 0.13, 0.06), BROWN, rot=(0, D(-4), 0))  # saddle
cyl((-0.12, 0, 0.38), 0.09, 0.03, METAL_D, rot=(D(90), 0, 0), verts=14)
for sy in (-1, 1):
    tube((-0.12, sy * 0.05, 0.38), (-0.12 + sy * 0.12, sy * 0.1, 0.38 - sy * 0.12),
         0.015, METAL_D)
    box((-0.12 + sy * 0.14, sy * 0.13, 0.38 - sy * 0.13), (0.14, 0.07, 0.025), BLACK)
# front basket
cone((0.72, 0, 0.82), 0.16, 0.21, 0.26, BAMBOO, verts=4, rot=(0, 0, D(45)),
     scale=(1, 1.25, 1))
torus((0.72, 0, 0.96), 0.2, 0.018, WOOD, scale=(1, 1.25, 1))
pile([(0.06, GREEN_L, (1, 1, 0.8)), (0.06, RED, (1, 1, 0.9)),
      (0.06, ORANGE, (1, 1, 1))], cx=0.72, z0=0.94, r=0.06)
# rear rack + kickstand
box((-0.5, 0, 0.78), (0.42, 0.24, 0.03), METAL_D)
tube((-0.3, 0, 0.36), (-0.42, 0.18, 0.02), 0.014, METAL_D)
finish_prop("Bicycle_City")

# shade tree
cone((0, 0, 0.85), 0.2, 0.11, 1.7, BROWN, verts=10)
for a in (20, 140, 260):
    tube((0, 0, 1.55), (math.cos(D(a)) * 0.75, math.sin(D(a)) * 0.75, 2.25),
         0.06, BROWN)
for (x, y, z, r, m) in ((0, 0, 2.75, 1.05, LEAF), (-0.8, 0.25, 2.35, 0.72, LEAF_D),
                        (0.82, -0.2, 2.4, 0.75, LEAF), (0.15, 0.75, 2.45, 0.68, GREEN_L),
                        (-0.25, -0.75, 2.4, 0.7, LEAF_D), (0.45, 0.45, 3.1, 0.62, GREEN_L)):
    sphere((x, y, z), r, m, scale=(1, 1, 0.82), seg=12)
for i in range(10):
    a = D(i * 67)
    sphere((math.cos(a) * 0.95, math.sin(a) * 0.95, 2.35 + (i % 3) * 0.3),
           0.07, ORANGE)
finish_prop("Tree_Shade")

# potted plant
cone((0, 0, 0.2), 0.2, 0.28, 0.4, TERRA, verts=14)
torus((0, 0, 0.41), 0.275, 0.03, mat("TerraDark", "#A95535"))
cyl((0, 0, 0.4), 0.25, 0.04, BROWN, verts=14)
for i in range(9):
    a = D(i * 40)
    cone((math.cos(a) * 0.14, math.sin(a) * 0.14, 0.68), 0.07, 0.005, 0.55,
         LEAF if i % 2 else LEAF_D, verts=6,
         rot=(D(32) * math.sin(a), D(-32) * math.cos(a), 0), scale=(1, 0.4, 1))
sphere((0, 0, 0.62), 0.13, GREEN_L, scale=(1, 1, 0.8))
finish_prop("Plant_Pot")

# bamboo fence
for i in range(11):
    x = -1.0 + i * 0.2
    h = 1.05 + (0.07 if i % 2 else 0.0)
    cyl((x, 0, h / 2), 0.045, h, BAMBOO if i % 2 else mat("BambooAlt", "#C9A85E"),
        verts=10)
    sphere((x, 0, h), 0.045, BAMBOO, scale=(1, 1, 0.6))
for z in (0.3, 0.78):
    tube((-1.08, -0.055, z), (1.08, -0.055, z), 0.028, WOOD_D)
finish_prop("Fence_Bamboo")

# sidewalk tile
box((0, 0, 0.05), (2.0, 2.0, 0.1), GRAY_L)
box((0, 0, 0.105), (1.86, 1.86, 0.015), GRAY)
for i in range(4):
    for j in range(4):
        if (i + j) % 2 == 0:
            box((-0.7 + i * 0.467, -0.7 + j * 0.467, 0.115),
                (0.42, 0.42, 0.012), mat("PavingWarm", "#D8C6A8"))
box((0, -0.93, 0.11), (2.0, 0.1, 0.03), YELLOW)
finish_prop("Tile_Sidewalk")

# modular warung wall
box((0, 0, 1.3), (3.0, 0.16, 2.6), mat("WallCream", "#F0DFC0"))
box((0, -0.09, 0.18), (3.0, 0.03, 0.36), TEAL)
box((0, -0.09, 2.48), (3.0, 0.03, 0.24), RED)
# window with shutters
box((-0.85, -0.1, 1.55), (0.95, 0.05, 1.05), mat("WindowDark", "#3A4A52"))
box((-0.85, -0.13, 1.55), (0.06, 0.03, 1.05), WOOD_D)
box((-0.85, -0.13, 1.55), (0.95, 0.03, 0.06), WOOD_D)
for sx in (-1, 1):
    box((-0.85 + sx * 0.72, -0.11, 1.55), (0.42, 0.04, 1.05), TEAL)
    for k in range(4):
        box((-0.85 + sx * 0.72, -0.135, 1.2 + k * 0.24), (0.34, 0.015, 0.05), GREEN_D)
box((-0.85, -0.16, 0.98), (1.15, 0.16, 0.07), WOOD_L)
# door
box((0.95, -0.1, 1.02), (0.85, 0.05, 2.04), WOOD)
for i in range(3):
    box((0.68 + i * 0.27, -0.135, 1.02), (0.04, 0.02, 1.9), WOOD_D)
sphere((0.62, -0.16, 1.02), 0.04, YELLOW)
box((0.95, -0.12, 2.18), (1.0, 0.04, 0.16), CREAM)
finish_prop("Wall_WarungModular")

# corrugated roof tile
box((0, 0, 0.03), (3.0, 2.2, 0.05), RUST_TEAL)
for i in range(15):
    x = -1.4 + i * 0.2
    cyl((x, 0, 0.06), 0.055, 2.2, RUST if i % 4 == 2 else RUST_TEAL,
        rot=(D(90), 0, 0), verts=10)
cyl((0, 1.08, 0.1), 0.09, 3.0, RUST, rot=(0, D(90), 0), verts=10)
finish_prop("Roof_CorrugatedTile")

# utility pole with sagging wires
cone((0, 0, 2.6), 0.13, 0.09, 5.2, mat("PoleConcrete", "#A39B8F"), verts=10)
box((0, 0, 4.75), (1.7, 0.09, 0.11), WOOD_D)
box((0, 0, 4.3), (1.3, 0.08, 0.1), WOOD_D)
for x in (-0.75, -0.25, 0.25, 0.75):
    cyl((x, 0, 4.88), 0.045, 0.14, WHITE, verts=8)
cyl((0.32, 0.22, 3.85), 0.24, 0.65, METAL_D, verts=14)
for x in (-0.75, 0.75):
    pts = [(x, -2.2, 4.55), (x, -1.1, 4.78), (x, 0, 4.92),
           (x, 1.1, 4.78), (x, 2.2, 4.55)]
    for a, b in zip(pts, pts[1:]):
        tube(a, b, 0.014, BLACK)
finish_prop("UtilityPole")

# trash bin + bucket
cone((0, 0, 0.34), 0.26, 0.32, 0.68, GREEN_D, verts=14)
torus((0, 0, 0.69), 0.315, 0.03, GREEN)
cyl((0, 0, 0.7), 0.29, 0.04, BLACK, verts=14)
box((0, -0.31, 0.42), (0.3, 0.02, 0.2), WHITE)
box((0, -0.325, 0.42), (0.2, 0.01, 0.06), GREEN)
finish_prop("TrashBin")

cone((0, 0, 0.19), 0.2, 0.27, 0.38, BLUE, verts=14)
torus((0, 0, 0.39), 0.265, 0.025, mat("BucketRim", "#2F6690"))
cyl((0, 0, 0.35), 0.24, 0.03, mat("Water", "#7FC8D8", rough=0.2), verts=14)
torus((0, 0, 0.4), 0.26, 0.016, METAL_D, rot=(0, D(90), 0))
finish_prop("Bucket_Ember")

print(f"[pack] props built: {len(PROPS)}")

# ---------------------------------------------------------------- catalog grid
names = sorted(PROPS.keys())
COLS, SPACING = 7, 3.1
for i, n in enumerate(names):
    o = PROPS[n]
    o.location = ((i % COLS - (COLS - 1) / 2) * SPACING,
                  ((len(names) - 1) // COLS / 2 - i // COLS) * SPACING, 0)

# ---------------------------------------------------------------- exports
def select_only(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    if objs:
        bpy.context.view_layer.objects.active = objs[0]

export_stats = {"glb": [], "obj": [], "fbx": None, "combined_glb": None}
for n in names:
    o = PROPS[n]
    saved = tuple(o.location)
    o.location = (0, 0, 0)
    select_only([o])
    glb = os.path.join(GLB_DIR, n + ".glb")
    bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB',
                              use_selection=True, export_apply=True)
    export_stats["glb"].append(os.path.basename(glb))
    try:
        obj_path = os.path.join(OBJ_DIR, n + ".obj")
        bpy.ops.wm.obj_export(filepath=obj_path, export_selected_objects=True,
                              export_materials=True)
        export_stats["obj"].append(os.path.basename(obj_path))
    except Exception as e:
        print(f"[pack] OBJ export failed for {n}: {e}")
    o.location = saved

# ---------------------------------------------------------------- hero scene
hero = bpy.data.scenes.new("HeroScene")
bpy.context.window.scene = hero

def place(name, x, y, z=0.0, rz=0.0, s=1.0, rx=0.0):
    src = PROPS[name]
    o = src.copy()
    o.data = src.data.copy()  # own mesh copy: clean FBX material slots
    hero.collection.objects.link(o)
    o.location = (x, y, z)
    o.rotation_euler = (D(rx), 0, D(rz))
    o.scale = (s, s, s)
    return o

# ground, road, sidewalk (hero-only set dressing, also in combined export)
box((0, 0.6, -0.06), (26, 15, 0.1), SAND)
box((0, -4.6, -0.02), (26, 3.4, 0.06), ASPHALT)
for i in range(9):
    box((-10 + i * 2.5, -4.6, 0.02), (1.2, 0.14, 0.015), WHITE)
finish_prop("Ground_Market")
for i in range(7):
    place("Tile_Sidewalk", -6 + i * 2.0, -2.55)
# backdrop buildings
for x in (-4.65, -1.55, 1.55, 4.65):
    place("Wall_WarungModular", x, 3.55)
    place("Roof_CorrugatedTile", x, 2.95, z=2.95, rx=-24)
# stalls row
place("Stall_Vegetable", -3.7, 1.55, rz=4)
place("Stall_Fruit", -0.1, 1.7, rz=0)
place("Stall_WarungFood", 3.6, 1.55, rz=-4)
place("DisplayCase_Glass", 5.9, 1.35, rz=-14)
# carts
place("Cart_GerobakSayur", -5.3, -1.15, rz=16)
place("Cart_GerobakBakso", 4.9, -1.35, rz=-18)
# umbrella + produce cluster
place("Umbrella_Market", -2.0, -0.75)
place("Veg_ChiliPile", -2.75, -1.35, rz=10)
place("Veg_TomatoPile", -1.95, -1.55)
place("Veg_CabbagePile", -1.15, -1.3)
place("Veg_CarrotBunch", -2.9, -0.35, rz=-8)
place("Crate_Wood", -1.1, -0.45, rz=12)
place("Crate_Wood", -1.05, -0.42, z=0.35, rz=-6)
place("Basket_Bamboo", -3.45, -0.5)
place("Scale_Analog", -3.3, 0.35, rz=18)
place("Sack_Rice", -4.75, 0.55)
place("Sack_Rice", -4.3, 0.9, rz=40, s=0.9)
# fruit cluster center-front
place("Fruit_OrangePile", 0.15, -0.85)
place("Fruit_BananaBunch", 0.95, -0.7)
place("Fruit_Watermelon", 0.55, -1.7)
place("Fruit_Pineapple", 1.45, -1.45, s=1.15)
place("Fish_Tray", -0.75, -0.55, z=0.78)      # on table below
place("Table_Wood", -0.75, -0.55)
place("Egg_Tray", 1.9, -0.75, rz=8)
place("Bread_Loaves", 2.55, -1.35, rz=-10)
place("Cake_KueTray", 1.75, -1.75)
# warung seating right-center
place("Table_Wood", 2.9, -0.15, rz=8)
place("Chair_Plastic", 2.35, -0.75, rz=170)
place("Chair_Plastic", 3.5, 0.42, rz=-12)
place("Bench_Wood", 3.65, -0.55, rz=96)
place("Plate_RiceMeal", 2.7, -0.25, z=0.79)
place("Plate_RiceMeal", 3.15, 0.02, z=0.79, rz=120)
place("Glass_Tea", 2.95, -0.42, z=0.79)
place("Glass_Tea", 3.3, -0.2, z=0.79)
place("Bottle_SoySauce", 2.55, 0.05, z=0.79)
place("Bottle_ChiliSauce", 2.68, 0.12, z=0.79)
place("Sign_MenuBoard", 1.15, -2.35, rz=-8)
# cooking corner near warung
place("Stove_Portable", 4.35, 0.55, rz=-20)
place("Wok_Frying", 4.35, 0.55, z=0.4, rz=-20)
place("Pot_Large", 5.05, 0.35)
place("Kettle_Teko", 4.75, -0.15, rz=30)
place("Bucket_Ember", 5.55, -0.35)
place("TrashBin", 6.35, -1.9)
# greenery, fence, bike, pole
place("Tree_Shade", -6.6, 2.3, s=1.15)
place("Tree_Shade", 7.1, 2.6, s=0.95, rz=70)
place("Plant_Pot", -5.9, -2.1)
place("Plant_Pot", 6.1, -2.15, s=0.9)
place("Plant_Pot", -1.9, 2.75, s=0.85)
place("Fence_Bamboo", -6.9, 0.4, rz=90)
place("Fence_Bamboo", 7.3, 0.2, rz=90)
place("Bicycle_City", -6.2, -2.05, rz=14)
place("UtilityPole", 7.6, 3.1)
# lantern + bulb strings across the market
for i in range(9):
    t = i / 8
    x = -5.6 + t * 11.2
    z = 3.55 - math.sin(t * math.pi) * 0.45
    if i % 2 == 0:
        place("Lantern_Paper", x, -0.15, z=z - 0.82, s=0.85)
    else:
        place("Lamp_HangingBulb", x, -0.15, z=z - 1.0, s=0.9)
pts = [(-5.6 + (i / 16) * 11.2, -0.15,
        3.55 - math.sin((i / 16) * math.pi) * 0.45) for i in range(17)]
for a, b in zip(pts, pts[1:]):
    tube(a, b, 0.012, BLACK)
finish_prop("LanternString_Wire")

# combined exports from hero scene (all meshes)
hero_meshes = [o for o in hero.collection.objects if o.type == 'MESH']
select_only(hero_meshes)
combined = os.path.join(ROOT, "exports", "PasarPagi_FullScene.glb")
bpy.ops.export_scene.gltf(filepath=combined, export_format='GLB',
                          use_selection=True, export_apply=True)
export_stats["combined_glb"] = os.path.basename(combined)
try:
    fbx = os.path.join(ROOT, "exports", "PasarPagi_FullScene.fbx")
    bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True,
                             apply_unit_scale=True, bake_space_transform=False,
                             object_types={'MESH'})
    export_stats["fbx"] = os.path.basename(fbx)
except Exception as e:
    print(f"[pack] FBX export failed: {e}")

# ---------------------------------------------------------------- rendering
def setup_workbench(scene, res_x, res_y, transparent=False, samples=16):
    # Workbench/EEVEE need EGL/GPU (unavailable headless here); Cycles CPU
    # renders the same flat-color Principled materials reliably.
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.film_transparent = transparent
    if not scene.world:
        scene.world = bpy.data.worlds.new(scene.name + "World")
    bg = scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*_srgb("#F7E3BC"), 1.0)
    bg.inputs[1].default_value = 0.85
    # warm sun
    sun_data = bpy.data.lights.new(scene.name + "Sun", 'SUN')
    sun_data.energy = 3.2
    sun_data.angle = 0.35
    sun_data.color = (1.0, 0.92, 0.8)
    sun = bpy.data.objects.new(scene.name + "Sun", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (D(52), D(12), D(-38))

def look_at(cam_obj, target):
    direction = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

# hero render
setup_workbench(hero, 1920, 1200, samples=20)
cam_data = bpy.data.cameras.new("HeroCam")
cam_data.lens = 38
cam = bpy.data.objects.new("HeroCam", cam_data)
hero.collection.objects.link(cam)
cam.location = (11.4, -13.9, 7.9)
look_at(cam, (0.1, 0.2, 1.05))
hero.camera = cam
hero.render.filepath = os.path.join(PREVIEW_DIR, "hero_market_scene.png")
bpy.ops.render.render(write_still=True, scene=hero.name)
print("[pack] hero render done")

# per-prop thumbnails from catalog scene
bpy.context.window.scene = catalog
setup_workbench(catalog, 512, 512, transparent=True, samples=10)
tcam_data = bpy.data.cameras.new("ThumbCam")
tcam_data.type = 'ORTHO'
tcam = bpy.data.objects.new("ThumbCam", tcam_data)
catalog.collection.objects.link(tcam)
catalog.camera = tcam
for n in names:
    o = PROPS[n]
    saved = tuple(o.location)
    o.location = (0, 0, 0)
    for other in PROPS.values():
        other.hide_render = other is not o
    dims = o.dimensions
    fit = max(dims.x, dims.y, dims.z)
    tcam_data.ortho_scale = fit * 1.45 + 0.25
    center = Vector((0, 0, dims.z / 2))
    tcam.location = center + Vector((1, -1, 0.72)).normalized() * 12
    look_at(tcam, center)
    catalog.render.filepath = os.path.join(THUMB_DIR, n + ".png")
    bpy.ops.render.render(write_still=True, scene=catalog.name)
    o.location = saved
for o in PROPS.values():
    o.hide_render = False
print("[pack] thumbnails done")

# ---------------------------------------------------------------- stats + save
def tri_count(obj):
    return sum(max(0, len(p.vertices) - 2) for p in obj.data.polygons)

stats = {
    "prop_count": len(names),
    "props": {n: {"tris": tri_count(PROPS[n]),
                  "dims_m": [round(float(d), 3) for d in PROPS[n].dimensions]}
              for n in names},
    "total_tris_unique_props": sum(tri_count(PROPS[n]) for n in names),
    "exports": export_stats,
}
with open(os.path.join(ROOT, "source", "build_stats.json"), "w") as f:
    json.dump(stats, f, indent=2)

bpy.context.window.scene = catalog
blend_path = os.path.join(BLEND_DIR, "PasarPagi_Source.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print(f"[pack] DONE props={len(names)} tris={stats['total_tris_unique_props']} "
      f"glb={len(export_stats['glb'])} obj={len(export_stats['obj'])} "
      f"fbx={export_stats['fbx']}")

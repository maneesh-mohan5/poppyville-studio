"""Blender 3D test scene (cinematic look): Sophie in a cosy living room, animated smoothly.

Run inside Blender (free, local):
    blender -b --factory-startup --python src/poppyville/blender3d/test_scene.py -- <out_dir> [still|face|anim] [percent]

Everything is generated from code: no downloaded models, no paid services.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Quaternion, Vector

FPS = 30
DUR = 4.0
RNG = random.Random(7)


def F(t: float) -> int:
    return 1 + round(t * FPS)


def lin(h: str) -> tuple:
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, 1.0)


# ----------------------------------------------------------------------------- materials
def _bsdf_inputs(b, spec):
    for k, v in spec.items():
        if k in b.inputs:
            b.inputs[k].default_value = v


def mat(name, colour, rough=0.5, sss=0.0, coat=0.0, emit=0.0, sheen=0.0, bump=0.0, bump_scale=300.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    _bsdf_inputs(b, {"Base Color": lin(colour), "Roughness": rough, "Subsurface Weight": sss,
                     "Subsurface Radius": (0.7, 0.3, 0.18), "Subsurface Scale": 0.02, "Coat Weight": coat,
                     "Sheen Weight": sheen})
    if emit:
        _bsdf_inputs(b, {"Emission Color": lin(colour), "Emission Strength": emit})
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = bump_scale
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def face_mat(name):
    """Skin with fine texture, soft cheek blush and pinker lips (masks in the head's own unit coordinates)."""
    m = mat(name, "#E7B994", rough=0.45, sss=0.32, bump=0.025, bump_scale=900)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    colour = lin("#E7B994")

    def spot(centre, radius, squash=(1, 1, 1)):
        mp = nt.nodes.new("ShaderNodeVectorMath")
        mp.operation = "MULTIPLY"
        mp.inputs[1].default_value = squash
        nt.links.new(tc.outputs["Object"], mp.inputs[0])
        dist = nt.nodes.new("ShaderNodeVectorMath")
        dist.operation = "DISTANCE"
        dist.inputs[1].default_value = tuple(c * s for c, s in zip(centre, squash))
        nt.links.new(mp.outputs[0], dist.inputs[0])
        rng = nt.nodes.new("ShaderNodeMapRange")
        rng.inputs["From Min"].default_value = 0.0
        rng.inputs["From Max"].default_value = radius
        rng.inputs["To Min"].default_value = 1.0
        rng.inputs["To Max"].default_value = 0.0
        rng.interpolation_type = "SMOOTHSTEP"
        nt.links.new(dist.outputs["Value"], rng.inputs["Value"])
        return rng.outputs["Result"]

    prev = None
    for centre, radius, squash, tint, strength in (
            ((-0.5, -0.78, -0.32), 0.33, (1, 1, 1), "#E5927E", 0.45),
            ((0.5, -0.78, -0.32), 0.33, (1, 1, 1), "#E5927E", 0.45),
            ((0.0, -0.93, -0.48), 0.2, (1, 1, 2.6), "#C9736C", 0.75)):
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        f = nt.nodes.new("ShaderNodeMath")
        f.operation = "MULTIPLY"
        f.inputs[1].default_value = strength
        nt.links.new(spot(centre, radius, squash), f.inputs[0])
        nt.links.new(f.outputs[0], mix.inputs[0])
        if prev is None:
            mix.inputs[6].default_value = colour
        else:
            nt.links.new(prev, mix.inputs[6])
        mix.inputs[7].default_value = lin(tint)
        prev = mix.outputs[2]
    nt.links.new(prev, b.inputs["Base Color"])
    return m


def iris_mat(name):
    """Iris: dark limbal ring at the edge, warm lighter brown around the pupil, fine radial streaks."""
    m = mat(name, "#6A4226", rough=0.05, coat=1.0)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    r2 = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], r2.inputs["X"])
    nt.links.new(sep.outputs["Z"], r2.inputs["Y"])
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    nt.links.new(r2.outputs[0], ln.inputs[0])
    streak = nt.nodes.new("ShaderNodeTexNoise")
    streak.inputs["Scale"].default_value = 18
    streak.inputs["Detail"].default_value = 4
    nt.links.new(r2.outputs[0], streak.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(ln.outputs["Value"], add.inputs[0])
    sc = nt.nodes.new("ShaderNodeMath")
    sc.operation = "MULTIPLY"
    sc.inputs[1].default_value = 0.12
    nt.links.new(streak.outputs["Fac"], sc.inputs[0])
    nt.links.new(sc.outputs[0], add.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.35, lin("#B07A42")
    els[1].position, els[1].color = 1.02, lin("#24140B")
    e = els.new(0.72)
    e.color = lin("#6E4425")
    nt.links.new(add.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def strand_mat(name):
    """Material for strand hair: darker roots, slightly lighter warm tips, per-strand variation."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    _bsdf_inputs(b, {"Roughness": 0.36, "Coat Weight": 0.15, "Sheen Weight": 0.2})
    info = nt.nodes.new("ShaderNodeHairInfo")
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = 0.25
    nt.links.new(info.outputs["Random"], add.inputs[0])
    nt.links.new(info.outputs["Intercept"], add.inputs[2])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].color = lin("#1B110C")
    els[1].position, els[1].color = 1.1, lin("#5A3826")
    nt.links.new(add.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def hair_mat(name, colour):
    """Hair: glossy with fine strand grooves (wave bands used as a bump) and subtle lighter streaks."""
    m = mat(name, colour, rough=0.38, coat=0.25, sheen=0.3)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    w = nt.nodes.new("ShaderNodeTexWave")
    w.wave_type = "BANDS"
    w.bands_direction = "X"
    w.inputs["Scale"].default_value = 420
    w.inputs["Distortion"].default_value = 2
    w.inputs["Detail"].default_value = 3
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    nt.links.new(w.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = lin(colour)
    ramp.color_ramp.elements[1].color = lin("#5E3D2A")
    nt.links.new(w.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def pattern_mat(name, kind, c1, c2, c3=None, scale=4.0, rough=0.5):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if kind == "planks":
        t = nt.nodes.new("ShaderNodeTexBrick")
        t.offset = 0.5
        t.inputs["Color1"].default_value = lin(c1)
        t.inputs["Color2"].default_value = lin(c2)
        t.inputs["Mortar"].default_value = lin(c3 or "#5A3B26")
        t.inputs["Scale"].default_value = scale
        t.inputs["Mortar Size"].default_value = 0.004
        t.inputs["Brick Width"].default_value = 1.6
        t.inputs["Row Height"].default_value = 0.18
        nt.links.new(tc.outputs["Object"], t.inputs["Vector"])
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.2
        nt.links.new(t.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    else:  # rings (rug) / stripes (cushion)
        t = nt.nodes.new("ShaderNodeTexWave")
        t.wave_type = "RINGS" if kind == "rings" else "BANDS"
        t.inputs["Scale"].default_value = scale
        t.inputs["Distortion"].default_value = 0.0
        nt.links.new(tc.outputs["Object"], t.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        ramp.color_ramp.elements[0].color = lin(c1)
        ramp.color_ramp.elements[1].position = 0.55
        ramp.color_ramp.elements[1].color = lin(c2)
        nt.links.new(t.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Sheen Weight"].default_value = 0.6
    return m


# ----------------------------------------------------------------------------- object helpers
def _parent(o, parent):
    if parent is not None:
        bpy.context.view_layer.update()
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()


def _select_only(*objs, active=None):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active or objs[-1]


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.empty_display_size = 0.05
    _parent(o, parent)
    return o


def sphere(name, loc, scale, material, parent=None, seg=40, rot=(0, 0, 0), keep=None, deform=None, thick=0.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if keep or deform:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        if deform:
            for v in bm.verts:
                v.co = deform(v.co)
        if keep:
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v.co)], context="VERTS")
        bm.to_mesh(o.data)
        bm.free()
    o.scale = scale
    if thick:
        s = o.modifiers.new("solid", "SOLIDIFY")
        s.thickness = thick
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    _parent(o, parent)
    return o


def box(name, loc, dims, material, bevel=0.02, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width = bevel
        m.segments = 4
    try:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
    except Exception:
        bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    return o


def cyl(name, loc, r, depth, material, rot=(0, 0, 0), r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=depth, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    try:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
    except Exception:
        bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    return o


def tube(name, pts, radius, material, radii=None, parent=None):
    """A smooth tapered tube along points (hair locks, brows, lips, lashes)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 4
    cu.resolution_u = 16
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for i, (bp, p) in enumerate(zip(sp.bezier_points, pts)):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        bp.radius = radii[i] if radii else 1.0
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(material)
    _parent(o, parent)
    return o


def key(o, path, t, value):
    target = o
    parts = path.split(".")
    for p in parts[:-1]:
        target = getattr(target, p)
    setattr(target, parts[-1], value)
    o.keyframe_insert(data_path=path, frame=F(t))


def attach(obj, ao, bone):
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.parent = ao
    obj.parent_type = "BONE"
    obj.parent_bone = bone
    bpy.context.view_layer.update()
    obj.matrix_world = mw


# ----------------------------------------------------------------------------- body skeleton
# A 6-year-old about 1.16 m tall, ~3.5 heads: stylised but natural proportions.
JOINTS = {
    "pelvis": ((0, 0, 0.47), (0.124, 0.096)), "spine": ((0, 0, 0.6), (0.11, 0.086)),
    "chest": ((0, 0, 0.72), (0.118, 0.09)), "neck": ((0, 0, 0.82), (0.036, 0.036)),
}
for _sx, _s in ((-1, "L"), (1, "R")):
    JOINTS.update({
        f"sh{_s}": ((_sx * 0.13, 0, 0.75), (0.049, 0.049)), f"el{_s}": ((_sx * 0.172, 0, 0.6), (0.037, 0.037)),
        f"wr{_s}": ((_sx * 0.184, 0, 0.47), (0.031, 0.028)), f"ha{_s}": ((_sx * 0.188, -0.004, 0.415), (0.04, 0.028)),
        f"hp{_s}": ((_sx * 0.064, 0, 0.44), (0.064, 0.064)), f"kn{_s}": ((_sx * 0.068, 0, 0.25), (0.046, 0.046)),
        f"an{_s}": ((_sx * 0.07, 0, 0.075), (0.037, 0.037)),
    })
EDGES = [("pelvis", "spine"), ("spine", "chest"), ("chest", "neck")]
for _s in ("L", "R"):
    EDGES += [("chest", f"sh{_s}"), (f"sh{_s}", f"el{_s}"), (f"el{_s}", f"wr{_s}"), (f"wr{_s}", f"ha{_s}"),
              ("pelvis", f"hp{_s}"), (f"hp{_s}", f"kn{_s}"), (f"kn{_s}", f"an{_s}")]
BONES = [
    ("pelvis", (0, 0, 0.43), (0, 0, 0.57), None), ("spine", (0, 0, 0.57), (0, 0, 0.7), "pelvis"),
    ("chest", (0, 0, 0.7), (0, 0, 0.79), "spine"), ("neck", (0, 0, 0.79), (0, 0, 0.845), "chest"),
    ("head", (0, 0, 0.845), (0, 0, 1.08), "neck"),
]
for _s in ("L", "R"):
    BONES += [(f"upperarm.{_s}", f"sh{_s}", f"el{_s}", "chest"), (f"forearm.{_s}", f"el{_s}", f"wr{_s}", f"upperarm.{_s}"),
              (f"hand.{_s}", f"wr{_s}", f"ha{_s}", f"forearm.{_s}"), (f"thigh.{_s}", f"hp{_s}", f"kn{_s}", "pelvis"),
              (f"shin.{_s}", f"kn{_s}", f"an{_s}", f"thigh.{_s}")]


def _pos(j):
    return JOINTS[j][0] if isinstance(j, str) else j


def layered_material(name, skin, top, bottom):
    """Skin, top and bottom (jeans) mixed by per-vertex clothing fields: clean hem lines, fabric bump on clothes."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 500
    fab = nt.nodes.new("ShaderNodeBump")
    fab.inputs["Strength"].default_value = 0.12
    nt.links.new(noise.outputs["Fac"], fab.inputs["Height"])

    def bsdf(spec, cloth):
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        _bsdf_inputs(b, spec)
        if cloth:
            nt.links.new(fab.outputs["Normal"], b.inputs["Normal"])
        return b

    def mask(attr):
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = attr
        g = nt.nodes.new("ShaderNodeMath")
        g.operation = "GREATER_THAN"
        g.inputs[1].default_value = 0.0
        nt.links.new(a.outputs["Fac"], g.inputs[0])
        return g.outputs[0]

    mix1 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mask("top"), mix1.inputs[0])
    nt.links.new(bsdf(skin, False).outputs[0], mix1.inputs[1])
    nt.links.new(bsdf(top, True).outputs[0], mix1.inputs[2])
    mix2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mask("bottom"), mix2.inputs[0])
    nt.links.new(mix1.outputs[0], mix2.inputs[1])
    nt.links.new(bsdf(bottom, True).outputs[0], mix2.inputs[2])
    nt.links.new(mix2.outputs[0], out.inputs["Surface"])
    return m


def body_mesh(material):
    names = list(JOINTS)
    me = bpy.data.meshes.new("body")
    me.from_pydata([JOINTS[n][0] for n in names], [(names.index(a), names.index(b)) for a, b in EDGES], [])
    o = bpy.data.objects.new("body", me)
    bpy.context.scene.collection.objects.link(o)
    sk = o.modifiers.new("skin", "SKIN")
    sk.use_smooth_shade = True
    sk.branch_smoothing = 0.7
    for i, n in enumerate(names):
        v = me.skin_vertices[0].data[i]
        v.radius = JOINTS[n][1]
        v.use_root = n == "pelvis"
    sub = o.modifiers.new("sub", "SUBSURF")
    sub.levels = sub.render_levels = 3
    _select_only(o)
    bpy.ops.object.modifier_apply(modifier="skin")
    bpy.ops.object.modifier_apply(modifier="sub")
    top_a = o.data.attributes.new("top", "FLOAT", "POINT")
    bot_a = o.data.attributes.new("bottom", "FLOAT", "POINT")
    segs = [(a, b, Vector(_pos(a)), Vector(_pos(b))) for a, b in EDGES]
    for i, v in enumerate(o.data.vertices):
        p = v.co
        best = None
        for a, b, pa, pb in segs:
            ab = pb - pa
            t = max(0.0, min(1.0, (p - pa).dot(ab) / ab.length_squared))
            d = (p - (pa + ab * t)).length / max(0.02, JOINTS[a][1][0] * (1 - t) + JOINTS[b][1][0] * t)
            if best is None or d < best[0]:
                best = (d, a, b, t)
        _, a, b, t = best
        z = p.z
        if b.startswith("el"):
            top, bot = 0.5 - t, -1.0                         # short sleeve
        elif b.startswith("kn"):
            top, bot = -1.0, 1.0                             # jeans: whole thigh
        elif b.startswith("an"):
            top, bot = -1.0, 0.86 - t                        # jeans to a rolled cuff above the ankle
        elif a in ("pelvis", "spine", "chest") and not b.startswith("wr"):
            top, bot = min(z - 0.515, 0.805 - z), 0.515 - z  # T-shirt over the jeans waistband
        else:
            top, bot = -1.0, -1.0
        top_a.data[i].value = top
        bot_a.data[i].value = bot
    o.data.materials.append(material)
    for f in o.data.polygons:
        f.use_smooth = True
    return o


def build_armature():
    arm = bpy.data.armatures.new("rig")
    ao = bpy.data.objects.new("rig", arm)
    bpy.context.scene.collection.objects.link(ao)
    _select_only(ao)
    bpy.ops.object.mode_set(mode="EDIT")
    for name, h, t, par in BONES:
        eb = arm.edit_bones.new(name)
        eb.head, eb.tail = _pos(h), _pos(t)
        if par:
            eb.parent = arm.edit_bones[par]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in ao.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return ao


# ----------------------------------------------------------------------------- head
H = Vector((0, 0, 0.975))
RX, RY, RZ = 0.148, 0.145, 0.165


# Face sculpt in unit-sphere coordinates (x right, z up, front = -y): (x, z, width, height, amount)
FACE = [
    (0.0, -0.2, 0.09, 0.12, 0.17),       # nose tip
    (0.0, 0.0, 0.06, 0.2, 0.045),       # nose bridge
    (-0.1, -0.25, 0.055, 0.05, 0.025), (0.1, -0.25, 0.055, 0.05, 0.025),     # nostril wings
    (-0.37, 0.04, 0.17, 0.13, -0.05), (0.37, 0.04, 0.17, 0.13, -0.05),       # eye sockets
    (-0.36, 0.33, 0.2, 0.07, 0.02), (0.36, 0.33, 0.2, 0.07, 0.02),           # brow ridge
    (-0.48, -0.3, 0.18, 0.18, 0.045), (0.48, -0.3, 0.18, 0.18, 0.045),       # round cheeks
    (0.0, -0.41, 0.15, 0.05, 0.024),    # upper lip
    (0.0, -0.56, 0.12, 0.05, 0.03),     # lower lip
    (-0.2, -0.48, 0.05, 0.05, -0.014), (0.2, -0.48, 0.05, 0.05, -0.014),     # mouth corners
    (0.0, -0.8, 0.18, 0.12, 0.035),     # chin
]


def face_disp(x, y, z):
    if y >= 0:
        return 0.0
    return (y * y) * sum(a * math.exp(-((x - cx) / w) ** 2 - ((z - cz) / h) ** 2) for cx, cz, w, h, a in FACE)


def jaw(co):
    """Unit-sphere deform: softer narrower chin, then the sculpted features."""
    x, y, z = co
    d = 1 + face_disp(x, y, z)
    if z < 0:
        x *= 1 - 0.24 * (-z) ** 1.5
        y *= 1 - 0.06 * (-z) ** 2
    return Vector((x * d, y * d, z * d))


def surf(x, z, off=0.0):
    """Front surface y of the (sculpted) head at world (x, z), pushed out by off."""
    uz = (z - H.z) / RZ
    f = 1 - 0.24 * (-uz) ** 1.5 if uz < 0 else 1.0
    g = 1 - 0.06 * uz ** 2 if uz < 0 else 1.0
    ux = x / (RX * f)
    r = max(0.0, 1 - ux * ux - uz * uz)
    uy = -math.sqrt(r)
    return -(RY * g * math.sqrt(r)) * (1 + face_disp(ux, uy, uz)) - off


def build_head(parent_name, P):
    head = empty(parent_name, (0, 0, 0.845))
    rig = {"head": head}
    sphere("headm", tuple(H), (RX, RY, RZ), P["face"], head, seg=192, deform=jaw)
    for sx in (-1, 1):
        sphere(f"ear{sx}", (sx * (RX - 0.004), 0.01, H.z - 0.01), (0.018, 0.026, 0.034), P["skin"], head)
    # eyes with real upper lids that blink
    for sx in (-1, 1):
        ex, ez = sx * 0.055, H.z + 0.004
        ey = surf(ex, ez) + 0.025
        eye = empty(f"eye{sx}", (ex, ey, ez), head)
        rig[f"eye{sx}"] = eye
        sphere(f"ball{sx}", (ex, ey, ez), (0.038, 0.038, 0.038), P["white"], eye, seg=48)
        sphere(f"iris{sx}", (ex, ey - 0.035, ez - 0.002), (0.025, 0.0075, 0.026), P["iris"], eye)
        sphere(f"pupil{sx}", (ex, ey - 0.0405, ez - 0.002), (0.0125, 0.0045, 0.013), P["pupil"], eye)
        sphere(f"spark{sx}", (ex + 0.008, ey - 0.0435, ez + 0.01), (0.0055, 0.002, 0.0055), P["spark"], eye, seg=16)
        sphere(f"spark2{sx}", (ex - 0.009, ey - 0.0425, ez - 0.011), (0.0025, 0.0015, 0.0025), P["spark"], eye, seg=12)
        lid = sphere(f"lid{sx}", (ex, ey, ez), (0.0402, 0.0402, 0.0402), P["lid"], eye, seg=48,
                     keep=lambda c: c.z > 0.3, thick=0.0015)
        lid.rotation_euler.x = -0.15
        rig[f"lid{sx}"] = lid
        # lash line along the lid edge (lid local frame, unit radius, so it rotates with the lid)
        lash_pts = [(math.sin(a) * 0.96, -math.cos(a) * 0.96 * 0.954, 0.3 + 0.02) for a in (-1.1, -0.5, 0.0, 0.5, 1.15)]
        lash = tube(f"lash{sx}", [(p[0] * sx, p[1], p[2]) for p in lash_pts], 0.06, P["lash"],
                    radii=[0.4, 0.9, 1.0, 1.1, 1.3])
        lash.parent = lid
        brow_pts = []
        for k, dz in ((0.022, 0.054), (0.05, 0.064), (0.078, 0.056)):
            x, z = sx * k, H.z + dz
            brow_pts.append((x, surf(x, z) - 0.002, z))
        rig[f"brow{sx}"] = tube(f"brow{sx}", brow_pts, 0.0034, P["brow"], radii=[0.7, 1.0, 0.6], parent=head)
    # mouth: soft smile line and an inner mouth that opens for speech
    lip = []
    for x, dz in ((-0.032, -0.07), (-0.016, -0.079), (0.0, -0.082), (0.016, -0.079), (0.032, -0.07)):
        z = H.z + dz
        lip.append((x, surf(x, z) - 0.001, z))
    rig["smile"] = tube("smile", lip, 0.0032, P["lip"], radii=[0.5, 1.0, 1.0, 1.0, 0.5], parent=head)
    mz = H.z - 0.088
    mouth = empty("mouth", (0, surf(0, mz) + 0.004, mz), head)
    rig["mouth"] = mouth
    sphere("mouthm", (0, surf(0, mz) + 0.004, mz), (0.022, 0.006, 0.004), P["mouth"], mouth)
    sphere("teeth", (0, surf(0, mz) + 0.002, mz + 0.002), (0.014, 0.004, 0.0018), P["white"], mouth)
    mouth.scale = (1, 1, 0.001)   # closed at rest; set after the children are parented
    build_hair(head, P)
    return rig


def _push_out(p, c, rad):
    q = p - c
    e = math.sqrt((q.x / rad[0]) ** 2 + (q.y / rad[1]) ** 2 + (q.z / rad[2]) ** 2)
    return c + q / e if e < 1 else p


def _collide(p):
    p = _push_out(p, H, (RX + 0.007, RY + 0.007, RZ + 0.007))
    p = _push_out(p, Vector((0, 0, 0.73)), (0.205, 0.125, 0.065))      # shoulders
    p = _push_out(p, Vector((0, 0.0, 0.63)), (0.14, 0.11, 0.2))         # upper back / chest
    return p


def strand_hair(head, material, guides=260, children=24, n=16):
    """~6000 hair strands: guide strands flow away from a middle part over the head, collide with head and shoulders,
    then fall in soft waves; child strands clump around each guide and taper together at the tips."""
    rng = random.Random(11)
    to_cap = Quaternion((1, 0, 0), 0.72)

    def scalp_dir():
        while True:
            u = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
            if (to_cap @ u).z > 0.03:
                return u

    def on_head(u, off=0.004):
        return H + Vector((u.x * (RX + off), u.y * (RY + off), u.z * (RZ + off)))

    def grow(root, sx, length, phase, amp):
        seg = length / (n - 1)
        p, pts = root.copy(), [root.copy()]
        for k in range(1, n):
            top = max(0.0, (p.z - (H.z + 0.02)) / RZ)
            if p.y < -0.03:                                   # in front: sweep sideways and back, off the face
                d = Vector((sx * 1.2, 0.55, -0.6))
            else:
                d = Vector((sx * (0.9 * top + 0.12), 0.12, -1.0))
            p = p + d.normalized() * seg
            if p.z < H.z - 0.02:                              # soft waves below the crown
                w = amp * (math.sin(phase + k * 0.95) - math.sin(phase + (k - 1) * 0.95))
                p += Vector((w * 0.7 * sx, w * 0.5, 0))
            p = _collide(p)
            pts.append(p.copy())
        return pts

    curves = []
    for _ in range(guides):
        u = scalp_dir()
        sx = 1 if u.x >= 0 else -1
        back = max(0.0, u.y)
        length = 0.34 + 0.12 * back + rng.uniform(0, 0.05)
        g = grow(on_head(u), sx, length, rng.uniform(0, 6.3), rng.uniform(0.008, 0.016))
        curves.append(g)
        for _c in range(children):
            v = (u + Vector((rng.gauss(0, 0.05), rng.gauss(0, 0.05), rng.gauss(0, 0.05)))).normalized()
            if (to_cap @ v).z < 0.0 or (1 if v.x >= 0 else -1) != sx:
                continue
            off = on_head(v) - g[0]
            jit = Vector((rng.gauss(0, 0.002), rng.gauss(0, 0.002), rng.gauss(0, 0.002)))
            keep = n - rng.choice((0, 0, 0, 1, 2, 3))
            curves.append([_collide(g[k] + off * (1 - 0.7 * k / (n - 1)) + jit * (k / (n - 1)))
                           for k in range(keep)])
    hc = bpy.data.hair_curves.new("hair")
    hc.add_curves([len(c) for c in curves])
    flat, radius = [], []
    for c in curves:
        for k, p in enumerate(c):
            flat.extend(p)
            radius.append(0.00075 * (1 - 0.65 * k / (len(c) - 1)))
    hc.attributes["position"].data.foreach_set("vector", flat)
    if "radius" not in hc.attributes:
        hc.attributes.new("radius", "FLOAT", "POINT")
    hc.attributes["radius"].data.foreach_set("value", radius)
    o = bpy.data.objects.new("hair", hc)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(material)
    _parent(o, head)
    print(f"strand hair: {len(curves)} strands")
    return o


def build_hair(head, P):
    """Long wavy hair with a middle part: a scalp layer plus ~27 tapered locks, and a headband."""
    hair = P["hair"]
    # a cap cut along one latitude ring (perfectly smooth edge), tilted back: high hairline in front, nape at the back
    sphere("scalp", tuple(H + Vector((0, 0.006, 0.004))), (RX + 0.012, 0.163, 0.174), hair, head, seg=96,
           rot=(-0.72, 0, 0), keep=lambda c: c.z > -0.02, thick=0.008)

    strand_hair(head, P["strands"])
    bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.06, major_segments=96, minor_segments=16,
                                     location=tuple(H + Vector((0, 0.035, 0.0))), rotation=(math.radians(72), 0, 0))
    band = bpy.context.active_object
    band.name = "headband"
    bm = bmesh.new()
    bm.from_mesh(band.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 0.15], context="VERTS")
    bm.to_mesh(band.data)
    bm.free()
    band.scale = (RX + 0.022, RZ + 0.024, 0.16)
    bpy.ops.object.shade_smooth()
    band.data.materials.append(P["band"])
    _parent(band, head)


# ----------------------------------------------------------------------------- character
def build_sophie():
    P = {
        "skin": mat("skin", "#E7B994", rough=0.42, sss=0.3),
        "lid": mat("lid", "#DFAE88", rough=0.45, sss=0.25),
        "blush": mat("blush", "#E8AC95", rough=0.5, sss=0.3),
        "hair": hair_mat("hair", "#2A1A12"),
        "brow": mat("brow", "#3A261A", rough=0.7),
        "lash": mat("lash", "#140D0A", rough=0.5),
        "white": mat("eyewhite", "#F7F3EE", rough=0.08, coat=0.5),
        "iris": iris_mat("iris"),
        "face": face_mat("face"),
        "strands": strand_mat("strands"),
        "pupil": mat("pupil", "#0E0A08", rough=0.05, coat=1.0),
        "spark": mat("spark", "#FFFFFF", emit=8.0),
        "lip": mat("lip", "#A4524E", rough=0.4),
        "mouth": mat("mouth", "#5A1E22", rough=0.5),
        "band": mat("band", "#9B7FE0", rough=0.45, coat=0.3),
        "shoe": mat("shoe", "#F5F2EC", rough=0.55, bump=0.08),
        "sole": mat("sole", "#E9E2D6", rough=0.6),
        "accent": mat("accent", "#9B7FE0", rough=0.5),
        "collar": mat("collar", "#9F86E6", rough=0.85, sheen=0.5, bump=0.1),
    }
    rig = {}
    ao = build_armature()
    rig["arm"] = ao
    body = body_mesh(layered_material(
        "body",
        {"Base Color": lin("#E7B994"), "Roughness": 0.42, "Subsurface Weight": 0.3, "Subsurface Scale": 0.02,
         "Subsurface Radius": (0.7, 0.3, 0.18)},
        {"Base Color": lin("#A88EEB"), "Roughness": 0.85, "Sheen Weight": 0.5},
        {"Base Color": lin("#3F6AA8"), "Roughness": 0.8, "Sheen Weight": 0.3}))
    _select_only(body, ao, active=ao)
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")

    bpy.ops.mesh.primitive_torus_add(major_radius=0.05, minor_radius=0.006, location=(0, 0.006, 0.79),
                                     rotation=(math.radians(-8), 0, 0))
    collar = bpy.context.active_object
    collar.scale = (1.15, 1.0, 1.0)
    bpy.ops.object.shade_smooth()
    collar.data.materials.append(P["collar"])
    attach(collar, ao, "chest")

    hr = build_head("head", P)
    rig.update(hr)
    attach(hr["head"], ao, "head")
    for sx, s in ((-1, "L"), (1, "R")):
        x = sx * 0.066
        parts = [
            sphere(f"shoe_{s}", (x, -0.03, 0.042), (0.05, 0.085, 0.042), P["shoe"]),
            sphere(f"toe_{s}", (x, -0.085, 0.03), (0.044, 0.04, 0.03), P["shoe"]),
            sphere(f"sole_{s}", (x, -0.035, 0.013), (0.054, 0.092, 0.014), P["sole"]),
            sphere(f"stripe_{s}", (x + sx * 0.042, -0.025, 0.045), (0.012, 0.05, 0.014), P["accent"]),
        ]
        bpy.ops.mesh.primitive_torus_add(major_radius=0.036, minor_radius=0.008, location=(x, 0, 0.11))
        cuff = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        cuff.data.materials.append(mat(f"cuff_{s}", "#5A84BF", rough=0.8, sheen=0.3))
        parts.append(cuff)
        for o in parts:
            attach(o, ao, f"shin.{s}")
        hx = sx * 0.19
        hand = [sphere(f"palm_{s}", (hx, -0.004, 0.405), (0.03, 0.02, 0.04), P["skin"]),
                sphere(f"thumb_{s}", (hx - sx * 0.022, -0.016, 0.42), (0.011, 0.011, 0.022), P["skin"], rot=(0, sx * 0.5, 0))]
        for o in hand:
            attach(o, ao, f"hand.{s}")
    return rig


# ----------------------------------------------------------------------------- set
def build_room():
    floor = pattern_mat("floor", "planks", "#9A6A44", "#A97A50", "#5E3E28", scale=2.2, rough=0.35)
    wall = mat("wall", "#EEDFC9", rough=0.9, bump=0.05, bump_scale=80)
    wall2 = mat("wall2", "#E6D3B8", rough=0.9, bump=0.05, bump_scale=80)
    trim = mat("trim", "#FBF8F2", rough=0.45)
    sky = mat("sky", "#FFF6E2", emit=6.0)
    wood = mat("wood", "#8C5E3C", rough=0.45, bump=0.05)
    sofa = mat("sofa", "#D9C7AE", rough=0.9, sheen=0.6, bump=0.15)
    rug = pattern_mat("rug", "rings", "#B9735A", "#E3C3A1", scale=1.1, rough=0.95)
    pot = mat("pot", "#C96F4E", rough=0.55)
    leaf = mat("leaf", "#4E8F4A", rough=0.45, sss=0.1)
    curtain = mat("curtain", "#F3E6CF", rough=0.9, sheen=0.5, sss=0.2)
    lampshade = mat("lampshade", "#F2E2C4", rough=0.8, emit=0.4)
    metal = mat("metal", "#3B3430", rough=0.3)

    bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(floor)
    bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 1.75, 3), rotation=(math.pi / 2, 0, 0))
    bpy.context.active_object.data.materials.append(wall)
    bpy.ops.mesh.primitive_plane_add(size=14, location=(-2.3, 0, 3), rotation=(math.pi / 2, 0, math.pi / 2))
    bpy.context.active_object.data.materials.append(wall2)
    box("baseboard", (0, 1.73, 0.06), (14, 0.03, 0.12), trim, 0.005)
    box("baseboard2", (-2.28, 0, 0.06), (0.03, 14, 0.12), trim, 0.005)

    box("win_frame", (-1.05, 1.72, 1.45), (1.1, 0.07, 1.25), trim, 0.01)
    box("win_glass", (-1.05, 1.69, 1.45), (0.96, 0.02, 1.1), sky, 0.0)
    box("win_mullion", (-1.05, 1.67, 1.45), (0.035, 0.03, 1.1), trim, 0.004)
    box("win_transom", (-1.05, 1.67, 1.6), (0.96, 0.03, 0.035), trim, 0.004)
    box("win_sill", (-1.05, 1.64, 0.82), (1.25, 0.12, 0.04), trim, 0.008)
    for side in (-1, 1):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=2, size=1,
                                        location=(-1.05 + side * 0.68, 1.62, 1.35), rotation=(math.pi / 2, 0, 0))
        c = bpy.context.active_object
        for v in c.data.vertices:
            v.co.z += 0.035 * math.sin(v.co.x * 38)
        c.scale = (0.38, 1.7, 1)
        c.modifiers.new("solid", "SOLIDIFY").thickness = 0.01
        bpy.ops.object.shade_smooth()
        c.data.materials.append(curtain)
    cyl("rod", (-1.05, 1.62, 2.2), 0.015, 1.9, metal, rot=(0, math.pi / 2, 0))

    box("sofa_base", (0.55, 1.28, 0.24), (1.75, 0.78, 0.4), sofa, 0.09)
    box("sofa_seat", (0.55, 1.22, 0.47), (1.6, 0.66, 0.12), sofa, 0.06)
    box("sofa_back", (0.55, 1.6, 0.66), (1.75, 0.22, 0.62), sofa, 0.1)
    for x in (-0.36, 1.46):
        box(f"sofa_arm{x}", (x, 1.28, 0.5), (0.2, 0.78, 0.36), sofa, 0.09)
    sphere("cushion1", (0.08, 1.42, 0.68), (0.2, 0.07, 0.17), mat("cushion1", "#D9944F", rough=0.85, sheen=0.5),
           rot=(0.25, 0, 0.12))
    sphere("cushion2", (1.08, 1.42, 0.67), (0.19, 0.07, 0.16),
           pattern_mat("cushion2", "stripes", "#7FA79B", "#F2E8D8", scale=6), rot=(0.25, 0, -0.1))
    box("throw", (1.2, 1.1, 0.535), (0.45, 0.55, 0.02), mat("throw", "#B5655A", rough=0.9, sheen=0.6, bump=0.2), 0.01)

    sx0, sy0 = 1.55, 1.55
    for name, loc, dims in (("shelf_l", (sx0 - 0.42, sy0, 0.85), (0.03, 0.32, 1.7)),
                            ("shelf_r", (sx0 + 0.42, sy0, 0.85), (0.03, 0.32, 1.7)),
                            ("shelf_back", (sx0, sy0 + 0.15, 0.85), (0.84, 0.02, 1.7))):
        box(name, loc, dims, wood, 0.005)
    book_cols = ["#B5493E", "#3E6C8F", "#E0B44C", "#6E8F5A", "#8A5A8F", "#D98B5F", "#2F4A5E", "#EFE4CF"]
    for k, z in enumerate((0.05, 0.45, 0.85, 1.25, 1.68)):
        box(f"shelf{k}", (sx0, sy0, z), (0.84, 0.32, 0.025), wood, 0.004)
        if k < 4:
            x = sx0 - 0.38
            while x < sx0 + 0.3:
                w, h = RNG.uniform(0.025, 0.05), RNG.uniform(0.22, 0.32)
                box(f"book{k}_{x:.2f}", (x + w / 2, sy0 - 0.02, z + 0.0125 + h / 2), (w, 0.22, h),
                    mat(f"bk{k}{x:.2f}", RNG.choice(book_cols), rough=0.6), 0.003, rot=(0, RNG.uniform(-0.03, 0.03), 0))
                x += w + 0.004
    sphere("vase", (sx0 + 0.25, sy0 - 0.02, 1.38), (0.06, 0.06, 0.11), mat("vase", "#6F9DB0", rough=0.2, coat=0.6))
    for i, (x, z, w, h, c) in enumerate(((0.25, 1.55, 0.38, 0.3, "#E7B07A"), (0.75, 1.62, 0.28, 0.36, "#8DB6C9"),
                                         (0.5, 1.2, 0.22, 0.16, "#C98E9E"))):
        box(f"frame{i}", (x, 1.735, z), (w, 0.025, h), wood, 0.006)
        box(f"art{i}", (x, 1.72, z), (w - 0.05, 0.01, h - 0.05), mat(f"art{i}", c, rough=0.7), 0.0)
    lx, ly = -0.15, 1.45
    cyl("lamp_base", (lx, ly, 0.015), 0.14, 0.03, metal)
    cyl("lamp_pole", (lx, ly, 0.75), 0.012, 1.5, metal)
    cyl("lamp_shade", (lx, ly, 1.5), 0.2, 0.28, lampshade, r2=0.13)
    pl = bpy.data.lights.new("lamp_light", "POINT")
    pl.energy = 35
    pl.color = lin("#FFC98A")[:3]
    po = bpy.data.objects.new("lamp_light", pl)
    bpy.context.scene.collection.objects.link(po)
    po.location = (lx, ly, 1.45)
    cyl("table_top", (-1.55, 0.95, 0.5), 0.26, 0.035, wood)
    cyl("table_leg", (-1.55, 0.95, 0.25), 0.03, 0.5, wood)
    cyl("mug", (-1.45, 0.9, 0.56), 0.035, 0.08, mat("mug", "#E9DCC6", rough=0.3, coat=0.5))
    cyl("pot", (-1.85, 1.35, 0.2), 0.17, 0.4, pot, r2=0.2)
    for i in range(14):
        a = i * 2.4
        h = 0.45 + RNG.uniform(0, 0.55)
        loc = (-1.85 + 0.12 * math.cos(a), 1.35 + 0.12 * math.sin(a), h)
        sphere(f"leaf{i}", loc, (0.12, 0.035, 0.07), leaf, rot=(RNG.uniform(-0.6, 0.6), RNG.uniform(-0.5, 0.5), a))
    cyl("rug", (0.05, 0.25, 0.004), 1.1, 0.008, rug)


def lights_camera():
    scene = bpy.context.scene
    world = bpy.data.worlds.new("world")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = lin("#E9D7BF")
    bg.inputs["Strength"].default_value = 0.35

    def light(name, kind, loc, energy, colour, size=1.0, target=(0, 0, 0.8)):
        d = bpy.data.lights.new(name, kind)
        d.energy = energy
        d.color = lin(colour)[:3]
        if kind == "AREA":
            d.size = size
        o = bpy.data.objects.new(name, d)
        scene.collection.objects.link(o)
        o.location = loc
        t = empty(name + "_t", target)
        c = o.constraints.new("TRACK_TO")
        c.target = t
        return o

    sun = light("sun", "SUN", (-1.4, 4.0, 3.0), 4.5, "#FFD7A3", target=(0.2, 0, 0.6))   # warm light through the window
    sun.data.angle = math.radians(4)
    light("key", "AREA", (-1.3, -1.8, 1.9), 200, "#FFE4C4", size=1.4, target=(0, 0, 0.9))
    light("fill", "AREA", (1.6, -1.4, 1.2), 35, "#D9E4FF", size=2.0, target=(0, 0, 0.8))
    light("rim", "AREA", (0.9, 1.0, 1.6), 90, "#FFD9A8", size=0.8, target=(0, 0, 0.95))
    light("bounce", "AREA", (0, -0.6, 0.02), 25, "#F0C9A0", size=1.5, target=(0, 0, 1.0))

    cam_d = bpy.data.cameras.new("cam")
    cam_d.lens = 50
    cam = bpy.data.objects.new("cam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    target = empty("cam_target", (0, 0, 0.78))
    c = cam.constraints.new("TRACK_TO")
    c.target = target
    focus = empty("focus", (0, -0.1, 0.95))
    cam_d.dof.use_dof = True
    cam_d.dof.focus_object = focus
    cam_d.dof.aperture_fstop = 2.0
    return cam


# ----------------------------------------------------------------------------- acting
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def pose(ao, bone, t, *rots):
    """Key a bone rotation given as (world_axis, angle) pairs in the rest pose; Bezier keys give eased motion."""
    pb = ao.pose.bones[bone]
    inv = ao.data.bones[bone].matrix_local.to_3x3().inverted()
    q = Quaternion()
    for axis, ang in rots:
        q = Quaternion((inv @ Vector(axis)).normalized(), ang) @ q
    pb.rotation_quaternion = q
    pb.keyframe_insert("rotation_quaternion", frame=F(t))


def animate(rig, cam):
    end, ao = DUR, rig["arm"]
    key(cam, "location", 0, (0.3, -2.15, 0.95))
    key(cam, "location", end, (0.12, -1.75, 0.92))

    # body: breathing plus a small lean into the wave and a hip shift the other way
    for t, lean, breathe, hip in ((0, 0, 0, 0), (0.5, -0.01, -0.02, 0.01), (0.9, 0.045, 0, -0.025), (1.5, 0.05, -0.02, -0.03),
                                  (2.1, 0.045, 0, -0.025), (2.7, 0.05, -0.02, -0.03), (3.3, 0.01, 0, -0.01), (end, 0, -0.015, 0)):
        pose(ao, "chest", t, (Y, lean), (X, breathe))
        pose(ao, "pelvis", t, (Y, hip))

    # right arm wave: anticipation dip -> elbow up to shoulder height with the forearm upright (overshoot, settle)
    # -> hand swings side to side from the elbow, wrist trailing -> arm lowers and settles
    UP, FWD = -1.72, -0.32                                   # upper arm raised out to the side, a little forward
    BENT = -1.3                                              # forearm bent up from the elbow
    for t, ua, fw in ((0, 0, 0), (0.35, 0.08, 0), (0.75, UP - 0.12, FWD), (0.95, UP, FWD), (2.85, UP, FWD),
                      (3.3, -0.35, -0.1), (3.6, 0.05, 0), (end, 0, 0)):
        pose(ao, "upperarm.R", t, (Y, ua), (Z, fw))
    for t, fa in ((0, 0), (0.35, -0.15), (0.75, BENT - 0.25), (0.95, BENT)):
        pose(ao, "forearm.R", t, (Y, fa))
    t, sign, k = 1.08, 1, 0
    while t < 2.75:
        amp = 0.36 if 0 < k < 8 else 0.24                    # ease in and out of the waving
        pose(ao, "forearm.R", t, (Y, BENT + amp * sign))
        pose(ao, "hand.R", t + 0.06, (Y, -0.28 * sign))      # wrist lags behind the forearm (follow-through)
        t += 0.18
        sign, k = -sign, k + 1
    pose(ao, "forearm.R", 2.95, (Y, BENT))
    pose(ao, "forearm.R", 3.3, (Y, -0.45))
    pose(ao, "forearm.R", 3.65, (Y, 0.05))
    pose(ao, "forearm.R", end, (Y, 0))
    pose(ao, "hand.R", 0, (Y, 0))
    pose(ao, "hand.R", 0.95, (Y, 0.15))
    pose(ao, "hand.R", 3.0, (Y, 0.1))
    pose(ao, "hand.R", 3.45, (Y, -0.2))
    pose(ao, "hand.R", end, (Y, 0))
    # left arm stays relaxed, slight bend, small counter-swing
    for t, a, bend in ((0, 0.0, 0.0), (0.9, 0.12, 0.25), (2.0, 0.1, 0.3), (3.3, 0.05, 0.15), (end, 0.0, 0.05)):
        pose(ao, "upperarm.L", t, (Y, a), (X, -0.08 * bend))
        pose(ao, "forearm.L", t, (X, -bend))

    # head: tilts toward the waving hand, small happy bobs in time with the wave
    for t, rx, ry, rz in ((0, 0, 0, 0), (0.45, 0.03, 0.0, 0.0), (0.95, -0.03, 0.11, 0.06), (1.44, 0.02, 0.13, 0.05),
                          (1.98, -0.03, 0.1, 0.07), (2.52, 0.02, 0.13, 0.05), (3.1, 0.0, 0.04, 0.02), (end, 0, 0, 0)):
        pose(ao, "head", t, (X, rx), (Y, ry), (Z, rz))

    for t0 in (0.35, 2.75):
        for sx in (-1, 1):
            lid = rig[f"lid{sx}"]
            key(lid, "rotation_euler", t0, (-0.15, 0, 0))
            key(lid, "rotation_euler", t0 + 0.07, (1.3, 0, 0))
            key(lid, "rotation_euler", t0 + 0.18, (-0.15, 0, 0))
    for sx in (-1, 1):
        b = rig[f"brow{sx}"]
        key(b, "location", 0, (0, 0, 0))
        key(b, "location", 0.9, (0, 0, 0.007))
        key(b, "location", 2.8, (0, 0, 0.005))
        key(b, "location", end, (0, 0, 0))

    m = rig["mouth"]
    key(m, "scale", 0, (1, 1, 0.001))
    t, i = 0.9, 0
    while t < 2.9:
        key(m, "scale", t, (0.9, 1, 3.6 if i % 3 != 2 else 2.4) if i % 2 == 0 else (1, 1, 0.9))
        t += 0.12
        i += 1
    key(m, "scale", 3.0, (1, 1, 0.001))


def setup_render(out_dir, percent):
    scene = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except TypeError:
            continue
    ee = scene.eevee
    for attr, val in (("taa_render_samples", 48), ("use_raytracing", True), ("use_shadows", True),
                      ("shadow_ray_count", 2), ("shadow_step_count", 8), ("use_fast_gi", True)):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass
    r = scene.render
    for attr, val in (("hair_type", "STRIP"), ("hair_subdiv", 1)):
        try:
            setattr(r, attr, val)
        except Exception:
            pass
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, percent
    r.fps = FPS
    scene.frame_start, scene.frame_end = 1, F(DUR)
    r.image_settings.file_format = "PNG"
    scene.view_settings.exposure = -0.15
    for look in ("AgX - Punchy", "Punchy", "AgX - Medium High Contrast"):
        try:
            scene.view_settings.look = look
            break
        except Exception:
            pass
    r.filepath = os.path.join(out_dir, "f_")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out_dir = argv[0] if argv else os.path.abspath("blender-out")
    mode = argv[1] if len(argv) > 1 else "still"
    percent = int(argv[2]) if len(argv) > 2 else 50
    os.makedirs(out_dir, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build_room()
    rig = build_sophie()
    cam = lights_camera()
    animate(rig, cam)
    setup_render(out_dir, percent)
    scene = bpy.context.scene
    if mode == "still":
        scene.frame_set(F(1.6))
        scene.render.filepath = os.path.join(out_dir, "still.png")
        bpy.ops.render.render(write_still=True)
    elif mode == "face":
        scene.frame_set(F(0.1))
        cam.constraints.clear()
        cam.animation_data_clear()
        cam.location = (0.0, -0.9, 0.98)
        cam.rotation_euler = (math.radians(90), 0, 0)
        scene.render.filepath = os.path.join(out_dir, "face.png")
        bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "scene.blend"))


main()

"""Blender 3D test scene: one code-built character in a living room, animated smoothly.

Run inside Blender (free, local):
    blender -b --python src/poppyville/blender3d/test_scene.py -- <out_dir> [still|anim] [percent]

Everything is generated from code: no downloaded models, no paid services.
"""
import math
import os
import sys

import bpy
from mathutils import Quaternion, Vector

FPS = 30
DUR = 4.0


def F(t: float) -> int:
    return 1 + round(t * FPS)


def lin(h: str) -> tuple:
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, 1.0)


def mat(name, colour, rough=0.5, sss=0.0, coat=0.0, emit=0.0, sheen=0.0):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes.get("Principled BSDF")

    def setin(n, v):
        if n in b.inputs:
            b.inputs[n].default_value = v
    setin("Base Color", lin(colour))
    setin("Roughness", rough)
    setin("Subsurface Weight", sss)
    setin("Subsurface Radius", (0.6, 0.25, 0.15))
    setin("Subsurface Scale", 0.03)
    setin("Coat Weight", coat)
    setin("Sheen Weight", sheen)
    if emit:
        setin("Emission Color", lin(colour))
        setin("Emission Strength", emit)
    return m


def _parent(o, parent):
    if parent is not None:
        bpy.context.view_layer.update()
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.empty_display_size = 0.05
    _parent(o, parent)
    return o


def sphere(name, loc, scale, material, parent=None, seg=40, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    _parent(o, parent)
    return o


def box(name, loc, dims, material, bevel=0.06):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m = o.modifiers.new("bevel", "BEVEL")
    m.width = bevel
    m.segments = 5
    try:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
    except Exception:
        bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    return o


def cyl(name, loc, r, depth, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    try:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
    except Exception:
        bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    return o


def key(o, path, t, value, index=-1):
    setattr_path = path.split(".")
    target = o
    for p in setattr_path[:-1]:
        target = getattr(target, p)
    attr = setattr_path[-1]
    if index >= 0:
        getattr(target, attr)[index] = value
    else:
        setattr(target, attr, value)
    o.keyframe_insert(data_path=path, index=index, frame=F(t))


# ----------------------------------------------------------------------------- character
JOINTS = {  # name: (position, (radius_x, radius_y)) - a kid about 1.2 m tall, big head
    "pelvis": ((0, 0, 0.45), (0.15, 0.12)), "spine": ((0, 0, 0.6), (0.135, 0.105)),
    "chest": ((0, 0, 0.74), (0.145, 0.11)), "neck": ((0, 0, 0.84), (0.045, 0.045)),
}
for _sx, _s in ((-1, "L"), (1, "R")):
    JOINTS.update({
        f"sh{_s}": ((_sx * 0.15, 0, 0.765), (0.056, 0.056)), f"el{_s}": ((_sx * 0.205, 0, 0.605), (0.041, 0.041)),
        f"wr{_s}": ((_sx * 0.222, 0, 0.475), (0.034, 0.031)), f"ha{_s}": ((_sx * 0.228, -0.005, 0.41), (0.044, 0.032)),
        f"hp{_s}": ((_sx * 0.075, 0, 0.42), (0.062, 0.062)), f"kn{_s}": ((_sx * 0.08, 0, 0.25), (0.044, 0.044)),
        f"an{_s}": ((_sx * 0.08, 0, 0.075), (0.037, 0.037)),
    })
EDGES = [("pelvis", "spine"), ("spine", "chest"), ("chest", "neck")]
for _s in ("L", "R"):
    EDGES += [("chest", f"sh{_s}"), (f"sh{_s}", f"el{_s}"), (f"el{_s}", f"wr{_s}"), (f"wr{_s}", f"ha{_s}"),
              ("pelvis", f"hp{_s}"), (f"hp{_s}", f"kn{_s}"), (f"kn{_s}", f"an{_s}")]
BONES = [  # name, head joint, tail joint, parent
    ("pelvis", (0, 0, 0.42), (0, 0, 0.55), None), ("spine", (0, 0, 0.55), (0, 0, 0.7), "pelvis"),
    ("chest", (0, 0, 0.7), (0, 0, 0.8), "spine"), ("neck", (0, 0, 0.8), (0, 0, 0.86), "chest"),
    ("head", (0, 0, 0.86), (0, 0, 1.1), "neck"),
]
for _s in ("L", "R"):
    BONES += [(f"upperarm.{_s}", f"sh{_s}", f"el{_s}", "chest"), (f"forearm.{_s}", f"el{_s}", f"wr{_s}", f"upperarm.{_s}"),
              (f"hand.{_s}", f"wr{_s}", f"ha{_s}", f"forearm.{_s}"), (f"thigh.{_s}", f"hp{_s}", f"kn{_s}", "pelvis"),
              (f"shin.{_s}", f"kn{_s}", f"an{_s}", f"thigh.{_s}")]


def _pos(j):
    return JOINTS[j][0] if isinstance(j, str) else j


def _select_only(*objs, active=None):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active or objs[-1]


def layered_material(name, skin, top, shorts):
    """Skin, top and shorts BSDFs mixed by the per-vertex clothing fields."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")

    def bsdf(spec):
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        for k, v in spec.items():
            if k in b.inputs:
                b.inputs[k].default_value = v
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
    nt.links.new(bsdf(skin).outputs[0], mix1.inputs[1])
    nt.links.new(bsdf(top).outputs[0], mix1.inputs[2])
    mix2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mask("shorts"), mix2.inputs[0])
    nt.links.new(mix1.outputs[0], mix2.inputs[1])
    nt.links.new(bsdf(shorts).outputs[0], mix2.inputs[2])
    nt.links.new(mix2.outputs[0], out.inputs["Surface"])
    return m


def body_mesh(materials):
    """One continuous body from a joint skeleton (Skin modifier), smoothed, colour-blocked into clothes."""
    names = list(JOINTS)
    me = bpy.data.meshes.new("body")
    me.from_pydata([JOINTS[n][0] for n in names], [(names.index(a), names.index(b)) for a, b in EDGES], [])
    o = bpy.data.objects.new("body", me)
    bpy.context.scene.collection.objects.link(o)
    sk = o.modifiers.new("skin", "SKIN")
    sk.use_smooth_shade = True
    sk.branch_smoothing = 0.6
    for i, n in enumerate(names):
        v = me.skin_vertices[0].data[i]
        v.radius = JOINTS[n][1]
        v.use_root = n == "pelvis"
    sub = o.modifiers.new("sub", "SUBSURF")
    sub.levels = sub.render_levels = 2
    _select_only(o)
    bpy.ops.object.modifier_apply(modifier="skin")
    bpy.ops.object.modifier_apply(modifier="sub")
    # Clothing as smooth fields stored per vertex (positive = covered); the shader cuts at 0, so hems are clean lines.
    top_a = o.data.attributes.new("top", "FLOAT", "POINT")
    shorts_a = o.data.attributes.new("shorts", "FLOAT", "POINT")
    segs = [(a, b, Vector(_pos(a)), Vector(_pos(b))) for a, b in EDGES]
    for i, v in enumerate(o.data.vertices):
        p = v.co
        best = None
        for a, b, pa, pb in segs:
            ab = pb - pa
            t = max(0.0, min(1.0, (p - pa).dot(ab) / ab.length_squared))
            dist = (p - (pa + ab * t)).length
            if best is None or dist < best[0]:
                best = (dist, a, b, t)
        _, a, b, t = best
        z = p.z
        if b.startswith("el"):                        # upper arm: short sleeve to 45% of the way to the elbow
            top, shorts = 0.45 - t, -1.0
        elif b.startswith("kn"):                      # thigh: shorts to 40% of the way to the knee
            top, shorts = -1.0, 0.4 - t
        elif a in ("pelvis", "spine", "chest") and not b.startswith("wr"):
            top, shorts = min(z - 0.5, 0.815 - z), min(0.5 - z, 1.0)
        else:
            top, shorts = -1.0, -1.0
        top_a.data[i].value = top
        shorts_a.data[i].value = shorts
    o.data.materials.append(materials)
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


def attach(obj, ao, bone):
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.parent = ao
    obj.parent_type = "BONE"
    obj.parent_bone = bone
    bpy.context.view_layer.update()
    obj.matrix_world = mw


def build_sophie(origin=(0, 0, 0)):
    SKIN = mat("skin", "#E2B28C", rough=0.45, sss=0.25)
    SKIN_D = mat("skin_d", "#D29E79", rough=0.5, sss=0.2)
    CHEEK = mat("cheek", "#EE9C93", rough=0.6)
    HAIR = mat("hair", "#2E1F18", rough=0.32, coat=0.3)
    SHOE = mat("shoe", "#F6F3EE", rough=0.4)
    SOLE = mat("sole", "#EE7C96", rough=0.5)
    WHITE = mat("eyewhite", "#FBFAF7", rough=0.15)
    IRIS = mat("iris", "#5B3A22", rough=0.1, coat=0.6)
    BLACK = mat("pupil", "#141010", rough=0.1)
    SPARK = mat("spark", "#FFFFFF", emit=6.0)
    MOUTH = mat("mouth", "#7E2F33", rough=0.4)
    RIBBON = mat("ribbon", "#F38BA8", rough=0.55, sheen=0.3)

    rig = {}
    ao = build_armature()
    rig["arm"] = ao
    body = body_mesh(layered_material(
        "body",
        {"Base Color": lin("#E2B28C"), "Roughness": 0.45, "Subsurface Weight": 0.25, "Subsurface Scale": 0.03,
         "Subsurface Radius": (0.6, 0.25, 0.15)},
        {"Base Color": lin("#A98DEB"), "Roughness": 0.8, "Sheen Weight": 0.4},
        {"Base Color": lin("#4F7DC8"), "Roughness": 0.75, "Sheen Weight": 0.2}))
    _select_only(body, ao, active=ao)
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")

    head = empty("head", (0, 0, 0.86))
    rig["head"] = head
    sphere("headm", (0, 0, 0.99), (0.2, 0.19, 0.2), SKIN, head, seg=64)
    for sx in (-1, 1):
        sphere(f"ear{sx}", (sx * 0.195, 0, 0.975), (0.03, 0.02, 0.042), SKIN_D, head)
        sphere(f"cheek{sx}", (sx * 0.112, -0.138, 0.93), (0.034, 0.012, 0.024), CHEEK, head)
        ex, ez = sx * 0.072, 1.0
        eye = empty(f"eye{sx}", (ex, -0.15, ez), head)
        rig[f"eye{sx}"] = eye
        sphere(f"white{sx}", (ex, -0.15, ez), (0.058, 0.04, 0.066), WHITE, eye)
        sphere(f"iris{sx}", (ex, -0.184, ez - 0.006), (0.037, 0.012, 0.042), IRIS, eye)
        sphere(f"pupil{sx}", (ex, -0.192, ez - 0.006), (0.02, 0.008, 0.023), BLACK, eye)
        sphere(f"spark{sx}", (ex + 0.013, -0.2, ez + 0.012), (0.009, 0.005, 0.009), SPARK, eye, seg=16)
        brow = empty(f"brow{sx}", (ex, -0.158, 1.088), head)
        rig[f"brow{sx}"] = brow
        sphere(f"browm{sx}", (ex, -0.158, 1.088), (0.038, 0.01, 0.009), HAIR, brow, rot=(0, sx * -0.12, 0))
    sphere("nose", (0, -0.188, 0.952), (0.022, 0.014, 0.016), SKIN_D, head)
    mouth = empty("mouth", (0, -0.166, 0.893), head)
    rig["mouth"] = mouth
    sphere("mouthm", (0, -0.166, 0.893), (0.042, 0.008, 0.011), MOUTH, mouth)
    sphere("haircap", (0, 0.045, 1.04), (0.213, 0.2, 0.19), HAIR, head, seg=64)
    sphere("fringe", (0, -0.1, 1.14), (0.17, 0.08, 0.055), HAIR, head, rot=(0.35, 0, 0))
    for sx in (-1, 1):
        sphere(f"side{sx}", (sx * 0.17, 0.03, 1.03), (0.055, 0.12, 0.12), HAIR, head)
        tail = empty(f"tail{sx}", (sx * 0.21, 0.04, 1.0), head)
        rig[f"tail{sx}"] = tail
        sphere(f"tailm{sx}", (sx * 0.255, 0.05, 0.93), (0.06, 0.06, 0.085), HAIR, tail)
        sphere(f"tailend{sx}", (sx * 0.27, 0.05, 0.84), (0.04, 0.04, 0.05), HAIR, tail)
        sphere(f"ribbon{sx}", (sx * 0.225, 0.04, 1.0), (0.04, 0.025, 0.03), RIBBON, tail)
    attach(head, ao, "head")
    for sx, s in ((-1, "L"), (1, "R")):
        x = sx * 0.08
        shoe = sphere(f"shoe_{s}", (x, -0.03, 0.045), (0.062, 0.095, 0.045), SHOE)
        sole = sphere(f"sole_{s}", (x, -0.03, 0.018), (0.064, 0.098, 0.018), SOLE)
        sock = sphere(f"cuff_{s}", (x, 0, 0.09), (0.042, 0.042, 0.02), SHOE)
        for o in (shoe, sole, sock):
            attach(o, ao, f"shin.{s}")
    return rig


# ----------------------------------------------------------------------------- set
def build_room():
    floor = mat("floor", "#C99D72", rough=0.55)
    wall = mat("wall", "#F4E6CF", rough=0.9)
    wall2 = mat("wall2", "#EBD7BB", rough=0.9)
    sky = mat("window", "#FFF3D6", emit=4.0)
    frame = mat("frame", "#FFFFFF", rough=0.5)
    sofa = mat("sofa", "#7FAFA6", rough=0.85, sheen=0.5)
    cushion = mat("cushion", "#F2C46B", rough=0.85, sheen=0.5)
    rug = mat("rug", "#E9A985", rough=0.95, sheen=0.4)
    pot = mat("pot", "#D9764F", rough=0.6)
    leaf = mat("leaf", "#5FA35A", rough=0.5)
    wood = mat("wood", "#9B6B45", rough=0.5)

    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(floor)
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 1.7, 3), rotation=(math.pi / 2, 0, 0))
    bpy.context.active_object.data.materials.append(wall)
    bpy.ops.mesh.primitive_plane_add(size=12, location=(-2.2, 0, 3), rotation=(math.pi / 2, 0, math.pi / 2))
    bpy.context.active_object.data.materials.append(wall2)

    box("winframe", (-0.95, 1.68, 1.55), (1.0, 0.06, 1.1), frame, 0.02)
    box("winglass", (-0.95, 1.64, 1.55), (0.86, 0.02, 0.96), sky, 0.005)
    box("winbar", (-0.95, 1.62, 1.55), (0.04, 0.02, 0.96), frame, 0.005)
    box("sofa_base", (0.75, 1.2, 0.24), (1.7, 0.75, 0.42), sofa, 0.1)
    box("sofa_back", (0.75, 1.5, 0.6), (1.7, 0.22, 0.75), sofa, 0.1)
    for x in (-0.12, 1.62):
        box(f"sofa_arm{x}", (x, 1.2, 0.48), (0.2, 0.75, 0.5), sofa, 0.09)
    sphere("cushion1", (0.35, 1.32, 0.62), (0.22, 0.08, 0.18), cushion, rot=(0.2, 0, 0.1))
    sphere("cushion2", (1.2, 1.32, 0.6), (0.2, 0.08, 0.17), mat("cushion2", "#E88A8A", rough=0.85), rot=(0.2, 0, -0.1))
    cyl("rug", (0, 0.15, 0.006), 0.85, 0.012, rug)
    cyl("pot", (-1.6, 1.25, 0.22), 0.17, 0.44, pot)
    for i, (dx, dz, s) in enumerate(((0, 0.62, 0.22), (-0.12, 0.78, 0.17), (0.12, 0.8, 0.16), (0, 0.95, 0.14))):
        sphere(f"leaf{i}", (-1.6 + dx, 1.25, dz), (s, s * 0.9, s), leaf)
    cyl("tableleg", (-1.25, -0.2, 0.22), 0.04, 0.44, wood)
    cyl("tabletop", (-1.25, -0.2, 0.45), 0.32, 0.04, wood)


def lights_camera():
    scene = bpy.context.scene
    world = bpy.data.worlds.new("world")
    scene.world = world
    try:
        world.use_nodes = True
    except Exception:
        pass
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = lin("#F3E2CB")
    bg.inputs["Strength"].default_value = 0.45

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

    sun = light("sun", "SUN", (-1.5, 3.0, 3.5), 3.5, "#FFE1B5")
    sun.data.angle = math.radians(8)
    light("key", "AREA", (-1.6, -2.2, 2.4), 260, "#FFF1E0", size=2.5)
    light("fill", "AREA", (2.0, -1.6, 1.3), 70, "#DCE8FF", size=2.0)
    light("rim", "AREA", (1.2, 1.4, 2.0), 160, "#FFE6C8", size=1.0)

    cam_d = bpy.data.cameras.new("cam")
    cam_d.lens = 42
    cam = bpy.data.objects.new("cam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    target = empty("cam_target", (0, 0, 0.74))
    c = cam.constraints.new("TRACK_TO")
    c.target = target
    cam_d.dof.use_dof = True
    cam_d.dof.focus_object = target
    cam_d.dof.aperture_fstop = 2.8
    return cam


# ----------------------------------------------------------------------------- acting


def pose(ao, bone, t, *rots):
    """Key a bone rotation given as (world_axis, angle) pairs measured in the rest pose; eased by Bezier keys."""
    pb = ao.pose.bones[bone]
    inv = ao.data.bones[bone].matrix_local.to_3x3().inverted()
    q = Quaternion()
    for axis, ang in rots:
        q = Quaternion((inv @ Vector(axis)).normalized(), ang) @ q
    pb.rotation_quaternion = q
    pb.keyframe_insert("rotation_quaternion", frame=F(t))


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def animate(rig, cam):
    end, ao = DUR, rig["arm"]
    key(cam, "location", 0, (0.25, -3.3, 1.0))
    key(cam, "location", end, (0.05, -2.55, 0.92))

    # breathing and weight shift: the body is never fully still
    for i in range(9):
        t = i * 0.5
        pose(ao, "pelvis", t, (Y, 0.025 if i % 4 < 2 else -0.025))
        pose(ao, "chest", t, (X, -0.03 if i % 2 else 0.0))
    for s, sx in (("L", -1), ("R", 1)):
        pose(ao, f"thigh.{s}", 0, (Y, 0.0))
        pose(ao, f"forearm.{s}", 0, (Y, 0.0))

    # right arm: anticipation dip, raise with overshoot, wave from the elbow, settle with follow-through
    for t, a in ((0, 0.0), (0.5, 0.08), (0.95, -2.5), (1.1, -2.32), (2.6, -2.38), (3.3, -0.08), (3.55, 0.03), (end, 0.0)):
        pose(ao, "upperarm.R", t, (Y, a))
    pose(ao, "forearm.R", 0.95, (Y, 0.35))
    t, sign = 1.1, 1
    while t < 2.6:
        pose(ao, "forearm.R", t, (Y, 0.5 * sign))
        t += 0.22
        sign = -sign
    pose(ao, "forearm.R", 3.05, (Y, -0.25))
    pose(ao, "forearm.R", 3.6, (Y, 0.0))
    for t, a in ((1.0, 0.1), (2.6, 0.25), (3.2, -0.2), (end, 0.0)):
        pose(ao, "hand.R", t, (Y, a))
    # left arm relaxes forward a little, then back
    for t, a, b in ((0, 0.0, 0.0), (1.0, 0.12, 0.18), (3.0, 0.08, 0.12), (end, 0.0, 0.0)):
        pose(ao, "upperarm.L", t, (Y, a), (X, b))
    pose(ao, "forearm.L", 1.0, (X, 0.35))
    pose(ao, "forearm.L", end, (X, 0.0))

    # head: tilt into the wave, small nods while talking
    for t, rx, ry, rz in ((0, 0, 0, 0), (0.6, 0.05, 0, 0.05), (1.2, 0, -0.14, 0.04), (1.9, 0.08, -0.1, 0),
                          (2.4, 0, -0.12, 0), (3.1, 0.06, 0.06, -0.04), (end, 0, 0.04, 0)):
        pose(ao, "head", t, (X, rx), (Y, ry), (Z, rz))
    for sx in (-1, 1):
        tl = rig[f"tail{sx}"]
        for t, a in ((0, 0), (0.8, 0.12 * sx), (1.4, -0.18 * sx), (2.1, 0.1 * sx), (2.8, -0.08 * sx), (3.5, 0.05 * sx), (end, 0)):
            key(tl, "rotation_euler", t, (0, a, 0))

    for t0 in (0.35, 2.75):
        for sx in (-1, 1):
            e = rig[f"eye{sx}"]
            key(e, "scale", t0, (1, 1, 1))
            key(e, "scale", t0 + 0.06, (1, 1, 0.08))
            key(e, "scale", t0 + 0.16, (1, 1, 1))
    for sx in (-1, 1):
        b = rig[f"brow{sx}"]
        loc = tuple(b.location)
        key(b, "location", 0, loc)
        key(b, "location", 0.9, (loc[0], loc[1], loc[2] + 0.018))
        key(b, "location", 2.8, (loc[0], loc[1], loc[2] + 0.012))
        key(b, "location", end, loc)

    m = rig["mouth"]
    key(m, "scale", 0, (1, 1, 1))
    t, i = 0.9, 0
    while t < 2.9:
        key(m, "scale", t, (0.85, 1, 3.2 if i % 3 != 2 else 2.0) if i % 2 == 0 else (1, 1, 1.1))
        t += 0.12
        i += 1
    key(m, "scale", 3.0, (1.15, 1, 1.0))


def setup_render(out_dir, percent):
    scene = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except TypeError:
            continue
    ee = scene.eevee
    for attr, val in (("taa_render_samples", 32), ("use_raytracing", True), ("use_shadows", True),
                      ("use_gtao", True), ("shadow_ray_count", 2)):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, percent
    r.fps = FPS
    scene.frame_start, scene.frame_end = 1, F(DUR)
    r.image_settings.file_format = "PNG"
    scene.view_settings.exposure = -0.35
    for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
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
    else:
        bpy.ops.render.render(animation=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "scene.blend"))


main()

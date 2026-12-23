"""Shared Blender helpers: materials, basic shapes, animation keys, lights, camera and render settings."""

import math, os, random
from pathlib import Path
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

ROOT = Path(__file__).resolve().parent.parent
LIBRARY = ROOT / "library"
FONT = str(ROOT / "assets/fonts/Baloo2-ExtraBold.ttf")
R = math.radians


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(n, c, rough=0.5, metal=0, sheen=0, coat=0, emit=0):
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    m.diffuse_color = (*c, 1)
    b = m.node_tree.nodes["Principled BSDF"]
    I = b.inputs
    I["Base Color"].default_value = (*c, 1)
    I["Roughness"].default_value = rough
    I["Metallic"].default_value = metal
    I["Sheen Weight"].default_value = sheen
    I["Coat Weight"].default_value = coat
    if emit:
        I["Emission Color"].default_value = (*c, 1)
        I["Emission Strength"].default_value = emit
    return m


def fin(o, n, m, par=None, smooth=True):
    o.name = n
    if m:
        o.data.materials.clear()
        o.data.materials.append(m)
    if smooth and hasattr(o.data, "polygons"):
        for p in o.data.polygons:
            p.use_smooth = True
    if par:
        o.parent = par
    return o


def ball(n, l, s, m, par=None, rot=(0, 0, 0), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=l, rotation=rot)
    o = bpy.context.object
    o.scale = s if hasattr(s, "__len__") else (s,) * 3
    return fin(o, n, m, par)


def cyl(n, l, r, d, m, par=None, rot=(0, 0, 0), bev=0.02, r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=r, radius2=r if r2 is None else r2, depth=d, location=l, rotation=rot)
    o = bpy.context.object
    if bev:
        b = o.modifiers.new("b", "BEVEL")
        b.width = bev
        b.segments = 4
        b.limit_method = "ANGLE"
    return fin(o, n, m, par)


def tor(n, l, R1, r, m, par=None, rot=(0, 0, 0), sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=R1, minor_radius=r, major_segments=64, minor_segments=16, location=l, rotation=rot
    )
    o = bpy.context.object
    o.scale = sc
    return fin(o, n, m, par)


def box(n, l, s, m, par=None, rot=(0, 0, 0), bev=0.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=l, rotation=rot)
    o = bpy.context.object
    o.scale = s
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev:
        b = o.modifiers.new("b", "BEVEL")
        b.width = bev
        b.segments = 4
    return fin(o, n, m, par)


def tube(n, pts, r, m, par=None):
    c = bpy.data.curves.new(n, "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = r
    c.bevel_resolution = 6
    c.use_fill_caps = True
    s = c.splines.new("NURBS")
    s.points.add(len(pts) - 1)
    s.use_endpoint_u = True
    s.order_u = 4
    for p, q in zip(s.points, pts):
        p.co = (*q, 1)
    o = bpy.data.objects.new(n, c)
    bpy.context.collection.objects.link(o)
    c.materials.append(m)
    if par:
        o.parent = par
    return o


def empty(n, l, par=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new(n, None)
    bpy.context.collection.objects.link(o)
    o.location = l
    o.rotation_euler = rot
    o.empty_display_size = 0.2
    if par:
        o.parent = par
    return o


def hemi(n, l, s, m, par, rot, th=0.02):
    o = ball(n, l, s, m, par, rot, 64)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.001], context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    if th:
        k = o.modifiers.new("s", "SOLIDIFY")
        k.thickness = th
        k.offset = 1
    return o


def light(studio=False):
    w = bpy.data.worlds.new("W")
    bpy.context.scene.world = w
    w.use_nodes = True
    b = w.node_tree.nodes.get("Background")
    b.inputs[0].default_value = (0.35, 0.62, 1, 1) if not studio else (0.75, 0.85, 1, 1)
    b.inputs[1].default_value = 0.75
    l = bpy.data.lights.new("Sun", "SUN")
    l.energy = 3.6
    l.angle = 0.12
    l.color = (1, 0.93, 0.8)
    o = bpy.data.objects.new("Sun", l)
    bpy.context.collection.objects.link(o)
    o.rotation_euler = (R(48), R(6), R(-38))
    for n, p, e, c in [("Rim", (3, 4, 4), 260, (1, 0.75, 0.5)), ("Fill", (-4, -4, 3), 130, (0.75, 0.88, 1))]:
        l = bpy.data.lights.new(n, "AREA")
        l.energy = e
        l.size = 3
        l.color = c
        o = bpy.data.objects.new(n, l)
        bpy.context.collection.objects.link(o)
        o.location = p
        o.rotation_euler = (Vector((0, 0, 1.4)) - Vector(p)).to_track_quat("-Z", "Y").to_euler()


def cam(p, t, lens, dof=None):
    c = bpy.data.cameras.new("Cam")
    c.lens = lens
    o = bpy.data.objects.new("Cam", c)
    bpy.context.collection.objects.link(o)
    o.location = p
    o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o
    if dof:
        c.dof.use_dof = True
        c.dof.focus_distance = dof
        c.dof.aperture_fstop = 1.0
    return o


def setup(w, h, s):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = s
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.max_bounces = 5
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Khronos PBR Neutral"
    sc.render.threads_mode = "AUTO"


def shot(f):
    bpy.context.scene.render.filepath = f
    bpy.ops.render.render(write_still=True)


def key(o, f, loc=None, rot=None, sc=None):
    if loc is not None:
        o.location = loc
        o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_euler = rot
        o.keyframe_insert("rotation_euler", frame=f)
    if sc is not None:
        o.scale = sc if hasattr(sc, "__len__") else (sc,) * 3
        o.keyframe_insert("scale", frame=f)


def hide(o, f, v):
    o.hide_render = v
    o.hide_viewport = v
    o.keyframe_insert("hide_render", frame=f)
    o.keyframe_insert("hide_viewport", frame=f)


def tcam(p, t, lens):
    tg = empty("CAM_target", t)
    c = bpy.data.cameras.new("Cam")
    c.lens = lens
    o = bpy.data.objects.new("CAM", c)
    bpy.context.collection.objects.link(o)
    o.location = p
    k = o.constraints.new("TRACK_TO")
    k.target = tg
    k.track_axis = "TRACK_NEGATIVE_Z"
    k.up_axis = "UP_Y"
    bpy.context.scene.camera = o
    return (o, tg)


def txt(n, b, l, s, m, par=None, rot=(R(90), 0, 0), ex=0.03, bev=0.008):
    c = bpy.data.curves.new(n, "FONT")
    c.body = b
    c.size = s
    c.align_x = "CENTER"
    c.align_y = "CENTER"
    c.extrude = ex
    c.bevel_depth = bev
    c.font = bpy.data.fonts.load(FONT, check_existing=True)
    o = bpy.data.objects.new(n, c)
    bpy.context.collection.objects.link(o)
    o.location = l
    o.rotation_euler = rot
    c.materials.append(m)
    if par:
        o.parent = par
    return o


def start(f):
    reset()
    sc = bpy.context.scene
    sc.render.fps = 30
    sc.frame_start = 1
    sc.frame_end = f


def mark(*a):
    for f, n in a:
        bpy.context.scene.timeline_markers.new(n, frame=f)


def label(text, loc=(0, 0, 0), size=1.0, colour=(1, 0.65, 0.02), name=None, parent=None):
    """Big glossy 3D text, such as '10%' or '362 kg!'."""
    return txt(name or text, text, loc, size, mat("Num " + text, colour, 0.35, coat=0.4), parent, ex=0.1, bev=0.03)


def pop_in(obj, frame, size=1.0):
    """Scale from nothing with a little overshoot, starting at `frame`."""
    key(obj, frame, sc=0.001)
    key(obj, frame + 7, sc=size * 1.15)
    key(obj, frame + 12, sc=size)

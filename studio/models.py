"""Source code of every model in library/. Run build_library.py after changing one.

Episodes should NOT call these functions: they load the finished .blend files through lib.py.
"""

from PIL import Image, ImageDraw, ImageFont
from core import *

X = {
    "smug": dict(lid=(0.16, -0.06), tilt=0.1, brow=(-0.02, 0.035), pup=0.095, open=0.05, look=(0.0, 0)),
    "shock": dict(lid=(-1.5, -1.5), tilt=0, brow=(0.045, 0.045), pup=0.05, open=0.55, look=(0, 0)),
    "idea": dict(lid=(-0.95, -0.95), tilt=-0.1, brow=(0.04, 0.04), pup=0.12, open=0.34, look=(0.02, 0.05)),
    "fail": dict(lid=(0.1, 0.3), tilt=-0.25, brow=(-0.03, -0.03), pup=0.085, open=0.12, look=(-0.03, -0.05)),
}


def feathermat():
    m = mat("Feather body", (0.3, 0.38, 0.5), 0.6, sheen=0.35)
    nt = m.node_tree
    N = nt.nodes
    L = nt.links
    b = N["Principled BSDF"]
    g = N.new("ShaderNodeTexCoord")
    s = N.new("ShaderNodeSeparateXYZ")
    r = N.new("ShaderNodeValToRGB")
    mr = N.new("ShaderNodeMapRange")
    mr.inputs[1].default_value = 0.35
    mr.inputs[2].default_value = 2.85
    L.new(g.outputs["Object"], s.inputs[0])
    L.new(s.outputs[2], mr.inputs[0])
    L.new(mr.outputs[0], r.inputs[0])
    E = r.color_ramp.elements
    E[0].position = 0.0
    E[0].color = (0.62, 0.7, 0.8, 1)
    E[1].position = 1
    E[1].color = (0.1, 0.18, 0.36, 1)
    for p, c in [
        (0.3, (0.45, 0.55, 0.72, 1)),
        (0.45, (0.32, 0.36, 0.6, 1)),
        (0.53, (0.36, 0.16, 0.52, 1)),
        (0.6, (0.03, 0.42, 0.34, 1)),
        (0.67, (0.04, 0.32, 0.4, 1)),
        (0.75, (0.11, 0.2, 0.4, 1)),
    ]:
        e = E.new(p)
        e.color = c
    L.new(r.outputs[0], b.inputs["Base Color"])
    n = N.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 38
    bp = N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.03
    L.new(g.outputs["Object"], n.inputs["Vector"])
    L.new(n.outputs[0], bp.inputs["Height"])
    L.new(bp.outputs[0], b.inputs["Normal"])
    return m


def gamcha():
    m = mat("Gamcha", (0.8, 0.05, 0.04), 0.85, sheen=0.3)
    nt = m.node_tree
    N = nt.nodes
    L = nt.links
    g = N.new("ShaderNodeTexCoord")
    c = N.new("ShaderNodeTexChecker")
    c.inputs["Scale"].default_value = 1
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (36, 8, 1)
    c.inputs["Color1"].default_value = (0.75, 0.03, 0.03, 1)
    c.inputs["Color2"].default_value = (0.95, 0.78, 0.62, 1)
    L.new(g.outputs["UV"], mp.inputs[0])
    L.new(mp.outputs[0], c.inputs[0])
    L.new(c.outputs[0], N["Principled BSDF"].inputs["Base Color"])
    return m


def wing(name, loc, rot, M, root, point=False, curl=0):
    p = empty(name + "_pivot", loc, root, rot)
    ball(name + " shoulder", (0, 0, 0.12), (0.2, 0.13, 0.27), M["wing"], p)
    ball(name + " arm", (0, 0, 0.38), (0.22, 0.1, 0.34), M["wing"], p)
    tor(name + " bar1", (0, 0, 0.44), 0.205, 0.035, M["dark"], p, sc=(1, 0.5, 1))
    tor(name + " bar2", (0, 0, 0.3), 0.212, 0.035, M["dark"], p, sc=(1, 0.52, 1))
    L = [0.34, 0.24, 0.22, 0.2] if point else [0.25, 0.28, 0.26, 0.22]
    for i in range(4):
        a = -0.42 + 0.28 * i if point else -0.33 + 0.22 * i
        if point and i == 0:
            a = -0.15
        if point and i > 0:
            a = 0.12 + 0.27 * i
        d = Vector((math.sin(a), 0, math.cos(a)))
        base = Vector((-0.09 + 0.06 * i, -0.005 * i, 0.6 - (0.05 * i if point else 0)))
        ball(
            f"{name} feather{i + 1}",
            base + d * L[i] * 0.6,
            (0.075, 0.06, L[i] * 0.85),
            M["wing"] if i % 2 == 0 else M["wing2"],
            p,
            (curl, a, 0),
        )
    return p


def guttu(ex="smug", wave=True):
    e = X[ex]
    M = dict(
        body=feathermat(),
        wing=mat("Wing grey", (0.36, 0.46, 0.62), 0.6, sheen=0.35),
        wing2=mat("Wing light", (0.5, 0.6, 0.74), 0.6, sheen=0.35),
        dark=mat("Wing bar", (0.035, 0.045, 0.08), 0.6),
        white=mat("Eye white", (0.95, 0.95, 0.93), 0.15, coat=1),
        iris=mat("Iris orange", (1, 0.22, 0.01), 0.2, coat=1),
        black=mat("Pupil", (0.004, 0.004, 0.006), 0.1, coat=1),
        lid=mat("Eyelid", (0.13, 0.22, 0.42), 0.6, sheen=0.3),
        beak=mat("Beak", (0.95, 0.5, 0.12), 0.35, coat=0.3),
        cere=mat("Cere", (0.95, 0.93, 0.88), 0.5),
        mouth=mat("Mouth", (0.35, 0.02, 0.03), 0.5),
        tong=mat("Tongue", (0.95, 0.25, 0.28), 0.4),
        steel=mat("Steel", (0.78, 0.79, 0.8), 0.18, 1),
        steel2=mat("Steel dark", (0.4, 0.41, 0.43), 0.3, 1),
        skin=mat("Leg pink", (0.95, 0.3, 0.24), 0.45),
        gam=gamcha(),
        sole=mat("Chappal white", (0.95, 0.94, 0.9), 0.6),
        strap=mat("Chappal blue", (0.02, 0.18, 0.85), 0.4),
        glass=mat("Goggle lens", (0.02, 0.5, 0.75), 0.05, 0.3, coat=1),
        rub=mat("Goggle yellow", (1, 0.62, 0.02), 0.35, coat=0.5),
        lab=mat("Label yellow", (1, 0.75, 0.05), 0.5),
        ink=mat("Ink", (0.02, 0.02, 0.03), 0.6),
    )
    root = empty("GUTTU_root", (0, 0, 0))
    ps = [
        ball("a", (0, 0.02, 1.18), (0.8, 0.84, 0.82), M["body"]),
        ball("b", (0, -0.04, 1.78), (0.5, 0.5, 0.55), M["body"]),
        ball("c", (0, -0.1, 2.3), (0.53, 0.5, 0.52), M["body"]),
        ball("d", (0, 0.62, 1.05), (0.42, 0.5, 0.3), M["body"], rot=(R(-15), 0, 0)),
    ]
    bpy.ops.object.select_all(action="DESELECT")
    for o in ps:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ps[0]
    bpy.ops.object.join()
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.data.remesh_voxel_size = 0.035
    bpy.ops.object.voxel_remesh()
    s = o.modifiers.new("sm", "SMOOTH")
    s.iterations = 22
    s.factor = 0.6
    bpy.ops.object.modifier_apply(modifier="sm")
    o.modifiers.new("ss", "SUBSURF").render_levels = 1
    fin(o, "Body", M["body"], root)
    for i in range(5):
        a = (i - 2) * 0.2
        ball(
            f"Tail{i}",
            (math.sin(a) * 0.5, 1.02 + 0.28 * math.cos(a), 0.92),
            (0.15, 0.42, 0.05),
            M["wing"] if i % 2 else M["wing2"],
            root,
            (R(-12), 0, -a),
        )
        ball(
            f"TailTip{i}",
            (math.sin(a) * 0.72, 1.02 + 0.56 * math.cos(a), 0.86),
            (0.135, 0.16, 0.055),
            M["dark"],
            root,
            (R(-12), 0, -a),
        )
    hd = empty("Head_pivot", (0, -0.1, 2.3), root)
    for k, sx in enumerate((-1, 1)):
        c = Vector((sx * 0.225, -0.37, 0.12))
        r = 0.225
        ball(f"Eye{k}", c, r, M["white"], hd)
        lx, lz = e["look"]
        d = Vector((-sx * 0.1 + lx / r, -1, lz / r)).normalized()
        rq = d.to_track_quat("Z", "Y").to_euler()
        ball(f"Iris{k}", c + d * (r * 0.905), (e["pup"] * 1.65, e["pup"] * 1.65, 0.034), M["iris"], hd, rq)
        ball(f"Pupil{k}", c + d * (r * 1.0), (e["pup"], e["pup"], 0.026), M["black"], hd, rq)
        ball(f"Glint{k}", c + d * (r * 1.1) + Vector((-0.035, 0, 0.045)), 0.022, M["white"], hd)
        hemi(f"Lid{k}", c, r * 1.2, M["lid"], hd, (e["lid"][k], sx * e["tilt"], 0), 0.02)
        bz = 0.4 + e["brow"][k]
        b = ball(
            f"Brow{k}",
            c + Vector((sx * 0.02, -0.15, bz - 0.125)),
            (0.15, 0.045, 0.038),
            M["dark"],
            hd,
            (0, sx * e["tilt"] * 1.6, 0),
        )
    op = e["open"]

    def beak(n, rot, s):
        p = empty(n + "_pivot", (0, -0.47, -0.06), hd, (rot, 0, 0))
        ob = ball(n, (0, -0.12, 0), (0.15 * s, 0.27 * s, 0.085 * s), M["beak"], p)
        for v in ob.data.vertices:
            t = max(0, -v.co.y)
            v.co.x *= 1 - 0.55 * t * t
            v.co.z = v.co.z * (1 - 0.4 * t) - (0.55 * t * t if s == 1 else 0)
        return p

    beak("Beak_top", -op * 0.25, 1)
    beak("Beak_low", op, 0.86)
    if True:
        ball("Mouth", (0, -0.49, -0.13), (0.115, 0.12, 0.03 + op * 0.13), M["mouth"], hd)
        ball("Tongue", (0, -0.62, -0.12 - op * 0.16), (0.07, 0.12, 0.025), M["tong"], hd, (op * 0.8, 0, 0))
    for sx in (-1, 1):
        ball("Cere", (sx * 0.055, -0.55, 0.03), (0.07, 0.085, 0.055), M["cere"], hd)
    h = empty("Kadhai_pivot", (0, 0.09, 0.4), hd, (R(-19), R(5), 0))
    hemi("Kadhai", (0, 0, 0), (0.52, 0.52, 0.36), M["steel"], h, (0, 0, 0), 0.03)
    tor("Kadhai rim", (0, 0, 0), 0.53, 0.03, M["steel"], h)
    gg = empty("Goggles_pivot", (0, 0.09, 0.4), hd, (R(-19), R(5), 0))
    sd = tor("Goggle_strap_down", (0, 0.0, 0.12), 0.545, 0.03, M["ink"], hd, sc=(1, 1, 1.6))
    sd.hide_render = True
    sd.hide_viewport = True
    for sx in (-1, 1):
        tube(
            "Kadhai handle",
            [
                (sx * 0.5, -0.17, 0.0),
                (sx * 0.62, -0.17, 0.03),
                (sx * 0.76, -0.1, 0.05),
                (sx * 0.76, 0.1, 0.05),
                (sx * 0.62, 0.17, 0.03),
                (sx * 0.5, 0.17, 0.0),
            ],
            0.028,
            M["steel2"],
            h,
        )
        ball("Rivet", (sx * 0.5, -0.13, 0.06), 0.028, M["steel2"], h)
        ball("Rivet", (sx * 0.5, 0.13, 0.06), 0.028, M["steel2"], h)
        q = (R(62), 0, sx * 0.32)
        tor("Goggle", (sx * 0.165, -0.47, 0.2), 0.13, 0.036, M["rub"], gg, q)
        ball("Lens", (sx * 0.165, -0.465, 0.2), (0.125, 0.125, 0.04), M["glass"], gg, q)
    ball("Bridge", (0, -0.5, 0.2), (0.05, 0.03, 0.025), M["rub"], gg)
    tor("Goggle strap", (0, 0, 0.17), 0.485, 0.028, M["ink"], h, sc=(1, 1, 1.4))
    tor("Gamcha", (0, -0.05, 1.78), 0.47, 0.105, M["gam"], root, (R(7), 0, 0), (1.03, 1.0, 1.05))
    tor("Gamcha2", (0, -0.05, 1.68), 0.52, 0.085, M["gam"], root, (R(3), R(-5), 0))
    ball("Knot", (0.2, -0.57, 1.7), (0.12, 0.1, 0.11), M["gam"], root)
    for i, (rx, dx, l) in enumerate([(-0.16, 0.14, 0.24), (0.12, 0.33, 0.2)]):
        ball(f"Gamcha end{i}", (dx + 0.06, -0.72, 1.5 - 0.02 * i), (0.1, 0.035, l), M["gam"], root, (R(-12), -rx * 2, 0))
    for sx in (-1, 1):
        f = empty("Foot", (sx * 0.33, -0.05, 0), root, (0, 0, sx * 0.16))
        cyl("Leg", (0, 0, 0.34), 0.06, 0.5, M["skin"], f)
        sl = ball("Chappal", (0, -0.14, 0.045), (0.2, 0.36, 0.05), M["sole"], f)
        ball("Chappal base", (0, -0.14, 0.02), (0.205, 0.365, 0.035), M["strap"], f)
        for a in (-0.42, 0, 0.42):
            ball("Toe", (math.sin(a) * 0.2, -0.05 - math.cos(a) * 0.19, 0.12), (0.05, 0.17, 0.05), M["skin"], f, (0, 0, a))
        for t in (-1, 1):
            tube(
                "Strap",
                [(0, -0.38, 0.08), (t * 0.04, -0.3, 0.2), (t * 0.13, -0.15, 0.2), (t * 0.185, -0.04, 0.07)],
                0.022,
                M["strap"],
                f,
            )
    wing("Wing_R", (-0.72, -0.05, 1.55), (R(18), R(-152), 0), M, root, curl=0)
    wing("Wing_L", (0.7, -0.08, 1.55), (R(14), R(38) if ex != "fail" else R(140), 0), M, root, point=True)
    t = empty("DABBA_sponsor_slot", (-1.13, -0.17, 0.1), root, (0, 0, R(8)))
    for i in range(3):
        cyl(f"Dabba{i}", (0, 0, 0.16 + i * 0.235), 0.27, 0.215, M["steel"], t, bev=0.03)
        tor("Ring", (0, 0, 0.265 + i * 0.235), 0.272, 0.014, M["steel2"], t)
    cyl("Lid", (0, 0, 0.775), 0.265, 0.06, M["steel"], t, bev=0.025)
    ball("Knob", (0, 0, 0.83), 0.05, M["steel2"], t)
    for sx in (-1, 1):
        box("Clip", (sx * 0.295, 0, 0.45), (0.03, 0.08, 0.76), M["steel2"], t, bev=0.01)
    tube(
        "Handle",
        [(-0.295, 0, 0.8), (-0.3, 0, 0.95), (-0.2, 0, 1.06), (0, 0, 1.07), (0.2, 0, 1.06), (0.3, 0, 0.95), (0.295, 0, 0.8)],
        0.03,
        M["steel2"],
        t,
    )
    import bmesh

    bm = bmesh.new()
    n = 24
    vs = [
        [bm.verts.new((math.sin(a) * 0.279, -math.cos(a) * 0.279, z)) for z in (0.3, 0.485)]
        for a in [-0.8 + 1.6 * i / n for i in range(n + 1)]
    ]
    for i in range(n):
        bm.faces.new((vs[i][0], vs[i + 1][0], vs[i + 1][1], vs[i][1]))
    me = bpy.data.meshes.new("Label")
    bm.to_mesh(me)
    o = bpy.data.objects.new("Label", me)
    bpy.context.collection.objects.link(o)
    fin(o, "Label", M["lab"], t)
    bpy.ops.object.text_add()
    o = bpy.context.object
    o.data.body = "TEST 01"
    o.data.size = 0.125
    o.data.align_x = "CENTER"
    o.data.align_y = "CENTER"
    o.data.offset = 0.0025
    o.data.resolution_u = 4
    bpy.ops.object.convert(target="MESH")
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    for v in bm.verts:
        a = v.co.x / 0.285
        z = v.co.y + 0.392
        v.co = (math.sin(a) * 0.285, -math.cos(a) * 0.285, z)
    bm.to_mesh(o.data)
    bm.free()
    fin(o, "Label text", M["ink"], t, False)
    return root


def terrace():
    random.seed(4)
    fl = mat("Terrace floor", (0.72, 0.38, 0.25), 0.8)
    gr = mat("Grout", (0.85, 0.72, 0.58), 0.9)
    wall = mat("Parapet", (0.98, 0.82, 0.55), 0.85)
    cap = mat("Cap", (0.95, 0.93, 0.88), 0.8)
    box("Slab", (0, 0.5, -0.08), (16, 19, 0.1), gr, bev=0)
    for i in range(-6, 7):
        for j in range(-10, 8):
            box("Tile", (i * 0.8, j * 0.8, -0.03), (0.77, 0.77, 0.06), fl, bev=0.012)
    box("Wall", (0, 6.2, 0.55), (16, 0.3, 1.1), wall)
    box("Cap", (0, 6.2, 1.13), (16, 0.46, 0.12), cap)
    cols = [(0.98, 0.45, 0.42), (0.25, 0.72, 0.72), (1, 0.72, 0.2), (0.62, 0.5, 0.9), (0.4, 0.75, 0.45), (0.98, 0.6, 0.7)]
    win = mat("Window", (0.08, 0.2, 0.35), 0.15)
    x = -10
    i = 0
    while x < 11:
        w = random.uniform(1.9, 2.6)
        h = random.uniform(1.6, 3.9)
        y = 12 + random.random() * 2
        m = mat("Bldg%d" % i, cols[i % 6], 0.85)
        box("B", (x + w / 2, y, h / 2), (w, 2, h), m, bev=0.04)
        box("Bc", (x + w / 2, y, h + 0.05), (w + 0.15, 2.15, 0.14), cap)
        for a in (0.28, 0.72):
            z = h - 0.6
            while z > 0.7:
                box("win", (x + w * a, y - 1.0, z), (0.46, 0.06, 0.55), win, bev=0.02)
                box("sill", (x + w * a, y - 1.08, z - 0.33), (0.6, 0.16, 0.06), cap, bev=0.01)
                z -= 1.05
        if i % 2 == 0:
            cyl("Tank", (x + w * 0.6, y, h + 0.55), 0.42, 0.8, mat("T", (0.03, 0.03, 0.04), 0.5), bev=0.08)
        x += w + 0.12
        i += 1
    pole = mat("Pole", (0.3, 0.32, 0.35), 0.4, 0.8)
    for x in (-2.6, 3.0):
        cyl("Pole", (x, 4.6, 1.6), 0.05, 3.2, pole)
    tube("Line", [(-2.6, 4.6, 3.1), (-0.6, 4.6, 2.93), (1, 4.6, 2.93), (3, 4.6, 3.1)], 0.012, cap)
    for k, (x, c, w, h) in enumerate(
        [(-2, (0.95, 0.2, 0.35), 0.7, 0.9), (1.75, (0.1, 0.5, 0.9), 0.75, 0.95), (2.55, (1, 0.7, 0.05), 0.5, 0.6)]
    ):
        m = mat("Cloth%d" % k, c, 0.9)
        bpy.ops.mesh.primitive_grid_add(
            x_subdivisions=30, y_subdivisions=10, size=1, location=(x, 4.6, 2.96 - h / 2), rotation=(R(90), 0, 0)
        )
        o = bpy.context.object
        o.scale = (w, h, 1)
        for v in o.data.vertices:
            v.co.z = 0.05 * math.sin(v.co.x * 18) * (0.6 - v.co.y)
        fin(o, "Cloth", m)
    cm = mat("Cloud", (1, 1, 1), 1, emit=0.35)
    for cx, cz in [(-5.5, 10.5), (5, 13), (0, 15.5)]:
        for k in range(8):
            ball(
                "Cloud",
                (cx + (k - 3.5) * 0.75, 30, cz + random.uniform(-0.2, 0.5)),
                (random.uniform(0.8, 1.3), 0.8, random.uniform(0.5, 0.95)),
                cm,
                seg=24,
            )


def studio(c1=(0.03, 0.3, 0.55), c2=(0.35, 0.85, 0.95)):
    m = mat("Grid", c1, 0.45)
    nt = m.node_tree
    N = nt.nodes
    L = nt.links
    t = N.new("ShaderNodeTexCoord")
    b = N.new("ShaderNodeTexBrick")
    b.offset = 0
    b.inputs["Color1"].default_value = b.inputs["Color2"].default_value = (*c1, 1)
    b.inputs["Mortar"].default_value = (*c2, 1)
    b.inputs["Scale"].default_value = 1
    b.inputs["Mortar Size"].default_value = 0.018
    b.inputs["Brick Width"].default_value = 1
    b.inputs["Row Height"].default_value = 1
    L.new(t.outputs["Object"], b.inputs["Vector"])
    L.new(b.outputs[0], N["Principled BSDF"].inputs["Base Color"])
    for n, l, r in [("Studio floor", (0, 0, 0), (0, 0, 0)), ("Studio wall", (0, 7, 0), (R(90), 0, 0))]:
        bpy.ops.mesh.primitive_plane_add(size=60, location=l, rotation=r)
        fin(bpy.context.object, n, m)


def city(z=0, y=12, wide=11, seed=4):
    random.seed(seed)
    cols = [(0.98, 0.45, 0.42), (0.25, 0.72, 0.72), (1, 0.72, 0.2), (0.62, 0.5, 0.9), (0.4, 0.75, 0.45), (0.98, 0.6, 0.7)]
    win = mat("Window", (0.08, 0.2, 0.35), 0.15)
    cap = mat("Cap", (0.95, 0.93, 0.88), 0.8)
    bl = mat("Tank", (0.03, 0.03, 0.04), 0.5)
    ms = [mat("Bldg%d" % i, c, 0.85) for i, c in enumerate(cols)]
    for row in range(3):
        x = -wide - row * 3
        i = row * 2
        while x < wide + row * 3:
            w = random.uniform(1.9, 2.6)
            h = random.uniform(2.2, 4.2) + row * 0.7
            yy = y + row * 4 + random.random()
            box("B", (x + w / 2, yy, z + h / 2), (w, 2, h), ms[i % 6], bev=0.04)
            box("Bc", (x + w / 2, yy, z + h + 0.05), (w + 0.15, 2.15, 0.14), cap)
            for a in (0.28, 0.72):
                q = h - 0.6
                while q > 0.7:
                    box("win", (x + w * a, yy - 1.0, z + q), (0.46, 0.06, 0.55), win, bev=0)
                    q -= 1.05
            if i % 2 == 0:
                cyl("Tank", (x + w * 0.6, yy, z + h + 0.55), 0.42, 0.8, bl, bev=0.08)
            x += w + 0.12
            i += 1
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 60, z))
    fin(bpy.context.object, "Ground", mat("Ground", (0.45, 0.62, 0.38), 0.9))


def clouds(L, y=30, k=1):
    cm = mat("Cloud", (1, 1, 1), 1, emit=0.35)
    for cx, cz in L:
        for q in range(8):
            ball(
                "Cloud",
                (cx + (q - 3.5) * 0.75 * k, y, cz + random.uniform(-0.2, 0.5) * k),
                (random.uniform(0.8, 1.3) * k, 0.8, random.uniform(0.5, 0.95) * k),
                cm,
                seg=24,
            )


def pmesh(seg=14):
    ms = [
        mat("P body", (0.4, 0.48, 0.6), 0.6, sheen=0.3),
        mat("P neck", (0.03, 0.42, 0.36), 0.4),
        mat("P head", (0.12, 0.2, 0.38), 0.5),
        mat("P wing", (0.5, 0.58, 0.7), 0.6),
        mat("P tip", (0.04, 0.05, 0.09), 0.6),
        mat("P eye", (0.97, 0.97, 0.95), 0.15),
        mat("P pupil", (0.01, 0.01, 0.01), 0.1),
        mat("P beak", (1, 0.55, 0.12), 0.4),
    ]

    def build(a):
        bm = bmesh.new()

        def e(l, s, mi, rot=Euler((0, 0, 0)).to_matrix().to_4x4(), pre=Matrix()):
            r = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=1)
            bmesh.ops.transform(bm, matrix=pre @ Matrix.Translation(l) @ rot @ Matrix.Diagonal((*s, 1)), verts=r["verts"])
            for f in {f for v in r["verts"] for f in v.link_faces}:
                f.material_index = mi
                f.smooth = True

        e((0, 0, 0), (0.15, 0.24, 0.15), 0)
        e((0, -0.17, 0.12), (0.1, 0.11, 0.14), 1)
        e((0, -0.22, 0.25), (0.11, 0.11, 0.105), 2)
        e((0, 0.31, 0.01), (0.08, 0.16, 0.025), 0)
        e((0, 0.42, 0.01), (0.085, 0.06, 0.027), 4)
        e((0, -0.35, 0.23), (0.035, 0.07, 0.026), 7)
        for s in (-1, 1):
            e((s * 0.062, -0.3, 0.285), (0.052, 0.045, 0.056), 5)
            e((s * 0.062, -0.338, 0.285), (0.02, 0.014, 0.022), 6)
            P = Matrix.Translation((s * 0.1, -0.02, 0.06)) @ Matrix.Rotation(-s * a, 4, "Y")
            e((s * 0.2, 0, 0), (0.23, 0.12, 0.025), 3, pre=P)
            e((s * 0.4, 0.04, 0), (0.12, 0.1, 0.022), 4, pre=P)
            e((s * 0.05, 0.02, -0.15), (0.02, 0.02, 0.05), 7)
        return bm

    b = build(R(48))
    me = bpy.data.meshes.new("Pigeon")
    b.to_mesh(me)
    dn = build(R(-38))
    co = [v.co.copy() for v in dn.verts]
    b.free()
    dn.free()
    for m in ms:
        me.materials.append(m)
    return (me, co)


def auto(driver=True):
    Y = mat("Auto yellow", (1, 0.62, 0.02), 0.3, coat=0.6)
    G = mat("Auto green", (0.02, 0.36, 0.16), 0.3, coat=0.6)
    K = mat("Auto black", (0.02, 0.02, 0.025), 0.6)
    S = mat("Chrome", (0.8, 0.8, 0.82), 0.15, 1)
    RB = mat("Rubber", (0.025, 0.025, 0.03), 0.8)
    GL = mat("Auto glass", (0.7, 0.9, 1), 0.05)
    GL.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.22
    H = mat("Headlight", (1, 0.95, 0.75), 0.1, emit=0.6)
    RD = mat("Seat red", (0.7, 0.05, 0.06), 0.5)
    O = mat("Indicator", (1, 0.3, 0.02), 0.2)
    W = mat("Plate", (0.95, 0.95, 0.9), 0.5)
    r = empty("AUTO_root", (0, 0, 0))
    box("Floor", (0, 0.1, 0.36), (1.15, 2.1, 0.1), K, r)
    box("Rear tub", (0, 0.78, 0.62), (1.28, 0.95, 0.62), G, r, bev=0.13)
    box("Rear stripe", (0, 0.78, 0.78), (1.3, 0.97, 0.09), Y, r, bev=0.04)
    box("Side sill L", (-0.58, -0.1, 0.45), (0.1, 1.1, 0.2), G, r)
    box("Side sill R", (0.58, -0.1, 0.45), (0.1, 1.1, 0.2), G, r)
    n = box("Nose", (0, -0.92, 0.68), (0.92, 0.34, 0.72), G, r, (R(-10), 0, 0), 0.14)
    box("Nose stripe", (0, -0.95, 0.86), (0.95, 0.36, 0.08), Y, r, (R(-10), 0, 0), 0.03)
    for s in (-1, 1):
        box("Nose wing", (s * 0.47, -0.72, 0.62), (0.2, 0.3, 0.56), G, r, (R(-10), 0, 0), 0.09)
    box("Roof", (0, 0.15, 1.76), (1.34, 2.2, 0.2), Y, r, bev=0.09)
    box("Roof trim", (0, 0.15, 1.66), (1.36, 2.22, 0.06), K, r, bev=0.02)
    box("Back canvas", (0, 1.18, 1.3), (1.24, 0.1, 0.85), K, r, bev=0.04)
    for s in (-1, 1):
        tube("Front pillar", [(s * 0.5, -0.85, 1.0), (s * 0.54, -0.85, 1.3), (s * 0.58, -0.8, 1.7)], 0.035, K, r)
        tube("Mid pillar", [(s * 0.61, 0.32, 0.6), (s * 0.62, 0.32, 1.2), (s * 0.62, 0.32, 1.7)], 0.035, K, r)
        box("Rear quarter", (s * 0.61, 0.98, 1.3), (0.06, 0.42, 0.85), K, r)
        ball("Indicator", (s * 0.4, -1.08, 0.92), (0.055, 0.04, 0.055), O, r)
        tube("Mirror arm", [(s * 0.46, -0.95, 0.98), (s * 0.58, -1.02, 1.0), (s * 0.62, -1.02, 1.03)], 0.014, S, r)
        ball("Mirror", (s * 0.66, -1.02, 1.05), (0.09, 0.03, 0.07), S, r)
        ball("Tail light", (s * 0.5, 1.26, 0.7), (0.06, 0.03, 0.09), RD, r)
        w = empty("WHEEL_rear_pivot", (s * 0.52, 0.75, 0.24), r)
        tor("Tyre", (0, 0, 0), 0.18, 0.07, RB, w, (0, R(90), 0))
        cyl("Hub", (0, 0, 0), 0.12, 0.1, S, w, (0, R(90), 0))
    box("Windscreen", (0, -0.86, 1.33), (1.0, 0.02, 0.62), GL, r, (R(-3), 0, 0), 0.005)
    box("Screen top", (0, -0.84, 1.62), (1.1, 0.05, 0.08), K, r)
    cyl("Headlamp", (0, -1.14, 0.76), 0.15, 0.1, S, r, (R(90), 0, 0))
    ball("Lamp", (0, -1.18, 0.76), (0.125, 0.05, 0.125), H, r)
    w = empty("WHEEL_front_pivot", (0, -0.98, 0.24), r)
    tor("Tyre", (0, 0, 0), 0.18, 0.07, RB, w, (0, R(90), 0))
    cyl("Hub", (0, 0, 0), 0.12, 0.1, S, w, (0, R(90), 0))
    ball("Mudguard", (0, -0.96, 0.38), (0.13, 0.2, 0.12), Y, r)
    box("Front seat", (0, -0.02, 0.72), (0.6, 0.35, 0.12), RD, r)
    box("Back seat", (0, 0.75, 0.82), (1.05, 0.5, 0.14), RD, r)
    box("Back rest", (0, 1.03, 1.08), (1.05, 0.12, 0.5), RD, r)
    tube("Handlebar", [(-0.34, -0.52, 1.02), (-0.1, -0.62, 1.05), (0.1, -0.62, 1.05), (0.34, -0.52, 1.02)], 0.025, K, r)
    box("Meter", (-0.4, -0.68, 1.12), (0.16, 0.12, 0.2), W, r)
    box("Plate", (0, -1.17, 0.55), (0.5, 0.03, 0.12), W, r, bev=0.008)
    txt("Plate text", "GTR 10343", (0, -1.188, 0.55), 0.11, K, r, ex=0.002, bev=0)
    box("Back plate", (0, 1.265, 0.52), (0.5, 0.03, 0.12), W, r, bev=0.008)
    if driver:
        drv(r)
    return r


def drv(par):
    sk = mat("Skin", (0.5, 0.25, 0.13), 0.5)
    kh = mat("Khaki", (0.72, 0.55, 0.3), 0.8)
    bk = mat("Hair", (0.015, 0.012, 0.012), 0.6)
    wh = mat("D eye", (0.96, 0.96, 0.94), 0.15)
    mo = mat("D mouth", (0.3, 0.01, 0.02), 0.5)
    tn = mat("D tongue", (0.9, 0.25, 0.25), 0.4)
    tt = mat("Teeth", (0.97, 0.96, 0.9), 0.3)
    p = empty("DRIVER_root", (0.12, -0.12, 0.78), par, (0, R(24), R(18)))
    ball("Torso", (0, 0, 0.22), (0.23, 0.19, 0.3), kh, p)
    h = empty("DRIVER_head_pivot", (0.02, -0.02, 0.56), p, (0, R(-14), 0))
    ball("Head", (0, 0, 0.12), (0.2, 0.19, 0.22), sk, h)
    ball("Hair", (0, 0.04, 0.2), (0.205, 0.19, 0.17), bk, h)
    ball("Nose", (0, -0.2, 0.1), (0.045, 0.055, 0.045), sk, h)
    for s in (-1, 1):
        ball("Ear", (s * 0.2, 0, 0.1), (0.035, 0.05, 0.06), sk, h)
        ball("Eye", (s * 0.08, -0.155, 0.19), (0.072, 0.05, 0.08), wh, h)
        ball("Pupil", (s * 0.08, -0.202, 0.19), (0.018, 0.01, 0.02), bk, h)
        ball("Brow", (s * 0.09, -0.165, 0.3), (0.06, 0.025, 0.018), bk, h, (0, s * 0.35, 0))
        ball("Tache", (s * 0.055, -0.2, 0.045), (0.075, 0.035, 0.025), bk, h, (0, s * 0.3, 0))
        a = empty(f"DRIVER_arm_{('L' if s < 0 else 'R')}_pivot", (s * 0.2, 0, 0.36), p, (0, R(s * 52), 0))
        ball("Sleeve", (0, 0, 0.08), (0.085, 0.085, 0.14), kh, a)
        ball("Arm", (0, 0, 0.26), (0.05, 0.05, 0.17), sk, a)
        ball("Hand", (0, 0, 0.44), (0.07, 0.045, 0.08), sk, a)
        for q in (-1, 0, 1):
            ball("Finger", (q * 0.045, 0, 0.53), (0.02, 0.02, 0.055), sk, a, (0, q * 0.35, 0))
    ball("Mouth", (0, -0.165, -0.045), (0.085, 0.045, 0.075), mo, h)
    ball("Tongue", (0, -0.19, -0.085), (0.05, 0.03, 0.025), tn, h)
    ball("Teeth", (0, -0.195, 0.0), (0.06, 0.02, 0.018), tt, h)
    return p


def logo(par=None, l=(0, 0, 0), s=1):
    r = empty("KABOOTER_logo", l, par)
    r.scale = (s,) * 3
    Y = mat("Pin yellow", (1, 0.6, 0.01), 0.3, coat=0.6)
    W = mat("Pin white", (0.97, 0.97, 0.95), 0.4)
    G = mat("Pin wing", (0.45, 0.55, 0.72), 0.6)
    G2 = mat("Pin wing tip", (0.1, 0.18, 0.36), 0.6)
    S = mat("Pin steel", (0.78, 0.79, 0.8), 0.18, 1)
    K = mat("Pin ink", (0.02, 0.03, 0.08), 0.5)
    ball("Pin head", (0, 0, 1.0), (0.5, 0.3, 0.5), Y, r)
    c = cyl("Pin tip", (0, 0, 0.42), 0.05, 0.8, Y, r, bev=0, r2=0.4)
    c.scale = (1.03, 0.6, 1)
    cyl("Pin face", (0, -0.26, 1.0), 0.3, 0.08, W, r, (R(90), 0, 0))
    for s in (-1, 1):
        ball("Pin eye", (s * 0.1, -0.32, 1.06), (0.05, 0.03, 0.07), K, r)
        for i in range(3):
            ball(
                "Pin wing",
                (s * (0.62 + 0.04 * i), 0.05, 1.12 - 0.17 * i),
                (0.34 - 0.06 * i, 0.08, 0.1),
                G if i < 2 else G2,
                r,
                (0, R(-s * (32 - 20 * i)), 0),
            )
    b = ball("Pin beak", (0, -0.36, 0.95), (0.07, 0.09, 0.045), mat("Pin beak", (1, 0.45, 0.08), 0.4), r)
    k = empty("Pin kadhai", (0, 0, 1.36), r, (R(-10), R(8), 0))
    hemi("Pin bowl", (0, 0, 0), (0.4, 0.36, 0.26), S, k, (0, 0, 0), 0.02)
    tor("Pin rim", (0, 0, 0), 0.4, 0.025, S, k, sc=(1, 0.9, 1))
    for s in (-1, 1):
        tor("Pin handle", (s * 0.46, 0, 0.0), 0.09, 0.022, S, k)
    return r


def splat(n, l, s, rot, par=None):
    m = bpy.data.materials.get("Splat") or mat("Splat", (0.96, 0.97, 0.92), 0.25, coat=0.5)
    r = empty(n, l, par, rot)
    r.scale = (s,) * 3
    random.seed(9)
    ball("S", (0, 0, 0), (0.3, 0.26, 0.07), m, r)
    for i in range(9):
        a = i * 0.7
        d = random.uniform(0.24, 0.36)
        ball("S", (math.cos(a) * d, math.sin(a) * d, 0), (random.uniform(0.06, 0.12), random.uniform(0.06, 0.1), 0.05), m, r)
    ball("S", (0.05, -0.02, 0.05), (0.11, 0.09, 0.05), m, r)
    ball("Sd", (0.06, -0.03, 0.09), (0.045, 0.04, 0.03), mat("Splat dark", (0.12, 0.16, 0.1), 0.4), r)
    return r


def display(n, b, l, par=None, size=0.34, w=1.3):
    box(n + " case", l, (w, 0.16, size * 1.5), mat("Case", (0.04, 0.05, 0.08), 0.3), par, bev=0.05)
    return txt(n, b, (l[0], l[1] - 0.1, l[2]), size, mat("LED", (0.2, 1, 0.35), 0.4, emit=1.2), par, ex=0.005, bev=0)


def phone(img, par=None):
    r = empty("PHONE_root", (0, 0, 0), par)
    box("Phone body", (0, 0, 0), (0.78, 0.08, 1.62), mat("Phone", (0.03, 0.03, 0.05), 0.25, 0.3), r, bev=0.035)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.044, 0), rotation=(R(90), 0, 0))
    o = bpy.context.object
    o.scale = (0.71, 1.53, 1)
    m = mat("Screen", (1, 1, 1), 0.3)
    N = m.node_tree.nodes
    t = N.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(img)
    t.image.pack()
    b = N["Principled BSDF"]
    m.node_tree.links.new(t.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.95
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    fin(o, "PHONE_screen", m, r)
    return r


def scale(par=None):
    """Weighing scale. The number is live text: lib.set_text(model, 'LED', '0 g')."""
    r = empty("SCALE_root", (0, 0, 0))
    cyl("Scale base", (0, 0, 0.18), 1.05, 0.36, mat("Scale white", (0.95, 0.95, 0.93), 0.35, coat=0.5), r, bev=0.06)
    cyl("Scale plate", (0, 0, 0.4), 0.9, 0.07, mat("Scale steel", (0.7, 0.72, 0.75), 0.2, 1), r, bev=0.02)
    display("LED", "350 g", (0, -1.05, 0.2), r, size=0.3, w=1.15)
    return r


def weight():
    """Hanging weight on a string. Change its number with lib.set_text(model, 'Weight text', '35 g')."""
    r = empty("WEIGHT_root", (0, 0, 0))
    dark = mat("Weight dark", (0.09, 0.1, 0.16), 0.35, 0.2)
    tube(
        "Weight string",
        [(0, -0.05, -0.38), (0, -0.05, -0.75), (0, -0.05, -1.08)],
        0.014,
        mat("String", (0.96, 0.93, 0.85), 0.8),
        r,
    )
    cyl("Weight body", (0, -0.05, -1.32), 0.28, 0.4, dark, r, bev=0.05)
    cyl("Weight neck", (0, -0.05, -1.12), 0.09, 0.12, dark, r)
    txt("Weight text", "35 g", (0, -0.345, -1.34), 0.24, mat("Weight ink", (1, 0.98, 0.9), 0.6, emit=0.3), r, ex=0.012, bev=0)
    return r


def seesaw():
    r = empty("SEESAW_root", (0, 0, 0))
    cyl("Seesaw base", (0, 0, 0.32), 0.5, 0.64, mat("Seesaw base", (1, 0.68, 0.05), 0.35, coat=0.4), r, bev=0.06)
    p = empty("SEESAW_pivot", (0, 0, 0.7), r)
    box("Plank", (0, 0, 0), (4.3, 1.15, 0.12), mat("Plank", (0.95, 0.92, 0.85), 0.5), p, bev=0.04)
    return r


def counter():
    """Five spinning number wheels. Animate with lib.count()."""
    ink, wheel = mat("Wheel ink", (0.05, 0.05, 0.12), 0.5), mat("Wheel", (0.98, 0.96, 0.9), 0.4)
    case = mat("Counter case", (1, 0.62, 0.03), 0.35, coat=0.5)
    r = empty("COUNTER_root", (0, 0, 0))
    for z in (-0.72, 0.72):
        box("Case bar", (0, -0.2, z * 1.08), (4.15, 2.0, 0.26), case, r, bev=0.06)
    for x in (-2.02, 2.02):
        box("Case side", (x, -0.2, 0), (0.16, 2.0, 1.75), case, r, bev=0.05)
    for i in range(5):
        p = empty(f"WHEEL{i + 1}_pivot", (-1.56 + 0.78 * i, 0, 0), r)
        cyl("Wheel", (0, 0, 0), 0.92, 0.72, wheel, p, (0, R(90), 0), bev=0.02)
        for d in range(10):
            a = d * math.tau / 10
            txt(
                f"Digit {d}",
                str(d),
                (0, -0.925 * math.cos(a), 0.925 * math.sin(a)),
                0.62,
                ink,
                p,
                (R(90) - a, 0, 0),
                ex=0.008,
                bev=0,
            )
    txt("Comma", ",", (-0.39, -0.98, -0.22), 0.6, ink, r, ex=0.01, bev=0)
    return r


def tower():
    """Mobile tower. Platform top is at z = 0.11; the mast runs far down."""
    r = empty("TOWER_root", (0, 0, 0))
    red, white = mat("Tower red", (0.85, 0.08, 0.06), 0.4), mat("Tower white", (0.95, 0.95, 0.93), 0.4)
    grey = mat("Antenna", (0.88, 0.9, 0.92), 0.4)
    for j in range(9):
        z, m, a, b = -1.2 * j, red if j % 2 else white, 0.62 + 0.05 * j, 0.67 + 0.05 * j
        mid = (a + b) / 2
        for sx in (-1, 1):
            for sy in (-1, 1):
                tube("Leg", [(sx * a, sy * a, z), (sx * mid, sy * mid, z - 0.6), (sx * b, sy * b, z - 1.2)], 0.05, m, r)
        for s in (-1, 1):
            tube("X", [(-a, s * a, z), (0, s * mid, z - 0.6), (b, s * b, z - 1.2)], 0.025, m, r)
            tube("X", [(a, s * a, z), (0, s * mid, z - 0.6), (-b, s * b, z - 1.2)], 0.025, m, r)
            tube("X", [(s * a, -a, z), (s * mid, 0, z - 0.6), (s * b, b, z - 1.2)], 0.025, m, r)
            tube("H", [(-a, s * a, z), (0, s * a, z), (a, s * a, z)], 0.04, m, r)
            tube("H", [(s * a, -a, z), (s * a, 0, z), (s * a, a, z)], 0.04, m, r)
    box("Platform", (0, 0, 0.05), (3.3, 2.0, 0.12), mat("Platform", (0.55, 0.58, 0.62), 0.4, 0.6), r)
    for x, q in [(-1.0, -20), (0.0, 0), (1.0, 20)]:
        box("Antenna", (x * 0.75, -0.98, -0.75), (0.3, 0.13, 1.15), grey, r, rot=(0, 0, R(q)), bev=0.04)
    tube("Mast", [(1.25, 0.7, 0.1), (1.25, 0.7, 2), (1.25, 0.7, 3.6)], 0.04, red, r)
    ball("Beacon", (1.25, 0.7, 3.65), 0.09, mat("Beacon", (1, 0.05, 0.02), 0.2, emit=3), r)
    return r


def cloud():
    random.seed(4)
    r = empty("CLOUD_root", (0, 0, 0))
    m = mat("Cloud", (1, 1, 1), 1, emit=0.35)
    for q in range(8):
        ball(
            "Cloud",
            ((q - 3.5) * 0.75, 0, random.uniform(-0.2, 0.5)),
            (random.uniform(0.8, 1.3), 0.8, random.uniform(0.5, 0.95)),
            m,
            r,
            seg=24,
        )
    return r


def pigeon():
    """One bird at three detail levels; lib.pigeon() picks one. Shape key 'Wings down' is the flap."""
    r = empty("PIGEON_LIB_root", (0, 0, 0))
    for i, (n, seg) in enumerate([("Pigeon_high", 40), ("Pigeon_mid", 20), ("Pigeon_low", 8)]):
        me, down = pmesh(seg)
        o = bpy.data.objects.new(n, me)
        bpy.context.collection.objects.link(o)
        o.parent, o.location = r, ((i - 1) * 1.15, 0, 0)
        o.shape_key_add(name="Wings up")
        k = o.shape_key_add(name="Wings down")
        for j, c in enumerate(down):
            k.data[j].co = c
    return r


def driver():
    drv(None)
    r = bpy.data.objects["DRIVER_root"]
    r.location, r.rotation_euler = (0, 0, 0), (0, 0, 0)
    return r


def under(root, before):
    """Parent every new parentless object to `root` (used for sets)."""
    r = empty(root, (0, 0, 0))
    for o in list(bpy.data.objects):
        if o not in before and o.parent is None and o is not r:
            o.parent = r
    return r


def set_terrace():
    old = set(bpy.data.objects)
    terrace()
    return under("TERRACE_root", old)


def set_studio():
    old = set(bpy.data.objects)
    studio()
    return under("STUDIO_root", old)


def set_skyline():
    old = set(bpy.data.objects)
    city(0, 9)
    return under("SKYLINE_root", old)

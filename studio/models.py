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


def driver_full():
    """The auto driver with a whole body: drv() on top of hips, khaki trousers and sandals. About 1.7 tall."""
    r = empty("DRIVERFULL_root", (0, 0, 0))
    drv(r)
    top = bpy.data.objects["DRIVER_root"]
    top.location, top.rotation_euler = (0, 0, 0.78), (0, 0, 0)
    # its own mouth pivot, in the same place. "Driver", not "DRIVER": player.js skips DRIVER, so this name lip-syncs to "who": "driver"
    hinge = (0, -0.12, 0.02)
    jaw = empty("Driver_mouth_pivot", hinge, bpy.data.objects["DRIVER_head_pivot"])
    for n in ("Mouth", "Tongue"):
        o = bpy.data.objects[n]
        o.parent = jaw
        o.location = [a - b for a, b in zip(o.location, hinge)]
    tr = mat("Khaki trousers", (0.5, 0.35, 0.17), 0.85)
    sk = mat("Skin", (0.5, 0.25, 0.13), 0.5)
    so = mat("Sandal", (0.13, 0.05, 0.025), 0.5)
    ball("Hips", (0, 0, 0.76), (0.205, 0.17, 0.14), tr, r)
    for s in (-1, 1):
        g = empty(f"DRIVER_leg_{('L' if s < 0 else 'R')}_pivot", (s * 0.105, 0, 0.74), r)
        ball("Thigh", (0, 0, -0.02), (0.105, 0.115, 0.12), tr, g)
        cyl("Trouser leg", (0, 0, -0.31), 0.085, 0.58, tr, g, bev=0.02, r2=0.104)
        cyl("Ankle", (0, 0.01, -0.62), 0.042, 0.12, sk, g, bev=0)
        ball("Foot", (0, -0.045, -0.665), (0.068, 0.13, 0.05), sk, g)
        c = cyl("Sandal sole", (0, -0.045, -0.72), 0.085, 0.04, so, g, bev=0.012)
        c.scale = (1, 1.72, 1)
        tor("Sandal strap", (0, -0.085, -0.68), 0.066, 0.016, so, g, (R(90), 0, 0), (1, 0.78, 1.5))
    return r


def turned(name, rings, m, par, seg=40):
    """A smooth body from rings [(z, half width, half depth, y shift)], closed at both ends."""
    me = bpy.data.meshes.new(name)
    v = [(math.cos(a * math.tau / seg) * rx, math.sin(a * math.tau / seg) * ry + y, z) for z, rx, ry, y in rings for a in range(seg)]
    f = [(i * seg + a, i * seg + (a + 1) % seg, (i + 1) * seg + (a + 1) % seg, (i + 1) * seg + a) for i in range(len(rings) - 1) for a in range(seg)]
    f += [tuple(reversed(range(seg))), tuple(range((len(rings) - 1) * seg, len(rings) * seg))]
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    s = o.modifiers.new("s", "SUBSURF")
    s.levels = s.render_levels = 1
    return fin(o, name, m, par)


def taper(name, pts, radii, m, par):
    """A soft tube that gets thicker and thinner: moustache, brows, locks of hair, fingers."""
    o = tube(name, pts, 1, m, par)
    o.data.resolution_u = 6
    for p, r in zip(o.data.splines[0].points, radii):
        p.radius = r
    return o


def driver_v2():
    """The auto driver in full detail. About 1.7 tall, faces -y, feet at z = 0.

    Same part names as driver_full (DRIVER_head_pivot, DRIVER_arm_L_pivot, DRIVER_leg_L_pivot, Driver_mouth_pivot), so he can
    replace it in a scene. New: eyelids that blink, brows, elbows and knees. Faces: driver_expression() in lib.py.
    """
    sk, sk2 = mat("Skin", (0.5, 0.25, 0.13), 0.5), mat("Skin shade", (0.4, 0.185, 0.095), 0.55)
    kh, kh2 = mat("Khaki", (0.72, 0.55, 0.3), 0.8), mat("Khaki seam", (0.56, 0.4, 0.2), 0.8)
    tr = mat("Khaki trousers", (0.4, 0.27, 0.13), 0.85)
    bk, wh = mat("Hair", (0.015, 0.012, 0.012), 0.65), mat("D eye", (0.96, 0.96, 0.94), 0.15)
    mo, tn, tt = mat("D mouth", (0.3, 0.01, 0.02), 0.5), mat("D tongue", (0.9, 0.25, 0.25), 0.4), mat("Teeth", (0.97, 0.96, 0.9), 0.3)
    so, vest = mat("Sandal", (0.13, 0.05, 0.025), 0.5), mat("Vest", (0.93, 0.92, 0.88), 0.8)
    teal, stripe = mat("Towel teal", (0.03, 0.42, 0.42), 0.9), mat("Towel stripe", (0.95, 0.93, 0.85), 0.9)
    gold, pen = mat("Watch gold", (0.9, 0.6, 0.18), 0.25, 1), mat("Pen blue", (0.03, 0.12, 0.6), 0.3)

    root = empty("DRIVERV2_root", (0, 0, 0))

    # ---- trousers, legs, chappals
    turned("Hips", [(0.6, 0.12, 0.1, 0), (0.62, 0.19, 0.155, 0), (0.7, 0.225, 0.185, 0), (0.8, 0.225, 0.185, 0), (0.84, 0.2, 0.17, 0)], tr, root)
    for s in (-1, 1):
        side = "L" if s < 0 else "R"
        g = empty(f"DRIVER_leg_{side}_pivot", (s * 0.112, 0, 0.7), root)
        ball("Hip joint", (0, 0, -0.02), (0.112, 0.12, 0.11), tr, g)
        cyl("Thigh", (0, 0, -0.15), 0.092, 0.3, tr, g, bev=0, r2=0.11)
        k = empty(f"Driver_knee_{side}_pivot", (0, 0, -0.3), g)
        ball("Knee", (0, 0, 0), 0.093, tr, k)
        cyl("Shin", (0, 0, -0.13), 0.1, 0.26, tr, k, bev=0.012, r2=0.091)
        tor("Trouser cuff", (0, 0, -0.25), 0.092, 0.016, kh2, k)
        cyl("Ankle", (0, 0.01, -0.29), 0.042, 0.1, sk, k, bev=0)
        ball("Foot", (0, -0.05, -0.335), (0.07, 0.135, 0.048), sk, k)
        for i in range(4):
            ball("Toe", ((i - 1.5) * 0.034, -0.168 + abs(i - 1.5) * 0.008, -0.342), (0.02, 0.03, 0.022), sk, k, seg=16)
        c = cyl("Chappal sole", (0, -0.05, -0.383), 0.09, 0.034, so, k, bev=0.012)
        c.scale = (1, 1.75, 1)
        tor("Chappal strap", (0, -0.085, -0.345), 0.068, 0.019, so, k, (R(90), 0, 0), (1, 0.8, 1.6))

    # ---- shirt
    p = empty("DRIVER_root", (0, 0, 0.78), root)
    front = [(-0.13, 0.205, 0.004), (-0.1, 0.222, 0), (0.02, 0.232, -0.018), (0.12, 0.226, -0.02), (0.24, 0.196, -0.008), (0.36, 0.165, 0), (0.44, 0.13, 0.002)]
    turned("Shirt", [
        (-0.13, 0.235, 0.205, 0.004), (-0.1, 0.25, 0.222, 0), (0.02, 0.255, 0.232, -0.018), (0.12, 0.25, 0.226, -0.02), (0.24, 0.236, 0.196, -0.008),
        (0.36, 0.22, 0.165, 0), (0.44, 0.17, 0.13, 0.002), (0.49, 0.1, 0.09, 0.005), (0.51, 0.06, 0.06, 0.005),
    ], kh, p)  # fmt: skip

    def chest_y(z):
        for (z0, d0, y0), (z1, d1, y1) in zip(front, front[1:]):
            if z <= z1:
                k = (z - z0) / (z1 - z0)
                return -(d0 + (d1 - d0) * k) + y0 + (y1 - y0) * k
        return -0.128

    tor("Shirt hem", (0, 0.002, -0.125), 0.222, 0.012, kh2, p, sc=(1.04, 0.92, 1))
    taper("Placket", [(0, chest_y(z) + 0.004, z) for z in (-0.12, -0.04, 0.04, 0.12, 0.2, 0.28, 0.36, 0.42)], [0.016] * 8, kh2, p)
    for z in (-0.05, 0.06, 0.17, 0.28):
        ball("Button", (0, chest_y(z) - 0.013, z), (0.017, 0.01, 0.017), vest, p, seg=16)
    # pocket with a pen, on his left (screen right)
    px, pz = 0.115, 0.215
    py = chest_y(pz) * math.sqrt(1 - (px / 0.24) ** 2) - 0.004
    tip = (R(-14), 0, R(26))
    box("Pocket", (px, py, pz), (0.1, 0.022, 0.1), kh2, p, tip, 0.01)
    box("Pocket flap", (px, py - 0.008, pz + 0.045), (0.108, 0.026, 0.03), kh, p, tip, 0.008)
    cyl("Pen", (px + 0.022, py - 0.004, pz + 0.075), 0.0085, 0.075, pen, p, (R(-14), 0, 0), 0.003)
    # open collar over a white vest
    cyl("Neck", (0, 0, 0.51), 0.072, 0.14, sk, p, bev=0)
    ball("Vest front", (0, -0.075, 0.44), (0.06, 0.05, 0.05), vest, p)
    for s in (-1, 1):
        taper("Collar", [(s * 0.02, 0.1, 0.515), (s * 0.095, 0.06, 0.52), (s * 0.115, -0.02, 0.505), (s * 0.085, -0.1, 0.465), (s * 0.06, -0.145, 0.405)], [0.026, 0.027, 0.028, 0.026, 0.012], kh2, p)
    # towel over his right shoulder (screen left): a flat strip, front to back
    path = [(-0.225, 0.0), (-0.226, 0.09), (-0.21, 0.2), (-0.178, 0.32), (-0.13, 0.42), (-0.05, 0.478), (0.05, 0.47), (0.13, 0.41), (0.178, 0.3), (0.2, 0.16)]

    def strip(n, w, off, m, a=0, b=None):
        me, v, f = bpy.data.meshes.new(n), [], []
        q = path[a:b]
        for i, (y, z) in enumerate(q):
            y0, z0 = q[max(0, i - 1)]
            y1, z1 = q[min(len(q) - 1, i + 1)]
            nn = Vector((0, -(z1 - z0), y1 - y0)).normalized() * off
            for j in range(5):
                x = -0.14 + w * (j / 4 - 0.5)
                v.append((x, y * (1 - max(0, -x - 0.1) * 1.1) + nn.y, z + nn.z - max(0, -x - 0.12) * 0.5))
        for i in range(len(q) - 1):
            f += [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for j in range(4)]
        me.from_pydata(v, [], f)
        o = bpy.data.objects.new(n, me)
        bpy.context.collection.objects.link(o)
        so_ = o.modifiers.new("t", "SOLIDIFY")
        so_.thickness, so_.offset = 0.018, 0
        su = o.modifiers.new("s", "SUBSURF")
        su.levels = su.render_levels = 1
        return fin(o, n, m, p)

    strip("Towel", 0.125, 0.018, teal)
    for a in ((0, 2), (8, 10)):
        strip("Towel band", 0.128, 0.022, stripe, *a) if a[0] else None
    for z in (0.022, 0.05):
        box("Towel band", (-0.14, -0.234 + z * 0.02, z), (0.129, 0.034, 0.014), stripe, p, (0, 0, R(-14)), 0.004)

    # ---- arms: shoulder, elbow, hand
    for s in (-1, 1):
        side = "L" if s < 0 else "R"
        a = empty(f"DRIVER_arm_{side}_pivot", (s * 0.2, 0, 0.375), p, (0, R(s * 52), 0))
        ball("Shoulder", (0, 0, 0.01), (0.088, 0.088, 0.09), kh, a)
        cyl("Sleeve", (0, 0, 0.09), 0.086, 0.16, kh, a, bev=0.012, r2=0.092)
        tor("Sleeve cuff", (0, 0, 0.165), 0.083, 0.014, kh2, a)
        cyl("Upper arm", (0, 0, 0.18), 0.05, 0.1, sk, a, bev=0, r2=0.047)
        e = empty(f"Driver_elbow_{side}_pivot", (0, 0, 0.225), a)
        ball("Elbow", (0, 0, 0), 0.0475, sk, e)
        cyl("Forearm", (0, 0, 0.09), 0.047, 0.18, sk, e, bev=0, r2=0.038)
        if s > 0:
            cyl("Watch strap", (0, 0, 0.148), 0.045, 0.026, gold, e, bev=0.006)
            cyl("Watch face", (0, -0.044, 0.148), 0.026, 0.016, gold, e, (R(90), 0, 0), 0.004)
            cyl("Watch dial", (0, -0.053, 0.148), 0.019, 0.006, vest, e, (R(90), 0, 0), 0)
        ball("Palm", (0, 0, 0.225), (0.064, 0.042, 0.066), sk, e)
        for q, ln in ((-1, 0.078), (0, 0.092), (1, 0.08)):
            x = q * 0.038
            taper("Finger", [(x, 0, 0.255), (x * 1.25, -0.002, 0.255 + ln * 0.55), (x * 1.45, -0.012, 0.255 + ln), (x * 1.48, -0.013, 0.266 + ln)], [0.023, 0.023, 0.021, 0.008], sk, e)
        taper("Thumb", [(-s * 0.04, -0.01, 0.2), (-s * 0.082, -0.018, 0.225), (-s * 0.098, -0.022, 0.262), (-s * 0.101, -0.023, 0.273)], [0.024, 0.024, 0.021, 0.008], sk, e)

    # ---- head
    h = empty("DRIVER_head_pivot", (0, -0.01, 0.56), p)
    ball("Head", (0, 0, 0.215), (0.25, 0.235, 0.285), sk, h, seg=64)
    ball("Jowls", (0, -0.03, 0.09), (0.215, 0.19, 0.15), sk, h, seg=64)
    ball("Hair", (0, 0.062, 0.355), (0.266, 0.23, 0.212), bk, h, seg=64)
    ball("Hair back", (0, 0.095, 0.21), (0.252, 0.175, 0.21), bk, h)
    ball("Hair side", (0.125, -0.005, 0.425), (0.125, 0.165, 0.09), bk, h, (0, R(32), 0))
    ball("Hair side", (-0.125, -0.005, 0.425), (0.125, 0.165, 0.09), bk, h, (0, R(-32), 0))
    for i in range(6):  # combed over from a side parting
        x = 0.14 - i * 0.052
        taper("Hair lock", [(0.14, -0.06, 0.51), (x * 0.75 + 0.02, -0.115, 0.545 - abs(x) * 0.12), (x - 0.05, -0.125, 0.52 - abs(x - 0.02) * 0.34), (x - 0.095, -0.09, 0.495 - abs(x - 0.05) * 0.55)], [0.02, 0.04, 0.036, 0.01], bk, h)
    taper("Cowlick", [(0.02, 0.06, 0.52), (0.03, 0.05, 0.585), (0.075, 0.04, 0.61)], [0.03, 0.02, 0.005], bk, h)
    for s in (-1, 1):
        k = 0 if s < 0 else 1
        ball("Ear", (s * 0.248, 0.01, 0.175), (0.04, 0.055, 0.07), sk, h)
        ball("Ear inner", (s * 0.268, -0.012, 0.175), (0.022, 0.034, 0.044), sk2, h)
        ball("Sideburn", (s * 0.234, -0.035, 0.22), (0.02, 0.035, 0.065), bk, h)
        c, r = Vector((s * 0.094, -0.178, 0.262)), 0.09
        ball("Eye", c, r, wh, h)
        ball("Eye bag", c + Vector((0, -0.03, -0.083)), (0.068, 0.04, 0.02), sk2, h)
        ball(f"Driver_pupil{k}", c + Vector((0, -r * 0.95, 0)), (0.028, 0.03, 0.008), bk, h, (R(90), 0, 0))  # flat, so the lid passes over it. Aim with driver_look()
        lid = empty(f"Driver_lid{k}_pivot", c, h)
        hemi(f"Eyelid{k}", (0, 0, 0), r * 1.13, sk2, lid, (0, 0, 0), 0.02)
        b = empty(f"Driver_brow{k}_pivot", (s * 0.1, -0.222, 0.378), h)
        taper("Brow", [(-s * 0.07, -0.012, -0.004), (-s * 0.025, -0.022, 0.014), (s * 0.03, -0.012, 0.014), (s * 0.078, 0.022, -0.008)], [0.021, 0.027, 0.024, 0.008], bk, b)
        # thick moustache with curled tips
        taper("Moustache", [(0, -0.262, 0.108), (s * 0.05, -0.268, 0.112), (s * 0.1, -0.25, 0.082), (s * 0.145, -0.222, 0.075), (s * 0.172, -0.2, 0.108)], [0.034, 0.042, 0.034, 0.02, 0.006], bk, h)
        ball("Nostril side", (s * 0.043, -0.262, 0.158), (0.031, 0.034, 0.028), sk, h)
        ball("Cheek", (s * 0.152, -0.142, 0.13), (0.07, 0.065, 0.058), sk, h)
    ball("Nose", (0, -0.272, 0.175), (0.052, 0.062, 0.05), sk, h)
    # the mouth hangs from a hinge behind the moustache, so scaling or turning it opens and closes downwards
    j = empty("Driver_mouth_pivot", (0, -0.12, 0.1), h)
    ball("Mouth", (0, -0.082, -0.066), (0.09, 0.06, 0.082), mo, j)
    ball("Tongue", (0, -0.118, -0.108), (0.055, 0.032, 0.03), tn, j)
    ball("Teeth", (0, -0.128, -0.024), (0.064, 0.022, 0.02), tt, j)
    tor("Lip", (0, -0.092, -0.07), 0.088, 0.013, sk2, j, (R(80), 0, 0), (1, 0.94, 1))
    return root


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


def fuse(name, parts, par):
    """Join parts into one mesh (one object = cheap on the web) and hang it from `par`. Build in world coordinates."""
    for o in parts:
        if o.type == "MESH" and len(o.data.polygons) == 6 and not o.modifiers:  # plain boxes: flat faces, or they shade like pillows
            for p in o.data.polygons:
                p.use_smooth = False
        for b in o.modifiers:
            if b.type == "BEVEL":
                b.segments = 2
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.name = o.data.name = name
    o.parent = par
    o.location = -par.location
    return o


def delhi_street():
    """Two-storey house (roof floor z = 6), long road, rubbish heap (seat z = 1 at x = 40). +x is east.

    Flight corridor x 3 to 40, y -6 to -1, z 3 to 9 stays empty.
    """
    rnd = random.Random(7)
    root = empty("DELHI_STREET_root", (0, 0, 0))
    cream = mat("Street cream", (0.98, 0.82, 0.55), 0.85)
    coral = mat("Street coral", (0.98, 0.45, 0.42), 0.85)
    teal = mat("Street teal", (0.2, 0.62, 0.64), 0.7)
    mango = mat("Street mango", (1, 0.68, 0.14), 0.8)
    white = mat("Street white", (0.95, 0.93, 0.88), 0.8)
    glass = mat("Street window", (0.08, 0.2, 0.35), 0.15)
    black = mat("Street black", (0.035, 0.035, 0.045), 0.4)
    wood = mat("Street wood", (0.5, 0.27, 0.13), 0.7)
    tile = mat("Street tile", (0.72, 0.38, 0.25), 0.8)
    tile2 = mat("Street tile light", (0.8, 0.47, 0.32), 0.8)
    road = mat("Street road", (0.15, 0.16, 0.19), 0.9)
    earth = mat("Street ground", (0.70, 0.55, 0.36), 0.95)
    leaf = mat("Street leaf", (0.2, 0.5, 0.22), 0.8)

    # ground strips lie side by side, never on top of each other
    def strip(n, y0, y1, m, top=0):
        return box(n, (15, (y0 + y1) / 2, top - 0.1), (150, y1 - y0, 0.2), m, bev=0)

    g = [strip("Ground", -6.2, 70, earth), strip("Ground", -40, -13.8, earth), strip("Road", -13.4, -7.4, road)]
    g.append(strip("Pavement", -7.1, -6.2, white, 0.12))
    for i in range(150):
        for y, w in ((-7.25, 0.3), (-13.6, 0.4)):
            g.append(box("Kerb", (-59.5 + i, y, 0.02), (1, w, 0.24), black if i % 2 else mango, bev=0))
    for i in range(50):
        g.append(box("Lane mark", (-58 + i * 3, -10.4, 0), (1.6, 0.16, 0.024), white, bev=0))
    fuse("Street ground", g, root)

    # background houses and trees, all behind y = 3.5
    b = []
    walls = [coral, teal, mango, cream]
    for row, (y, low, high) in enumerate(((7, 2.6, 3.9), (12.5, 3.8, 5.2))):
        x = -29 + row * 2
        i = row
        while x < 58:
            w = rnd.uniform(3.2, 4.6)
            h = rnd.uniform(low, high)
            c = x + w / 2
            b.append(box("Far house", (c, y, h / 2), (w, 3, h), walls[i % 4], bev=0.06))
            b.append(box("Far cap", (c, y, h + 0.06), (w + 0.2, 3.2, 0.16), white, bev=0.03))
            if i % 3 == 0:
                b.append(box("Far stair room", (c + w * 0.2, y + 0.4, h + 0.5), (1.3, 1.4, 0.8), white, bev=0.04))
            for a in (0.25, 0.75):
                z = h - 0.85
                while z > (0.6 if row == 0 else 2.4):
                    b.append(box("Far window", (x + w * a, y - 1.5, z), (0.75, 0.08, 0.75), glass, bev=0))
                    z -= 1.45
            if row == 0:
                b.append(box("Far door", (c, y - 1.5, 0.75), (0.8, 0.1, 1.5), wood, bev=0))
            x += w + rnd.choice((0.25, 0.4, 2.0))
            i += 1
    for x in (-12, -6.2, 6.5, 14, 22.5, 31, 45.5, 53):
        b.append(cyl("Trunk", (x, 4.3, 0.6), 0.13, 1.2, wood, bev=0))
        for dx, dz, s in ((0, 1.75, 0.8), (-0.5, 1.45, 0.55), (0.55, 1.5, 0.55)):
            b.append(ball("Leaves", (x + dx, 4.3, dz), s, leaf, seg=16))
    fuse("Street background", b, root)

    # the house: x -3 to 3, y -6 to 1
    hp = empty("HOUSE_pivot", (0, -2.5, 0), root)
    h = [
        box("House body", (0, -2.5, 2.9), (5.8, 6.8, 5.8), cream, bev=0.05),
        box("House plinth", (0, -2.5, 0.15), (5.94, 6.94, 0.3), tile, bev=0.03),
        box("House band", (0, -2.5, 3.0), (5.98, 7.0, 0.2), white, bev=0.04),
        box("Roof slab", (0, -2.5, 5.84), (6, 7, 0.24), white, bev=0.04),
    ]
    for i in range(10):
        for j in range(11):
            # tops at exactly z = 6
            h.append(box("Roof tile", (-2.7 + i * 0.6, -5.7 + j * 0.64, 5.97), (0.6, 0.64, 0.06), (tile, tile2)[(i + j) % 2], bev=0))
    h += [
        box("Front edge", (0, -5.96, 6.07), (6, 0.16, 0.26), coral, bev=0.04),
        box("West parapet", (-2.91, -2.5, 6.3), (0.18, 7, 0.7), coral, bev=0.04),
        box("Back parapet", (0, 0.91, 6.3), (6, 0.18, 0.7), coral, bev=0.04),
    ]
    for dx in (-0.45, 0.45):
        for dy in (-0.45, 0.45):
            h.append(box("Tank leg", (-1.95 + dx, -0.1 + dy, 6.25), (0.12, 0.12, 0.5), white, bev=0))
    h += [
        box("Tank stand", (-1.95, -0.1, 6.53), (1.3, 1.3, 0.1), white, bev=0.02),
        cyl("Water tank", (-1.95, -0.1, 7.13), 0.62, 1.1, black, bev=0.08),
        cyl("Tank rib", (-1.95, -0.1, 7.0), 0.65, 0.07, black, bev=0.02),
        cyl("Tank rib", (-1.95, -0.1, 7.35), 0.65, 0.07, black, bev=0.02),
        cyl("Tank lid", (-1.95, -0.1, 7.74), 0.3, 0.14, black, bev=0.04),
    ]
    # shop shutter with awning, door, upstairs windows (front face is y = -5.9)
    h.append(box("Shutter", (-1.05, -5.92, 1.35), (2.7, 0.08, 2.1), teal, bev=0))
    for k in range(7):
        h.append(box("Shutter rib", (-1.05, -5.97, 0.45 + k * 0.29), (2.7, 0.06, 0.1), teal, bev=0.02))
    for k in range(6):
        h.append(box("Awning", (-2.3 + k * 0.5, -6.3, 2.6), (0.5, 1.0, 0.07), white if k % 2 else coral, rot=(0.35, 0, 0), bev=0))
    h.append(box("Door", (1.75, -5.93, 1.3), (1.05, 0.1, 2.0), wood, bev=0.03))
    h.append(ball("Door knob", (2.1, -6.0, 1.25), 0.06, mango, seg=12))
    h.append(box("Door shade", (1.75, -6.15, 2.5), (1.4, 0.55, 0.1), white, bev=0.03))
    for x in (-1.6, 1.6):
        h.append(box("Window frame", (x, -5.92, 4.3), (1.5, 0.1, 1.4), white, bev=0.03))
        for d in (-0.32, 0.32):
            h.append(box("Window", (x + d, -5.97, 4.3), (0.56, 0.06, 1.15), glass, bev=0))
        h.append(box("Window sill", (x, -6.05, 3.55), (1.7, 0.35, 0.1), white, bev=0.03))
        h.append(box("Window shade", (x, -6.12, 5.12), (1.8, 0.5, 0.1), coral, bev=0.03))
    for y in (-4.2, -1.0):
        h.append(box("Side frame", (2.92, y, 4.3), (0.08, 1.4, 1.4), white, bev=0.02))
        h.append(box("Side window", (2.95, y, 4.3), (0.08, 1.1, 1.1), glass, bev=0))
    fuse("House", h, hp)

    # the heap: nothing higher than the mattress seat at z = 1
    X0, Y0 = 40, -3.5
    tp = empty("HEAP_pivot", (X0, Y0, 0), root)
    p = [
        box("Heap core", (X0, Y0, 0.4), (1.9, 1.5, 0.8), wood, bev=0.05),
        box("Heap mattress", (X0, Y0, 0.88), (2.1, 1.6, 0.24), white, bev=0.09),
    ]
    for k in range(4):
        p.append(box("Mattress stripe", (X0 - 0.75 + k * 0.5, Y0, 0.88), (0.16, 1.616, 0.2), teal, bev=0))
    bags = [black, teal, black, mango, black, leaf, coral]
    for k in range(17):
        a = k / 17 * 2 * math.pi
        far = k % 2
        s = rnd.uniform(0.36, 0.44) if far else rnd.uniform(0.44, 0.52)
        x = X0 + math.cos(a) * (2.05 if far else 1.4)
        y = Y0 + math.sin(a) * (1.75 if far else 1.1)
        zs = s * 0.8
        p.append(ball("Heap bag", (x, y, zs * 0.85), (s, s * 0.95, zs), bags[k % 7], rot=(0, 0, a), seg=16))
        p.append(cyl("Bag knot", (x, y, zs * 1.85 + 0.05), 0.03, 0.18, bags[k % 7], r2=0.11, bev=0))
    for x, y, s, t in ((-2.0, -1.0, 0.6, 0.4), (1.75, -1.35, 0.55, -0.3), (0.35, -1.85, 0.42, 0.9), (2.55, 0.1, 0.45, 0.2)):
        p.append(box("Heap box", (X0 + x, Y0 + y, s * 0.4), (s, s, s * 0.8), wood, rot=(0, 0, t), bev=0.03))
        p.append(box("Box tape", (X0 + x, Y0 + y, s * 0.4), (s * 0.2, s + 0.01, s * 0.8 + 0.01), cream, rot=(0, 0, t), bev=0))
    p.append(tor("Old tyre", (X0 - 1.05, Y0 - 1.75, 0.38), 0.27, 0.11, black, rot=(R(72), 0, 0.25)))
    fuse("Heap", p, tp)
    return root


BREAKS = {
    # w, d: footprint. cuts: heights of the two breaks. storey: upper floor height. top: roof slab height
    "A": dict(w=3.4, d=3.2, cuts=(2.6, 4.4), storey=1.8, top=6.2, wall=(0.98, 0.45, 0.42), trim=(0.2, 0.62, 0.64), roof="tank", seed=3),
    "B": dict(w=4.0, d=3.4, cuts=(2.5, 5.9), storey=1.7, top=7.6, wall=(0.2, 0.62, 0.64), trim=(1, 0.68, 0.14), roof="room", seed=5),
    "C": dict(w=3.0, d=3.0, cuts=(2.5, 5.5), storey=1.5, top=8.5, wall=(1, 0.68, 0.14), trim=(0.98, 0.45, 0.42), roof="plain", seed=9),
}


def breakable(v):
    """Pre-cut building. BREAKx_top_pivot carries everything above the first cut, BREAKx_top2_pivot (its child) the
    part above the second. Both sit on the cut's east bottom edge: turn +y to tip east, move +x to slide east."""
    S = BREAKS[v]
    w, d, (z1, z2), sh, top = S["w"], S["d"], S["cuts"], S["storey"], S["top"]
    rnd = random.Random(S["seed"])
    N = f"BREAK{v}_"
    root = empty(N + "root", (0, 0, 0))
    p1 = empty(N + "top_pivot", (w / 2, 0, z1), root)
    p2 = empty(N + "top2_pivot", (0, 0, z2 - z1), p1)
    wall = mat(f"Break wall {v}", S["wall"], 0.85)
    trim = mat(f"Break trim {v}", S["trim"], 0.8)
    white = mat("Break white", (0.95, 0.93, 0.88), 0.8)
    glass = mat("Break window", (0.08, 0.2, 0.35), 0.15)
    wood = mat("Break wood", (0.5, 0.27, 0.13), 0.7)
    black = mat("Break black", (0.035, 0.035, 0.045), 0.4)
    conc = mat("Break concrete", (0.5, 0.49, 0.47), 0.95)
    brick = mat("Break brick", (0.62, 0.2, 0.11), 0.9)

    # grid shared by both faces of a cut, so the closed building has no gap. First and last cells are the wall
    T = 0.24
    line = lambda s, n: [-s / 2] + [-s / 2 + T + (s - 2 * T) * i / n for i in range(n + 1)] + [s / 2]
    xs, ys = line(w, 7), line(d, 6)
    nx, ny = len(xs), len(ys)
    flat = lambda z: [[z] * ny for _ in xs]
    jag = lambda z: [[z + (1 if (i + j) % 2 else -1) * rnd.uniform(0.05, 0.19) for j in range(ny)] for i in range(nx)]
    c1, c2 = jag(z1), jag(z2)

    def chunk(lo, hi, cut_lo, cut_hi):
        V, F, I = [], [], []
        for h in (lo, hi):
            V += [(xs[i], ys[j], h[i][j]) for i in range(nx) for j in range(ny)]
        k = lambda i, j, t: t * nx * ny + i * ny + j
        for i in range(nx - 1):
            for j in range(ny - 1):
                edge = i in (0, nx - 2) or j in (0, ny - 2)
                m = 2 if edge and (i + j) % 3 else 1
                F += [(k(i, j, 0), k(i, j + 1, 0), k(i + 1, j + 1, 0), k(i + 1, j, 0))]
                F += [(k(i, j, 1), k(i + 1, j, 1), k(i + 1, j + 1, 1), k(i, j + 1, 1))]
                I += [m if cut_lo else 0, m if cut_hi else 0]
        ring = [(i, 0) for i in range(nx - 1)] + [(nx - 1, j) for j in range(ny - 1)]
        ring += [(i, ny - 1) for i in range(nx - 1, 0, -1)] + [(0, j) for j in range(ny - 1, 0, -1)]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            F.append((k(*a, 0), k(*b, 0), k(*b, 1), k(*a, 1)))
            I.append(0)
        me = bpy.data.meshes.new("Chunk")
        me.from_pydata(V, [], F)
        for m in (wall, conc, brick):
            me.materials.append(m)
        for p, m in zip(me.polygons, I):
            p.material_index = m
        o = bpy.data.objects.new("Chunk", me)
        bpy.context.collection.objects.link(o)
        return o

    def bricks(z, up):
        """Loose bricks bedded in a cut face. While closed they sit inside the solid chunk opposite."""
        out = []
        for _ in range(6):
            x, y = rnd.uniform(-w / 2 + 0.4, w / 2 - 0.4), rnd.uniform(-d / 2 + 0.35, d / 2 - 0.35)
            r = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 3))
            out.append(box("Brick", (x, y, z + 0.16 * up), (0.42, 0.2, 0.17), brick, rot=r, bev=0))
        return out

    f = -d / 2  # front face

    def windows(z):
        out = []
        for x in (-w * 0.25, w * 0.25):
            out += [
                box("Window frame", (x, f, z), (1.02, 0.12, 0.86), white, bev=0),
                box("Window sill", (x, f - 0.08, z - 0.46), (1.16, 0.28, 0.08), white, bev=0),
                box("Window shade", (x, f - 0.12, z + 0.5), (1.2, 0.36, 0.08), trim, bev=0),
            ]
            out += [box("Window", (x + e, f - 0.05, z), (0.4, 0.06, 0.7), glass, bev=0) for e in (-0.23, 0.23)]
        for s in (-1, 1):
            out.append(box("Side frame", (s * w / 2, 0, z), (0.12, 1.02, 0.86), white, bev=0))
            out.append(box("Side window", (s * (w / 2 + 0.05), 0, z), (0.06, 0.82, 0.68), glass, bev=0))
        return out

    # ground floor
    a = [chunk(flat(0), c1, False, True), box("Plinth", (0, 0, 0.13), (w + 0.14, d + 0.14, 0.26), white, bev=0.03)]
    sw, sx = w * 0.5, -w * 0.19
    a.append(box("Shutter", (sx, f - 0.02, 1.02), (sw, 0.08, 1.5), trim, bev=0))
    a += [box("Shutter rib", (sx, f - 0.07, 0.45 + k * 0.28), (sw, 0.05, 0.09), trim, bev=0) for k in range(5)]
    for k in range(5):
        a.append(box("Awning", (sx + (k - 2) * sw / 5, f - 0.34, 1.98), (sw / 5, 0.8, 0.07), white if k % 2 else trim, rot=(0.35, 0, 0), bev=0))
    a.append(box("Door", (w * 0.3, f - 0.02, 1.0), (0.78, 0.1, 1.5), wood, bev=0))
    a.append(box("Door shade", (w * 0.3, f - 0.17, 1.9), (0.98, 0.42, 0.09), white, bev=0))
    a += bricks(z1, 1)

    # upper floors: windows sit mid-storey, clear of both cuts
    mid, up = [chunk(c1, c2, True, True)], [chunk(c2, flat(top), True, False)]
    z = z1
    while z < top - 0.1:
        (mid if z < z2 - 0.1 else up).extend(windows(z + sh / 2))
        z += sh
    mid += bricks(z1, -1) + bricks(z2, 1)
    up += bricks(z2, -1)
    up.append(box("Roof slab", (0, 0, top), (w + 0.2, d + 0.2, 0.18), white, bev=0.04))
    for s in (-1, 1):
        up.append(box("Parapet", (0, s * (d / 2 - 0.07), top + 0.24), (w, 0.14, 0.32), trim, bev=0))
        up.append(box("Parapet", (s * (w / 2 - 0.07), 0, top + 0.24), (0.14, d - 0.28, 0.32), trim, bev=0))
    if S["roof"] == "tank":
        for r, h, zz in ((0.5, 0.85, 0.52), (0.53, 0.07, 0.45), (0.53, 0.07, 0.72), (0.24, 0.12, 1.0)):
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=h, location=(-w * 0.2, 0.4, top + zz))
            o = fin(bpy.context.object, "Tank", black)
            for q in o.data.polygons:
                q.use_smooth = len(q.vertices) == 4
            up.append(o)
    if S["roof"] == "room":
        up.append(box("Stair room", (-w * 0.2, 0.5, top + 0.5), (1.4, 1.4, 0.85), wall, bev=0.03))
        up.append(box("Stair cap", (-w * 0.2, 0.5, top + 0.95), (1.6, 1.6, 0.1), white, bev=0.02))

    fuse(N + "base", a, root)
    fuse(N + "mid", mid, p1)
    o = fuse(N + "upper", up, p2)
    o.location = (-w / 2, 0, -z2)  # p2 hangs from p1, so undo both offsets
    return root


# rough coastlines as (longitude, latitude), hand simplified
LAND = {
    "Eurasia": [
        (-9, 37), (-9, 43), (-2, 43.5), (-1, 46), (-4.5, 48.5), (2, 51), (8, 54), (8.5, 57), (10.5, 57), (11, 54), (19, 54.5),
        (22, 57.5), (24, 59.5), (30, 60), (22, 60.5), (21.5, 63), (25, 65.5), (21, 65), (17, 61.5), (18, 59.5), (16, 56.5),
        (13, 55.5), (11, 59), (7, 58), (5, 61), (12, 66), (19, 70), (28, 71), (40, 67), (34, 66), (40, 64.5), (45, 68), (60, 69),
        (68, 69), (70, 73), (80, 73), (100, 77), (113, 74), (130, 71), (140, 73), (160, 70), (180, 69), (190, 66), (178, 63),
        (170, 60), (163, 59), (162, 55), (157, 51), (156, 57), (163, 62), (152, 59.5), (142, 59), (136, 54.5), (141, 52),
        (139, 47), (131, 43), (128, 39), (129.5, 36), (126.5, 34.5), (126, 38), (121.5, 40), (118, 39), (122, 37), (119, 35),
        (122, 31), (119, 25.5), (114, 22.5), (108.5, 21.5), (106, 19), (109, 13), (106.5, 9.5), (105, 9), (103, 11), (100.5, 13.5),
        (99.5, 10), (103.5, 4), (103.5, 1.5), (101, 3), (98.5, 8), (98.5, 13), (97, 17), (94.5, 16), (94, 19), (91.5, 22.5),
        (88, 21.8), (85, 19.5), (80.2, 15), (80, 12), (77.6, 8.3), (75, 12), (73, 17), (72.7, 21), (70, 21), (69, 22.5),
        (67, 24.8), (61, 25.2), (57, 26.5), (52, 27.5), (50, 30), (48, 30), (51, 25), (54, 24), (56.5, 26), (57, 24), (60, 22.5),
        (55, 17.5), (45, 12.8), (43, 13), (39, 21), (35, 28), (34.5, 31.5), (36, 36.5), (28, 36.8), (26.5, 40), (31, 41.2), (41, 41.5),
        (37, 45), (34, 45), (31, 46.5), (28, 43.5), (28, 41), (24, 40.5), (23, 37), (19.5, 41), (13.5, 45.5), (13, 43.5), (18.3, 40),
        (16, 38), (12, 42), (9, 44.3), (3.5, 43.3), (0, 39.5), (-2, 36.8),
    ],
    "Africa": [
        (-6, 35.5), (10.5, 37), (11, 33.5), (20, 31), (23, 32.8), (32.5, 31.2), (34, 27), (37, 21), (43, 12), (51, 11.8), (47, 4.5),
        (40, -3), (40.5, -14.5), (35, -20), (35, -24), (32, -28.5), (26, -34), (18.5, -34.3), (14.5, -22.5), (12, -17), (13.5, -9),
        (9, -1), (9.5, 4), (4, 6.3), (-7.5, 4.4), (-13, 8.5), (-17.3, 14.7), (-16.5, 21), (-10, 29.5),
    ],
    "North America": [
        (-168, 66), (-156, 71), (-128, 70), (-110, 68), (-95, 69), (-85, 69.5), (-82, 67), (-94, 61), (-92, 57), (-82, 55),
        (-79, 51.5), (-77, 56), (-78, 62), (-70, 61), (-64.5, 60), (-56, 52), (-66, 50), (-60, 46), (-70, 43), (-74, 40),
        (-76, 35.5), (-81, 31), (-80.3, 25.5), (-83, 29.5), (-90, 29.5), (-97, 27), (-97, 21), (-91, 18.7), (-87, 21.3),
        (-88.5, 16), (-83.5, 15), (-83, 10), (-78, 9), (-80, 7.3), (-86, 11), (-94, 16), (-105, 20), (-111, 28), (-114, 31),
        (-110, 23), (-117, 33), (-124, 40), (-124, 48), (-134, 58), (-150, 60.5), (-162, 55), (-157, 59), (-165, 62),
    ],
    "South America": [
        (-77, 8.5), (-72, 12), (-61, 10), (-51, 4), (-50, 0), (-35.5, -5.5), (-39, -14), (-41, -22), (-48.5, -27), (-57, -36),
        (-62, -39.5), (-65, -45), (-68.5, -52), (-71, -54), (-75, -48), (-71.5, -30), (-70.5, -18), (-76, -14), (-81, -5), (-78, 2),
    ],
    "Australia": [
        (114, -22), (122, -18), (129, -15), (136.5, -12), (136, -15), (140, -17.5), (142.5, -11), (146, -19), (153, -26), (150, -37),
        (141, -38.3), (136, -34), (130, -32), (116, -35), (115.5, -31),
    ],
    "Greenland": [(-73, 78), (-60, 82), (-32, 83), (-20, 76), (-23, 70), (-42, 60.5), (-51, 64), (-54, 70)],
    "Britain": [(-5, 50.2), (1, 51.2), (0, 53.5), (-2, 57.5), (-5.5, 58.3), (-4, 54.5)],
    "Japan": [(130.5, 32), (135.5, 33.7), (140.5, 35.5), (145, 43.3), (142, 45.3), (140, 41), (136, 37), (131, 34.5)],
    "Madagascar": [(44, -20), (49.5, -12.5), (47.5, -24.5), (44, -25)],
    "Sri Lanka": [(80, 9.6), (81.2, 8.5), (81.8, 7), (80.6, 6), (79.8, 7)],
    "Sumatra": [(95.5, 5.5), (104, -2), (106, -6), (102, -4)],
    "Java": [(105.5, -6.2), (114.5, -7.5), (114, -8.7), (106, -7.6)],
    "Borneo": [(109, 1.5), (117, 7), (118.5, 1), (115.5, -4), (110, -3)],
    "Philippines": [(120.5, 18.5), (122.3, 18), (126.3, 7), (122, 7)],
    "Sulawesi": [(119, -5), (120, 1), (125, 1.5), (122, -5)],
    "New Guinea": [(131, -1), (141, -2.8), (150.5, -10.5), (143, -9), (138, -8)],
    "New Zealand": [(173, -34.5), (178.3, -38), (171, -46), (166.5, -46), (173, -40.5)],
}
INDIA = [
    (74.6, 37), (77.5, 35.5), (80, 35.4), (79, 32.6), (78.7, 31.3), (81, 30.2), (80.1, 28.8), (84, 27.4), (88, 26.5), (88.2, 27.9),
    (88.9, 27.2), (89.8, 26.7), (92, 26.9), (92, 27.8), (95, 29.1), (97.3, 28.1), (95.2, 26.6), (94.6, 24.7), (93.3, 24),
    (92.7, 22), (91.6, 23), (91.5, 24.2), (92.3, 25), (89.9, 25.3), (89.6, 26.1), (88.5, 26.2), (88.2, 24.6), (88.9, 22.9),
    (88.8, 21.6), (87, 21.4), (86.4, 20), (85, 19.3), (82.3, 16.7), (80.3, 15.7), (80.2, 13.2), (79.8, 10.3), (78.2, 8.8),
    (77.5, 8), (76.3, 9.7), (74.8, 13), (73.6, 15.9), (72.8, 19), (72.7, 21.2), (72.2, 21.2), (70.8, 20.7), (69, 22.2),
    (70.3, 22.9), (68.6, 23.4), (71, 24.5), (69.7, 27), (72, 28), (74.5, 31), (75.3, 32.4), (73.9, 33.6), (73.4, 34.8), (72.6, 36.3),
]


def earth_pt(lon, lat, r):
    """Toy globe: Delhi faces -y, east is +x, poles stay on z. India is enlarged and moved up so it reads on a phone."""

    def bend(v, knots):
        for (a, p), (b, q) in zip(knots, knots[1:]):
            if v <= b:
                return p + (q - p) * (v - a) / (b - a)
        return knots[-1][1]

    d = lon - 77.2
    turn = 360 * round(d / 360)
    a = R(turn + bend(d - turn, [(-180, -180), (-10, -16.5), (22, 36), (180, 180)]))
    b = R(bend(lat, [(-90, -90), (-40, -44), (8, 14), (28.6, 53), (37, 66), (90, 90)]))
    return Vector((math.cos(b) * math.sin(a), -math.cos(b) * math.cos(a), math.sin(b))) * r


def earth_plate(n, pts, r, m, step=8):
    """Flat outline to a chunky curved plate: extra points inside so it follows the globe, walls down into the sea."""
    from mathutils.geometry import delaunay_2d_cdt

    ring = []
    for p, q in zip(pts, pts[1:] + pts[:1]):
        k = max(1, math.ceil(math.dist(p, q) / step))
        ring += [Vector((p[0] + (q[0] - p[0]) * i / k, p[1] + (q[1] - p[1]) * i / k)) for i in range(k)]

    def clear(p):
        inside = False
        for a, b in zip(ring, ring[1:] + ring[:1]):
            if (p - a).length < step * 0.4:
                return False
            if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x:
                inside = not inside
        return inside

    xs, ys = [p.x for p in ring], [p.y for p in ring]
    grid = []
    for j in range(int((max(ys) - min(ys)) / step) + 1):
        for i in range(int((max(xs) - min(xs)) / step) + 2):
            p = Vector((min(xs) + (i + 0.5 * (j % 2)) * step, min(ys) + (j + 0.5) * step))
            if clear(p):
                grid.append(p)
    c = len(ring)
    vs, _, fs, *_ = delaunay_2d_cdt(ring + grid, [(i, (i + 1) % c) for i in range(c)], [list(range(c))], 1, 1e-5)
    use = {}
    for f in fs:
        for e in zip(f, f[1:] + f[:1]):
            use[e] = 1
    rim = [e for e in use if (e[1], e[0]) not in use]
    k = len(vs)
    me = bpy.data.meshes.new(n)
    me.from_pydata(
        [earth_pt(*v, r) for v in vs] + [earth_pt(*v, 2.93) for v in vs],
        [],
        [tuple(f) for f in fs] + [(b, a, a + k, b + k) for a, b in rim],
    )
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(n, me)
    bpy.context.collection.objects.link(o)
    return fin(o, n, m, None, smooth=False)


def sector(n, m, r0, r1, a0, a1, steps, half, bev=0.06):
    """Chunky bent bar in the xz plane, thickness 2 * half along y."""
    vs, fs = [], []
    for i in range(steps + 1):
        a = R(a0 + (a1 - a0) * i / steps)
        vs += [(r * math.cos(a), y, r * math.sin(a)) for r, y in ((r0, -half), (r1, -half), (r1, half), (r0, half))]
    for i in range(steps):
        fs += [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for j in range(4)]
    fs += [(3, 2, 1, 0), tuple(4 * steps + j for j in range(4))]
    me = bpy.data.meshes.new(n)
    me.from_pydata(vs, [], fs)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(n, me)
    bpy.context.collection.objects.link(o)
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.limit_method, b.angle_limit = bev, "ANGLE", R(40)
    return fin(o, n, m)


def earth_brake():
    """Toy Earth (radius 3) held by a giant red brake. Open as built.

    Spin: +z on EARTH_spin_pivot turns the front towards +x (west to east).
    Clamp: slide EARTH_pad_L_pivot to x = -3.4 and EARTH_pad_R_pivot to x = 3.4 (open is 3.95).
    """
    sea = mat("Earth sea", (0.02, 0.27, 0.72), 0.18, coat=0.7)
    green = mat("Earth land", (0.2, 0.62, 0.16), 0.6)
    ice = mat("Earth ice", (0.93, 0.97, 1), 0.5)
    saffron = mat("Earth India", (1, 0.5, 0.03), 0.45, coat=0.3)
    red = mat("Brake red", (0.85, 0.03, 0.03), 0.25, coat=0.7)
    steel = mat("Brake steel", (0.72, 0.75, 0.8), 0.25, 0.9)
    black = mat("Brake pad", (0.05, 0.05, 0.065), 0.75)
    white = mat("Delhi white", (1, 1, 1), 0.4)

    root = empty("EARTH_root", (0, 0, 0))
    spin = empty("EARTH_spin_pivot", (0, 0, 0), root)
    ball("Earth sea", (0, 0, 0), 3, sea, spin, seg=64)
    fuse("Earth land", [earth_plate(n, p, 3.08, ice if n == "Greenland" else green) for n, p in LAND.items()], spin)
    caps = []
    for s, lats in ((-1, (-90, -82, -74, -70)), (1, (90, 86, 83))):
        for lon in range(0, 360, 20):
            wob = [(0, 2.5)[(lon // 20) % 2], (0, 2.5)[(lon // 20 + 1) % 2]]
            rows = [
                [earth_pt(lon + 20 * k, t + (s * wob[k] if t == lats[-1] else 0), 3.09) for k in (0, 1)] for t in lats
            ]
            rows.append([v * (2.93 / 3.09) for v in rows[-1]])
            fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[:: -s] for i in range(len(rows) - 1)]
            me = bpy.data.meshes.new("Ice")
            me.from_pydata([v for row in rows for v in row], [], fs)
            o = bpy.data.objects.new("Ice", me)
            bpy.context.collection.objects.link(o)
            caps.append(fin(o, "Ice", ice, smooth=False))
    fuse("Earth ice", caps, spin)
    earth_plate("Earth India", INDIA, 3.15, saffron, step=5).parent = spin

    # Delhi: a flat target, so a bird can stand on it. Local z points away from the globe.
    d = empty("DELHI_point", earth_pt(77.2, 28.6, 3.19), spin, (R(90 - 53), 0, 0))
    cyl("Delhi ring", (0, 0, -0.03), 0.17, 0.06, white, d, bev=0)
    cyl("Delhi dot", (0, 0, -0.02), 0.1, 0.07, red, d, bev=0)

    brake = empty("EARTH_brake_pivot", (0, 0, 0), root)
    body = [
        sector("Brake arch", red, 4.3, 4.95, 180, 360, 28, 0.5, 0.12),
        box("Brake mount", (0, 0, -4.85), (1.9, 1.3, 0.95), red, bev=0.14),
        cyl("Cable nut", (0, 0, -5.5), 0.3, 0.5, steel, bev=0.05),
    ]
    for s in (-1, 1):
        body.append(box("Brake housing", (s * 4.63, 0, 0.1), (0.78, 1.7, 1.9), red, bev=0.16))
        body.append(cyl("Housing cap", (s * 5.05, 0, 0.1), 0.52, 0.16, steel, rot=(0, R(90), 0), bev=0.04))
    bolts = [(s * 4.63, -0.86, 0.1 + z) for s in (-1, 1) for z in (-0.6, 0.6)] + [(x, -0.66, -4.85) for x in (-0.6, 0.6)]
    for p in bolts:
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.17, depth=0.16, location=p, rotation=(R(90), 0, 0))
        body.append(fin(bpy.context.object, "Bolt", steel, smooth=False))
    fuse("Brake body", body, brake)
    tube("Brake cable", [(0, 0, -5.6), (0, 0, -7), (0.5, 0.4, -9), (0.2, 0.8, -12), (0, 1, -15)], 0.13, black, brake)

    for side, s in (("L", -1), ("R", 1)):
        p = empty(f"EARTH_pad_{side}_pivot", (s * 3.95, 0, 0), brake)
        mid = 180 if s < 0 else 0
        parts = [
            sector("Pad", black, 3.13, 3.45, mid - 19, mid + 19, 8, 0.8, 0.05),
            sector("Pad plate", steel, 3.45, 3.6, mid - 22, mid + 22, 8, 0.92, 0.04),
            cyl("Pad rod", (s * 4.05, 0, 0.1), 0.36, 1.0, steel, rot=(0, R(90), 0), bev=0.03),
        ]
        for o in parts:
            o.location.x += s * 0.55
        fuse(f"Brake pad {side}", parts, p)
    return root


def speedometer():
    """Toy half-dial. SPEEDO_needle_pivot about y: -80 degrees = 0, +80 degrees = full.

    The number is live text: lib.set_text(model, 'SPEEDO_text', '1,400+ km/h').
    """
    rim = mat("Speedo rim", (1, 0.5, 0.02), 0.25, coat=0.7)
    face = mat("Speedo face", (1, 0.95, 0.82), 0.5)
    dark = mat("Speedo dark", (0.02, 0.025, 0.05), 0.35)
    red = mat("Speedo red", (0.9, 0.03, 0.03), 0.3, coat=0.5)
    lit = mat("Speedo number", (1, 0.85, 0.12), 0.4, emit=1.2)
    hub = (0, 0, -0.14)

    root = empty("SPEEDO_root", (0, 0, 0))
    up = lambda o: (setattr(o.location, "z", hub[2]), o)[1]
    ticks = [up(sector("Tick", dark, 0.6 if i % 2 else 0.54, 0.7, 90 - a - w, 90 - a + w, 1, 0.14, 0)) for i, (a, w) in enumerate((20 * k - 80, 1.8 if k % 2 else 2.8) for k in range(9))]
    fuse("Speedo face", [up(sector("Face", face, 0.01, 0.9, 0, 180, 24, 0.12, 0))], root)
    fuse("Speedo ticks", ticks, root)
    fuse("Speedo red zone", [up(sector("Red zone", red, 0.72, 0.86, 8, 52, 8, 0.15, 0))], root)
    fuse(
        "Speedo body",
        [
            up(sector("Rim", rim, 0.86, 1.04, 0, 180, 28, 0.22, 0.05)),
            box("Readout case", (0, 0, -0.45), (2.3, 0.5, 0.68), rim, bev=0.1),
        ],
        root,
    )
    box("Readout screen", (0, -0.23, -0.45), (2.08, 0.1, 0.46), dark, root, bev=0.03)
    txt("SPEEDO_text", "1,400+ km/h", (0, -0.29, -0.45), 0.35, lit, root, ex=0.01, bev=0.004)

    p = empty("SPEEDO_needle_pivot", hub, root)
    z = hub[2]
    fuse(
        "Speedo needle",
        [
            cyl("Needle", (0, -0.2, z + 0.36), 0.065, 0.76, red, bev=0, r2=0.02),
            cyl("Needle hub", (0, -0.2, z), 0.15, 0.14, dark, rot=(R(90), 0, 0), bev=0.03),
        ],
        p,
    )
    p.rotation_euler = (0, R(50), 0)
    return root


def sheet_mesh(n, ys, row, mats, pick, cap=False):
    """Grid surface: row(y) gives the points of one line, pick(i, j) the material index of each face."""
    pts, faces, idx = [], [], []
    for y in ys:
        pts += row(y)
    w = len(pts) // len(ys)
    for j in range(len(ys) - 1):
        for i in range(w - 1):
            a = j * w + i
            faces.append((a, a + 1, a + w + 1, a + w))
            idx.append(pick(i, j))
    if cap:
        faces.append(tuple(reversed(range(w))))
        idx.append(0)
    me = bpy.data.meshes.new(n)
    me.from_pydata(pts, [], faces)
    o = bpy.data.objects.new(n, me)
    bpy.context.collection.objects.link(o)
    for m in mats:
        me.materials.append(m)
    for p, k in zip(me.polygons, idx):
        p.material_index = k
        p.use_smooth = len(p.vertices) == 4
    return o


def sea_coast():
    """Toy coast, sea in the west (-x), land in the east. Key SEA_wave_pivot x from -6 to +6 to flood the land.

    Land, houses and palms all stay below z = 2.52 and the flood sheet above z = 2.55, so nothing shows through the water.
    """
    rnd = random.Random(11)
    sin = math.sin
    root = empty("SEA_COAST_root", (0, 0, 0))
    deep = mat("Coast sea", (0.02, 0.36, 0.62), 0.25)
    flood = mat("Coast flood", (0.03, 0.46, 0.68), 0.25)
    face = mat("Coast wave face", (0.08, 0.66, 0.76), 0.2)
    foam = mat("Coast foam", (0.95, 0.98, 1), 0.7)
    sand = mat("Coast sand", (0.96, 0.78, 0.46), 0.95)
    wet = mat("Coast wet sand", (0.74, 0.54, 0.3), 0.6)
    grass = mat("Coast grass", (0.36, 0.62, 0.24), 0.95)
    leaf = mat("Coast leaf", (0.1, 0.42, 0.18), 0.7)
    wood = mat("Coast wood", (0.5, 0.29, 0.15), 0.8)
    wall = mat("Coast wall", (0.98, 0.9, 0.74), 0.8)
    glass = mat("Coast window", (0.08, 0.22, 0.38), 0.2)
    roofs = [mat("Coast coral", (0.95, 0.3, 0.24), 0.7), mat("Coast mango", (1, 0.62, 0.1), 0.7)]
    ys = [-32 + k for k in range(91)]
    shore = lambda y: 1.0 * sin(0.22 * y + 0.5) + 0.35 * sin(0.7 * y)

    # land: distance from the waterline -> height
    slope = [(-3.5, -0.9), (0, 0), (0.9, 0.12), (2.6, 0.32), (4.2, 0.44), (4.6, 0.55), (45, 0.55)]
    land = sheet_mesh(
        "Coast land",
        ys,
        lambda y: [(shore(y) + d + (0.35 * sin(1.1 * y) if d in (4.2, 4.6) else 0), y, z) for d, z in slope],
        [sand, wet, grass],
        lambda i, j: 1 if i < 2 else 2 if i > 3 else 0,
    )
    fuse("Coast land", [land], root)

    # calm sea, with a foam line on the beach and a few short glints
    xs = [-70, -40] + [-30 + 3 * k for k in range(13)]
    sea = [sheet_mesh("Sea", ys, lambda y: [(x, y, 0.035 * sin(1.3 * x + 0.8 * y)) for x in xs], [deep], lambda i, j: 0)]

    def ribbon(n, mid, y0, y1, w, z, m=foam, steps=None):
        steps = steps or max(4, int((y1 - y0) * 2))
        line = [y0 + (y1 - y0) * k / steps for k in range(steps + 1)]
        fat = lambda y: w * (0.12 + 0.88 * max(0, sin(math.pi * (y - y0) / (y1 - y0))) ** 0.5)
        return sheet_mesh(n, line, lambda y: [(mid(y) - fat(y) / 2, y, z), (mid(y) + fat(y) / 2, y, z)], [m], lambda i, j: 0)

    line = [-32 + 0.5 * k for k in range(181)]
    sea.append(
        sheet_mesh(
            "Shore foam",
            line,
            lambda y: [(shore(y) - 0.45 + 0.14 * sin(2.3 * y), y, 0.07), (shore(y) + 0.45 + 0.1 * sin(1.7 * y), y, 0.09)],
            [foam],
            lambda i, j: 0,
        )
    )
    fuse("Coast calm sea", sea, root)

    # the surge, built with its crest at x = -6
    X0 = -6
    wp = empty("SEA_wave_pivot", (X0, 0, 0), root)
    bend = lambda y: 0.5 * sin(0.33 * y) + 0.22 * sin(0.85 * y + 1)
    tall = lambda y: 1 + 0.07 * sin(0.47 * y + 2)
    prof = [
        (1.25, -1.1), (1.05, 0), (0.6, 1.0), (0.42, 2.1), (0.55, 3.0), (0.95, 3.6), (1.0, 3.9), (0.65, 4.2),
        (0, 4.3), (-0.8, 4.15), (-1.7, 3.8), (-2.7, 3.35), (-3.9, 2.95), (-5.4, 2.72),
    ]  # fmt: skip
    back = [-7 - 2.6 * k for k in range(12)] + [-41]

    def swell(y):
        r = [(X0 + x + bend(y), y, z + (tall(y) - 1) * 3 * max(0, z - 2.7)) for x, z in prof]
        scallop = 0.55 * abs(sin(0.9 * y + 0.4 * sin(0.5 * y)))
        r[9] = (r[9][0] - scallop, y, r[9][2] - 0.2 * scallop)
        r += [(X0 + x + bend(y), y, 2.63 + 0.06 * sin(1.1 * x + 0.6 * y)) for x in back]
        return r + [(X0 - 43, y, -0.6)]

    w = [
        sheet_mesh(
            "Wave",
            [-32 + 0.5 * k for k in range(181)],
            swell,
            [flood, face, foam],
            lambda i, j: 1 if i < 5 else 2 if i < 9 else 1 if i < 12 else 0,
            cap=True,
        )
    ]
    y = -31.5
    while y < 57:
        s = rnd.uniform(0.34, 0.6)
        w.append(ball("Crest foam", (X0 + bend(y) + 0.8, y, 3.85 + (tall(y) - 1) * 3.5), (s, s * 1.15, s * 0.85), foam, seg=8))
        t = rnd.uniform(0.45, 0.75)
        w.append(ball("Toe foam", (X0 + bend(y) + 1.15 + rnd.uniform(-0.1, 0.25), y + 0.4, 0.3), (t, t * 1.2, t * 0.8), foam, seg=8))
        y += rnd.uniform(0.75, 1.05)
    # foam trails on the flood sheet, following the wave
    for d in (-6.2, -10, -14.5, -19.5, -25):
        y = -31 + rnd.uniform(0, 3)
        while y < 52:
            ln = rnd.uniform(2.5, 6)
            w.append(ribbon("Trail", lambda q, d=d, s=rnd.uniform(-0.8, 0.8): X0 + bend(q) + d + s + 0.15 * sin(1.9 * q), y, y + ln, rnd.uniform(0.2, 0.42), 2.82 if d > -8 else 2.73))
            y += ln + rnd.uniform(1.5, 5)
    fuse("Sea surge", w, wp)

    # houses, lower than the crest so the wave swallows them; each has its own pivot at ground level
    G = 0.55
    spots = [(8.2, -13, 0.12), (6.9, -5.5, -0.15), (8.9, 1.2, 0.1), (6.3, 7.8, 0.2), (9.6, 13.2, -0.1), (6.6, 20, 0.1), (13.5, -7, 0.05), (14, 6.5, -0.1), (12.5, 25, 0.1)]
    for k, (x, y, turn) in enumerate(spots):
        p = empty(f"COAST_house{k}_pivot", (x, y, G), root)
        W, D, H = 2.5, 2.1, 1.25
        h = [
            box("House", (0, 0, H / 2 - 0.1), (W, D, H + 0.2), wall, bev=0.05),
            box("Door", (-0.5, -D / 2, 0.45), (0.5, 0.1, 0.9), wood, bev=0),
            box("Window", (0.55, -D / 2, 0.78), (0.6, 0.1, 0.5), glass, bev=0),
            box("Side window", (-W / 2, 0, 0.78), (0.1, 0.65, 0.5), glass, bev=0),
        ]
        # chunky gable roof, ridge along x
        e, f, t = W / 2 + 0.22, D / 2 + 0.25, H - 0.06
        me = bpy.data.meshes.new("Roof")
        me.from_pydata(
            [(-e, -f, t), (e, -f, t), (e, f, t), (-e, f, t), (-e, -f, t + 0.14), (e, -f, t + 0.14), (e, f, t + 0.14), (-e, f, t + 0.14), (-e, 0, 1.94), (e, 0, 1.94)],
            [],
            [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 7, 6), (4, 5, 9, 8), (6, 7, 8, 9), (0, 4, 8, 7, 3), (1, 2, 6, 9, 5)],
        )
        me.materials.append(roofs[k % 2])
        o = bpy.data.objects.new("Roof", me)
        bpy.context.collection.objects.link(o)
        h.append(o)
        o = fuse(f"Coast house {k}", h, p)
        o.location = (0, 0, 0)
        p.rotation_euler = (0, 0, turn)

    # palms, each with a pivot at its foot so it can bend east
    trees = [(3.4, -9.5), (3.9, -1.6), (4.9, 3.6), (2.7, 12), (4.6, 15.6), (10.6, -9.4), (11.6, 4.4), (9.4, 8.6), (3.6, 24.5), (9.8, 19.5), (5, -15.5)]
    for k, (x, y) in enumerate(trees):
        p = empty(f"COAST_palm{k}_pivot", (x, y, 0.4), root)
        lean, H = rnd.uniform(0.15, 0.45), 1.88
        q = [
            sheet_mesh(
                "Trunk",
                list(range(6)),
                lambda j: [
                    (lean * (j / 5) ** 2 + (0.15 - 0.014 * j) * math.cos(-a * R(60)), (0.15 - 0.014 * j) * sin(-a * R(60)), -0.2 + (H + 0.2) * j / 5)
                    for a in range(7)
                ],
                [wood],
                lambda i, j: 0,
            )
        ]
        for a in range(7):
            t = a * R(360 / 7) + k
            ux, uy = math.cos(t), sin(t)
            ribs = [(0, 0.02, 0), (0.45, 0.24, 0.2), (0.9, 0.22, 0.05), (1.3, 0.02, -0.4)]
            q.append(
                sheet_mesh(
                    "Frond",
                    ribs,
                    lambda r: [(lean + ux * r[0] - uy * s * r[1], uy * r[0] + ux * s * r[1], H + r[2] - 0.1 * abs(s)) for s in (1, 0, -1)],
                    [leaf],
                    lambda i, j: 0,
                )
            )
        for a in (0, 2.1, 4.2):
            q.append(ball("Coconut", (lean + 0.14 * math.cos(a), 0.14 * sin(a), H - 0.1), 0.12, wood, seg=8))
        o = fuse(f"Coast palm {k}", q, p)
        o.location = (0, 0, 0)

    b = []
    for _ in range(26):
        x, y, s = rnd.uniform(5.8, 17), rnd.uniform(-17, 34), rnd.uniform(0.28, 0.5)
        if all(abs(x - h[0]) > 2 or abs(y - h[1]) > 1.8 for h in spots):
            b.append(ball("Bush", (x, y, G + s * 0.4), (s * 1.2, s, s * 0.9), leaf, seg=10))
    fuse("Coast bushes", b, root)
    return root


def express_banner():
    """Launch banner that unrolls downward. Origin at the top centre of the rod; built fully open.

    Key both pivots on the same frames with the same easing: roll z = -0.1 - 2.0 * sheet scale z.
    Closed: sheet scale z 0.12, roll z -0.34. Open: 1 and -2.1. Never scale the sheet to exactly 0
    (the web export cannot invert it); at 0.12 it is already hidden behind the rod and the roll.
    """
    Y = mat("Banner yellow", (1, 0.6, 0.01), 0.45, coat=0.3)
    W = mat("Banner white", (0.97, 0.97, 0.95), 0.4)
    K = mat("Banner ink", (0.02, 0.03, 0.08), 0.5)
    G = mat("Banner wing", (0.45, 0.55, 0.72), 0.6)
    L = 2.0
    flat = (0, R(90), 0)

    root = empty("BANNER_root", (0, 0, 0))
    cyl("Banner rod", (0, 0, -0.1), 0.1, 4.4, K, root, flat, bev=0.03)
    for s in (-1, 1):
        ball("Banner knob", (s * 2.22, 0, -0.1), 0.15, Y, root, seg=24)

    p = empty("BANNER_sheet_pivot", (0, 0, -0.1), root)
    box("Banner trim", (0, 0, -L / 2), (4.0, 0.03, L), W, p, bev=0)
    box("Banner sheet", (0, -0.012, -L / 2), (3.8, 0.03, L), Y, p, bev=0)
    box("Banner band", (0, -0.022, -1.42), (3.8, 0.03, 0.66), K, p, bev=0)
    for n, text, z, size, m, wide in (
        ("BANNER_text_top", "KABOOT-ER", -0.62, 0.86, K, 3.5),
        ("BANNER_text_bottom", "EXPRESS", -1.42, 0.62, W, 2.1),
    ):
        o = txt(n, text, (0, -0.045, z), size, m, p, ex=0.012, bev=0.004)
        bpy.context.view_layer.update()
        o.scale.x = wide / o.dimensions.x
    for s in (-1, 1):
        for i in range(3):
            ball(
                "Banner wing",
                (s * (1.46 + 0.03 * i), -0.04, -1.27 - 0.15 * i),
                (0.3 - 0.05 * i, 0.03, 0.07),
                W if i < 2 else G,
                p,
                (0, R(-s * (24 - 14 * i)), 0),
                seg=24,
            )
            # baked: a tilted part under a squashed pivot comes out sheared in the web export
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    q = empty("BANNER_roll_pivot", (0, 0, -0.1 - L), root)
    cyl("Banner roll", (0, 0, 0), 0.13, 4.0, Y, q, flat, bev=0.02)
    for s in (-1, 1):
        cyl("Banner roll edge", (s * 1.95, 0, 0), 0.137, 0.1, W, q, flat, bev=0.01)
        ball("Banner roll knob", (s * 2.05, 0, 0), 0.1, K, q, seg=24)
    return root


def ketchup_bottle():
    """Plain toy squeeze bottle, base at z = 0, blank front panel facing -y.

    Squeeze: BOTTLE_body_pivot scale about (1.12, 0.6, 1). Keep z at 1 so the neck stays inside the cap.
    BOTTLE_tip is an empty at the nozzle opening (z = 1.6): ketchup starts there.
    Anything stuck on the panel (its centre is about y = -0.29, z = 0.56) goes under BOTTLE_body_pivot.
    """
    red = mat("Bottle red", (0.78, 0.015, 0.012), 0.22, coat=0.8)
    cream = mat("Bottle panel", (1, 0.93, 0.78), 0.4, coat=0.3)
    white = mat("Bottle cap", (0.97, 0.95, 0.9), 0.28, coat=0.6)
    dark = mat("Bottle opening", (0.25, 0.005, 0.005), 0.5)
    W, D, N, seg = 0.4, 0.27, 3.2, 48

    root = empty("BOTTLE_root", (0, 0, 0))
    p = empty("BOTTLE_body_pivot", (0, 0, 0), root)
    # z, half width, half depth, squareness (2 = round, higher = boxier)
    rings = [
        (0.0, 0.30, 0.18, N),
        (0.012, 0.35, 0.225, N),
        (0.06, 0.39, 0.262, N),
        (0.14, W, D, N),
        (0.4, W, D, N),
        (0.7, W, D, N),
        (0.92, W, D, N),
        (1.01, 0.375, 0.255, 2.9),
        (1.08, 0.3, 0.225, 2.4),
        (1.125, 0.21, 0.185, 2),
        (1.16, 0.16, 0.16, 2),
        (1.24, 0.15, 0.15, 2),
    ]
    body = turned("Bottle body", [(z, w, d, 0) for z, w, d, _ in rings], red, p, seg)
    for i, v in enumerate(body.data.vertices):
        a, n = (i % seg) * math.tau / seg, rings[i // seg][3]
        k = (abs(math.cos(a)) ** n + abs(math.sin(a)) ** n) ** (-1 / n)
        v.co.x *= k
        v.co.y *= k

    # the panel follows the body's curve, so it never floats or sinks
    v, f, R_, S = [(0, -D - 0.014, 0.56)], [], 8, 64
    for r in range(1, R_ + 1):
        for s in range(S):
            a = s * math.tau / S
            k = (abs(math.cos(a)) ** 5 + abs(math.sin(a)) ** 5) ** (-1 / 5) * r / R_
            x, z = 0.285 * k * math.cos(a), 0.56 + 0.34 * k * math.sin(a)
            v.append((x, -D * (1 - (abs(x) / W) ** N) ** (1 / N) - 0.014, z))
    f += [(0, 1 + s, 1 + (s + 1) % S) for s in range(S)]
    for r in range(R_ - 1):
        q = 1 + r * S
        f += [(q + s, q + S + s, q + S + (s + 1) % S, q + (s + 1) % S) for s in range(S)]
    me = bpy.data.meshes.new("Bottle panel")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("Bottle panel", me)
    bpy.context.collection.objects.link(o)
    fin(o, "Bottle panel", cream, p)
    t = o.modifiers.new("t", "SOLIDIFY")
    t.thickness = 0.03
    t.offset = -1

    q = empty("BOTTLE_cap_pivot", (0, 0, 1.13), root)
    cyl("Bottle cap", (0, 0, 0.1), 0.225, 0.2, white, q, bev=0.035)
    for i in range(20):
        a = i * math.tau / 20
        ball("Bottle cap rib", (0.222 * math.cos(a), 0.222 * math.sin(a), 0.095), (0.016, 0.016, 0.065), white, q, seg=12)
    turned(
        "Bottle nozzle",
        [(0.18, 0.15, 0.15, 0), (0.205, 0.14, 0.14, 0), (0.25, 0.1, 0.1, 0), (0.35, 0.066, 0.066, 0), (0.45, 0.048, 0.048, 0), (0.465, 0.042, 0.042, 0), (0.468, 0.03, 0.03, 0)],
        white,
        q,
    )
    cyl("Bottle opening", (0, 0, 0.467), 0.026, 0.006, dark, q, bev=0)
    empty("BOTTLE_tip", (0, 0, 0.47), q)
    return root


def doctor():
    """An 1830s country doctor. About 3 tall, faces -y, feet at z = 0.

    L and R are screen left and right, like driver_v2. His own right hand is on screen left, raised in a pinch.
    DOCTOR_hold sits between finger and thumb and is upright in the rest pose: parent a spoon or pill to it.
    Doctor_mouth_pivot: scale z 0.5 is the resting smile, 1 is open. Lids rest at -0.6; "close": {"doctor": 2.15} is a full blink.
    """
    sk, sk2 = mat("Doc skin", (0.86, 0.5, 0.35), 0.5), mat("Doc skin shade", (0.72, 0.36, 0.25), 0.55)
    hair = mat("Doc hair", (0.2, 0.15, 0.115), 0.7)
    coat, velvet = mat("Doc coat", (0.02, 0.16, 0.12), 0.7), mat("Doc lapel", (0.01, 0.085, 0.065), 0.85)
    must, fawn = mat("Doc waistcoat", (0.85, 0.5, 0.12), 0.6), mat("Doc trousers", (0.5, 0.42, 0.33), 0.85)
    wh, linen = mat("Doc eye", (0.96, 0.96, 0.94), 0.15), mat("Doc linen", (0.95, 0.93, 0.86), 0.75)
    bk, gold = mat("Doc black", (0.015, 0.012, 0.012), 0.25), mat("Doc gold", (0.95, 0.62, 0.18), 0.22, 1)
    mo, tn = mat("Doc mouth", (0.25, 0.01, 0.02), 0.5), mat("Doc tongue", (0.9, 0.25, 0.25), 0.4)

    root = empty("DOCTOR_root", (0, 0, 0))

    # ---- legs and shoes
    for s in (-1, 1):
        g = empty(f"DOCTOR_leg_{'L' if s < 0 else 'R'}_pivot", (s * 0.17, 0, 0.95), root)
        ball("Hip joint", (0, 0, -0.02), (0.18, 0.2, 0.16), fawn, g)
        cyl("Trouser leg", (0, 0, -0.4), 0.145, 0.76, fawn, g, bev=0.03, r2=0.175)
        ball("Shoe", (0, -0.09, -0.85), (0.15, 0.25, 0.115), bk, g)
        c = cyl("Shoe sole", (0, -0.08, -0.925), 0.145, 0.05, bk, g, bev=0.015)
        c.scale = (1, 1.68, 1)

    # ---- body: waistcoat inside an open frock coat
    p = empty("DOCTOR_body_pivot", (0, 0, 0.95), root)
    # z above the ground, half width, half depth, y shift, half opening at the front in degrees
    rings = [
        (0.5, 0.5, 0.42, 0.03, 34), (0.54, 0.505, 0.425, 0.03, 33), (0.75, 0.465, 0.385, 0.02, 28), (0.98, 0.405, 0.335, 0.01, 22), (1.12, 0.37, 0.305, 0, 19),
        (1.25, 0.38, 0.31, 0, 22), (1.45, 0.405, 0.315, 0, 29), (1.65, 0.4, 0.295, 0, 34), (1.8, 0.345, 0.245, 0, 38), (1.9, 0.25, 0.19, 0, 45), (1.97, 0.18, 0.15, 0, 50),
    ]  # fmt: skip

    def at(z):
        for a, b in zip(rings, rings[1:]):
            if z <= b[0]:
                k = (z - a[0]) / (b[0] - a[0])
                return [u + (v - u) * k for u, v in zip(a, b)]
        return rings[-1]

    def on(z, deg, out=0.0):
        """A point on the coat: degrees round from the middle of the chest, + is screen right."""
        _, rx, ry, y, _ = at(z)
        return (math.sin(R(deg)) * (rx + out), -math.cos(R(deg)) * (ry + out) + y, z - 0.95)

    def cloth(n, rows, m, out, th, seg):
        """rows: (z, from degrees, to degrees)."""
        me = bpy.data.meshes.new(n)
        v = [on(z, a + (b - a) * i / seg, out) for z, a, b in rows for i in range(seg + 1)]
        w = seg + 1
        me.from_pydata(v, [], [(i * w + j, i * w + j + 1, i * w + w + j + 1, i * w + w + j) for i in range(len(rows) - 1) for j in range(seg)])
        o = bpy.data.objects.new(n, me)
        bpy.context.collection.objects.link(o)
        t = o.modifiers.new("t", "SOLIDIFY")
        t.thickness, t.offset = th, 0
        u = o.modifiers.new("s", "SUBSURF")
        u.levels = u.render_levels = 1
        return fin(o, n, m, p)

    turned("Hips", [(-0.06, 0.24, 0.2, 0), (-0.03, 0.31, 0.25, 0), (0.06, 0.33, 0.27, 0), (0.12, 0.33, 0.27, 0)], fawn, p)
    turned("Waistcoat", [(0.0, 0.34, 0.28, 0), (0.02, 0.36, 0.3, 0)] + [(z - 0.95, rx - 0.028, ry - 0.022, y) for z, rx, ry, y, _ in rings[4:-1]] + [(1.0, 0.12, 0.1, 0)], must, p)
    cloth("Frock coat", [(z, g, 360 - g) for z, _, _, _, g in rings], coat, 0, 0.035, 56)
    for s in (-1, 1):
        for n, wide in (
            ("Lapel", [(1.2, 1), (1.3, 9), (1.45, 17), (1.6, 27), (1.655, 33), (1.665, 20)]),
            ("Coat collar", [(1.68, 14), (1.69, 27), (1.76, 30), (1.85, 34), (1.93, 40), (1.985, 44)]),
        ):
            cloth(n, [(z, s * (at(z)[4] - 2), s * (at(z)[4] + w)) for z, w in wide], velvet, 0.03, 0.03, 6)
        for z, d in ((1.13, 30), (1.3, 38)):
            ball("Coat button", on(z, s * d, 0.022), (0.03, 0.022, 0.03), gold, p, (0, 0, R(s * d)), 20)
    taper("Collar roll", [on(1.93, d, 0.02) for d in (75, 110, 145, 180, 215, 250, 285)], [0.03, 0.045, 0.055, 0.06, 0.055, 0.045, 0.03], velvet, p)
    for z in (1.08, 1.21, 1.34, 1.47):
        ball("Waistcoat button", on(z, 0, -0.012), (0.022, 0.014, 0.022), gold, p, seg=20)
    taper("Watch chain", [on(1.21, 0, 0.0), on(1.15, 5, 0.002), on(1.12, 10, 0.002), on(1.15, 15, 0.002), on(1.18, 20, 0.0)], [0.009] * 5, gold, p)

    # ---- shirt collar and cravat
    cyl("Neck", (0, 0, 1.02), 0.13, 0.22, sk, p, bev=0)
    ball("Shirt front", (0, -0.13, 0.83), (0.12, 0.11, 0.14), linen, p)
    for i in range(3):
        tor("Cravat wrap", (0, -0.015, 0.965 + i * 0.04), 0.15, 0.035, linen, p, (R(5 - i * 4), 0, 0), (1.05, 1, 1))
    for s in (-1, 1):
        ball("Cravat bow", (s * 0.095, -0.245, 0.905), (0.09, 0.045, 0.06), linen, p, (0, R(s * -12), R(s * 14)))
        taper("Cravat tail", [(s * 0.01, -0.25, 0.9), (s * 0.03, -0.285, 0.82), (s * 0.055, -0.3, 0.74), (s * 0.065, -0.3, 0.68)], [0.025, 0.04, 0.045, 0.03], linen, p)
    ball("Cravat knot", (0, -0.275, 0.905), (0.042, 0.04, 0.046), linen, p)

    # ---- arms: shoulder, elbow, wrist. Each limb runs along its own +z, palm towards -y
    def facing(along, back):
        z = Vector(along).normalized()
        x = Vector(back).cross(z).normalized()
        return Matrix((x, z.cross(x), z)).transposed()

    pose = {
        "L": (facing((-0.52, -0.12, -0.85), (0, 1, 0)), facing((-0.26, -0.38, 0.9), (0, 1, 0)), facing((-0.12, -0.25, 0.95), (0.25, 1, 0))),
        "R": (facing((0.4, 0.05, -0.92), (0, 1, 0)), facing((0.1, -0.32, -0.94), (0, 1, 0)), facing((0.02, -0.25, -0.97), (1, 0.35, 0))),
    }
    for s in (-1, 1):
        side, t = ("L", 1) if s < 0 else ("R", -1)  # t: which way the thumb points
        A, F, H = pose[side]
        a = empty(f"DOCTOR_arm_{side}_pivot", (s * 0.345, 0, 0.77), p, A.to_euler())
        ball("Shoulder", (0, 0, 0.02), (0.15, 0.15, 0.155), coat, a)
        cyl("Upper sleeve", (0, 0, 0.2), 0.135, 0.38, coat, a, bev=0, r2=0.108)
        e = empty(f"Doctor_elbow_{side}_pivot", (0, 0, 0.39), a, (A.transposed() @ F).to_euler())
        ball("Elbow", (0, 0, 0), 0.109, coat, e)
        cyl("Lower sleeve", (0, 0, 0.14), 0.106, 0.28, coat, e, bev=0, r2=0.098)
        cyl("Coat cuff", (0, 0, 0.255), 0.112, 0.1, velvet, e, bev=0.015, r2=0.118)
        cyl("Shirt cuff", (0, 0, 0.315), 0.092, 0.05, linen, e, bev=0.012)
        w = empty(f"Doctor_hand_{side}_pivot", (0, 0, 0.33), e, (F.transposed() @ H).to_euler())
        cyl("Wrist", (0, 0, 0.03), 0.06, 0.1, sk, w, bev=0)
        ball("Palm", (0, 0, 0.12), (0.108, 0.07, 0.108), sk, w)
        if side == "L":  # pinching
            taper("Thumb", [(t * 0.06, -0.01, 0.07), (t * 0.15, -0.05, 0.11), (t * 0.15, -0.13, 0.17), (t * 0.08, -0.16, 0.198)], [0.04, 0.042, 0.04, 0.028], sk, w)
            taper("Finger", [(t * 0.06, 0, 0.17), (t * 0.075, -0.015, 0.31), (t * 0.08, -0.11, 0.33), (t * 0.078, -0.165, 0.232)], [0.038, 0.038, 0.038, 0.028], sk, w)
            for x, ln in ((-0.012, 0.31), (-0.078, 0.28)):
                taper("Finger", [(t * x, 0, 0.17), (t * x * 1.1, -0.01, ln), (t * x * 1.1, -0.11, ln), (t * x, -0.125, 0.18), (t * x, -0.09, 0.15)], [0.038, 0.038, 0.037, 0.034, 0.02], sk, w)
            empty("DOCTOR_hold", (t * 0.08, -0.172, 0.215), w, H.transposed().to_euler())
        else:
            for x, ln in ((0.066, 0.13), (0, 0.15), (-0.066, 0.125)):
                taper("Finger", [(t * x, 0, 0.17), (t * x * 1.1, -0.01, 0.17 + ln * 0.6), (t * x * 1.1, -0.045, 0.17 + ln), (t * x * 1.05, -0.06, 0.185 + ln)], [0.038, 0.038, 0.034, 0.014], sk, w)
            taper("Thumb", [(t * 0.06, -0.01, 0.07), (t * 0.13, -0.03, 0.11), (t * 0.15, -0.045, 0.18), (t * 0.148, -0.05, 0.2)], [0.04, 0.04, 0.034, 0.014], sk, w)

    # ---- head
    h = empty("DOCTOR_head_pivot", (0, -0.02, 1.08), p)
    ball("Head", (0, 0, 0.44), (0.42, 0.395, 0.47), sk, h, seg=64)
    ball("Jaw", (0, -0.045, 0.22), (0.34, 0.325, 0.25), sk, h, seg=64)
    ball("Hair back", (0, 0.13, 0.5), (0.435, 0.335, 0.43), hair, h, seg=64)
    ball("Hair top", (0, 0.07, 0.72), (0.4, 0.34, 0.24), hair, h, seg=64)
    # swept up and over from a parting on screen right
    for i in range(6):
        x = 0.17 - i * 0.09
        taper("Hair lock", [(0.2, 0.0, 0.88), (x + 0.03, -0.18, 0.93 - abs(x) * 0.1), (x - 0.06, -0.29, 0.86 - abs(x) * 0.3), (x - 0.13, -0.24, 0.77 - abs(x - 0.05) * 0.4)], [0.05, 0.085, 0.07, 0.015], hair, h)
    for s in (-1, 1):
        k = 0 if s < 0 else 1
        ball("Ear", (s * 0.415, 0.0, 0.4), (0.06, 0.085, 0.11), sk, h)
        ball("Ear inner", (s * 0.44, -0.03, 0.4), (0.035, 0.05, 0.07), sk2, h)
        # hair brushed forward at the temples
        for q in range(3):
            taper("Temple tuft", [(s * 0.33, 0.12, 0.76 - q * 0.06), (s * 0.385, 0.0, 0.74 - q * 0.07), (s * 0.375, -0.12, 0.69 - q * 0.075), (s * 0.35, -0.2, 0.64 - q * 0.07)], [0.06, 0.075, 0.055, 0.01], hair, h)
        # side whiskers: down in front of the ear, widest on the cheek
        taper("Whisker", [(s * 0.36, -0.1, 0.62), (s * 0.405, -0.11, 0.44), (s * 0.385, -0.15, 0.28), (s * 0.32, -0.225, 0.18), (s * 0.25, -0.285, 0.165)], [0.02, 0.055, 0.08, 0.075, 0.015], hair, h)
        taper("Whisker", [(s * 0.37, -0.06, 0.5), (s * 0.415, -0.08, 0.27), (s * 0.37, -0.13, 0.13), (s * 0.31, -0.19, 0.09)], [0.015, 0.07, 0.07, 0.012], hair, h)
        c, r = Vector((s * 0.15, -0.315, 0.48)), 0.12
        ball("Eye", c, r, wh, h)
        ball(f"Doctor_pupil{k}", c + Vector((-s * 0.008, -r * 0.96, 0)), (0.046, 0.046, 0.008), bk, h, (R(90), 0, 0))
        lid = empty(f"Doctor_lid{k}_pivot", c, h, (-0.6, 0, 0))
        hemi(f"Eyelid{k}", (0, 0, 0), r * 1.1, sk2, lid, (0, 0, 0), 0.02)
        b = empty(f"Doctor_brow{k}_pivot", (s * 0.16, -0.375, 0.685), h)
        taper("Brow", [(-s * 0.1, -0.015, -0.01), (-s * 0.035, -0.02, 0.022), (s * 0.05, 0.0, 0.02), (s * 0.12, 0.045, -0.02)], [0.028, 0.04, 0.034, 0.01], hair, b)
        # small round glasses
        tor("Glasses rim", (s * 0.15, -0.43, 0.475), 0.138, 0.013, gold, h, (R(90), 0, 0))
        taper("Glasses arm", [(s * 0.287, -0.43, 0.49), (s * 0.35, -0.38, 0.49), (s * 0.42, -0.2, 0.485), (s * 0.435, -0.03, 0.47)], [0.012] * 4, gold, h)
        ball("Cheek", (s * 0.215, -0.25, 0.27), (0.125, 0.082, 0.1), sk, h)
        ball("Nostril side", (s * 0.055, -0.415, 0.325), (0.042, 0.045, 0.036), sk, h)
    ball("Nose", (0, -0.435, 0.35), (0.07, 0.085, 0.068), sk, h)
    taper("Smile line", [(-0.185, -0.285, 0.262), (-0.15, -0.325, 0.232), (-0.08, -0.36, 0.224), (0.08, -0.36, 0.224), (0.15, -0.325, 0.232), (0.185, -0.285, 0.262)], [0.008, 0.013, 0.015, 0.015, 0.013, 0.008], sk2, h)
    # a D-shaped smile, flat side up, hanging from a hinge inside the head
    j = empty("Doctor_mouth_pivot", (0, -0.15, 0.225), h)
    hemi("Mouth", (0, -0.13, 0), (0.145, 0.12, 0.13), mo, j, (0, R(180), 0), 0)
    ball("Tongue", (0, -0.185, -0.085), (0.07, 0.05, 0.035), tn, j)
    ball("Teeth", (0, -0.165, -0.012), (0.098, 0.082, 0.022), linen, j)
    j.scale = (1, 1, 0.5)
    return root


def patient():
    """An 1830s townsman with a round belly. About 2.8 tall, faces -y, feet at z = 0.

    L and R are screen left and right, like the doctor. Every limb hangs along its own -z, so x swings it: minus is forwards.
    Bend knees with plus x (0 to 2), elbows with minus x (0 to -2). PATIENT_body_pivot: plus x bends him forwards from the waist.
    Lids rest at -0.6, wide open is -1.5. Patient_mouth_pivot: scale z 0.4 is the resting grimace, 1 is open.
    "close": {"patient": 2.15} is a full blink.
    Holding his belly (radians): body x 0.45, head x -0.2, lids -0.2;
      arm_L (0.53, 1.13, 1.47), elbow_L x -1.44, hand_L (-0.6, -0.25, 0); arm_R (0.39, -0.93, -1.47), elbow_R x -1.14, hand_R (-0.6, 0.25, 0).
    Mid-sprint: body x 0.25; one leg x -1.1, knee 1.3; other leg x 0.6, knee 1.2; arms x 0.8 and -0.9 (y 0.35 L, -0.35 R), elbows -1.5.
    """
    sk, sk2 = mat("Pat skin", (0.9, 0.52, 0.37), 0.5), mat("Pat skin shade", (0.76, 0.35, 0.25), 0.55)
    hair = mat("Pat hair", (0.62, 0.17, 0.03), 0.7)
    shirt, seam = mat("Pat shirt", (0.88, 0.8, 0.64), 0.8), mat("Pat shirt seam", (0.7, 0.58, 0.4), 0.8)
    tr, tr2 = mat("Pat trousers", (0.07, 0.1, 0.24), 0.85), mat("Pat trousers seam", (0.04, 0.06, 0.15), 0.85)
    strap, boot = mat("Pat suspenders", (0.6, 0.06, 0.035), 0.6), mat("Pat boot", (0.17, 0.065, 0.03), 0.4)
    wh, bk = mat("Pat eye", (0.96, 0.96, 0.94), 0.15), mat("Pat black", (0.015, 0.012, 0.012), 0.25)
    gold = mat("Pat button", (0.9, 0.6, 0.2), 0.3, 1)
    mo, tn, tt = mat("Pat mouth", (0.25, 0.01, 0.02), 0.5), mat("Pat tongue", (0.9, 0.25, 0.25), 0.4), mat("Pat teeth", (0.95, 0.93, 0.86), 0.4)

    root = empty("PATIENT_root", (0, 0, 0))

    # ---- legs: hip, knee, ankle
    ball("Seat", (0, 0.01, 0.86), (0.36, 0.3, 0.2), tr, root)
    for s in (-1, 1):
        side = "L" if s < 0 else "R"
        g = empty(f"PATIENT_leg_{side}_pivot", (s * 0.18, 0, 0.82), root)
        ball("Hip joint", (0, 0, 0), (0.178, 0.2, 0.17), tr, g)
        cyl("Thigh", (0, 0, -0.18), 0.142, 0.36, tr, g, bev=0, r2=0.174)
        k = empty(f"Patient_knee_{side}_pivot", (0, 0, -0.36), g)
        ball("Knee", (0, 0, 0), 0.143, tr, k)
        cyl("Shin", (0, 0, -0.11), 0.138, 0.22, tr, k, bev=0, r2=0.142)
        tor("Trouser cuff", (0, 0, -0.215), 0.128, 0.03, tr2, k)
        cyl("Boot leg", (0, 0, -0.27), 0.1, 0.14, boot, k, bev=0.01)
        f = empty(f"Patient_foot_{side}_pivot", (0, 0, -0.32), k)
        ball("Ankle", (0, 0, 0), 0.105, boot, f)
        ball("Boot", (0, -0.08, -0.05), (0.135, 0.225, 0.1), boot, f)
        c = cyl("Boot sole", (0, -0.075, -0.115), 0.132, 0.05, bk, f, bev=0.015)
        c.scale = (1, 1.66, 1)

    # ---- body: baggy shirt tucked into high trousers
    W = 0.92
    p = empty("PATIENT_body_pivot", (0, 0, W), root)
    # z above the ground, half width, half depth, y shift
    rings = [
        (0.95, 0.385, 0.325, -0.005), (1.03, 0.425, 0.375, -0.03), (1.15, 0.45, 0.42, -0.055), (1.28, 0.435, 0.4, -0.05), (1.43, 0.4, 0.335, -0.02),
        (1.58, 0.365, 0.27, 0), (1.69, 0.3, 0.215, 0), (1.77, 0.2, 0.16, 0), (1.82, 0.13, 0.12, 0),
    ]  # fmt: skip

    def at(z):
        for a, b in zip(rings, rings[1:]):
            if z <= b[0]:
                k = max(0, (z - a[0]) / (b[0] - a[0]))
                return [u + (v - u) * k for u, v in zip(a, b)]
        return rings[-1]

    def on(z, x, out=0.0, back=False):
        """A point on the front (or back) of the shirt."""
        _, rx, ry, y = at(z - out * 0.6)
        d = math.sqrt(max(0, 1 - (x / (rx + out)) ** 2)) * (ry + out)
        return (x, y + (d if back else -d), z - W)

    turned("Shirt", [(z - W, rx, ry, y) for z, rx, ry, y in rings], shirt, p, 48)
    turned("Trouser top", [(-0.13, 0.25, 0.2, 0.01), (-0.08, 0.34, 0.285, 0.005), (0.0, 0.385, 0.33, 0), (0.08, 0.425, 0.375, -0.022), (0.15, 0.452, 0.41, -0.04), (0.16, 0.44, 0.4, -0.04)], tr, p, 48)
    turned("Waistband", [(0.1, 0.44, 0.392, -0.032), (0.105, 0.455, 0.408, -0.032), (0.17, 0.472, 0.432, -0.046), (0.175, 0.455, 0.415, -0.046)], tr2, p, 48)
    taper("Placket", [on(z, 0, 0.003) for z in (1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.68)], [0.022] * 7, seam, p)
    for z in (1.2, 1.33, 1.46):
        ball("Shirt button", on(z, 0, 0.022), (0.022, 0.014, 0.022), wh, p, seg=20)

    # suspenders: up the front, over the shoulder, down the back
    for s in (-1, 1):
        n, cols, v = 14, 5, []
        for j in range(cols):
            x, out = 0.205 + 0.075 * (j / (cols - 1) - 0.5), 0.016
            top = next(z / 1000 for z in range(1100, 1900) if at(z / 1000 - out * 0.6)[1] + out <= x)
            z = [top - (top - 1.06) * (1 - i / n) ** 2 for i in range(n + 1)]
            v.append([on(q, s * x, out) for q in z] + [on(q, s * x, out, True) for q in reversed(z[:-1])])
        rows = len(v[0])
        me = bpy.data.meshes.new("Suspender")
        me.from_pydata([v[j][i] for i in range(rows) for j in range(cols)], [], [(i * cols + j, i * cols + j + 1, i * cols + cols + j + 1, i * cols + cols + j) for i in range(rows - 1) for j in range(cols - 1)])
        o = bpy.data.objects.new("Suspender", me)
        bpy.context.collection.objects.link(o)
        t = o.modifiers.new("t", "SOLIDIFY")
        t.thickness, t.offset = 0.024, 0
        u = o.modifiers.new("s", "SUBSURF")
        u.levels = u.render_levels = 1
        fin(o, "Suspender", strap, p)
        for dx in (-0.03, 0.03):
            ball("Suspender button", on(1.06, s * (0.205 + dx), 0.045), (0.02, 0.014, 0.02), gold, p, seg=20)

    # open collar
    cyl("Neck", (0, 0, 0.9), 0.125, 0.2, sk, p, bev=0)
    ball("Bare chest", (0, -0.1, 0.81), (0.085, 0.09, 0.09), sk, p)
    for s in (-1, 1):
        taper("Collar", [(-s * 0.03, 0.15, 0.92), (s * 0.12, 0.11, 0.92), (s * 0.165, 0.0, 0.9), (s * 0.135, -0.12, 0.85), (s * 0.085, -0.215, 0.755)], [0.045, 0.048, 0.05, 0.05, 0.018], shirt, p)

    # ---- arms: shoulder, elbow, hand. Palms face the body, thumbs forwards
    for s in (-1, 1):
        side = "L" if s < 0 else "R"
        a = empty(f"PATIENT_arm_{side}_pivot", (s * 0.35, 0, 0.67), p, (0, R(-s * 24), 0))
        ball("Shoulder", (0, 0, 0), (0.135, 0.14, 0.14), shirt, a)
        cyl("Sleeve", (0, 0, -0.16), 0.13, 0.32, shirt, a, bev=0.01, r2=0.128)
        tor("Rolled sleeve", (0, 0, -0.3), 0.108, 0.036, seam, a)
        e = empty(f"Patient_elbow_{side}_pivot", (0, 0, -0.37), a, (R(-18), 0, 0))
        ball("Elbow", (0, 0, 0), 0.083, sk, e)
        cyl("Upper arm", (0, 0, -0.33), 0.082, 0.1, sk, a, bev=0)
        cyl("Forearm", (0, 0, -0.16), 0.066, 0.32, sk, e, bev=0, r2=0.082)
        w = empty(f"Patient_hand_{side}_pivot", (0, 0, -0.33), e)

        def at_hand(u, v, l):
            """u: towards the thumb, v: towards the palm, l: along the hand."""
            return (-s * v, -u, -l)

        ball("Wrist", (0, 0, 0), 0.067, sk, w)
        ball("Palm", at_hand(0, 0, 0.09), (0.068, 0.108, 0.108), sk, w)
        for x, ln in ((0.066, 0.13), (0, 0.15), (-0.066, 0.125)):
            taper("Finger", [at_hand(*q) for q in ((x, 0, 0.13), (x * 1.1, 0.01, 0.13 + ln * 0.6), (x * 1.1, 0.045, 0.13 + ln), (x * 1.05, 0.06, 0.145 + ln))], [0.039, 0.039, 0.035, 0.014], sk, w)
        taper("Thumb", [at_hand(*q) for q in ((0.06, 0.01, 0.04), (0.13, 0.03, 0.08), (0.15, 0.045, 0.15), (0.148, 0.05, 0.17))], [0.04, 0.04, 0.034, 0.014], sk, w)

    # ---- head: round, with a mop of hair standing up
    h = empty("PATIENT_head_pivot", (0, -0.02, 0.92), p)
    ball("Head", (0, 0, 0.4), (0.425, 0.39, 0.42), sk, h, seg=64)
    ball("Jaw", (0, -0.04, 0.23), (0.385, 0.34, 0.24), sk, h, seg=64)
    ball("Hair back", (0, 0.13, 0.46), (0.44, 0.33, 0.39), hair, h, seg=64)
    ball("Hair top", (0, 0.07, 0.65), (0.39, 0.33, 0.2), hair, h, seg=64)
    # spikes: (sideways, forwards) lean of each lock, and its length
    for x, y, ln in (
        (-0.34, -0.12, 0.2), (-0.2, -0.24, 0.24), (-0.05, -0.27, 0.2), (0.12, -0.26, 0.26), (0.28, -0.19, 0.2), (0.37, -0.02, 0.24),
        (-0.38, 0.05, 0.24), (-0.22, -0.03, 0.27), (0.02, -0.06, 0.31), (0.22, 0.0, 0.25), (-0.1, 0.17, 0.25), (0.14, 0.2, 0.25),
        (-0.3, 0.24, 0.22), (0.32, 0.22, 0.22), (0.0, 0.33, 0.2),
    ):  # fmt: skip
        z = 0.63 + 0.2 * math.sqrt(max(0, 1 - (x / 0.42) ** 2 - ((y - 0.05) / 0.36) ** 2))
        d = Vector((x * 1.5, y * 0.9, 0.42)).normalized()
        b = Vector((x, y, z)) - d * 0.09
        bend = Vector((0.07 if x > -0.1 else -0.07, -0.05, -0.02))
        taper("Hair lock", [b, b + d * (0.09 + ln * 0.35), b + d * (0.09 + ln * 0.75) + bend * 0.5, b + d * (0.09 + ln) + bend * 1.2], [0.1, 0.095, 0.055, 0.006], hair, h)
    # fringe falling on the forehead
    for x, x1, z1 in ((-0.27, -0.34, 0.6), (-0.13, -0.21, 0.65), (0.03, -0.05, 0.655), (0.17, 0.12, 0.665), (0.28, 0.32, 0.6)):
        y1 = -0.4 * math.sqrt(max(0, 1 - (x1 / 0.44) ** 2 - ((z1 - 0.4) / 0.44) ** 2)) - 0.02
        taper("Fringe", [(x * 0.8, -0.1, 0.82), (x, -0.25, 0.8), ((x + x1) / 2, y1 - 0.02, (0.76 + z1) / 2), (x1, y1, z1)], [0.05, 0.085, 0.06, 0.008], hair, h)
    for s in (-1, 1):
        k = 0 if s < 0 else 1
        ball("Ear", (s * 0.44, 0.0, 0.36), (0.075, 0.09, 0.12), sk, h, (0, R(s * 12), 0))
        ball("Ear inner", (s * 0.468, -0.035, 0.36), (0.042, 0.055, 0.076), sk2, h, (0, R(s * 12), 0))
        taper("Sideburn", [(s * 0.39, -0.02, 0.62), (s * 0.415, -0.06, 0.48), (s * 0.408, -0.09, 0.36), (s * 0.395, -0.1, 0.3)], [0.05, 0.05, 0.035, 0.006], hair, h)
        c, r = Vector((s * 0.15, -0.3, 0.43)), 0.13
        ball("Eye", c, r, wh, h)
        ball(f"Patient_pupil{k}", c + Vector((-s * 0.008, -r * 0.965, 0)), (0.042, 0.042, 0.008), bk, h, (R(90), 0, 0))
        lid = empty(f"Patient_lid{k}_pivot", c, h, (-0.6, 0, 0))
        hemi(f"Eyelid{k}", (0, 0, 0), r * 1.1, sk2, lid, (0, 0, 0), 0.02)
        # worried: inner ends up
        b = empty(f"Patient_brow{k}_pivot", (s * 0.165, -0.385, 0.625), h, (0, R(s * 16), 0))
        taper("Brow", [(-s * 0.09, -0.012, -0.006), (-s * 0.03, -0.02, 0.012), (s * 0.04, 0.0, 0.01), (s * 0.105, 0.045, -0.012)], [0.026, 0.036, 0.031, 0.01], hair, b)
        ball("Cheek", (s * 0.235, -0.235, 0.24), (0.135, 0.11, 0.11), sk, h)
        for x, z in ((0.235, 0.285), (0.285, 0.265), (0.25, 0.235)):
            ball("Freckle", (s * x, -0.335 + (x - 0.235) * 0.45, z), (0.012, 0.012, 0.012), sk2, h, seg=12)
    ball("Nose", (0, -0.42, 0.33), (0.1, 0.1, 0.085), sk, h)
    # an oval mouth hanging from a hinge inside the head
    j = empty("Patient_mouth_pivot", (0, -0.14, 0.215), h)
    ball("Mouth", (0, -0.175, -0.07), (0.125, 0.08, 0.095), mo, j)
    ball("Tongue", (0, -0.225, -0.115), (0.07, 0.035, 0.035), tn, j)
    ball("Teeth", (0, -0.222, -0.012), (0.085, 0.03, 0.024), tt, j)
    tor("Lip", (0, -0.205, -0.07), 0.112, 0.015, sk2, j, (R(84), 0, 0), (1.05, 0.86, 1))
    j.scale = (1, 1, 0.4)
    return root


def clinic():
    """An 1830s Ohio doctor's room. The camera looks along +y; people stand near y = 0, floor at z = 0.

    The back wall's face is y = 5.5. The door (x 1.65 to 3.35, z 0 to 3.6) is a real opening with a garden behind it.
    CLINIC_door_pivot is the hinge on the right: rotation z 0 is shut, about -100 degrees is wide open. It swings outwards,
    away from the camera, so it never hits anyone in the room.
    There is no ceiling and there are no side walls, so the sun reaches the people. In 9:16 their absence is out of frame.
    """
    random.seed(12)
    walls = [mat(f"Clinic wall {i}", c, 0.8) for i, c in enumerate([(0.5, 0.345, 0.225), (0.48, 0.325, 0.21), (0.52, 0.36, 0.24)])]
    floors = [mat(f"Clinic floor {i}", c, 0.6) for i, c in enumerate([(0.3, 0.155, 0.075), (0.27, 0.135, 0.065), (0.33, 0.175, 0.085)])]
    beam, wood = mat("Clinic beam", (0.2, 0.095, 0.045), 0.7), mat("Clinic furniture", (0.33, 0.14, 0.055), 0.45, coat=0.3)
    blue, blue2 = mat("Clinic door", (0.12, 0.26, 0.34), 0.5, coat=0.2), mat("Clinic door rail", (0.085, 0.2, 0.27), 0.5, coat=0.2)
    iron, brass = mat("Clinic iron", (0.03, 0.03, 0.035), 0.4, 0.6), mat("Clinic brass", (0.9, 0.58, 0.18), 0.25, 1)
    glow = mat("Clinic lamp glass", (1, 0.72, 0.36), 0.2, coat=0.6, emit=0.7)
    cork, cream = mat("Clinic cork", (0.58, 0.36, 0.18), 0.85), mat("Clinic china", (0.9, 0.85, 0.74), 0.3, coat=0.5)
    glass = [
        mat(f"Clinic glass {i}", c, 0.1, coat=1)
        for i, c in enumerate([(0.07, 0.25, 0.42), (0.12, 0.34, 0.2), (0.5, 0.2, 0.035), (0.6, 0.76, 0.74)])
    ]
    root = empty("CLINIC_root", (0, 0, 0))

    # ---- floor: boards running away from the camera
    parts = []
    for i in range(-13, 14):
        y = -12 - random.uniform(0, 3)
        while y < 5.5:
            e = min(y + random.uniform(4, 6), 5.8)
            if 5.8 - e < 1.2:
                e = 5.8
            parts.append(box("Floorboard", (i * 0.6, (y + e) / 2, -0.06), (0.595, e - y - 0.006, 0.12), random.choice(floors), bev=0.012))
            y = e
    fuse("Clinic floor", parts, root)

    # ---- back wall: boards 0.4 high, so the holes for door and window fall on the joins
    holes = [(1.65, 3.35, 0, 3.6), (-0.8, 0.8, 3.6, 5.2)]
    parts = []
    for k in range(26):
        z, x = k * 0.4, -8
        cuts = [(a, b) for a, b, lo, hi in holes if lo - 0.01 < z < hi - 0.01]
        for a, b in cuts + [(8, 8)]:
            parts.append(box("Wall board", ((x + a) / 2, 3.65, z + 0.2), (a - x, 0.3, 0.4), walls[(k * 2 + k // 3) % 3], bev=0.014))
            x = b
    fuse("Clinic wall", parts, root)

    # ---- timbers, door frame and window frame
    parts = [
        box("Beam", (0, 3.38, 6.3), (16, 0.5, 0.42), beam, bev=0.05),
        box("Skirting A", (-3.29, 3.46, 0.16), (9.42, 0.12, 0.32), beam, bev=0.025),
        box("Skirting B", (5.78, 3.46, 0.16), (4.44, 0.12, 0.32), beam, bev=0.025),
    ]
    for x in (-4.5, 4.5):
        parts.append(box("Post", (x, 3.42, 5), (0.36, 0.36, 10), beam, bev=0.05))
    for x in (1.54, 3.46):
        parts.append(box("Door post", (x, 3.46, 1.8), (0.22, 0.2, 3.6), beam, bev=0.03))
    parts.append(box("Door head", (2.5, 3.45, 3.73), (2.3, 0.24, 0.26), beam, bev=0.04))
    for x in (-0.87, 0.87):
        parts.append(box("Window side", (x, 3.46, 4.4), (0.18, 0.18, 1.6), beam, bev=0.03))
    parts += [
        box("Window head", (0, 3.45, 5.28), (2.06, 0.22, 0.2), beam, bev=0.035),
        box("Window sill", (0, 3.38, 3.54), (2.2, 0.42, 0.14), beam, bev=0.035),
        box("Window bar", (0, 3.62, 4.4), (0.08, 0.08, 1.6), beam, bev=0.015),
        box("Window bar", (0, 3.62, 4.4), (1.6, 0.08, 0.08), beam, bev=0.015),
    ]
    fuse("Clinic timbers", parts, root)

    # ---- door, hinged on the right at the outer face of the wall
    d = empty("CLINIC_door_pivot", (3.35, 3.8, 0), root)
    parts = []
    for i in range(4):
        parts.append(box("Door plank", (1.86 + i * 0.4267, 3.75, 1.8), (0.42, 0.09, 3.58), blue, bev=0.018))
    parts.append(box("Door back", (2.5, 3.77, 1.8), (1.69, 0.05, 3.585), blue2, bev=0))
    for z in (0.55, 1.8, 3.05):
        parts.append(box("Door rail", (2.5, 3.68, z), (1.56, 0.07, 0.3), blue2, bev=0.02))
    for z in (0.55, 3.05):
        parts.append(box("Hinge strap", (2.92, 3.64, z), (0.78, 0.025, 0.1), iron, bev=0.01))
        parts.append(ball("Hinge end", (2.52, 3.64, z), (0.085, 0.018, 0.085), iron, seg=20))
        for x in (2.7, 2.95, 3.2):
            parts.append(ball("Nail", (x, 3.625, z), (0.025, 0.018, 0.025), iron, seg=12))
    parts.append(cyl("Knob plate", (1.88, 3.635, 1.8), 0.1, 0.03, brass, rot=(R(90), 0, 0), bev=0.01))
    parts.append(cyl("Knob stem", (1.88, 3.59, 1.8), 0.035, 0.1, brass, rot=(R(90), 0, 0), bev=0))
    parts.append(ball("Knob", (1.88, 3.53, 1.8), (0.085, 0.07, 0.085), brass, seg=24))
    fuse("Clinic door", parts, d)

    # ---- shelves with plain bottles and jars
    parts = []
    for z in (3.6, 4.6):
        parts.append(box("Shelf", (-2.5, 3.28, z - 0.05), (2.1, 0.5, 0.1), wood, bev=0.025))
    for x in (-3.5, -1.5):
        parts.append(box("Shelf side", (x, 3.28, 4.42), (0.1, 0.48, 2.0), wood, bev=0.025))
    fuse("Clinic shelf", parts, root)

    def vessel(kind, x, z, s, m):
        """Bottles are (height, radius) turned on a lathe, with a cork or a china lid."""
        if kind == "round":
            r, top = [(0, 0.15), (0.03, 0.18), (0.2, 0.2), (0.34, 0.16), (0.41, 0.07), (0.53, 0.062), (0.55, 0.085), (0.58, 0.085)], 0.6
        elif kind == "tall":
            r, top = [(0, 0.1), (0.02, 0.125), (0.4, 0.125), (0.47, 0.105), (0.53, 0.055), (0.65, 0.05), (0.67, 0.07), (0.7, 0.07)], 0.72
        else:
            r, top = [(0, 0.15), (0.02, 0.175), (0.4, 0.175), (0.44, 0.15), (0.47, 0.15)], 0.49
        o = turned("Vessel", [(h, w, w, 0) for h, w in r], m, None, 24)
        o.location, o.scale = (x, 3.27, z), (s, s, s)
        if kind == "jar":
            lid = [cyl("Jar lid", (x, 3.27, z + top * s), 0.185 * s, 0.07 * s, cream, bev=0.02), ball("Jar lid knob", (x, 3.27, z + (top + 0.07) * s), 0.05 * s, cream, seg=16)]
        else:
            lid = [cyl("Cork", (x, 3.27, z + top * s), 0.045 * s, 0.1 * s, cork, bev=0.012, r2=0.055 * s)]
        return [o] + lid

    parts = []
    for z, row in (
        (3.6, [("jar", 0, 1.1), ("tall", 1, 0.95), ("round", 2, 1.0), ("jar", 3, 0.95), ("tall", 0, 1.05)]),
        (4.6, [("round", 1, 1.0), ("jar", 2, 1.0), ("tall", 3, 0.92), ("tall", 2, 0.8), ("round", 0, 0.95)]),
    ):
        for i, (kind, g, s) in enumerate(row):
            parts += vessel(kind, -3.27 + i * 0.385, z, s, glass[g])
    fuse("Clinic bottles", parts, root)

    # ---- small table on the left, with the oil lamp, a mortar and a closed book
    tx, ty = -2.72, 2.55
    parts = [box("Table top", (tx, ty, 1.3), (1.5, 0.95, 0.11), wood, bev=0.04), box("Table apron", (tx, ty, 1.15), (1.28, 0.75, 0.2), wood, bev=0.02)]
    for a in (-1, 1):
        for b in (-1, 1):
            parts.append(cyl("Table leg", (tx + a * 0.58, ty + b * 0.32, 0.6), 0.05, 1.2, wood, bev=0.01, r2=0.075))
    fuse("Clinic table", parts, root)
    t = 1.355
    lx = tx - 0.38
    base = turned("Lamp base", [(0, 0.2, 0.2, 0), (0.03, 0.21, 0.21, 0), (0.07, 0.1, 0.1, 0), (0.17, 0.055, 0.055, 0), (0.24, 0.13, 0.13, 0), (0.33, 0.17, 0.17, 0), (0.42, 0.12, 0.12, 0), (0.47, 0.1, 0.1, 0)], brass, None, 28)
    chim = turned("Lamp glass", [(0.46, 0.09, 0.09, 0), (0.55, 0.15, 0.15, 0), (0.66, 0.165, 0.165, 0), (0.78, 0.1, 0.1, 0), (0.98, 0.075, 0.075, 0), (1.0, 0.075, 0.075, 0)], glow, None, 28)
    base.location = chim.location = (lx, ty, t)
    parts = [base, chim, tor("Lamp ring", (lx, ty, t + 0.47), 0.105, 0.02, brass), cyl("Wick wheel", (lx + 0.14, ty, t + 0.42), 0.04, 0.02, brass, rot=(0, R(90), 0), bev=0.005)]
    fuse("Clinic lamp", parts, root)
    mx = tx + 0.42
    bowl = turned("Mortar", [(0, 0.12, 0.12, 0), (0.04, 0.12, 0.12, 0), (0.08, 0.085, 0.085, 0), (0.16, 0.15, 0.15, 0), (0.3, 0.185, 0.185, 0), (0.33, 0.185, 0.185, 0), (0.32, 0.15, 0.15, 0), (0.22, 0.1, 0.1, 0)], cream, None, 28)
    bowl.location = (mx, ty, t)
    parts = [bowl, cyl("Pestle", (mx + 0.07, ty, t + 0.36), 0.045, 0.4, cream, rot=(0, R(28), 0), bev=0.015, r2=0.03), ball("Pestle end", (mx + 0.165, ty, t + 0.54), 0.05, cream, seg=16)]
    parts += [box("Book cover", (tx + 0.02, ty - 0.22, t + 0.05), (0.4, 0.3, 0.1), blue2, rot=(0, 0, R(12)), bev=0.015)]
    parts += [box("Book pages", (tx + 0.026, ty - 0.228, t + 0.05), (0.39, 0.302, 0.065), cream, rot=(0, 0, R(12)), bev=0.005)]
    fuse("Clinic table things", parts, root)

    # ---- outside, seen through the door and window. The wall shades it, so it glows a little
    grass, hill = mat("Clinic grass", (0.25, 0.45, 0.12), 0.9, emit=0.35), mat("Clinic hill", (0.36, 0.56, 0.25), 0.9, emit=0.4)
    leaf, sky = mat("Clinic leaves", (0.12, 0.34, 0.1), 0.9, emit=0.3), mat("Clinic sky", (0.55, 0.8, 0.95), 1, emit=0.8)
    path, fence = mat("Clinic path", (0.68, 0.5, 0.3), 0.9, emit=0.3), mat("Clinic fence", (0.85, 0.8, 0.7), 0.8, emit=0.3)
    parts = [
        box("Grass", (0, 11.4, -0.07), (24, 15.2, 0.1), grass, bev=0),
        box("Path", (2.7, 6.4, -0.06), (1.9, 5.2, 0.11), path, bev=0),
        box("Sky", (0, 19, 6), (40, 0.1, 16), sky, bev=0),
    ]
    for x, y, r, h in ((-5, 17, 7, 3.6), (4, 17.5, 6, 2.9), (11, 17, 5, 3.8)):
        parts.append(ball("Hill", (x, y, 0), (r, 1.2, h), hill, seg=32))
    for i in range(16):
        parts.append(box("Picket", (-0.5 + i * 0.5, 9.2, 0.5), (0.2, 0.07, 1.0), fence, bev=0.02))
    for z in (0.35, 0.75):
        parts.append(box("Fence rail", (3.25, 9.26, z), (8, 0.06, 0.1), fence, bev=0.01))
    parts.append(cyl("Tree trunk", (5.0, 12, 0.9), 0.22, 1.8, beam, bev=0))
    for x, z, r in ((5.0, 3.0, 1.15), (4.2, 2.5, 0.8), (5.8, 2.5, 0.85)):
        parts.append(ball("Tree top", (x, 12, z), r, leaf, seg=24))
    fuse("Clinic outside", parts, root)

    # everything above is laid out with the wall at y = 3.5; push it back so the shared rim light (y = 4) is inside the room
    for o in root.children:
        if o.name != "Clinic floor":
            o.location.y += 2
    return root


def fry_mesh(name, length, w, bend, m):
    """One chunky fry along z, centred on its origin. The soft edges are baked in, so many objects can share it."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * w, v.co.y * w, v.co.z * length))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=w * 0.2, segments=2, profile=0.5, affect="EDGES")
    long = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > length * 0.5]
    bmesh.ops.subdivide_edges(bm, edges=long, cuts=4)
    for v in bm.verts:
        v.co.x += bend * (1 - (2 * v.co.z / length) ** 2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    return me


def fries_pile():
    """A mountain of chunky fries on a plain plate, base at z = 0, about 3.8 tall and 3.6 wide.

    Shake the heap: FRIES_heap_pivot (small x / y rotation, or scale z for a squash); the plate stays still.
    FRIES_loose0_pivot to FRIES_loose3_pivot: fries sticking out near the top, pivot at the middle of each fry.
    FRIES_ketchup_pivot sits at the tip of the heap: scale 0 hides the sauce, growing to 1 runs it down the sides.
    Grow it wide first, then down, so it stays outside the fries: (0, 0, 0), (0.8, 0.8, 0.25), (1, 1, 0.6), (1, 1, 1).
    """
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import intersect_point_line

    rnd = random.Random(11)
    golds = [
        mat("Fry gold", (1.0, 0.56, 0.06), 0.34, coat=0.45),
        mat("Fry light", (1.0, 0.68, 0.16), 0.34, coat=0.45),
        mat("Fry deep", (0.9, 0.40, 0.03), 0.36, coat=0.45),
    ]
    shade = mat("Fry shadow", (0.50, 0.19, 0.015), 0.7)
    sauce = mat("Fries ketchup", (0.78, 0.015, 0.012), 0.16, coat=0.9)
    cream = mat("Fries plate", (1, 0.93, 0.8), 0.28, coat=0.6)

    root = empty("FRIES_root", (0, 0, 0))
    turned(
        "Fries plate",
        [(0, 1.25, 1.25, 0), (0.02, 1.35, 1.35, 0), (0.07, 1.5, 1.5, 0), (0.19, 2.02, 2.02, 0), (0.225, 2.07, 2.07, 0), (0.245, 2.03, 2.03, 0), (0.2, 1.9, 1.9, 0), (0.12, 1.55, 1.55, 0), (0.1, 1.4, 1.4, 0)],
        cream,
        root,
        64,
    )
    FLOOR = 0.12
    heap = empty("FRIES_heap_pivot", (0, 0, FLOOR), root)

    # the hidden core: a cone with a round tip. s runs along the surface from the tip down.
    TOP, ROUND, SLOPE = 3.25, 0.36, R(20)
    arc = ROUND * (math.pi / 2 - SLOPE)

    def surface(a, s):
        t = math.pi / 2 - min(s, arc) / ROUND
        d = max(0, s - arc)
        r = ROUND * math.cos(t) + d * math.sin(SLOPE)
        z = TOP - ROUND + ROUND * math.sin(t) - d * math.cos(SLOPE)
        c, q = math.cos(a), math.sin(a)
        return (
            Vector((r * c, r * q, z)),
            Vector((math.cos(t) * c, math.cos(t) * q, math.sin(t))),
            Vector((math.sin(t) * c, math.sin(t) * q, -math.cos(t))),
        )

    END = arc + (TOP - ROUND + ROUND * math.sin(SLOPE) - FLOOR) / math.cos(SLOPE)
    core = [surface(0, END * i / 16)[0] for i in range(16, 0, -1)]
    turned("Fries core", [(p.z - FLOOR, p.x, p.x, 0) for p in core], shade, heap, 32)

    W = 0.25
    kinds = [(L, fry_mesh(f"Fry {i}", L, W, b, golds[i % 3])) for i, (L, b) in enumerate([(1.15, 0.03), (0.95, 0.0), (1.35, 0.06), (0.8, 0.02), (1.2, 0.0), (1.05, 0.05)])]

    def gap(p0, p1, q0, q1):
        """Shortest distance between two fries' middle lines, sampled."""
        best = 9
        for i in range(7):
            p = p0.lerp(p1, i / 6)
            c, t = intersect_point_line(p, q0, q1)
            c = q0 if t < 0 else q1 if t > 1 else c
            best = min(best, (p - c).length)
        return best

    def put(me, c, d, spin, par, name):
        o = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(o)
        o.parent = par
        q = d.to_track_quat("Z", "Y") @ Euler((0, 0, spin)).to_quaternion()
        o.rotation_mode = "XYZ"
        o.rotation_euler = q.to_euler()
        o.location = c
        return o

    # each fry starts at the core and is pushed outwards until it rests on the ones already there
    laid = []
    for i in range(5000):
        if len(laid) >= 210:
            break
        s = END * math.sqrt(rnd.uniform(0.004, 1))
        P, n, down = surface(rnd.uniform(0, math.tau), s)
        side = n.cross(down)
        L, me = rnd.choice(kinds)
        w = rnd.gauss(0, 0.75) if s < 1.3 else rnd.uniform(-1.5, 1.5)
        d = (down * math.cos(w) + side * math.sin(w) + n * rnd.uniform(-0.22, 0.12)).normalized()
        half = d * (L / 2 - W / 2)
        for k in range(12):
            c = P + n * (0.06 + 0.035 * k)
            low = min((c + half).z, (c - half).z) - FLOOR - W * 0.55
            if low < 0:
                c = c - Vector((0, 0, low))
            if all(gap(c - half, c + half, a, b) > W * 0.86 for a, b, *_ in laid):
                ends = (c + half, c - half)
                if max(e.z for e in ends) < 3.6 and max(e.xy.length for e in ends) < 1.7:
                    laid.append((c - half, c + half, c, d, me))
                break
    for i, (a, b, c, d, me) in enumerate(laid):
        put(me, c - Vector((0, 0, FLOOR)), d, rnd.uniform(-0.3, 0.3), heap, f"Fry {i:03d}")

    # loose fries, pointing up and out of the top
    for i, (a, s, lean, k) in enumerate([(-1.15, 0.55, 0.55, 4), (-2.35, 0.75, 0.75, 0), (0.35, 0.6, 0.7, 5), (2.0, 0.4, 0.45, 1)]):
        P, n, down = surface(a, s)
        d = (Vector((math.cos(a), math.sin(a), 0)) * math.sin(lean) + Vector((0, 0, 1)) * math.cos(lean)).normalized()
        c = P + n * 0.2 + d * 0.32
        p = empty(f"FRIES_loose{i}_pivot", c - Vector((0, 0, FLOOR)), heap)
        put(kinds[k][1], Vector((0, 0, 0)), d, 0.2 * i, p, f"Loose fry {i}")

    # ketchup: feel where the fries are, then drape a thick sheet with drips over them
    vs, fs = [], []
    for a, b, c, d, me in laid:
        q = d.to_track_quat("Z", "Y")
        n0 = len(vs)
        vs += [q @ v.co + c for v in me.vertices]
        fs += [tuple(n0 + v for v in p.vertices) for p in me.polygons]
    tree = BVHTree.FromPolygons(vs, fs)
    A, B, REACH = 112, 34, 2.5
    drip = [(-1.95, 2.1, 0.17), (-1.3, 1.45, 0.15), (-0.75, 2.4, 0.16), (-0.1, 1.55, 0.18), (0.6, 2.1, 0.18), (1.4, 1.6, 0.2), (2.1, 2.2, 0.18), (2.9, 1.7, 0.18), (-2.6, 1.65, 0.16)]

    def reach(a):
        far = 1.12
        for c, l, w in drip:
            g = abs((a - c + math.pi) % math.tau - math.pi)
            far = max(far, 1.12 + (l - 1.12) * math.exp(-((g / w) ** 4)))
        return far

    far = [reach(j * math.tau / A) for j in range(A)]
    far = [(far[j - 1] + 2 * far[j] + far[(j + 1) % A]) / 4 for j in range(A)]
    high = []
    for i in range(B + 1):
        row = []
        for j in range(A):
            P, n, _ = surface(j * math.tau / A, far[j] * i / B)
            hit = tree.ray_cast(P + n * 1.5, -n, 1.5)
            row.append(1.5 - hit[3] if hit[0] else 0.12)
        high.append(row)
    top = max(high[0])
    high[0] = [top] * A

    def near(i, j, f, di, dj):
        return f([high[max(0, min(B, i + x))][(j + y) % A] for x in range(-di, di + 1) for y in range(-dj, dj + 1)])

    high = [[near(i, j, max, 2, 4) for j in range(A)] for i in range(B + 1)]
    for _ in range(4):
        high = [[near(i, j, lambda q: sum(q) / len(q), 1, 2) for j in range(A)] for i in range(B + 1)]
    tip = Vector((0, 0, TOP + 0.1))
    m0 = sum(high[0]) / A
    v = [tuple(Vector((0, 0, TOP + m0 + 0.09)) - tip)]
    for i in range(1, B + 1):
        for j in range(A):
            u = i / B
            P, n, _ = surface(j * math.tau / A, far[j] * u)
            k = min(1, i / 5)
            h = high[i][j] * k + m0 * (1 - k)
            thick = 0.09 * math.sqrt(max(0, 1 - u**10)) + 0.05 * math.exp(-(((u - 0.88) / 0.09) ** 2)) * (far[j] > 1.4)
            v.append(tuple(P + n * (h + thick - (0.2 if i == B else 0)) - tip))
    f = [(0, 1 + j, 1 + (j + 1) % A) for j in range(A)]
    f += [(1 + i * A + j, 1 + (i + 1) * A + j, 1 + (i + 1) * A + (j + 1) % A, 1 + i * A + (j + 1) % A) for i in range(B - 1) for j in range(A)]
    me = bpy.data.meshes.new("Fries ketchup")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("Fries ketchup", me)
    bpy.context.collection.objects.link(o)
    pour = empty("FRIES_ketchup_pivot", tip - Vector((0, 0, FLOOR)), heap)
    fin(o, "Fries ketchup", sauce, pour)


# ---------- Episode 3: ostrich, lion, eyes, savanna ----------
def iris_picture(name, inner, outer, ring, pupil=0.44, slot=False):
    """A painted iris with its pupil, as a packed picture."""
    import tempfile
    from pathlib import Path

    n, c = 512, 256
    random.seed(3)
    im = Image.new("RGB", (n, n), ring)
    d = ImageDraw.Draw(im)
    for r in range(236, 0, -1):
        k = r / 236
        d.ellipse((c - r, c - r, c + r, c + r), fill=tuple(int(a + (b - a) * k**1.4) for a, b in zip(inner, outer)))
    for i in range(150):  # fibres
        a, r0, r1 = i * math.tau / 150 + random.uniform(-0.02, 0.02), 256 * pupil * 0.9, random.uniform(170, 232)
        q = random.choice((1.28, 1.15, 0.72, 0.82))
        col = tuple(min(255, int((a_ + b_) / 2 * q)) for a_, b_ in zip(inner, outer))
        d.line((c + math.cos(a) * r0, c + math.sin(a) * r0, c + math.cos(a) * r1, c + math.sin(a) * r1), fill=col, width=3)
    p = 256 * pupil
    if slot:
        d.rounded_rectangle((c - p * 1.35, c - p * 0.62, c + p * 1.35, c + p * 0.62), p * 0.6, fill=(4, 4, 6))
    else:
        d.ellipse((c - p, c - p, c + p, c + p), fill=(4, 4, 6))
    f = str(Path(tempfile.gettempdir()) / f"{name}.png")
    im.save(f)
    m = mat(name, (1, 1, 1), 0.12, coat=1)
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(f)
    t.image.pack()
    m.node_tree.links.new(t.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return m


IRIS = {  # inner colour, outer colour, dark rim, pupil size, slot pupil
    "ostrich": ((196, 112, 40), (92, 44, 18), (24, 10, 6), 0.46, False),
    "lion": ((255, 206, 60), (214, 118, 14), (60, 26, 4), 0.46, False),
    "horse": ((120, 70, 34), (58, 30, 16), (16, 8, 6), 0.42, True),
    "human": ((120, 190, 235), (32, 96, 170), (10, 30, 60), 0.4, False),
    "cobra": ((255, 214, 70), (226, 132, 20), (70, 30, 6), 0.5, False),
}


def eye(n, k, par, c, r, kind, angle=48):
    """An eyeball that looks along -y. Turn NAME_gaze{k} to aim it. Every close-up eye has the same proportions."""
    g = empty(f"{n}_gaze{k}", c, par)
    ball(f"{n} eyeball{k}", (0, 0, 0), r, mat("Eyeball white", (0.95, 0.94, 0.9), 0.14, coat=1), g, seg=64)
    m, rr, seg, rings = iris_picture(f"Iris {kind}", *IRIS[kind]), r * 1.012, 64, 14
    v, uv, f = [(0, -rr, 0)], [(0.5, 0.5)], []
    for i in range(1, rings + 1):
        a = R(angle) * i / rings
        for j in range(seg):
            b, q = j * math.tau / seg, 0.5 * i / rings
            v.append((math.sin(a) * math.cos(b) * rr, -math.cos(a) * rr, math.sin(a) * math.sin(b) * rr))
            uv.append((0.5 + q * math.cos(b), 0.5 + q * math.sin(b)))
    f += [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    f += [(1 + i * seg + j, 1 + (i + 1) * seg + j, 1 + (i + 1) * seg + (j + 1) % seg, 1 + i * seg + (j + 1) % seg) for i in range(rings - 1) for j in range(seg)]
    me = bpy.data.meshes.new(f"{n} iris{k}")
    me.from_pydata(v, [], f)
    u = me.uv_layers.new(name="UVMap")
    for l in me.loops:
        u.data[l.index].uv = uv[l.vertex_index]
    o = bpy.data.objects.new(f"{n} iris{k}", me)
    bpy.context.collection.objects.link(o)
    fin(o, f"{n} iris{k}", m, g)
    gl = mat("Eye glint", (1, 1, 1), 0.2, emit=1)
    for x, z, s in ((-0.3, 0.34, 0.13), (0.24, -0.26, 0.06)):  # fixed to the head side, so they stay put as the eye turns
        d = Vector((x, -math.sqrt(1 - x * x - z * z), z))
        ball(f"{n} glint{k}", Vector(c) + d * rr * 1.004, (r * s, r * s, r * 0.03), gl, par, d.to_track_quat("Z", "Y").to_euler(), seg=24)
    return g


def lid(n, k, par, c, r, m, rest=-1.15, tilt=0, lashes=None):
    p = empty(f"{n}_lid{k}_pivot", c, par, (rest, tilt, 0))
    hemi(f"{n} eyelid{k}", (0, 0, 0), r * 1.06, m, p, (0, 0, 0), r * 0.05)
    for i in range(7 if lashes else 0):
        a = R(-54 + 18 * i)
        d = Vector((math.sin(a), -math.cos(a), 0))
        e = r * 1.08
        taper(f"{n} lash{k}{i}", [d * e, d * (e + r * 0.2) + Vector((0, 0, r * 0.03)), d * (e + r * 0.36) + Vector((0, 0, r * 0.17)), d * (e + r * 0.42) + Vector((0, 0, r * 0.3))], [r * 0.045, r * 0.04, r * 0.026, r * 0.008], lashes, p)
    return p


def eyeball(kind):
    """A loose eyeball resting on the floor, 1 unit in radius."""
    root = empty("EYEBALL_root", (0, 0, 0))
    p = empty("EYEBALL_pivot", (0, 0, 1), root)
    eye("EYEBALL", 0, p, (0, 0, 0), 1, kind)
    return root


def ostrich():
    """About 4.9 tall, faces -y. Neck, head, wings, hips, knees and gaze all move."""
    skin, skin2 = mat("Ostrich skin", (0.86, 0.47, 0.38), 0.55), mat("Ostrich skin dark", (0.68, 0.32, 0.27), 0.6)
    blk, wht = mat("Plume black", (0.03, 0.028, 0.045), 0.85), mat("Plume white", (0.95, 0.92, 0.86), 0.85)
    bk, bk2, ink = mat("Ostrich beak", (0.95, 0.62, 0.3), 0.4, coat=0.3), mat("Ostrich beak dark", (0.62, 0.28, 0.14), 0.5), mat("Lash", (0.02, 0.015, 0.02), 0.5)
    mo, fz = mat("Ostrich mouth", (0.4, 0.03, 0.05), 0.5), mat("Ostrich fuzz", (0.32, 0.2, 0.16), 0.9)
    root = empty("OSTRICH_root", (0, 0, 0))
    b = empty("OSTRICH_body_pivot", (0, 0.25, 2.15), root)
    parts = [ball("t", (0, 0.25, 2.2), (0.88, 1.12, 0.78), blk)]
    random.seed(5)
    for i in range(46):  # plume clumps, so the outline is fluffy
        a, h = i * 2.399, 1 - 1.75 * (i + 0.5) / 46
        q = math.sqrt(1 - h * h)
        parts.append(ball("t", (math.cos(a) * q * 0.82, 0.25 + math.sin(a) * q * 1.08, 2.2 + h * 0.7), random.uniform(0.2, 0.29), blk, seg=20))
    fuse("Ostrich plumage", parts, b)
    for i in range(9):
        a = R(-64 + 16 * i)
        taper("Tail plume", [(math.sin(a) * 0.2, 0.9, 0.2), (math.sin(a) * 0.55, 1.25, 0.35 + 0.35 * math.cos(a)), (math.sin(a) * 0.85, 1.4, 0.35 + 0.62 * math.cos(a)), (math.sin(a) * 0.95, 1.32, 0.3 + 0.8 * math.cos(a))], [0.12, 0.2, 0.2, 0.07], wht, b)
    for s in (-1, 1):
        w = empty(f"OSTRICH_wing_{'L' if s < 0 else 'R'}_pivot", (s * 0.74, -0.35, 0.3), b)
        ball("Ostrich wing", (s * 0.1, 0.45, -0.12), (0.2, 0.68, 0.42), blk, w)
        for i in range(5):
            z = 0.12 - i * 0.13
            taper("Wing plume", [(s * 0.14, 0.75, z), (s * 0.2, 1.05, z - 0.05), (s * 0.18, 1.3, z - 0.02), (s * 0.12, 1.4, z + 0.08)], [0.1, 0.14, 0.12, 0.04], wht, w)
        side = "L" if s < 0 else "R"
        g = empty(f"OSTRICH_leg_{side}_pivot", (s * 0.4, 0.2, 1.85), root)
        turned("Ostrich thigh", [(-0.85, 0.09, 0.09, 0), (-0.6, 0.13, 0.15, 0), (-0.3, 0.22, 0.27, 0), (0, 0.27, 0.33, 0), (0.15, 0.2, 0.25, 0)], skin, g)
        kn = empty(f"OSTRICH_knee_{side}_pivot", (0, 0, -0.85), g)
        ball("Ostrich knee", (0, 0, 0), 0.125, skin2, kn)
        cyl("Ostrich shin", (0, 0, -0.45), 0.075, 0.9, skin, kn, bev=0, r2=0.08)
        for x, ln in ((-s * 0.05, 0.3), (s * 0.12, 0.2)):  # ostriches have two toes
            ball("Ostrich toe", (x, -ln * 0.65, -0.925), (0.085, ln, 0.075), skin2, kn)
            ball("Ostrich claw", (x, -ln * 1.55, -0.93), (0.045, 0.075, 0.04), ink, kn, seg=20)
        ball("Ostrich heel", (0, 0.03, -0.92), (0.1, 0.12, 0.08), skin2, kn)
    nk = empty("OSTRICH_neck_pivot", (0, -0.6, 2.4), root)
    taper("Ostrich neck", [(0, 0.3, -0.15), (0, -0.12, 0.0), (0, -0.3, 0.35), (0, -0.16, 0.85), (0, -0.06, 1.3), (0, -0.1, 1.75)], [0.34, 0.31, 0.235, 0.19, 0.18, 0.2], skin, nk)
    for i in range(11):  # white collar
        a = i * math.tau / 11
        ball("Ostrich collar", (math.cos(a) * 0.25, -0.12 + math.sin(a) * 0.25, 0.16 + 0.07 * math.sin(a)), (0.13, 0.13, 0.12), wht, nk, seg=20)
    h = empty("OSTRICH_head_pivot", (0, -0.1, 1.75), nk)
    ball("Ostrich head", (0, 0.02, 0.26), (0.4, 0.42, 0.36), skin, h)
    ball("Ostrich cheek", (0, -0.2, 0.08), (0.3, 0.3, 0.2), skin, h)
    for i in range(9):  # messy hair
        a = (i - 4) * 0.19
        taper("Ostrich hair", [(math.sin(a) * 0.3, 0.08, 0.55), (math.sin(a) * 0.38, 0.1, 0.72 + 0.05 * (i % 3)), (math.sin(a) * 0.52, 0.06, 0.84 + 0.09 * (i % 2))], [0.035, 0.026, 0.006], fz, h)
    top = ball("Ostrich beak top", (0, -0.55, 0.07), (0.25, 0.42, 0.095), bk, h)
    for v in top.data.vertices:
        t = max(0, -v.co.y)
        v.co.z -= 0.5 * t * t
    for s in (-1, 1):
        ball("Ostrich nostril", (s * 0.075, -0.75, 0.135), (0.02, 0.045, 0.015), bk2, h, seg=20)
    j = empty("OSTRICH_mouth_pivot", (0, -0.28, 0.0), h)
    ball("Ostrich beak low", (0, -0.24, -0.02), (0.21, 0.36, 0.06), bk2, j)
    ball("Ostrich tongue", (0, -0.2, 0.02), (0.14, 0.26, 0.03), mo, j)
    for k, s in enumerate((-1, 1)):
        c = (s * 0.275, -0.2, 0.36)
        eye("OSTRICH", k, h, c, 0.29, "ostrich")
        lid("OSTRICH", k, h, c, 0.29, skin2, lashes=ink)
    return root


def lion():
    """Sitting, about 3 tall, faces -y. Cartoon, not scary."""
    fur, lt = mat("Lion fur", (0.93, 0.56, 0.16), 0.75), mat("Lion light", (0.98, 0.82, 0.52), 0.75)
    ma, ma2 = mat("Mane", (0.45, 0.16, 0.04), 0.85), mat("Mane light", (0.66, 0.27, 0.06), 0.85)
    no, mo, tn, te = mat("Lion nose", (0.16, 0.05, 0.05), 0.35, coat=0.5), mat("Lion mouth", (0.35, 0.02, 0.03), 0.5), mat("Lion tongue", (0.93, 0.32, 0.32), 0.4), mat("Lion tooth", (0.98, 0.96, 0.9), 0.3)
    root = empty("LION_root", (0, 0, 0))
    turned("Lion body", [(0.02, 0.5, 0.45, 0.25), (0.15, 0.72, 0.72, 0.25), (0.5, 0.74, 0.76, 0.22), (1.0, 0.6, 0.58, 0.08), (1.4, 0.5, 0.45, 0), (1.7, 0.3, 0.3, 0)], fur, root)
    ball("Lion chest", (0, -0.28, 1.0), (0.4, 0.32, 0.5), lt, root)
    for s in (-1, 1):
        cyl("Lion leg", (s * 0.27, -0.5, 0.45), 0.17, 0.9, fur, root, bev=0, r2=0.2)
        ball("Lion paw", (s * 0.29, -0.66, 0.12), (0.24, 0.3, 0.14), lt, root)
        ball("Lion haunch", (s * 0.6, 0.1, 0.36), (0.34, 0.5, 0.4), fur, root)
        ball("Lion paw", (s * 0.68, -0.42, 0.1), (0.2, 0.28, 0.12), lt, root)
    t = empty("LION_tail_pivot", (0, 0.85, 0.2), root)
    taper("Lion tail", [(0, 0, 0), (0.5, 0.25, 0.0), (0.95, 0.2, 0.25), (1.0, 0.15, 0.7), (1.15, 0.1, 0.95)], [0.09, 0.08, 0.07, 0.06, 0.06], fur, t)
    ball("Lion tail tuft", (1.17, 0.1, 1.05), (0.16, 0.14, 0.24), ma, t, (0, R(15), 0))
    h = empty("LION_head_pivot", (0, -0.1, 1.95), root)
    for ring, (n, r, y, sz, m) in enumerate(((15, 0.78, 0.3, 0.36, ma), (13, 0.66, 0.05, 0.3, ma2))):
        for i in range(n):
            a = (i + 0.5 * ring) * math.tau / n
            ball("Mane tuft", (math.sin(a) * r, y, 0.12 + math.cos(a) * r), (sz * 0.62, sz * 0.75, sz * 1.15), m, h, (0, a, 0), seg=24)
    ball("Lion head", (0, -0.05, 0.12), (0.62, 0.56, 0.58), fur, h)
    for s in (-1, 1):
        ball("Lion ear", (s * 0.5, -0.05, 0.72), (0.19, 0.12, 0.2), fur, h)
        ball("Lion ear inner", (s * 0.5, -0.14, 0.71), (0.11, 0.06, 0.12), lt, h)
        ball("Lion muzzle", (s * 0.155, -0.56, -0.1), (0.22, 0.2, 0.17), lt, h)
        for q in (-1, 0, 1):
            tube("Whisker", [(s * 0.28, -0.7, -0.08 + q * 0.045), (s * 0.5, -0.72, -0.07 + q * 0.08), (s * 0.72, -0.66, -0.1 + q * 0.12)], 0.008, no, h)
    ball("Lion nose tip", (0, -0.74, 0.03), (0.12, 0.08, 0.075), no, h)
    j = empty("LION_mouth_pivot", (0, -0.35, -0.2), h)
    ball("Lion jaw", (0, -0.2, -0.07), (0.2, 0.2, 0.09), lt, j)
    ball("Lion mouth in", (0, -0.2, -0.02), (0.17, 0.18, 0.05), mo, j)
    ball("Lion tongue", (0, -0.25, 0.015), (0.09, 0.14, 0.025), tn, j)
    for k, s in enumerate((-1, 1)):
        c = (s * 0.245, -0.46, 0.27)
        eye("LION", k, h, c, 0.21, "lion")
        lid("LION", k, h, c, 0.21, ma2, tilt=0)
        br = empty(f"LION_brow{k}_pivot", (s * 0.25, -0.62, 0.53), h)
        taper("Lion brow", [(-s * 0.15, 0, -0.02), (0, -0.03, 0.03), (s * 0.16, 0.05, 0)], [0.045, 0.055, 0.025], ma, br)
    return root


def ostrich_skull():
    """A glassy ostrich skull. Eyes of radius 0.86 fit at (-0.86, -0.5, 2.3) and (0.86, -0.5, 2.3); the gap for the brain is at (0, 0, 3.3)."""
    glass = mat("Skull glass", (0.72, 0.9, 1), 0.08, coat=1)
    glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.26
    bone, bone2 = mat("Skull bone", (0.95, 0.89, 0.75), 0.5, coat=0.2), mat("Skull bone dark", (0.72, 0.6, 0.42), 0.6)
    root = empty("SKULL_root", (0, 0, 0))
    ball("Skull dome", (0, 0.35, 2.5), (1.95, 1.35, 1.5), glass, root, seg=64)
    for s in (-1, 1):
        tor("Skull socket", (s * 0.86, -0.42, 2.3), 0.98, 0.1, bone, root, (R(90), 0, R(s * 10)))
        taper("Skull cheekbone", [(s * 1.72, 0.0, 1.9), (s * 1.5, -0.3, 1.35), (s * 0.95, -0.8, 1.05), (s * 0.5, -1.15, 0.95)], [0.09, 0.12, 0.13, 0.1], bone, root)
    top = ball("Skull beak", (0, -1.1, 1.0), (0.72, 1.15, 0.3), bone, root, seg=64)
    for v in top.data.vertices:
        t = max(0, -v.co.y)
        v.co.z -= 0.45 * t * t
        v.co.x *= 1 - 0.25 * t * t
    for s in (-1, 1):
        ball("Skull nostril", (s * 0.2, -1.65, 1.17), (0.07, 0.17, 0.05), bone2, root)
    j = empty("SKULL_jaw_pivot", (0, -0.1, 0.75), root)
    ball("Skull jaw", (0, -0.95, -0.08), (0.62, 1.0, 0.14), bone2, j)
    cyl("Skull stand", (0, 0.3, 0.45), 0.2, 0.9, bone2, root, r2=0.32)
    cyl("Skull base", (0, 0.3, 0.06), 0.95, 0.12, bone2, root)
    return root


def brain():
    """A tiny worried brain, about 0.8 tall with feet at z = 0."""
    pk, pk2, ink, wh = mat("Brain pink", (0.98, 0.5, 0.56), 0.45, coat=0.4), mat("Brain fold", (0.84, 0.28, 0.38), 0.5), mat("Brain ink", (0.05, 0.01, 0.03), 0.5), mat("Brain eye", (0.97, 0.97, 0.95), 0.15, coat=1)
    root = empty("BRAIN_root", (0, 0, 0))
    b = empty("BRAIN_body_pivot", (0, 0, 0.2), root)
    ball("Brain core", (0, 0.02, 0.29), (0.35, 0.33, 0.27), pk2, b)
    ball("Brain face", (0, -0.05, 0.25), (0.31, 0.29, 0.2), pk, b)
    for i, roll in enumerate((-82, -57, -34, -11, 11, 34, 57, 82)):  # fat wrinkles, front to back over the top
        pts = []
        for q in range(15):
            e, a = R(38 + q * 11.5), R(roll + 8 * math.sin(q * 1.5 + i * 2.1))
            y, up = -math.cos(e), math.sin(e)
            pts.append((0.36 * up * math.sin(a), 0.02 + 0.34 * y, 0.29 + 0.28 * up * math.cos(a)))
        taper("Brain fold", pts, [0.04] + [0.074] * 13 + [0.04], pk, b)
    for s in (-1, 1):
        ball("Brain eye", (s * 0.1, -0.31, 0.3), 0.085, wh, b)
        ball("Brain pupil", (s * 0.095, -0.392, 0.305), (0.03, 0.012, 0.035), ink, b)
        taper("Brain brow", [(s * 0.04, -0.36, 0.44), (s * 0.1, -0.375, 0.425), (s * 0.17, -0.33, 0.385)], [0.016, 0.018, 0.008], ink, b)
        a = empty(f"BRAIN_arm_{'L' if s < 0 else 'R'}_pivot", (s * 0.36, -0.05, 0.25), b)
        taper("Brain arm", [(0, 0, 0), (s * 0.12, -0.03, 0.05), (s * 0.18, -0.05, 0.18)], [0.03, 0.028, 0.026], pk2, a)
        ball("Brain hand", (s * 0.185, -0.05, 0.21), 0.05, pk, a)
        l = empty(f"BRAIN_leg_{'L' if s < 0 else 'R'}_pivot", (s * 0.12, 0, 0.24), root)
        cyl("Brain leg", (0, 0, -0.11), 0.028, 0.2, pk2, l, bev=0)
        ball("Brain foot", (0, -0.04, -0.205), (0.05, 0.09, 0.035), pk, l)
    m = empty("BRAIN_mouth_pivot", (0, -0.315, 0.17), b)
    ball("Brain mouth", (0, 0, 0), (0.045, 0.03, 0.04), ink, m)
    return root


def savanna():
    """Dry grassland. Open sand in front (x -5 to 5, y -8 to 6), trees and hills behind. A clear lane runs along +y to y = 34."""
    root = empty("SAVANNA_root", (0, 0, 0))
    gr, sand, hill, hill2 = mat("Savanna ground", (0.8, 0.56, 0.2), 0.95), mat("Sand", (0.93, 0.74, 0.42), 0.95), mat("Hill", (0.55, 0.42, 0.3), 1), mat("Hill far", (0.5, 0.47, 0.5), 1)
    g1, g2, bark = mat("Dry grass", (0.86, 0.62, 0.16), 0.9), mat("Dry grass dark", (0.62, 0.45, 0.1), 0.9), mat("Bark", (0.3, 0.17, 0.09), 0.9)
    lf, lf2, cl = mat("Acacia leaf", (0.27, 0.42, 0.1), 0.9), mat("Acacia leaf light", (0.42, 0.55, 0.14), 0.9), mat("Cloud", (1, 1, 1), 1, emit=0.35)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 100, 0))
    fin(bpy.context.object, "Savanna floor", gr, root)
    ball("Sand patch", (0, -1.5, 0), (6.5, 6.5, 0.04), sand, root, seg=64)
    random.seed(11)
    for m, y, h, w in ((hill2, 105, 13, 34), (hill, 80, 7, 24)):
        fuse("Hills", [ball("h", (x + random.uniform(-6, 6), y, -1), (w * random.uniform(0.7, 1.1), 9, h * random.uniform(0.6, 1.1)), m, seg=32) for x in range(-90, 91, 30)], root)
    trunks, leaves, light_ = [], [], []
    for x, y, s in ((-7.5, 17, 1.25), (8.5, 24, 1.5), (-13, 34, 1.7), (15, 40, 1.8), (-6.5, 48, 1.7), (7.5, 58, 1.9), (-20, 55, 2.0), (22, 62, 2)):
        for dx in (-0.7, 0, 0.75):
            o = taper("t", [(x, y, 0), (x + 0.1 * s, y, 1.2 * s), (x + dx * 0.6 * s, y, 2.2 * s), (x + dx * 1.7 * s, y, 3.2 * s)], [0.2 * s, 0.15 * s, 0.1 * s, 0.05 * s], bark, None)
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.convert(target="MESH")
            trunks.append(bpy.context.object)
        for i in range(8):
            q = (i - 3.5) * 0.5 * s
            (leaves if i % 2 else light_).append(ball("l", (x + q, y + random.uniform(-0.5, 0.5) * s, (3.35 + random.uniform(-0.1, 0.18)) * s), (0.95 * s, 0.95 * s, 0.3 * s), lf if i % 2 else lf2, seg=20))
    fuse("Acacia trunks", trunks, root), fuse("Acacia leaves", leaves, root), fuse("Acacia leaves light", light_, root)
    for m in (g1, g2):
        bl = []
        for i in range(120):
            y = random.uniform(5, 46)
            x = random.choice((-1, 1)) * random.uniform(2.6 + y * 0.09, 6 + y * 0.45)
            for q in range(5):
                a = (q - 2) * 0.28
                h = random.uniform(0.35, 0.75) * (1 + y * 0.015)
                bl.append(cyl("g", (x + math.sin(a) * h * 0.5 + q * 0.03, y, h * 0.5), 0.05 * (1 + y * 0.02), h, m, rot=(0, a, 0), bev=0, r2=0.004))
        for o in bl:  # few faces: they are tiny on screen
            pass
        fuse("Grass", bl, root)
    fuse("Clouds", [ball("Cloud", (cx + (q - 3) * 2.2, 95, cz + random.uniform(-0.3, 1.2)), (random.uniform(2, 3.2), 1.5, random.uniform(1.2, 2)), cl, seg=20) for cx, cz in ((-20, 38), (17, 46), (2, 62)) for q in range(7)], root)
    return root


def bush():
    """One small dry bush, about 1 tall. Badly suited to hiding a lion."""
    lf, lf2, br = mat("Bush leaf", (0.36, 0.5, 0.12), 0.9), mat("Bush leaf light", (0.52, 0.64, 0.18), 0.9), mat("Bush twig", (0.3, 0.17, 0.09), 0.9)
    root = empty("BUSH_root", (0, 0, 0))
    random.seed(2)
    for m in (lf, lf2):
        fuse("Bush leaves", [ball("b", (random.uniform(-0.6, 0.6), random.uniform(-0.25, 0.25), random.uniform(0.28, 0.72)), random.uniform(0.2, 0.32), m, seg=20) for _ in range(11)], root)
    for i in range(5):
        a = (i - 2) * 0.4
        taper("Bush twig", [(a * 0.3, 0, 0), (a * 0.7, -0.1, 0.6), (a * 1.1, -0.12, 1.12)], [0.03, 0.02, 0.006], br, root)
    return root


def speed_camera():
    """A roadside speed camera with a live number. Pop SPEEDCAM_flash_pivot to flash."""
    ye, ink, st = mat("Camera yellow", (1, 0.7, 0.03), 0.35, coat=0.5), mat("Camera ink", (0.03, 0.03, 0.045), 0.4), mat("Camera pole", (0.55, 0.57, 0.6), 0.3, 0.8)
    gl, on, fl = mat("Camera lens", (0.03, 0.16, 0.3), 0.05, coat=1), mat("Camera number", (1, 0.28, 0.1), 0.4, emit=2.2), mat("Camera flash", (1, 1, 0.92), 0.4, emit=5)
    root = empty("SPEEDCAM_root", (0, 0, 0))
    cyl("Pole", (0, 0, 1.0), 0.1, 2.0, st, root)
    cyl("Pole foot", (0, 0, 0.05), 0.35, 0.1, st, root)
    h = empty("SPEEDCAM_head_part", (0, 0, 2.95), root)
    box("Camera board", (0, 0, -0.42), (2.3, 0.28, 0.82), ink, h, bev=0.08)
    txt("SPEEDCAM_text", "70 KM/H", (0, -0.17, -0.44), 0.56, on, h, ex=0.015, bev=0.004)
    box("Camera body", (0, 0, 0.42), (1.35, 0.7, 0.75), ye, h, bev=0.12)
    cyl("Camera barrel", (-0.24, -0.42, 0.42), 0.27, 0.22, ink, h, (R(90), 0, 0))
    ball("Camera glass", (-0.24, -0.53, 0.42), (0.2, 0.06, 0.2), gl, h)
    box("Camera flash box", (0.36, -0.36, 0.42), (0.38, 0.08, 0.4), mat("Camera flash off", (0.8, 0.85, 0.88), 0.2, coat=1), h, bev=0.04)
    f = empty("SPEEDCAM_flash_pivot", (0.36, -0.44, 0.42), h)
    ball("Flash core", (0, 0, 0), (0.22, 0.05, 0.22), fl, f)
    for i in range(12):
        a, L = i * math.tau / 12, 1.0 if i % 2 else 0.62
        cyl("Flash ray", (math.sin(a) * L * 0.5, 0, math.cos(a) * L * 0.5), 0.075, L, fl, f, (0, a, 0), 0, 0.002)
    return root


def safari_hat():
    """Sits on Guttu's kadhai: parent to Kadhai_pivot. HAT_brim_pivot flops the front of the brim."""
    kh, bd, pf = mat("Safari khaki", (0.76, 0.6, 0.36), 0.85), mat("Safari band", (0.3, 0.17, 0.08), 0.6), mat("Safari feather", (0.95, 0.3, 0.2), 0.7)
    root = empty("HAT_root", (0, 0, 0))
    turned("Hat crown", [(0, 0.5, 0.5, 0), (0.02, 0.51, 0.51, 0), (0.22, 0.48, 0.48, 0), (0.38, 0.4, 0.42, 0), (0.45, 0.25, 0.3, 0), (0.42, 0.06, 0.12, 0)], kh, root)
    tor("Hat band", (0, 0, 0.08), 0.505, 0.045, bd, root, sc=(1, 1, 1.3))
    taper("Hat feather", [(0.46, 0.1, 0.08), (0.58, 0.12, 0.35), (0.56, 0.2, 0.62)], [0.03, 0.07, 0.01], pf, root)

    def brim(n, a0, a1, par, off):
        v, f, S = [], [], 28
        for i in range(S + 1):
            a = a0 + (a1 - a0) * i / S
            for q in range(5):
                r = 0.46 + 0.42 * q / 4
                v.append((math.cos(a) * r - off[0], math.sin(a) * r - off[1], 0.1 * abs(math.cos(a)) ** 3 * (q / 4) ** 2 - 0.03 * q / 4 - off[2]))
        f = [(i * 5 + q, (i + 1) * 5 + q, (i + 1) * 5 + q + 1, i * 5 + q + 1) for i in range(S) for q in range(4)]
        me = bpy.data.meshes.new(n)
        me.from_pydata(v, [], f)
        o = bpy.data.objects.new(n, me)
        bpy.context.collection.objects.link(o)
        s = o.modifiers.new("t", "SOLIDIFY")
        s.thickness = 0.035
        return fin(o, n, kh, par)

    brim("Hat brim back", R(-20), R(200), root, (0, 0, 0))
    p = empty("HAT_brim_pivot", (0, -0.3, 0), root)
    brim("Hat brim front", R(198), R(342), p, (0, -0.3, 0))
    return root


def binoculars():
    """Wide ends point along +y, narrow ends along -y: hold them to a face that looks along -y and they are backwards."""
    bk, rb, br, gl = mat("Binocular black", (0.05, 0.055, 0.07), 0.45, coat=0.3), mat("Binocular rubber", (0.2, 0.3, 0.17), 0.7), mat("Binocular brass", (0.95, 0.62, 0.18), 0.25, 0.9), mat("Binocular glass", (0.1, 0.45, 0.6), 0.05, coat=1)
    root = empty("BINO_root", (0, 0, 0))
    for s in (-1, 1):
        x = s * 0.23
        cyl("Barrel wide", (x, 0.12, 0), 0.2, 0.3, rb, root, (R(90), 0, 0))
        cyl("Barrel taper", (x, -0.12, 0), 0.19, 0.22, bk, root, (R(90), 0, 0), 0.01, 0.115)
        cyl("Barrel narrow", (x, -0.32, 0), 0.115, 0.24, bk, root, (R(90), 0, 0))
        tor("Eyepiece ring", (x, -0.44, 0), 0.105, 0.028, br, root, (R(90), 0, 0))
        ball("Eyepiece glass", (x, -0.44, 0), (0.09, 0.02, 0.09), gl, root)
        tor("Wide ring", (x, 0.27, 0), 0.19, 0.025, br, root, (R(90), 0, 0))
    cyl("Hinge", (0, -0.05, 0.02), 0.06, 0.4, br, root, (R(90), 0, 0))
    return root


RUPEE = str(ROOT / "assets/fonts/Poppins-Bold.ttf")  # Baloo 2 has no rupee sign


def rupee(loc, size, m, par, rot=(R(90), 0, 0), ex=0.004, bev=0.0):
    o = txt("Rupee", "₹", loc, size, m, par, rot, ex, bev)
    o.data.font = bpy.data.fonts.load(RUPEE, check_existing=True)
    o.data.resolution_u = 4
    return o


def billi():
    """The billi: a cream cat with a charcoal patch and a permanently bored face. About 2.3 tall, sits facing -y.

    BILLI_body_pivot: scale (1.7, 1.6, 1.35) balloons her; lift BILLI_head_pivot (rest z 1.72) by 1.5 x (z scale - 1).
    BILLI_lid0/1_pivot: x 0.05 is bored (rest), 1.4 shut, -0.7 wide. "close": {"billi": 1.35} is a full blink from bored.
    BILLI_mouth_pivot: scale (0.7, 1, 0.05) is shut (rest), (1, 1, 1) wide open. BILLI_tongue_pivot: scale 1 sticks it out.
    BILLI_lump0..2_pivot: swallowed lumps. Chain, shades, hat and teeth start at scale 0.001: pop them in with billi_bling().
    """
    fur, dark = mat("Billi fur", (0.93, 0.79, 0.60), 0.85, sheen=0.3), mat("Billi patch", (0.085, 0.065, 0.06), 0.85, sheen=0.3)
    cream, pink = mat("Billi belly", (1, 0.94, 0.84), 0.9), mat("Billi pink", (0.95, 0.40, 0.43), 0.45)
    white, black = mat("Billi eye", (0.97, 0.97, 0.94), 0.15), mat("Billi black", (0.01, 0.01, 0.012), 0.2, coat=1)
    green, gold = mat("Billi iris", (0.22, 0.66, 0.27), 0.25), mat("Billi gold", (1.0, 0.60, 0.09), 0.2, 1)
    maw = mat("Billi mouth", (0.24, 0.015, 0.025), 0.6)
    root = empty("BILLI_root", (0, 0, 0))

    # ---- body
    b = empty("BILLI_body_pivot", (0, 0, 0), root)
    rings = [(0.03, 0.42, 0.36, 0.05), (0.10, 0.56, 0.49, 0.05), (0.32, 0.655, 0.58, 0.04), (0.62, 0.64, 0.56, 0.04), (0.92, 0.55, 0.48, 0.03),
             (1.18, 0.45, 0.39, 0.0), (1.38, 0.37, 0.33, -0.04), (1.52, 0.30, 0.27, -0.06), (1.60, 0.18, 0.16, -0.06)]  # fmt: skip
    turned("Billi torso", rings, fur, b, 48)
    ball("Billi bib", (0, -0.17, 0.72), (0.40, 0.385, 0.60), cream, b)
    ball("Billi back patch", (0.27, 0.20, 0.92), (0.38, 0.38, 0.42), dark, b)
    for s in (-1, 1):
        ball("Billi haunch", (s * 0.50, -0.04, 0.33), (0.29, 0.42, 0.34), fur, b)
        ball("Billi foot", (s * 0.47, -0.48, 0.11), (0.17, 0.26, 0.12), fur, b)
        taper("Billi foreleg", [(s * 0.21, -0.27, 1.05), (s * 0.215, -0.40, 0.75), (s * 0.20, -0.46, 0.42), (s * 0.20, -0.49, 0.12)], [0.11, 0.145, 0.135, 0.13], fur, b)
        ball("Billi paw", (s * 0.20, -0.56, 0.10), (0.165, 0.20, 0.11), dark if s < 0 else fur, b)
        for k in (-1, 1):
            ball("Billi toe line", (s * 0.20 + k * 0.05, -0.745, 0.10), (0.008, 0.02, 0.045), black if s > 0 else fur, b, seg=12)
    for k in range(3):
        g = empty(f"BILLI_lump{k}_pivot", (0, -0.30, 1.42 - 0.2 * k), b)
        ball("Billi lump", (0, 0, 0), (0.33, 0.23, 0.15), fur, g)
        g.scale = (0.001,) * 3
    t = empty("BILLI_tail_pivot", (0.12, 0.48, 0.16), root)
    pts = [(0, 0, 0), (0.45, 0.22, -0.03), (0.85, 0.02, 0.05), (1.0, -0.18, 0.45), (0.92, -0.22, 0.82), (0.74, -0.2, 1.02)]
    taper("Billi tail", pts, [0.12, 0.12, 0.11, 0.10, 0.095, 0.09], dark, t)
    ball("Billi tail tip", pts[-1], 0.09, dark, t, seg=24)

    # ---- head
    h = empty("BILLI_head_pivot", (0, -0.08, 1.72), root)
    ball("Billi head", (0, 0, 0.05), (0.69, 0.56, 0.55), fur, h, seg=64)
    ball("Billi face patch", (0.29, -0.035, 0.18), (0.405, 0.50, 0.415), dark, h, seg=64)
    for s in (-1, 1):
        c = dark if s > 0 else fur
        e = empty(f"BILLI_ear{'LR'[s > 0]}_pivot", (s * 0.42, 0.03, 0.42), h, (0, R(s * 20), 0))
        turned("Billi ear", [(-0.05, 0.25, 0.13, 0), (0.12, 0.20, 0.10, 0), (0.28, 0.11, 0.065, 0), (0.38, 0.035, 0.03, 0)], c, e, 28)
        turned("Billi ear inside", [(-0.02, 0.17, 0.06, -0.085), (0.12, 0.13, 0.05, -0.07), (0.24, 0.06, 0.03, -0.055), (0.29, 0.02, 0.015, -0.045)], pink, e, 24)
        eye = Vector((s * 0.255, -0.375, 0.165))
        ball("Billi eyeball", eye, 0.20, white, h)
        d = Vector((-s * 0.10, -1, -0.06)).normalized()
        q = d.to_track_quat("Z", "Y").to_euler()
        ball("Billi iris", eye + d * 0.168, (0.128, 0.128, 0.046), green, h, q)
        ball("Billi pupil", eye + d * 0.197, (0.05, 0.095, 0.026), black, h, q)
        ball("Billi glint", eye + d * 0.212 + Vector((-0.045, 0, -0.03)), 0.022, white, h, seg=16)
        lid = empty(f"BILLI_lid{int(s > 0)}_pivot", eye, h, (0.05, 0, 0))
        hemi("Billi lid", (0, 0, 0), 0.226, c, lid, (0, 0, 0), 0)
        ball("Billi muzzle", (s * 0.125, -0.53, -0.115), (0.17, 0.125, 0.125), cream, h)
        ball("Billi cheek", (s * 0.47, -0.355, -0.08), (0.095, 0.045, 0.055), pink, h, (0, 0, R(s * 32)))
        for k in (-1, 0, 1):
            tube("Billi whisker", [(s * 0.2, -0.61, -0.10 + k * 0.03), (s * 0.5, -0.65, -0.09 + k * 0.08), (s * 0.84, -0.55, -0.12 + k * 0.14)], 0.0085, white, h)
    ball("Billi nose", (0, -0.655, -0.025), (0.075, 0.05, 0.048), pink, h)
    m = empty("BILLI_mouth_pivot", (0, -0.40, -0.20), h)
    ball("Billi mouth", (0, 0, -0.17), (0.29, 0.20, 0.23), maw, m)
    ball("Billi jaw", (0, 0.075, -0.19), (0.33, 0.21, 0.28), cream, m)
    ball("Billi mouth tongue", (0, -0.10, -0.27), (0.17, 0.12, 0.09), pink, m)
    m.scale = (0.7, 1, 0.05)
    g = empty("BILLI_tongue_pivot", (0, -0.58, -0.235), h, (R(10), 0, 0))
    ball("Billi tongue", (0, -0.14, 0), (0.115, 0.20, 0.035), pink, g)
    g.scale = (0.001,) * 3

    # ---- bling
    g = empty("BILLI_teeth_pivot", (0, -0.60, -0.225), h)
    for k in range(-2, 3):
        box("Billi gold tooth", (k * 0.092, 0.018 * abs(k) - 0.045, -0.02), (0.084, 0.05, 0.125 if abs(k) != 1 else 0.15), gold, g, bev=0.015)
    g.scale = (0.001,) * 3
    g = empty("BILLI_shades_pivot", (0, -0.60, 0.17), h)
    for s in (-1, 1):
        box("Billi lens", (s * 0.27, 0, -0.01), (0.44, 0.07, 0.29), black, g, (0, 0, R(s * 8)), bev=0.055)
        box("Billi frame", (s * 0.27, 0.005, 0.14), (0.48, 0.085, 0.05), gold, g, (0, 0, R(s * 8)), bev=0.018)
        tube("Billi arm", [(s * 0.50, 0.05, 0.13), (s * 0.64, 0.25, 0.12), (s * 0.69, 0.55, 0.10)], 0.022, gold, g)
        box("Billi shine", (s * 0.27 - 0.1, -0.04, 0.05), (0.035, 0.01, 0.13), white, g, (0, R(28), 0), bev=0.004)
    box("Billi bridge", (0, -0.03, 0.10), (0.16, 0.05, 0.05), gold, g, bev=0.015)
    g.scale = (0.001,) * 3
    g = empty("BILLI_hat_pivot", (0.02, 0.0, 0.54), h, (0, R(-8), 0))
    cyl("Billi brim", (0, 0, 0.02), 0.47, 0.05, black, g)
    cyl("Billi hat", (0, 0, 0.30), 0.30, 0.54, black, g, r2=0.345)
    cyl("Billi band", (0, 0, 0.11), 0.317, 0.11, gold, g, r2=0.324)
    g.scale = (0.001,) * 3
    g = empty("BILLI_chain_pivot", (0, -0.05, 1.42), b)
    for i in range(30):
        a = math.tau * i / 30
        front = max(0, math.sin(a))
        ball("Billi link", (math.cos(a) * 0.47, -math.sin(a) * 0.44 - 0.09 * front, -0.40 * front**1.2 + 0.02), 0.062, gold, g, seg=18)
    cyl("Billi coin", (0, -0.60, -0.60), 0.205, 0.07, gold, g, (R(82), 0, 0))
    tor("Billi coin rim", (0, -0.635, -0.597), 0.17, 0.018, gold, g, (R(82), 0, 0))
    rupee((0, -0.642, -0.597), 0.27, mat("Billi coin ink", (0.30, 0.13, 0.01), 0.4), g, (R(82), 0, 0), 0.008, 0.003)
    g.scale = (0.001,) * 3
    return root


def rasgulla_bowl():
    """A steel katori of syrup with one giant rasgulla. RASGULLA_pivot squashes or rolls the rasgulla."""
    root = empty("BOWL_root", (0, 0, 0))
    steel, syrup = mat("Katori steel", (0.86, 0.88, 0.92), 0.2, 0.65), mat("Rasgulla syrup", (0.98, 0.80, 0.42), 0.06, coat=1)
    turned("Katori", [(0.03, 0.42, 0.42, 0), (0.06, 0.50, 0.50, 0), (0.22, 0.66, 0.66, 0), (0.42, 0.79, 0.79, 0), (0.50, 0.81, 0.81, 0), (0.505, 0.77, 0.77, 0), (0.44, 0.74, 0.74, 0)], steel, root, 64)
    tor("Katori rim", (0, 0, 0.50), 0.80, 0.042, steel, root)
    tor("Katori foot", (0, 0, 0.03), 0.42, 0.03, steel, root)
    cyl("Syrup", (0, 0, 0.47), 0.765, 0.03, syrup, root, bev=0)
    g = empty("RASGULLA_pivot", (0, 0, 0.40), root)
    white = mat("Rasgulla", (0.99, 0.95, 0.86), 0.34, coat=0.6)
    o = ball("Rasgulla ball", (0, 0, 0.52), (0.68, 0.68, 0.63), white, g, seg=96)
    rng = random.Random(7)
    dents = [(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized(), rng.uniform(0.05, 0.11), rng.uniform(0.008, 0.02)) for _ in range(70)]
    for v in o.data.vertices:  # soft sponge dimples
        n = v.co.normalized()
        v.co *= 1 - sum(d * math.exp(-(((n - p).length / w) ** 2)) for p, w, d in dents)
    return root


def cash_pile():
    """Ten bundles of made-up notes in a pyramid. CASH_b0_pivot is the top bundle, b9 the last at the bottom."""
    root = empty("CASH_root", (0, 0, 0))
    paper, edge = mat("Cash note", (0.13, 0.58, 0.33), 0.7), mat("Cash edge", (0.55, 0.82, 0.62), 0.8)
    band, ink = mat("Cash band", (0.98, 0.93, 0.80), 0.7), mat("Cash ink", (0.93, 0.98, 0.84), 0.6)
    rng, k = random.Random(5), 9
    for z, n in enumerate((4, 3, 2, 1)):
        for i in range(n):
            g = empty(f"CASH_b{k}_pivot", ((i - (n - 1) / 2) * 0.47 + rng.uniform(-0.02, 0.02), rng.uniform(-0.05, 0.05), 0.075 + z * 0.15), root, (0, 0, R(rng.uniform(-12, 12))))
            for j in range(4):
                box("Cash stack", (0, 0, -0.054 + j * 0.036), (0.50 - 0.006 * (j % 2), 0.25 - 0.006 * (j % 2), 0.032), paper if j % 3 == 0 else edge, g, bev=0.006)
            box("Cash band", (0, 0, 0), (0.12, 0.262, 0.152), band, g, bev=0.008)
            for x in (-0.155, 0.155):
                rupee((x, 0, 0.0715), 0.17, ink, g, (0, 0, 0), 0.002)
            rupee((0, -0.132, 0), 0.12, paper, g, ex=0.002)
            k -= 1
    return root


# ---------- picture materials ----------
def picmat(name, img, rough=0.6, coat=0):
    """A material showing a small PIL picture. Use pic_uv() on the mesh to place it."""
    import tempfile

    m = mat(name, (1, 1, 1), rough, coat=coat)
    f = str(Path(tempfile.gettempdir()) / f"pic_{name.replace(' ', '_')}.png")
    img.save(f)
    N, L = m.node_tree.nodes, m.node_tree.links
    t = N.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(f, check_existing=False)
    t.image.pack()
    L.new(t.outputs[0], N["Principled BSDF"].inputs["Base Color"])
    return m


def box_uv(o, size=1.0):
    """Tile a picture over any mesh, projected from the nearest side (object coordinates)."""
    me = o.data
    uv = me.uv_layers.active or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n = p.normal
        a = max(range(3), key=lambda i: abs(n[i]))
        i, j = ((1, 2), (0, 2), (0, 1))[a]
        for l in p.loop_indices:
            c = me.vertices[me.loops[l].vertex_index].co
            uv.data[l].uv = (c[i] / size, c[j] / size)
    return o


def panel(name, w, h, m, par=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """A flat upright picture facing -y, with the whole picture on it once."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for l, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[l].uv = q
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    fin(o, name, m, par, False)
    o.location, o.rotation_euler = loc, rot
    return o


def words_on(im, text, box_, colour, size=60, spacing=1.0):
    """Centre one line of text in box_ (x0, y0, x1, y1), shrinking it to fit."""
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, size)
    while f.getlength(text) > box_[2] - box_[0]:
        size -= 2
        f = ImageFont.truetype(FONT, size)
    d.text(((box_[0] + box_[2]) / 2, (box_[1] + box_[3]) / 2), text, font=f, fill=colour, anchor="mm")


def tile_picture(c, line, n=128, w=4):
    im = Image.new("RGB", (n, n), c)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, n - 1, w), fill=line)
    d.rectangle((0, 0, w, n - 1), fill=line)
    return im


def form_picture():
    """The driver's permit form. Invented: no real department or emblem."""
    im = Image.new("RGB", (720, 1020), (250, 243, 222))
    d = ImageDraw.Draw(im)
    d.rectangle((28, 28, 691, 991), outline=(60, 80, 150), width=6)
    words_on(im, "PERMIT FORM", (60, 60, 660, 190), (190, 30, 40), 120)
    d.line((70, 205, 650, 205), fill=(60, 80, 150), width=5)
    for i in range(8):
        y = 270 + i * 72
        d.rectangle((75, y - 16, 75 + (150, 200, 120, 180)[i % 4], y), fill=(60, 80, 150))
        d.line((300, y, 640 if i > 2 else 440, y), fill=(120, 130, 160), width=4)
    d.rectangle((490, 250, 645, 435), outline=(60, 80, 150), width=5)
    d.ellipse((540, 280, 595, 335), fill=(150, 160, 190))
    d.pieslice((515, 340, 620, 480), 180, 360, fill=(150, 160, 190))
    d.ellipse((455, 830, 625, 965), outline=(190, 30, 40), width=9)
    words_on(im, "PENDING", (470, 860, 610, 935), (190, 30, 40), 60)
    return im


# ---------- Gupta uncle ----------
def lungi_cloth():
    """Gupta uncle's blue check. Place it with box_uv(o, 0.30)."""
    im = Image.new("RGB", (128, 128), (43, 78, 168))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 127, 26), fill=(30, 52, 120)); d.rectangle((0, 0, 26, 127), fill=(30, 52, 120)); d.rectangle((0, 0, 26, 26), fill=(18, 32, 80))
    for q in (62, 92):
        d.rectangle((0, q, 127, q + 5), fill=(236, 236, 240)); d.rectangle((q, 0, q + 5, 127), fill=(236, 236, 240))
    return picmat("Unc lungi", im, 0.85)


def gupta_uncle():
    """Ground-floor uncle, always sitting. Hips rest at z = 0.80 (a toilet lid or chair), feet at z = 0, faces -y. About 2.75 tall seated.

    Arms hang along their own -z: pose them with lib.reach(). Faces: lib.uncle_expression().
    "close": {"uncle": 2.1} is a full blink when worried, 1.2 when reading, 2.9 when screaming.
    """
    sk, sk2 = mat("Unc skin", (0.60, 0.33, 0.18), 0.5), mat("Unc skin shade", (0.47, 0.235, 0.125), 0.55)
    vest, seam = mat("Unc vest", (0.94, 0.94, 0.92), 0.85), mat("Unc vest seam", (0.78, 0.79, 0.80), 0.85)
    grey, wh = mat("Unc hair", (0.78, 0.78, 0.80), 0.7), mat("Unc eye", (0.96, 0.96, 0.94), 0.15)
    bk, gold = mat("Unc black", (0.015, 0.012, 0.012), 0.25), mat("Unc frame", (0.05, 0.03, 0.025), 0.25, coat=0.6)
    mo, tn, tt = mat("Unc mouth", (0.25, 0.01, 0.02), 0.5), mat("Unc tongue", (0.9, 0.25, 0.25), 0.4), mat("Unc teeth", (0.95, 0.93, 0.86), 0.4)
    sole, strap = mat("Unc slipper", (0.85, 0.12, 0.10), 0.5), mat("Unc strap", (0.95, 0.85, 0.3), 0.4)
    lungi = lungi_cloth()

    root = empty("UNCLE_root", (0, 0, 0))
    # lungi: one soft shape over hips, lap and knees, hanging to the shins
    ps = [
        ball("a", (0, 0.02, 0.98), (0.50, 0.42, 0.26), lungi),
        ball("b", (-0.22, -0.36, 0.95), (0.29, 0.52, 0.21), lungi),
        ball("c", (0.22, -0.36, 0.95), (0.29, 0.52, 0.21), lungi),
        ball("d", (0, -0.34, 0.93), (0.32, 0.46, 0.17), lungi),
    ]
    for x in (-0.24, 0, 0.24):
        ps.append(cyl("e", (x, -0.70, 0.66), 0.27, 0.56, lungi, bev=0, r2=0.21))
    bpy.ops.object.select_all(action="DESELECT")
    for o in ps:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ps[0]
    bpy.ops.object.join()
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.data.remesh_voxel_size = 0.04
    bpy.ops.object.voxel_remesh()
    s = o.modifiers.new("sm", "SMOOTH")
    s.iterations, s.factor = 9, 0.6
    bpy.ops.object.modifier_apply(modifier="sm")
    fin(o, "Lungi", lungi, root)
    box_uv(o, 0.30)
    # legs below the lungi
    for q in (-1, 1):
        cyl("Shin", (q * 0.23, -0.70, 0.27), 0.085, 0.40, sk, root, bev=0, r2=0.10)
        ball("Foot", (q * 0.23, -0.80, 0.085), (0.105, 0.21, 0.07), sk, root)
        c = cyl("Slipper", (q * 0.23, -0.80, 0.025), 0.13, 0.05, sole, root, bev=0.015)
        c.scale = (1, 1.75, 1)
        tor("Slipper strap", (q * 0.23, -0.86, 0.09), 0.115, 0.026, strap, root, (R(90), 0, 0), (1, 0.75, 1.5))

    # body: belly in a white vest
    p = empty("UNCLE_body_pivot", (0, 0, 0.98), root)
    rings = [(-0.02, 0.36, 0.32, 0), (0.04, 0.44, 0.40, -0.03), (0.18, 0.50, 0.48, -0.07), (0.34, 0.49, 0.45, -0.06), (0.50, 0.44, 0.36, -0.03), (0.64, 0.41, 0.30, 0), (0.70, 0.36, 0.285, 0.0), (0.735, 0.25, 0.22, 0.0)]
    turned("Vest", rings, vest, p, 48)
    turned("Chest", [(0.62, 0.36, 0.25, 0), (0.70, 0.385, 0.27, 0.0), (0.80, 0.36, 0.24, 0.01), (0.88, 0.24, 0.18, 0.01), (0.93, 0.13, 0.13, 0.0), (1.0, 0.12, 0.12, 0)], sk, p, 48)
    for q in (-1, 1):  # vest straps, front to back
        taper("Vest strap", [(q * 0.22, -0.255, 0.62), (q * 0.23, -0.235, 0.72), (q * 0.235, -0.165, 0.81), (q * 0.235, -0.02, 0.855), (q * 0.235, 0.14, 0.81), (q * 0.22, 0.20, 0.68)], [0.085] * 6, vest, p)

    # arms
    for q in (-1, 1):
        side = "L" if q < 0 else "R"
        a = empty(f"UNCLE_arm_{side}_pivot", (q * 0.40, 0, 0.76), p, (0, R(-q * 18), 0))
        ball("Shoulder", (0, 0, 0), (0.125, 0.125, 0.125), sk, a)
        cyl("Upper arm", (0, 0, -0.20), 0.088, 0.40, sk, a, bev=0, r2=0.115)
        e = empty(f"UNCLE_elbow_{side}_pivot", (0, 0, -0.40), a)
        ball("Elbow", (0, 0, 0), 0.09, sk, e)
        cyl("Forearm", (0, 0, -0.18), 0.068, 0.36, sk, e, bev=0, r2=0.088)
        ball("Palm", (0, 0, -0.42), (0.085, 0.10, 0.10), sk, e)
        for x, ln in ((0.062, 0.11), (0, 0.125), (-0.062, 0.105)):
            taper("Finger", [(0, x, -0.46), (0, x * 1.1, -0.46 - ln * 0.6), (0, x * 1.1, -0.46 - ln), (0, x * 1.05, -0.475 - ln)], [0.036, 0.036, 0.032, 0.013], sk, e)
        taper("Thumb", [(0, -0.06, -0.38), (0, -0.13, -0.42), (0, -0.145, -0.49), (0, -0.143, -0.505)], [0.037, 0.037, 0.031, 0.013], sk, e)

    # head: bald, fluffy sides, big white moustache, glasses low on the nose
    h = empty("UNCLE_head_pivot", (0, -0.03, 0.98), p)
    ball("Head", (0, 0, 0.40), (0.41, 0.385, 0.43), sk, h, seg=64)
    ball("Jaw", (0, -0.05, 0.20), (0.385, 0.335, 0.24), sk, h, seg=64)
    ball("Shine", (-0.12, -0.13, 0.785), (0.09, 0.06, 0.02), mat("Unc shine", (0.80, 0.52, 0.34), 0.25, coat=1), h, (R(25), R(-18), 0))
    for q in (-1, 1):
        k = 0 if q < 0 else 1
        for x, y, z, r in ((0.40, 0.06, 0.46, 0.12), (0.41, 0.14, 0.34, 0.13), (0.37, 0.24, 0.44, 0.13), (0.30, 0.31, 0.34, 0.14), (0.42, 0.04, 0.57, 0.075), (0.14, 0.37, 0.32, 0.13)):
            ball("Hair tuft", (q * x, y, z), r, grey, h, seg=24)
        ball("Ear", (q * 0.425, -0.02, 0.33), (0.065, 0.085, 0.115), sk, h, (0, R(q * 12), 0))
        ball("Ear inner", (q * 0.455, -0.05, 0.33), (0.036, 0.05, 0.072), sk2, h, (0, R(q * 12), 0))
        c, r = Vector((q * 0.15, -0.30, 0.45)), 0.135
        ball("Eye", c, r, wh, h)
        ball(f"Uncle_pupil{k}", c + Vector((0, -r * 0.965, 0)), (0.042, 0.042, 0.008), bk, h, (R(90), 0, 0))
        lid = empty(f"UNCLE_lid{k}_pivot", c, h, (-0.6, 0, 0))
        hemi(f"Eyelid{k}", (0, 0, 0), r * 1.1, sk2, lid, (0, 0, 0), 0.02)
        b = empty(f"UNCLE_brow{k}_pivot", (q * 0.165, -0.375, 0.655), h, (0, R(q * 12), 0))
        taper("Brow", [(-q * 0.10, -0.015, -0.006), (-q * 0.03, -0.03, 0.016), (q * 0.05, -0.005, 0.014), (q * 0.125, 0.05, -0.018)], [0.034, 0.050, 0.046, 0.014], grey, b)
        ball("Cheek", (q * 0.235, -0.235, 0.24), (0.13, 0.11, 0.105), sk, h)
        tor("Glasses", (q * 0.145, -0.475, 0.335), 0.115, 0.017, gold, h, (R(80), 0, 0), (1.08, 0.86, 1))
        tube("Glasses arm", [(q * 0.27, -0.46, 0.35), (q * 0.38, -0.30, 0.37), (q * 0.43, -0.03, 0.40)], 0.012, gold, h)
        taper("Moustache", [(0, -0.445, 0.185), (q * 0.08, -0.47, 0.195), (q * 0.18, -0.43, 0.155), (q * 0.27, -0.36, 0.13), (q * 0.33, -0.30, 0.19)], [0.055, 0.075, 0.066, 0.040, 0.010], grey, h)
    tube("Glasses bridge", [(-0.035, -0.50, 0.35), (0, -0.515, 0.365), (0.035, -0.50, 0.35)], 0.014, gold, h)
    ball("Nose", (0, -0.445, 0.30), (0.095, 0.10, 0.085), sk, h)
    j = empty("UNCLE_mouth_pivot", (0, -0.17, 0.15), h)
    ball("Mouth", (0, -0.175, -0.075), (0.13, 0.08, 0.10), mo, j)
    ball("Tongue", (0, -0.225, -0.125), (0.075, 0.035, 0.035), tn, j)
    ball("Teeth", (0, -0.222, -0.012), (0.09, 0.03, 0.022), tt, j)
    tor("Lip", (0, -0.205, -0.075), 0.117, 0.015, sk2, j, (R(84), 0, 0), (1.05, 0.88, 1))
    j.scale = (0.8, 1, 0.3)
    return root


def gupta_boy():
    """Gupta uncle at 8, standing. About 1.7 tall, feet at z = 0, faces -y. L is screen left (-x), R is screen right (+x).

    Built from uncle's own numbers: head x K, body x B, arms x A. Everything turns the same way as on uncle.
    Arms and legs hang along their own -z: legs lift forward with NEGATIVE x, knees bend with POSITIVE x. Arms: lib.boy_hands(). Faces: lib.boy_expression().
    BOY_moustache_pivot: scale 0 is the child, scale 1 gives him a thin teenage moustache.
    "close": {"boy": 2.45} is a full blink when excited, 1.5 when bored, 2.95 in shock.
    """
    K, B, A = 0.80, 0.62, 0.58
    sk, sk2 = mat("Unc skin", (0.60, 0.33, 0.18), 0.5), mat("Unc skin shade", (0.47, 0.235, 0.125), 0.55)
    vest, hair = mat("Unc vest", (0.94, 0.94, 0.92), 0.85), mat("Boy hair", (0.018, 0.013, 0.012), 0.42, coat=0.25)
    wh, bk = mat("Unc eye", (0.96, 0.96, 0.94), 0.15), mat("Unc black", (0.015, 0.012, 0.012), 0.25)
    mo, tn, tt = mat("Unc mouth", (0.25, 0.01, 0.02), 0.5), mat("Unc tongue", (0.9, 0.25, 0.25), 0.4), mat("Unc teeth", (0.95, 0.93, 0.86), 0.4)
    sole, strap = mat("Unc slipper", (0.85, 0.12, 0.10), 0.5), mat("Unc strap", (0.95, 0.85, 0.3), 0.4)
    cloth = lungi_cloth()

    def V(*q):
        return tuple(K * c for c in q)

    root = empty("BOY_root", (0, 0, 0))
    hz = 0.49
    # body: the same round belly, in the same vest
    p = empty("BOY_body_pivot", (0, 0, hz), root)
    rings = [(0.0, 0.40, 0.36, 0), (0.05, 0.46, 0.43, -0.03), (0.18, 0.50, 0.48, -0.07), (0.34, 0.48, 0.45, -0.06), (0.50, 0.42, 0.36, -0.03), (0.64, 0.37, 0.29, 0), (0.70, 0.33, 0.27, 0), (0.735, 0.23, 0.21, 0)]
    turned("Boy vest", [(z * 0.56 + 0.02, x * B, y * B, d * B) for z, x, y, d in rings], vest, p, 40)
    turned("Boy chest", [(z * 0.56 + 0.02, x * B, y * B, d * B) for z, x, y, d in ((0.62, 0.32, 0.24, 0), (0.70, 0.345, 0.255, 0), (0.80, 0.32, 0.23, 0.01), (0.88, 0.22, 0.17, 0.01), (0.93, 0.14, 0.13, 0), (1.0, 0.13, 0.12, 0))], sk, p, 40)
    for q in (-1, 1):
        path = [(0.20, -0.20, 0.58), (0.205, -0.235, 0.69), (0.215, -0.17, 0.82), (0.215, -0.02, 0.87), (0.215, 0.145, 0.82), (0.20, 0.17, 0.66)]
        taper("Boy vest strap", [(q * x * B, y * B, z * 0.56 + 0.02) for x, y, z in path], [0.048] * 6, vest, p)
    hips = turned("Boy shorts", [(-0.115, 0.13, 0.11, 0), (-0.10, 0.23, 0.18, 0), (-0.03, 0.285, 0.245, -0.005), (0.05, 0.292, 0.268, -0.015), (0.085, 0.27, 0.25, -0.015)], cloth, p, 40)
    box_uv(hips, 0.30)

    # legs: shorts to the knee, bare shins, small chappals
    for q in (-1, 1):
        side = "L" if q < 0 else "R"
        g = empty(f"BOY_leg_{side}_pivot", (q * 0.135, 0, hz - 0.05), root)
        o = turned(f"Boy shorts leg {side}", [(0.06, 0.07, 0.08, 0), (0.03, 0.12, 0.14, 0), (-0.05, 0.138, 0.158, 0), (-0.175, 0.150, 0.158, 0), (-0.195, 0.146, 0.154, 0), (-0.19, 0.12, 0.13, 0)], cloth, g, 32)
        box_uv(o, 0.30)
        cyl("Boy thigh", (0, 0, -0.14), 0.066, 0.16, sk, g, bev=0, r2=0.08)
        k = empty(f"BOY_knee_{side}_pivot", (0, 0, -0.215), g)
        ball("Boy knee", (0, 0, 0), 0.068, sk, k, seg=24)
        cyl("Boy shin", (0, 0, -0.085), 0.053, 0.17, sk, k, bev=0, r2=0.064)
        ball("Boy foot", (0, -0.045, -0.170), (0.072, 0.128, 0.047), sk, k, seg=32)
        c = cyl("Boy chappal", (0, -0.045, -0.208), 0.085, 0.034, sole, k, bev=0.01)
        c.scale = (1, 1.68, 1)
        tor("Boy chappal strap", (0, -0.085, -0.168), 0.074, 0.017, strap, k, (R(90), 0, 0), (1, 0.75, 1.5))

    # arms
    for q in (-1, 1):
        side = "L" if q < 0 else "R"
        a = empty(f"BOY_arm_{side}_pivot", (q * 0.225, 0, 0.445), p, (0, R(-q * 24), 0))
        ball("Boy shoulder", (0, 0, 0), 0.071, sk, a, seg=32)
        cyl("Boy upper arm", (0, 0, -0.20 * A), 0.052, 0.40 * A, sk, a, bev=0, r2=0.066)
        e = empty(f"BOY_elbow_{side}_pivot", (0, 0, -0.40 * A), a)
        ball("Boy elbow", (0, 0, 0), 0.053, sk, e, seg=32)
        cyl("Boy forearm", (0, 0, -0.18 * A), 0.044, 0.36 * A, sk, e, bev=0, r2=0.052)
        ball("Boy palm", (0, 0, -0.42 * A), (0.050, 0.060, 0.058), sk, e, seg=32)
        for x, ln in ((0.062, 0.10), (0, 0.115), (-0.062, 0.095)):
            taper("Boy finger", [(0, x * A, -0.45 * A), (0, x * 1.1 * A, (-0.45 - ln * 0.6) * A), (0, x * 1.1 * A, (-0.45 - ln) * A), (0, x * 1.05 * A, (-0.465 - ln) * A)], [0.022, 0.022, 0.020, 0.008], sk, e)
        taper("Boy thumb", [(0, y * A, z * A) for y, z in ((-0.06, -0.38), (-0.13, -0.42), (-0.145, -0.485), (-0.143, -0.50))], [0.023, 0.023, 0.019, 0.008], sk, e)
        if q > 0:
            empty("BOY_hold", (-0.052, -0.01, -0.45 * A), e)

    # head: uncle's skull, ears, nose and eyes, with rounder cheeks
    h = empty("BOY_head_pivot", (0, -0.02, 0.565), p)
    ball("Boy head", V(0, 0, 0.40), V(0.41, 0.385, 0.43), sk, h, seg=64)
    ball("Boy jaw", V(0, -0.05, 0.21), V(0.405, 0.345, 0.245), sk, h, seg=64)
    for q in (-1, 1):
        k = 0 if q < 0 else 1
        ball("Boy ear", V(q * 0.425, -0.02, 0.33), V(0.065, 0.085, 0.115), sk, h, (0, R(q * 12), 0))
        ball("Boy ear inner", V(q * 0.455, -0.05, 0.33), V(0.036, 0.05, 0.072), sk2, h, (0, R(q * 12), 0))
        c, r = Vector(V(q * 0.155, -0.295, 0.435)), 0.145 * K
        ball("Boy eye", c, r, wh, h)
        ball(f"Boy_pupil{k}", c + Vector((0, -r * 0.965, 0)), (0.045, 0.045, 0.007), bk, h, (R(90), 0, 0))
        lid = empty(f"BOY_lid{k}_pivot", c, h, (-1.25, 0, 0))
        hemi(f"Boy eyelid{k}", (0, 0, 0), r * 1.09, sk2, lid, (0, 0, 0), 0.014)
        b = empty(f"BOY_brow{k}_pivot", V(q * 0.165, -0.372, 0.645), h)
        taper("Boy brow", [V(*c) for c in ((-q * 0.09, -0.012, -0.006), (-q * 0.03, -0.022, 0.014), (q * 0.05, 0.0, 0.012), (q * 0.115, 0.045, -0.016))], [0.017, 0.025, 0.022, 0.007], hair, b)
        ball("Boy cheek", V(q * 0.245, -0.235, 0.215), V(0.155, 0.135, 0.13), sk, h)
    ball("Boy nose", V(0, -0.435, 0.29), V(0.085, 0.085, 0.075), sk, h)

    # hair: a thick cap, then locks lying over it and sticking out
    ball("Boy hair cap", V(0, 0.075, 0.50), V(0.445, 0.405, 0.405), hair, h, seg=48)
    locks = [  # root, middle, tip, thickness
        ((-0.06, -0.16, 0.86), (-0.17, -0.31, 0.86), (-0.28, -0.35, 0.735), 0.085),
        ((0.02, -0.17, 0.87), (-0.02, -0.34, 0.87), (-0.12, -0.39, 0.755), 0.085),
        ((0.06, -0.15, 0.87), (0.14, -0.32, 0.87), (0.05, -0.39, 0.77), 0.080),
        ((0.13, -0.12, 0.85), (0.26, -0.28, 0.84), (0.23, -0.36, 0.735), 0.085),
        ((0.20, -0.06, 0.82), (0.36, -0.20, 0.70), (0.375, -0.245, 0.575), 0.080),
        ((-0.18, -0.08, 0.83), (-0.34, -0.22, 0.70), (-0.385, -0.225, 0.56), 0.080),
        ((-0.05, 0.02, 0.86), (-0.10, 0.02, 1.00), (-0.21, -0.02, 1.055), 0.075),
        ((0.03, 0.08, 0.86), (0.06, 0.09, 1.03), (0.00, 0.06, 1.125), 0.075),
        ((0.12, 0.03, 0.85), (0.20, 0.02, 0.98), (0.31, -0.03, 1.02), 0.075),
        ((-0.20, 0.06, 0.78), (-0.35, 0.06, 0.86), (-0.46, 0.02, 0.84), 0.075),
        ((0.24, 0.08, 0.76), (0.39, 0.08, 0.81), (0.49, 0.04, 0.76), 0.075),
        ((-0.34, 0.12, 0.60), (-0.46, 0.14, 0.60), (-0.53, 0.12, 0.53), 0.070),
        ((0.34, 0.12, 0.58), (0.46, 0.14, 0.56), (0.52, 0.12, 0.48), 0.070),
        ((0.0, 0.36, 0.60), (-0.06, 0.49, 0.50), (-0.05, 0.54, 0.38), 0.085),
        ((-0.20, 0.30, 0.45), (-0.27, 0.40, 0.30), (-0.30, 0.42, 0.18), 0.085),
        ((0.20, 0.30, 0.45), (0.25, 0.41, 0.30), (0.24, 0.43, 0.17), 0.085),
        ((0.0, 0.38, 0.40), (0.02, 0.44, 0.25), (-0.03, 0.44, 0.13), 0.085),
    ]
    for z, n, turn in ((0.74, 5, 0.0), (0.60, 7, 0.4), (0.44, 8, 0.1)):  # tufts lying down the back
        for i in range(n):
            g = R(12 + 156 * (i + 0.5 + 0.3 * math.sin(3 * i + z * 20)) / n)
            w = math.sqrt(1 - ((z - 0.50) / 0.405) ** 2)
            c = Vector((0.445 * w * math.cos(g), 0.075 + 0.405 * w * math.sin(g), z))
            o = Vector((math.cos(g), math.sin(g), 0))
            locks.append((c + o * -0.05 + Vector((0, 0, 0.06)), c + o * 0.035 + Vector((turn * 0.05, 0, -0.06)), c + o * 0.06 + Vector((0.05 * math.sin(5 * i), 0, -0.20)), 0.085))
    for a, m, t, w in locks:
        a, m, t = Vector(V(*a)), Vector(V(*m)), Vector(V(*t))
        taper("Boy lock", [a, a.lerp(m, 0.6), m, m.lerp(t, 0.6), t], [w * K * f for f in (0.8, 1.05, 1.0, 0.62, 0.08)], hair, h)

    # the moustache he will have at 16
    u = empty("BOY_moustache_pivot", V(0, -0.405, 0.175), h)
    for q in (-1, 1):
        taper("Boy moustache", [V(*c) for c in ((q * 0.012, -0.012, 0.012), (q * 0.07, -0.022, 0.018), (q * 0.14, 0.004, -0.002), (q * 0.20, 0.045, -0.028))], [0.010, 0.017, 0.013, 0.003], hair, u)
    u.scale = (0, 0, 0)

    # big grin on the curve of the jaw, one front tooth gone (screen right)
    hinge = Vector(V(0, -0.17, 0.135))
    j = empty("BOY_mouth_pivot", hinge, h)

    def face(x, z, out=0.0):  # a point on the jaw, given from the hinge
        q = max(z, -0.045) + hinge.z
        y = -0.05 * K - 0.345 * K * math.sqrt(max(0.05, 1 - (x / (0.405 * K)) ** 2 - ((q - 0.21 * K) / (0.245 * K)) ** 2))
        return Vector((x, y - out - hinge.y, z))

    W, n = 0.108, 20
    top = [(W * (2 * i / n - 1), 0.012 + 0.024 * (2 * i / n - 1) ** 2) for i in range(n + 1)]
    low = [(x, z - 0.098 * math.sqrt(max(0, 1 - (x / W) ** 2)) ** 1.15) for x, z in top]
    v, rows = [], 8
    for (x, z0), (_, z1) in zip(top, low):
        v += [face(x, z0 + (z1 - z0) * r / rows, 0.012) for r in range(rows + 1)]
    m = len(v)
    v += [Vector((p.x, p.y + 0.09, p.z)) for p in v]
    e = rows + 1
    f = [(i * e + r, i * e + r + 1, (i + 1) * e + r + 1, (i + 1) * e + r) for i in range(n) for r in range(rows)]
    f += [(i * e + r, (i + 1) * e + r, m + (i + 1) * e + r, m + i * e + r) for i in range(n) for r in (0, rows)]
    me = bpy.data.meshes.new("Boy mouth")
    me.from_pydata(v, [], f)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Boy mouth", me)
    bpy.context.collection.objects.link(o)
    fin(o, "Boy mouth", mo, j)
    taper("Boy lip", [face(x, z, 0.012) for x, z in top + low[-2:0:-1] + top[:2]], [0.0085] * (2 * n + 2), sk2, j)
    ball("Boy tongue", face(0, -0.064, 0.008), (0.050, 0.014, 0.018), tn, j)
    for x, w, t in ((-0.066, 0.033, 0.026), (-0.0235, 0.046, 0.042), (0.064, 0.034, 0.028)):
        c = face(x, 0.012 + 0.024 * (x / W) ** 2 - t / 2, 0.014)
        box("Boy tooth", c, (w, 0.020, t), tt, j, (0, 0, x * 2.2), bev=0.006)
    return root


def samosa():
    """One fat samosa on its base, 0.8 wide, 0.66 tall, faces -y. SAMOSA_whole_pivot (scale 1) and SAMOSA_bite_pivot (scale 0) swap: whole or bitten."""
    import random

    rng = random.Random(4)
    im = Image.new("RGB", (256, 256), (186, 112, 42))
    d = ImageDraw.Draw(im)
    for _ in range(150):  # fried patches, tiling
        x, y, r = rng.randrange(256), rng.randrange(256), rng.randrange(6, 24)
        c = rng.choice(((158, 86, 28), (204, 134, 56), (142, 74, 24), (212, 146, 68)))
        for ax in (-256, 0, 256):
            for ay in (-256, 0, 256):
                d.ellipse((x + ax - r, y + ay - r * 0.8, x + ax + r, y + ay + r * 0.8), fill=c)
    from PIL import ImageFilter

    big = Image.new("RGB", (768, 768))
    for i in range(9):
        big.paste(im, (i % 3 * 256, i // 3 * 256))
    crust = picmat("Samosa crust", big.filter(ImageFilter.GaussianBlur(7)).crop((256, 256, 512, 512)), 0.42, coat=0.25)
    rimm, bub = mat("Samosa rim", (0.46, 0.19, 0.04), 0.42, coat=0.25), mat("Samosa bubble", (0.58, 0.28, 0.075), 0.36, coat=0.4)
    pale, fill = mat("Samosa pastry", (0.86, 0.60, 0.28), 0.7), mat("Samosa potato", (0.66, 0.50, 0.07), 0.7)
    pea, chilli = mat("Samosa pea", (0.17, 0.42, 0.05), 0.4, coat=0.3), mat("Samosa masala", (0.62, 0.10, 0.03), 0.5)
    H, a0, seg = 0.66, 0.250, 96

    def edge(th, p=7):  # a rounded triangle: flat side to the front, corners left, right and back
        return a0 * sum(max(0, math.cos(th - R(q))) ** p for q in (-90, 30, 150)) ** (-1 / p)

    def skin(th, t):
        k = (1 - t ** 1.45) ** 0.86 * (1 - 0.14 * max(0, 1 - t / 0.07) ** 2)
        r = edge(th, 7 - 2.5 * t) * k * (1 + 0.012 * math.sin(5 * th + 9 * t) + 0.010 * math.sin(11 * th - 14 * t))
        return Vector((r * math.cos(th) + 0.035 * t * t, r * math.sin(th), H * t))

    def mesh(name, v, f, m, par):
        me = bpy.data.meshes.new(name)
        me.from_pydata(v, [], f)
        o = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(o)
        return fin(o, name, m, par)

    def body(name, m, par, k=1.0):
        T = [0, 0.02, 0.05, 0.1] + [0.1 + 0.8 * i / 22 for i in range(1, 23)] + [0.93, 0.955, 0.975, 0.99, 0.997]
        v = [skin(i * math.tau / seg, t) for t in T for i in range(seg)] + [Vector((0, 0, 0)), Vector((0.035, 0, H))]
        v = [Vector((q.x * k, q.y * k, q.z * k + (1 - k) * 0.3)) for q in v]
        n = len(T)
        f = [(r * seg + i, r * seg + (i + 1) % seg, (r + 1) * seg + (i + 1) % seg, (r + 1) * seg + i) for r in range(n - 1) for i in range(seg)]
        f += [((i + 1) % seg, i, n * seg) for i in range(seg)] + [((n - 1) * seg + i, (n - 1) * seg + (i + 1) % seg, n * seg + 1) for i in range(seg)]
        return mesh(name, v, f, m, par)

    def rim(par):  # the pinched edge around the base
        fine = [skin(i * math.tau / 2000, 0.05) for i in range(2001)]
        run = [0]
        for q, w in zip(fine, fine[1:]):
            run.append(run[-1] + (w - q).length)
        N, M, v, i = 34 * 8, 10, [], 0
        for s in range(N):
            while run[i + 1] < run[-1] * s / N:
                i += 1
            c = fine[i]
            out = Vector((c.x, c.y, 0)).normalized()
            for j in range(M):
                g = j * math.tau / M
                wave = math.cos(s * math.tau / 8 - g)  # leaning pinches, like a twisted rope
                v.append(Vector((c.x, c.y, 0.045)) + out * (0.012 + (0.036 + 0.008 * wave) * math.cos(g)) + Vector((0, 0, (0.027 + 0.007 * wave) * math.sin(g))))
        f = [(s * M + j, ((s + 1) % N) * M + j, ((s + 1) % N) * M + (j + 1) % M, s * M + (j + 1) % M) for s in range(N) for j in range(M)]
        return mesh("Samosa crimp", v, f, rimm, par)

    def cut(o, balls, m):
        """Bite balls out of a shape; the cut face gets material m."""
        for c, r in balls:
            b = ball("Bite", c, r, m, seg=40)
            k = o.modifiers.new("b", "BOOLEAN")
            k.operation, k.object, k.solver = "DIFFERENCE", b, "EXACT"
            k.material_mode = "TRANSFER"
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier="b")
            bpy.data.objects.remove(b)

    spots = []
    while len(spots) < 40:
        th, t, r = rng.uniform(0, math.tau), rng.uniform(0.14, 0.86), rng.choice((0.010, 0.013, 0.017, 0.023))
        c = skin(th, t)
        if all((c - q).length > r + w + 0.02 for q, w in spots):
            spots.append((c * (1 - 0.35 * r / c.length), r))

    def bubbles(par, skip=()):
        obs = [ball("Bubble", c, (r, r, r), bub, seg=12) for c, r in spots if all((c - Vector(q)).length > w + r for q, w in skip)]
        bpy.ops.object.select_all(action="DESELECT")
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.join()
        o = bpy.context.object
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        fin(o, "Samosa bubbles", bub, par)

    root = empty("SAMOSA_root", (0, 0, 0))
    w = empty("SAMOSA_whole_pivot", (0, 0, 0), root)
    box_uv(body("Samosa", crust, w), 0.55)
    rim(w)
    bubbles(w)

    b = empty("SAMOSA_bite_pivot", (0, 0, 0), root)
    bites = [((-0.13, -0.19, 0.60), 0.16), ((0.05, -0.23, 0.52), 0.17), ((0.21, -0.15, 0.57), 0.17), ((0.05, 0.0, 0.69), 0.20)]
    o = body("Samosa bitten", crust, b)
    box_uv(o, 0.55)
    cut(o, bites, pale)
    o = body("Samosa filling", fill, b, 0.90)
    cut(o, [((x, y - 0.012, z + 0.012), r - 0.012) for (x, y, z), r in bites], fill)
    rim(b)
    bubbles(b, bites)
    # lumps of potato, peas and masala sitting on the bitten face
    bpy.context.view_layer.update()
    tree = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    n, used = 0, []
    for _ in range(400):
        x, z = rng.uniform(-0.18, 0.22), rng.uniform(0.32, 0.60)
        hit, at, no, _i = tree.ray_cast(Vector((x, -1, z + 0.5)), Vector((0, 1, -0.5)).normalized())
        if not hit or not any(abs((at - Vector((c[0], c[1] - 0.012, c[2] + 0.012))).length - (r - 0.012)) < 0.004 for c, r in bites):
            continue
        if any((at - q).length < 0.052 for q in used):
            continue
        used.append(at)
        m, r = ((pea, 0.030), (fill, 0.034), (chilli, 0.011), (fill, 0.028), (pea, 0.027), (chilli, 0.012))[n % 6]
        ball("Samosa bit", at, (r, r, r * 0.9), m, b, seg=16)
        n += 1
        if n == 16:
            break
    b.scale = (0, 0, 0)
    return root


def toilet():
    """A plain western toilet. Closed lid top z = 0.80, centre at the origin, tank behind. TOILET_lid_pivot x = -95 degrees is open."""
    c, c2 = mat("Ceramic", (0.93, 0.95, 0.97), 0.12, coat=1), mat("Ceramic seat", (0.80, 0.90, 0.98), 0.2, coat=0.8)
    ch, w = mat("Chrome", (0.80, 0.82, 0.85), 0.15, 1), mat("Water blue", (0.03, 0.42, 0.92), 0.12, coat=0.8)
    r = empty("TOILET_root", (0, 0, 0))
    turned("Bowl", [(0, 0.27, 0.36, 0.10), (0.05, 0.29, 0.38, 0.10), (0.22, 0.22, 0.31, 0.10), (0.42, 0.36, 0.44, 0.0), (0.60, 0.45, 0.54, -0.03), (0.68, 0.46, 0.56, -0.03)], c, r, 48)
    seat = empty("TOILET_seat_pivot", (0, 0.45, 0.71), r)
    tor("Seat", (0, -0.48, 0), 0.38, 0.065, c2, seat, sc=(1.02, 1.28, 0.7))
    ball("Bowl water", (0, -0.03, 0.655), (0.36, 0.46, 0.035), w, r)
    lid = empty("TOILET_lid_pivot", (0, 0.45, 0.755), r)
    turned("Toilet lid", [(-0.02, 0.44, 0.55, -0.48), (0.0, 0.455, 0.565, -0.48), (0.03, 0.445, 0.555, -0.48), (0.045, 0.40, 0.50, -0.48)], c2, lid, 48)
    box("Tank", (0, 0.72, 1.12), (0.98, 0.36, 0.78), c, r, bev=0.08)
    box("Tank lid", (0, 0.71, 1.54), (1.06, 0.44, 0.09), c, r, bev=0.035)
    b = empty("TOILET_button_pivot", (0, 0.70, 1.585), r)
    cyl("Flush button", (0, 0, 0.015), 0.10, 0.05, ch, b, bev=0.012)
    return r


def bathroom():
    """Gupta uncle's tiny bathroom. Back wall y = 1.6, toilet at the origin, window ledge at (0.95, 1.35, 3.35), 1.5 wide and 1.6 high."""
    wall, floor = picmat("Bath tile", tile_picture((74, 190, 190), (214, 243, 238)), 0.25, 0.4), picmat("Bath floor", tile_picture((240, 226, 196), (196, 170, 130)), 0.4)
    white, sky = mat("Bath white", (0.95, 0.95, 0.92), 0.5), mat("Bath sky", (0.55, 0.80, 1), 1, emit=0.9)
    paint = mat("Bath paint", (0.99, 0.80, 0.50), 0.9)
    r = empty("BATHROOM_root", (0, 0, 0))
    X, Z, W, H = 0.95, 3.35, 1.5, 1.6
    # wall in four pieces round the window
    for n, (x0, x1, z0, z1), m in (
        ("Wall low", (-4, 4, 0, 3.0), wall), ("Wall l", (-4, X - W / 2, 3.0, Z + H), paint), ("Wall r", (X + W / 2, 4, 3.0, Z + H), paint),
        ("Wall under", (X - W / 2, X + W / 2, 3.0, Z), paint), ("Wall top", (-4, 4, Z + H, 7.5), paint),
    ):  # fmt: skip
        o = box(n, ((x0 + x1) / 2, 1.75, (z0 + z1) / 2), (x1 - x0, 0.3, z1 - z0), m, r, bev=0)
        for p in o.data.polygons:
            p.use_smooth = False
        box_uv(o, 0.42)
    box("Tile edge", (0, 1.57, 3.0), (8, 0.10, 0.10), white, r, bev=0.02)
    o = box("Bath floor", (0, -2, -0.05), (8, 7.4, 0.1), floor, r, bev=0)
    for p in o.data.polygons:
        p.use_smooth = False
    box_uv(o, 0.8)
    for x in (X - W / 2, X + W / 2):
        box("Window side", (x, 1.60, Z + H / 2), (0.12, 0.22, H + 0.12), white, r, bev=0.02)
    box("Window head", (X, 1.60, Z + H), (W + 0.12, 0.22, 0.12), white, r, bev=0.02)
    box("Window ledge", (X, 1.35, Z - 0.05), (W + 0.3, 0.75, 0.10), white, r, bev=0.025)
    box("Window sky", (X, 2.6, Z + H / 2), (W + 2, 0.05, H + 2), sky, r, bev=0)
    # tap, bucket and mug
    ch = mat("Chrome", (0.80, 0.82, 0.85), 0.15, 1)
    tube("Tap", [(-1.45, 1.6, 1.25), (-1.45, 1.35, 1.27), (-1.45, 1.25, 1.22), (-1.45, 1.24, 1.08)], 0.055, ch, r)
    cyl("Tap knob", (-1.45, 1.42, 1.38), 0.09, 0.06, ch, r)
    red, blue = mat("Bucket red", (0.88, 0.10, 0.10), 0.35, coat=0.4), mat("Mug blue", (0.10, 0.30, 0.90), 0.35, coat=0.4)
    cyl("Bucket", (-1.45, 0.85, 0.36), 0.30, 0.72, red, r, r2=0.40)
    tor("Bucket rim", (-1.45, 0.85, 0.72), 0.40, 0.03, red, r)
    cyl("Bucket water", (-1.45, 0.85, 0.69), 0.37, 0.03, mat("Water blue", (0.03, 0.42, 0.92), 0.12, coat=0.8), r, bev=0)
    cyl("Mug", (-1.32, 0.70, 0.80), 0.11, 0.20, blue, r, (R(12), R(14), 0), r2=0.13)
    return r


def gali():
    """A narrow Delhi lane seen from the front. Uncle's one-room house in the middle (x -1.5 to 1.5, y 0 to 3, roof z = 2.9). Five manholes: GALI_lid0_pivot to GALI_lid4_pivot. GALI_roof_pivot lifts off."""
    r = empty("GALI_root", (0, 0, 0))
    cols = [(0.98, 0.45, 0.42), (0.25, 0.72, 0.72), (1, 0.72, 0.2), (0.62, 0.5, 0.9), (0.4, 0.75, 0.45), (0.98, 0.6, 0.7)]
    ms = [mat(f"Gali{i}", c, 0.85) for i, c in enumerate(cols)]
    cap, win, door = mat("Cap", (0.95, 0.93, 0.88), 0.8), mat("Window", (0.08, 0.2, 0.35), 0.15), mat("Gali door", (0.40, 0.20, 0.08), 0.6)
    road, iron = mat("Gali road", (0.36, 0.33, 0.31), 0.95), mat("Manhole iron", (0.16, 0.17, 0.20), 0.45, 0.6)
    box("Road", (0, -4, -0.05), (60, 60, 0.1), road, r, bev=0)

    def house(x, y, w, h, m, d=3.0):
        box("H", (x, y + d / 2, h / 2), (w, d, h), m, r, bev=0.04)
        box("Hc", (x, y + d / 2, h + 0.06), (w + 0.15, d + 0.15, 0.14), cap, r, bev=0.02)
        for a in (-0.25, 0.25):
            z = 1.5
            while z < h - 0.4:
                box("win", (x + a * w, y - 0.02, z), (0.5, 0.06, 0.6), win, r, bev=0)
                box("sill", (x + a * w, y - 0.08, z - 0.36), (0.64, 0.16, 0.07), cap, r, bev=0)
                z += 1.3
        box("door", (x, y - 0.02, 0.5), (0.55, 0.06, 1.0), door, r, bev=0)

    random.seed(12)
    for q in (-1, 1):
        x = q * 2.75
        for i, (w, h) in enumerate(((2.3, 4.4), (2.2, 5.6), (2.4, 4.9))):
            house(x + q * 2.45 * i, 0.4 + i * 0.6, w, h, ms[(i + (3 if q > 0 else 0)) % 6])
    for i in range(9):
        house(-9 + i * 2.3, 6.5, 2.15, 5.4 + random.random() * 2.2, ms[(i * 5 + 1) % 6])
    # uncle's house: open box, so he can come out of the top
    m = mat("Uncle wall", (1, 0.86, 0.55), 0.85)
    for n, l, s in (("f", (0, 0.1, 1.45), (3.0, 0.2, 2.9)), ("b", (0, 2.9, 1.45), (3.0, 0.2, 2.9)), ("l", (-1.4, 1.5, 1.45), (0.2, 3.0, 2.9)), ("r", (1.4, 1.5, 1.45), (0.2, 3.0, 2.9))):
        box("U" + n, l, s, m, r, bev=0.02)
    box("U door", (-0.72, -0.02, 0.85), (0.8, 0.08, 1.7), mat("Uncle door", (0.05, 0.42, 0.42), 0.6), r, bev=0.02)
    box("U window", (0.70, -0.02, 1.35), (0.8, 0.08, 0.7), win, r, bev=0.02)
    box("U sill", (0.70, -0.09, 0.95), (1.0, 0.2, 0.08), cap, r, bev=0.02)
    box("Name plate", (0, -0.05, 2.35), (2.1, 0.10, 0.52), mat("Plate", (0.98, 0.97, 0.92), 0.5), r, bev=0.03)
    txt("Name", "GUPTA NIWAS", (0, -0.12, 2.34), 0.33, mat("Plate ink", (0.70, 0.05, 0.06), 0.5), r, ex=0.012, bev=0)
    top = empty("GALI_roof_pivot", (0, 1.5, 2.95), r)
    box("U roof", (0, 0, 0.05), (3.3, 3.3, 0.16), cap, top, bev=0.03)
    for i, (x, y) in enumerate(((-2.25, -1.2), (2.30, -1.6), (-2.05, -3.4), (2.10, -4.0), (-1.75, -5.8))):
        cyl("Hole", (x, y, 0.006), 0.40, 0.02, mat("Hole", (0.01, 0.01, 0.015), 1), r, bev=0)
        tor("Hole ring", (x, y, 0.01), 0.45, 0.05, iron, r)
        p = empty(f"GALI_lid{i}_pivot", (x, y, 0.05), r)
        cyl("Manhole", (0, 0, 0), 0.42, 0.07, iron, p, bev=0.015)
        for a in range(6):
            box("Rib", (math.cos(a * math.pi / 3) * 0.22, math.sin(a * math.pi / 3) * 0.22, 0.04), (0.2, 0.05, 0.03), iron, p, (0, 0, a * math.pi / 3), 0)
    return r


# ---------- paper to the Moon ----------
def edge_picture(seed=1):
    """The side of a stack of paper: thin uneven lines."""
    rnd = random.Random(seed)
    im = Image.new("RGB", (64, 256), (247, 240, 222))
    d = ImageDraw.Draw(im)
    y = 0
    while y < 256:
        c = rnd.choice(((214, 202, 176), (228, 218, 194), (196, 184, 160)))
        d.rectangle((0, y, 63, y + rnd.choice((1, 1, 2))), fill=c)
        y += rnd.choice((6, 8, 10))
    return im


def paper_stack():
    """A stack of folded paper, 1 x 1 x 1, base at z = 0. Scale STACK_root on z: the lines on its side stretch with it."""
    r = empty("STACK_root", (0, 0, 0))
    m = picmat("Paper edge", edge_picture(), 0.85)
    o = box("Stack", (0, 0, 0.5), (1, 1, 1), m, r, bev=0)
    for p in o.data.polygons:
        p.use_smooth = False
    box_uv(o, 1.0)
    return r


def moon():
    """Toy Moon, radius 1, with craters."""
    a, b = mat("Moon", (0.46, 0.455, 0.44), 0.95), mat("Moon crater", (0.27, 0.265, 0.26), 0.95)
    r = empty("MOON_root", (0, 0, 0))
    ball("Moon", (0, 0, 0), 1, a, r, seg=64)
    random.seed(6)
    for i in range(26):
        d = Vector((random.gauss(0, 1), random.gauss(-0.5, 1), random.gauss(0, 1))).normalized()
        s = random.uniform(0.07, 0.22)
        q = d.to_track_quat("Z", "Y").to_euler()
        ball("Crater", d * 0.985, (s, s, 0.022), b, r, q, 24)
        tor("Crater rim", d * 0.995, s, 0.018, a, r, q)
    return r


def moon_ground():
    """The Moon's surface: a wide gentle dome (top at z = 0) with craters and rocks. Stars are behind it."""
    a, b = mat("Moon", (0.46, 0.455, 0.44), 0.95), mat("Moon crater", (0.27, 0.265, 0.26), 0.95)
    r = empty("MOONGROUND_root", (0, 0, 0))
    ball("Ground dome", (0, 4, -40), 40, a, r, seg=128)
    z = lambda x, y: math.sqrt(max(0, 1600 - x * x - (y - 4) ** 2)) - 40
    random.seed(21)
    for x, y, s in ((-2.6, -1.4, 0.5), (2.7, 0.6, 0.7), (-3.0, 3.4, 0.9), (0.6, 5.5, 1.1), (3.9, 5.0, 0.8), (-1.0, -3.4, 0.6), (1.9, -2.7, 0.4), (-5, 7.5, 1.4), (4.5, 9, 1.3), (-0.8, 9.5, 0.9)):
        ball("Crater", (x, y, z(x, y)), (s, s, 0.02), b, r, seg=32)
        tor("Crater rim", (x, y, z(x, y)), s, 0.07, a, r, sc=(1, 1, 0.8))
    for i in range(16):
        x, y, s = random.uniform(-4.5, 4.5), random.uniform(-3, 9), random.uniform(0.05, 0.16)
        if abs(x) > 1.6:
            ball("Rock", (x, y, z(x, y) + s * 0.3), (s, s * 0.9, s * 0.7), b, r, seg=10)
    return r


def stars():
    """A few hundred small stars on a far wall, y = 60."""
    r = empty("STARS_root", (0, 0, 0))
    m = mat("Star", (1, 0.98, 0.9), 1, emit=3)
    random.seed(9)
    v, f = [], []
    for i in range(420):
        x, z, s = random.uniform(-45, 45), random.uniform(-45, 65), random.choice((0.07, 0.07, 0.1, 0.16))
        k = len(v)
        v += [(x, 60, z + s), (x + s, 60, z), (x, 60, z - s), (x - s, 60, z)]
        f.append((k + 3, k + 2, k + 1, k))
    me = bpy.data.meshes.new("Stars")
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new("Stars", me)
    bpy.context.collection.objects.link(o)
    fin(o, "Stars", m, r, False)
    return r


def sarkari_counter():
    """A one-window government office. Faces -y, desk top z = 1.35, window x -0.95 to 0.95, z 1.4 to 3.1. COUNTER_shutter_pivot: z 0 is shut, 1.72 is open. COUNTER_bell_pivot squashes."""
    g, g2 = mat("Office green", (0.32, 0.52, 0.40), 0.8), mat("Office cream", (0.93, 0.88, 0.72), 0.85)
    wood, steel = mat("Office wood", (0.42, 0.22, 0.09), 0.55), mat("Office steel", (0.62, 0.65, 0.68), 0.35, 0.8)
    dark, paper = mat("Office dark", (0.16, 0.13, 0.11), 0.95), mat("Office paper", (0.95, 0.91, 0.80), 0.9)
    r = empty("OFFICE_root", (0, 0, 0))
    box("Front low", (0, 0, 0.65), (3.3, 0.24, 1.3), g, r, bev=0.03)
    box("Dado", (0, -0.13, 1.18), (3.3, 0.04, 0.10), g2, r, bev=0)
    for x in (-1.32, 1.32):
        box("Front side", (x, 0, 2.25), (0.66, 0.24, 1.9), g2, r, bev=0.03)
    box("Front top", (0, 0, 3.55), (3.3, 0.24, 0.8), g2, r, bev=0.03)
    for x in (-1.58, 1.58):
        box("Side", (x, 1.0, 1.95), (0.14, 2.0, 3.9), g2, r, bev=0)
    box("Back", (0, 2.0, 1.95), (3.3, 0.14, 3.9), dark, r, bev=0)
    box("Roof", (0, 0.95, 3.99), (3.7, 2.5, 0.14), wood, r, bev=0.03)
    box("Desk", (0, -0.12, 1.37), (2.3, 0.85, 0.10), wood, r, bev=0.03)
    box("Sign", (0, -0.17, 3.58), (2.7, 0.10, 0.58), mat("Sign blue", (0.02, 0.12, 0.42), 0.5), r, bev=0.03)
    txt("Sign text", "SARKARI DAFTAR", (0, -0.24, 3.57), 0.34, mat("Sign white", (1, 1, 1), 0.5), r, ex=0.012, bev=0)
    # files stacked behind the window and beside it
    random.seed(5)
    for x0, y0, n, z0 in ((-1.05, 0.9, 13, 1.35), (1.1, 1.0, 11, 1.35), (1.35, -0.42, 7, 0.0), (-1.38, -0.42, 10, 0.0)):
        for i in range(n):
            c = random.choice(((0.75, 0.13, 0.10), (0.90, 0.62, 0.15), (0.16, 0.36, 0.60), (0.80, 0.70, 0.50)))
            box("File", (x0 + random.uniform(-0.04, 0.04), y0, z0 + 0.06 + i * 0.12), (0.50, 0.38, 0.055), mat(f"File{c[0]}", c, 0.8), r, (0, 0, random.uniform(-0.18, 0.18)), 0)
            box("Sheets", (x0, y0, z0 + 0.115 + i * 0.12), (0.46, 0.34, 0.06), paper, r, (0, 0, random.uniform(-0.12, 0.12)), 0)
    s = empty("COUNTER_shutter_pivot", (0, 0.04, 1.42), r)
    for i in range(12):
        box("Slat", (0, 0, 0.075 + i * 0.145), (1.98, 0.05, 0.135), steel, s, bev=0.02)
    box("Slat bar", (0, -0.02, 0.03), (1.98, 0.08, 0.08), wood, s, bev=0.02)
    b = empty("COUNTER_bell_pivot", (0.72, -0.34, 1.42), r)
    cyl("Bell base", (0, 0, 0.02), 0.13, 0.04, dark, b)
    hemi("Bell", (0, 0, 0.04), (0.12, 0.12, 0.10), mat("Bell gold", (0.95, 0.68, 0.18), 0.2, 1), b, (0, 0, 0), 0.01)
    cyl("Bell knob", (0, 0, 0.16), 0.022, 0.05, dark, b)
    return r


# ---------- Episode 6: the bhains, the gaaye and the village pond ----------
def clay(name, blobs, m, par, voxel=0.045, keep=0.35):
    """One smooth body from overlapping balls [(place, size) or (place, size, rotation)], given from `par`."""
    parts = [ball("Blob", b[0], b[1], None, rot=b[2] if len(b) > 2 else (0, 0, 0), seg=32) for b in blobs]
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    r = o.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size = "VOXEL", voxel
    s = o.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = 0.6, 14
    d = o.modifiers.new("d", "DECIMATE")
    d.ratio = keep
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.object
    o.data.name = name
    return fin(o, name, m, par)


def bovine(P, body, dark, pad, horn, tip, hair, desi):
    """A toy cow or buffalo. Faces -y, feet at z = 0, about 2.9 tall to the horns and 3.6 long.

    P_body_pivot carries everything except the legs. P_neck_pivot and P_head_pivot nod, P_mouth_pivot opens (turn +x),
    P_lid0/1_pivot blink, P_ear_L/R_pivot, P_tail_pivot, P_leg_FL/FR/BL/BR_pivot (L is screen left seen from the front).
    """
    T = P.title()
    white, black = mat(T + " eye", (0.97, 0.96, 0.93), 0.15, coat=0.6), mat(T + " pupil", (0.012, 0.01, 0.012), 0.2, coat=0.8)
    hoof, pink = mat(T + " hoof", (0.045, 0.035, 0.03), 0.45), mat(T + " tongue", (0.85, 0.25, 0.28), 0.4)
    ear, mouth = mat(T + " ear inner", (0.62, 0.3, 0.28), 0.7), mat(T + " mouth", (0.2, 0.02, 0.03), 0.6)
    teeth, cord = mat(T + " teeth", (0.95, 0.92, 0.82), 0.3), mat(T + " cord", (0.75, 0.03, 0.03), 0.7)
    brass = mat(T + " bell", (0.95, 0.62, 0.15), 0.22, 1)
    udder = mat(T + " udder", (0.8, 0.42, 0.4), 0.55)

    root = empty(P + "_root", (0, 0, 0))
    b = empty(P + "_body_pivot", (0, 0, 1.38), root)
    blobs = [
        ((0, 0.05, 0), (0.7, 1.08, 0.66)), ((0, -0.62, 0.02), (0.6, 0.52, 0.66)), ((0, 0.76, 0.08), (0.62, 0.48, 0.6)),
        ((0, 0.1, -0.2), (0.66, 0.85, 0.56)), ((0, -0.98, 0.24), (0.4, 0.42, 0.44)),
        ((-0.36, -0.68, -0.3), (0.25, 0.28, 0.38)), ((0.36, -0.68, -0.3), (0.25, 0.28, 0.38)),
        ((-0.38, 0.78, -0.24), (0.27, 0.34, 0.42)), ((0.38, 0.78, -0.24), (0.27, 0.34, 0.42)),
    ]  # fmt: skip
    if desi:
        blobs += [((0, -0.52, 0.66), (0.24, 0.34, 0.3)), ((0, -1.05, -0.2), (0.12, 0.36, 0.42))]
    clay(T + " body", blobs, body, b)
    if desi:  # brown patches that follow the hide
        for n, (c, s) in enumerate([((0.45, 0.25, 0.28), (0.36, 0.42, 0.34)), ((-0.47, -0.3, 0.2), (0.34, 0.36, 0.38)), ((-0.42, 0.72, 0.3), (0.34, 0.34, 0.3)), ((0.44, -0.6, -0.05), (0.3, 0.26, 0.3))]):
            ball(f"{T} patch", c, s, dark, b)
    ball(T + " udder", (0, 0.42, -0.72), (0.27, 0.3, 0.17), udder, b)
    for x in (-0.11, 0.11):
        for y in (0.32, 0.52):
            ball(T + " teat", (x, y, -0.88), (0.038, 0.038, 0.075), udder, b, seg=16)

    # ---- neck, collar and bell
    n = empty(P + "_neck_pivot", (0, -0.98, 0.3), b)
    clay(T + " neck", [((0, 0, 0), (0.4, 0.42, 0.42)), ((0, -0.24, 0.14), (0.35, 0.4, 0.37)), ((0, -0.45, 0.26), (0.32, 0.34, 0.33))], body, n)
    tor(T + " cord", (0, -0.2, 0.1), 0.385, 0.04, cord, n, (R(62), 0, 0), (1, 1.06, 1))
    ball(T + " bell top", (0, -0.42, -0.3), (0.09, 0.09, 0.07), brass, n)
    cyl(T + " bell", (0, -0.42, -0.4), 0.13, 0.17, brass, n, bev=0.02, r2=0.085)
    ball(T + " bell tongue", (0, -0.42, -0.5), 0.045, black, n, seg=16)

    # ---- head
    h = empty(P + "_head_pivot", (0, -0.42, 0.3), n)
    clay(T + " head", [
        ((0, -0.18, 0.14), (0.45, 0.42, 0.42)), ((0, -0.42, 0.06), (0.38, 0.4, 0.33)), ((0, -0.7, -0.02), (0.33, 0.33, 0.24)),
        ((-0.25, -0.36, 0.3), (0.2, 0.2, 0.17)), ((0.25, -0.36, 0.3), (0.2, 0.2, 0.17)), ((0, 0.0, 0.42), (0.3, 0.2, 0.16)),
    ], body, h, 0.035, 0.45)  # fmt: skip
    if desi:
        ball(T + " blaze", (0, -0.42, 0.28), (0.13, 0.3, 0.16), dark, h)
    ball(T + " muzzle", (0, -0.86, 0.0), (0.34, 0.24, 0.225), pad, h, seg=64)
    for s in (-1, 1):
        k = 0 if s < 0 else 1
        side = "L" if s < 0 else "R"
        ball(T + " nostril rim", (s * 0.14, -1.055, 0.075), (0.085, 0.05, 0.075), pad, h, (0, R(s * 20), 0))
        ball(T + " nostril", (s * 0.145, -1.09, 0.075), (0.05, 0.03, 0.045), black, h, (0, R(s * 20), 0), 24)
        c, r = Vector((s * 0.235, -0.5, 0.36)), 0.185
        ball(T + " eyeball", c, r, white, h)
        way = Vector((s * 0.12, -1, -0.05)).normalized()
        ball(f"{P}_pupil{k}", c + way * r * 0.95, (0.078, 0.085, 0.022), black, h, way.to_track_quat("Z", "Y").to_euler())
        ball(f"{P}_glint{k}", c + way * r * 1.06 + Vector((-0.03, 0, 0.04)), 0.019, white, h, seg=16)
        lid = empty(f"{P}_lid{k}_pivot", c, h, (R(-10), R(s * -7), 0))
        hemi(f"{T} eyelid", (0, 0, 0), r * 1.1, body if not desi else dark, lid, (0, 0, 0), 0.02)
        for q in (-1, 0, 1):  # lashes
            a = Vector((s * 0.05 + q * 0.09, -0.2, 0.012))
            taper(T + " lash", [a * 0.96, a * 1.12 + Vector((q * 0.012, 0, 0.012)), a * 1.26 + Vector((q * 0.03, 0, 0.05)), a * 1.28 + Vector((q * 0.032, 0, 0.056))], [0.014, 0.013, 0.009, 0.004], black, lid)
        e = empty(f"{P}_ear_{side}_pivot", (s * 0.4, -0.02, 0.24), h, (0, R(s * (14 if not desi else 24)), 0))
        ball(T + " ear", (s * 0.24, 0, 0), (0.27, 0.07, 0.14), body if not desi else dark, e)
        ball(T + " ear inside", (s * 0.25, -0.045, -0.005), (0.19, 0.045, 0.085), ear, e)
        if desi:
            pts = [(s * 0.17, 0.0, 0.46), (s * 0.27, 0.01, 0.64), (s * 0.33, -0.02, 0.82), (s * 0.27, -0.06, 0.98), (s * 0.25, -0.07, 1.02)]
            rad = [0.1, 0.09, 0.065, 0.035, 0.01]
        else:  # wide, swept back and curled up: the bhains outline
            pts = [(s * 0.2, 0.02, 0.44), (s * 0.5, 0.08, 0.56), (s * 0.84, 0.2, 0.6), (s * 1.04, 0.3, 0.84), (s * 0.9, 0.28, 1.12), (s * 0.68, 0.2, 1.2), (s * 0.63, 0.18, 1.2)]
            rad = [0.15, 0.145, 0.12, 0.095, 0.065, 0.03, 0.01]
        taper(f"{P}_horn{k}", pts, rad, horn, h)
        if not desi:
            for t, rr in ((0.25, 0.152), (0.45, 0.148)):
                p0 = Vector(pts[0]).lerp(Vector(pts[1]), t + 0.25)
                tor(T + " horn ring", p0, rr, 0.016, tip, h, Vector((s * 0.95, 0.15, 0.3)).to_track_quat("Z", "Y").to_euler())
    for i in range(7):  # fringe between the horns
        x = (i - 3) * 0.062
        taper(T + " fringe", [(x * 0.7, 0.02, 0.56), (x, -0.13, 0.62), (x * 1.35, -0.25, 0.54), (x * 1.5, -0.3, 0.44 + 0.03 * (i % 2))], [0.05, 0.065, 0.05, 0.012], hair, h)

    # ---- mouth: a jaw on a hinge
    ball(T + " mouth roof", (0, -0.78, -0.12), (0.25, 0.26, 0.09), mouth, h)
    j = empty(P + "_mouth_pivot", (0, -0.42, -0.14), h)
    ball(T + " jaw", (0, -0.32, -0.08), (0.265, 0.34, 0.115), pad, j)
    ball(T + " jaw inside", (0, -0.33, -0.015), (0.225, 0.29, 0.07), mouth, j)
    ball(T + " tongue", (0, -0.36, 0.02), (0.14, 0.24, 0.045), pink, j)
    for x in (-0.065, 0.065):
        box(T + " tooth", (x, -0.59, 0.045), (0.11, 0.05, 0.1), teeth, j, bev=0.02)

    # ---- tail and legs
    t = empty(P + "_tail_pivot", (0, 1.2, 0.36), b)
    taper(T + " tail", [(0, -0.06, 0), (0, 0.12, 0.02), (0, 0.24, -0.25), (0, 0.24, -0.7), (0, 0.27, -0.95)], [0.07, 0.06, 0.045, 0.036, 0.03], body, t)
    clay(T + " tail tuft", [((0, 0.27, -1.0), (0.075, 0.075, 0.13)), ((0, 0.29, -1.15), (0.055, 0.055, 0.12))], hair, t, 0.03)
    for y, a in ((-0.68, "F"), (0.78, "B")):
        for s in (-1, 1):
            g = empty(f"{P}_leg_{a}{'L' if s < 0 else 'R'}_pivot", (s * 0.37, y, 0.98), root)
            clay(T + " leg", [((0, 0, 0), (0.24, 0.27, 0.3)), ((0, 0, -0.25), (0.19, 0.2, 0.3)), ((0, 0, -0.5), (0.165, 0.17, 0.26)), ((0, 0, -0.7), (0.165, 0.17, 0.16))], body, g)
            cyl(T + " hoof", (0, -0.02, -0.89), 0.2, 0.18, hoof, g, bev=0.035, r2=0.17)
            box(T + " hoof split", (0, -0.2, -0.9), (0.025, 0.06, 0.17), black, g, bev=0.005)
    return root


def bhains():
    """The bhains (water buffalo): slate black, wide curled horns, half-shut bored eyes. See bovine()."""
    return bovine(
        "BHAINS",
        mat("Bhains hide", (0.052, 0.056, 0.078), 0.42, sheen=0.3, coat=0.25),
        None,
        mat("Bhains muzzle", (0.2, 0.17, 0.2), 0.35, coat=0.4),
        mat("Bhains horn", (0.11, 0.1, 0.1), 0.32, coat=0.5),
        mat("Bhains horn ring", (0.2, 0.18, 0.17), 0.4),
        mat("Bhains hair", (0.028, 0.02, 0.02), 0.7),
        False,
    )


def gaaye():
    """The gaaye (desi cow): cream with brown patches, hump, dewlap and short upright horns. See bovine()."""
    return bovine(
        "GAAYE",
        mat("Gaaye hide", (0.93, 0.84, 0.7), 0.6, sheen=0.3),
        mat("Gaaye brown", (0.42, 0.17, 0.07), 0.6, sheen=0.3),
        mat("Gaaye muzzle", (0.88, 0.52, 0.45), 0.4, coat=0.3),
        mat("Gaaye horn", (0.62, 0.5, 0.36), 0.35, coat=0.4),
        mat("Gaaye horn ring", (0.45, 0.35, 0.25), 0.4),
        mat("Gaaye hair", (0.3, 0.12, 0.05), 0.75),
        True,
    )


def tyre():
    """A tyre with a shiny five-spoke rim, radius 0.42. Rolls about x: turn TYRE_root on x. Rim faces +x and -x."""
    rb, st, gr = mat("Tyre rubber", (0.022, 0.022, 0.026), 0.75), mat("Tyre rim", (0.85, 0.86, 0.9), 0.14, 1), mat("Tyre groove", (0.06, 0.06, 0.068), 0.8)
    yl = mat("Tyre cap", (1, 0.62, 0.02), 0.3, coat=0.6)
    r = empty("TYRE_root", (0, 0, 0))
    q = (0, R(90), 0)
    tor("Tyre body", (0, 0, 0), 0.315, 0.115, rb, r, q, (1, 1, 1.12))
    for i in range(26):
        a = i * math.tau / 26
        box("Tyre tread", (0, 0.424 * math.cos(a), 0.424 * math.sin(a)), (0.2, 0.07, 0.03), gr, r, (a - R(90), 0, 0), 0.012)
    cyl("Tyre barrel", (0, 0, 0), 0.215, 0.15, gr, r, q, bev=0)
    tor("Tyre rim ring", (0.085, 0, 0), 0.212, 0.022, st, r, q)
    tor("Tyre rim ring", (-0.085, 0, 0), 0.212, 0.022, st, r, q)
    for s in (-1, 1):
        for i in range(5):
            a = i * math.tau / 5
            box("Tyre spoke", (s * 0.088, 0.115 * math.cos(a), 0.115 * math.sin(a)), (0.028, 0.2, 0.062), st, r, (a, 0, 0), 0.012)
        cyl("Tyre hub", (s * 0.1, 0, 0), 0.062, 0.03, yl, r, q, bev=0.01)
    return r


def gajar():
    """A fat orange gajar, point down at z = 0, about 1.5 tall with its leaves."""
    o, g, ln = mat("Gajar orange", (1, 0.27, 0.015), 0.38, coat=0.4), mat("Gajar leaf", (0.1, 0.45, 0.06), 0.6), mat("Gajar line", (0.75, 0.15, 0.01), 0.5)
    r = empty("GAJAR_root", (0, 0, 0))
    rings = [(0, 0.012), (0.03, 0.035), (0.2, 0.095), (0.45, 0.165), (0.7, 0.215), (0.88, 0.235), (0.97, 0.21), (1.0, 0.13)]
    turned("Gajar body", [(z, w, w, 0) for z, w in rings], o, r, 32)
    for i, (z, w) in enumerate([(0.3, 0.13), (0.46, 0.172), (0.62, 0.2), (0.78, 0.228)]):
        a = R(-90 + (-30, 25, -10, 35)[i])
        taper("Gajar line", [(w * math.cos(a + k), w * math.sin(a + k), z) for k in (-0.45, -0.15, 0.15, 0.45)], [0.003, 0.012, 0.012, 0.003], ln, r)
    for i in range(7):
        a = i * math.tau / 7
        k = 0.1 + 0.05 * (i % 2)
        x, y = math.cos(a), math.sin(a)
        taper("Gajar leaf", [(0, 0, 0.98), (x * k * 0.5, y * k * 0.5, 1.15), (x * k * 1.5, y * k * 1.5, 1.33), (x * k * 2.3, y * k * 2.3, 1.45 - 0.05 * (i % 2)), (x * k * 2.5, y * k * 2.5, 1.46)], [0.03, 0.03, 0.055, 0.035, 0.006], g, r)
    return r


def milk_glass():
    """A steel-rimmed glass of milk, 1.2 tall. Fill it: MILK_level_pivot scale z 0.02 to 1. Colour: the material "Milk"."""
    gl = mat("Milk glass", (0.8, 0.94, 1), 0.05, coat=1)
    gl.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.2
    rim, milk = mat("Milk glass rim", (0.88, 0.95, 1), 0.12, coat=1), mat("Milk", (0.97, 0.95, 0.9), 0.35, coat=0.3)
    r = empty("GLASS_root", (0, 0, 0))
    cyl("Glass wall", (0, 0, 0.62), 0.37, 1.18, gl, r, bev=0.03, r2=0.46)
    tor("Glass lip", (0, 0, 1.2), 0.455, 0.024, rim, r)
    tor("Glass foot", (0, 0, 0.04), 0.36, 0.034, rim, r)
    p = empty("MILK_level_pivot", (0, 0, 0.08), r)
    cyl("Milk body", (0, 0, 0.475), 0.335, 0.95, milk, p, bev=0.015, r2=0.41)
    return r


def no_parking():
    """A village NO PARKING board on a post, 2.3 tall, facing -y."""
    red, wh, wood = mat("Board red", (0.75, 0.02, 0.025), 0.45, coat=0.3), mat("Board white", (0.97, 0.95, 0.88), 0.5), mat("Board post", (0.4, 0.2, 0.08), 0.75)
    ink = mat("Board ink", (0.02, 0.02, 0.03), 0.6)
    r = empty("BOARD_root", (0, 0, 0))
    cyl("Board post", (0, 0.06, 0.8), 0.06, 2.2, wood, r)
    p = empty("BOARD_plate_pivot", (0, 0, 1.62), r, (0, R(-3), 0))
    box("Board edge", (0, 0, 0), (1.62, 0.07, 1.0), red, p, bev=0.05)
    box("Board plate", (0, -0.02, 0), (1.48, 0.07, 0.86), wh, p, bev=0.04)
    txt("Board text top", "NO", (0, -0.062, 0.2), 0.42, red, p, ex=0.008, bev=0.003)
    txt("Board text bottom", "PARKING", (0, -0.062, -0.19), 0.34, ink, p, ex=0.008, bev=0.003)
    return r


POND = (6.6, 1.2, 4.0, 3.0)  # centre x, y and half widths of the water in village_pond


def village_pond():
    """A village green with a pond on the right. Ground z = 0, water z = -0.16, pond floor -1.9. See POND for its place."""
    old = set(bpy.data.objects)
    random.seed(11)
    px, py, ax, ay = POND
    grass, mud, bed = mat("Grass", (0.2, 0.46, 0.07), 0.95), mat("Pond mud", (0.36, 0.2, 0.09), 0.9), mat("Pond bed", (0.12, 0.09, 0.05), 1)
    water = mat("Water", (0.03, 0.34, 0.42), 0.06, coat=1)
    lite, deep = mat("Grass light", (0.36, 0.62, 0.1), 0.9), mat("Grass deep", (0.11, 0.34, 0.05), 0.9)

    def rad(x, y):
        return math.hypot((x - px) / ax, (y - py) / ay)

    # green, with a hole where the bank goes
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=170, y_subdivisions=150, size=1, location=(0, 0, 0))
    g = bpy.context.object
    bm = bmesh.new()
    bm.from_mesh(g.data)
    for v in bm.verts:
        v.co = (v.co.x * 68, v.co.y * 60 + 14, 0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if rad(v.co.x, v.co.y) < 1.1], context="VERTS")
    bm.to_mesh(g.data)
    bm.free()
    fin(g, "Green", grass)
    seg = 96
    for n, prof, m in [
        ("Bank grass", [(1.34, 0.004), (1.2, 0.03), (1.12, 0.05), (1.07, 0.03)], grass),
        ("Bank mud", [(1.07, 0.03), (1.03, -0.03), (0.98, -0.16), (0.9, -0.45), (0.75, -1.2), (0.6, -1.9)], mud),
        ("Pond bed", [(0.6, -1.9), (0.001, -1.95)], bed),
    ]:
        v = [(px + ax * k * math.cos(i * math.tau / seg), py + ay * k * math.sin(i * math.tau / seg), z) for k, z in prof for i in range(seg)]
        f = [(i * seg + a, (i + 1) * seg + a, (i + 1) * seg + (a + 1) % seg, i * seg + (a + 1) % seg) for i in range(len(prof) - 1) for a in range(seg)]
        me = bpy.data.meshes.new(n)
        me.from_pydata(v, [], [tuple(reversed(q)) for q in f])
        o = bpy.data.objects.new(n, me)
        bpy.context.collection.objects.link(o)
        fin(o, n, m)
    w = cyl("Water", (px, py, -0.17), 1, 0.02, water, bev=0)
    w.scale = (ax * 1.0, ay * 1.0, 1)

    # grass blades: one mesh per colour
    for m, count, lo, hi in ((lite, 2600, 0.1, 0.2), (deep, 2200, 0.09, 0.18)):
        v, f = [], []
        while len(f) < count * 4:
            y = random.uniform(-9, 11)
            x = random.uniform(-9, 17)
            if rad(x, y) < 1.12:
                continue
            for _ in range(4):
                a, h, q = random.uniform(0, math.tau), random.uniform(lo, hi), len(v)
                cx, cy, t = x + random.uniform(-0.07, 0.07), y + random.uniform(-0.07, 0.07), random.uniform(-0.07, 0.07)
                dx, dy = math.cos(a) * 0.022, math.sin(a) * 0.022
                v += [(cx - dx, cy - dy, -0.01), (cx + dx, cy + dy, -0.01), (cx + t, cy + t * 0.6, h)]
                f.append((q, q + 1, q + 2))
        me = bpy.data.meshes.new("Blades")
        me.from_pydata(v, [], f)
        o = bpy.data.objects.new("Blades", me)
        bpy.context.collection.objects.link(o)
        fin(o, "Blades", m, smooth=False)
    # flowers, stones and lily pads
    petal, eye = [mat("Petal a", (1, 0.85, 0.2), 0.6), mat("Petal b", (1, 0.45, 0.62), 0.6), mat("Petal c", (0.97, 0.96, 0.95), 0.6)], mat("Petal eye", (0.95, 0.5, 0.05), 0.7)
    for i in range(46):
        x, y = random.uniform(-6, 13), random.uniform(1.8, 9.5)
        if rad(x, y) < 1.15 or (abs(x) < 2.4 and y < 3):
            continue
        for k in range(5):
            ball("Flower", (x + 0.06 * math.cos(k * 1.257), y + 0.03 * math.sin(k * 1.257), 0.2 + 0.06 * math.sin(k * 1.257)), 0.045, petal[i % 3], seg=8)
        ball("Flower eye", (x, y - 0.03, 0.2), 0.035, eye, seg=8)
    stone = mat("Stone", (0.55, 0.53, 0.5), 0.8)
    for i in range(22):
        a = random.uniform(0, math.tau)
        k = random.uniform(1.06, 1.13)
        s = random.uniform(0.1, 0.24)
        ball("Stone", (px + ax * k * math.cos(a), py + ay * k * math.sin(a), s * 0.25), (s * 1.3, s, s * 0.75), stone, rot=(0, 0, a), seg=16)
    pad, lotus = mat("Lily pad", (0.07, 0.38, 0.12), 0.45, coat=0.3), mat("Lotus", (1, 0.42, 0.62), 0.45)
    for x, y, s in ((8.6, 3.0, 0.42), (9.2, 2.3, 0.32), (4.6, 3.1, 0.34), (8.9, -0.4, 0.36), (6.9, 3.6, 0.3)):
        cyl("Pad", (x, y, -0.145), s, 0.025, pad, bev=0)
    for x, y in ((8.6, 3.0), (4.6, 3.1)):
        for ring, (n, tilt, L) in enumerate(((7, 62, 0.17), (5, 32, 0.17))):
            for k in range(n):
                a = k * math.tau / n + ring * 0.4
                d = Vector((math.cos(a) * math.sin(R(tilt)), math.sin(a) * math.sin(R(tilt)), math.cos(R(tilt))))
                ball("Lotus petal", Vector((x, y, -0.1)) + d * L * 0.8, (0.06, 0.03, L), lotus, rot=d.to_track_quat("Z", "Y").to_euler(), seg=12)
        ball("Lotus eye", (x, y, -0.04), 0.06, eye, seg=12)

    # huts, trees, haystack, hills
    wall = [mat("Hut wall a", (0.93, 0.6, 0.32), 0.9), mat("Hut wall b", (0.32, 0.62, 0.78), 0.9), mat("Hut wall c", (0.95, 0.78, 0.5), 0.9)]
    thatch, thatch2, door, white = mat("Thatch", (0.72, 0.48, 0.17), 0.95), mat("Thatch dark", (0.52, 0.32, 0.1), 0.95), mat("Hut door", (0.1, 0.32, 0.3), 0.6), mat("Hut white", (0.97, 0.94, 0.88), 0.8)
    for i, (x, y, s) in enumerate(((-4.6, 11.5, 1.25), (1.4, 13.5, 1.15), (7.4, 11.8, 1.3), (13.2, 13, 1.2), (-10.5, 14, 1.3))):
        cyl("Hut wall", (x, y, 0.95 * s), 1.5 * s, 1.9 * s, wall[i % 3], bev=0.06)
        cyl("Hut band", (x, y, 0.22 * s), 1.53 * s, 0.44 * s, white, bev=0.03)
        cyl("Hut roof", (x, y, 2.5 * s), 2.15 * s, 1.5 * s, thatch, bev=0.05, r2=0.12 * s)
        tor("Hut eave", (x, y, 1.78 * s), 2.08 * s, 0.1 * s, thatch2)
        tor("Hut roof ring", (x, y, 2.45 * s), 1.18 * s, 0.05 * s, thatch2)
        ball("Hut knot", (x, y, 3.28 * s), 0.2 * s, thatch2)
        box("Hut door", (x, y - 1.47 * s, 0.68 * s), (0.62 * s, 0.14, 1.2 * s), door, bev=0.04)
        for sx in (-1, 1):
            box("Hut window", (x + sx * 0.92 * s, y - 1.16 * s, 1.1 * s), (0.34 * s, 0.14, 0.36 * s), door, rot=(0, 0, R(sx * 38)), bev=0.03)
        for k in range(7):
            ball("Hut dot", (x - 0.6 * s + k * 0.2 * s, y - 1.5 * s + abs(k - 3) * 0.028 * s, 1.52 * s), 0.05 * s, white, seg=12)
    bark, leaf = mat("Bark", (0.3, 0.16, 0.08), 0.9), [mat("Leaves a", (0.08, 0.36, 0.07), 0.9), mat("Leaves b", (0.17, 0.47, 0.09), 0.9)]
    for x, y, s in ((-7.6, 9.5, 1.1), (4.3, 15.5, 1.35), (10.8, 9.8, 1.0), (-1.9, 16, 1.4), (17, 10, 1.3)):
        taper("Trunk", [(x, y, 0), (x + 0.1, y, 1.2 * s), (x - 0.05, y, 2.4 * s), (x, y, 3 * s)], [0.3 * s, 0.22 * s, 0.18 * s, 0.14 * s], bark, None)
        clay("Crown", [((x + a * s, y + b * s, c * s), q * s) for a, b, c, q in ((0, 0, 4.0, 1.25), (-0.95, 0.1, 3.5, 0.9), (0.95, 0, 3.45, 0.95), (0.35, -0.3, 4.6, 0.85), (-0.5, -0.2, 4.5, 0.8))], leaf[int(x) % 2], None, 0.16, 0.6)
    hay = mat("Hay", (0.86, 0.63, 0.2), 0.95)
    for x, y, s in ((-2.9, 8.8, 0.85), (15, 8.6, 1)):
        turned("Haystack", [(0, 1.0 * s, 1.0 * s, y), (0.5 * s, 1.18 * s, 1.18 * s, y), (1.3 * s, 0.9 * s, 0.9 * s, y), (1.9 * s, 0.35 * s, 0.35 * s, y), (2.1 * s, 0.05 * s, 0.05 * s, y)], hay, None).location.x = x
        cyl("Hay pole", (x, y, 2.2 * s), 0.05, 0.6, bark)
    hill = [mat("Hill a", (0.27, 0.52, 0.24), 1), mat("Hill b", (0.36, 0.6, 0.32), 1)]
    for i, (x, w, h) in enumerate(((-22, 12, 5), (-9, 11, 4), (4, 13, 5.5), (17, 11, 4.2), (30, 13, 5.5))):
        ball("Hill", (x, 40, -0.5), (w, 5, h), hill[i % 2])
    clouds([(-5, 11), (6.5, 13.5), (0.5, 16.5), (14, 11), (21, 14)], 36, 1.15)
    return under("VILLAGE_root", old)


def fur_mat(name, c):
    """A warm plush coat: soft sheen and fine streaks running down the fur."""
    m = mat(name, c, 0.7, sheen=0.3)
    N, L = m.node_tree.nodes, m.node_tree.links
    g, k, n, b = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeBump")
    k.inputs["Scale"].default_value = (1, 1, 0.22)
    n.inputs["Scale"].default_value = 16
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = 0.35, 0.03
    L.new(g.outputs["Object"], k.inputs[0])
    L.new(k.outputs[0], n.inputs["Vector"])
    L.new(n.outputs[0], b.inputs["Height"])
    L.new(b.outputs[0], N["Principled BSDF"].inputs["Normal"])
    return m


def sloth():
    """The delivery sloth. 2.6 tall, faces -y, feet at z = 0. L is screen left (-x), R is screen right (+x). Faces: sloth_expression() in lib.py.

    Arms and legs hang along their own -z, so reach() works (hand = 0.60). On x: shoulder and hip negative = forward and up;
    elbow negative = forearm forward; knee positive = shin back. On y: outwards is positive for L, negative for R (arms rest at 13 degrees).
    SLOTH_hand_*_pivot: turn z 180 degrees for palm up when the arm is forward. SLOTH_foot_*_pivot: x 90 degrees points the toes along the leg.
    Closed mouths are three lines (SLOTH_smile_pivot, SLOTH_grin_pivot, SLOTH_press_pivot): only one is at scale 1.
    """
    fur, lt = fur_mat("Sloth fur", (0.30, 0.185, 0.115)), fur_mat("Sloth belly", (0.54, 0.385, 0.25))
    cream, dark = mat("Sloth face", (0.90, 0.75, 0.55), 0.6, sheen=0.2), mat("Sloth patch", (0.10, 0.045, 0.025), 0.6, sheen=0.2)
    lidm, claw = mat("Sloth lid", (0.25, 0.13, 0.075), 0.5), mat("Sloth claw", (0.97, 0.89, 0.72), 0.25, coat=0.6)
    white, black = mat("Sloth eye", (0.97, 0.97, 0.94), 0.12, coat=1), mat("Sloth black", (0.02, 0.012, 0.012), 0.22, coat=1)
    maw, tongue, blush = mat("Sloth mouth", (0.25, 0.015, 0.025), 0.6), mat("Sloth tongue", (0.93, 0.35, 0.36), 0.4), mat("Sloth cheek", (0.93, 0.62, 0.43), 0.6)
    glint = mat("Sloth glint", (1, 1, 1), 0.2, emit=1)
    root = empty("SLOTH_root", (0, 0, 0))

    def tuft(a, b, r, par, bend=(0, 0, 0)):
        a, b = Vector(a), Vector(b)
        taper("Sloth tuft", [a, a.lerp(b, 0.4) + Vector(bend), a.lerp(b, 0.8) + Vector(bend) * 0.6, b], [r, r * 0.95, r * 0.5, r * 0.08], fur, par)

    def furball(n, l, sz, m, par):
        o = ball(n, l, sz, None, None)  # scale applied, so the fur streaks have one size everywhere
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        return fin(o, n, m, par)

    # ---- body
    hz = 0.72
    b = empty("SLOTH_body_pivot", (0, 0, hz), root)
    rings = [(0.50, 0.20, 0.16, 0.02), (0.54, 0.30, 0.25, 0.02), (0.66, 0.395, 0.33, 0.01), (0.85, 0.43, 0.365, 0), (1.10, 0.42, 0.35, 0),
             (1.35, 0.37, 0.30, 0), (1.55, 0.31, 0.25, 0), (1.70, 0.22, 0.19, 0), (1.80, 0.12, 0.10, 0)]  # fmt: skip
    turned("Sloth body", [(z - hz, x, y, o) for z, x, y, o in rings], fur, b, 48)
    furball("Sloth belly", (0, -0.13, 0.93 - hz), (0.32, 0.285, 0.36), lt, b)
    furball("Sloth tail", (0, 0.36, 0.72 - hz), (0.11, 0.12, 0.10), fur, b)

    for x, z, tx in ((-0.09, 1.50, -0.12), (0.09, 1.50, 0.12), (0, 1.44, 0.01)):
        tuft((x, -0.20, z - hz), (tx, -0.35, z - hz - 0.17), 0.075, b, (0, -0.03, 0.02))

    # ---- long arms, short legs, three claws each
    for s in (-1, 1):
        side = "L" if s < 0 else "R"
        a = empty(f"SLOTH_arm_{side}_pivot", (s * 0.37, 0, 1.50 - hz), b, (0, R(-s * 13), 0))
        furball("Sloth shoulder", (0, 0, 0), (0.14, 0.145, 0.145), fur, a)
        taper("Sloth upper arm", [(0, 0, 0.02), (0, 0, -0.18), (0, 0, -0.36), (0, 0, -0.54)], [0.142, 0.13, 0.112, 0.107], fur, a)
        e = empty(f"SLOTH_elbow_{side}_pivot", (0, 0, -0.54), a)
        furball("Sloth elbow", (0, 0, 0), 0.107, fur, e)
        taper("Sloth forearm", [(0, 0, 0), (0, 0, -0.18), (0, 0, -0.36), (0, 0, -0.50), (0, 0, -0.60)], [0.107, 0.122, 0.13, 0.126, 0.08], fur, e)
        tuft((s * 0.03, 0.05, 0.03), (s * 0.13, 0.19, -0.12), 0.075, e, (s * 0.02, 0.03, 0.02))
        tuft((s * 0.05, 0.03, -0.10), (s * 0.18, 0.10, -0.25), 0.065, e, (s * 0.02, 0.02, 0.02))
        tuft((s * 0.06, 0.0, -0.32), (s * 0.19, 0.03, -0.47), 0.065, e, (s * 0.02, 0, 0.02))
        tuft((s * 0.045, 0.02, 0.0), (s * 0.20, 0.03, -0.12), 0.08, a, (s * 0.03, 0, 0.02))
        w = empty(f"SLOTH_hand_{side}_pivot", (0, 0, -0.52), e)
        furball("Sloth palm", (0, 0, -0.05), (0.126, 0.112, 0.135), fur, w)
        for q in (-1, 0, 1):
            x, n = q * 0.074, 0.24 - abs(q) * 0.02
            taper("Sloth claw", [(x, -0.01, -0.13), (x * 1.12, -0.015, -0.13 - n * 0.5), (x * 1.18, 0.03, -0.13 - n * 0.95), (x * 1.18, 0.085, -0.13 - n * 1.02)], [0.036, 0.038, 0.032, 0.014], claw, w)
        if s > 0:
            empty("SLOTH_hold", (0, 0.10, -0.12), w)

        g = empty(f"SLOTH_leg_{side}_pivot", (s * 0.21, -0.03, hz - 0.02), root)
        furball("Sloth hip", (0, 0, 0), (0.165, 0.175, 0.165), fur, g)
        taper("Sloth thigh", [(0, 0, 0), (0, 0, -0.10), (0, 0, -0.20), (0, 0, -0.30)], [0.16, 0.155, 0.145, 0.135], fur, g)
        k = empty(f"SLOTH_knee_{side}_pivot", (0, 0, -0.30), g)
        furball("Sloth knee", (0, 0, 0), 0.137, fur, k)
        taper("Sloth shin", [(0, 0, 0), (0, 0, -0.09), (0, 0, -0.18), (0, 0, -0.27)], [0.135, 0.132, 0.13, 0.12], fur, k)
        f = empty(f"SLOTH_foot_{side}_pivot", (0, 0, -0.29), k)
        furball("Sloth foot", (0, -0.05, -0.02), (0.14, 0.185, 0.092), fur, f)
        for q in (-1, 0, 1):
            x, n = q * 0.08, 0.19 - abs(q) * 0.02
            taper("Sloth claw", [(x, -0.17, -0.035), (x * 1.12, -0.17 - n * 0.5, -0.02), (x * 1.18, -0.17 - n * 0.95, -0.045), (x * 1.18, -0.17 - n * 1.05, -0.085)], [0.036, 0.038, 0.032, 0.014], claw, f)

    # ---- head: every flat feature is laid on the front of these three shapes
    h = empty("SLOTH_head_pivot", (0, -0.04, 1.66), b)
    h.location.z -= hz
    skull, mask, muzzle = ((0, 0, 0.36), (0.57, 0.50, 0.48)), ((0, -0.16, 0.33), (0.475, 0.40, 0.41)), ((0, -0.42, 0.205), (0.25, 0.205, 0.125))
    ball("Sloth head", *skull, fur, h, seg=64)
    ball("Sloth mask", *mask, cream, h, seg=64)
    ball("Sloth muzzle", *muzzle, cream, h, seg=64)

    def face(x, z, out=0.0):
        y = 0
        for c, r in (skull, mask, muzzle):
            t = 1 - ((x - c[0]) / r[0]) ** 2 - ((z - c[2]) / r[2]) ** 2
            if t > 0:
                y = min(y, c[1] - r[1] * math.sqrt(t))
        return Vector((x, y - out, z))

    def patch(s):
        """The dark tear shape round an eye, sloping down and out."""
        v, f, seg, n = [], [], 40, 10
        for i in range(n + 1):
            for j in range(seg):
                t, q = j * math.tau / seg, i / n
                u, w = 0.232 * q * math.cos(t), 0.168 * q * math.sin(t) * (1 - 0.38 * math.cos(t))
                x, z = 0.252 + u * math.cos(R(42)) + w * math.sin(R(42)), 0.375 - u * math.sin(R(42)) + w * math.cos(R(42))
                p = face(min(x, 0.5), z, 0.03 * math.sqrt(1 - q * q) - 0.006)
                v.append((s * p.x, p.y, p.z))
        for i in range(n):
            for j in range(seg):
                c = (i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j)
                f.append(c if s < 0 else c[::-1])
        me = bpy.data.meshes.new("Sloth patch")
        me.from_pydata(v, [], f)
        o = bpy.data.objects.new("Sloth patch", me)
        bpy.context.collection.objects.link(o)
        fin(o, "Sloth patch", dark, h)

    for i, (x, tx, tz) in enumerate(((-0.10, -0.24, 0.93), (0.02, -0.05, 1.0), (0.11, 0.17, 0.96), (0.19, 0.33, 0.87))):
        tuft((x, -0.05 + 0.03 * (i % 2), 0.76), (tx, -0.10, tz), 0.1, h, (0.02, 0, 0.03))
    for k, s in enumerate((-1, 1)):
        tuft((s * 0.48, 0.0, 0.26), (s * 0.67, -0.03, 0.10), 0.10, h, (s * 0.03, 0, 0.02))
        tuft((s * 0.42, 0.0, 0.13), (s * 0.55, -0.03, -0.06), 0.09, h, (s * 0.03, 0, 0.01))
        patch(s)
        c, r = Vector((s * 0.205, -0.455, 0.42)), 0.148
        g = empty(f"SLOTH_gaze{k}", c, h)
        ball(f"Sloth eyeball{k}", (0, 0, 0), r, white, g, seg=64)
        ball(f"Sloth pupil{k}", (0, -r * 0.965, 0), (0.05, 0.05, 0.0085), black, g, (R(90), 0, 0))
        ball(f"Sloth glint{k}", (-0.018, -r * 1.025, 0.018), (0.014, 0.005, 0.014), glint, g, seg=16)
        lid_ = empty(f"SLOTH_lid{k}_pivot", c, h)
        hemi(f"Sloth eyelid{k}", (0, 0, 0), r * 1.07, lidm, lid_, (0, 0, 0), 0.014)
        br = empty(f"SLOTH_brow{k}_pivot", face(s * 0.2, 0.635, 0.012), h)
        taper("Sloth brow", [(-s * 0.09, 0, -0.005), (-s * 0.03, -0.012, 0.012), (s * 0.04, -0.005, 0.012), (s * 0.1, 0.035, -0.01)], [0.012, 0.031, 0.028, 0.01], dark, br)
        ck = empty(f"SLOTH_cheek_{'LR'[k]}_pivot", (s * 0.295, -0.335, 0.165), h)
        ball("Sloth cheek", (0, 0, 0), (0.175, 0.18, 0.15), blush, ck)
        ck.scale = (0.2,) * 3
    ball("Sloth nose", face(0, 0.285, -0.015), (0.115, 0.055, 0.062), black, h)
    ball("Sloth nose shine", face(-0.035, 0.32, 0.026), (0.03, 0.008, 0.011), glint, h, seg=16)

    # ---- mouth: a jaw on a hinge under the muzzle, and the closed-mouth lines
    j = empty("SLOTH_mouth_pivot", (0, -0.22, 0.15), h)
    ball("Sloth jaw", (0, -0.165, -0.068), (0.185, 0.185, 0.075), cream, j)
    ball("Sloth mouth in", (0, -0.165, -0.041), (0.165, 0.172, 0.062), maw, j)
    ball("Sloth mouth tongue", (0, -0.195, -0.013), (0.09, 0.125, 0.045), tongue, j)
    for n, half, z0, up, th in (("smile", 0.24, 0.132, 0.068, 0.0125), ("grin", 0.275, 0.126, 0.092, 0.0145), ("press", 0.12, 0.134, -0.014, 0.015)):
        g = empty(f"SLOTH_{n}_pivot", face(0, z0), h)
        pts = [face(half * i / 8, z0 + up * abs(i / 8) ** 2, 0.004) - g.location for i in range(-8, 9)]
        taper(f"Sloth {n}", pts, [th * (0.6 + 0.4 * (1 - abs(i / 8) ** 3)) for i in range(-8, 9)], black, g)
        g.scale = (1 if n == "smile" else 0.001,) * 3
    return root


def crow():
    """The gangster crow. 1.5 tall (crest to 1.65), faces -y, feet at z = 0. L is screen left (-x), R is screen right (+x). Faces: crow_expression() in lib.py.

    Wings hang along their own -z with the feathers fanning to +y (back), so reach() works (hand = 0.42).
    CROW_wing_*_pivot: x negative = forward and up (-90 degrees points at the camera), then z swings it sideways (out is + for R, - for L).
    On y alone the wing opens flat like a flying bird: out is + for L, - for R. CROW_wingtip_*_pivot (elbow): x negative = tip forward.
    CROW_head_pivot: x positive = beak down, z positive = beak to screen right. CROW_tail_pivot: x positive = tail up.
    One mesh per moving part and colour, because up to 30 of them share a shot.
    """
    blue, wingm = mat("Crow feathers", (0.006, 0.009, 0.024), 0.34, coat=0.5, sheen=0.15), mat("Crow wing", (0.010, 0.017, 0.052), 0.32, coat=0.5, sheen=0.15)
    tipm, neck = mat("Crow highlight", (0.025, 0.042, 0.125), 0.34, coat=0.5), mat("Crow neck", (0.36, 0.37, 0.41), 0.6, sheen=0.3)
    beak, leg = mat("Crow beak", (0.13, 0.13, 0.15), 0.26, coat=0.7), mat("Crow leg", (0.07, 0.07, 0.085), 0.4, coat=0.3)
    white, black = mat("Crow eye", (0.97, 0.97, 0.94), 0.12, coat=1), mat("Crow black", (0.01, 0.01, 0.012), 0.2, coat=1)
    lidm, browm = mat("Crow lid", (0.055, 0.072, 0.15), 0.45), mat("Crow brow", (0.20, 0.235, 0.36), 0.5)
    maw, tongue, glint = mat("Crow mouth", (0.30, 0.015, 0.03), 0.6), mat("Crow tongue", (0.92, 0.32, 0.36), 0.4), mat("Crow glint", (1, 1, 1), 0.2, emit=1)

    # ---- three shapes, each returns (points, faces)
    def egg(c, r, seg=20, half=False):
        r = r if hasattr(r, "__len__") else (r,) * 3
        n = seg // 4 if half else seg // 2
        v, f = [(c[0], c[1], c[2] + r[2])], []
        for i in range(1, n + 1 if half else n):
            a = i * (math.pi / 2 if half else math.pi) / n
            v += [(c[0] + r[0] * math.sin(a) * math.cos(j * math.tau / seg), c[1] + r[1] * math.sin(a) * math.sin(j * math.tau / seg), c[2] + r[2] * math.cos(a)) for j in range(seg)]
        rows = n if half else n - 1
        f += [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
        f += [(1 + i * seg + j, 1 + (i + 1) * seg + j, 1 + (i + 1) * seg + (j + 1) % seg, 1 + i * seg + (j + 1) % seg) for i in range(rows - 1) for j in range(seg)]
        e = 1 + (rows - 1) * seg
        v.append((c[0], c[1], c[2] if half else c[2] - r[2]))
        f += [(e + (j + 1) % seg, e + j, len(v) - 1) for j in range(seg)]
        return v, f

    def loft(pts, sizes, side, seg=8, up=1.0, down=1.0):
        """Tube through pts; sizes = (half width along `side`, half thickness). up / down flatten one half."""
        pts, v, f = [Vector(p) for p in pts], [], []
        for i, (p, (a, b)) in enumerate(zip(pts, sizes)):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            u = Vector(side)
            u = (u - t * u.dot(t)).normalized()
            n = t.cross(u)
            for j in range(seg):
                c, s = math.cos(j * math.tau / seg), math.sin(j * math.tau / seg)
                v.append(p + u * a * c + n * b * s * (up if s > 0 else down))
        for i in range(len(pts) - 1):
            f += [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for j in range(seg)]
        for ring, p in ((0, pts[0]), (len(pts) - 1, pts[-1])):
            v.append(p)
            f += [(ring * seg + j, ring * seg + (j + 1) % seg, len(v) - 1) for j in range(seg)]
        return v, f

    def feather(a, d, L, w, side, bend=(0, 0, 0), th=0.018):
        a, d, bend = Vector(a), Vector(d).normalized(), Vector(bend)
        T = ((0, 0.45), (0.2, 0.8), (0.5, 1), (0.75, 0.92), (0.9, 0.62), (0.98, 0.25))
        return loft([a + d * L * t + bend * t * t for t, _ in T], [(w * q, th * (0.4 + 0.6 * q)) for _, q in T], side)

    def mesh(n, shapes, m, par, loc=(0, 0, 0)):
        v, f = [], []
        for a, b in shapes:
            f += [tuple(i + len(v) for i in q) for q in b]
            v += [tuple(p) for p in a]
        me = bpy.data.meshes.new(n)
        me.from_pydata(v, [], f)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(n, me)
        bpy.context.collection.objects.link(o)
        o.location = loc
        return fin(o, n, m, par)

    root = empty("CROW_root", (0, 0, 0))
    hz = 0.36
    b = empty("CROW_body_pivot", (0, 0, hz), root)
    mesh("Crow body", [egg((0, 0.01, 0.23), (0.30, 0.275, 0.33), 24)], blue, b)

    # ---- neck and chest collar: a shaggy ruff, all in "Crow neck"
    ruff = [egg((0, -0.015, 0.45), (0.275, 0.255, 0.20), 18)]
    for row, (n, z, L, tuck) in enumerate(((12, 0.42, 0.25, 0.9), (10, 0.53, 0.22, 1.0))):
        for i in range(n):
            t = (i + 0.5 * row) * math.tau / n
            c, s = math.cos(t), math.sin(t)
            front = max(0, -s)
            ruff.append(feather((0.243 * c, 0.226 * s - 0.015, z), (0.30 * c * tuck, 0.30 * s * tuck, -1), L + 0.08 * front, 0.085, (-s, c, 0), (-0.015 * c, -0.015 * s, 0), 0.026))
    mesh("Crow collar", ruff, neck, b)

    t = empty("CROW_tail_pivot", (0, 0.22, 0.10), b)
    mesh("Crow tail", [feather((0.03 * i, 0, 0.012 * (2 - abs(i))), (0.24 * i, 1, -0.55), 0.36 - 0.025 * abs(i), 0.062, (1, 0, 0), (0, 0, 0.04)) for i in range(-2, 3)], wingm, t)

    # ---- wings used like arms: the front feather is the pointing finger
    for s, side in ((-1, "L"), (1, "R")):
        w = empty(f"CROW_wing_{side}_pivot", (s * 0.275, 0.01, 0.42), b, (R(16), R(-s * 12), R(-s * 28)))
        up = [egg((0, 0.01, -0.03), (0.085, 0.13, 0.12), 14), egg((0, 0.02, -0.15), (0.07, 0.145, 0.20), 14)]
        mesh(f"Crow wing {side}", up, wingm, w)
        mesh(f"Crow wing {side} back", [feather((-s * 0.012 * i, 0.02 + 0.035 * i, -0.06 + 0.01 * i), (0, 0.30 + 0.2 * i, -1), 0.40 - 0.04 * i, 0.068, (0, 1, 0)) for i in range(4)], blue, w)
        mesh(f"Crow wing {side} scallops", [feather((s * 0.045, -0.045 + 0.055 * i, -0.02 - 0.015 * (i % 2)), (s * 0.05, 0.05 + 0.12 * i, -1), 0.19, 0.052, (0, 1, 0), (-s * 0.02, 0, 0), 0.02) for i in range(3)], tipm, w)
        e = empty(f"CROW_wingtip_{side}_pivot", (0, 0, -0.26), w)
        mesh(f"Crow wingtip {side}", [egg((0, 0.012, -0.05), (0.06, 0.125, 0.15), 14)], wingm, e)
        fan = [feather((-s * 0.008 * i, -0.055 + 0.032 * i, -0.08), (0, -0.02 + 0.20 * i, -1), q, 0.056, (0, 1, 0), (0, 0.02, 0), 0.02) for i, q in enumerate((0.37, 0.35, 0.32, 0.28, 0.23))]
        mesh(f"Crow wingtip {side} feathers", fan[::2], wingm, e)
        mesh(f"Crow wingtip {side} feathers 2", fan[1::2], tipm, e)
        if s > 0:
            empty("CROW_hold", (0, -0.05, -0.42), e)

        g = empty(f"CROW_leg_{side}_pivot", (s * 0.125, 0.0, hz - 0.02), root)
        mesh(f"Crow thigh {side}", [egg((0, 0, -0.05), (0.095, 0.105, 0.115), 14)], blue, g)
        foot = [loft([(0, 0, -0.10), (0, 0.012, -0.20), (0, 0, -0.315)], [(0.027, 0.027), (0.023, 0.023), (0.03, 0.03)], (1, 0, 0), 10)]
        for q in (-1, 0, 1):
            d = Vector((q * 0.62, -1, 0)).normalized()
            n = 0.17 if q == 0 else 0.15
            foot.append(loft([Vector((0, 0.012, -0.312))] + [d * n * k + Vector((0, 0, z - 0.34)) for k, z in ((0.35, 0.032), (0.7, 0.03), (0.92, 0.022), (1.08, 0.008))], [(0.026, 0.024), (0.024, 0.022), (0.026, 0.022), (0.017, 0.015), (0.004, 0.004)], (-d.y, d.x, 0), 6))
        mesh(f"Crow foot {side}", foot, leg, g)

    # ---- head
    h = empty("CROW_head_pivot", (0, -0.02, 0.56), b)
    mesh("Crow head", [egg((0, 0, 0.25), (0.355, 0.32, 0.30), 28)], blue, h)
    mesh("Crow crest", [feather((0.045, 0.0, 0.52), (0.42, -0.05, 1), 0.23, 0.042, (1, 0, -0.3), (0.05, 0, -0.01), 0.017)], tipm, h)
    f = empty("CROW_bent_feather", (-0.035, -0.02, 0.52), h)
    p = [(0, 0, 0), (-0.018, 0, 0.07), (-0.035, 0, 0.135), (-0.047, 0, 0.17), (-0.085, 0, 0.18), (-0.15, -0.005, 0.145), (-0.205, -0.01, 0.105), (-0.235, -0.01, 0.078)]
    mesh("Crow bent feather", [loft(p, [(0.02, 0.012), (0.032, 0.015), (0.034, 0.015), (0.024, 0.015), (0.028, 0.015), (0.044, 0.015), (0.03, 0.012), (0.006, 0.006)], (0.75, 0, 0.66))], tipm, f)

    for k, s in enumerate((-1, 1)):
        c, r = Vector((s * 0.150, -0.225, 0.325)), 0.142
        g = empty(f"CROW_gaze{k}", c, h)
        mesh(f"Crow eyeball{k}", [egg((0, 0, 0), r, 24)], white, g)
        ball(f"Crow pupil{k}", (0, -r * 0.965, 0), (0.042, 0.042, 0.0085), black, g, (R(90), 0, 0), seg=16)
        ball(f"Crow glint{k}", (-0.015, -r * 1.025, 0.016), (0.012, 0.004, 0.012), glint, g, seg=8)
        l = empty(f"CROW_lid{k}_pivot", c, h)
        mesh(f"Crow eyelid{k}", [egg((0, 0, 0), r * 1.09, 24, half=True)], lidm, l)
        br = empty(f"CROW_brow{k}_pivot", (s * 0.155, -0.312, 0.485), h)
        mesh(f"Crow brow{k}", [loft([(-s * 0.135, -0.03, -0.012), (-s * 0.105, -0.035, 0), (-s * 0.03, -0.03, 0.01), (s * 0.05, -0.005, 0.01), (s * 0.105, 0.035, 0), (s * 0.135, 0.06, -0.012)], [(0.022, 0.018), (0.040, 0.034), (0.043, 0.036), (0.036, 0.032), (0.022, 0.022), (0.004, 0.004)], (0, 0, 1), 10)], browm, br)

    # ---- beak: the top half is fixed, the lower half hangs on the hinge
    top = [(0, -0.20, 0.185), (0, -0.33, 0.188), (0, -0.46, 0.182), (0, -0.58, 0.165), (0, -0.68, 0.135), (0, -0.735, 0.10), (0, -0.755, 0.072)]
    mesh("Crow beak", [loft(top, [(0.165, 0.13), (0.158, 0.13), (0.135, 0.115), (0.10, 0.092), (0.062, 0.062), (0.03, 0.034), (0.006, 0.006)], (1, 0, 0), 20, down=0.22)], beak, h)
    mesh("Crow nostrils", [egg((s * 0.088, -0.435, 0.262), (0.012, 0.028, 0.013), 8) for s in (-1, 1)], black, h)
    mesh("Crow mouth in", [egg((0, -0.27, 0.135), (0.125, 0.11, 0.075), 16), loft([(0, y, z - 0.012) for _, y, z in top[1:5]], [(0.13, 0.018), (0.112, 0.018), (0.08, 0.017), (0.045, 0.014)], (1, 0, 0), 10)], maw, h)
    j = empty("CROW_mouth_pivot", (0, -0.24, 0.145), h)
    low = [(0, 0.03, 0.0), (0, -0.10, 0.003), (0, -0.22, 0.002), (0, -0.33, -0.004), (0, -0.41, -0.012), (0, -0.45, -0.018)]
    mesh("Crow lower beak", [loft(low, [(0.145, 0.085), (0.138, 0.085), (0.112, 0.072), (0.076, 0.052), (0.038, 0.028), (0.006, 0.006)], (1, 0, 0), 20, up=0.15)], beak, j)
    mesh("Crow lower mouth", [loft([(0, y, z + 0.011) for _, y, z in low[:5]], [(0.115, 0.012), (0.112, 0.012), (0.088, 0.012), (0.054, 0.01), (0.02, 0.006)], (1, 0, 0), 12)], maw, j)
    mesh("Crow tongue", [loft([(0, 0.0, 0.015), (0, -0.10, 0.026), (0, -0.20, 0.028), (0, -0.265, 0.032), (0, -0.285, 0.034)], [(0.05, 0.015), (0.062, 0.02), (0.056, 0.018), (0.034, 0.013), (0.008, 0.005)], (1, 0, 0), 12)], tongue, j)
    return root


def pillow(name, hw, hh, d, m, par, loc, curve=0.0, p=0.55):
    """A soft panel facing -y with round corners, 2*hw wide, 2*hh tall, 2*d thick. curve bends its sides back (y = curve * x * x)."""
    v, f, seg, n = [], [], 64, 12

    def out(c, k):
        return math.copysign(abs(c) ** p, c) * k

    for s in (-1, 1):
        for i in range(n + 1):
            q = math.sin(i / n * math.pi / 2)
            for j in range(seg):
                t = j * math.tau / seg
                x, z = out(math.cos(t), hw * q), out(math.sin(t), hh * q)
                v.append((x, curve * x * x + s * d * math.sqrt(max(0, 1 - q**4)), z))
    for s in (0, 1):
        o = s * (n + 1) * seg
        for i in range(n):
            for j in range(seg):
                k = (j + 1) % seg
                f.append((o + i * seg + j, o + i * seg + k, o + (i + 1) * seg + k, o + (i + 1) * seg + j))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    return fin(o, name, m, par)


def scooter():
    """Round retro delivery scooter, 2.7 long, faces -y, wheels on z = 0 (radius 0.34), seat top z = 1.0. L is -x, R is +x, as on the sloth.

    SCOOTER_lift_pivot carries everything: NEGATIVE x raises the front. Its wheel is round, so also lift it by 0.34 * (1 - cos(angle)).
    Wheels roll forward (towards -y) with positive x. SCOOTER_box_lid_pivot opens with negative x. Rider: ride() in lib.py.
    The two "Box text" objects are found with model.all("Box text").
    """
    teal, yel = mat("Scooter teal", (0.0, 0.40, 0.40), 0.25, coat=0.8), mat("Scooter yellow", (1, 0.60, 0.03), 0.3, coat=0.6)
    rub, chrome = mat("Scooter rubber", (0.022, 0.022, 0.026), 0.75), mat("Scooter chrome", (0.85, 0.86, 0.9), 0.14, 1)
    seatm, matm = mat("Scooter seat", (0.27, 0.105, 0.045), 0.45, coat=0.2), mat("Scooter board mat", (0.05, 0.055, 0.065), 0.8)
    lamp, tail = mat("Scooter lamp", (1, 0.95, 0.75), 0.1, emit=0.6), mat("Scooter tail light", (0.8, 0.03, 0.03), 0.2, coat=1)
    cream, ink = mat("Scooter label", (0.98, 0.93, 0.80), 0.5), mat("Scooter label ink", (0.0, 0.16, 0.17), 0.5)
    q, fy, ry, rad = (0, R(90), 0), -1.02, 0.74, 0.34
    root = empty("SCOOTER_root", (0, 0, 0))
    lift = empty("SCOOTER_lift_pivot", (0, ry, 0), root)
    b = empty("SCOOTER_body", (0, -ry, 0), lift)  # so everything below is in plain scooter coordinates

    def wheel(name, loc, par):
        w = empty(name, loc, par)
        tor("Scooter tyre", (0, 0, 0), rad - 0.11, 0.11, rub, w, q)
        cyl("Scooter rim", (0, 0, 0), 0.165, 0.17, yel, w, q, 0.03)
        cyl("Scooter hub", (0, 0, 0), 0.055, 0.215, chrome, w, q, 0.015)
        for i in range(5):
            a = i * math.tau / 5
            cyl("Scooter rim hole", (0, 0.108 * math.cos(a), 0.108 * math.sin(a)), 0.027, 0.174, rub, w, q, 0)

    # ---- body: fat footboard, round tail, curved leg shield with the front stripe
    wheel("SCOOTER_wheel_rear_pivot", (0, ry, rad), b)
    box("Scooter footboard", (0, -0.30, 0.55), (0.88, 0.84, 0.28), teal, b, bev=0.12)
    box("Scooter board mat", (0, -0.36, 0.69), (0.70, 0.52, 0.03), matm, b, bev=0.014)
    box("Scooter tail body", (0, 0.50, 0.66), (0.60, 1.20, 0.50), teal, b, bev=0.17)
    for s in (-1, 1):
        ball("Scooter side bulge", (s * 0.27, 0.56, 0.62), (0.15, 0.55, 0.25), teal, b)
    pillow("Scooter leg shield", 0.46, 0.38, 0.055, teal, b, (0, -0.90, 0.98), 0.75)
    pillow("Scooter front stripe", 0.075, 0.345, 0.03, yel, b, (0, -0.945, 0.98), 0.75)
    box("Scooter seat pad", (0, 0.14, 0.925), (0.66, 0.86, 0.15), seatm, b, bev=0.07)
    ball("Scooter tail light", (0, 1.09, 0.74), (0.09, 0.05, 0.06), tail, b)
    tube("Scooter exhaust pipe", [(0.12, 0.45, 0.33), (0.28, 0.48, 0.31), (0.40, 0.55, 0.32), (0.42, 0.68, 0.34)], 0.035, chrome, b)
    cyl("Scooter muffler", (0.42, 0.86, 0.385), 0.078, 0.44, chrome, b, (R(-82), 0, 0), 0.035)
    cyl("Scooter muffler tip", (0.42, 1.085, 0.417), 0.042, 0.07, rub, b, (R(-82), 0, 0), 0.008)
    empty("SCOOTER_exhaust", (0.42, 1.125, 0.422), b)

    # ---- everything that steers
    hy, hz = -0.80, 1.50
    h = empty("SCOOTER_handle_pivot", (0, hy, 0), b)
    wheel("SCOOTER_wheel_front_pivot", (0, fy - hy, rad), h)
    hemi("Scooter mudguard", (0, fy - hy, 0.37), (0.175, 0.40, 0.38), teal, h, (R(-10), 0, 0))
    for s in (-1, 1):
        tube("Scooter fork", [(s * 0.13, fy - hy, rad), (s * 0.15, -0.17, 0.5), (s * 0.10, -0.08, 0.72), (0, -0.02, 0.85)], 0.032, chrome, h)
        tube("Scooter handlebar", [(0, 0, hz), (s * 0.12, -0.01, hz + 0.01), (s * 0.24, 0.0, hz + 0.02), (s * 0.34, 0.02, hz), (s * 0.44, 0.02, hz), (s * 0.68, 0.02, hz)], 0.034, chrome, h)
        cyl("Scooter grip", (s * 0.56, 0.02, hz), 0.05, 0.27, rub, h, q, 0.02)
        empty(f"SCOOTER_grip_{'L' if s < 0 else 'R'}", (s * 0.55, 0.02, hz), h)
        tube("Scooter mirror stem", [(s * 0.33, 0.01, hz), (s * 0.36, -0.02, hz + 0.14), (s * 0.52, -0.05, hz + 0.26), (s * 0.70, -0.05, hz + 0.33)], 0.016, chrome, h)
        cyl("Scooter mirror back", (s * 0.74, -0.06, hz + 0.40), 0.12, 0.05, teal, h, (R(90), 0, 0), 0.02)
        cyl("Scooter mirror glass", (s * 0.74, -0.034, hz + 0.40), 0.10, 0.012, chrome, h, (R(90), 0, 0), 0.004)
    cyl("Scooter column", (0, 0, 1.10), 0.06, 0.76, teal, h)
    ball("Scooter headlight shell", (0, -0.07, hz), (0.19, 0.20, 0.17), teal, h)
    cyl("Scooter headlight ring", (0, -0.235, hz), 0.155, 0.08, chrome, h, (R(90), 0, 0), 0.03)
    ball("Scooter headlight", (0, -0.265, hz), (0.125, 0.05, 0.125), lamp, h)

    # ---- delivery box, hollow, with a lid hinged at the back
    bw, y0, y1, z0, z1 = 0.80, 0.63, 1.29, 0.96, 1.60
    for s in (-1, 1):
        box("Scooter box rack", (s * 0.2, 0.92, 0.93), (0.07, 0.56, 0.08), chrome, b, bev=0.02)
    o = box("Scooter box", (0, (y0 + y1) / 2, (z0 + z1) / 2), (bw, y1 - y0, z1 - z0), teal, b, bev=0)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z > 0.9], context="FACES_ONLY")
    bm.to_mesh(o.data)
    bm.free()
    k = o.modifiers.new("s", "SOLIDIFY")
    k.thickness, k.offset, k.use_even_offset = 0.05, -1, True
    k = o.modifiers.new("b", "BEVEL")
    k.width, k.segments = 0.022, 4
    li = empty("SCOOTER_box_lid_pivot", (0, y1, z1 + 0.005), b)
    box("Scooter box lid", (0, (y0 - y1) / 2, 0.055), (bw + 0.05, y1 - y0 + 0.05, 0.11), yel, li, bev=0.045)
    box("Scooter lid latch", (0, y0 - y1 - 0.035, 0.0), (0.14, 0.03, 0.10), chrome, li, bev=0.012)
    yc, zc = (y0 + y1) / 2, (z0 + z1) / 2
    for loc, rot, w in (((-bw / 2, yc, zc), (R(90), 0, R(-90)), y1 - y0), ((0, y1, zc), (R(90), 0, R(180)), bw)):
        out = Vector((-1, 0, 0)) if loc[0] else Vector((0, 1, 0))
        box("Scooter box label", Vector(loc) + out * 0.004, (w - 0.05, 0.02, 0.30), cream, b, (0, 0, rot[2]), 0.009)
        t = txt("Box text", "SLOWMATO", Vector(loc) + out * 0.016, 0.2, ink, b, rot, ex=0.003, bev=0)
        bpy.context.view_layer.update()
        t.data.size *= (w - 0.12) / t.dimensions.x

    empty("SCOOTER_seat", (0, 0.10, 0.47), b)
    return root


def cobra():
    """The nagin. 3.9 tall with her body raised, faces -y, coil on the floor (radius about 0.95). No eyelids on purpose: snakes have none.

    Bend her with COBRA_body_pivot, COBRA_neck1_pivot, COBRA_neck2_pivot and COBRA_head_pivot: x positive = forward and down, y = sideways.
    Turn COBRA_body_pivot on z by 180 degrees to show her back: the specs mark is on the back of the hood, as on a real Indian cobra.
    COBRA_hood_pivot scale: closed (0.4, 0.9, 1), open (1, 1, 1). COBRA_mouth_pivot x positive opens the jaw (0.9 is wide).
    COBRA_tongue_pivot scale y: 0.01 is in, 1 is out. COBRA_flower_pivot can be dropped.
    """
    olive, belly, belly2 = mat("Cobra skin", (0.30, 0.235, 0.05), 0.38, coat=0.45), mat("Cobra belly", (0.95, 0.80, 0.50), 0.5, coat=0.2), mat("Cobra belly line", (0.80, 0.60, 0.30), 0.55)
    dark, cream = mat("Cobra band", (0.10, 0.065, 0.02), 0.5), mat("Cobra mark", (1.0, 0.93, 0.74), 0.5)
    maw, tong, ivory = mat("Cobra mouth", (0.55, 0.05, 0.09), 0.5, coat=0.4), mat("Cobra tongue", (0.75, 0.02, 0.06), 0.4), mat("Cobra fang", (0.98, 0.96, 0.88), 0.2, coat=1)
    petal, pollen = mat("Cobra petal", (0.95, 0.06, 0.30), 0.5, coat=0.2), mat("Cobra pollen", (1.0, 0.72, 0.05), 0.6)

    def skin(name, rings, par, half=0.30, seg=48, mats=(olive, belly, belly2)):
        """Closed body from rings [(z, half width, half depth, y)]. The front `half` of the circle is belly, with a thin line every third ring."""
        me = bpy.data.meshes.new(name)
        v = [(math.cos(a * math.tau / seg) * rx, math.sin(a * math.tau / seg) * ry + y, z) for z, rx, ry, y in rings for a in range(seg)]
        f, mi = [], []
        for i in range(len(rings) - 1):
            for a in range(seg):
                f.append((i * seg + a, i * seg + (a + 1) % seg, (i + 1) * seg + (a + 1) % seg, (i + 1) * seg + a))
                front = abs((a + 0.5) / seg - 0.75) < half / 2
                mi.append((2 if i % 3 == 2 else 1) if front else 0)
        f += [tuple(reversed(range(seg))), tuple(range((len(rings) - 1) * seg, len(rings) * seg))]
        me.from_pydata(v, [], f)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", mi + [0, 0])
        o = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(o)
        return fin(o, name, None, par)

    def limb(name, L, r0, r1, par, n=24):
        """One stretch of body with round ends, so it still looks whole when it bends."""
        rings = [(-r0 * math.cos(a), r0 * math.sin(a), r0 * math.sin(a), 0) for a in (0.08, 0.45, 0.85, 1.2)]
        rings += [(L * i / n, r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * i / n, 0) for i in range(n + 1)]
        rings += [(L + r1 * math.cos(a), r1 * math.sin(a), r1 * math.sin(a), 0) for a in (1.2, 0.85, 0.45, 0.08)]
        return skin(name, rings, par)

    root = empty("COBRA_root", (0, 0, 0))
    # ---- the coil: a spiral that climbs into the raised body, and a tail tip
    pts, rad = [], []
    for i in range(61):
        t = i / 60
        a = R(-90) + t * math.tau * 2.25
        q = 0.80 - 0.62 * max(0, t - 0.42) / 0.58
        pts.append((math.cos(a) * q, math.sin(a) * q, 0.21 + 0.52 * t**1.25))
        rad.append(0.05 + 0.21 * min(1, t * 3.2) if t < 0.32 else 0.26 + 0.03 * t)
    taper("Cobra coil", pts, rad, olive, root)
    taper("Cobra tail", [(0, -0.8, 0.19), (-0.25, -0.98, 0.14), (-0.55, -1.02, 0.12), (-0.78, -1.0, 0.22), (-0.86, -0.98, 0.4)], [0.07, 0.08, 0.07, 0.05, 0.012], olive, root)

    b = empty("COBRA_body_pivot", (0, 0, 0.62), root)
    limb("Cobra body", 0.78, 0.30, 0.275, b)
    n1 = empty("COBRA_neck1_pivot", (0, 0, 0.78), b)
    limb("Cobra neck low", 0.72, 0.275, 0.25, n1)
    n2 = empty("COBRA_neck2_pivot", (0, 0, 0.72), n1)
    limb("Cobra neck high", 1.05, 0.25, 0.23, n2)

    # ---- the hood: a flat shield around the upper neck, edges curling forward
    hd = empty("COBRA_hood_pivot", (0, 0.02, 0.0), n2)
    N, seg, H = 30, 56, 1.34

    def width(t):
        return 0.20 + 0.80 * math.sin(math.pi * min(1, t) ** 0.72) ** 0.85

    def surface(x, t, back=True):
        """Point on the hood: x from -1 to 1 across, t from 0 to 1 up."""
        w, d = width(t), 0.055 + 0.11 * math.sin(math.pi * t)
        s = math.sqrt(max(0, 1 - x * x))
        return Vector((x * w, (d * s if back else -d * s) - 0.20 * (x * w) ** 2, -0.16 + H * t))

    v, f, mi = [], [], []
    for i in range(N + 1):
        t = 0.015 + 0.97 * i / N
        for a in range(seg):
            c, s = math.cos(a * math.tau / seg), math.sin(a * math.tau / seg)
            v.append(surface(c, t, s >= 0))
    for i in range(N):
        for a in range(seg):
            f.append((i * seg + a, i * seg + (a + 1) % seg, (i + 1) * seg + (a + 1) % seg, (i + 1) * seg + a))
            u = (a + 0.5) / seg
            c = math.cos(u * math.tau)
            front = u > 0.5 and abs(c) < 0.86
            mi.append((3 if i in (5, 6, 9, 10) else 2 if i % 3 == 2 else 1) if front else 0)
    f += [tuple(reversed(range(seg))), tuple(range(N * seg, (N + 1) * seg))]
    me = bpy.data.meshes.new("Cobra hood")
    me.from_pydata(v, [], f)
    for m in (olive, belly, belly2, dark):
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mi + [0, 0])
    o = bpy.data.objects.new("Cobra hood", me)
    bpy.context.collection.objects.link(o)
    fin(o, "Cobra hood", None, hd)

    # the specs mark on the back: two rings and a curved bridge underneath
    def on_back(x, z, lift):
        t = (z + 0.16) / H
        p = surface(max(-0.98, min(0.98, x / width(t))), t)
        return (p.x, p.y + lift, p.z)

    cz, cx, rr = 0.68, 0.42, 0.235
    for s in (-1, 1):
        ring = [on_back(s * cx + math.cos(R(a)) * rr, cz + math.sin(R(a)) * rr, 0.012) for a in range(0, 390, 15)]
        tube("Cobra mark ring", ring, 0.095, dark, hd)
        tube("Cobra mark ring in", [(x, y + 0.055, z) for x, y, z in ring], 0.055, cream, hd)
        dot = ball("Cobra mark dot", on_back(s * cx, cz, 0.008), (0.105, 0.035, 0.105), dark, hd, seg=20)
        dot.rotation_euler.z = R(-s * 14)
    bridge = [on_back(math.sin(R(a)) * 0.42, cz - 0.10 - math.cos(R(a)) * 0.34, 0.012) for a in range(-62, 63, 6)]
    tube("Cobra mark bridge", bridge, 0.095, dark, hd)
    tube("Cobra mark bridge in", [(x, y + 0.055, z) for x, y, z in bridge], 0.055, cream, hd)

    # ---- head
    h = empty("COBRA_head_pivot", (0, 0, 1.10), n2)
    h.scale = (1.25,) * 3
    clay("Cobra head", [((0, 0.02, 0.20), (0.40, 0.40, 0.30)), ((0, -0.22, 0.17), (0.40, 0.36, 0.21)), ((0, -0.46, 0.14), (0.30, 0.30, 0.155)), ((0.24, -0.04, 0.12), (0.22, 0.30, 0.18)), ((-0.24, -0.04, 0.12), (0.22, 0.30, 0.18))], olive, h, voxel=0.03, keep=0.5)
    ball("Cobra palate", (0, -0.36, 0.045), (0.29, 0.34, 0.06), maw, h)
    for s in (-1, 1):
        ball("Cobra nostril", (s * 0.095, -0.725, 0.19), (0.022, 0.018, 0.016), dark, h, seg=16)
        e = eye("COBRA", 0 if s < 0 else 1, h, (s * 0.235, -0.24, 0.40), 0.215, "cobra", angle=44)
        fg = taper("Cobra fang", [(s * 0.15, -0.60, 0.05), (s * 0.152, -0.625, -0.05), (s * 0.15, -0.605, -0.10), (s * 0.148, -0.58, -0.155)], [0.042, 0.036, 0.022, 0.004], ivory, h)
    j = empty("COBRA_mouth_pivot", (0, -0.02, 0.05), h)
    clay("Cobra jaw", [((0, -0.10, -0.06), (0.36, 0.28, 0.10)), ((0, -0.34, -0.055), (0.32, 0.32, 0.085)), ((0, -0.52, -0.045), (0.23, 0.20, 0.07))], belly, j, voxel=0.03, keep=0.5)
    ball("Cobra mouth floor", (0, -0.36, 0.005), (0.25, 0.30, 0.035), maw, j)
    tg = empty("COBRA_tongue_pivot", (0, -0.60, -0.005), j)
    tube("Cobra tongue", [(0, 0.05, 0), (0, -0.12, 0.012), (0, -0.26, 0.0), (0, -0.34, -0.03)], 0.026, tong, tg)
    for s in (-1, 1):
        taper("Cobra tongue tip", [(0, -0.33, -0.028), (s * 0.03, -0.40, -0.05), (s * 0.085, -0.47, -0.05), (s * 0.12, -0.51, -0.03)], [0.024, 0.02, 0.013, 0.003], tong, tg)
    tg.scale = (1, 0.01, 1)

    # ---- a flower, like one tucked behind an ear
    fl = empty("COBRA_flower_pivot", (0.40, -0.06, 0.46), h, (R(66), R(12), R(34)))
    for i in range(5):
        a = i * math.tau / 5
        ball("Cobra petal", (math.cos(a) * 0.12, math.sin(a) * 0.12, 0), (0.115, 0.085, 0.035), petal, fl, (0, R(-14), a), seg=24)
    ball("Cobra pollen", (0, 0, 0.03), (0.06, 0.06, 0.045), pollen, fl, seg=20)
    hd.scale = (0.4, 0.9, 1)
    return root


# ---------- Ana-Honda: the anaconda and the bike kit ----------
ANA_LINKS = 56


def anaconda():
    """Ana, a green anaconda. Her body is 56 overlapping links, posed along any curve with slither() in lib.py.

    Head faces -y, about 1.1 wide. ANACONDA_mouth_pivot x positive opens the jaw (1.0 is a gulp). No eyelids: snakes have none.
    Brows: ANACONDA_brow0 and brow1_pivot, z down and y tilt for bored or angry. ANACONDA_tongue_pivot scale y 0.01 in, 1 out.
    ANACONDA_gaze0 and gaze1 turn the eyes.
    """
    green, belly = mat("Ana skin", (0.13, 0.33, 0.045), 0.36, coat=0.5), mat("Ana belly", (0.95, 0.74, 0.22), 0.5, coat=0.2)
    line_, spot = mat("Ana belly line", (0.78, 0.53, 0.1), 0.55), mat("Ana spot", (0.018, 0.045, 0.018), 0.42, coat=0.4)
    maw, tong = mat("Ana mouth", (0.6, 0.05, 0.1), 0.5, coat=0.4), mat("Ana tongue", (0.9, 0.12, 0.25), 0.4)
    ivory, dark = mat("Ana tooth", (0.98, 0.96, 0.88), 0.2, coat=1), mat("Ana brow", (0.045, 0.14, 0.02), 0.45, coat=0.4)

    root = empty("ANACONDA_root", (0, 0, 0))
    seg = 40
    for i in range(ANA_LINKS):
        r = ana_radius(i)
        half = 0.13
        rings = [(-half - r * math.sin(a), r * math.cos(a)) for a in (1.45, 1.1, 0.75, 0.38)] + [(-half, r), (0, r), (half, r)] + [(half + r * math.sin(a), r * math.cos(a)) for a in (0.38, 0.75, 1.1, 1.45)]
        rings = [(y, q * ana_radius(min(ANA_LINKS - 1, max(0, i - y / 0.18))) / r) for y, q in rings]  # taper along the link, so the tail is smooth
        v = [(math.cos(a * math.tau / seg) * q, y, math.sin(a * math.tau / seg) * q) for y, q in rings for a in range(seg)]
        f, mi = [], []
        for k in range(len(rings) - 1):
            for a in range(seg):
                f.append((k * seg + a, (k + 1) * seg + a, (k + 1) * seg + (a + 1) % seg, k * seg + (a + 1) % seg))
                low = abs((a + 0.5) / seg - 0.75) < 0.145
                mi.append((2 if i % 2 else 1) if low else 0)
        f += [tuple(range(seg)), tuple(reversed(range((len(rings) - 1) * seg, len(rings) * seg)))]
        me = bpy.data.meshes.new(f"Ana link{i}")
        me.from_pydata(v, [], f)
        for m in (green, belly, line_):
            me.materials.append(m)
        me.polygons.foreach_set("material_index", mi + [0, 0])
        o = bpy.data.objects.new(f"Ana link{i}", me)
        bpy.context.collection.objects.link(o)
        p = empty(f"ANACONDA_link{i}_pivot", (0, i * 0.18, r), root)
        fin(o, f"Ana link{i}", None, p)
        if r > 0.11 and i > 1:
            if i % 3 == 0:  # two rows of big saddle spots on the back
                s = 1 if i % 6 == 0 else -1
                a = R(90 - s * 24)
                ball("Ana spot", (math.cos(a) * r * 0.93, 0, math.sin(a) * r * 0.93), (r * 0.56, 0.2, r * 0.11), spot, p, (0, R(s * 24), 0), 24)
            if i % 3 == 1:  # eye-shaped spots along both sides
                for s in (-1, 1):
                    ball("Ana side spot", (s * r * 0.95, 0, r * 0.14), (r * 0.1, 0.13, r * 0.3), spot, p, seg=20)
                    ball("Ana side dot", (s * r * 1.0, 0, r * 0.14), (r * 0.08, 0.065, r * 0.15), belly, p, seg=16)

    h = empty("ANACONDA_head_pivot", (0, -0.05, 0.36), root)
    h.scale = (1.3,) * 3
    clay("Ana head", [((0, 0.06, 0.10), (0.36, 0.38, 0.25)), ((0, -0.24, 0.10), (0.42, 0.40, 0.21)), ((0, -0.56, 0.07), (0.37, 0.34, 0.155)), ((0.26, -0.08, 0.06), (0.20, 0.32, 0.17)), ((-0.26, -0.08, 0.06), (0.20, 0.32, 0.17))], green, h, voxel=0.03, keep=0.5)
    ball("Ana palate", (0, -0.42, -0.035), (0.33, 0.42, 0.06), maw, h)
    for s in (-1, 1):
        k = 0 if s < 0 else 1
        ball("Ana nostril", (s * 0.13, -0.86, 0.13), (0.032, 0.022, 0.024), spot, h, seg=16)
        eye("ANACONDA", k, h, (s * 0.235, -0.26, 0.33), 0.205, "cobra", angle=46)
        b = empty(f"ANACONDA_brow{k}_pivot", (s * 0.235, -0.28, 0.50), h)
        taper("Ana brow", [(-0.2, -0.05, -0.02), (-0.1, -0.13, 0.03), (0, -0.16, 0.045), (0.1, -0.13, 0.03), (0.2, -0.05, -0.02)], [0.035, 0.06, 0.068, 0.06, 0.035], dark, b)
        ball("Ana cheek line", (s * 0.40, -0.14, 0.05), (0.055, 0.2, 0.04), spot, h, (0, 0, R(s * 12)), 20)
        for q, y in enumerate((-0.78, -0.62, -0.44)):
            x = s * (0.16 + 0.075 * q)
            taper("Ana tooth", [(x, y, -0.03), (x, y, -0.09), (x * 0.98, y + 0.01, -0.13 + 0.015 * q)], [0.038, 0.028, 0.005], ivory, h)
    deep = mat("Ana throat", (0.22, 0.01, 0.03), 0.6, coat=0.3)
    ball("Ana throat", (0, -0.15, -0.055), (0.335, 0.24, 0.125), deep, h)
    ball("Ana throat", (0, -0.05, -0.05), (0.32, 0.20, 0.20), deep, h)
    j = empty("ANACONDA_mouth_pivot", (0, 0.04, -0.03), h)
    ball("Ana throat", (0, -0.17, 0.0), (0.325, 0.22, 0.09), deep, j)
    clay("Ana jaw", [((0, -0.14, -0.07), (0.38, 0.30, 0.10)), ((0, -0.42, -0.065), (0.37, 0.34, 0.085)), ((0, -0.66, -0.055), (0.28, 0.22, 0.07))], belly, j, voxel=0.03, keep=0.5)
    ball("Ana mouth floor", (0, -0.46, 0.0), (0.30, 0.38, 0.035), maw, j)
    tg = empty("ANACONDA_tongue_pivot", (0, -0.78, 0.0), j)
    tube("Ana tongue", [(0, 0.05, 0), (0, -0.12, 0.012), (0, -0.28, 0.0), (0, -0.36, -0.03)], 0.03, tong, tg)
    for s in (-1, 1):
        taper("Ana tongue tip", [(0, -0.35, -0.028), (s * 0.03, -0.42, -0.05), (s * 0.085, -0.49, -0.05), (s * 0.12, -0.53, -0.03)], [0.028, 0.023, 0.014, 0.003], tong, tg)
    tg.scale = (1, 0.01, 1)
    import lib

    bpy.context.view_layer.update()
    lib.slither(lib.Model(root, [root, *root.children_recursive]), None, [(0.15, -0.55, 2.0), (0.1, 0.1, 1.75), (0, 0.35, 1.0), (-0.1, 0.1, 0.42), (-0.9, -0.35, 0.3), (-1.5, 0.5, 0.3), (-0.4, 1.3, 0.3), (1.2, 1.1, 0.3), (1.9, 0.1, 0.28), (1.2, -0.9, 0.2), (0.3, -1.25, 0.1)])
    return root


def ana_radius(i):
    """Thickness of link i, from the neck (0) to the tail tip."""
    t = i / (ANA_LINKS - 1)
    return 0.30 + 0.05 * math.sin(math.pi * min(1, t * 1.6)) if t < 0.62 else 0.30 * max(0.1, (1 - ((t - 0.62) / 0.38) ** 1.5))


# Ana's body on the bike, seen from the side: head first, in the x-z plane, nose to +x
ANA_BIKE_CURVE = [(1.28, 0, 2.62), (1.0, 0, 2.3), (0.55, 0, 2.02), (0, 0, 1.92), (-0.7, 0, 1.86), (-1.4, 0, 1.95), (-1.86, 0, 1.72), (-1.55, 0, 1.36), (-0.9, 0, 1.28), (0, 0, 1.3), (0.62, 0, 1.18), (0.72, 0, 0.8), (0.3, 0, 0.6), (-0.5, 0, 0.58), (-1.2, 0, 0.5), (-2.1, 0, 0.56), (-2.75, 0, 0.85)]


def ana_bike():
    """Everything that turns Ana into a motorbike: wheels, forks, handlebar, seat, exhaust, lamp and plate. Faces +x, 4.4 long.

    ABIKE_wheel_front_pivot and ABIKE_wheel_rear_pivot turn about y (positive rolls forward). ABIKE_trim_pivot holds the rest.
    Ana's body follows M.ANA_BIKE_CURVE. Her seat is at (-0.75, 0, 2.28). Original design: no real brand on it.
    """
    chrome, red = mat("Abike chrome", (0.9, 0.91, 0.95), 0.1, 1), mat("Abike red", (0.85, 0.02, 0.03), 0.22, coat=0.9)
    blk, lamp = mat("Abike black", (0.03, 0.03, 0.035), 0.6), mat("Abike lamp", (1, 0.93, 0.65), 0.1, emit=1.5)
    wh, ink = mat("Abike plate", (0.98, 0.97, 0.92), 0.4), mat("Abike ink", (0.02, 0.02, 0.03), 0.5)
    tail, hot = mat("Abike tail light", (1, 0.05, 0.03), 0.2, emit=1.2), mat("Abike pipe hole", (0.02, 0.02, 0.02), 0.9)
    root = empty("ABIKE_root", (0, 0, 0))
    rad, fx, rx = 0.80, 1.72, -1.72
    for n, x in (("front", fx), ("rear", rx)):
        p = empty(f"ABIKE_wheel_{n}_pivot", (x, 0, rad), root)
        t = tyre()
        t.name = f"Abike tyre {n}"
        t.parent, t.rotation_euler, t.scale = p, (0, 0, R(90)), (rad / 0.424,) * 3
    b = empty("ABIKE_trim_pivot", (0, 0, 0), root)
    for s in (-1, 1):
        y = s * 0.30
        tube("Abike fork", [(fx, y, rad), (fx - 0.16, y, 1.3), (fx - 0.34, y, 1.85), (fx - 0.5, y * 0.9, 2.3)], 0.06, chrome, b)
        tube("Abike swing arm", [(rx, y, rad), (rx + 0.5, y * 1.25, 0.86), (rx + 1.1, y * 1.3, 0.95)], 0.055, chrome, b)
        cyl("Abike axle", (fx, y, rad), 0.1, 0.1, red, b, (R(90), 0, 0))
        cyl("Abike axle", (rx, y, rad), 0.1, 0.1, red, b, (R(90), 0, 0))
        tube("Abike bar", [(0.95, 0, 2.68), (0.92, s * 0.25, 2.8), (0.82, s * 0.5, 2.9), (0.68, s * 0.72, 2.84), (0.55, s * 0.86, 2.8)], 0.042, chrome, b)
        cyl("Abike grip", (0.58, s * 0.83, 2.81), 0.068, 0.3, blk, b, (R(90), 0, R(s * 42)), 0.02)
        tube("Abike mirror stem", [(0.82, s * 0.5, 2.9), (0.85, s * 0.6, 3.15), (0.82, s * 0.72, 3.3)], 0.022, chrome, b)
        ball("Abike mirror", (0.82, s * 0.78, 3.38), (0.05, 0.17, 0.12), red, b)
        tube("Abike exhaust", [(0.55, s * 0.36, 0.75), (-0.2, s * 0.44, 0.52), (-1.1, s * 0.46, 0.5), (-1.7, s * 0.46, 0.62)], 0.075, chrome, b)
        cyl("Abike muffler", (-2.1, s * 0.46, 0.75), 0.115, 0.95, chrome, b, (0, R(-72), 0), 0.03, 0.15)
        cyl("Abike muffler hole", (-2.56, s * 0.46, 0.898), 0.095, 0.04, hot, b, (0, R(-72), 0), 0)
    me = bpy.data.meshes.new("Abike mudguard")
    v, n = [], 22
    for k in range(n + 1):
        q = R(28 + 122 * k / n)
        for y, d in ((-0.25, 0.90), (-0.17, 0.97), (0, 1.0), (0.17, 0.97), (0.25, 0.90)):
            v.append((fx + math.cos(q) * d, y, rad + math.sin(q) * d))
    me.from_pydata(v, [], [(k * 5 + w, k * 5 + w + 1, k * 5 + w + 6, k * 5 + w + 5) for k in range(n) for w in range(4)])
    o = bpy.data.objects.new("Abike mudguard", me)
    bpy.context.collection.objects.link(o)
    fin(o, "Abike mudguard", red, b).modifiers.new("s", "SOLIDIFY").thickness = 0.05
    bpy.context.view_layer.update()
    pill = ball("Abike seat", (-0.85, 0, 2.2), (0.78, 0.36, 0.13), blk, b, (0, R(4), 0))
    ball("Abike seat hump", (-1.55, 0, 2.3), (0.3, 0.33, 0.17), red, b)
    ball("Abike tank", (0.18, 0, 2.18), (0.56, 0.42, 0.25), red, b, (0, R(-10), 0))
    cyl("Abike tank cap", (0.18, 0, 2.44), 0.11, 0.05, chrome, b, (0, R(-10), 0))
    ball("Abike tail light", (-2.0, 0, 2.02), (0.08, 0.2, 0.08), tail, b)
    box("Abike plate", (-2.18, 0, 1.55), (0.05, 0.66, 0.26), wh, b, bev=0.02)
    for s in (-1, 1):
        box("Abike side plate", (-0.15, s * 0.40, 1.58), (1.0, 0.05, 0.3), wh, b, bev=0.022)
        txt("Abike text", "ANA", (-0.15, s * 0.432, 1.58), 0.3, ink, b, (R(90), 0, 0 if s < 0 else R(180)), ex=0.004, bev=0)
    for s in (-1, 1):
        cyl("Abike engine fin", (0.2, s * 0.3, 0.95), 0.27, 0.16, chrome, b, (R(90), 0, 0), 0.04)
        cyl("Abike engine cap", (0.2, s * 0.4, 0.95), 0.15, 0.06, red, b, (R(90), 0, 0), 0.02)
    return root

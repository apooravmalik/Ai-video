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
        if len(o.data.polygons) == 6 and not o.modifiers:  # plain boxes: flat faces, or they shade like pillows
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

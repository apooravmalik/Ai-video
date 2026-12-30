"""One single take for "Teri Aankhein", the flirt video. No cuts: one scene, one camera, 471 frames.

Frame numbers are both source and output frames. The nagin never blinks: snakes have no eyelids.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "studio"))
from lib import *

GX, GS = -0.62, 0.9  # Guttu: place and size
CX, CY, CS = 0.55, 1.95, 0.95  # the nagin, behind the wall
OPEN, SHUT = (1, 1, 1), (0.4, 0.9, 1)


# ---------- small helpers ----------
def rx(o, f, x=0, y=0, z=0):
    key(o, f, rot=(R(x), R(y), R(z)))


def roof():
    """Terrace, with a chest-high wall across the back."""
    add("terrace")
    wall, cap = mat("Lean wall", (0.98, 0.70, 0.42), 0.85), mat("Lean cap", (0.95, 0.93, 0.88), 0.8)
    box("Lean wall", (0, 0.98, 0.62), (9, 0.26, 1.24), wall)
    box("Lean cap", (0, 0.98, 1.28), (9, 0.4, 0.11), cap)


def bird():
    """Guttu leaning back against the wall, wings at his sides so both stay in the picture. Specs down."""
    rig, g = make_guttu((GX, -0.05, 0), GS, mood="smug", tiffin=False)
    rig.rotation_euler.y = R(-4)
    g["Wing_R_pivot"].rotation_euler = (R(14), R(-150), 0)
    g["Wing_L_pivot"].rotation_euler = (R(14), R(150), 0)
    bpy.context.view_layer.update()
    return rig, g


EXPRESSIONS["love"] = dict(lid=(-0.85, -0.85), tilt=-0.1, brow=(0.045, 0.045), pup=0.12, open=0.05, look=(0.03, 0.03))


def bare_face(g, frame=1):
    """No specs on his face from `frame` on."""
    for n in ("Goggles_pivot", "Goggle_strap_down"):
        if frame > 1:
            hide(g[n], 1, False)
        hide(g[n], frame, True)


def loose_specs(g, par):
    """A copy of his specs hanging on a new empty, to hold in a wing or lie on the floor."""
    k = empty("SPECS_loose", (0, 0, 0), par)
    for o in list(g["Goggles_pivot"].children):
        c = o.copy()
        bpy.context.collection.objects.link(c)
        c.parent, c.matrix_parent_inverse = k, Matrix()
        c.matrix_basis = o.matrix_basis
    return k


def heart_shape(name, m, par=None, loc=(0, 0, 0), size=0.3, depth=0.32):
    """A puffy heart facing the camera, `size` wide."""
    n, rows = 40, 7
    pts = []
    for i in range(n):
        t = i * math.tau / n
        pts.append((16 * math.sin(t) ** 3 / 32, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 2.5) / 32))
    v, f = [], []
    for j in range(rows):
        a = -math.pi / 2 + math.pi * (j + 0.5) / rows
        k = math.cos(a) ** 0.6
        v += [(x * k * size, math.sin(a) * depth * size, z * k * size) for x, z in pts]
    for j in range(rows - 1):
        f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    f += [tuple(reversed(range(n))), tuple(range((rows - 1) * n, rows * n))]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    return fin(o, name, m, par)


def love_eyes(g):
    """Wide eyes with hearts for pupils."""
    expression(g, "love")
    goggles_on(g)
    red = mat("Heart eye", (0.95, 0.02, 0.10), 0.3, coat=0.6, emit=0.15)
    for k in (0, 1):
        q = g[f"Pupil{k}"]
        c = Vector(((-1, 1)[k] * 0.225, -0.37, 0.12))
        d = (q.location - c).normalized()
        o = heart_shape(f"Heart eye{k}", red, g["Head_pivot"], c + d * 0.232, 0.30, 0.12)
        o.rotation_euler = (-d).to_track_quat("Y", "Z").to_euler()
        g.parts.append(o)
        q.scale = g[f"Iris{k}"].scale = (0.001,) * 3
        g[f"Glint{k}"].location = c + d * 0.262 + Vector((-0.06, 0, 0.055))


def hearts(first, last, spots, life=44, step=9):
    """Hearts pop up around his head, float, and fade away. spots: (x, z, size), given in the order they appear."""
    # "Cloud" in the name: the player gives those no shadow, so the hearts leave no smudges on her face
    red, pink = mat("Cloud heart red", (0.95, 0.02, 0.10), 0.28, coat=0.7, emit=0.12), mat("Cloud heart pink", (1.0, 0.22, 0.42), 0.28, coat=0.7, emit=0.12)
    f0, i = first, 0
    while f0 < last:
        x, z, sz = spots[i % len(spots)]
        o = heart_shape(f"Love heart{i}", (red, pink)[i % 2], None, (0, 0, 0), sz)
        s = 1 if i % 2 else -1
        key(o, max(1, f0 - 1), loc=(x, -0.35, z), sc=0.001)
        key(o, f0 + 5, loc=(x + 0.03 * s, -0.35, z + 0.16), rot=(0, R(10 * s), 0), sc=1.2)
        key(o, f0 + 10, loc=(x + 0.05 * s, -0.35, z + 0.28), sc=1.0)
        key(o, f0 + 24, loc=(x - 0.06 * s, -0.35, z + 0.62), rot=(0, R(-10 * s), 0), sc=1.05)
        key(o, f0 + life - 6, loc=(x + 0.06 * s, -0.35, z + 1.0), rot=(0, R(8 * s), 0), sc=0.95)
        key(o, f0 + life, loc=(x + 0.07 * s, -0.35, z + 1.12), sc=0.001)
        f0 += step
        i += 1


SPOTS = ((-1.0, 2.75, 0.34), (-0.28, 3.0, 0.26), (-1.15, 2.4, 0.24), (-0.66, 3.05, 0.38), (-0.9, 2.95, 0.22))


def nagin(loc=(CX, CY, 0), yaw=0, s=CS, hood=SHUT, bend=(0, 0, 0, 0), jaw=0, coil=False):
    c = add("cobra", loc=loc, scale=s)
    if not coil:  # hidden behind the wall, or below the picture
        for n in ("Cobra coil", "Cobra tail"):
            drop_part(c, n)
    c["COBRA_body_pivot"].rotation_euler.z = R(yaw)
    c["COBRA_hood_pivot"].scale = hood
    c["COBRA_mouth_pivot"].rotation_euler.x = jaw
    pose(c, bend, yaw=yaw)
    bpy.context.view_layer.update()
    return c


BONES = ("COBRA_body_pivot", "COBRA_neck1_pivot", "COBRA_neck2_pivot", "COBRA_head_pivot")


def pose(c, bend, f=None, yaw=0, side=(0, 0, 0, 0), turn=0):
    """Bend each part forward (x) and sideways (y), in degrees, from the body up to the head. turn: the head, left or right."""
    for i, (b, x, y) in enumerate(zip(BONES, bend, side)):
        r = (R(x), R(y), R(yaw if i == 0 else turn if i == 3 else 0))
        if f is None:
            c[b].rotation_euler = r
        else:
            key(c[b], f, rot=r)


def tongue(c, f, n=1):
    t = c["COBRA_tongue_pivot"]
    key(t, max(1, f - 1), rot=(0, 0, 0), sc=(1, 0.01, 1))
    for i in range(n):
        a = f + i * 9
        key(t, a + 2, rot=(R(-12), 0, 0), sc=(1, 1.1, 1))
        key(t, a + 4, rot=(R(16), 0, 0), sc=(1, 1.1, 1))
        key(t, a + 6, rot=(R(-8), 0, 0), sc=(1, 0.9, 1))
        key(t, a + 8, rot=(0, 0, 0), sc=(1, 0.01, 1))


# ---------- the shots ----------
def turned(name, rings, m, par, seg=32):
    me = bpy.data.meshes.new(name)
    v = [(math.cos(a * math.tau / seg) * rx_, math.sin(a * math.tau / seg) * ry, z) for z, rx_, ry in rings for a in range(seg)]
    f = [(i * seg + a, i * seg + (a + 1) % seg, (i + 1) * seg + (a + 1) % seg, (i + 1) * seg + a) for i in range(len(rings) - 1) for a in range(seg)]
    f += [tuple(reversed(range(seg))), tuple(range((len(rings) - 1) * seg, len(rings) * seg))]
    me.from_pydata(v, [], f)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    s = o.modifiers.new("s", "SUBSURF")
    s.levels = s.render_levels = 2
    return fin(o, name, m, par)


def feather(name, par, loc, rot, size=1.0):
    """One of Guttu's feathers, `size` 1 is 1.7 long."""
    f = empty(name, loc, par, rot)
    f.scale = (size,) * 3
    vane, tipm, shaft = [bpy.data.materials.get(n) or mat(n, c, q) for n, c, q in (("Feather vane", (0.42, 0.52, 0.72), 0.7), ("Feather tip", (0.20, 0.26, 0.45), 0.7), ("Feather shaft", (0.95, 0.92, 0.85), 0.5))]
    n = 26
    W = lambda t: 0.27 * math.sin(math.pi * min(1, 0.04 + t * 0.96)) ** 0.6 * (1.05 - 0.35 * t)
    v, fc, mi = [], [], []
    for i in range(n + 1):
        t = i / n
        for s in (-1, -0.5, 0, 0.5, 1):
            notch = 0.82 if i in (9, 17) and s == 1 else 0.86 if i == 13 and s == -1 else 1
            v.append((-0.85 + 1.7 * t - 0.10 * abs(s), 0.05 * abs(s) ** 2 - 0.05, 0.16 * math.sin(math.pi * t) + W(t) * s * notch))
    for i in range(n):
        for a in range(4):
            fc.append((i * 5 + a, (i + 1) * 5 + a, (i + 1) * 5 + a + 1, i * 5 + a + 1))
            mi.append(1 if i > n * 0.72 else 0)
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], fc)
    me.materials.append(vane), me.materials.append(tipm)
    me.polygons.foreach_set("material_index", mi)
    o = bpy.data.objects.new(name + " vane", me)
    bpy.context.collection.objects.link(o)
    fin(o, name + " vane", None, f)
    k = o.modifiers.new("s", "SOLIDIFY")
    k.thickness = 0.02
    tube(name + " shaft", [(-1.2, -0.07, -0.06), (-0.8, -0.08, 0.03), (0, -0.08, 0.17), (0.8, -0.07, 0.02)], 0.02, shaft, f)
    return f


def lying(g, at, a=-80):
    """Put Guttu's root so that his belly rests on the floor at `at` (x, y) while he leans by `a` degrees. -80: on his right side, head to screen left."""
    t = min(1, max(0, (-a - 4) / 76))
    h = (1.2 - 0.42 * t) * GS
    k = R(a)
    return Vector((at[0], at[1], h)) - Vector((math.sin(k), 0, math.cos(k))) * 1.2 * GS, (0, k, 0)


FACE = [f"{n}{k}" for n in ("Iris", "Pupil", "Glint", "Lid", "Brow") for k in (0, 1)] + ["Beak_top_pivot", "Beak_low_pivot", "Mouth", "Tongue"]


def face(g, name, frame, over=2):
    """Change his expression at `frame`, in `over` frames. The first call sets the starting face. Wings are left alone."""
    parts = [g[n] for n in FACE]
    old = [(o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in parts]
    wings = [(g[n], tuple(g[n].rotation_euler)) for n in ("Wing_L_pivot", "Wing_R_pivot")]
    expression(g, name)
    for w, v in wings:
        w.rotation_euler = v
    if name == "love":  # hearts take the place of the pupils
        for n in ("Iris0", "Iris1", "Pupil0", "Pupil1"):
            g[n].scale = (0.001,) * 3
        for q in (0, 1):
            c = Vector(((-1, 1)[q] * 0.225, -0.37, 0.12))
            g[f"Glint{q}"].location = c + (g[f"Pupil{q}"].location - c).normalized() * 0.262 + Vector((-0.06, 0, 0.055))
    new = [(o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in parts]
    for o, a, b in zip(parts, old, new):
        if frame > 1:
            key(o, frame, loc=a[0], rot=a[1], sc=a[2])
        key(o, frame + over if frame > 1 else 1, loc=b[0], rot=b[1], sc=b[2])


def S1_take():
    """Fang, drop, pull back, Guttu strolls in, she rises, bites, he tips over, says his line, winks. All in one go."""
    begin(474)
    roof()
    BITE, DOWN, LINE, WINK = 135, 172, 202, 360
    REST = GX - 0.36  # where his belly ends up
    # ================= her
    c = nagin((0.45, 1.75, -0.95), hood=SHUT, bend=(8, 6, 10, -14), jaw=0.62)
    A = (8, 6, 10, -14)
    pose(c, A, 1), pose(c, A, 43), pose(c, (4, 4, 12, -10), 68)
    pose(c, (-6, -4, 14, 4), 86, side=(-5, -4, -3, 4)), pose(c, (0, 4, 16, 14), 104, side=(4, 3, 2, -4)), pose(c, (0, 5, 18, 16), 119, side=(-1, -1, 0, 2))
    r = c.root
    key(r, 1, loc=(0.45, 1.75, -0.95)), key(r, 66, loc=(0.45, 1.75, -0.95)), key(r, 100, loc=(CX, CY, 0.08)), key(r, 108, loc=(CX, CY, 0))
    m = c["COBRA_mouth_pivot"]
    rx(m, 1, 35.5), rx(m, 44, 35.5), rx(m, 56, 2)
    # the drop, placed on the fang as she is on frame 1
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    tip = c["COBRA_head_pivot"].matrix_world @ Vector((0.148, -0.583, -0.165))
    d = empty("DROP", tip)
    venom, shine = mat("Venom", (0.80, 0.92, 0.05), 0.06, coat=1, emit=0.25), mat("Venom shine", (1, 1, 1), 0.2, emit=1)
    turned("Venom drop", [(0.02, 0.004, 0.004), (-0.02, 0.014, 0.014), (-0.05, 0.032, 0.032), (-0.085, 0.05, 0.05), (-0.115, 0.054, 0.054), (-0.145, 0.043, 0.043), (-0.165, 0.02, 0.02)], venom, d)
    ball("Venom glint", (-0.02, -0.046, -0.095), (0.011, 0.006, 0.018), shine, d, seg=16)
    key(d, 1, loc=tip, sc=0.6), key(d, 23, loc=tip, sc=1.25), key(d, 30, loc=tip, sc=(1.08, 1.08, 1.6))
    key(d, 32, loc=tip - Vector((0, 0, 0.12)), sc=(1.2, 1.2, 1.35)), key(d, 43, loc=tip - Vector((0, 0, 2.4)), sc=(1.1, 1.1, 1.5))
    hide(d, 1, False), hide(d, 44, True)
    tongue(c, 108, 1)
    # strike and back
    b = BITE - 15
    pose(c, (-10, -2, 14, 6), b + 9, yaw=-8), pose(c, (25, 17, 14, -22), BITE, yaw=-30), pose(c, (25, 17, 14, -20), BITE + 3, yaw=-30)
    pose(c, (0, 4, 14, 2), BITE + 14, yaw=-10), pose(c, (4, 8, 20, 4), BITE + 29, yaw=-14)
    rx(m, b + 5, 2), rx(m, b + 11, 58), rx(m, BITE - 1, 58), rx(m, BITE + 1, 8), rx(m, BITE + 14, 1), rx(m, 474, 1)
    hd = c["COBRA_hood_pivot"]
    key(hd, 1, sc=SHUT), key(hd, b + 4, sc=SHUT), key(hd, b + 10, sc=OPEN), key(hd, BITE + 15, sc=OPEN), key(hd, BITE + 27, sc=SHUT), key(hd, 474, sc=SHUT)
    # she glides along the wall to look down at him
    sx = REST - 0.18
    key(r, DOWN - 4, loc=(CX, CY, 0)), key(r, LINE + 6, loc=(sx, 1.9, -0.42)), key(r, 474, loc=(sx, 1.9, -0.42))
    pose(c, (4, 10, 22, 8), DOWN - 2, yaw=-22, side=(-4, -2, 0, 0))
    pose(c, (6, 14, 26, 12), LINE - 10, yaw=-12, side=(-7, -4, 2, 0), turn=-6)
    pose(c, (8, 16, 28, 16), LINE + 40, side=(-2, -3, 0, 12), turn=-14), pose(c, (8, 16, 28, 16), LINE + 82, side=(-2, -3, 0, 12), turn=-14)
    pose(c, (8, 16, 28, 14), LINE + 96, side=(-1, -2, 0, -12), turn=-8), pose(c, (8, 16, 28, 14), WINK + 26, side=(-1, -2, 0, -12), turn=-8)
    for fr, y in ((40, 0), (62, 10), (86, -9), (113, 7)):  # looks at us: is he serious?
        pose(c, (8, 14, 24, -20), WINK + fr, side=(0, 0, 0, y), turn=-4)

    # ================= Guttu
    g = add("guttu", scale=GS)
    drop_part(g, "DABBA_sponsor_slot")
    wl, wr, h = g["Wing_L_pivot"], g["Wing_R_pivot"], g["Head_pivot"]
    red = mat("Heart eye", (0.95, 0.02, 0.10), 0.3, coat=0.6, emit=0.15)
    expression(g, "love")
    eyes = []
    for q in (0, 1):
        e = Vector(((-1, 1)[q] * 0.225, -0.37, 0.12))
        n = (g[f"Pupil{q}"].location - e).normalized()
        o = heart_shape(f"Heart eye{q}", red, h, e + n * 0.232, 0.30, 0.12)
        o.rotation_euler = (-n).to_track_quat("Y", "Z").to_euler()
        eyes.append(o)
    goggles_on(g)
    LOVE = DOWN + 13
    face(g, "smug", 1), face(g, "shock", BITE), face(g, "love", LOVE, 3)
    for o in eyes:
        key(o, 1, sc=0.001), key(o, LOVE, sc=0.001), key(o, LOVE + 4, sc=1.35), key(o, LOVE + 8, sc=1.0)
    # strolls in from the left with a waddle
    keys, START = [], 58
    for n in range(9):
        t = n / 8
        keys.append((START + n * 5, -4 + (7 if n % 2 else -7) * (1 if 0 < n < 8 else 0), -3.35 + (GX + 3.35) * t))
    keys = [(1, -4, -3.35)] + keys
    keys += [(BITE, -4, GX), (BITE + 3, -15, GX - 0.08), (BITE + 8, 3, GX), (BITE + 13, -7, GX - 0.02), (BITE + 19, -2, GX), (BITE + 23, -5, GX)]
    keys += [(DOWN - 8, -22, GX - 0.08), (DOWN - 3, -52, GX - 0.2), (DOWN, -82, GX - 0.32), (DOWN + 4, -73, GX - 0.34), (DOWN + 8, -81, REST), (DOWN + 14, -80, REST), (474, -80, REST)]
    for fr, a, x in keys:
        l, q = lying(g, (x, -0.35), a)
        key(g.root, fr, loc=l, rot=q)
    for q, o in enumerate(g.all("Foot")):  # feet swing while he walks
        z = o.rotation_euler.z
        l = o.location.copy()
        key(o, 1, loc=l, rot=(0, 0, z)), key(o, START, loc=l, rot=(0, 0, z))
        for n in range(1, 8):
            up = (n + q) % 2
            key(o, START + n * 5, loc=l + Vector((0, 0, 0.10 * up)), rot=(R(-16 if up else 10), 0, z))
        key(o, START + 40, loc=l, rot=(0, 0, z)), key(o, 474, loc=l, rot=(0, 0, z))
    rx(h, 1, 0, 0, -8), rx(h, 98, 0, 0, -8), rx(h, 112, 0, 4, 6), rx(h, BITE, 0, 4, 6), rx(h, BITE + 3, 4, -14, 0), rx(h, BITE + 9), rx(h, DOWN + 2)
    rx(h, DOWN + 14, 0, 30, 0), rx(h, LINE + 4, 0, 30, 0), rx(h, LINE + 20, -6, 24, 16), rx(h, LINE + 56, -6, 24, 18), rx(h, LINE + 82, -2, 34, 10), rx(h, LINE + 118, 0, 30, 4), rx(h, WINK, 0, 34, 0)
    for fr, x, y, z in ((6, 5, 25, -4), (22, 5, 25, -4), (32, 0, 33, 0), (58, 0, 27, 0), (84, 0, 35, 0), (113, 0, 29, 0)):
        rx(h, WINK + fr, x, y, z)
    rx(wl, 1, 14, 150)
    for n in range(8):
        rx(wl, START + n * 5, 14 + (10 if n % 2 else -10), 150), rx(wr, START + n * 5, 14 + (-10 if n % 2 else 10), -150)
    rx(wl, START + 42, 14, 150), rx(wl, BITE, 14, 150), rx(wl, BITE + 4, 10, 118), rx(wl, BITE + 25, 10, 126), rx(wl, DOWN + 2, 10, 134), rx(wl, LINE, 14, 146)
    rx(wl, LINE + 20, 14, 146), rx(wl, LINE + 34, 24, 112), rx(wl, LINE + 86, 24, 116), rx(wl, LINE + 106, 14, 146), rx(wl, 474, 14, 146)
    rx(wr, START + 42, 14, -150), rx(wr, BITE, 14, -150), rx(wr, BITE + 4, 10, -118), rx(wr, BITE + 25, 10, -126), rx(wr, DOWN - 5, 8, -90), rx(wr, DOWN + 1, 6, -30), rx(wr, LINE - 8, 6, -24), rx(wr, 474, 6, -24)

    # ================= specs fly off and land in front of him
    bpy.context.scene.frame_set(BITE)
    bpy.context.view_layer.update()
    l, q, sc = g["Goggles_pivot"].matrix_world.decompose()
    k, q = loose_specs(g, None), q.to_euler()
    fx = REST + 0.42
    key(k, BITE, loc=l, rot=q, sc=sc)
    key(k, BITE + 9, loc=(-0.35, -0.8, 3.5), rot=(q.x - 2.6, 0.3, -0.5), sc=sc)
    key(k, BITE + 19, loc=(fx + 0.02, -1.2, 1.2), rot=(q.x - 4.8, 0.2, -0.4), sc=sc)
    key(k, BITE + 24, loc=(fx, -1.35, -0.06), rot=(R(4) - math.tau, 0, R(-14)), sc=sc)
    key(k, BITE + 28, loc=(fx, -1.35, 0.22), rot=(R(-14) - math.tau, 0, R(-10)), sc=sc)
    key(k, BITE + 33, loc=(fx, -1.35, -0.03), rot=(R(4) - math.tau, 0, R(-14)), sc=sc)
    key(k, 474, loc=(fx, -1.35, -0.03), rot=(R(4) - math.tau, 0, R(-14)), sc=sc)
    bpy.context.scene.frame_set(1)
    bare_face(g, BITE)
    hide(k, 1, True), hide(k, BITE, False)
    # feathers burst out and settle on the floor
    for n, (x, z, a, lx, ly, la) in enumerate(((-1.35, 3.3, 120, REST - 1.35, -1.55, 25), (-0.75, 3.55, 40, REST - 0.6, -1.95, 80))):
        q = feather(f"FEATHER_fly{n}", None, (-0.25, -0.6, 2.1), (0, 0, 0), 0.32)
        key(q, 1, loc=(-0.25, -0.6, 2.1), rot=(0, R(a), 0), sc=0.001), key(q, BITE, loc=(-0.25, -0.6, 2.1), rot=(0, R(a), 0), sc=0.001)
        key(q, BITE + 4, loc=((x - 0.25) / 2, -0.8, (z + 2.1) / 2 + 0.3), rot=(R(-20), R(a / 2), 0), sc=0.32)
        key(q, BITE + 13, loc=(x, -1.0, z), rot=(R(-35), R(24), R(la / 2)), sc=0.32)
        key(q, BITE + 32 + 4 * n, loc=((-2.35, -1.25)[n], -1.3, 1.5), rot=(R(-55), R(-26), R(la * 0.7)), sc=0.32)
        key(q, BITE + 52 + 6 * n, loc=(lx, ly, 0.05), rot=(R(-90), 0, R(la)), sc=0.32), key(q, 474, loc=(lx, ly, 0.05), rot=(R(-90), 0, R(la)), sc=0.32)
    # the plaster pops on
    skin, pad = mat("Plaster", (0.98, 0.66, 0.42), 0.7), mat("Plaster pad", (1.0, 0.84, 0.66), 0.8)
    q = empty("PLASTER", (0.30, -0.86, 1.02), g.root, (R(12), 0, R(14)))
    for a in (45, -45):
        t = empty("PLASTER_strip", (0, -0.01 if a > 0 else 0.0, 0), q, (0, R(a), 0))
        box("Plaster", (0, 0, 0), (0.46, 0.035, 0.13), skin, t, bev=0.016)
        box("Plaster pad", (0, -0.012, 0), (0.15, 0.035, 0.11), pad, t, bev=0.012)
    key(q, 1, sc=0.001), key(q, LOVE + 2, sc=0.001), key(q, LOVE + 7, sc=1.3), key(q, LOVE + 11, sc=1.0)

    # ================= the wink
    bpy.context.scene.frame_set(LOVE + 12)  # start from the open, loving eye
    o, was = g["Lid1"], tuple(g["Lid1"].rotation_euler)
    shut = (R(62), was[1], 0)
    for fr, v in ((0, was), (2, was), (5, shut), (21, shut), (26, was), (113, was)):
        key(o, WINK + fr, rot=v)
    o, bl = g["Brow1"], g["Brow1"].location.copy()
    for fr, z in ((0, 0), (2, 0), (5, 0.07), (21, 0.07), (26, 0), (113, 0)):
        key(o, WINK + fr, loc=bl - Vector((0, 0, z)))
    for fr, v in ((0, 1), (3, 1), (4, 0.001), (22, 0.001), (23, 1), (113, 1)):
        key(eyes[1], WINK + fr, sc=v)
    bpy.context.scene.frame_set(1)
    hide(g["Glint1"], 1, False), hide(g["Glint1"], WINK + 4, True), hide(g["Glint1"], WINK + 23, False)
    ey, pts = Vector((0.225, -0.37, 0.12)), []
    for i in range(13):
        a = R(-62 + 124 * i / 12)
        x, z = 0.215 * math.sin(a), 0.045 - 0.125 * math.cos(a)
        pts.append(ey + Vector((x, -math.sqrt(max(0.001, 0.288**2 - x * x - z * z)), z)))
    ln = tube("Wink line", pts, 0.02, mat("Wink ink", (0.02, 0.03, 0.09), 0.5), h)
    hide(ln, 1, True), hide(ln, WINK + 5, False), hide(ln, WINK + 22, True)
    st = empty("WINK_star", (0.66, -0.55, 0.42), h)
    me = bpy.data.meshes.new("Wink star")
    me.from_pydata([(math.sin(a * math.pi / 4) * (0.15 if a % 2 == 0 else 0.045), 0, math.cos(a * math.pi / 4) * (0.15 if a % 2 == 0 else 0.045)) for a in range(8)], [], [tuple(range(8))])
    so = bpy.data.objects.new("Wink star", me)
    bpy.context.collection.objects.link(so)
    fin(so, "Wink star", mat("Cloud wink", (1.0, 0.80, 0.12), 0.3, emit=0.8), st, smooth=False)
    so.modifiers.new("s", "SOLIDIFY").thickness = 0.03
    key(st, 1, sc=0.001), key(st, WINK + 4, sc=0.001), key(st, WINK + 8, rot=(0, 0, 0), sc=1.25), key(st, WINK + 13, rot=(0, R(35), 0), sc=1.0), key(st, WINK + 19, rot=(0, R(70), 0), sc=0.001)

    # ================= hearts
    w = lambda L: [(x + REST - 0.30, z, sz) for x, z, sz in L]
    hearts(LINE + 72, WINK - 6, w([(-1.25, 1.35, 0.26), (-0.5, 1.55, 0.32), (-1.05, 1.6, 0.22), (-0.2, 1.45, 0.24)]), step=13)
    hearts(WINK + 6, WINK + 108, w([(-1.45, 1.2, 0.30), (-0.35, 1.45, 0.36), (1.0, 1.25, 0.28), (-1.0, 1.75, 0.26), (0.35, 1.35, 0.30), (1.3, 1.6, 0.24), (-0.65, 1.3, 0.22)]), life=54, step=7)

    # ================= one camera, no cuts
    a, n, s_ = tip + Vector((-0.10, 0, -0.20)), Vector((0.45, 0.9, 1.95)), REST - 0.30
    view(
        (1, a + Vector((-0.25, -2.0, 0.05)), a),
        (34, a + Vector((-0.12, -1.85, -0.02)), a + Vector((0, 0, -0.04))),
        (54, n + Vector((-0.2, -4.6, 0.1)), n + Vector((-0.04, 0, -0.10))),
        (84, (-0.36, -8.8, 2.17), (-0.26, 0, 1.93)),
        (118, (-0.33, -8.5, 2.2), (-0.26, 0, 1.96)),
        (BITE, (-0.58, -8.8, 2.2), (-0.51, 0, 1.94)),
        (BITE + 23, (-0.58, -8.9, 2.2), (-0.51, 0, 1.88)),
        (DOWN + 2, (-1.06, -9.5, 2.4), (-1.02, 0, 1.36)),
        (LINE + 4, (s_ - 0.10, -9.1, 2.65), (s_ - 0.08, 0, 0.86)),
        (WINK - 16, (s_ - 0.12, -8.7, 2.65), (s_ - 0.10, 0, 0.85)),
        (WINK + 4, (s_ - 0.72, -5.7, 1.72), (s_ - 0.62, 0, 1.12)),
        (WINK + 26, (s_ - 0.70, -5.6, 1.72), (s_ - 0.60, 0, 1.12)),
        (WINK + 74, (s_ - 0.18, -8.7, 2.55), (s_ - 0.13, 0, 0.98)),
        (474, (s_ - 0.14, -9.1, 2.65), (s_ - 0.10, 0, 0.98)),
        lens=50,
    )


SHOTS = [S1_take]
if __name__ == "__main__":
    for shot_ in SHOTS:
        if len(sys.argv) < 2 or shot_.__name__.split("_")[0] in sys.argv[1:]:
            shot_()
            save(HERE, shot_.__name__)

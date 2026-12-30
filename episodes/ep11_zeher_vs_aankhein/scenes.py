"""Shots for "Zeher vs Aankhein". Built from script.md and build_sheet.md.

Frame numbers are SOURCE frames (30 per second), the same ones episode.json uses.
Shots with a voice line are built a little longer than their timing, so they can be stretched without rebuilding.
The nagin never blinks: snakes have no eyelids.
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
    """Terrace, with a chest-high wall across the back and a pillar on the left to lean on."""
    add("terrace")
    wall, cap = mat("Lean wall", (0.98, 0.70, 0.42), 0.85), mat("Lean cap", (0.95, 0.93, 0.88), 0.8)
    box("Lean wall", (0, 0.98, 0.62), (9, 0.26, 1.24), wall)
    box("Lean cap", (0, 0.98, 1.28), (9, 0.4, 0.11), cap)
    box("Lean pillar", (-2.35, 0.35, 0.62), (1.35, 1.15, 1.24), wall)
    box("Lean pillar cap", (-2.35, 0.35, 1.29), (1.5, 1.3, 0.13), cap)


def bird():
    """Guttu leaning on the pillar, one wing resting on it. Specs down."""
    rig, g = make_guttu((GX, -0.05, 0), GS, mood="smug", tiffin=False)
    rig.rotation_euler.y = R(-7)
    g["Wing_R_pivot"].rotation_euler = (R(6), R(-101), 0)
    g["Wing_L_pivot"].rotation_euler = (R(14), R(150), 0)
    bpy.context.view_layer.update()
    return rig, g


ON = ((0, 0.05, 0.18), (R(28), 0, 0))  # specs over his eyes
LOW = ((0, -0.17, -0.19), (R(20), 0, 0))  # pulled down his beak, so he looks over them
EXPRESSIONS["love"] = dict(lid=(-0.85, -0.85), tilt=-0.1, brow=(0.045, 0.045), pup=0.12, open=0.05, look=(0.03, 0.03))


def specs(g, f, place):
    key(g["Goggles_pivot"], f, loc=place[0], rot=place[1], sc=1.36)
    d = place is LOW
    key(g["Goggle_strap_down"], f, loc=(0, -0.02 if d else 0, -0.06 if d else 0.12))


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
    """Under the specs: wide eyes with hearts for pupils."""
    expression(g, "love")
    goggles_on(g)
    red = mat("Heart eye", (0.95, 0.02, 0.10), 0.3, coat=0.6, emit=0.15)
    for k in (0, 1):
        q = g[f"Pupil{k}"]
        c = Vector(((-1, 1)[k] * 0.225, -0.37, 0.12))
        d = (q.location - c).normalized()
        o = heart_shape(f"Heart eye{k}", red, g["Head_pivot"], c + d * 0.232, 0.30, 0.12)
        o.rotation_euler = (-d).to_track_quat("Y", "Z").to_euler()
        q.scale = g[f"Iris{k}"].scale = (0.001,) * 3
        g[f"Glint{k}"].location = c + d * 0.262 + Vector((-0.06, 0, 0.055))


def hearts(first, last, spots, life=44):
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
        f0 += 9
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
def S1_boond():
    """A drop on a fang. It falls. Pull back: she is right behind Guttu."""
    begin(90)
    roof()
    rig, g = bird()
    c = nagin((0.45, 1.75, -0.95), hood=SHUT, bend=(8, 6, 10, -14), jaw=0.62)
    pose(c, (8, 6, 10, -14), 1)
    pose(c, (8, 6, 10, -14), 48)
    pose(c, (4, 4, 12, -10), 80)
    m = c["COBRA_mouth_pivot"]
    rx(m, 1, 35.5), rx(m, 50, 35.5), rx(m, 62, 2)
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    tip = c["COBRA_head_pivot"].matrix_world @ Vector((0.148, -0.583, -0.165))
    d = empty("DROP", tip)
    venom, shine = mat("Venom", (0.80, 0.92, 0.05), 0.06, coat=1, emit=0.25), mat("Venom shine", (1, 1, 1), 0.2, emit=1)
    o = turned("Venom drop", [(0.02, 0.004, 0.004), (-0.02, 0.014, 0.014), (-0.05, 0.032, 0.032), (-0.085, 0.05, 0.05), (-0.115, 0.054, 0.054), (-0.145, 0.043, 0.043), (-0.165, 0.02, 0.02)], venom, d)
    ball("Venom glint", (-0.02, -0.046, -0.095), (0.011, 0.006, 0.018), shine, d, seg=16)
    key(d, 1, loc=tip, sc=0.6)
    key(d, 26, loc=tip, sc=1.25)
    key(d, 33, loc=tip, sc=(1.08, 1.08, 1.6))
    key(d, 36, loc=tip - Vector((0, 0, 0.12)), sc=(1.2, 1.2, 1.35))
    key(d, 48, loc=tip - Vector((0, 0, 2.4)), sc=(1.1, 1.1, 1.5))
    hide(d, 1, False)
    for q in d.children:
        hide(q, 48, False), hide(q, 49, True)
    a = tip + Vector((-0.10, 0, -0.20))
    view((1, a + Vector((-0.25, -2.0, 0.05)), a), (40, a + Vector((-0.12, -1.85, -0.02)), a + Vector((0, 0, -0.04))), (66, (-0.2, -8.6, 2.2), (-0.05, 0, 1.95)), (90, (-0.18, -8.4, 2.2), (-0.05, 0, 1.97)), lens=50)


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


def S2_rise():
    """She rises over him. He has no idea."""
    begin(100)
    roof()
    rig, g = bird()
    c = nagin((CX, CY, 0), hood=SHUT)
    r = c.root
    key(r, 1, loc=(0.45, 1.75, -0.95))
    key(r, 40, loc=(CX, CY, 0.1))
    key(r, 50, loc=(CX, CY, 0))
    pose(c, (4, 4, 12, -10), 1)
    pose(c, (-6, -4, 14, 4), 24, side=(-5, -4, -3, 4))
    pose(c, (0, 4, 16, 14), 46, side=(4, 3, 2, -4))
    pose(c, (0, 5, 18, 16), 66, side=(-2, -2, -1, 3))
    pose(c, (0, 5, 18, 16), 100, side=(2, 2, 1, -3))
    tongue(c, 54, 2)
    h = g["Head_pivot"]
    rx(h, 1, 0, 0, -8), rx(h, 50, 0, 0, -8), rx(h, 70, 0, 4, 6), rx(h, 100, 0, 4, 6)
    view((1, (-0.18, -8.4, 2.2), (-0.05, 0, 1.97)), (100, (-0.1, -7.9, 2.3), (-0.02, 0, 2.08)), lens=50)


def S3_line():
    """He turns to her, pulls his specs down his beak and looks. Heart eyes. She leans down to look back."""
    begin(130)
    roof()
    rig, g = bird()
    love_eyes(g)
    g["Wing_R_pivot"].rotation_euler = (R(6), R(-101), 0)
    w = g["Wing_L_pivot"]
    rx(w, 1, 14, 150), rx(w, 22, 14, 150), rx(w, 29, 34, 30), rx(w, 34, 40, -14), rx(w, 41, 54, -12), rx(w, 47, 54, -10), rx(w, 58, 14, 150), rx(w, 130, 14, 150)
    specs(g, 1, ON), specs(g, 34, ON), specs(g, 41, LOW), specs(g, 130, LOW)
    hearts(43, 125, SPOTS)
    c = nagin(hood=SHUT)
    pose(c, (0, 5, 18, 16), 1)
    pose(c, (0, 5, 18, 16), 18)
    pose(c, (2, 12, 30, -20), 44, yaw=-8, side=(7, 4, 0, -10), turn=-26)
    pose(c, (2, 13, 31, -20), 130, yaw=-10, side=(7, 4, 0, -12), turn=-28)
    h = g["Head_pivot"]
    rx(h, 1, 0, 4, 6), rx(h, 6, 0, 4, 6), rx(h, 20, -12, 0, 34), rx(h, 32, -12, 0, 34), rx(h, 42, 4, 0, 24), rx(h, 58, 4, 0, 24), rx(h, 74, 2, 7, 28), rx(h, 130, 2, 7, 28)
    b = g.root
    rx(b, 1), rx(b, 10), rx(b, 26, 0, 0, 14), rx(b, 130, 0, 0, 16)
    key(rig, 1, rot=(0, R(-7), 0)), key(rig, 54, rot=(0, R(-7), 0)), key(rig, 74, rot=(0, R(2), 0)), key(rig, 130, rot=(0, R(2), 0))
    view((1, (-0.1, -7.9, 2.3), (-0.02, 0, 2.08)), (130, (-0.05, -7.1, 2.3), (0.02, 0, 2.02)), lens=50)


def S4_stare():
    """Nothing moves. One flick of the tongue. Her eyes never close."""
    begin(60)
    roof()
    c = nagin((0.1, 1.75, 0), hood=SHUT, bend=(4, 6, 6, -14))
    tongue(c, 26, 1)
    bpy.context.view_layer.update()
    e = c["COBRA_head_pivot"].matrix_world @ Vector((0, -0.3, 0.22))
    view((1, e + Vector((-0.15, -4.3, 0.0)), e + Vector((0, 0, -0.1))), (60, e + Vector((0.05, -3.7, 0.0)), e + Vector((0, 0, -0.08))), lens=52)


def S5_pyaar():
    """Guttu to us, one wing pointing back at her with pride."""
    begin(160)
    roof()
    rig, g = bird()
    love_eyes(g)
    g["Wing_R_pivot"].rotation_euler = (R(6), R(-101), 0)
    specs(g, 1, LOW), specs(g, 160, LOW)
    hearts(1, 155, SPOTS)
    c = nagin(hood=SHUT)
    pose(c, (2, 6, 18, 10), 1, side=(1, 1, 0, 0))
    pose(c, (2, 6, 18, 10), 160, side=(-1, -1, 0, 0))
    h = g["Head_pivot"]
    rx(h, 1, 2, 7, 30), rx(h, 5, 2, 7, 30), rx(h, 16, 0, 0, 0), rx(h, 92, 0, 0, 0), rx(h, 104, 4, 10, 4), rx(h, 160, 4, 10, 4)
    w = g["Wing_L_pivot"]
    rx(w, 1, 14, 150), rx(w, 14, 14, 150), rx(w, 24, 8, 34), rx(w, 28, 10, 44), rx(w, 160, 10, 41)
    view((1, (-0.08, -8.0, 2.3), (-0.02, 0, 2.08)), (90, (-0.08, -7.7, 2.3), (-0.02, 0, 2.08)), (112, (-0.2, -6.8, 2.3), (-0.1, 0, 2.06)), (160, (-0.2, -6.6, 2.3), (-0.1, 0, 2.06)), lens=50)


def S6_palkein():
    """The fact. Into her eye: a clear scale lifts off and clicks back on."""
    begin(140, studio=True)
    studio_colour(add("studio"), (0.05, 0.30, 0.32), (0.45, 0.95, 0.8))
    c = nagin((0, 0, -1.5), s=1.25, yaw=22)
    pose(c, (0, 3, 6, -8), 1, yaw=22)
    pose(c, (0, 3, 6, -8), 140, yaw=22)
    bpy.context.view_layer.update()
    H = c["COBRA_head_pivot"]
    k = empty("SCALE_pivot", (-0.235, -0.24, 0.40), H)
    glass = mat("Clear scale", (0.80, 0.97, 1.0), 0.05, coat=1)
    b = glass.node_tree.nodes["Principled BSDF"]
    b.inputs["Alpha"].default_value = 0.13
    glass.surface_render_method = "BLENDED"
    rim = mat("Scale rim", (0.75, 1.0, 1.0), 0.15, coat=1, emit=0.35)
    hemi("Clear scale", (0, 0, 0), 0.236, glass, k, (R(90), 0, 0), 0)
    tor("Scale rim", (0, 0, 0), 0.236, 0.011, rim, k, (R(90), 0, 0))
    q = Vector((-0.235, -0.24, 0.40))
    out = q + Vector((-0.12, -0.34, 0.02))
    key(k, 1, loc=q, sc=1.0), key(k, 66, loc=q, sc=1.0), key(k, 78, loc=out, sc=1.06), key(k, 102, loc=out + Vector((-0.01, -0.03, 0.01)), sc=1.06), key(k, 109, loc=q, sc=1.0), key(k, 140, loc=q, sc=1.0)
    e = H.matrix_world @ Vector((0, -0.3, 0.25))
    p = H.matrix_world @ Vector((-0.235, -0.36, 0.38))
    view((1, e + Vector((0.2, -6.0, 0.1)), e + Vector((0, 0, -0.25))), (40, e + Vector((0.2, -5.6, 0.1)), e + Vector((0, 0, -0.25))), (62, p + Vector((-0.7, -3.0, 0.1)), p + Vector((0, 0, -0.16))), (140, p + Vector((-0.75, -2.75, 0.1)), p + Vector((0, 0, -0.16))), lens=52)


def S7_snap():
    """Expert line. Behind him she turns her back, the hood opens: her specs match his. Then she whips round. SNAP."""
    begin(130)
    roof()
    rig, g = bird()
    love_eyes(g)
    g["Wing_R_pivot"].rotation_euler = (R(6), R(-101), 0)
    specs(g, 1, LOW), specs(g, 7, LOW), specs(g, 12, ON), specs(g, 130, ON)
    hearts(1, 120, SPOTS)
    c = nagin((0.5, 1.95, 0), hood=SHUT)
    B = (2, 6, 14, 8)
    pose(c, B, 1), pose(c, B, 48)
    pose(c, (0, 0, 0, 0), 62, yaw=180)
    pose(c, (0, 0, -2, 0), 100, yaw=180)
    pose(c, (-14, -8, 0, 10), 107, yaw=300)
    pose(c, (-16, -10, 4, 14), 111, yaw=346)
    pose(c, (24, 15, 10, -20), 117, yaw=332)
    pose(c, (24, 15, 10, -20), 130, yaw=332)
    hd = c["COBRA_hood_pivot"]
    key(hd, 1, sc=SHUT), key(hd, 60, sc=SHUT), key(hd, 66, sc=(1.14, 1, 1)), key(hd, 70, sc=OPEN), key(hd, 130, sc=OPEN)
    m = c["COBRA_mouth_pivot"]
    rx(m, 1), rx(m, 107), rx(m, 113, 58), rx(m, 130, 58)
    h = g["Head_pivot"]
    rx(h, 1, 4, 10, 4), rx(h, 12, 0, 0, 0), rx(h, 130, 0, 0, 0)
    w = g["Wing_L_pivot"]
    rx(w, 1, 50, -8), rx(w, 5, 54, -10), rx(w, 12, 40, -14), rx(w, 24, 14, 150), rx(w, 130, 14, 150)
    view((1, (-0.2, -6.6, 2.3), (-0.1, 0, 2.06)), (9, (-0.2, -6.1, 2.25), (-0.12, 0, 2.0)), (46, (-0.18, -6.0, 2.25), (-0.1, 0, 2.0)), (60, (-0.12, -7.7, 2.3), (-0.05, 0, 2.08)), (130, (-0.1, -7.4, 2.3), (-0.05, 0, 2.08)), lens=50)


def S8_feather():
    """Black. One feather rocks down."""
    begin(110)
    p = empty("FEATHER", (0, 0, 5))
    q = empty("FEATHER_swing", (0, 0, 0), p)
    vane, tipm, shaft = mat("Feather vane", (0.42, 0.52, 0.72), 0.7, sheen=0.3), mat("Feather tip", (0.20, 0.26, 0.45), 0.7), mat("Feather shaft", (0.95, 0.92, 0.85), 0.5)
    n = 26
    W = lambda t: 0.27 * math.sin(math.pi * min(1, 0.04 + t * 0.96)) ** 0.6 * (1.05 - 0.35 * t)
    v, f, mi = [], [], []
    for i in range(n + 1):
        t = i / n
        x = -0.85 + 1.7 * t
        for s in (-1, -0.5, 0, 0.5, 1):
            notch = 0.82 if i in (9, 17) and s == 1 else 0.86 if i == 13 and s == -1 else 1
            v.append((x - 0.10 * abs(s), 0.05 * abs(s) ** 2 - 0.05, 0.16 * math.sin(math.pi * t) + W(t) * s * notch))
    for i in range(n):
        for a in range(4):
            f.append((i * 5 + a, (i + 1) * 5 + a, (i + 1) * 5 + a + 1, i * 5 + a + 1))
            mi.append(1 if i > n * 0.72 else 0)
    me = bpy.data.meshes.new("Feather")
    me.from_pydata(v, [], f)
    me.materials.append(vane), me.materials.append(tipm)
    me.polygons.foreach_set("material_index", mi)
    o = bpy.data.objects.new("Feather", me)
    bpy.context.collection.objects.link(o)
    fin(o, "Feather", None, q)
    k = o.modifiers.new("s", "SOLIDIFY")
    k.thickness = 0.02
    tube("Feather shaft", [(-1.2, -0.07, -0.06), (-0.8, -0.08, 0.03), (0, -0.08, 0.17), (0.8, -0.07, 0.02)], 0.02, shaft, q)
    for i, (fr, x, z, a) in enumerate(((1, 0.7, 6.4, 24), (18, -0.75, 4.9, -26), (36, 0.65, 3.7, 24), (54, -0.5, 2.6, -20), (70, 0.35, 1.75, 14), (84, 0, 1.25, 0), (110, 0, 1.2, 0))):
        key(p, fr, loc=(x, 0, z))
        key(q, fr, rot=(R(14), R(-a), R(a * 0.8)))
    view((1, (0, -9, 2.6), (0, 0, 2.6)), (110, (0, -8.7, 2.6), (0, 0, 2.6)), lens=48)


SHOTS = [S1_boond, S2_rise, S3_line, S4_stare, S5_pyaar, S6_palkein, S7_snap, S8_feather]
if __name__ == "__main__":
    for shot_ in SHOTS:
        if len(sys.argv) < 2 or shot_.__name__.split("_")[0] in sys.argv[1:]:
            shot_()
            save(HERE, shot_.__name__)

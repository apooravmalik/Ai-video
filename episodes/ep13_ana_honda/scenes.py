"""Shots for Episode 13: Ana-Honda. Built from script.md and build_sheet.md.

Frame numbers here are SOURCE frames (30 per second).
Run all:  python make.py ep13_ana_honda scenes        One:  python make.py ep13_ana_honda scenes S3
"""
import random, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "studio"))
from lib import *
from lib import _path
from models import ANA_BIKE_CURVE, taper

JAW, TONGUE, AHEAD = "ANACONDA_mouth_pivot", "ANACONDA_tongue_pivot", "ANACONDA_head_pivot"


# ---------- helpers ----------
def move(c, t, f, pos, look):
    key(c, f, pos)
    key(t, f, look)


def shown(objs, f0, f1=None):
    """Visible only from frame f0 (up to f1)."""
    for o in objs:
        hide(o, 1, f0 > 1)
        if f0 > 1:
            hide(o, f0, False)
        if f1:
            hide(o, f1, True)


def turn(m, part, *keys):
    """Key the x, y, z angles of a part, in degrees, added to its rest pose: (frame, (x, y, z))."""
    o = m[part]
    r = tuple(o.rotation_euler)
    for f, v in keys:
        key(o, f, rot=tuple(r[i] + R(v[i]) for i in range(3)))


def one_mesh(model):
    """Join a loaded prop into a single mesh, so it can be copied cheaply."""
    bpy.ops.object.select_all(action="DESELECT")
    ms = [o for o in model.parts if o.type in ("MESH", "CURVE")]
    for o in ms:
        o.select_set(True)
    bpy.context.view_layer.objects.active = next(o for o in ms if o.type == "MESH")
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    o = bpy.context.object
    w = o.matrix_world.copy()
    o.parent = None
    o.data.transform(w)
    o.matrix_world = Matrix()
    bpy.data.objects.remove(model.root)
    return o


def copy(o, name, loc, rot=(0, 0, 0), sc=1.0, parent=None):
    c = bpy.data.objects.new(name, o.data)
    bpy.context.collection.objects.link(c)
    c.location, c.rotation_euler, c.scale = loc, rot, (sc,) * 3
    c.parent = parent
    return c


def host(loc, turned_by, size=0.55, parent=None, tiffin=True):
    g = add("guttu", loc=loc, rot=(0, 0, turned_by), scale=size, parent=parent)
    expression(g, "smug")
    goggles_on(g)
    for o in [o for o in g.parts if o.name.startswith("Label text")]:  # placeholder lettering on the tiffin
        g.parts.remove(o)
        bpy.data.objects.remove(o)
    return g


def puff(at, f, size=0.4, go=(0, 0, 0.5), life=20, m=None):
    m = m or bpy.data.materials.get("Smoke") or mat("Smoke", (0.95, 0.95, 0.96), 1, emit=0.12)
    o = ball("Puff", at, 0.001, m, seg=16)
    a, g = Vector(at), Vector(go)
    shown([o], f, f + life + 1)
    key(o, f, tuple(a), sc=0.05)
    key(o, f + life // 3, tuple(a + g * 0.6), sc=size)
    key(o, f + life, tuple(a + g), sc=0.001)


def sparkle(at, f, size=0.5, parent=None):
    """A four-pointed glint that flashes and turns."""
    m = bpy.data.materials.get("Glint") or mat("Glint", (1, 0.98, 0.85), 0.5, emit=2.5)
    e = empty("GLINT", at, parent)
    for q in (0, 90):
        for s in (1, -1):
            cyl("Glint ray", (0, 0, s * 0.5), 0.09, 1, m, e, (0, 0, 0) if s > 0 else (R(180), 0, 0), 0, 0.0) if q == 0 else cyl("Glint ray", (s * 0.5, 0, 0), 0.09, 1, m, e, (0, R(s * 90), 0), 0, 0.0)
    for fr, k, a in ((1, 0.001, 0), (f, 0.001, 0), (f + 4, size, 30), (f + 11, 0.001, 75)):
        key(e, fr, rot=(0, R(a), 0), sc=k)


def stripped_auto(loc, turned_by, size):
    """The driver's auto on bricks: its three wheels and the stepney are Guttu's tyres now."""
    a = add("auto", loc=loc, rot=(0, 0, turned_by), scale=size)
    for o in [o for o in a.parts if o.name.startswith(("WHEEL", "DRIVER_root"))]:
        for q in [*o.children_recursive, o]:
            if q in a.parts:
                a.parts.remove(q)
            bpy.data.objects.remove(q)
    brick = mat("Brick", (0.6, 0.16, 0.08), 0.85)
    for x, y in ((-0.5, 0.75), (0.5, 0.75), (0, -0.95)):
        for k in range(2):
            box("Brick", (x, y, 0.075 + k * 0.15), (0.34, 0.2, 0.135), brick, a.root, (0, 0, R(8 - 16 * k)), 0.015)
    return a


def street(shift=0):
    """The Delhi road, moved so that the middle of the road is y = 0. The house is at x = shift."""
    return add("delhi_street", loc=(shift, 10.4, 0))


def same_count(pts, n):
    S, _ = _path(pts)
    return [tuple(S[round(400 * i / (n - 1))]) for i in range(n)]


def jaw(a, *keys):
    turn(a, JAW, *[(f, (v, 0, 0)) for f, v in keys])


def tongue(a, *keys):
    for f, v in keys:
        key(a[TONGUE], f, sc=(1, max(0.01, v), 1))


def travel(f0, f1, s0, s1, size, width):
    """A lump that moves down her body between two frames."""
    def at(f):
        if f < f0:
            return ()
        t = min(1, (f - f0) / (f1 - f0))
        t = 1 - (1 - t) ** 1.6
        return ((s0 + (s1 - s0) * t, size, width),)
    return at


COIL = [(-0.1, 0.25, 0.45), (-0.95, 0.0, 0.34), (-1.65, 0.8, 0.34), (-0.5, 1.7, 0.34), (1.1, 1.55, 0.34), (1.75, 0.6, 0.3), (1.35, -0.2, 0.2), (0.8, -0.55, 0.1)]


def rear_up(*neck):
    """Ana on the road: her coil stays put, the neck points (head first) are given."""
    return [*neck, *COIL]


CALM = rear_up((-0.1, -0.75, 2.55), (-0.05, -0.05, 2.2), (0.0, 0.35, 1.25))


class Bike:
    """Ana as a motorbike. Nose to +x before turning. rig moves it, lift does wheelies (y negative lifts the front)."""

    def __init__(self, loc, turned_by, rider=True):
        self.rig = empty("AHONDA_rig", loc, None, (0, 0, R(turned_by)))
        self.lift = empty("AHONDA_lift", (-1.72, 0, 0), self.rig)
        off = (1.72, 0, 0)
        self.a = add("anaconda", loc=off, parent=self.lift)
        self.k = add("ana_bike", loc=off, parent=self.lift)
        self.g = host((off[0] - 0.78, 0, 2.26), 62, 0.6, self.lift) if rider else None

    def wheels(self, *keys):
        for n in ("front", "rear"):
            for f, d in keys:
                key(self.k[f"ABIKE_wheel_{n}_pivot"], f, rot=(0, R(d), 0))

    def tremble(self, f0, f1, size=0.02, every=3):
        x, y, _ = self.lift.location
        for i, f in enumerate(range(f0, f1 + 1, every)):
            key(self.lift, f, (x, y, size if i % 2 else 0))


# ---------- S1: dinner ----------
def S1_dinner():
    begin(94)
    street(-1.2)
    a = add("anaconda")
    plate = mat("Plate steel", (0.85, 0.87, 0.9), 0.15, 1)
    spot = Vector((0.62, -1.75, 0))
    cyl("Thali", (spot.x, spot.y, 0.05), 1.0, 0.1, plate, bev=0.04, r2=1.12)
    tor("Thali rim", (spot.x, spot.y, 0.11), 1.08, 0.05, plate)
    s = add("samosa", loc=(spot.x, spot.y, 0.1), rot=(0, 0, -12), scale=2.3)
    up = rear_up((0.25, -1.45, 2.95), (0.0, -0.45, 2.75), (0.0, 0.3, 1.5))
    down = rear_up((0.6, -1.5, 1.35), (0.4, -0.75, 1.75), (0.0, 0.2, 1.3))
    sky = rear_up((0.05, -0.85, 2.75), (-0.02, -0.15, 2.3), (0.0, 0.35, 1.3))
    lump = travel(20, 60, 0.03, 0.42, 0.95, 0.075)
    slide(a, [(1, up), (4, up), (10, down), (14, down), (24, sky), (62, CALM), (94, CALM)], [(1, (0.25, -1, -0.5)), (5, (0.25, -1, -0.5)), (10, (0.1, -0.5, -1)), (14, (0.1, -0.5, -1)), (24, (0.1, -0.7, 0.75)), (34, (0.1, -0.8, 0.5)), (46, (0.1, -1, -0.02)), (94, (0.12, -1, -0.05))], lump, wave=0.015)
    jaw(a, (1, 66), (6, 74), (11, 70), (13, 4), (17, 0), (22, 26), (26, 0), (62, 0), (66, 30), (74, 24), (80, 0), (94, 0))
    for f, k, dz in ((1, 2.3, 0.1), (10, 2.3, 0.1), (12, 1.2, 0.9), (14, 0.5, 1.2)):
        key(s.root, f, (spot.x - (0.05 if dz > 0.5 else 0), spot.y + (0.15 if dz > 0.5 else 0), dz), sc=k)
    shown([s.root, *[o for o in s.parts if o is not s.root and not o.name.startswith("SAMOSA_bite")]], 1, 14)
    rng, crumb = random.Random(4), mat("Crumb", (0.75, 0.36, 0.08), 0.7)
    for i in range(14):
        o = ball("Crumb", tuple(spot), 0.05, crumb, seg=10)
        shown([o], 12)
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 0.3), 0))
        for f, t, z in ((12, 0.1, 0.9), (18, 0.6, 1.5 + rng.random() * 0.6), (26, 1.2, 0.1), (94, 1.2, 0.1)):
            key(o, f, tuple(spot + d * t + Vector((0, 0, z))))
    ana_face(a, (1, "angry"), (20, "angry"), (26, "calm"), (58, "calm"), (64, "shock"), (78, "shock"), (84, "bored"))
    ana_eyes(a, (1, 0, -0.3), (16, 0, 0), (94, 0, 0))
    tongue(a, (1, 1), (12, 1), (14, 0.01), (84, 0.01), (86, 1), (88, 0.4), (90, 1), (94, 0.01))
    for i in range(3):
        puff((0.55 + 0.12 * i, -2.1, 2.3), 66 + 2 * i, 0.2 + 0.04 * i, (0.9, -0.3, -0.1), 16)
    ct = tcam((0.3, -8.5, 2.0), (0.3, 0, 1.5), 50)
    move(*ct, 1, (0.55, -7.6, 1.7), (0.42, -0.9, 1.55))
    move(*ct, 8, (0.5, -8.0, 1.75), (0.38, -0.9, 1.45))
    move(*ct, 22, (0.1, -10.6, 2.5), (0.05, -0.4, 1.15))
    move(*ct, 94, (0.0, -9.9, 2.4), (0.02, -0.4, 1.25))


# ---------- S2: the expert ----------
def S2_expert():
    begin(150)
    street(-1.2)
    a = add("anaconda", loc=(0.75, 0.9, 0))
    lump = lambda f: ((0.43, 0.95, 0.075),)
    left, right = rear_up((-0.3, -0.75, 2.5), (-0.1, -0.05, 2.15), (0, 0.35, 1.2)), rear_up((-0.05, -0.75, 2.35), (0.0, -0.05, 2.05), (0, 0.35, 1.15))
    slide(a, [(1, left), (60, left), (76, right), (150, right)], [(1, (-0.75, -1, -0.45)), (56, (-0.75, -1, -0.45)), (72, (0.02, -1, -0.02)), (150, (0.0, -1, 0))], lump, wave=0.02)
    jaw(a, (1, 0), (62, 0), (70, 12), (92, 12), (98, 0), (150, 0))
    ana_face(a, (1, "calm"), (58, "calm"), (64, "shock"), (90, "shock"), (100, "bored"), (150, "bored"))
    ana_eyes(a, (1, -0.3, -0.25), (56, -0.3, -0.25), (72, 0, 0), (100, 0, 0), (112, -0.55, -0.1), (136, -0.55, -0.1), (144, 0, 0))
    tongue(a, (1, 0.01), (20, 0.01), (23, 1), (26, 0.5), (29, 1), (33, 0.01), (150, 0.01))
    g = host((-0.72, -1.75, 0), 14, 0.8)
    turn(g, "Head_pivot", (1, (6, 0, 22)), (8, (6, 0, 22)), (14, (0, 0, 0)), (70, (0, 0, -3)), (80, (-9, 0, 0)), (150, (-7, 0, 2)))
    ct = tcam((0, -9, 2.2), (0, -1.5, 1.4), 50)
    move(*ct, 1, (0.1, -9.6, 2.3), (0.05, -1.2, 1.05))
    move(*ct, 70, (0.0, -9.0, 2.2), (0.0, -1.3, 1.08))
    move(*ct, 78, (-0.05, -7.9, 2.05), (-0.12, -1.4, 1.2))
    move(*ct, 150, (-0.05, -7.5, 2.05), (-0.1, -1.4, 1.22))


# ---------- S3: the store ----------
def S3_store():
    begin(104, studio=True)
    studio_colour(add("studio"), (0.3, 0.05, 0.16), (1, 0.45, 0.62))
    rows = [(0.25, -0.35, 3.45), (-0.5, -0.1, 3.4), (-1.15, 0, 3.05), (-1.2, 0, 2.45), (-0.5, 0, 2.2), (0.5, 0, 2.2), (1.2, 0, 2.0), (1.2, 0, 1.35), (0.5, 0, 1.1), (-0.5, 0, 1.1), (-1.25, 0, 0.9), (-1.2, 0, 0.3), (-0.4, 0.05, 0.05), (0.5, 0.05, 0.05), (1.3, 0.05, 0.25), (1.55, 0.05, 0.75)]
    S, L = _path(rows)
    a = add("anaconda", scale=1.0)
    slither(a, None, rows, look=(0.5, -1, 0.05))
    for o in [o for o in a.parts if "link" in o.name or o.name.startswith(("Ana spot", "Ana side"))]:
        a.parts.remove(o)
        bpy.data.objects.remove(o)
    glass = mat("Ana glass", (0.05, 0.55, 0.06), 0.08, coat=1)
    glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.22
    n = 60
    seg, v, f_ = 28, [], []
    u = Vector((0, -1, 0))
    for i in range(n + 1):
        k = round(400 * i / n)
        t = (S[min(400, k + 4)] - S[max(0, k - 4)]).normalized()
        e = (u - t * u.dot(t)).normalized()
        w_ = t.cross(e)
        s_ = i / n
        r = 0.41 if s_ < 0.8 else 0.41 * max(0.07, 1 - ((s_ - 0.8) / 0.2) ** 1.6)
        r *= 0.8 + 0.2 * min(1, s_ * 14)
        v += [tuple(S[k] + e * r * math.cos(q * math.tau / seg) + w_ * r * math.sin(q * math.tau / seg)) for q in range(seg)]
    f_ = [(i * seg + q, i * seg + (q + 1) % seg, (i + 1) * seg + (q + 1) % seg, (i + 1) * seg + q) for i in range(n) for q in range(seg)]
    me = bpy.data.meshes.new("Ana glass body")
    me.from_pydata(v, [], f_)
    o = bpy.data.objects.new("Ana glass body", me)
    bpy.context.collection.objects.link(o)
    fin(o, "Ana glass body", glass)
    # the stock: each thing flies into her mouth and slides to its shelf
    sam, gaj = one_mesh(add("samosa")), one_mesh(add("gajar"))
    lad = mat("Ladoo", (1, 0.42, 0.01), 0.7, emit=0.15)
    ras = mat("Ras", (0.98, 0.96, 0.92), 0.3, coat=0.6)
    shelf = [0.775, 0.7, 0.625, 0.55, 0.475, 0.4, 0.325, 0.25, 0.175, 0.1]
    for i, s1 in enumerate(shelf):
        f0, kind = 12 + i * 5, i % 4
        if kind == 0:
            o, sc, drop_ = copy(sam, f"Stock{i}", (0, 0, 0)), 0.78, -0.3
        elif kind == 1:
            o, sc, drop_ = ball(f"Stock{i}", (0, 0, 0), 1, lad, seg=24), 0.3, 0
        elif kind == 2:
            o, sc, drop_ = copy(gaj, f"Stock{i}", (0, 0, 0)), 0.5, -0.36
        else:
            o, sc, drop_ = ball(f"Stock{i}", (0, 0, 0), 1, ras, seg=24), 0.31, 0
        shown([o], max(1, f0 - 9))
        mouth = S[0] + Vector((0.42, -0.95, 0.0))
        for fr, p in ((f0 - 9, mouth + Vector((1.5, -1.4, 0.9))), (f0 - 3, mouth + Vector((0.15, -0.15, 0.05)))):
            key(o, max(1, fr), tuple(p + Vector((0, 0, drop_))), (0, R(fr * 9), 0), sc)
        key(o, f0, tuple(S[6] + Vector((0, 0, drop_ * 0.5))), (0, 0, 0), sc * 0.5)
        steps = 12
        for q in range(1, steps + 1):
            t = 1 - (1 - q / steps) ** 1.7
            key(o, f0 + 2 + round(q * 30 * s1 / steps), tuple(S[round(400 * s1 * t)] + Vector((0, 0, drop_))), (0, 0, 0), sc)
    for q in (sam, gaj):
        bpy.data.objects.remove(q)
    jaw(a, (1, 0), *[(f, 52 if i % 2 else 22) for i, f in enumerate(range(4, 60, 3))], (62, 0), (78, 0), (84, 20), (96, 8), (104, 0))
    ana_face(a, (1, "calm"), (3, "shock"), (60, "shock"), (70, "bored"), (104, "bored"))
    tongue(a, (1, 0.01), (70, 0.01), (74, 1), (78, 0.01), (104, 0.01))
    h = a[AHEAD]
    l, q = tuple(h.location), tuple(h.rotation_euler)
    for f, d in ((1, 0), (60, 0), (72, 1), (104, 1)):
        key(h, f, l, (q[0], q[1], q[2] - R(24 * d)))
    pop_in(label("ANA STORE", (0, -0.2, 4.6), 0.74, (1, 0.75, 0.05)), 70)
    ct = tcam((0, -12, 2.4), (0, 0, 1.4), 50)
    move(*ct, 1, (0.35, -11.2, 2.6), (0.15, 0, 1.75))
    move(*ct, 20, (0.2, -12.9, 2.4), (0.05, 0, 1.35))
    move(*ct, 104, (-0.15, -12.3, 2.3), (0.0, 0, 1.38))


# ---------- S4: super slow ----------
def S4_slow():
    begin(116, studio=True)
    studio_colour(add("studio"), (0.03, 0.2, 0.34), (0.3, 0.75, 1))
    a = add("anaconda", loc=(0.1, 0, 0))
    lying = [(-0.3, -1.5, 0.36), (-0.2, -0.95, 0.42), (0.1, -0.35, 0.4), (0.9, 0.0, 0.34), (1.6, 0.6, 0.34), (0.9, 1.5, 0.34), (-0.6, 1.5, 0.34), (-1.7, 0.9, 0.34), (-1.6, -0.1, 0.32), (-1.35, -0.7, 0.2), (-1.2, -1.2, 0.1)]
    full = lambda f: ((0.3, 0.85, 0.07), (0.5, 0.7, 0.06), (0.66, 0.5, 0.05))
    slide(a, [(1, lying), (116, lying)], [(1, (0.1, -1, 0.0)), (116, (0.1, -1, 0.0))], full, fat=lambda f: 1 + 0.035 * math.sin(f * 0.11))
    ana_face(a, (1, "bored"), (116, "bored"))
    for k, s_ in enumerate((-1, 1)):  # brows right down: half asleep
        b = a[f"ANACONDA_brow{k}_pivot"]
        x, y, _ = b.location
        for f, z in ((1, 0.33), (50, 0.28), (56, 0.28), (62, 0.40), (80, 0.38), (116, 0.28)):
            key(b, f, (x, y, z), (0, 0, 0))
    jaw(a, *[(f, 10 if i % 2 else 1) for i, f in enumerate(range(1, 117, 23))])
    tongue(a, (1, 0.01), (30, 0.01), (44, 1), (60, 1), (70, 0.01), (116, 0.01))
    # fuel gauge: full, and it hardly moves
    sp = add("speedometer", loc=(0.0, 1.2, 3.0), scale=0.62)
    set_text(sp, "SPEEDO_text", "TANKI FULL")
    nd = sp["SPEEDO_needle_pivot"]
    r = tuple(nd.rotation_euler)
    for f, d in ((1, 78), (20, 77), (22, 80), (60, 75), (116, 68)):
        key(nd, f, rot=(r[0], R(d), r[2]))
    # a wall calendar that loses its pages
    red, pg, ink = mat("Cal red", (0.9, 0.04, 0.05), 0.4, coat=0.4), mat("Cal page", (0.98, 0.97, 0.93), 0.8), mat("Cal ink", (0.05, 0.05, 0.08), 0.6)
    c = empty("CAL", (0, 0.75, 1.98))
    cz = 0.0
    box("Cal top", (0, 0, cz + 0.1), (1.75, 0.22, 0.24), red, c, bev=0.05)
    for s_ in (-1, 1):
        tor("Cal ring", (s_ * 0.5, -0.02, cz + 0.2), 0.1, 0.022, mat("Cal ring", (0.8, 0.8, 0.85), 0.2, 1), c, (0, R(90), 0))
    for i, mth in enumerate(("JAN", "FEB", "MAR", "APR")):
        h = empty(f"CALPAGE{i}_pivot", (0, -0.09 + 0.035 * i, cz), c)
        box("Cal page", (0, 0, -0.5), (1.62, 0.02, 1.0), pg, h, bev=0)
        t = txt("Cal text", mth, (0, -0.02, -0.5), 0.62, ink if i % 2 == 0 else red, h, ex=0.004, bev=0)
        f = (58, 72, 86, 999)[i]
        if f < 900:
            key(h, 1, (0, -0.09 + 0.035 * i, cz), (0, 0, 0), 1)
            key(h, f, (0, -0.09 + 0.035 * i, cz), (0, 0, 0), 1)
            key(h, f + 5, (0.1, -0.5, cz + 0.2), (R(-85), 0, 0), 1)
            key(h, f + 14, (1.2, -2.2, cz + 1.4), (R(-200), R(50), R(30)), 0.9)
            key(h, f + 24, (3.4, -3.0, cz - 0.5), (R(-330), R(120), R(60)), 0.8)
            shown([h, *h.children], 1, f + 24)
    for f, k in ((1, 0.001), (44, 0.001), (50, 1.15), (54, 1)):
        key(c, f, sc=k)
    for f, z, k in ((1, 2.2, 0.85), (42, 2.2, 0.85), (50, 2.95, 0.55), (116, 2.95, 0.55)):
        key(sp.root, f, (0, 1.2, z), sc=k)
    ct = tcam((0, -11, 2.6), (0, 0, 1.3), 50)
    move(*ct, 1, (0.3, -11.0, 2.7), (0, 0, 0.42))
    move(*ct, 116, (-0.2, -10.4, 2.5), (0, 0, 0.45))


# ---------- S5: two tyres ----------
def S5_tyres():
    begin(98)
    street(-4.5)
    a = add("anaconda", loc=(-0.75, 0.5, 0))
    stripped_auto((2.0, 5.6, 0), 66, 1.5)
    d = add("driver_v2", loc=(2.35, 2.6, 0), rot=(0, 0, -22), scale=1.25)
    driver_expression(d, "shock", look=(-0.4, 0))
    key(d["DRIVER_head_pivot"], 1, rot=(0, 0, 0))
    g = host((1.15, -1.7, 0), -34, 0.66)
    w = g["Wing_R_pivot"]
    wr = tuple(w.rotation_euler)
    wait = rear_up((0.25, -1.1, 2.35), (0.1, -0.35, 2.15), (0.0, 0.3, 1.25))
    snap = rear_up((0.45, -1.4, 2.35), (0.25, -0.6, 2.2), (0.05, 0.25, 1.3))
    tall = rear_up((0.0, -0.8, 2.75), (0.0, -0.1, 2.3), (0.0, 0.35, 1.3))
    hits = (10, 38)
    ks, ls = [(1, wait)], [(1, (0.7, -1, -0.15))]
    for f in hits:
        ks += [(f + 3, wait), (f + 8, snap), (f + 12, snap), (f + 20, tall), (f + 27, wait if f == 10 else tall)]
        ls += [(f + 3, (0.7, -1, -0.15)), (f + 8, (0.7, -1, 0.1)), (f + 12, (0.6, -1, 0.1)), (f + 19, (0.1, -0.8, 0.7)), (f + 26, (0.6, -1, -0.1) if f == 10 else (0.1, -1, 0.0))]
    ks.append((98, tall))
    ls.append((98, (0.1, -1, 0.0)))
    L1, L2 = travel(23, 60, 0.03, 0.62, 0.75, 0.05), travel(51, 84, 0.03, 0.3, 0.75, 0.05)
    slide(a, ks, ls, lambda f: (*L1(f), *L2(f)))
    jaw(a, (1, 8), *[(f + o_, v) for f in hits for o_, v in ((2, 10), (7, 76), (11, 70), (14, 2), (20, 0))], (72, 0), (78, 30), (84, 6), (90, 24), (98, 12))
    ana_face(a, (1, "calm"), (70, "calm"), (76, "shock"), (98, "shock"))
    tongue(a, (1, 1), (8, 0.01), (30, 0.01), (34, 1), (37, 0.01), (98, 0.01))
    stack = (0.1, -2.45)
    for i, f in enumerate(hits):
        t = add("tyre")
        z = 0.17 + 0.34 * (1 - i)
        lie, sc = (0, R(90), 0), 1.35
        key(t.root, 1, (stack[0], stack[1], z), lie, sc)
        key(t.root, f, (stack[0], stack[1], z), lie, sc)
        key(t.root, f + 4, (0.5, -2.5, 2.1), (R(120), R(60), 0), sc)
        key(t.root, f + 8, (0.2, -2.05, 2.5), (R(220), R(20), R(30)), sc)
        key(t.root, f + 12, (-0.15, -1.3, 2.3), (R(300), 0, R(30)), 0.45)
        shown(t.parts, 1, f + 12)
        for fr, q in ((max(1, f - 5), 0), (f, 26), (f + 3, -46), (f + 10, 0)):
            key(w, fr, rot=(wr[0], wr[1] + R(q), wr[2]))
    for i, f in enumerate(range(74, 99, 2)):
        k = 0.01 + 0.004 * i
        key(a.root, f, (-0.75 + (k if i % 2 else -k), 0.5, 0))
    key(a.root, 1, (-0.75, 0.5, 0))
    turn(g, "Head_pivot", (1, (0, 0, 0)), (60, (0, 0, 0)), (70, (0, 0, 14)))
    ct = tcam((0.3, -12, 3.0), (0.2, 0, 1.5), 50)
    move(*ct, 1, (0.35, -12.4, 3.2), (0.3, 0, 0.95))
    move(*ct, 74, (0.25, -11.8, 3.0), (0.2, 0, 1.0))
    move(*ct, 98, (-0.2, -9.4, 2.6), (-0.55, 0, 1.35))


# ---------- S6: ANA-HONDA ----------
def S6_reveal():
    begin(90)
    street(-4.5)
    b = Bike((-0.35, 0.7, 0), -38)
    a = b.a
    curl = same_count([(0.5, -0.3, 2.7), (0.3, 0, 2.2), (0.15, 0.1, 1.3), (-0.1, 0.1, 0.5), (-0.9, -0.3, 0.34), (-1.5, 0.5, 0.34), (-0.4, 1.3, 0.34), (1.0, 1.1, 0.34), (1.5, 0.3, 0.3), (1.0, -0.6, 0.2)], 17)
    hop = [(x * 0.9, y, z + 0.9) for x, y, z in ANA_BIKE_CURVE]
    slide(a, [(1, curl), (5, [(x, y, z * 0.8) for x, y, z in curl]), (12, hop), (18, ANA_BIKE_CURVE), (90, ANA_BIKE_CURVE)], [(1, (0.7, -1, 0.05)), (12, (1, -0.3, 0.5)), (22, (1, -0.35, -0.05)), (42, (1, -0.35, -0.05)), (54, (0.7, -1, -0.05)), (90, (0.7, -1, -0.05))], lambda f: ((0.28, 0.5 * max(0, 1 - f / 12), 0.05), (0.6, 0.5 * max(0, 1 - f / 12), 0.05)))
    for n, f in (("front", 9), ("rear", 12)):
        p = b.k[f"ABIKE_wheel_{n}_pivot"]
        for fr, s_ in ((1, 0.001), (f, 0.001), (f + 4, 1.3), (f + 8, 1)):
            key(p, fr, sc=s_)
    tr = b.k["ABIKE_trim_pivot"]
    for fr, s_ in ((1, 0.001), (12, 0.001), (17, 1.1), (21, 1)):
        key(tr, fr, sc=s_)
    b.wheels((1, 0), (30, 0), (90, 1700))
    jaw(a, (1, 10), (8, 0), (12, 46), (24, 0), (90, 0))
    ana_face(a, (1, "shock"), (16, "shock"), (26, "angry"), (90, "angry"))
    g = b.g
    x, y, z0 = g.root.location
    shown([g.root, *g.root.children_recursive], 24)
    for f, z, q in ((1, 6.5, 1), (24, 6.5, 1), (34, z0 - 0.06, 1), (36, z0, 0.84), (40, z0 + 0.14, 1.06), (44, z0, 1)):
        key(g.root, f, (x, y, z), sc=(0.6 * (2 - q), 0.6 * (2 - q), 0.6 * q))
    b.tremble(42, 90, 0.022)
    dust((-0.2, 0.2, 0), 17)
    back = Vector((-0.35, 0.7, 0)) + Matrix.Rotation(R(-38), 3, "Z") @ Vector((-2.8, -0.3, 0.9))
    rng = random.Random(4)
    for i, f in enumerate(range(42, 84, 3)):
        puff(tuple(back), f, 0.2 + 0.018 * i, (-0.9 + rng.uniform(-0.3, 0.3), 0.5, 0.5 + rng.uniform(0, 0.5)), 16)
    for p, f, s_ in (((1.5, -0.55, 3.3), 26, 0.5), ((0.18, -0.45, 2.4), 40, 0.4), ((1.72, -0.35, 0.8), 56, 0.5), ((0.9, -0.9, 2.9), 68, 0.45)):
        sparkle((p[0] + 1.72, p[1], p[2]), f, s_, b.lift)
    ct = tcam((1.6, -13, 1.9), (0, 0, 1.4), 50)
    move(*ct, 1, (0.0, -10.5, 2.7), (-0.25, 0, 1.45))
    move(*ct, 14, (0.9, -13.6, 2.0), (0.0, 0, 1.45))
    move(*ct, 90, (1.9, -12.4, 1.6), (0.0, 0, 1.55))


# ---------- S7: vroom vroom ----------
def S7_wheelie():
    begin(68)
    st = street(0)
    for f, x in ((1, 16), (68, -46)):
        key(st.root, f, (x, 10.4, 0))
    for fc in st.root.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(st.root.animation_data.action, "layers") else st.root.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    b = Bike((0.1, 0.2, 0), -14)
    a = b.a
    slither(a, None, ANA_BIKE_CURVE, head=False)
    h, p0 = a[AHEAD], Vector(ANA_BIKE_CURVE[0])
    slither(a, None, ANA_BIKE_CURVE, look=(1, -0.55, 0))
    q = tuple(h.rotation_euler)
    for i, f in enumerate(range(1, 69, 4)):
        key(h, f, (p0.x, 0, p0.z + (0.05 if i % 2 else -0.03)), (q[0], q[1] + R(5 if i % 2 else -5), q[2]))
    lx, ly, _ = b.lift.location
    for f, d in ((1, 0), (4, 5), (12, -40), (17, -33), (26, -44), (34, -38), (44, -46), (52, -40), (58, -8), (61, 3), (65, 0), (68, 0)):
        key(b.lift, f, (lx, ly, 0), (0, R(d), 0))
    b.wheels((1, 0), (68, 5200))
    jaw(a, (1, 30), (68, 30))
    tongue(a, *[(f, 1.5 if i % 2 else 1.1) for i, f in enumerate(range(1, 69, 3))])
    ana_face(a, (1, "angry"), (68, "angry"))
    rng = random.Random(8)
    for f in range(3, 66):
        puff((-1.9 + rng.uniform(-0.2, 0.1), 0.3 + rng.uniform(-0.5, 0.3), 0.2), f, rng.uniform(0.3, 0.6), (-2.6, rng.uniform(-0.4, 0.4), rng.uniform(0.3, 1.2)), 14)
    wind = mat("Wind", (1, 1, 1), 1, emit=0.7)
    for i in range(22):
        f, z, y = 1 + i * 3, rng.uniform(0.8, 5.2), rng.choice((-1.6, 1.4, 2.4))
        o = box("Wind line", (0, 0, 0), (rng.uniform(0.9, 1.8), 0.02, 0.035), wind, bev=0)
        shown([o], f, f + 7)
        key(o, f, (4, y, z))
        key(o, f + 7, (-4.5, y, z))
    ct = tcam((0, -14, 2), (0, 0, 2), 50)
    move(*ct, 1, (1.2, -14.0, 1.5), (0.0, 0, 1.35))
    move(*ct, 12, (0.9, -14.6, 1.4), (-0.15, 0, 1.75))
    move(*ct, 52, (0.5, -14.0, 1.4), (-0.2, 0, 1.8))
    move(*ct, 68, (0.4, -13.4, 1.7), (0.0, 0, 1.4))


# ---------- S7B: phat phat ----------
PHAT = (6, 18, 24, 34, 38, 42, 54)                     # the frame of every backfire. The last one is the big one


def S7B_backfire():
    """From behind: every PHAT throws flames out of both exhausts and kicks the bike."""
    begin(70)
    st = street(0)
    for f, x in ((1, 24), (70, -40)):
        key(st.root, f, (x, 10.4, 0))
    steady(st.root)
    b = Bike((0.0, 0, 0), -6)
    a = b.a
    b.g.root.rotation_euler.z = R(-34)                 # he looks back at us, completely calm
    slither(a, None, ANA_BIKE_CURVE, look=(-0.15, -1, 0.05))
    h = a[AHEAD]
    l, q = tuple(h.location), tuple(h.rotation_euler)
    lx, ly, _ = b.lift.location
    key(b.lift, 1, (lx, ly, 0), (0, 0, 0))
    key(h, 1, l, q)
    flame, core = mat("Backfire", (1, 0.13, 0.0), 0.7, emit=0.55), mat("Backfire core", (1, 0.62, 0.02), 0.7, emit=0.9)
    soot = mat("Soot", (0.07, 0.07, 0.08), 1)
    rng = random.Random(3)
    for n, f in enumerate(PHAT):
        big = 1.9 if f == PHAT[-1] else 1.0 + 0.08 * n
        gap = (PHAT[n + 1] if n + 1 < len(PHAT) else 70) - f
        for d, kick, x in ((0, 0, 0), (1, -7 * big, 0.16 * big), (3, 2.5, 0.05), (min(6, gap - 1), 0, 0)):
            key(b.lift, f + d, (lx + x, ly, 0.05 * big if d == 1 else 0), (0, R(kick), 0))
        for d, k in ((0, 0), (1, -14 * big), (min(5, gap - 1), 0)):
            key(h, f + d, l, (q[0] + R(k), q[1], q[2]))
        for s_ in (-1, 1):
            at = Vector((-0.86, s_ * 0.46, 0.93))
            for m, size, far in ((flame, 1.0, 0.62), (core, 0.66, 0.34)):
                e = empty("FIRE", tuple(at), b.lift, (0, R(18), 0))
                o = ball("Fire", (-far, 0, 0), (0.62 * size, 0.27 * size, 0.27 * size), m, e, seg=24)
                tip = cyl("Fire tip", (-far - 0.62 * size, 0, 0), 0.2 * size, 0.7 * size, m, e, (0, R(-90), 0), 0, 0.0)
                for d, k in ((-1, 0.001), (0, 0.75), (1, 1.25), (2, 1.0), (3, 0.6), (5, 0.001)):
                    key(e, max(1, f + d), sc=(k * big * rng.uniform(0.85, 1.2), k * big * 0.9, k * big * 0.9) if k > 0.01 else 0.001)
                if m is core:  # sits in front of the red flame, towards the camera
                    o.location.y = tip.location.y = -0.16
                shown([e, o, tip], f, f + 5)
            for i in range(2 if big < 1.5 else 5):
                puff((-2.9 - 0.25 * i, s_ * 0.45 + 0.2, 1.1), f + 2 + i, rng.uniform(0.25, 0.4) * big, (-1.6, rng.uniform(-0.5, 0.3), rng.uniform(0.5, 1.3)), 13, soot)
    for f in range(1, 62, 2):
        puff((-1.9, 0.1 + rng.uniform(-0.3, 0.3), 0.15), f, rng.uniform(0.22, 0.4), (-1.8, rng.uniform(-0.4, 0.4), rng.uniform(0.2, 0.7)), 10)
    b.wheels((1, 0), (70, 5200))
    ana_face(a, (1, "angry"), (53, "angry"), (55, "shock"), (70, "shock"))
    tongue(a, *[(f, 1.5 if i % 2 else 1.1) for i, f in enumerate(range(1, 71, 3))])
    ct = tcam((-9, -9, 1.5), (-1.2, 0, 1.6), 50)
    move(*ct, 1, (-9.4, -9.6, 1.6), (-1.05, 0, 1.4))
    move(*ct, 50, (-9.0, -8.7, 1.2), (-1.3, 0, 1.4))
    move(*ct, 56, (-9.9, -9.9, 1.1), (-1.5, 0, 1.45))
    move(*ct, 70, (-9.7, -9.7, 1.15), (-1.4, 0, 1.45))


# ---------- S8 to S10: kitna deti hai? ----------
STOP, TURN, MAN = (-1.15, 0.75, 0), -32, (1.28, -1.55, 0)


def roadside():
    street(-4.5)


def man(expr):
    d = add("driver_v2", loc=MAN, rot=(0, 0, -38), scale=1.3)
    driver_expression(d, expr, look=(-0.35, 0.2))
    return d


def S8_kitna():
    begin(76)
    roadside()
    b = Bike(STOP, TURN)
    a = b.a
    d = man("happy")
    way = Matrix.Rotation(R(TURN), 3, "Z") @ Vector((1, 0, 0))
    for f, k in ((1, 7.5), (4, 5.2), (8, 2.4), (12, 0.5), (15, -0.12), (19, 0)):
        key(b.rig, f, tuple(Vector(STOP) - way * k))
    lx, ly, _ = b.lift.location
    for f, v in ((1, 0), (10, 2), (14, 5), (18, -4), (23, 1), (27, 0), (76, 0)):
        key(b.lift, f, (lx, ly, 0), (0, R(v), 0))
    b.wheels((1, 0), (15, 1500), (76, 1500))
    slide(a, [(1, ANA_BIKE_CURVE), (76, ANA_BIKE_CURVE)], [(1, (1, -0.3, 0)), (30, (1, -0.3, 0)), (42, (1, -0.15, -0.28)), (76, (1, -0.15, -0.28))], step=3)
    ana_face(a, (1, "angry"), (20, "angry"), (30, "bored"), (76, "bored"))
    tongue(a, (1, 0.01), (56, 0.01), (59, 1), (62, 0.5), (65, 1), (69, 0.01))
    turn(d, "DRIVER_head_pivot", (1, (0, 0, 20)), (14, (0, 0, 10)), (24, (-4, 0, -4)), (34, (6, 6, -10)), (48, (-4, -6, 0)), (76, (-4, 4, 0)))
    for i, f in enumerate(range(6, 20, 2)):
        puff(tuple(Vector(STOP) - way * (3.6 - i * 0.2) + Vector((0, 0, 0.2))), f, 0.4, (-0.5, 0.2, 0.7), 16)
    ct = tcam((0.3, -12, 2.6), (0.1, 0, 1.4), 50)
    move(*ct, 1, (0.4, -13.4, 2.6), (0.2, 0, 1.3))
    move(*ct, 76, (0.35, -12.3, 2.5), (0.2, 0, 1.35))


def S9_mahine():
    begin(92)
    roadside()
    b = Bike(STOP, TURN)
    a = b.a
    slide(a, [(1, ANA_BIKE_CURVE), (92, ANA_BIKE_CURVE)], [(1, (1, -0.15, -0.28)), (44, (1, -0.15, -0.28)), (62, (0.45, -1, 0.02)), (76, (0.45, -1, 0.02)), (86, (1, -0.1, -0.3)), (92, (1, -0.1, -0.3))], step=2)
    ana_face(a, (1, "bored"), (60, "bored"), (66, "angry"), (92, "angry"))
    jaw(a, (1, 0), (66, 0), (72, 14), (92, 14))
    tongue(a, (1, 0.01), (70, 0.01), (74, 1), (78, 0.4), (82, 1), (92, 1))
    turn(b.g, "Head_pivot", (1, (4, 0, 14)), (10, (0, 0, 0)), (48, (0, 0, 0)), (58, (-6, 0, 0)), (92, (-6, 0, 0)))
    b.tremble(1, 92, 0.008)
    ct = tcam((0.3, -9, 3), (-0.5, 0, 2.6), 50)
    move(*ct, 1, (0.2, -8.6, 3.0), (-0.75, 0, 2.15))
    move(*ct, 46, (0.2, -8.1, 3.0), (-0.7, 0, 2.2))
    move(*ct, 62, (0.5, -8.3, 2.9), (-0.25, 0, 2.15))
    move(*ct, 92, (0.5, -7.7, 2.9), (-0.2, 0, 2.18))


def S10_full():
    begin(118)
    roadside()
    b = Bike(STOP, TURN)
    a = b.a
    d = man("happy")
    to = lambda p: tuple(Matrix.Rotation(R(-TURN), 3, "Z") @ (Vector(p) - Vector(STOP)))   # world to the bike's own space
    above, over = to((1.25, -1.5, 3.75)), to((1.28, -1.62, 1.55))
    rest = ANA_BIKE_CURVE
    loom = [above, to((0.95, -1.0, 3.75)), to((0.5, -0.5, 3.1)), *rest[3:]]
    gulp = [over, to((1.15, -1.2, 2.3)), to((0.6, -0.6, 2.6)), *rest[3:]]
    tocam = [to((0.62, -2.5, 2.75)), to((0.42, -1.3, 2.65)), to((0.25, -0.35, 2.25)), *rest[3:]]
    close = [to((1.08, -6.3, 2.62)), to((0.95, -4.4, 2.7)), to((0.6, -1.9, 2.5)), *rest[3:]]
    dirc, dirc2 = (tuple(Matrix.Rotation(R(-TURN), 3, "Z") @ Vector(v)) for v in ((0.05, -1, 0.05), (0.03, -1, 0.3)))
    lump = travel(20, 46, 0.04, 0.16, 1.15, 0.05)
    wig = lambda f: tuple((c + 0.008 * math.sin(f * 0.8), z * (1 + 0.12 * math.sin(f * 1.1) * (40 < f < 80)), w) for c, z, w in lump(f))
    slide(a, [(1, loom), (6, loom), (11, gulp), (14, gulp), (24, rest), (88, rest), (103, tocam), (118, close)], [(1, (0.1, -0.2, -1)), (14, (0.1, -0.2, -1)), (20, (1, -0.4, 0.7)), (34, (1, -0.4, 0.3)), (46, (0.6, -1, 0)), (88, (0.6, -1, 0)), (102, dirc), (118, dirc2)], wig)
    jaw(a, (1, 60), (6, 78), (12, 70), (15, 0), (20, 16), (26, 0), (66, 0), (69, 34), (76, 20), (80, 0), (98, 0), (108, 62), (118, 82))
    ana_face(a, (1, "angry"), (16, "angry"), (28, "calm"), (60, "calm"), (68, "shock"), (80, "bored"), (100, "bored"), (106, "angry"))
    tongue(a, (1, 1), (11, 0.01), (100, 0.01), (108, 1), (118, 1))
    # he looks up, and goes up like a noodle
    turn(d, "DRIVER_head_pivot", (1, (-26, 0, 10)), (11, (-30, 0, 10)))
    for f, z, s_ in ((1, 0, (1.3,) * 3), (8, 0, (1.3,) * 3), (10, 0, (1.15, 1.15, 0.95)), (11, 0, (0.8, 0.8, 0.4))):
        key(d.root, f, (MAN[0], MAN[1] + (0.1 if z else 0), z), sc=s_)
    shown(d.parts, 1, 11)
    chap = mat("Chappal", (0.13, 0.05, 0.025), 0.5)
    strap = mat("Chappal strap", (0.9, 0.5, 0.05), 0.5)
    for i, (x, y, rz) in enumerate(((1.1, -1.6, 10), (1.5, -1.45, -30))):
        e = empty(f"CHAPPAL{i}", (x, y, 0), None, (0, 0, R(rz)))
        ball("Chappal sole", (0, 0, 0.03), (0.12, 0.25, 0.035), chap, e, seg=24)
        tube("Chappal strap", [(-0.1, -0.02, 0.05), (0, -0.1, 0.15), (0.1, -0.02, 0.05)], 0.025, strap, e)
        shown([e, *e.children], 14)
        for f, z, rr in ((14, 1.3, 200), (20, 0.0, 0), (23, 0.18, 20), (26, 0, 0)):
            key(e, f, (x, y, z), (R(rr), 0, R(rz)))
    for i in range(4):
        puff((1.25, -1.5, 0.4 + 0.3 * i), 13 + i, 0.4, (0.3 * (-1) ** i, -0.2, 0.4), 14)
    for i in range(3):
        puff(tuple(Vector(STOP) + Matrix.Rotation(R(TURN), 3, "Z") @ Vector((3.95 + 0.1 * i, -0.9, 2.6))), 69 + 2 * i, 0.26 + 0.05 * i, (0.4, -0.5, 0.5), 16)
    b.tremble(46, 88, 0.008)
    ct = tcam((0.35, -12.3, 2.5), (0.2, 0, 1.35), 50)
    move(*ct, 1, (0.4, -12.3, 2.5), (0.25, 0, 1.45))
    move(*ct, 28, (0.35, -12.2, 2.5), (0.1, 0, 1.45))
    move(*ct, 40, (0.5, -9.8, 2.7), (-0.15, 0, 1.75))
    move(*ct, 88, (0.5, -9.3, 2.7), (-0.1, 0, 1.78))
    move(*ct, 102, (0.9, -9.2, 2.7), (0.45, 0, 2.1))
    move(*ct, 118, (1.12, -8.9, 2.65), (1.1, 0, 2.6))


SHOTS = [S1_dinner, S2_expert, S3_store, S4_slow, S5_tyres, S6_reveal, S7_wheelie, S7B_backfire, S8_kitna, S9_mahine, S10_full]
if __name__ == "__main__":
    for shot_ in SHOTS:
        if len(sys.argv) < 2 or shot_.__name__.split("_")[0] in sys.argv[1:]:
            shot_()
            save(HERE, shot_.__name__)

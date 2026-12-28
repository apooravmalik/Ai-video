"""Shots for Episode 6: Mercedes Bhains. Built from script.md and build_sheet.md.

Frame numbers here are SOURCE frames (30 per second).
Run all:  python make.py ep06_mercedes_bhains scenes        One:  python make.py ep06_mercedes_bhains scenes S3
"""
import random, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "studio"))
from lib import *

ORANGE = (1, 0.3, 0.01)
BOARD = (4.25, 4.45, 0)                                # the NO PARKING board, always in the same place
WHEELS = [(-0.66, -0.75), (0.66, -0.75), (-0.66, 0.8), (0.66, 0.8)]
NECK, HEAD, JAW, BODY = "BHAINS_neck_pivot", "BHAINS_head_pivot", "BHAINS_mouth_pivot", "BHAINS_body_pivot"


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


def lids(m, P, *keys):
    """Eyelids: 0 is the bored rest pose, -70 is wide open, 60 is shut."""
    for k in (0, 1):
        turn(m, f"{P}_lid{k}_pivot", *[(f, (v, 0, 0)) for f, v in keys])


def ears(m, P, frames, amount=16):
    for side, s in (("L", 1), ("R", -1)):
        turn(m, f"{P}_ear_{side}_pivot", *[(f, (0, s * amount * (i % 2), 0)) for i, f in enumerate(frames)])


def tail(m, P, n, every=11):
    turn(m, f"{P}_tail_pivot", *[(1 + i * every, (0, 0, 24 * (1 if i % 2 else -1))) for i in range(n // every + 2)])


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


def village(board=True):
    add("village_pond")
    return add("no_parking", loc=BOARD, rot=(0, 0, 8)) if board else None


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


def heap(gj, at, count, seed, spread=0.62, height=0.5, size=0.62):
    """A heap of gajar lying criss-cross. The last ones are on top."""
    rng = random.Random(seed)
    out = []
    for i in range(count):
        k = i / count
        a, d = rng.uniform(0, math.tau), spread * (1 - k) * rng.uniform(0.45, 1)
        q = rng.uniform(0, math.tau)
        lie = Matrix.Rotation(q, 4, "Z") @ Matrix.Rotation(R(rng.uniform(72, 98)), 4, "X")
        mid = Vector((at[0] + d * math.cos(a), at[1] + d * math.sin(a), 0.13 + height * k))
        o = copy(gj, f"Heap{i}", (0, 0, 0), sc=size)
        o.rotation_euler = lie.to_euler()
        o.location = mid - lie.to_3x3() @ Vector((0, 0, 0.6 * size))
        out.append(o)
    return out


def muzzle(b, P="BHAINS", down=-0.1):
    """Where her mouth is right now, in the world."""
    bpy.context.view_layer.update()
    return b[f"{P}_head_pivot"].matrix_world @ Vector((0, -0.9, down))


# ---------- S1: she eats the heap ----------
def S1_gajar():
    begin(72)
    village()
    b = add("bhains", loc=(-0.95, 0.5, 0), rot=(0, 0, 33))
    gj = one_mesh(add("gajar"))
    spot = (0.52, -1.85)
    gs = heap(gj, spot, 34, 3, 0.7, 0.72, 0.66)
    tail(b, "BHAINS", 72)
    ears(b, "BHAINS", (1, 9, 13, 17, 50, 54, 58), 20)
    turn(b, NECK, (1, (0, 0, -6)), (9, (0, 0, -6)), (15, (-10, 0, 0)), (20, (46, 0, 0)), (24, (36, 0, 0)), (28, (48, 0, 0)), (32, (36, 0, 0)), (36, (50, 0, 0)), (40, (38, 0, 0)), (48, (-6, 0, 0)), (72, (-2, 0, -4)))
    turn(b, HEAD, (1, (-2, 0, -26)), (9, (-2, 0, -26)), (15, (-6, 0, 0)), (20, (14, 0, 0)), (28, (16, 6, 0)), (36, (16, -6, 0)), (48, (-8, 0, 0)), (54, (0, 0, -24)), (72, (0, 0, -28)))
    turn(b, JAW, (1, (0, 0, 0)), (14, (0, 0, 0)), (18, (34, 0, 0)), (21, (4, 0, 0)), (25, (32, 0, 0)), (28, (4, 0, 0)), (33, (32, 0, 0)), (36, (4, 0, 0)), (40, (24, 0, 0)), (47, (6, 0, 0)), (51, (16, 0, 3)), (55, (3, 0, -3)), (59, (16, 0, 3)), (63, (3, 0, -3)), (67, (16, 0, 3)), (71, (3, 0, 0)))
    lids(b, "BHAINS", (1, 0), (9, 0), (13, -62), (40, -45), (50, 4), (72, 4))
    # each bite takes the gajar off the top, and a few fly
    order = list(reversed(gs))
    rng = random.Random(5)
    for i, o in enumerate(order[:24]):
        f = (20, 28, 36)[min(2, i // 8)] + (i % 3)
        p, r = Vector(o.location), tuple(o.rotation_euler)
        if i % 3 == 2:  # tossed aside
            shown([o], 1, f + 16)
            out = Vector((rng.uniform(-1.4, 1.5), rng.uniform(-0.9, -0.1), 0))
            for fr, k, z in ((f, 0, 0), (f + 6, 0.5, 1.3), (f + 12, 1, 0)):
                key(o, fr, tuple(p + out * k + Vector((0, 0, z))), tuple(x + k * 5 for x in r))
        else:
            shown([o], 1, f + 5)
            key(o, f, tuple(p), r, 0.62)
            key(o, f + 4, (spot[0] - 0.1, spot[1] + 0.25, 0.85), (r[0] + 1, r[1], r[2]), 0.3)
    # one gajar left sticking out of her mouth like a cigar
    h = b[HEAD]
    c = copy(gj, "Last gajar", (0.2, -0.98, -0.16), (R(94), 0, R(28)), 0.6, h)
    c.rotation_euler = Vector((-0.35, 1, -0.06)).to_track_quat("-Z", "Y").to_euler()
    c.location = Vector((0.16, -0.72, -0.14))
    shown([c], 40)
    bpy.data.objects.remove(gj)
    ct = tcam((0.5, -11.6, 3.0), (0.05, 0, 0.8), 50)
    move(*ct, 1, (0.5, -11.6, 3.0), (-0.05, 0, 0.7))
    move(*ct, 44, (0.35, -10.6, 2.7), (-0.1, 0, 0.75))
    move(*ct, 72, (0.2, -9.5, 2.5), (-0.2, -0.4, 1.0))


# ---------- S2: is the milk orange? ----------
def S2_doodh():
    begin(48)
    village(False)
    b = add("bhains", loc=(0, 2.35, 0), rot=(0, 0, 0))
    wood = mat("Stump", (0.42, 0.22, 0.09), 0.8)
    ring = mat("Stump top", (0.82, 0.58, 0.32), 0.8)
    cyl("Stump", (0, -1.7, 0.3), 0.66, 0.6, wood, bev=0.05)
    cyl("Stump top", (0, -1.7, 0.605), 0.6, 0.02, ring, bev=0)
    g = add("milk_glass", loc=(0, -1.7, 0.61), scale=0.95)
    op = empty("ORANGE_level", (0, 0, 0.075), g.root)
    cyl("Orange milk", (0, 0, 0.48), 0.345, 0.96, mat("Orange milk", (1, 0.36, 0.03), 0.35, coat=0.3), op, bev=0.015, r2=0.42)
    for f, z in ((1, 0.001), (4, 0.001), (9, 0.35), (14, 0.6), (20, 0.97), (24, 1.02), (28, 1.0)):
        key(op, f, sc=(1 if z > 0.01 else 0.001, 1 if z > 0.01 else 0.001, z))
    for i, (x, z, f) in enumerate(((-0.2, 0.25, 6), (0.16, 0.3, 9), (0.02, 0.5, 13), (-0.1, 0.7, 16), (0.2, 0.75, 18))):
        o = ball("Fizz", (x, -0.36, z), 0.04, mat("Fizz", (1, 0.6, 0.25), 0.3), g.root, seg=16)
        shown([o], f, f + 8)
        key(o, f, (x, -0.38, z))
        key(o, f + 7, (x * 1.05, -0.4, z + 0.3))
    tail(b, "BHAINS", 48)
    ears(b, "BHAINS", (1, 22, 25, 28, 31), 26)
    turn(b, NECK, (1, (15, 0, 0)), (20, (18, 0, 0)), (25, (2, 0, 0)), (48, (4, 0, 0)))
    turn(b, HEAD, (1, (12, 0, 0)), (12, (14, 7, 0)), (20, (14, 0, 0)), (24, (-10, 0, 0)), (48, (-4, 0, 0)))
    lids(b, "BHAINS", (1, 0), (19, 0), (22, -72), (48, -72))
    turn(b, JAW, (1, (0, 0, 0)), (21, (0, 0, 0)), (26, (30, 0, 0)), (48, (24, 0, 0)))
    for k in (0, 1):
        p = b[f"BHAINS_pupil{k}"]
        s = tuple(p.scale)
        for f, q in ((1, 1), (21, 1), (24, 0.5), (48, 0.5)):
            key(p, f, sc=(s[0] * q, s[1] * q, s[2]))
    ct = tcam((0, -8.6, 2.3), (0, 0, 1.5), 50)
    move(*ct, 1, (0.25, -8.9, 2.3), (0, 0, 1.2))
    move(*ct, 48, (-0.1, -8.0, 2.2), (0, 0, 1.3))


def santra(at, size=0.2, parent=None, turned_by=0):
    """A small orange with a leaf."""
    e = empty("SANTRA", at, parent, (0, R(12), R(turned_by)))
    ball("Santra", (0, 0, size * 0.92), (size, size, size * 0.92), mat("Santra peel", (1, 0.27, 0.01), 0.42, coat=0.35), e, seg=32)
    ball("Santra stem", (0, 0, size * 1.8), size * 0.12, mat("Santra stem", (0.12, 0.3, 0.05), 0.7), e, seg=12)
    ball("Santra leaf", (size * 0.5, 0, size * 1.88), (size * 0.5, size * 0.24, size * 0.06), mat("Santra leaf", (0.08, 0.5, 0.08), 0.5), e, (0, R(-14), 0), 20)
    return e


# ---------- S2B: the expert has a theory ----------
def S2B_nagpur():
    begin(166)
    village(False)
    b = add("bhains", loc=(1.55, 2.0, 0), rot=(0, 0, -16))
    wood = mat("Stump", (0.42, 0.22, 0.09), 0.8)
    ring = mat("Stump top", (0.82, 0.58, 0.32), 0.8)
    cyl("Stump", (0.62, -1.7, 0.3), 0.66, 0.6, wood, bev=0.05)
    cyl("Stump top", (0.62, -1.7, 0.605), 0.6, 0.02, ring, bev=0)
    m = add("milk_glass", loc=(0.62, -1.7, 0.61), scale=0.95)
    op = empty("ORANGE_level", (0, 0, 0.075), m.root)
    cyl("Orange milk", (0, 0, 0.48), 0.345, 0.96, mat("Orange milk", (1, 0.36, 0.03), 0.35, coat=0.3), op, bev=0.015, r2=0.42)
    # he sips while she watches: the level drops
    for f, z in ((1, 0.95), (12, 0.72), (166, 0.72)):
        key(op, f, sc=(1, 1, z))
    key(m["MILK_level_pivot"], 1, sc=(0.9, 0.9, 0.5))
    # Nagpur is famous for its santre
    for x, y, k, t in ((0.18, -2.08, 0.17, 20), (0.98, -2.12, 0.19, -40)):
        santra((x, y, 0.61), k, None, t)
    for x, y, k, t in ((-0.02, -2.55, 0.2, 160), (0.42, -2.75, 0.18, 70)):
        santra((x, y, 0), k, None, t)
    g = host((-0.78, -1.75, 0), 14, 0.78)
    straw = mat("Straw", (0.95, 0.12, 0.3), 0.35, coat=0.6)
    tube("Straw", [(0.55, -1.75, 0.8), (0.3, -1.85, 1.75), (0.12, -1.95, 1.98), (-0.42, -2.25, 1.76)], 0.045, straw)
    turn(g, "Head_pivot", (1, (6, 0, 22)), (8, (6, 0, 22)), (14, (0, 0, 0)), (86, (0, 0, -3)), (96, (-9, 0, 0)), (166, (-7, 0, 2)))
    tail(b, "BHAINS", 166)
    ears(b, "BHAINS", (1, 40, 43, 46, 49), 26)
    turn(b, NECK, (1, (4, 0, 0)), (90, (4, 0, 0)))
    # she looks at him, then slowly at us
    turn(b, HEAD, (1, (2, 0, -14)), (64, (2, 0, -14)), (76, (0, 0, 8)), (112, (0, 0, 8)), (124, (2, 0, 14)), (166, (3, 0, 14)))
    lids(b, "BHAINS", (1, -72), (58, -72), (66, 2), (130, 2), (140, 34), (166, 34))
    ct = tcam((0, -9, 2.2), (0, -1.5, 1.4), 50)
    move(*ct, 1, (0.1, -9.4, 2.25), (0.0, -1.2, 1.0))
    move(*ct, 12, (0.0, -8.9, 2.15), (-0.05, -1.4, 1.03))
    move(*ct, 86, (-0.05, -8.4, 2.1), (-0.1, -1.4, 1.06))
    move(*ct, 94, (-0.05, -7.6, 2.0), (-0.16, -1.4, 1.14))     # punch in on "expert"
    move(*ct, 166, (-0.05, -7.2, 2.0), (-0.15, -1.4, 1.16))


# ---------- S3: carotene ----------
def S3_carotene():
    begin(84, studio=True)
    studio_colour(add("studio"), (0.02, 0.24, 0.3), (0.2, 0.75, 0.75))
    c = add("gajar", scale=1.8)
    floor = -0.2
    for f, z, s in ((1, 5.0, (1.8,) * 3), (5, floor, (1.8,) * 3), (7, floor, (2.15, 2.15, 1.5)), (10, floor, (1.68, 1.68, 1.94)), (14, floor, (1.8,) * 3), (84, floor, (1.8,) * 3)):
        key(c.root, f, (0, 0, z), sc=s)
    for f, a in ((6, 0), (10, 7), (14, -5), (18, 3), (22, 0), (84, 0)):
        key(c.root, f, rot=(0, R(a), R((f - 22) * 1.4 if f > 22 else 0)))
    dust((0, 0, 0), 6)
    glow = mat("Carotene", ORANGE, 0.25, coat=0.6, emit=0.55)
    rng = random.Random(2)
    for i in range(16):
        a, z = i * math.tau * 0.382, 0.55 + 1.5 * (i / 16)
        o = ball("Carotene dot", (0, 0, 1), 1, glow, seg=20)
        f, s = 26 + i, rng.uniform(0.11, 0.18)
        shown([o], f)
        for fr, k in ((f, 0.2), (f + 8, 1.0), (f + 26, 1.0), (f + 60, 1.0)):
            t = a + (fr - f) * 0.028
            rr = 0.35 + 0.95 * k
            key(o, fr, (rr * math.cos(t), rr * math.sin(t) * 0.8 - 0.1, z + 0.1 * math.sin(fr * 0.15 + i)), sc=s if k == 1 else 0.03)
    pop_in(label("CAROTENE", (0, -0.6, 3.2), 0.6, (1, 0.42, 0.02)), 40)
    ct = tcam((0, -9.8, 2.5), (0, 0, 1.75), 50)
    move(*ct, 1, (0, -9.6, 2.4), (0, 0, 1.05))
    move(*ct, 84, (0.4, -9.0, 2.3), (0, 0, 1.12))


# ---------- S4 and S5: see-through ----------
def see_through(m, title, colour, alpha):
    """Turn the hide into tinted glass. Horns, eyes, hooves and bell stay solid."""
    for o in m.parts:
        for s in getattr(o, "material_slots", []):
            n = base(s.material.name)
            if n in (f"{title} hide", f"{title} brown"):
                p = s.material.node_tree.nodes["Principled BSDF"].inputs
                p["Alpha"].default_value = alpha
                p["Roughness"].default_value, p["Coat Weight"].default_value = 0.12, 1
                if n.endswith("hide"):
                    p["Base Color"].default_value = (*colour, 1)
    for o in [o for o in m.parts if base(o.name).endswith(("udder", "teat", "patch"))]:
        m.parts.remove(o)
        bpy.data.objects.remove(o)


# mouth, throat, neck, chest, belly, udder, over the rim, into the glass
GLASS = (1.02, -1.45, 0)
ROUTE = [(-2.02, 0, 1.78), (-1.6, 0, 1.75), (-1.15, 0, 1.62), (-0.6, 0, 1.3), (0.1, 0, 1.12), (0.5, -0.05, 0.86), (0.86, -0.9, 1.35), (1.02, -1.45, 1.0), (1.02, -1.45, 0.45)]
WHEN = [0, 3, 6, 11, 18, 25, 31, 34, 38]


def dot(route, when, f, m, size, side):
    o = ball("Flow dot", route[0], size, m, seg=20)
    shown([o], f, f + when[-1])
    for p, w in zip(route, when):
        wob = 0.16 if 3 < w < 24 else 0
        key(o, f + w, (p[0], p[1] + side * wob, p[2] + side * wob * 0.8), sc=size)
    return o


def fact_animal(name, P, title, tint, alpha):
    m = add(name, loc=(0.1, 0, 0), rot=(0, 0, -90), scale=0.9)
    see_through(m, title, tint, alpha)
    g = add("milk_glass", loc=GLASS, scale=0.92)
    gj = one_mesh(add("gajar"))
    gj.scale = (0.75,) * 3
    face = Vector((-1, 0, 0.05)).to_track_quat("Z", "Y").to_euler()
    for f, x in ((1, -3.6), (6, -2.1), (12, -1.7), (13, -1.7)):
        key(gj, f, (x, -0.02, 1.76), tuple(face))
    for f, s in ((1, 0.75), (6, 0.75), (12, 0.1)):
        key(gj, f, sc=s)
    shown([gj], 1, 12)
    turn(m, f"{P}_mouth_pivot", (1, (26, 0, 0)), (6, (30, 0, 0)), (9, (4, 0, 0)), (11, (22, 0, 0)), (13, (0, 0, 0)), (17, (14, 0, 0)), (21, (0, 0, 0)), (25, (14, 0, 0)), (29, (0, 0, 0)))
    tail(m, P, 120)
    ears(m, P, (1, 16, 20, 24, 28), 18)
    return m, g


def S4_gaaye():
    begin(84, studio=True)
    studio_colour(add("studio"), (0.42, 0.2, 0.02), (1, 0.68, 0.22))
    m, g = fact_animal("gaaye", "GAAYE", "Gaaye", (1.0, 0.9, 0.78), 0.34)
    glow = mat("Carotene", ORANGE, 0.25, coat=0.6, emit=0.55)
    for i in range(13):
        dot(ROUTE, WHEN, 9 + i * 3, glow, 0.115, (0, 1, -1)[i % 3])
    lev = g["MILK_level_pivot"]
    key(lev, 1, sc=(1, 1, 0.3))
    bpy.data.materials["Milk"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.97, 0.94, 0.85, 1)
    key(lev, 46, sc=(1, 1, 0.3))
    key(lev, 80, sc=(1, 1, 0.98))
    yl = empty("YELLOW_level", (0, 0, 0.075), g.root)
    cyl("Pale milk", (0, 0, 0.48), 0.345, 0.96, mat("Pale milk", (1, 0.8, 0.32), 0.35, coat=0.3), yl, bev=0.015, r2=0.42)
    for f, z in ((1, 0.001), (43, 0.001), (46, 0.31), (62, 0.75), (76, 1.0)):
        key(yl, f, sc=(1 if z > 0.01 else 0.001, 1 if z > 0.01 else 0.001, z))
    turn(m, "GAAYE_head_pivot", (1, (0, 0, 0)), (40, (0, 0, 0)), (52, (4, 0, 52)), (84, (4, 0, 56)))
    pop_in(label("GAAYE", (-0.2, 0.6, 3.5), 0.72, (1, 0.98, 0.9)), 4)
    ct = tcam((0, -11.4, 2.4), (-0.35, 0, 1.55), 50)
    move(*ct, 1, (-0.5, -11.4, 2.5), (-0.4, 0, 0.95))
    move(*ct, 84, (0.1, -10.7, 2.3), (-0.25, 0, 0.98))


def S5_bhains():
    begin(114, studio=True)
    studio_colour(add("studio"), (0.14, 0.06, 0.32), (0.55, 0.4, 0.95))
    m, g = fact_animal("bhains", "BHAINS", "Bhains", (0.42, 0.52, 0.85), 0.34)
    glow = mat("Carotene", ORANGE, 0.25, coat=0.6, emit=0.55)
    clear = mat("Vitamin A", (0.93, 0.97, 1), 0.1, coat=1, emit=0.35)
    lev = g["MILK_level_pivot"]
    for i in range(14):
        f, side = 9 + i * 4, (0, 1, -1)[i % 3]
        dot(ROUTE[:5], WHEN[:5], f, glow, 0.125, side)
        change = f + WHEN[4]
        here = Vector(ROUTE[4]) + Vector((0, side * 0.16, side * 0.13))
        flash = tor("Change", tuple(here), 1, 0.12, clear, rot=(R(90), 0, 0))
        shown([flash], change, change + 8)
        key(flash, change, sc=0.05)
        key(flash, change + 7, sc=0.4)
        dot([tuple(here)] + ROUTE[5:], [0] + [w - WHEN[4] for w in WHEN[5:]], change, clear, 0.1, 0)
    for f, z in ((1, 0.3), (46, 0.3), (98, 1.0)):
        key(lev, f, sc=(1, 1, z))
    turn(m, HEAD, (1, (0, 0, 0)), (74, (0, 0, 0)), (84, (2, 0, 54)), (114, (2, 0, 58)))
    lids(m, "BHAINS", (1, 0), (84, 0), (92, -30), (114, -30))
    pop_in(label("VITAMIN A", (-0.15, 0.6, 3.5), 0.66, (0.95, 0.98, 1)), 50)
    for i, (x, z) in enumerate(((0.55, 1.35), (1.5, 0.9), (1.35, 1.5))):
        sparkle((x, -2.0, z), 92 + i * 4, 0.24)
    ct = tcam((0, -11.4, 2.4), (-0.35, 0, 1.55), 50)
    move(*ct, 1, (-0.5, -11.4, 2.5), (-0.4, 0, 0.95))
    move(*ct, 114, (0.2, -10.6, 2.3), (-0.2, 0, 0.98))


# ---------- S6: four tyres ----------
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


def S6_tyres():
    begin(102)
    village(False)
    b = add("bhains", loc=(-0.95, 0.7, 0), rot=(0, 0, 42))
    stripped_auto((1.6, 6.6, 0), 66, 1.5)
    d = add("driver_v2", loc=(3.05, 4.7, 0), rot=(0, 0, -32), scale=1.35)
    driver_expression(d, "shock", look=(-0.4, 0))
    key(d["DRIVER_head_pivot"], 1, rot=(0, 0, 0))
    g = host((1.55, -1.5, 0), -34, 0.6)
    stack = (0.42, -1.95)
    mouth = muzzle(b)
    w = g["Wing_R_pivot"]
    wr = tuple(w.rotation_euler)
    turn(b, NECK, (1, (4, 0, 0)), *[(f + o_, (v, 0, 0)) for f in (8, 27, 46, 65) for o_, v in ((3, 0), (9, -8), (13, 10), (17, 2))], (102, (-6, 0, 0)))
    turn(b, HEAD, *[(f + o_, (v, 0, 0)) for f in (8, 27, 46, 65) for o_, v in ((3, 0), (9, -10), (12, 6), (17, 0))], (90, (-4, 0, -10)), (102, (-4, 0, -24)))
    turn(b, JAW, (1, (0, 0, 0)), *[(f + o_, (v, 0, 0)) for f in (8, 27, 46, 65) for o_, v in ((2, 0), (6, 48), (10, 52), (12, 2))], (86, (0, 0, 0)), (92, (16, 0, 0)), (102, (8, 0, 0)))
    lids(b, "BHAINS", (1, 0), (82, 0), (86, -72), (102, -72))
    ears(b, "BHAINS", (1, 84, 86, 88, 90, 92, 94, 96, 98, 100, 102), 30)
    tail(b, "BHAINS", 78)
    hide_ = bpy.data.materials["Bhains hide"]
    neck, body = b[NECK], b[BODY]
    bpy.context.view_layer.update()
    for i, f in enumerate((8, 27, 46, 65)):
        t = add("tyre")
        z = 0.13 + 0.25 * (3 - i)
        lie = (0, R(90), 0)
        key(t.root, 1, (stack[0], stack[1], z), lie, 1)
        key(t.root, f, (stack[0], stack[1], z), lie, 1)
        key(t.root, f + 4, (stack[0] + 0.2, stack[1] + 0.1, 1.9), (R(120), R(60), 0), 1)
        key(t.root, f + 8, (mouth.x + 0.35, mouth.y - 0.45, mouth.z + 0.35), (R(260), R(20), R(42)), 0.86)
        key(t.root, f + 11, tuple(mouth + Vector((-0.1, 0.12, 0.02))), (R(360), 0, R(42)), 0.22)
        shown([t.root], 1, f + 11)
        for o in t.parts:
            if o is not t.root:
                shown([o], 1, f + 11)
        # the lump goes down her neck and into the belly
        lump = ball("Lump", (0, -0.4, 0.2), 0.3, hide_, neck, seg=32)
        shown([lump], f + 11, f + 22)
        for fr, p, s in ((f + 11, (0, -0.42, 0.26), 0.36), (f + 14, (0, -0.2, 0.1), 0.52), (f + 18, (0, 0.05, 0.0), 0.5), (f + 22, (0, 0.4, -0.1), 0.4)):
            key(lump, fr, p, sc=(s, s * 0.62, s))
        for fr, s in ((f + 17, (1, 1, 1)), (f + 21, (1.1 + 0.02 * i, 1.03, 1.09)), (f + 25, (0.99, 1, 0.98)), (f + 27, (1, 1, 1))):
            key(body, fr, sc=s)
        for fr, a in ((max(1, f - 5), 0), (f, 26), (f + 3, -46), (f + 10, 0)):
            key(w, fr, rot=(wr[0], wr[1] + R(a), wr[2]))
    # full: she freezes and starts to rumble
    p = tuple(b.root.location)
    for i, f in enumerate(range(88, 103, 2)):
        k = 0.012 + 0.004 * i
        key(b.root, f, (p[0] + (k if i % 2 else -k), p[1], p[2]))
    key(b.root, 1, p)
    turn(g, "Head_pivot", (1, (0, 0, 0)), (74, (0, 0, 0)), (84, (0, 0, 14)))
    ct = tcam((0.3, -12.8, 3.0), (0.2, 0, 1.5), 50)
    move(*ct, 1, (0.4, -13.0, 3.5), (0.4, 0, 0.75))
    move(*ct, 80, (0.3, -12.3, 3.3), (0.32, 0, 0.75))
    move(*ct, 102, (-0.1, -9.6, 2.6), (-0.3, 0, 1.15))


# ---------- the Mercedes Bhains ----------
RIDE = -0.22                                          # how far the body drops onto its wheels


def limousine(loc, turned_by, at=1):
    """The bhains on four wheels, chrome horns and a number plate. at: the frame she changes (1 = already changed)."""
    b = add("bhains", loc=loc, rot=(0, 0, turned_by))
    chrome = mat("Chrome horn", (0.9, 0.91, 0.95), 0.08, 1)
    body, head = b[BODY], b[HEAD]
    rest = tuple(body.location)
    for k in (0, 1):
        old = b[f"BHAINS_horn{k}"]
        new = old.copy()
        new.data = old.data.copy()
        bpy.context.collection.objects.link(new)
        new.name = f"CHROME_horn{k}"
        new.data.materials.clear()
        new.data.materials.append(chrome)
        shown([new], at)
        if at > 1:
            shown([old], 1, at)
        else:
            hide(old, 1, True)
    tyres = []
    for x, y in WHEELS:
        t = add("tyre", loc=(x, y, 0.42), parent=b)
        tyres.append(t.root)
    fixed = empty("TRIM", (0, 0, 0), body)
    red, wh, ink = mat("Trim red", (0.8, 0.02, 0.03), 0.25, coat=0.8), mat("Trim plate", (0.98, 0.97, 0.92), 0.4), mat("Trim ink", (0.02, 0.02, 0.03), 0.5)
    lamp = mat("Trim lamp", (1, 0.93, 0.65), 0.1, emit=1.3)
    box("Bumper", (0, -1.2, -0.52), (1.15, 0.16, 0.15), chrome, fixed, bev=0.06)
    box("Plate", (0, -1.31, -0.5), (0.86, 0.05, 0.27), wh, fixed, bev=0.02)
    txt("Plate text", "BHAINZ", (0, -1.345, -0.5), 0.2, ink, fixed, ex=0.004, bev=0)
    for s in (-1, 1):
        cyl("Lamp ring", (s * 0.46, -1.06, -0.12), 0.17, 0.16, chrome, fixed, (R(90), 0, 0), 0.03)
        ball("Lamp glass", (s * 0.46, -1.14, -0.12), (0.135, 0.06, 0.135), lamp, fixed)
        cyl("Spoiler post", (s * 0.42, 1.12, 0.68), 0.045, 0.5, chrome, fixed)
        cyl("Exhaust", (s * 0.3, 1.25, -0.5), 0.085, 0.4, chrome, fixed, (R(90), 0, 0), 0.02)
    box("Spoiler", (0, 1.14, 0.95), (1.7, 0.42, 0.075), red, fixed, (R(-8), 0, 0), 0.03)
    low = (rest[0], rest[1], rest[2] + RIDE)
    legs = [b[f"BHAINS_leg_{n}_pivot"] for n in ("FL", "FR", "BL", "BR")]
    if at > 1:
        for f, p, s in ((1, rest, (1, 1, 1)), (at - 4, rest, (1, 1, 1)), (at - 1, (rest[0], rest[1], rest[2] - 0.2), (1.14, 1.08, 0.8)), (at + 3, (rest[0], rest[1], rest[2] + 0.55), (0.92, 0.97, 1.14)), (at + 9, low, (1.08, 1.04, 0.9)), (at + 13, (low[0], low[1], low[2] + 0.06), (0.98, 1, 1.03)), (at + 17, low, (1, 1, 1))):
            key(body, f, p, sc=s)
        for g in legs:
            key(g, 1, sc=1)
            key(g, at - 1, sc=1)
            key(g, at + 3, sc=0.02)
            shown([g, *g.children_recursive], 1, at + 3)
        for i, t in enumerate(tyres):
            f = at + 1 + i
            for fr, s in ((1, 0.001), (f, 0.001), (f + 4, 1.28), (f + 8, 1)):
                key(t, fr, sc=s)
        for fr, s in ((1, 0.001), (at, 0.001), (at + 5, 1.12), (at + 9, 1)):
            key(fixed, fr, sc=s)
    else:
        body.location = low
        for g in legs:
            for o in [*g.children_recursive, g]:
                b.parts.remove(o)
                bpy.data.objects.remove(o)
    return b, tyres, low


# ---------- S7: Mercedes Bhainzzz ----------
def S7_reveal():
    begin(84)
    village()
    b, tyres, low = limousine((-0.3, 0.6, 0), 38, at=8)
    lids(b, "BHAINS", (1, -72), (12, -72), (22, 6), (84, 6))
    turn(b, HEAD, (1, (-4, 0, -24)), (7, (8, 0, -10)), (12, (-16, 0, 0)), (24, (-2, 0, -8)), (40, (-2, 0, -14)), (84, (0, 0, -20)))
    turn(b, NECK, (1, (-6, 0, 0)), (7, (8, 0, 0)), (12, (-12, 0, 0)), (22, (0, 0, 0)))
    turn(b, JAW, (1, (8, 0, 0)), (8, (0, 0, 0)), (12, (34, 0, 0)), (22, (0, 0, 0)))
    ears(b, "BHAINS", (1, 10, 13, 16, 19, 22), 30)
    # Guttu drops onto her back like it was always his car
    g = host((0, 0.12, 0.6), -14, 0.56, b[BODY])
    shown([g.root, *g.root.children_recursive], 24)
    for f, z, q in ((1, 5.5, 1), (24, 5.5, 1), (34, 0.5, 1), (36, 0.55, 0.84), (40, 0.72, 1.06), (44, 0.6, 1)):
        key(g.root, f, (0, 0.12, z), sc=(0.56 * (2 - q), 0.56 * (2 - q), 0.56 * q))
    # wheels spin up and she trembles like an engine
    for t in tyres:
        key(t, 24, rot=(0, 0, 0))
        key(t, 84, rot=(R(1500), 0, 0))
    body = b[BODY]
    for i, f in enumerate(range(30, 85, 3)):
        k = 0.012 + 0.0016 * i
        key(body, f, (low[0], low[1], low[2] + (k if i % 2 else -k)), (R(-2.2 if f > 58 else 0), 0, 0))
    back = Vector((-0.3, 0.6, 0)) + Matrix.Rotation(R(38), 3, "Z") @ Vector((0, 1.5, 0.35))
    rng = random.Random(4)
    for i, f in enumerate(range(34, 78, 3)):
        puff(tuple(back + Vector((rng.uniform(-0.3, 0.3), 0, 0))), f, 0.2 + 0.018 * i, (-0.8 + rng.uniform(-0.3, 0.3), 0.7, 0.5 + rng.uniform(0, 0.5)), 16)
    dust((-0.3, 0.2, 0), 17)
    for k, f, z in ((0, 18, 0.4), (1, 26, 0.45), (0, 44, 0.32), (1, 58, 0.4)):
        s = -1 if k == 0 else 1
        sparkle((s * 1.02, 0.1, 0.9), f, z, b[HEAD])
    ct = tcam((1.6, -10.0, 1.9), (0, 0, 1.4), 50)
    move(*ct, 1, (0.0, -9.6, 2.5), (-0.2, 0, 1.0))
    move(*ct, 14, (1.0, -11.0, 1.9), (-0.05, 0, 1.1))
    move(*ct, 84, (2.2, -9.9, 1.6), (0.0, 0, 1.12))


# ---------- S7B: vroom vroom ----------
def skid_marks(spots, m):
    """Dark strips on the ground, each showing from its own frame: spots are lists of (frame, x, y)."""
    for line in spots:
        for (f, x0, y0), (_, x1, y1) in zip(line, line[1:]):
            d = math.hypot(x1 - x0, y1 - y0)
            if d > 0.01:
                shown([box("Skid", ((x0 + x1) / 2, (y0 + y1) / 2, 0.03), (d + 0.05, 0.2, 0.03), m, None, (0, 0, math.atan2(y1 - y0, x1 - x0)), 0)], f)


def S7B_skid():
    begin(66)
    village()
    b, tyres, low = limousine((0, 0, 0), 90)
    g = host((0, 0.12, 0.6), 0, 0.52, b[BODY])
    lids(b, "BHAINS", (1, -40), (66, -40))
    ears(b, "BHAINS", (1, 6, 12, 18, 24, 30, 36, 42, 48, 54, 60), 26)
    def at(f):
        """Where she is and how far she has turned: a dash, two fast spins, then nose to the pond."""
        k = max(0, min(1, (f - 9) / 50))
        k = k * k * (3 - 2 * k)
        a = 90 + 720 * k
        if f < 12:
            u = f / 12
            return -4.6 + 4.6 * u, 2.4 - 2.0 * u, 90 - 22 * math.sin(math.pi * u)
        c = R(a - 90)
        return 0.45 * math.sin(c), 0.4 - 0.45 * (1 - math.cos(c)), a
    lines, rng = [[], []], random.Random(6)
    for f in range(1, 67):
        x, y, a = at(f)
        slide = max(0, min(1, (f - 6) / 6, (64 - f) / 6))
        key(b.root, f, (x, y, 0), (0, 0, R(a)))
        key(b[BODY], f, low, (R(2), R(7 * slide), 0))
        for i, sx in enumerate((-0.66, 0.66)):
            w = Matrix.Rotation(R(a), 3, "Z") @ Vector((sx, 0.8, 0)) + Vector((x, y, 0))
            if slide > 0.1:
                lines[i].append((f, w.x, w.y))
                if f % 2 == i:
                    puff((w.x, w.y, 0.18), f, rng.uniform(0.26, 0.48), ((w.x - x) * 0.7 + rng.uniform(-0.3, 0.3), (w.y - y) * 0.5, rng.uniform(0.3, 0.9)), 17)
    skid_marks(lines, mat("Skid mark", (0.05, 0.04, 0.03), 0.9))
    for t in tyres:
        key(t, 1, rot=(0, 0, 0))
        key(t, 66, rot=(R(4200), 0, 0))
    d = add("driver_v2", loc=(2.0, 4.2, 0), rot=(0, 0, -14), scale=1.3)
    driver_expression(d, "shock", look=(-0.3, 0))
    ct = tcam((0, -12, 3), (0, 0, 1), 50)
    move(*ct, 1, (-0.3, -13.6, 3.8), (-0.15, 0, 0.75))
    move(*ct, 14, (0.0, -13.2, 3.6), (0.05, 0, 0.75))
    move(*ct, 66, (0.2, -12.4, 3.2), (0.25, 0, 0.8))


# ---------- S8: gayi bhains paani mein ----------
def splash(at, f, big=1.0, seed=1, count=70):
    m, foam = mat("Drops", (0.35, 0.8, 0.9), 0.08, coat=1), mat("Foam", (0.93, 0.99, 1), 0.5, emit=0.1)
    rng = random.Random(seed)
    x, y, z = at
    for i in range(count):
        a, v, up, life = rng.uniform(0, math.tau), rng.uniform(0.02, 0.09) * big, rng.uniform(0.17, 0.36) * big, rng.randint(22, 34)
        o = ball("Drop", at, 0.01, m if i % 3 else foam, seg=14)
        f0 = f + rng.randint(0, 3)
        shown([o], f0, f0 + life)
        s = rng.uniform(0.07, 0.21) * big
        for k in range(0, life + 1, 4):
            h = z + up * k - 0.0092 * k * k
            key(o, f0 + k, (x + math.cos(a) * v * k, y + math.sin(a) * v * k * 0.8, h), sc=s * (1 - 0.5 * k / life))
    for i in range(26):  # the crown: thin spikes of water leaning outwards
        a = i * math.tau / 26
        k = rng.uniform(0.7, 1.35)
        o = cyl("Crown", at, 0.13, 1.0, m if i % 2 else foam, bev=0, r2=0.03)
        shown([o], f, f + 21)
        way = Vector((math.cos(a) * 0.55, math.sin(a) * 0.45, 1)).to_track_quat("Z", "Y").to_euler()
        for fr, r, h, q in ((f, 0.7, 0, 0.05), (f + 5, 1.0, 0.85, 1.7 * k), (f + 10, 1.25, 0.7, 1.45 * k), (f + 20, 1.6, -0.5, 0.2)):
            key(o, fr, (x + r * math.cos(a) * big, y + r * math.sin(a) * 0.8 * big, z + h * k * big), tuple(way), (big, big, q * big))
    for i in range(18):  # white foam that spreads and fades
        a, d = rng.uniform(0, math.tau), rng.uniform(0.2, 1.3)
        o = ball("Froth", at, 0.01, foam, seg=14)
        shown([o], f + 2, f + 44)
        for fr, q, w in ((f + 2, 0.5, 0.05), (f + 9, 1, rng.uniform(0.2, 0.38)), (f + 43, 1.5, 0.02)):
            key(o, fr, (x + d * q * math.cos(a), y + d * q * 0.7 * math.sin(a), -0.16), sc=(w, w, w * 0.45))
    rings(at, f + 4, 4, 9)


def rings(at, f, count, gap, size=2.2):
    m = bpy.data.materials.get("Ripple") or mat("Ripple", (0.6, 0.9, 0.95), 0.2, coat=1)
    for i in range(count):
        o = tor("Ripple", (at[0], at[1], -0.155), 1, 0.022, m)
        a = f + i * gap
        shown([o], a, a + 32)
        key(o, a, sc=(0.2, 0.17, 1))
        key(o, a + 31, sc=(size, size * 0.78, 0.15))


def S8_paani():
    begin(102)
    village()
    b, tyres, low = limousine((-2.6, 0.55, 0), 90)
    g = host((0, 0.12, 0.6), 0, 0.52, b[BODY])
    turn(g, "Head_pivot", (1, (0, 0, -40)), (102, (0, 0, -40)))
    lids(b, "BHAINS", (1, 4), (26, 4), (30, -72))
    r = b.root
    for f, x, z, a in ((1, -2.6, 0, 0), (7, -2.75, 0, -5), (12, -2.0, 0.05, -9), (20, 0.35, 0, 0), (28, 2.55, 0.02, 0), (33, 3.75, 0.95, -10), (38, 4.75, 0.55, 12), (42, 5.15, -0.9, 24), (47, 5.3, -3.4, 10)):
        key(r, f, (x, 0.55, z), (0, R(a), R({20: 90, 28: 128, 33: 100}.get(f, 90))))
    slide = [(f, -0.0 + (f - 20) * 0.29) for f in range(20, 32)]
    skid_marks([[(f, x - 0.5, 0.55 + s * 0.6) for f, x in slide] for s in (-1, 1)], mat("Skid mark", (0.05, 0.04, 0.03), 0.9))
    shown([*r.children_recursive], 1, 48)
    for t in tyres:
        key(t, 1, rot=(0, 0, 0))
        key(t, 47, rot=(R(2600), 0, 0))
    turn(b, NECK, (1, (-4, 0, 0)), (28, (0, 0, 0)), (34, (-16, 0, 0)), (40, (12, 0, 0)))
    turn(b, JAW, (1, (0, 0, 0)), (29, (0, 0, 0)), (33, (40, 0, 0)))
    ears(b, "BHAINS", (1, 8, 12, 16, 20, 24, 28, 32, 36), 24)
    rng = random.Random(9)
    for f in range(2, 27, 1):
        x = -3.9 if f < 10 else -3.9 + (f - 10) * 0.32
        puff((x + rng.uniform(-0.2, 0.2), 0.55 + rng.uniform(-0.5, 0.4), 0.25), f, rng.uniform(0.45, 0.8), (rng.uniform(-0.9, -0.2), rng.uniform(-0.3, 0.3), rng.uniform(0.3, 0.9)), 18)
    splash((5.2, 0.6, -0.2), 41, 1.15)
    bub = mat("Bubble", (0.75, 0.95, 1), 0.1, coat=1)
    for i in range(12):
        o = ball("Bubble", (5.2, 0.5, -0.2), 0.01, bub, seg=16)
        f, x, y = 66 + i * 3, 5.0 + rng.uniform(-0.5, 0.5), 0.4 + rng.uniform(-0.4, 0.3)
        shown([o], f, f + 9)
        key(o, f, (x, y, -0.22), sc=0.02)
        key(o, f + 8, (x, y, -0.13), sc=rng.uniform(0.09, 0.17))
    # the driver runs in and pulls up at the edge
    d = add("driver_v2", loc=(-3.6, -0.7, 0), rot=(0, 0, 80), scale=1.3)
    driver_expression(d, "panic", arms=False)
    path = [(30, -3.2), (62, 1.75)]
    for i, f in enumerate(range(30, 63, 4)):
        x = -3.2 + (1.75 + 3.2) * (f - 30) / 32
        key(d.root, f, (x, -0.7, 0.16 if i % 2 else 0), (0, R(10), R(80)))
        for side, s in (("L", 1), ("R", -1)):
            q = s * (1 if i % 2 else -1)
            key(d[f"DRIVER_leg_{side}_pivot"], f, rot=(R(-48 * q), 0, 0))
            key(d[f"Driver_knee_{side}_pivot"], f, rot=(R(38 if q < 0 else 12), 0, 0))
            key(d[f"DRIVER_arm_{side}_pivot"], f, rot=(R(150 + 45 * q), R(-s * 12), 0))
            key(d[f"Driver_elbow_{side}_pivot"], f, rot=(R(-60), 0, 0))
    key(d.root, 1, (-12, -0.7, 0))
    key(d.root, 29, (-12, -0.7, 0))
    key(d.root, 66, (1.9, -0.7, 0), (0, R(16), R(62)))
    key(d.root, 71, (1.85, -0.7, 0), (0, R(-4), R(42)))
    key(d.root, 76, (1.85, -0.7, 0), (0, 0, R(36)))
    for side, s in (("L", -1), ("R", 1)):
        for f in (69, 102):
            key(d[f"DRIVER_leg_{side}_pivot"], f, rot=(0, 0, 0))
            key(d[f"Driver_knee_{side}_pivot"], f, rot=(0, 0, 0))
            key(d[f"DRIVER_arm_{side}_pivot"], f, rot=(R(8), R(s * 62), 0))      # hands to his head
            key(d[f"Driver_elbow_{side}_pivot"], f, rot=(0, R(-s * 112), 0))
    ct = tcam((-1.6, -13.2, 2.6), (-1.6, 0, 1.4), 50)
    move(*ct, 1, (-2.4, -12.6, 2.7), (-2.4, 0, 0.95))
    move(*ct, 10, (-2.0, -12.6, 2.7), (-2.0, 0, 0.95))
    move(*ct, 30, (3.0, -13.0, 2.9), (3.0, 0, 0.95))
    move(*ct, 44, (4.4, -13.0, 3.1), (4.4, 0, 0.9))
    move(*ct, 58, (3.6, -12.2, 3.1), (3.6, 0, 0.75))
    move(*ct, 102, (3.3, -11.2, 2.9), (3.3, 0, 0.75))


# ---------- S9: the last sip ----------
def S9_sip():
    begin(80)
    bd = village()
    at = (5.75, 1.05)
    b = add("bhains", loc=(at[0], at[1], -3.6), rot=(0, 0, -8))
    chrome = mat("Chrome horn", (0.9, 0.91, 0.95), 0.08, 1)
    for k in (0, 1):
        o = b[f"BHAINS_horn{k}"]
        o.data.materials.clear()
        o.data.materials.append(chrome)
    g = host((0, 0.35, 0.36), 4, 0.6, b[BODY])
    for f, z in ((1, -4.6), (6, -4.6), (20, -1.98), (26, -2.12), (32, -2.06), (50, -2.1), (68, -2.05), (80, -2.09)):
        key(b.root, f, (at[0], at[1], z))
    turn(b, NECK, (1, (-10, 0, 0)), (80, (-10, 0, 0)))
    turn(b, HEAD, (1, (6, 0, 0)), (80, (6, 0, 0)))
    ears(b, "BHAINS", (1, 28, 31, 34, 37, 66, 69, 72), 26)
    lids(b, "BHAINS", (1, 0), (80, 0))
    turn(g, "Head_pivot", (1, (0, 0, 0)), (80, (0, 0, 0)))
    # his orange milk survived, and her head makes a good table
    bpy.context.scene.frame_set(60)
    bpy.context.view_layer.update()
    h = b[HEAD]
    to = lambda *p: h.matrix_world.inverted() @ Vector(p)
    m = add("milk_glass", loc=tuple(to(5.44, -0.3, 0.52)), scale=0.5, parent=h)
    op = empty("ORANGE_level", (0, 0, 0.075), m.root)
    cyl("Orange milk", (0, 0, 0.48), 0.345, 0.96, mat("Orange milk", (1, 0.36, 0.03), 0.35, coat=0.3), op, bev=0.015, r2=0.42)
    key(m["MILK_level_pivot"], 1, sc=(0.9, 0.9, 0.05))
    for f, z in ((1, 0.9), (34, 0.9), (74, 0.25)):
        key(op, f, sc=(1, 1, z))
    tube("Straw", [tuple(to(*p)) for p in ((5.46, -0.3, 0.62), (5.52, -0.32, 1.15), (5.58, -0.1, 1.32), (5.72, 0.62, 1.02))], 0.026, mat("Straw", (0.95, 0.12, 0.3), 0.35, coat=0.6), h)
    rings((at[0], at[1]), 8, 9, 10, 2.0)
    drip, rng = mat("Drops", (0.35, 0.8, 0.9), 0.08, coat=1), random.Random(3)
    for i in range(16):
        x, y, z = at[0] + rng.uniform(-0.6, 0.6), at[1] - rng.uniform(0.0, 0.5), rng.uniform(0.5, 1.7)
        f = 16 + i * 2
        o = ball("Drip", (x, y, z), 0.01, drip, seg=12)
        shown([o], f, f + 10)
        key(o, f, (x, y, z), sc=0.065)
        key(o, f + 9, (x, y, -0.18), sc=0.05)
    t = add("tyre", loc=(7.15, 0.0, -0.9), rot=(0, 78, 25), scale=0.95)  # one tyre floats up beside them
    for f, z in ((1, -1.0), (30, -1.0), (38, 0.02), (43, -0.14), (49, -0.06), (70, -0.12), (80, -0.07)):
        key(t.root, f, (7.15, 0.0, z))
    rings((7.15, 0.0), 36, 3, 9, 1.2)
    # the board gives up
    p = bd["BOARD_plate_pivot"]
    r = tuple(p.rotation_euler)
    for f, a in ((1, 0), (48, 0), (52, 34), (56, 18), (60, 29), (64, 23), (68, 25)):
        key(p, f, rot=(r[0], r[1] + R(a), r[2]))
    ct = tcam((4.35, -11.4, 2.5), (4.35, 0.8, 1.15), 50)
    move(*ct, 1, (5.4, -11.0, 3.0), (5.4, 0.8, 0.6))
    move(*ct, 80, (5.5, -9.5, 2.6), (5.5, 0.8, 0.65))


SHOTS = [S1_gajar, S2_doodh, S2B_nagpur, S3_carotene, S4_gaaye, S5_bhains, S6_tyres, S7_reveal, S7B_skid, S8_paani, S9_sip]
if __name__ == "__main__":
    for shot_ in SHOTS:
        if len(sys.argv) < 2 or shot_.__name__.split("_")[0] in sys.argv[1:]:
            shot_()
            save(HERE, shot_.__name__)

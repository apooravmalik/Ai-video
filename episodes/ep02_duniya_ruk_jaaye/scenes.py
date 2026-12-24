"""Shots for Episode 2: Agar duniya 1 second ke liye ruk jaaye. Built from script.md and build_sheet.md.

Frame numbers here are SOURCE frames (30 per second). East is +x, screen right, in every shot.
Run all:  python make.py ep02_duniya_ruk_jaaye scenes        One:  python make.py ep02_duniya_ruk_jaaye scenes S3
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "studio"))
from lib import *

SC = 0.4  # Guttu's size in the world
ROOF = 6.0
SPEC = {"A": (3.4, 2.6, 4.4), "B": (4.0, 2.5, 5.9), "C": (3.0, 2.5, 5.5)}  # width, first cut, second cut


# ---------- helpers ----------
def view(target, dist, elev=0, lens=45, x=0.0):
    """Camera looking along +y, raised by `elev` degrees."""
    t = Vector(target)
    p = t + Vector((x, -math.cos(R(elev)) * dist, math.sin(R(elev)) * dist))
    return tcam(tuple(p), tuple(t), lens)


def move(c, t, f, target, dist, elev=0, x=0.0):
    v = Vector(target)
    key(c, f, tuple(v + Vector((x, -math.cos(R(elev)) * dist, math.sin(R(elev)) * dist))))
    key(t, f, tuple(v))


def drop(obj):
    """Delete an object and everything under it."""
    for o in list(obj.children_recursive) + [obj]:
        bpy.data.objects.remove(o)


def aim(o, direction):
    """Point a part's local +z along `direction` (arms)."""
    return tuple(Vector((0, 0, 1)).rotation_difference(Vector(direction).normalized()).to_euler())


def no_label(g):
    """The tiffin sticker carries placeholder text: take it off."""
    for o in [o for o in g.parts if o.name.startswith("Label text")]:
        g.parts.remove(o)
        bpy.data.objects.remove(o)


def guttu_rig(at, tiffin=(1.0, -0.05, 0.0), pose="lie"):
    """Guttu in a rig. The rig origin is the point under (or seat of) his body. The tiffin stays upright."""
    rig = empty("GUTTU_rig", at)
    g = add("guttu", scale=SC, parent=rig)
    expression(g, "smug")
    no_label(g)
    box_ = g["DABBA_sponsor_slot"]
    box_.parent = rig
    box_.location, box_.scale = tiffin, (SC,) * 3
    if pose == "lie":  # half-lying, head to the west, feet to the east
        a = R(-60)
        c = Vector((math.sin(a) * 1.2 * SC, 0, math.cos(a) * 1.2 * SC))
        g.root.location = Vector((0, 0, 0.8 * SC)) - c
        g.root.rotation_euler = (0, a, 0)
        g["Head_pivot"].rotation_euler = (0, R(36), 0)
    else:  # sitting on the heap like a sofa
        g.root.location = (0, 0, -0.36 * SC)
        g.root.rotation_euler = (R(-12), 0, 0)
        for f, sx in zip(sorted(g.all("Foot"), key=lambda o: o.location.x), (-1, 1)):
            f.location, f.rotation_euler = (sx * 0.36, -1.02, 0.4), (R(-74), 0, sx * R(12))
        g["Wing_R_pivot"].rotation_euler = (R(8), R(-112), 0)
        g["Wing_L_pivot"].rotation_euler = (R(8), R(108), 0)
    return rig, g


def airborne(g):
    """In mid-air nothing on him moves: no wing wave, no breathing."""
    g["Wing_L_pivot"].name = "Wing_L_still"
    g.root.name = "GUTTU_still"


def still(o):
    """Two identical keys, so the exporter keeps the object as its own node."""
    for f in (1, bpy.context.scene.frame_end):
        key(o, f, tuple(o.location))


def calm_driver(d, mouth=(0.8, 1, 0.3), face="tired", look=(0.42, -0.42)):
    driver_expression(d, face, arms=False, look=look)  # he looks at Guttu
    d["Driver_mouth_pivot"].scale = mouth
    for s, side in ((-1, "L"), (1, "R")):
        d[f"DRIVER_arm_{side}_pivot"].rotation_euler = (R(8), R(s * 162), 0)


def chai(name="Chai", par=None, loc=(0, 0, 0)):
    """A chai glass. Returns its root."""
    r = empty(name, loc, par)
    glass = mat("Chai glass", (0.92, 0.95, 0.96), 0.1, coat=1)
    tea = mat("Chai tea", (0.55, 0.24, 0.07), 0.3)
    cyl("Cup base", (0, 0, -0.045), 0.055, 0.035, glass, r, bev=0.006, r2=0.06)
    cyl("Cup tea", (0, 0, 0.012), 0.062, 0.085, tea, r, bev=0.004, r2=0.07)
    cyl("Cup rim", (0, 0, 0.068), 0.072, 0.028, glass, r, bev=0.006)
    cyl("Cup top", (0, 0, 0.084), 0.062, 0.008, tea, r, bev=0)
    return r


def bare_auto(loc, rot=(0, 0, 90), parent=None):
    a = add("auto", loc=loc, rot=rot, parent=parent)
    drop(a["DRIVER_root"])
    return a


def bld(v, x, y, s=1.0, parent=None):
    return v, add(f"break_{v.lower()}", loc=(x, y, 0), scale=s, parent=parent)


def shear(b, keys):
    """keys: [(frame, p)]. p=0 closed, p=1 tops sheared and tipping east."""
    v, m = b
    w, z1, z2 = SPEC[v]
    a, c = m[f"BREAK{v}_top_pivot"], m[f"BREAK{v}_top2_pivot"]
    for f, p in keys:
        lift = 0.4 * min(1, p * 5) - 1.1 * max(0, p - 0.45) ** 2 * 2
        key(a, f, (w / 2 + 2.0 * p, 0, z1 + lift), (0, R(30 * p), 0))
        key(c, f, (0.8 * p, 0, z2 - z1 + 0.35 * p), (0, R(14 * p), 0))


def fallen(b, turn=96, out=0.5):
    """A building already down: jagged base standing, upper floors lying to the east."""
    v, m = b
    w, z1, z2 = SPEC[v]
    a, c = m[f"BREAK{v}_top_pivot"], m[f"BREAK{v}_top2_pivot"]
    a.location, a.rotation_euler = (w / 2 + out, 0, 0.12), (0, R(turn), 0)
    c.location, c.rotation_euler = (0.25, 0, z2 - z1 + 0.5), (0, R(8), 0)


def chunks(name, spots, seed=1, parent=None, at=(0, 0, 0)):
    """A patch of broken brick and concrete, as one movable object. spots: [(x, y, radius, count)]"""
    rnd = random.Random(seed)
    r = empty(name, at, parent)
    mats = [mat(f"Rubble {i}", c, 0.95) for i, c in enumerate([(0.62, 0.2, 0.11), (0.5, 0.49, 0.47), (0.98, 0.82, 0.55), (0.2, 0.55, 0.58)])]
    for x, y, rad, n in spots:
        for i in range(n):
            s = rnd.uniform(0.18, 0.55)
            a, d = rnd.uniform(0, 6.28), rnd.uniform(0, rad)
            box("Bit", (x + math.cos(a) * d, y + math.sin(a) * d * 0.7, s * 0.25), (s, s * 0.7, s * 0.45), mats[i % 4], r,
                (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 3)), 0.02)
    return r


def backdrop_space():
    """Dark sky with stars around the globe. "Cloud" in the name stops it casting shadows."""
    m = mat("Cloud space", (0, 0, 0), 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.008, 0.012, 0.05, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
    ball("Space", (0, 0, 0), 70, m, seg=32)
    star = mat("Cloud star", (1, 0.97, 0.85), 0.5, emit=1.2)
    rnd = random.Random(4)
    for i in range(70):
        ball("Star", (rnd.uniform(-24, 24), rnd.uniform(22, 30), rnd.uniform(-28, 32)), rnd.uniform(0.07, 0.16), star, seg=8)


def street(shift, keep=()):
    s = add("delhi_street", loc=shift)
    for o in [s[n] for n in ("Street background", "House", "Heap") if n not in keep]:
        bpy.data.objects.remove(o)
    return s


# ---------- shots ----------
def roof_scene():
    add("delhi_street")
    rig, g = guttu_rig((1.9, -5.5, ROOF), tiffin=(0.72, -0.2, 0.0))
    d = add("driver_v2", loc=(0.8, -4.4, ROOF), rot=(0, 0, 14))
    calm_driver(d)
    arm = d["DRIVER_arm_R_pivot"]
    hold = aim(arm, (0.12, -0.9, -0.35))
    arm.rotation_euler = hold
    cup = chai(loc=(1.17, -4.82, ROOF + 1.02))
    d["DRIVER_head_pivot"].rotation_euler = (0, R(8), 0)
    return rig, g, d, arm, hold, cup


def S1_hook():
    begin(120)
    rig, g, d, arm, hold, cup = roof_scene()
    bare_auto((1.3, -7.8, 0))
    for x, z in [(-9, 11), (8, 14)]:
        add("cloud", loc=(x, 30, z))
    # open on the two faces, big enough for a phone, then pull back to show the street and the parked auto
    c, t = view((1.5, -5.2, 6.35), 6.0, 20, 50)
    move(c, t, 1, (1.5, -5.2, 6.35), 6.0, 20)
    move(c, t, 52, (1.5, -5.2, 6.32), 6.2, 20)
    move(c, t, 98, (1.6, -5.9, 4.3), 11.6, 22)
    move(c, t, 120, (1.6, -5.9, 4.25), 11.8, 22)


def S2_claim():
    begin(126)
    rig, g, d, arm, hold, cup = roof_scene()
    # goggles: the wing comes up, nudges them, goes back
    wing = g["Wing_R_pivot"]
    down, gg = tuple(wing.rotation_euler), g["Goggles_pivot"]
    g0, gr = tuple(gg.location), tuple(gg.rotation_euler)
    for f, rot, s in [(1, down, 1), (8, down, 1), (15, (R(42), R(8), 0), 1.4), (22, (R(46), R(14), 0), 1.4), (30, down, 1), (126, down, 1)]:
        key(wing, f, rot=rot, sc=s)
    for f, dz, a in [(1, 0, 0), (14, 0, 0), (18, 0.07, 8), (23, -0.02, -3), (27, 0, 0)]:
        key(gg, f, (g0[0], g0[1], g0[2] + dz * 1.8), (gr[0] + R(a * 1.8), gr[1], gr[2]))
    # the sip, at f48
    up = aim(arm, (-0.42, -0.84, 0.34))
    head = d["DRIVER_head_pivot"]
    for f, rot, pos, tip in [
        (1, hold, (1.17, -4.82, ROOF + 1.02), 0), (32, hold, (1.17, -4.82, ROOF + 1.02), 0),
        (46, up, (0.86, -4.72, ROOF + 1.24), 24), (66, up, (0.86, -4.72, ROOF + 1.25), 28),
        (82, hold, (1.17, -4.82, ROOF + 1.02), 0),
    ]:
        key(arm, f, rot=rot)
        key(cup, f, pos, (R(-tip), 0, 0))
    for f, a in [(1, 0), (34, 0), (48, -8), (66, -8), (80, 0)]:
        key(head, f, rot=(R(a), R(8), 0))
    c, t = view((1.45, -5.35, 6.72), 5.9, 18, 70)
    move(c, t, 1, (1.45, -5.35, 6.72), 6.0, 18)
    move(c, t, 126, (1.47, -5.35, 6.72), 5.75, 18)


def globe(spin_keys):
    e = add("earth_brake", rot=(-12, 0, 0))
    spin = e["EARTH_spin_pivot"]
    for f, a in spin_keys:
        key(spin, f, rot=(0, 0, R(a)))
    g = add("guttu", loc=(0, 0, 0), scale=0.27, parent=e["DELHI_point"])
    expression(g, "smug")
    no_label(g)
    backdrop_space()
    return e, g


def S3_fact():
    begin(245)
    e, g = globe([(1, -24), (245, 24)])
    drop(e["EARTH_brake_pivot"])
    s = add("speedometer", loc=(0, -2.2, 5.0), scale=1.8)
    for f, v in [(1, 0.001), (44, 0.001), (51, 2.05), (56, 1.8), (132, 1.8), (137, 2.05), (145, 1.8)]:
        key(s.root, f, sc=v)
    for f, a in [(1, -80), (48, -80), (66, 68), (74, 52), (84, 62), (134, 60), (139, 70), (148, 62), (245, 64)]:
        key(s["SPEEDO_needle_pivot"], f, rot=(0, R(a), 0))
    c, t = tcam((0.3, -12, 4.0), (0, -1.3, 2.9), 50)
    key(c, 1, (0.3, -10.5, 4.2))
    key(c, 48, (0, -21.5, 2.4))
    key(c, 245, (-0.6, -22.5, 2.2))
    key(t, 1, (0, -1.3, 2.9))
    key(t, 48, (0, 0, 1.4))


def S4_brake():
    begin(45)
    e, g = globe([(1, 12), (6, 20), (10, 24), (45, 24)])
    for side, s in (("L", -1), ("R", 1)):
        p = e[f"EARTH_pad_{side}_pivot"]
        for f, x in [(1, 3.95), (5, 3.95), (10, 3.36), (13, 3.43), (16, 3.4)]:
            key(p, f, (s * x, 0, 0))
    # the globe stops; the loose bird keeps going east
    for f, loc, a in [(1, (0, 0, 0), 0), (10, (0, 0, 0), 0), (20, (0.35, -0.1, 0.3), -25), (45, (1.9, -0.3, 0.8), -55)]:
        key(g.root, f, loc, (0, R(a), 0))
    c, t = tcam((0, -38, 3), (0, 0, -0.5), 50)
    key(c, 1, (0, -38, 3))
    key(c, 10, (0, -34, 3))
    key(c, 45, (0.3, -27, 3.2))
    key(t, 1, (0, 0, -0.5))
    key(t, 45, (0.2, 0, 0.3))


def rows(world, back=8.0, front=-9.2):
    """Two rows of buildings with the empty flight lane between them."""
    r = []
    for v, x in [("A", -11.5), ("B", -7), ("C", -2.6), ("A", 1.8), ("B", 6.5), ("C", 11), ("A", 15.4), ("B", 20), ("C", 24.5)]:
        r.append(bld(v, x, back, 1.0, world))
    for v, x in [("B", -9), ("A", -4.5), ("B", 0), ("C", 4.5), ("A", 9), ("B", 14), ("C", 19), ("A", 23)]:
        r.append(bld(v, x, back + 6, 1.0, world))
    for v, x, sc in [("A", -8, 1.0), ("C", -3.6, 0.72), ("A", 0.8, 0.95), ("C", 5.2, 0.72), ("A", 9.6, 1.0), ("C", 14, 0.72), ("A", 18.4, 0.95), ("C", 22.8, 0.72)]:
        r.append(bld(v, x, front, sc * 0.8, world))
    return r


def S5_shear():
    begin(63)
    world = empty("WORLD", (0, 0, 0))
    street((-12, 0, 0)).root.parent = world
    near = [("A", -4.2, -3.6, 1.0), ("B", 0.2, -3.4, 1.0), ("C", 4.4, -3.7, 1.0), ("A", -9, -3.6, 1.0),
            ("B", -6, 4.5, 1.0), ("C", -1.6, 4.8, 1.0), ("A", 2.6, 4.5, 1.0), ("B", 7.5, 5, 1.0),
            ("A", -4.8, -15.8, 0.6), ("C", 4.8, -15.8, 0.6)]
    for i, (v, x, y, sc) in enumerate(near):
        d = (i * 3) % 7
        shear(bld(v, x, y, sc, world), [(1, 0), (13 + d, 0), (17 + d, 0.14), (26 + d, 0.36), (42 + d, 0.65), (63, 0.88 - 0.01 * d)])
    # the bases stop at f0; the autos, being loose, keep sliding east
    for x, y, far in [(-3.4, -8.4, 4.6), (-0.6, -11.6, 4.0), (-7.5, -10.0, 5.5)]:
        a = bare_auto((x, y, 0), (0, 0, 90), world)
        for f, k, lean in [(1, 0, 0), (8, 0.06, 8), (30, 0.45, 14), (63, 1, 17)]:
            key(a.root, f, (x + far * k, y, 0.05 + 0.25 * min(1, k * 4)), (0, R(lean), R(90)))
    loose = chunks("Loose", [(-3, -6, 1.2, 8), (1, -6.4, 1.2, 8), (4, -6, 1.2, 8)], 3, world, (0, 0, 0))
    for f, x, z in [(1, -0.5, -0.6), (14, -0.3, 0), (40, 1.6, 1.0), (63, 3.2, 0.5)]:
        key(loose, f, (x, 0, z))
    for o in [loose, *loose.children]:
        hide(o, 1, True)
        hide(o, 14, False)
    for x, z in [(-7, 13), (8, 15)]:
        add("cloud", loc=(x, 30, z))
    c, t = view((0, -8, 3.6), 17.5, 24, 40)
    move(c, t, 1, (-0.2, -8, 3.6), 18, 24)
    move(c, t, 63, (0.5, -8, 3.5), 16.8, 24)


def flight(frames, scroll, p, guttu_x, driver_x, shout):
    """Guttu and the driver fly east down the empty lane. The camera flies with them, so the world slides west."""
    begin(frames)
    world = empty("WORLD", (0, 0, 0))
    street((-16, 0, 0)).root.parent = world
    for i, b in enumerate(rows(world)):
        d = 0.03 * (i % 3)
        shear(b, [(1, p[0] - d), (frames, p[1] - d)])
    for f, x in ((1, scroll[0]), (frames, scroll[1])):
        key(world, f, (-x, 0, 0))
    linear(world)
    rig, g = guttu_rig((0, -3.5, 5.2), tiffin=(1.05, -0.1, 0.05))
    airborne(g)
    for f, x in ((1, guttu_x[0]), (frames, guttu_x[1])):
        key(rig, f, (x, -3.5, 5.2))
    linear(rig)
    d = add("driver_v2", rot=(0, 62, 0))
    driver_expression(d, "panic" if shout else "shock", arms=False, look=(0.28, 0.05))
    for side, bend in (("L", 38), ("R", 62)):
        d[f"DRIVER_arm_{side}_pivot"].rotation_euler = (0, R(-52 if side == "L" else 52), 0)
        d[f"Driver_knee_{side}_pivot"].rotation_euler = (R(bend), 0, 0)
    d["DRIVER_head_pivot"].rotation_euler = (0, R(-42), 0)
    d["Driver_mouth_pivot"].scale = (1, 1, 1) if shout else (0.95, 1, 0.75)
    for f, x, z in [(1, driver_x[0], 5.0), (frames // 2, sum(driver_x) / 2, 5.18), (frames, driver_x[1], 5.05)]:
        key(d.root, f, (x - 0.75, -3.3, z - 0.3))
    for side, s in (("L", -1), ("R", 1)):
        leg = d[f"DRIVER_leg_{side}_pivot"]
        for i, f in enumerate(range(1, frames + 8, 7)):
            key(leg, f, rot=(R(s * 28 * (-1) ** i), R(s * 10), 0))
    return rig, d


def linear(o):
    act = o.animation_data.action
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = "LINEAR"


def S6_flight():
    flight(48, (-6.0, 6.0), (0.62, 0.9), (0.0, 0.3), (-1.8, -1.55), False)
    c, t = view((-0.25, -3.5, 5.35), 10.5, 30, 45)
    move(c, t, 1, (-0.25, -3.5, 5.35), 10.7, 30)
    move(c, t, 48, (-0.15, -3.5, 5.35), 10.2, 30)


def S7_coast():
    begin(57)
    s = add("sea_coast")
    w = s["SEA_wave_pivot"]
    for f, x in [(1, -6), (12, -1.6), (30, 2.6), (57, 6.6)]:
        key(w, f, (x, 0, 0))
    for o in s.all("COAST_"):
        x, y, z = o.location
        rz = o.rotation_euler.z
        if "palm" in o.name:
            f = int(11 + (x - 2.5) * 4)
            key(o, max(1, f - 4), rot=(0, 0, 0))
            key(o, f + 6, rot=(0, R(52), 0))
        elif "house" in o.name:
            f = int(14 + (x - 6) * 4.5)
            key(o, max(1, f), (x, y, z), (0, 0, rz))
            key(o, f + 10, (x + 1.1, y, z + 0.25), (0, R(30), rz))
            key(o, 57 if f + 24 < 57 else f + 24, (x + 2.8, y, z), (0, R(48), rz))
    c, t = tcam((4, -24.6, 31.5), (1.5, 0, 0), 36)
    key(c, 1, (4, -24.6, 31.5))
    key(c, 57, (3.4, -22.8, 29.2))


def S7B_shout():
    # the driver never catches up: there is clear air between them for the whole shot
    flight(42, (6.0, 16.0), (0.9, 1.08), (0.1, 0.3), (-1.95, -1.75), True)
    c, t = view((-0.5, -3.5, 5.5), 9.8, 30, 45)
    move(c, t, 1, (-0.5, -3.5, 5.5), 9.9, 30)
    move(c, t, 42, (-0.35, -3.5, 5.5), 9.5, 30)


def S8_calm():
    begin(170)
    rig, g = guttu_rig((0, 0, -0.1), tiffin=(0.82, -0.1, 0.05))
    airborne(g)
    still(rig)
    # air moves with him, so the clouds hang still; only the ground slides west
    for x, z, s in [(-7, 1.5, 0.8), (8, -0.6, 0.7), (2, 6.5, 0.6)]:
        add("cloud", loc=(x, 30, z), scale=s)
    z0 = -5.2
    ground = empty("GROUND", (0, 0, z0))
    soil, road, line = mat("Calm ground", (0.7, 0.55, 0.36), 0.95), mat("Calm road", (0.15, 0.16, 0.19), 0.9), mat("Calm line", (0.95, 0.93, 0.88), 0.8)
    box("Land", (18, 8, -0.25), (80, 13, 0.5), soil, ground, bev=0.06)
    box("Lane", (18, 5.2, 0.02), (80, 2.4, 0.05), road, ground, bev=0)
    for i in range(30):
        box("Mark", (-20 + i * 2.7, 5.2, 0.05), (1.2, 0.14, 0.02), line, ground, bev=0)
    for i, v in enumerate("ACBACABCBACB"):
        b = bld(v, -9 + i * 4.3, 10.5 + (i % 3) * 0.9, 0.45, ground)
        fallen(b, 60 + 17 * (i % 3), 0.2)
    chunks("Ground bits", [(-6 + i * 3.6, 7.4, 0.9, 5) for i in range(11)], 8, ground)
    for f, x in ((1, 0), (170, -30)):
        key(ground, f, (x, 0, z0))
    linear(ground)
    # debris and dust lifted off the ground: they slide west with it, then the wind carries them east
    brick = mat("Calm brick", (0.62, 0.2, 0.11), 0.9)
    puff = mat("Dust", (0.95, 0.85, 0.8), 1)
    rnd = random.Random(5)
    for i in range(16):
        f0 = 1 + i * 10
        x0, y0 = rnd.uniform(0.6, 2.8), rnd.uniform(3.4, 7)
        h = rnd.uniform(1.3, 2.4)
        o = box("Flying", (x0, y0, z0), (0.34, 0.22, 0.18), brick, bev=0.02) if i % 2 else ball("Puff", (x0, y0, z0), 0.11, puff, seg=12)
        base_s = tuple(o.scale)
        for f, x, z, k in [(f0, x0, 0.1, 0), (f0 + 8, x0 - 1.2, 0.5 * h, 1), (f0 + 18, x0 - 1.4, h, 1), (f0 + 32, x0 - 0.2, h * 1.1, 1), (f0 + 46, x0 + 2.6, h * 1.05, 0)]:
            key(o, f, (x, y0, z0 + z), (R(f * 9), R(f * 14), 0), tuple(v * (k or 0.001) for v in base_s))
    c, t = tcam((0.22, -5.6, 1.05), (0.18, 0, 0.18), 55)
    key(c, 1, (0.24, -5.9, 1.1))
    key(c, 170, (0.14, -5.2, 1.0))


AUTO_AT = (1.35, -1.2)
SEAT_X = -0.45


def rubble_city(jerk=None):
    """The far end of the street after the stop: only bases stand. The heap is at the origin."""
    s = street((-40, 3.5, 0), keep=("Heap",))
    things = []
    for v, x, y, sc, turn in [("A", -8.5, 7, 0.9, 98), ("B", -2.6, 9.5, 0.9, 94), ("C", 4.6, 7.5, 0.9, 100), ("A", 10.5, 9, 0.9, 96),
                              ("C", -13, 14, 0.8, 92), ("B", 1.5, 17, 0.8, 97), ("A", 9, 19, 0.8, 93), ("B", -8, 21, 0.8, 99),
                              ("C", -8.5, -12.5, 0.7, 96), ("A", 6.5, -13, 0.7, 95)]:
        b = bld(v, x, y, sc)
        fallen(b, turn)
        things.append(b[1].root)
    for i, spots in enumerate([[(-4.5, 3.5, 1.8, 16), (-7, 0, 1.5, 9)], [(4.2, 3.2, 1.7, 16), (6.5, -1, 1.5, 9)], [(-0.5, 5, 2.5, 18), (0, 13, 4, 20)], [(-4, -4.5, 1.6, 10), (5, -6.5, 1.8, 10), (-1, -8, 2, 10)]]):
        things.append(chunks(f"Heapbits{i}", spots, 20 + i))
    for x, z in [(-9, 9), (9, 13)]:
        add("cloud", loc=(x, 32, z))
    if jerk:
        for i, o in enumerate(things):
            x, y, z = o.location
            d = i % 3
            for f, dx, dz in [(1, 0, 0), (jerk + d, 0, 0), (jerk + 5 + d, 0.9, 0.35), (jerk + 10 + d, 0.65, 0), (jerk + 14 + d, 0.75, 0.05), (jerk + 18 + d, 0.7, 0)]:
                key(o, f, (x + dx, y, z + dz))


def flipped_auto():
    a = bare_auto((AUTO_AT[0], AUTO_AT[1], 0))
    a.root.rotation_euler = (0, R(180), R(90))
    a.root.location = (AUTO_AT[0], AUTO_AT[1], 1.87)
    return a


def hanging_driver():
    """Upside down from the flipped auto, on the camera side, with the chai glass on his head."""
    d = add("driver_v2", rot=(0, 180, 0))
    calm_driver(d, (0.8, 1, 0.45), look=(0.42, -0.38))
    for s, side in ((-1, "L"), (1, "R")):
        d[f"DRIVER_arm_{side}_pivot"].rotation_euler = (R(12), R(s * 38), 0)
        d[f"DRIVER_leg_{side}_pivot"].rotation_euler = (R(8 * s), R(s * -7), 0)
    d.root.location = (AUTO_AT[0] - 0.3, AUTO_AT[1] - 0.82, 2.32)
    cup = chai("Head cup", d["DRIVER_head_pivot"], (0, 0.03, 0.6))
    cup.scale = (1.9,) * 3
    return d


def S9_restart():
    """Slow drift down, then the jolt lands on the words "doosra jhatka". Nothing ever passes in front of Guttu."""
    J = 130  # the jolt
    L = J + 42  # Guttu lands
    begin(215)
    rubble_city(jerk=J)
    ax, ay = AUTO_AT
    x0 = ax - 0.15
    a = bare_auto((x0, ay - 2.6, 0))
    for f, x, z, turn in [(1, x0, 0, 0), (J, x0, 0, 0), (J + 4, x0, 0.5, 25), (J + 12, x0, 2.2, 110), (J + 20, ax + 0.1, 1.9, 195), (J + 24, ax, 2.15, 174), (J + 28, ax, 1.87, 180)]:
        key(a.root, f, (x, ay - 2.6 * max(0, min(1, (J + 20 - f) / 16)), z), (0, R(turn), R(90)))
    # he has fallen about 5 m and drifts onto the heap, still lying
    rig, g = guttu_rig((SEAT_X, -0.4, 1.0), tiffin=(0.9, -0.15, 0.0))
    airborne(g)
    for f, x, z in [(1, -2.1, 4.9), (J, -1.0, 3.0), (L - 10, -0.6, 1.5), (L, SEAT_X, 0.98), (L + 5, SEAT_X, 0.94), (L + 12, SEAT_X, 1.0)]:
        key(rig, f, (x, -0.4, z))
    # the driver comes down on the east side, over the auto
    d = add("driver_v2")
    calm_driver(d, (0.9, 1, 0.8), "panic", (0, 0))
    ex, ey = ax - 0.3, ay - 0.82
    for f, loc, turn in [(1, (-0.5, ey, 7.9), 60), (J, (0.25, ey, 5.0), 105), (L, (ex - 0.2, ey, 3.6), 165), (L + 16, (ex, ey, 2.14), 186), (L + 23, (ex, ey, 2.42), 176), (L + 30, (ex, ey, 2.32), 180)]:
        key(d.root, f, loc, (0, R(turn), 0))
    for s, side in ((-1, "L"), (1, "R")):
        arm = d[f"DRIVER_arm_{side}_pivot"]
        for f, y in [(1, 70), (J, 120), (L, 60), (L + 26, 38)]:
            key(arm, f, rot=(R(12), R(s * y), 0))
    cup = chai("Head cup", loc=(2, -4.5, 9))
    cup.scale = (1.9,) * 3
    head_end = (ex, ay - 0.8, 2.32 - 0.78 - 0.56 - 0.6)
    for f, loc, turn in [(1, (1.7, ay - 0.9, 9.5), 0), (L, (1.9, ay - 0.9, 5.0), 320), (L + 24, (1.95, ay - 1.0, 1.2), 500), (L + 32, head_end, 540)]:
        key(cup, f, loc, (0, R(turn), 0))
    dust((SEAT_X, -0.7, 1.05), L)
    dust((ax, ay - 0.3, 0.1), J + 20, 7)
    c, t = view((-0.7, -1.2, 3.0), 13.5, 20, 50)
    move(c, t, 1, (-0.2, -1.2, 3.1), 13.0, 20)
    move(c, t, J, (0.15, -1.6, 2.5), 11.8, 20)
    move(c, t, L, (0.0, -1.0, 1.7), 9.0, 21)
    move(c, t, 215, (0.3, -1.0, 1.0), 7.7, 22)
    card()


def card():
    """'1 SECOND LATER', in front of the camera for the first 24 frames."""
    cam_ = bpy.context.scene.camera
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    q = cam_.matrix_world.to_quaternion()
    p = cam_.matrix_world.translation + q @ Vector((0, 0, -3.0))
    r = empty("CARD", p)
    r.rotation_euler = q.to_euler()  # local x right, y up, z towards the camera

    def flat(n, colour):
        m = mat(n, (0, 0, 0), 1)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*colour, 1)
        b.inputs["Emission Strength"].default_value = 1
        b.inputs["Specular IOR Level"].default_value = 0
        return m

    panel = box("Cloud card", (0, 0, -0.06), (2.2, 3.4, 0.02), flat("Cloud card", (0.01, 0.013, 0.05)), r, bev=0)
    txt("Card top", "1 SECOND", (0, 0.13, 0), 0.25, flat("Cloud card text", (0.95, 0.93, 0.88)), r, (0, 0, 0), ex=0.004, bev=0)
    txt("Card bottom", "LATER", (0, -0.17, 0), 0.32, flat("Cloud card yellow", (1, 0.62, 0.02)), r, (0, 0, 0), ex=0.004, bev=0)
    hide(r, 1, False)
    hide(r, 25, True)
    for o in r.children:
        hide(o, 1, False)
        hide(o, 25, True)
    bpy.context.scene.frame_set(1)


def heap_scene(frames):
    """Sofa pose on the heap, driver hanging from the flipped auto: S10 to S12."""
    begin(frames)
    rubble_city()
    flipped_auto()
    d = hanging_driver()
    rig, g = guttu_rig((SEAT_X, -0.45, 1.0), tiffin=(-0.62, -0.25, 0.0), pose="sit")
    return g, d


def S10_plan():
    g, d = heap_scene(90)
    # the last of the dust clears
    m = mat("Dust", (0.95, 0.85, 0.8), 1)
    rnd = random.Random(9)
    for i in range(34):
        x, y, z = rnd.uniform(-2.4, 2.4), rnd.uniform(-2.2, 0.5), rnd.uniform(0.1, 1.0)
        s = rnd.uniform(0.08, 0.22)
        o = ball(f"Clearing{i}", (x, y, z), s, m, seg=16)
        key(o, 1, (x, y, z), sc=s)
        key(o, 8 + i % 7 * 3, (x + 0.7, y, z + 0.2), sc=s * 0.6)
        key(o, 20 + i % 7 * 3, (x + 1.4, y, z + 0.3), sc=0.001)
    c, t = view((0.3, -1.0, 1.0), 7.6, 22, 50)
    move(c, t, 1, (0.3, -1.0, 1.0), 7.8, 22)
    move(c, t, 90, (0.25, -1.0, 1.05), 7.3, 22)


def S11_express():
    g, d = heap_scene(174)
    b = add("express_banner", loc=(0.3, 0.4, 3.2), scale=0.5)
    sheet, roll = b["BANNER_sheet_pivot"], b["BANNER_roll_pivot"]
    for f, s in [(1, 0.12), (6, 0.12), (15, 1.06), (18, 0.96), (22, 1.0)]:
        key(sheet, f, sc=(1, 1, s))
        key(roll, f, (0, 0, -0.1 - 2.0 * s))
    # "banner unrolls": it drops in with its rod, then the sheet falls
    for f, z in [(1, 3.8), (6, 3.2)]:
        key(b.root, f, (0.3, 0.4, z))
    last = bld("B", -2.0, 4.4, 0.75)
    shear(last, [(1, 0), (98, 0), (108, 0.2), (130, 0.65), (160, 1.15), (174, 1.3)])
    dust((-2.0, 4.0, 2.6), 106, 8)
    c, t = view((0.3, -1.0, 1.0), 7.8, 22, 50)
    move(c, t, 1, (0.3, -1.0, 1.0), 8.0, 22)
    move(c, t, 174, (0.28, -1.0, 1.05), 7.6, 22)


def S12_agla():
    g, d = heap_scene(186)
    head = g["Head_pivot"]
    away = (R(2), 0, R(58))
    for f, rot in [(1, away), (45, away), (62, (R(4), 0, R(30))), (84, (R(6), 0, 0)), (186, (R(6), 0, 0))]:
        key(head, f, rot=rot)
    c, t = view((0.3, -1.0, 1.0), 7.6, 22, 50)
    move(c, t, 1, (0.3, -1.0, 1.0), 7.8, 22)
    move(c, t, 45, (0.2, -1.0, 1.1), 7.2, 22)
    move(c, t, 150, (SEAT_X, -0.6, 1.72), 3.7, 12)
    move(c, t, 186, (SEAT_X, -0.6, 1.72), 3.6, 12)


SHOTS = [S1_hook, S2_claim, S3_fact, S4_brake, S5_shear, S6_flight, S7_coast, S7B_shout, S8_calm, S9_restart, S10_plan,
         S11_express, S12_agla]
if __name__ == "__main__":
    for shot_ in SHOTS:
        if len(sys.argv) < 2 or shot_.__name__.split("_")[0] in sys.argv[1:]:
            shot_()
            save(HERE, shot_.__name__)

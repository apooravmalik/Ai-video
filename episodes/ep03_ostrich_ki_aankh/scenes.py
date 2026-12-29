"""Shots for Episode 3: Ostrich ki aankh, dimaag se badi! Built from script.md and build_sheet.md.

Frame numbers here are SOURCE frames (30 per second).
Run all:  python make.py ep03_ostrich_ki_aankh scenes        One:  python make.py ep03_ostrich_ki_aankh scenes S3
Text safe zone: anything written in 3D must sit inside x 65-888, y 288-1248 of the 1080 x 1920 picture.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "studio"))
from lib import *

EYE = 0.29  # radius of the close-up eye. S1 starts and S9 ends on the same framing


def aim(direction):
    """Point a part's local +z along `direction` (wings)."""
    return tuple(Vector((0, 0, 1)).rotation_difference(Vector(direction).normalized()).to_euler())


def look(m, name, f, x=0.0, z=0.0):
    """Turn both eyes. x: screen right (+). z: up (+). Radians."""
    for k in (0, 1):
        key(m[f"{name}_gaze{k}"], f, rot=(-z, 0, x))


def guttu(**kw):
    g = add("guttu", **kw)
    expression(g, "smug")
    for o in [o for o in g.parts if o.name.startswith("Label text")]:  # placeholder sticker text
        g.parts.remove(o)
        bpy.data.objects.remove(o)
    return g


def puffs(places, frame, size=0.9, life=26, rise=0.5, colour=(0.96, 0.83, 0.56)):
    m = mat("Sand dust", colour, 1)
    for i, (x, y, z) in enumerate(places):
        d, f = ball(f"Puff{i}", (x, y, z), 0.01, m, seg=20), frame + i % 4
        key(d, max(1, f - 1), (x, y, z), sc=0.001)
        key(d, f + 5, (x, y, z + rise * 0.4), sc=size * (0.75 + 0.3 * (i % 3)))
        key(d, f + life, (x + (i % 3 - 1) * 0.5, y, z + rise), sc=0.001)


def eye_start(x, y, z):
    """Camera and target for the giant eye."""
    return (x, y - 0.84, z), (x, y, z)


def S1_hook():
    begin(75)
    add("savanna")
    o = add("ostrich")
    p, t0 = eye_start(-0.275, -0.9, 4.51)
    c, t = tcam(p, t0, 40)
    for f in (1, 26):
        key(c, f, p), key(t, f, t0)
    key(c, 40, (0.35, -8.9, 3.9)), key(t, 40, (0, 0, 2.95))
    key(c, 75, (0.1, -8.4, 3.8)), key(t, 75, (0, 0, 2.95))
    h, n = o["OSTRICH_head_pivot"], o["OSTRICH_neck_pivot"]
    for f, a in ((1, 0), (40, 0), (48, 16), (75, 14)):
        key(h, f, rot=(0, R(a), 0))
    for f, a in ((1, 0), (38, 0), (46, 6), (60, -2), (75, 2)):
        key(n, f, rot=(R(a), 0, 0))
    for f, x in ((1, 0), (40, 0), (56, 0), (59, 0.3), (75, 0.3)):
        look(o, "OSTRICH", f, x)
    for s, side in ((-1, "L"), (1, "R")):
        for f, a in ((1, 0), (42, 0), (47, 24), (52, 0), (57, 16), (62, 0)):
            key(o[f"OSTRICH_wing_{side}_pivot"], f, rot=(0, R(-s * a), 0))


def safari(g, frame):
    """The hat sits on the kadhai. At `frame` all of it slips forward and settles; the brim keeps its shape."""
    hat = add("safari_hat", loc=(0, 0.02, 0.27), scale=1.1, parent=g["Kadhai_pivot"])
    r = hat.root
    for f, y, z, a, sq in ((1, 0.02, 0.27, 0, 1), (frame - 7, 0.02, 0.27, 0, 1), (frame - 4, 0.03, 0.31, -6, 1.04), (frame, -0.03, 0.12, 17, 0.9), (frame + 4, -0.02, 0.15, 10, 1.04), (frame + 8, -0.02, 0.14, 13, 1)):
        key(r, f, (0, y, z), (R(a), 0, R(3) if f >= frame else 0), (1.1, 1.1, 1.1 * sq))
    return hat


def S2_expert():
    begin(100)
    add("savanna")
    g = guttu()
    h, w = g["Head_pivot"], g["Wing_L_pivot"]
    b = add("binoculars", scale=1.06, parent=h)
    # looks through them backwards, then lowers them so that the goggles can come down
    up, low = (0, -0.93, 0.17), (0.6, -0.92, -0.6)
    for f, l, rot in ((1, up, (0, 0, 0)), (25, up, (0, 0, 0)), (28, (0, -1.0, 0.2), (0, 0, 0)), (37, low, (R(-12), R(8), R(-20))), (100, low, (R(-12), R(8), R(-20)))):
        key(b.root, f, l, rot)
    for f, d in ((1, (-0.3, -0.85, 0.72)), (26, (-0.3, -0.85, 0.72)), (37, (0.02, -1, -0.12)), (100, (0.02, -1, -0.12))):
        key(w, f, rot=aim(d))
    goggles_down(g, 44)  # his signature: on the word "expert"
    safari(g, 80)
    for f, x, z in ((1, 0, -22), (10, 0, -16), (20, 0, 12), (27, 0, 0), (40, -5, 0), (45, 7, 0), (50, 0, 0), (78, 0, 0), (81, 6, 0), (87, 0, 0), (100, 0, 0)):
        key(h, f, rot=(R(x), 0, R(z)))
    c, t = tcam((0.9, -7.9, 2.3), (0, 0, 1.55), 45)
    key(c, 1, (0.9, -7.9, 2.3)), key(c, 100, (0.2, -7.2, 2.2))


def S3_eye():
    begin(118, studio=True)
    studio_colour(add("studio"), (0.03, 0.3, 0.42), (0.35, 0.85, 0.85))
    a = add("eyeball_ostrich", loc=(-0.5, 0, 0))
    for f, s in ((1, 0.001), (3, 0.001), (8, (0.8, 0.8, 1.3)), (12, (1.15, 1.15, 0.84)), (16, (0.96, 0.96, 1.05)), (20, 1)):
        key(a.root, f, sc=s)
    ga = a["EYEBALL_gaze0"]
    for f, x, z in ((1, 0, 0), (24, 0, 0), (28, -0.5, 0.1), (50, -0.5, 0.1), (54, 0, 0), (70, 0, 0), (74, 0.6, -0.1), (100, 0.5, -0.25), (106, 0, 0)):
        key(ga, f, rot=(-z, 0, x))
    # ruler: 0.4 units per centimetre, so the 2-unit eye reads 5 cm
    ink, wood = mat("Ruler ink", (0.08, 0.05, 0.04), 0.6), mat("Ruler", (1, 0.72, 0.12), 0.4, coat=0.4)
    r = empty("RULER_root", (-1.78, 0.05, 0))
    box("Ruler body", (0, 0, 1.25), (0.42, 0.09, 2.5), wood, r, bev=0.03)
    for i in range(0, 25):
        box("Tick", (0.21 - (0.13 if i % 4 == 0 else 0.07) / 2 - 0.005, -0.05, i * 0.1), ((0.13 if i % 4 == 0 else 0.07), 0.012, 0.016), ink, r, bev=0)
    for f, z, rot in ((1, 7, 0), (24, 7, 0), (30, -0.12, 0), (33, 0.1, 5), (36, 0, -2), (39, 0, 0)):
        key(r, f, (-1.78, 0.05, z), (0, R(rot), 0))
    line = box("Five line", (-0.5 - 0.45, -0.12, 2.0), (1.5, 0.03, 0.035), mat("Mark red", (1, 0.12, 0.08), 0.4, emit=0.5), bev=0)
    line.location = (-1.0, -0.1, 2.02)
    key(line, 1, sc=(0.001, 1, 1)), key(line, 38, sc=(0.001, 1, 1)), key(line, 45, sc=1)
    five = label("5 cm", (-0.5, -0.2, 2.62), 0.8)
    pop_in(five, 42)
    for n, x, y, s, f in (("horse", 1.32, 0.1, 0.86, 66), ("human", 0.42, -1.5, 0.48, 78)):
        e = add(f"eyeball_{n}", scale=s)
        p, far = e["EYEBALL_pivot"], 5.0
        for q, k in ((1, 0), (f, 0), (f + 9, 0.72), (f + 16, 1.03), (f + 21, 1)):
            key(e.root, q, (x + far * (1 - k), y, 0))
            key(p, q, rot=(0, -far * (1 - k) / s, 0))
        for q, v in ((f + 16, 0), (f + 22, -0.5), (f + 32, -0.5), (118, -0.4)):
            key(e["EYEBALL_gaze0"], q, rot=(-0.25 if v else 0, 0, v))
    c, t = tcam((0.5, -10.6, 2.7), (0, 0, 0.12), 45)
    key(c, 1, (0.5, -10.6, 2.7)), key(c, 118, (-0.3, -10.1, 2.5))


def S4_brain():
    begin(135, studio=True)
    studio_colour(add("studio"), (0.26, 0.09, 0.42), (0.75, 0.45, 1))
    k = add("ostrich_skull")
    k["Skull dome"].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.15  # the brain must read through it
    s = 0.86
    for k, side, f in ((0, -1, 4), (1, 1, 20)):
        e = add("eyeball_ostrich", scale=s)
        z, x = 2.3 - s, side * 0.86
        q = lambda a: (s * a[0], s * a[1], s * a[2])
        for fr, px, sc in ((1, 4.2, (1, 1, 1)), (f, 4.2, (1, 1, 1)), (f + 6, 2.5, (1.1, 1, 0.94)), (f + 9, 1.9, (0.62, 1.05, 1.3)), (f + 12, 0.8, (1.16, 1, 0.9)), (f + 16, 0.86, (1, 1, 1))):
            key(e.root, fr, (side * px, -0.42, z), sc=q(sc))
        for fr, d in ((74, 0), (76, 0.03), (79, 0), (86, 0), (88, 0.04), (91, 0), (103, 0), (106, 0.1), (110, 0.05)):  # nudged by the brain
            key(e.root, fr, (x + side * d, -0.42, z), sc=q((1, 1, 1)))
        for fr, gx, gz in ((1, 0, 0), (38, 0, 0), (42, -side * 0.45, 0), (52, -side * 0.45, 0), (56, -side * 0.3, 0.55), (104, -side * 0.3, 0.55), (112, -side * 0.35, 0.4), (124, 0, 0), (135, 0, 0)):
            key(e["EYEBALL_gaze0"], fr, rot=(-gz, 0, gx))
    b = add("brain", loc=(0, -0.2, 8), scale=1.15)
    S = lambda x, z: (1.15 * x, 1.15 * x, 1.15 * z)
    top = 3.92
    for f, z, sc in (
        (1, 8, (1, 1)), (54, 8, (1, 1)), (62, top, (0.95, 1.05)), (65, top - 0.05, (1.22, 0.75)), (69, top, (1, 1)),
        (72, top + 0.45, (0.92, 1.12)), (75, top - 0.32, (1.25, 0.72)), (79, top - 0.05, (1, 1)),
        (84, top + 0.5, (0.92, 1.12)), (87, top - 0.4, (1.3, 0.68)), (91, top - 0.12, (1, 1)),
        (98, top + 0.62, (0.88, 1.18)), (104, 2.86, (1.2, 0.74)), (108, 2.98, (0.98, 0.95)), (112, 2.94, (1.08, 0.85)), (135, 2.94, (1.08, 0.85)),
    ):  # fmt: skip
        key(b.root, f, (0, -0.2 if f < 100 else -0.05, z), sc=S(*sc))
    for s_, side in ((-1, "L"), (1, "R")):
        for f in range(56, 104, 5):
            key(b[f"BRAIN_leg_{side}_pivot"], f, rot=(R(30 * (1 if (f // 5) % 2 else -1) * s_), 0, 0))
            key(b[f"BRAIN_arm_{side}_pivot"], f, rot=(0, R(s_ * (20 if (f // 5) % 2 else -25)), 0))
        key(b[f"BRAIN_leg_{side}_pivot"], 108, rot=(R(-70), 0, 0)), key(b[f"BRAIN_arm_{side}_pivot"], 108, rot=(0, R(-s_ * 25), 0))
    m = b["BRAIN_mouth_pivot"]
    key(m, 1, sc=1), key(m, 102, sc=1), key(m, 104, sc=2.1), key(m, 116, sc=(1.5, 1, 0.5))
    c, t = tcam((-0.6, -11.2, 3.4), (0, 0, 2.0), 45)
    key(c, 1, (-0.6, -11.2, 3.4)), key(c, 100, (0.2, -10.6, 3.3)), key(c, 135, (0.25, -9.6, 3.2))
    key(t, 1, (0, 0, 2.0)), key(t, 100, (0, 0, 2.0)), key(t, 135, (0, 0, 2.15))


def S5_lion():
    begin(96)
    add("savanna")
    l = add("lion", loc=(0.1, 31, 0), scale=1.15)
    add("bush", loc=(0.05, 29.4, 0), scale=1.15)
    h, z0 = l["LION_head_pivot"], tuple(l["LION_head_pivot"].location)
    for f, d, sq in ((1, 0, 1), (70, 0, 1), (75, 0.05, 1.03), (80, -0.17, 0.92), (85, 0.03, 1.02), (89, 0, 1)):
        key(h, f, (z0[0], z0[1], z0[2] + d), sc=(2 - sq, 2 - sq, sq))
    for f, x in ((1, 0.6), (52, 0.6), (60, -0.6), (65, -0.6), (68, 0), (96, 0)):
        look(l, "LION", f, x, 0.05)
    for k in (0, 1):
        b = l[f"LION_brow{k}_pivot"]
        p, s = tuple(b.location), (-1, 1)[k]
        for f, up, a in ((1, 0, 0), (66, 0, 0), (70, 0.1, 22), (96, 0.1, 22)):
            key(b, f, (p[0], p[1], p[2] + up), (0, R(s * a), 0))
    key(l["LION_tail_pivot"], 1, rot=(0, 0, 0)), key(l["LION_tail_pivot"], 60, rot=(0, R(-14), 0)), key(l["LION_tail_pivot"], 78, rot=(0, R(30), 0))
    c, t = tcam((0, -8, 4.4), (0, 31, 2.0), 45)
    for f, y, z, tz in ((1, -8, 4.4, 2.6), (12, -7.6, 4.4, 2.6), (17, 8, 4.0, 2.4), (28, 8.4, 4.0, 2.4), (33, 17.5, 3.5, 2.1), (44, 17.8, 3.5, 2.1), (49, 22.6, 2.7, 1.8), (96, 23.2, 2.6, 1.8)):
        key(c, f, (0, y, z)), key(t, f, (0.1, 31, tz))


def S6_escape():
    begin(84)
    add("savanna")
    o = add("ostrich", loc=(0, 0.4, 0), rot=(0, 0, 90))
    r = o.root
    for f, x, a in ((1, 0, 0), (4, -0.1, 0), (12, -0.75, -9), (15, 0.4, 10), (20, 14, 14)):
        key(r, f, (x, 0.4, 0), (R(a), 0, R(90)))
    hide(r, 21, False)
    key(o["OSTRICH_neck_pivot"], 1, rot=(0, 0, 0)), key(o["OSTRICH_neck_pivot"], 12, rot=(R(-14), 0, 0)), key(o["OSTRICH_neck_pivot"], 16, rot=(R(30), 0, 0))
    for s, side in ((-1, "L"), (1, "R")):
        for f in range(1, 21, 2):
            k = 1 if (f // 2) % 2 else -1
            key(o[f"OSTRICH_leg_{side}_pivot"], f, rot=(R(-10 + 44 * k * s), 0, 0))
            key(o[f"OSTRICH_knee_{side}_pivot"], f, rot=(R(18 if k * s > 0 else 62), 0, 0))
        key(o[f"OSTRICH_wing_{side}_pivot"], 1, rot=(0, 0, 0)), key(o[f"OSTRICH_wing_{side}_pivot"], 12, rot=(0, R(-s * 34), 0))
    puffs([((i % 6 - 2.5) * 0.55, -0.4 + (i % 3) * 0.5, 0.25 + 0.55 * (i // 6)) for i in range(18)], 13, 0.62, 34, 0.8)
    m = mat("Sand dust", (0.96, 0.83, 0.56), 1)
    for i in range(14):  # trail
        x, f = 2.0 + i * 0.75, 16 + i // 3
        d = ball(f"Trail{i}", (x, 0.2, 0.2), 0.01, m, seg=20)
        key(d, f - 1, (x, 0.2, 0.2), sc=0.001), key(d, f + 5, (x, 0.1, 0.35), sc=0.36 + 0.12 * (i % 3)), key(d, f + 30, (x + 0.3, 0, 0.8), sc=0.001)
    sc = add("speed_camera", loc=(7, 1.0, 0))
    fl, h = sc["SPEEDCAM_flash_pivot"], sc["SPEEDCAM_head_part"]
    p = tuple(fl.location)
    for f, s in ((1, 0.001), (49, 0.001), (51, 1.35), (55, 0.7), (58, 0.001), (84, 0.001)):
        key(fl, f, p, sc=s)
    tx = sc["SPEEDCAM_text"]
    key(tx, 1, sc=0.001), key(tx, 50, sc=0.001), key(tx, 54, sc=1.12), key(tx, 58, sc=1)
    for f, a in ((1, 0), (17, 0), (20, 14), (25, -9), (30, 5), (36, 0)):  # wind of the passing ostrich
        key(h, f, rot=(0, R(a), 0))
    c, t = tcam((0.4, -11.5, 2.9), (0.2, 0.4, 2.35), 45)
    for f, x, y, tz in ((1, 0.2, -11.5, 2.35), (16, 0.2, -11.3, 2.35), (32, 7, -9.2, 1.95), (84, 7, -8.7, 1.98)):
        key(c, f, (x + (0.2 if x < 5 else -0.4), y, 2.9)), key(t, f, (x, 0.6, tz))


# ---------- Guttu with his head in the sand ----------
def bent(a, rise=0.0):
    """Place and tilt of Guttu's root so that his body stays over his feet, bent forward by `a` degrees."""
    k = min(1, a / 140)
    c, v = Vector((0, 0.12 * k, 1.18 - 0.24 * k + rise)), Vector((0, -math.sin(R(a)), math.cos(R(a)))) * 1.18
    return tuple(c - v), (R(a), 0, 0)


def buried(turn=62):
    rig = empty("GUTTU_rig", (0, 0, 0), rot=(0, 0, R(turn)))
    g = guttu(parent=rig)
    for f in g.all("Foot"):
        f.parent = rig
        f.location.y = 0.1
    d = g["DABBA_sponsor_slot"]
    d.parent, d.rotation_euler = None, (0, 0, R(8))
    d.location = (-1.25, -0.9, 0.04)
    g.root.location, g.root.rotation_euler = bent(140)
    g["Wing_L_pivot"].rotation_euler = (R(14), R(150), 0)
    return rig, g


def sand_heap():
    """Sand around the hole, where his head goes in."""
    m, a = mat("Heap", (0.95, 0.77, 0.45), 0.95), R(62)
    x, y = 0.78 * math.sin(a), -0.78 * math.cos(a)
    ball("Heap", (x, y, 0), (0.95, 0.85, 0.42), m)
    for i in range(9):
        b = i * math.tau / 9
        ball("Clod", (x + math.cos(b) * 0.95, y + math.sin(b) * 0.82, 0.06), 0.09 + 0.05 * (i % 3), m, seg=20)
    return x, y


def dropped_hat():
    return add("safari_hat", loc=(1.5, 0.9, 0.12), rot=(8, 6, 30), scale=1.1)


CAM = ((0.5, -8.6, 3.4), (0.15, 0, 0.45))


def S7_myth():
    begin(178)
    add("savanna")
    rig, g = buried()
    sand_heap(), dropped_hat()
    for f, a, z in ((1, 140, 0), (104, 140, 0), (110, 137, 0.05), (116, 141, 0), (124, 138, 0.04), (132, 140, 0), (178, 140, 0)):
        l, r = bent(a, z)
        key(g.root, f, l, r)
    ft = sorted(g.all("Foot"), key=lambda o: o.location.x)[1]
    p, r0 = tuple(ft.location), tuple(ft.rotation_euler)
    for f, a in ((1, 0), (150, 0), (153, -22), (156, 0), (159, -22), (162, 0)):
        key(ft, f, p, (R(a), 0, r0[2]))
    puffs([((i % 5 - 2) * 0.75, -1.3 + (i % 3) * 0.5, 0.35 + 0.75 * (i // 5)) for i in range(20)], 1, 0.95, 30, 0.6)
    for i in range(20):  # the cloud is already there when the shot starts
        o = bpy.data.objects[f"Puff{i}"]
        key(o, 1, sc=0.95 * (0.75 + 0.3 * (i % 3)))
    c, t = tcam(*CAM, 45)
    key(c, 1, CAM[0]), key(c, 178, (0.35, -8.1, 3.2))


def lion_shadow():
    """A flat lion-shaped shadow that slides over the sand. Its head points away from the camera."""
    m = mat("Shadow", (0.05, 0.02, 0.05), 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.66
    pts = []
    for i in range(121):  # scalloped mane with two round ears, open at the neck
        a = R(-140 + 280 * i / 120)
        r = 1.5 + 0.13 * abs(math.sin(a * 6.5))
        for e in (-0.62, 0.62):
            r = max(r, 1.5 + 0.55 * math.sqrt(max(0, 1 - ((a - e) / 0.2) ** 2)))
        pts.append((math.sin(a) * r, math.cos(a) * r))
    pts += [(1.2, -1.9), (1.7, -3.2), (1.8, -7), (-1.8, -7), (-1.7, -3.2), (-1.2, -1.9)]
    pts = [(x * 0.74, y * 1.1) for x, y in pts]  # stretched like a real low-sun shadow
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in pts])
    bmesh.ops.triangulate(bm, faces=[f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(q.normal.z for q in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Lion shadow")
    bm.to_mesh(me)
    o = bpy.data.objects.new("Lion shadow", me)
    bpy.context.collection.objects.link(o)
    return fin(o, "Lion shadow", m, smooth=False)


def S8_punchline():
    begin(186)
    add("savanna")
    rig, g = buried()
    hx, hy = sand_heap()
    dropped_hat()
    sh = lion_shadow()
    for f, x, y in ((1, -4.6, -7.5), (6, -4.4, -7.3), (30, -0.1, -2.35), (40, 0.0, -2.1), (186, 0.05, -2.0)):
        key(sh, f, (x, y, 0.07), (0, 0, R(-10)))
    # head out of the sand, turning to us: no hurry at all
    for f, a, z in ((1, 140, 0), (50, 140, 0), (55, 143, -0.04), (64, 62, 0.06), (70, -7, 0.03), (76, 2, 0), (81, 0, 0), (186, 0, 0)):
        l, r = bent(max(a, 0), z)
        key(g.root, f, l, (R(a), 0, 0))
    for f, z in ((1, 62), (54, 62), (72, 6), (80, 0), (186, 0)):
        key(rig, f, (0, 0, 0), (0, 0, R(z)))
    h = g["Head_pivot"]
    for f, y, z in ((1, 0, 0), (84, 0, 0), (91, 11, 0), (108, 11, 0), (118, 0, 0), (150, 0, 0), (158, -8, 0), (186, -8, 0)):
        key(h, f, rot=(0, R(y), R(z)))
    m = mat("Sand grain", (0.97, 0.8, 0.45), 0.9)
    for s in (-1, 1):  # sand pouring from both ears
        for i in range(38):
            f = 72 + i * 2
            x, y = s * (0.56 + 0.03 * (i % 3)), -0.12 + 0.04 * (i % 4 - 1.5)
            d = ball(f"Grain{s}{i}", (x, y, 2.35), 0.01, m, seg=12)
            key(d, f - 1, (x * 0.8, y, 2.35), sc=0.001), key(d, f, (x, y, 2.33), sc=(0.05, 0.05, 0.07))
            key(d, f + 5, (x + s * 0.12, y, 1.75), sc=(0.04, 0.04, 0.12)), key(d, f + 10, (x + s * 0.17, y, 0.1), sc=(0.07, 0.07, 0.04))
            key(d, f + 13, (x + s * 0.2, y, 0.03), sc=0.001)
        p = ball(f"Pile{s}", (s * 0.74, -0.12, 0), (0.001,) * 3, m)
        key(p, 80, sc=0.001), key(p, 160, sc=(0.32, 0.32, 0.2))
    puffs([(hx + math.cos(i) * 0.4, hy + math.sin(i) * 0.4, 0.3) for i in range(8)], 60, 0.34, 22, 0.5)
    c, t = tcam(*CAM, 45)
    key(c, 1, CAM[0]), key(t, 1, CAM[1])
    key(c, 50, (0.45, -8.4, 3.4)), key(t, 50, (0.15, 0, 0.5))
    key(c, 80, (0.2, -8.0, 2.9)), key(t, 80, (0, 0, 1.6))
    key(c, 186, (0.1, -6.9, 2.7)), key(t, 186, (0, 0, 1.75))


def S9_loop():
    """The lion shows his face and growls, then a fast push into his eye. The last frame matches S1's first."""
    begin(46)
    add("savanna")
    k = EYE / 0.21
    l = add("lion", scale=k)
    p, t0 = eye_start(-0.245 * k, -0.56 * k, 2.22 * k)
    face, ft = (0.35, -7.6, 3.0), (0, -0.3, 2.45)
    c, t = tcam(face, ft, 40)
    key(c, 1, face), key(c, 25, (0.2, -7.0, 2.95)), key(c, 36, p), key(c, 46, p)
    key(t, 1, ft), key(t, 25, (0, -0.3, 2.5)), key(t, 33, t0), key(t, 46, t0)
    h, z = l["LION_head_pivot"], tuple(l["LION_head_pivot"].location)
    for f, d, a in ((1, -0.22, 10), (7, 0.05, -5), (12, 0, 0), (46, 0, 0)):  # rises into view, chin up
        key(h, f, (z[0], z[1], z[2] + d), (R(a), 0, 0))
    m = l["LION_mouth_pivot"]
    for f, a in ((1, 0), (5, 0), (9, 34), (13, 28), (17, 34), (21, 28), (26, 20), (32, 0), (46, 0)):  # growl
        key(m, f, rot=(R(a), 0, 0))
    for i, sd in enumerate((-1, 1)):
        q = l[f"LION_brow{i}_pivot"]
        x, y, w = q.location
        for f, dn, a in ((1, -0.09, 24), (25, -0.09, 24), (33, 0.02, 0), (46, 0.02, 0)):  # angry, then out of the way
            key(q, f, (x, y - 0.05, w + dn), (0, R(-sd * a), 0))
        for f, a in ((1, -0.78), (25, -0.78), (33, -1.15), (46, -1.15)):
            key(l[f"LION_lid{i}_pivot"], f, rot=(a, 0, 0))
    look(l, "LION", 1, 0), look(l, "LION", 46, 0)


SHOTS = [S1_hook, S2_expert, S3_eye, S4_brain, S5_lion, S6_escape, S7_myth, S8_punchline, S9_loop]
if __name__ == "__main__":
    for s in SHOTS:
        if len(sys.argv) < 2 or s.__name__.split("_")[0] in sys.argv[1:]:
            s()
            save(HERE, s.__name__)
